#!/usr/bin/env python3
"""Bake cohesive HD-2D biome stage plates (Z1-Z4) + OpenGL normals + packed emissive/wet maps
and seamless horizontally-tileable foreground terrain texture strips (Z1-Z5).

Packed emissive map channels (RGB JPG, matching Zone 5 bg_shrine_hd2d_e.jpg convention):
  R = warm molten-amber / lantern flame emissive
  G = wet-stone / puddle / water specular mask
  B = cool jade / cyan-white emissive (Z1 jade lanterns, Z3 waterfalls)
"""
from __future__ import annotations

import pathlib
import shutil
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, sobel

ROOT = pathlib.Path(__file__).resolve().parent.parent
ART_HD2D = ROOT / "art" / "environments" / "hd2d"
ASSETS = ROOT / "demo" / "assets"
NORMALS = ASSETS / "normals"
ARTIFACT_DIR = pathlib.Path(r"C:\Users\Tempest\.gemini\antigravity\brain\08df2c5f-aa76-4c66-af0e-00476a7dd93d")

RAW_TEX_SOURCES = {
    "tex_z1_raw.jpg": ARTIFACT_DIR / "zone1_terrain_wall_strip_1798578014993.jpg",
    "tex_z4_raw.jpg": ARTIFACT_DIR / "zone4_root_bark_terrain_1798578015716.jpg",
}


def compute_normal_rgb(lum: np.ndarray, strength: float = 4.2) -> np.ndarray:
    h_fine = gaussian_filter(lum, sigma=0.9)
    h_mid = gaussian_filter(lum, sigma=3.0)
    h_macro = gaussian_filter(lum, sigma=8.5)
    height = 0.50 * h_fine + 0.34 * h_mid + 0.16 * h_macro
    dx = sobel(height, axis=1) * strength
    dy = sobel(height, axis=0) * strength
    nx, ny, nz = -dx, dy, np.ones_like(dx)
    nlen = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    return np.stack(
        [nx / nlen * 0.5 + 0.5, ny / nlen * 0.5 + 0.5, nz / nlen * 0.5 + 0.5],
        axis=-1,
    )


def make_seamless_x(arr: np.ndarray, blend_frac: float = 0.16) -> np.ndarray:
    """Create a seamless horizontally-tiling strip by rolling half-width and cosine-blending edges."""
    h, w = arr.shape[:2]
    shift = w // 2
    rolled = np.roll(arr, shift, axis=1)
    bw = max(16, int(w * blend_frac))
    # Mask is 1 in the center of `rolled` (where the original seam is now away from edges)
    # and blends smoothly to `arr` across a centered band covering the wrapped join.
    x = np.linspace(0.0, 1.0, bw, dtype=np.float32)
    ramp = 0.5 - 0.5 * np.cos(np.pi * x)  # 0 -> 1
    alpha = np.ones((w,), dtype=np.float32)
    center = w // 2
    half = bw // 2
    # Actually simplest & artifact-free: blend original `arr` around center=0 seam of `rolled`.
    # At x=0 (left edge of rolled) == original x=w//2 (continuous!).
    # At x=w//2 (center of rolled) == original seam (discontinuous!) -> replace with original `arr` center!
    alpha[:] = 0.0
    start = center - half
    end = start + bw
    alpha[start:end] = ramp
    # Symmetric bell peaking at 1.0 at center, 0.0 at start & end:
    u = np.linspace(-1.0, 1.0, bw, dtype=np.float32)
    bell = 0.5 * (1.0 + np.cos(np.pi * u))
    alpha[:] = 0.0
    alpha[start:end] = bell
    if arr.ndim == 3:
        alpha = alpha[None, :, None]
    else:
        alpha = alpha[None, :]
    out = rolled * (1.0 - alpha) + arr * alpha
    return out


def flatten_horiz_illum(arr: np.ndarray, sigma_x: float = 95.0) -> np.ndarray:
    """Remove macro horizontal spotlight gradients (e.g. centered top glow) while preserving local craft."""
    lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
    macro = gaussian_filter(lum, sigma=(28.0, sigma_x))
    row_target = np.median(macro, axis=1, keepdims=True)
    gain = np.clip((row_target + 0.08) / (macro + 0.08), 0.72, 1.32)
    return np.clip(arr * gain[..., None], 0.0, 1.0)


