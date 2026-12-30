#!/usr/bin/env python3
"""Bake Act II Zone 6 (The Drowned Reliquary) HD-2D biome plates, OpenGL tangent-space
normals, packed RGB emissive/wetness/cool-glow maps, seamless cistern terrain strip,
and Sister Mirelle's WebGL2 sprite normal map."""
from __future__ import annotations

import argparse
import pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, sobel

ROOT = pathlib.Path(__file__).resolve().parent.parent
ART_Z6 = ROOT / "art" / "environments" / "z6"
ASSETS = ROOT / "demo" / "assets"
NORMALS = ASSETS / "normals"


def compute_normal_rgb(lum: np.ndarray, strength: float = 4.2) -> np.ndarray:
    h_fine = gaussian_filter(lum, sigma=0.9)
    h_mid = gaussian_filter(lum, sigma=3.0)
    h_macro = gaussian_filter(lum, sigma=8.5)
    height = 0.50 * h_fine + 0.34 * h_mid + 0.16 * h_macro
    dx = sobel(height, axis=1) * strength
    dy = sobel(height, axis=0) * strength
    nx, ny, nz = -dx, dy, np.ones_like(dx)
    nlen = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    return np.stack([nx / nlen * 0.5 + 0.5, ny / nlen * 0.5 + 0.5, nz / nlen * 0.5 + 0.5], axis=-1)


