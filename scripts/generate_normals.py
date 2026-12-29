#!/usr/bin/env python3
"""Generate tangent-space normal maps & emissive masks for THORNVOW WebGL2 lighting.

Uses multi-scale luminance gradients for painted biome backgrounds and
alpha-silhouette distance-transform bevels blended with luminance detail for sprites.
"""
from __future__ import annotations

import pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, sobel

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "demo" / "assets"
OUT = ASSETS / "normals"


def make_bg_normal_and_emissive(src_name: str, out_stem: str, size: tuple[int, int]) -> None:
    src = ASSETS / src_name
    im = Image.open(src).convert("RGB").resize(size, Image.Resampling.LANCZOS)
    arr = np.asarray(im, dtype=np.float32) / 255.0
    lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]

    # Multi-scale height blend (macro arches/trees + fine moss/stone grain)
    h_fine = gaussian_filter(lum, sigma=1.1)
    h_mid = gaussian_filter(lum, sigma=3.5)
    h_macro = gaussian_filter(lum, sigma=9.0)
    height = 0.50 * h_fine + 0.32 * h_mid + 0.18 * h_macro

    dx = sobel(height, axis=1) * 4.2
    dy = sobel(height, axis=0) * 4.2
    # Flip Y for OpenGL tangent-space convention (+Y up)
    nx = -dx
    ny = dy
    nz = np.ones_like(nx)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    rgb = np.stack([(nx / norm) * 0.5 + 0.5, (ny / norm) * 0.5 + 0.5, (nz / norm) * 0.5 + 0.5], axis=-1)
    n_path = OUT / f"{out_stem}_n.jpg"
    Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8), "RGB").save(n_path, quality=88)

    # Detect glowing golden amber sap & crystals (high warm R/G saturation vs B!)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    warm = np.clip((r - b * 1.15) * 1.8, 0.0, 1.0)
    gold = np.clip((g - b * 1.05) * 1.6, 0.0, 1.0)
    bright = np.clip((lum - 0.36) * 2.2, 0.0, 1.0)
    emissive = np.clip(warm * gold * bright * 1.5, 0.0, 1.0)
    emissive = gaussian_filter(emissive, sigma=1.2)
    e_path = OUT / f"{out_stem}_e.jpg"
    Image.fromarray(np.clip(emissive * 255, 0, 255).astype(np.uint8), "L").save(e_path, quality=82)
    print(f"OK BG: {n_path.name} ({n_path.stat().st_size // 1024} KB), {e_path.name} ({e_path.stat().st_size // 1024} KB)")


def make_sprite_normal(src_name: str, out_name: str, scale: float = 0.5, frame_count: int = 4) -> None:
    src = ASSETS / src_name
    im = Image.open(src).convert("RGBA")
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.Resampling.LANCZOS)
    arr = np.asarray(im, dtype=np.float32) / 255.0
    h, w, _ = arr.shape
    fw = w // frame_count
    out_rgb = np.zeros((h, w, 4), dtype=np.float32)

    for fi in range(frame_count):
        sub = arr[:, fi * fw:(fi + 1) * fw, :]
        alpha = sub[..., 3]
        mask = alpha > 0.15
        lum = 0.299 * sub[..., 0] + 0.587 * sub[..., 1] + 0.114 * sub[..., 2]

        # Rounded 3D body dome from alpha silhouette distance transform!
        dist = distance_transform_edt(mask).astype(np.float32)
        d_max = max(float(dist.max()), 1.0)
        dome = np.sqrt(np.clip(dist / min(d_max, 36.0), 0.0, 1.0))
        dome = gaussian_filter(dome, sigma=1.6)
        detail = gaussian_filter(lum * mask, sigma=0.8)

        height = dome * 0.72 + detail * 0.28
        dx = sobel(height, axis=1) * 3.4
        dy = sobel(height, axis=0) * 3.4
        nx = -dx
        ny = dy
        nz = np.ones_like(nx)
        norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6

        out_rgb[:, fi * fw:(fi + 1) * fw, 0] = np.where(mask, (nx / norm) * 0.5 + 0.5, 0.5)
        out_rgb[:, fi * fw:(fi + 1) * fw, 1] = np.where(mask, (ny / norm) * 0.5 + 0.5, 0.5)
        out_rgb[:, fi * fw:(fi + 1) * fw, 2] = np.where(mask, (nz / norm) * 0.5 + 0.5, 1.0)
        out_rgb[:, fi * fw:(fi + 1) * fw, 3] = alpha

    out_path = OUT / out_name
    Image.fromarray(np.clip(out_rgb * 255, 0, 255).astype(np.uint8), "RGBA").save(out_path, optimize=True)
    print(f"OK SPRITE: {out_path.name} ({out_path.stat().st_size // 1024} KB)")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    make_bg_normal_and_emissive("bg_boss_shrine.jpg", "bg_boss_shrine", (1360, 765))
    make_sprite_normal("thornhorn_boss_attack.png", "thornhorn_boss_attack_n.png", scale=0.5, frame_count=4)


if __name__ == "__main__":
    main()
