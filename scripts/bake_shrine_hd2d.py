#!/usr/bin/env python3
"""Bake HD-2D Zone 5 shrine plate + OpenGL normal, emissive amber, and wet-puddle masks."""
from __future__ import annotations

import pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, sobel

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = pathlib.Path(r"C:\Users\Tempest\.gemini\antigravity\brain\ded9d6ea-b7f7-4bf2-927b-f9ff31fc6fda\thornvow_boss_arena_plate_1798576839052.jpg")
ASSETS = ROOT / "demo" / "assets"
NORMALS = ASSETS / "normals"


def main() -> None:
    NORMALS.mkdir(parents=True, exist_ok=True)
    im = Image.open(SRC).convert("RGB")
    # Save crisp 1600x900 main stage plate
    stage = im.resize((1600, 900), Image.Resampling.LANCZOS)
    stage_path = ASSETS / "bg_boss_shrine.jpg"
    stage_hd2d = ASSETS / "bg_shrine_hd2d.jpg"
    stage.save(stage_hd2d, quality=91)
    # Keep original bg_boss_shrine.jpg untouched as fallback / reference!

    # Compute masks at 1280x720 (exact VIEW_W x VIEW_H)
    m_im = im.resize((1280, 720), Image.Resampling.LANCZOS)
    arr = np.asarray(m_im, dtype=np.float32) / 255.0
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    # 1. Multi-scale tangent-space OpenGL normal map (+Y up)
    h_fine = gaussian_filter(lum, sigma=0.9)
    h_mid = gaussian_filter(lum, sigma=3.0)
    h_macro = gaussian_filter(lum, sigma=8.5)
    height = 0.50 * h_fine + 0.34 * h_mid + 0.16 * h_macro
    dx = sobel(height, axis=1) * 4.4
    dy = sobel(height, axis=0) * 4.4
    nx, ny, nz = -dx, dy, np.ones_like(dx)
    nlen = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    n_rgb = np.stack([(nx / nlen * 0.5 + 0.5), (ny / nlen * 0.5 + 0.5), (nz / nlen * 0.5 + 0.5)], axis=-1)
    n_path = NORMALS / "bg_shrine_hd2d_n.jpg"
    Image.fromarray(np.clip(n_rgb * 255, 0, 255).astype(np.uint8), "RGB").save(n_path, quality=89)

    # 2. Emissive mask (brazier flames + glowing amber Heart-Arch & stair veins + soft wet puddle reflection boost)
    warm = np.clip((r - b * 1.18) * 1.9, 0.0, 1.0)
    gold = np.clip((g - b * 0.92) * 1.5, 0.0, 1.0)
    bright = np.clip((lum - 0.34) * 2.1, 0.0, 1.0)
    em = np.clip(warm * gold * bright * 1.65, 0.0, 1.0)
    em = gaussian_filter(em, sigma=1.1)
    # Encode wet puddle specularity directly in GREEN channel of emissive map! (Wait: separate file bg_boss_shrine_e? No, keep RGB JPG for WebGL2: R=amber emissive, G=wet puddle mask, B=moon glow!)
    yy, xx = np.mgrid[0:720, 0:1280]
    floor_mask = np.clip((yy - 455.0) / 55.0, 0.0, 1.0)
    # Puddles are smooth/glossy bluish-cyan bright pools on the wet stone floor!
    cool_pool = np.clip((b - r * 0.85) * 2.4, 0.0, 1.0) * np.clip((lum - 0.22) * 2.2, 0.0, 1.0)
    wet_mask = np.clip(floor_mask * (0.28 + cool_pool * 1.25), 0.0, 1.0)
    wet_mask = gaussian_filter(wet_mask, sigma=1.4)
    # Measure exact brazier centroids on left half (x<640) and right half (x>=640) above steps (y<480)
    flame_mask = (em > 0.38) & (yy > 240) & (yy < 460)
    l_pts = np.argwhere(flame_mask & (xx < 520))
    r_pts = np.argwhere(flame_mask & (xx > 760))
    l_xy = (float(l_pts[:, 1].mean()), float(l_pts[:, 0].mean())) if len(l_pts) else (360.0, 352.0)
    r_xy = (float(r_pts[:, 1].mean()), float(r_pts[:, 0].mean())) if len(r_pts) else (920.0, 352.0)

    e_rgb = np.stack([em, wet_mask, np.zeros_like(em)], axis=-1)
    e_path = NORMALS / "bg_shrine_hd2d_e.jpg"
    Image.fromarray(np.clip(e_rgb * 255, 0, 255).astype(np.uint8), "RGB").save(e_path, quality=88)
    print(f"OK HD-2D plate: {stage_hd2d.name} ({stage_hd2d.stat().st_size//1024} KB)")
    print(f"OK normals: {n_path.name} ({n_path.stat().st_size//1024} KB), packed emissive+wet: {e_path.name} ({e_path.stat().st_size//1024} KB)")
    print(f"BRAZIER_LEFT={l_xy[0]:.1f},{l_xy[1]:.1f}  BRAZIER_RIGHT={r_xy[0]:.1f},{r_xy[1]:.1f}")


if __name__ == "__main__":
    main()