def make_seamless_x(arr: np.ndarray, blend_frac: float = 0.20) -> np.ndarray:
    h, w = arr.shape[:2]
    rolled = np.roll(arr, w // 2, axis=1)
    bw = max(16, int(w * blend_frac))
    center = w // 2
    half = bw // 2
    start = center - half
    end = start + bw
    u = np.linspace(-1.0, 1.0, bw, dtype=np.float32)
    bell = 0.5 * (1.0 + np.cos(np.pi * u))
    alpha = np.zeros((w,), dtype=np.float32)
    alpha[start:end] = bell
    if arr.ndim == 3:
        alpha = alpha[None, :, None]
    else:
        alpha = alpha[None, :]
    return rolled * (1.0 - alpha) + arr * alpha


def flatten_horiz_illum(arr: np.ndarray, sigma_x: float = 95.0) -> np.ndarray:
    lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
    macro = gaussian_filter(lum, sigma=(28.0, sigma_x))
    row_target = np.median(macro, axis=1, keepdims=True)
    gain = np.clip((row_target + 0.08) / (macro + 0.08), 0.72, 1.32)
    return np.clip(arr * gain[..., None], 0.0, 1.0)


def bake_plate(src_path: pathlib.Path, out_stem: str, seamless: bool, mode: str, roll_frac: float = 0.0, flip_x: bool = False) -> None:
    im = Image.open(src_path).convert("RGB")
    raw_arr = np.asarray(im, dtype=np.float32) / 255.0
    if flip_x:
        raw_arr = raw_arr[:, ::-1, :].copy()
    if roll_frac:
        raw_arr = np.roll(raw_arr, int(raw_arr.shape[1] * roll_frac), axis=1)
    if seamless:
        raw_arr = make_seamless_x(raw_arr, blend_frac=0.10)
    seam_im = Image.fromarray(np.clip(raw_arr * 255, 0, 255).astype(np.uint8), "RGB")
    stage = seam_im.resize((1600, 900), Image.Resampling.LANCZOS)
    stage_path = ASSETS / f"{out_stem}.jpg"
    stage.save(stage_path, quality=88)

    m_im = seam_im.resize((1280, 720), Image.Resampling.LANCZOS)
    arr = np.asarray(m_im, dtype=np.float32) / 255.0
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    yy = np.arange(720, dtype=np.float32)[:, None]

    n_rgb = compute_normal_rgb(lum, strength=4.0)
    n_path = NORMALS / f"{out_stem}_n.jpg"
    Image.fromarray(np.clip(n_rgb * 255, 0, 255).astype(np.uint8), "RGB").save(n_path, quality=85)

    # R = molten amber cracks, G = cistern water / wet stone, B = cool jade lanterns & cyan waterfalls
    water_band = np.broadcast_to(np.clip((yy - 360.0) / 85.0, 0.0, 1.0), lum.shape)
    cool_pool = np.clip((b - r * 0.85) * 2.2, 0.0, 1.0) * np.clip((lum - 0.16) * 2.4, 0.0, 1.0)
    wet = gaussian_filter(np.clip(water_band * (0.30 + cool_pool * 1.15), 0.0, 1.0), sigma=1.5)

    if mode == "nave":
        # Pure drowned cold spring cathedral (0% amber in nave foreground)
        em_warm = np.zeros_like(lum)
        jade = np.clip((g - r * 1.15) * 3.0, 0.0, 1.0) * np.clip((lum - 0.34) * 3.0, 0.0, 1.0)
        fall = np.clip((b - r * 0.96) * 2.4, 0.0, 1.0) * np.clip((lum - 0.48) * 2.5, 0.0, 1.0)
        em_cool = gaussian_filter(np.clip((jade * 4.5 + fall * 1.4), 0.0, 1.0), sigma=1.6)
    elif mode == "cloister":
        warm = np.clip((r - b * 1.18) * 2.4, 0.0, 1.0) * np.clip((g - b * 0.86) * 1.6, 0.0, 1.0) * np.clip((lum - 0.32) * 2.4, 0.0, 1.0)
        em_warm = gaussian_filter(np.clip(warm * 2.4, 0.0, 1.0), sigma=1.3)
        jade = np.clip((g - r * 1.18) * 3.0, 0.0, 1.0) * np.clip((lum - 0.36) * 3.0, 0.0, 1.0)
        em_cool = gaussian_filter(np.clip(jade * 4.2, 0.0, 1.0), sigma=1.5)
    else:
        # Sister Mirelle boss arena (bg_drowned_reliquary.jpg): glowing amber central pillar crack + jade lanterns + cyan falls!
        warm = np.clip((r - b * 1.18) * 2.3, 0.0, 1.0) * np.clip((g - b * 0.85) * 1.65, 0.0, 1.0) * np.clip((lum - 0.30) * 2.3, 0.0, 1.0)
        em_warm = gaussian_filter(np.clip(warm * 2.5, 0.0, 1.0), sigma=1.2)
        jade = np.clip((g - r * 1.16) * 3.0, 0.0, 1.0) * np.clip((lum - 0.38) * 2.8, 0.0, 1.0)
        fall = np.clip((b - r * 0.94) * 2.3, 0.0, 1.0) * np.clip((lum - 0.50) * 2.6, 0.0, 1.0) * np.broadcast_to(np.clip((520.0 - yy) / 80.0, 0.0, 1.0), lum.shape)
        em_cool = gaussian_filter(np.clip(jade * 4.0 + fall * 1.2, 0.0, 1.0), sigma=1.5)

    e_rgb = np.stack([em_warm, wet, em_cool], axis=-1)
    e_path = NORMALS / f"{out_stem}_e.jpg"
    Image.fromarray(np.clip(e_rgb * 255, 0, 255).astype(np.uint8), "RGB").save(e_path, quality=85)
    print(f"OK plate {out_stem}: {stage_path.stat().st_size//1024} KB, n={n_path.stat().st_size//1024} KB, e={e_path.stat().st_size//1024} KB (emW={em_warm.mean():.3f} wet={wet.mean():.3f} emC={em_cool.mean():.3f})")


def bake_sprite_normal(src_name: str, out_name: str, scale: float = 0.5, frame_count: int = 4) -> None:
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
        dist = distance_transform_edt(mask).astype(np.float32)
        dome = gaussian_filter(np.sqrt(np.clip(dist / min(max(float(dist.max()), 1.0), 34.0), 0.0, 1.0)), sigma=1.6)
        height = dome * 0.72 + gaussian_filter(lum * mask, sigma=0.8) * 0.28
        dx = sobel(height, axis=1) * 3.4
        dy = sobel(height, axis=0) * 3.4
        nx, ny, nz = -dx, dy, np.ones_like(dx)
        norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
        out_rgb[:, fi * fw:(fi + 1) * fw, 0] = np.where(mask, nx / norm * 0.5 + 0.5, 0.5)
        out_rgb[:, fi * fw:(fi + 1) * fw, 1] = np.where(mask, ny / norm * 0.5 + 0.5, 0.5)
        out_rgb[:, fi * fw:(fi + 1) * fw, 2] = np.where(mask, nz / norm * 0.5 + 0.5, 1.0)
        out_rgb[:, fi * fw:(fi + 1) * fw, 3] = alpha
    out_path = NORMALS / out_name
    Image.fromarray(np.clip(out_rgb * 255, 0, 255).astype(np.uint8), "RGBA").save(out_path, optimize=True)
    print(f"OK sprite normal {out_name}: {out_path.stat().st_size//1024} KB")


def bake_terrain_strip(src_path: pathlib.Path, out_name: str = "tex_z6_terrain.jpg") -> None:
    arr = np.asarray(Image.open(src_path).convert("RGB"), dtype=np.float32) / 255.0
    # Crop exact top white margin above flat flagstone walkway (0.0% white at y=36)
    crop_top = 36
    arr = arr[crop_top:, :, :]
    flat = flatten_horiz_illum(arr, sigma_x=110.0)
    tile = np.asarray(
        Image.fromarray(np.clip(flat * 255, 0, 255).astype(np.uint8)).resize((1024, 512), Image.Resampling.LANCZOS),
        dtype=np.float32,
    ) / 255.0
    tile = make_seamless_x(tile, blend_frac=0.18)
    # Cool moonlit cistern limestone-slate grade matching bg_drowned_reliquary.jpg!
    graded = np.clip(tile * np.array([0.84, 0.94, 0.98], dtype=np.float32)[None, None, :] * 0.92, 0.0, 1.0)
    out = ASSETS / out_name
    Image.fromarray((graded * 255).astype(np.uint8), "RGB").save(out, quality=88)
    print(f"OK terrain {out_name}: {out.stat().st_size//1024} KB")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--boss-only", action="store_true")
    args = ap.parse_args()
    NORMALS.mkdir(parents=True, exist_ok=True)
    ART_Z6.mkdir(parents=True, exist_ok=True)

    # Always bake Sister Mirelle's boss arena + sprite normal from existing approved art!
    bake_plate(ASSETS / "bg_drowned_reliquary.jpg", "bg_z6_hd2d", seamless=False, mode="arena")
    bake_sprite_normal("sister_mirelle_attack.png", "sister_mirelle_attack_n.png", scale=0.5, frame_count=4)

    if args.boss_only:
        return

    nave_raw = ART_Z6 / "bg_z6_nave_raw.jpg"
    cloi_raw = ART_Z6 / "bg_z6_cloister_raw.jpg"
    terr_raw = ART_Z6 / "tex_z6_terrain_raw.jpg"
    if nave_raw.exists():
        bake_plate(nave_raw, "bg_z6_nave_hd2d", seamless=True, mode="nave", roll_frac=0.24, flip_x=True)
    else:
        print(f"SKIP missing {nave_raw}")
    if cloi_raw.exists():
        bake_plate(cloi_raw, "bg_z6_cloister_hd2d", seamless=True, mode="cloister", roll_frac=0.38, flip_x=False)
    else:
        print(f"SKIP missing {cloi_raw}")
    if terr_raw.exists():
        bake_terrain_strip(terr_raw, "tex_z6_terrain.jpg")
    else:
        # Fallback: derive cistern limestone strip deterministically from tex_z1_terrain.jpg
        src_z1 = ASSETS / "tex_z1_terrain.jpg"
        arr = np.asarray(Image.open(src_z1).convert("RGB"), dtype=np.float32) / 255.0
        rolled = np.roll(arr, 420, axis=1)
        graded = np.clip(rolled * np.array([0.82, 0.96, 1.06], dtype=np.float32)[None, None, :] * 0.92, 0.0, 1.0)
        Image.fromarray((graded * 255).astype(np.uint8), "RGB").save(ASSETS / "tex_z6_terrain.jpg", quality=88)
        print("OK derived fallback tex_z6_terrain.jpg from tex_z1_terrain.jpg")


if __name__ == "__main__":
    main()