def bake_biome_plate(zone_id: int) -> None:
    src = ART_HD2D / f"bg_z{zone_id}_hd2d_raw.jpg"
    im = Image.open(src).convert("RGB")
    raw_arr = np.asarray(im, dtype=np.float32) / 255.0
    # Make horizontally seamless (eliminates butterfly mirror-tree seams while scrolling!)
    seam_arr = make_seamless_x(raw_arr, blend_frac=0.20)
    seam_im = Image.fromarray(np.clip(seam_arr * 255, 0, 255).astype(np.uint8), "RGB")
    stage = seam_im.resize((1600, 900), Image.Resampling.LANCZOS)
    stage_path = ASSETS / f"bg_z{zone_id}_hd2d.jpg"
    stage.save(stage_path, quality=91)

    m_im = seam_im.resize((1280, 720), Image.Resampling.LANCZOS)
    arr = np.asarray(m_im, dtype=np.float32) / 255.0
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    yy = np.arange(720, dtype=np.float32)[:, None]

    # Tangent-space OpenGL normal map (+Y up)
    n_rgb = compute_normal_rgb(lum, strength=4.2 if zone_id != 2 else 3.5)
    n_path = NORMALS / f"bg_z{zone_id}_hd2d_n.jpg"
    Image.fromarray(np.clip(n_rgb * 255, 0, 255).astype(np.uint8), "RGB").save(n_path, quality=88)

    # Packed R=warm amber emissive, G=wet puddle/water specular, B=cool jade/cyan emissive
    if zone_id == 1:
        # Strict 0% Amber Debt! Cool pale jade-green lanterns ONLY + wet mossy stone puddles
        em_warm = np.zeros_like(lum)
        floor_mask = np.broadcast_to(np.clip((yy - 490.0) / 70.0, 0.0, 1.0), lum.shape)
        pool = np.clip((b - r * 0.85) * 2.2, 0.0, 1.0) * np.clip((lum - 0.19) * 2.4, 0.0, 1.0)
        wet = gaussian_filter(np.clip(floor_mask * (0.20 + pool * 1.15), 0.0, 1.0), sigma=1.4)
        # Lantern flames are significantly greener & brighter than the blue-slate fog sky!
        jade = np.clip((g - r * 1.22) * 3.2, 0.0, 1.0) * np.clip((g - b * 0.92) * 4.5, 0.0, 1.0) * np.clip((lum - 0.34) * 3.2, 0.0, 1.0)
        em_cool = gaussian_filter(np.clip(jade * 6.5, 0.0, 1.0), sigma=1.4)
    elif zone_id == 2:
        # 10% Debt: warm-ochre watch lanterns glowing cleanly against cold fog + damp planks
        warm = np.clip((r - b * 1.12) * 2.4, 0.0, 1.0) * np.clip((g - b * 0.88) * 1.8, 0.0, 1.0)
        bright = np.clip((lum - 0.30) * 2.2, 0.0, 1.0)
        em_warm = gaussian_filter(np.clip(warm * bright * 2.6, 0.0, 1.0), sigma=1.5)
        floor_mask = np.broadcast_to(np.clip((yy - 500.0) / 80.0, 0.0, 1.0), lum.shape)
        wet = gaussian_filter(floor_mask * 0.24, sigma=2.0)
        em_cool = np.zeros_like(lum)
    elif zone_id == 3:
        # 40% Debt: glowing molten-amber cracks/crystals + flooded reflective basin + cyan waterfalls!
        warm = np.clip((r - b * 1.16) * 2.1, 0.0, 1.0) * np.clip((g - b * 0.86) * 1.7, 0.0, 1.0)
        bright = np.clip((lum - 0.30) * 2.2, 0.0, 1.0)
        em_warm = gaussian_filter(np.clip(warm * bright * 1.9, 0.0, 1.0), sigma=1.2)
        water_band = np.clip((yy - 510.0) / 65.0, 0.0, 1.0)
        cool_pool = np.clip((b - r * 0.82) * 2.2, 0.0, 1.0) * np.clip((lum - 0.20) * 2.0, 0.0, 1.0)
        wet = gaussian_filter(np.clip(water_band * (0.34 + cool_pool * 1.25), 0.0, 1.0), sigma=1.4)
        # Waterfalls: bright cool blue-white falling columns above the pool (not dark storm clouds)
        sky_mask = np.clip((yy - 135.0) / 55.0, 0.0, 1.0) * np.clip((630.0 - yy) / 50.0, 0.0, 1.0)
        fall = np.clip((b - r * 0.96) * 2.6, 0.0, 1.0) * np.clip((lum - 0.50) * 2.6, 0.0, 1.0)
        em_cool = gaussian_filter(np.clip(fall * sky_mask * 1.5, 0.0, 1.0), sigma=1.8)
    else:
        # Zone 4 (75% Debt): pulsing arterial amber veins & wet mossy root puddles
        warm = np.clip((r - b * 1.15) * 1.95, 0.0, 1.0) * np.clip((g - b * 0.86) * 1.55, 0.0, 1.0)
        bright = np.clip((lum - 0.30) * 2.15, 0.0, 1.0)
        em_warm = gaussian_filter(np.clip(warm * bright * 1.75, 0.0, 1.0), sigma=1.1)
        floor_mask = np.clip((yy - 505.0) / 65.0, 0.0, 1.0)
        cool_pool = np.clip((b - r * 0.82) * 2.4, 0.0, 1.0) * np.clip((lum - 0.18) * 2.3, 0.0, 1.0)
        wet = gaussian_filter(np.clip(floor_mask * (0.26 + cool_pool * 1.25), 0.0, 1.0), sigma=1.4)
        em_cool = np.zeros_like(lum)

    e_rgb = np.stack([em_warm, wet, em_cool], axis=-1)
    e_path = NORMALS / f"bg_z{zone_id}_hd2d_e.jpg"
    Image.fromarray(np.clip(e_rgb * 255, 0, 255).astype(np.uint8), "RGB").save(e_path, quality=88)
    print(f"OK Z{zone_id} plate: {stage_path.name} ({stage_path.stat().st_size//1024} KB), "
          f"n={n_path.stat().st_size//1024} KB, e={e_path.stat().st_size//1024} KB, "
          f"emW={em_warm.mean():.3f} wet={wet.mean():.3f} emC={em_cool.mean():.3f}")


def bake_terrain_textures() -> None:
    ART_HD2D.mkdir(parents=True, exist_ok=True)
    for dst_name, src in RAW_TEX_SOURCES.items():
        if src.exists():
            shutil.copy2(src, ART_HD2D / dst_name)

    # 1. Zone 1: crop top 14px (removes tiny white notches at stone joints) -> crisp flat top ledge!
    z1_im = Image.open(ART_HD2D / "tex_z1_raw.jpg").convert("RGB")
    z1_arr = np.asarray(z1_im, dtype=np.float32) / 255.0
    # Crop off top 14px white joint notches, keep remaining 100% height!
    z1_crop = z1_arr[16:, :, :]
    z1_flat = flatten_horiz_illum(z1_crop, sigma_x=110.0)
    z1_tile = np.asarray(
        Image.fromarray(np.clip(z1_flat * 255, 0, 255).astype(np.uint8)).resize((1024, 512), Image.Resampling.LANCZOS),
        dtype=np.float32,
    ) / 255.0
    z1_tile = make_seamless_x(z1_tile, blend_frac=0.18)
    # Cool moonlit forest slate grade matching bg_z1_hd2d.jpg (slightly richer darks, cool blue-slate lift)
    z1_graded = np.clip(
        z1_tile * np.array([0.82, 0.90, 0.96], dtype=np.float32)[None, None, :] * 0.94,
        0.0, 1.0,
    )
    Image.fromarray((z1_graded * 255).astype(np.uint8), "RGB").save(ASSETS / "tex_z1_terrain.jpg", quality=90)

    # 2. Zone 4: crop top perspective flagstones (y=0..158) so the crisp overhanging stone edge sits at y=0!
    z4_im = Image.open(ART_HD2D / "tex_z4_raw.jpg").convert("RGB")
    z4_arr = np.asarray(z4_im, dtype=np.float32) / 255.0
    # Locate exact transition row of stone ledge top (around y=155..170 in 756px tall image)
    h4 = z4_arr.shape[0]
    crop_top = int(h4 * 0.215)
    z4_crop = z4_arr[crop_top:, :, :]
    z4_flat = flatten_horiz_illum(z4_crop, sigma_x=110.0)
    z4_tile = np.asarray(
        Image.fromarray(np.clip(z4_flat * 255, 0, 255).astype(np.uint8)).resize((1024, 512), Image.Resampling.LANCZOS),
        dtype=np.float32,
    ) / 255.0
    z4_tile = make_seamless_x(z4_tile, blend_frac=0.18)
    z4_graded = np.clip(z4_tile * np.array([0.96, 0.92, 0.90], dtype=np.float32)[None, None, :], 0.0, 1.0)
    Image.fromarray((z4_graded * 255).astype(np.uint8), "RGB").save(ASSETS / "tex_z4_terrain.jpg", quality=90)

    # Extract glowing molten-amber fissure mask from Z4 for Z3/Z4/Z5 pulsing overlays!
    r4, g4, b4 = z4_tile[..., 0], z4_tile[..., 1], z4_tile[..., 2]
    lum4 = 0.299 * r4 + 0.587 * g4 + 0.114 * b4
    amber4 = np.clip((r4 - b4 * 1.25) * 2.4, 0.0, 1.0) * np.clip((g4 - b4 * 0.85) * 1.6, 0.0, 1.0) * np.clip((lum4 - 0.28) * 2.2, 0.0, 1.0)
    amber4 = np.clip(amber4 * 1.75, 0.0, 1.0)
    amber_col = np.stack([
        np.clip(r4 * 1.18, 0.0, 1.0),
        np.clip(g4 * 1.05, 0.0, 1.0),
        np.clip(b4 * 0.72, 0.0, 1.0),
    ], axis=-1)
    # Save emissive crack map for Z4 pulsing shader/additive blend
    em4_rgb = np.clip(amber_col * amber4[..., None] * 1.4, 0.0, 1.0)
    Image.fromarray((em4_rgb * 255).astype(np.uint8), "RGB").save(ASSETS / "tex_z4_terrain_e.jpg", quality=86)

    # 3. Zone 2 (The Hanging Watch): paler weathered ash-slate stone (desaturated cool fog blue-grey, subtle soot)
    lum1 = 0.299 * z1_tile[..., 0] + 0.587 * z1_tile[..., 1] + 0.114 * z1_tile[..., 2]
    z2_base = z1_tile * 0.45 + lum1[..., None] * 0.55
    # Subtle horizontal shift so Z2 feels like a distinct watchtower stone course
    z2_base = np.roll(z2_base, 310, axis=1)
    # Add subtle vertical rain/soot weathering streaks
    x_coord = np.linspace(0.0, 1.0, 1024, dtype=np.float32)
    soot_noise = 0.5 + 0.5 * np.sin(x_coord * 2 * np.pi * 7.0) * np.cos(x_coord * 2 * np.pi * 19.0 + 0.8)
    soot_v = np.linspace(0.0, 1.0, 512, dtype=np.float32)[:, None]
    soot = np.clip(soot_noise[None, :] * (0.28 + 0.25 * soot_v), 0.0, 0.45)
    z2_graded = z2_base * np.array([0.86, 0.91, 1.00], dtype=np.float32)[None, None, :] * (1.0 - soot[..., None] * 0.36)
    z2_graded = np.clip(z2_graded * 0.96, 0.0, 1.0)
    Image.fromarray((z2_graded * 255).astype(np.uint8), "RGB").save(ASSETS / "tex_z2_terrain.jpg", quality=90)

    # 4. Zone 3 (The First Bleed): wet storm-cyan temple basalt + FIRST subtle golden molten-amber cracks (~35% veins)!
    z3_base = np.roll(z1_tile, 512, axis=1)
    z3_base = z3_base * np.array([0.76, 0.92, 1.05], dtype=np.float32)[None, None, :]
    # Subtle wet vertical sheen columns (storm waterfall runoff!)
    runoff = np.clip(np.sin(x_coord * 2 * np.pi * 5.0 + 1.2) * np.sin(x_coord * 2 * np.pi * 13.0) * 0.5 + 0.5, 0.0, 1.0)
    runoff_mask = (runoff ** 3.2)[None, :] * np.clip(np.linspace(0.3, 1.0, 512, dtype=np.float32)[:, None], 0.0, 1.0)
    z3_wet = z3_base + runoff_mask[..., None] * np.array([0.08, 0.16, 0.20], dtype=np.float32)[None, None, :]
    # Sparse 40% Debt amber fractures rolled cleanly so cracks don't repeat identically with Z4
    amber3 = np.roll(amber4, 370, axis=1)
    # Keep only the strongest fissure veins (~35% density)
    sparse_mask = np.clip((amber3 - 0.32) * 1.45, 0.0, 1.0)
    z3_final = np.clip(z3_wet * (1.0 - sparse_mask[..., None] * 0.55) + amber_col * sparse_mask[..., None] * 0.88, 0.0, 1.0)
    Image.fromarray((z3_final * 255).astype(np.uint8), "RGB").save(ASSETS / "tex_z3_terrain.jpg", quality=90)
    em3_rgb = np.clip(amber_col * sparse_mask[..., None] * 1.15, 0.0, 1.0)
    Image.fromarray((em3_rgb * 255).astype(np.uint8), "RGB").save(ASSETS / "tex_z3_terrain_e.jpg", quality=86)

    # 5. Zone 5 threshold (15100..15580 & 16860..17160): dark wet mossy basalt + amber cracks matching bg_shrine_hd2d.jpg!
    z5_base = np.roll(z1_tile, 190, axis=1) * np.array([0.72, 0.78, 0.84], dtype=np.float32)[None, None, :]
    amber5 = np.roll(amber4, 140, axis=1)
    mask5 = np.clip((amber5 - 0.24) * 1.5, 0.0, 1.0)
    z5_final = np.clip(z5_base * (1.0 - mask5[..., None] * 0.5) + amber_col * mask5[..., None] * 0.96, 0.0, 1.0)
    Image.fromarray((z5_final * 255).astype(np.uint8), "RGB").save(ASSETS / "tex_z5_terrain.jpg", quality=90)
    em5_rgb = np.clip(amber_col * mask5[..., None] * 1.25, 0.0, 1.0)
    Image.fromarray((em5_rgb * 255).astype(np.uint8), "RGB").save(ASSETS / "tex_z5_terrain_e.jpg", quality=86)

    # Save a quick seam-and-palette QA sheet into art/environments/hd2d/qa_sheet.jpg!
    qa = Image.new("RGB", (1280, 620), (10, 14, 18))
    # Top row: 4 terrain strips tiled 2x side-by-side to inspect horizontal seams!
    for i, name in enumerate(["tex_z1_terrain.jpg", "tex_z2_terrain.jpg", "tex_z3_terrain.jpg", "tex_z4_terrain.jpg"]):
        t = Image.open(ASSETS / name).resize((312, 156), Image.Resampling.LANCZOS)
        qa.paste(t.crop((156, 0, 312, 156)), (8 + i * 318, 12))
        qa.paste(t.crop((0, 0, 156, 156)), (8 + i * 318 + 156, 12))
    # Middle row: 4 biome plates side-by-side (left-mirrored seam center check!)
    for i in range(1, 5):
        bp = Image.open(ASSETS / f"bg_z{i}_hd2d.jpg").resize((312, 176), Image.Resampling.LANCZOS)
        qa.paste(bp, (8 + (i - 1) * 318, 190))
    # Bottom row: mirrored join check on Z1 and Z3 + Z5 reference
    z1 = Image.open(ASSETS / "bg_z1_hd2d.jpg").resize((312, 176), Image.Resampling.LANCZOS)
    qa.paste(z1.crop((156, 0, 312, 176)), (8, 392))
    qa.paste(z1.transpose(Image.Transpose.FLIP_LEFT_RIGHT).crop((0, 0, 156, 176)), (164, 392))
    z3 = Image.open(ASSETS / "bg_z3_hd2d.jpg").resize((312, 176), Image.Resampling.LANCZOS)
    qa.paste(z3.crop((156, 0, 312, 176)), (334, 392))
    qa.paste(z3.transpose(Image.Transpose.FLIP_LEFT_RIGHT).crop((0, 0, 156, 176)), (490, 392))
    z5 = Image.open(ASSETS / "bg_shrine_hd2d.jpg").resize((312, 176), Image.Resampling.LANCZOS)
    qa.paste(z5, (660, 392))
    qa_path = ART_HD2D / "qa_sheet.jpg"
    qa.save(qa_path, quality=88)

    for fn in ["tex_z1_terrain.jpg", "tex_z2_terrain.jpg", "tex_z3_terrain.jpg", "tex_z4_terrain.jpg", "tex_z5_terrain.jpg", "tex_z3_terrain_e.jpg", "tex_z4_terrain_e.jpg"]:
        fp = ASSETS / fn
        print(f"OK TEX: {fn} ({fp.stat().st_size//1024} KB)")
    print(f"OK QA SHEET: {qa_path}")


def main() -> None:
    NORMALS.mkdir(parents=True, exist_ok=True)
    for z in (1, 2, 3, 4):
        bake_biome_plate(z)
    bake_terrain_textures()


if __name__ == "__main__":
    main()
