#!/usr/bin/env python3
"""Slice, chroma-key, despill, pixelize, lock to THORNVOW 36-color palette, and build normal/emissive maps
for the 6 flat-art terrain & prop assets plus optional flat-art parallax background plate."""
from __future__ import annotations

import json
import pathlib
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, sobel

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_pixel_sprites import (
    OUT_DIR, QA_DIR, PAL_LAB, PAL_RGB, hex_to_rgb, premul_resize, quantize_rgba, srgb_to_oklab,
)


def key_magenta(img: Image.Image) -> np.ndarray:
    """Strict chroma-key for JPEG-compressed #FF00FF backdrop with erosion to kill pale halo fringes."""
    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    m_score = np.minimum(r, b) - g
    bg_mask = (m_score > 65) & (r > 110) & (b > 110)
    # Remove 2px JPEG ringing halo around magenta cleanly
    fringe = binary_dilation(bg_mask, iterations=2)
    alpha = np.where(fringe, 0, 255).astype(np.uint8)
    # Despill residual magenta edge tint
    spill = (m_score > 14) & (alpha > 0)
    arr[..., 0] = np.where(spill, np.minimum(r, g * 1.05 + 12), r)
    arr[..., 2] = np.where(spill, np.minimum(b, g * 1.05 + 12), b)
    return np.dstack([np.clip(arr, 0, 255).astype(np.uint8), alpha])


def trim_rgba(rgba: np.ndarray, pad: int = 4) -> np.ndarray:
    ys, xs = np.where(rgba[..., 3] > 20)
    if len(xs) == 0:
        return rgba
    y0, y1 = max(0, ys.min() - pad), min(rgba.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(rgba.shape[1], xs.max() + pad + 1)
    return rgba[y0:y1, x0:x1]


def make_obj_normal(rgba: np.ndarray, strength: float = 2.6, bevel: float = 8.0) -> np.ndarray:
    mask = rgba[..., 3] > 0
    rgb = rgba[..., :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    dist = distance_transform_edt(mask).astype(np.float32)
    dome = np.sqrt(np.clip(dist / bevel, 0.0, 1.0))
    dome = gaussian_filter(dome, sigma=0.75)
    h = dome * 0.62 + lum * mask * 0.38
    dx = sobel(h, axis=1) * strength
    dy = sobel(h, axis=0) * strength
    nx, ny, nz = -dx, dy, np.ones_like(dx)
    nlen = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    out = np.zeros_like(rgba)
    out[..., 0] = np.where(mask, np.clip((nx / nlen * 0.5 + 0.5) * 255, 0, 255), 128).astype(np.uint8)
    out[..., 1] = np.where(mask, np.clip((ny / nlen * 0.5 + 0.5) * 255, 0, 255), 128).astype(np.uint8)
    out[..., 2] = np.where(mask, np.clip((nz / nlen * 0.5 + 0.5) * 255, 0, 255), 255).astype(np.uint8)
    out[..., 3] = np.where(mask, 255, 0).astype(np.uint8)
    return out


def make_tile_normal(rgba: np.ndarray, strength: float = 2.4) -> np.ndarray:
    """Wrap-mode tileable OpenGL tangent-space normal map."""
    mask = rgba[..., 3] > 0
    rgb = rgba[..., :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    h = gaussian_filter(lum, sigma=0.65, mode="wrap")
    dx = sobel(h, axis=1, mode="wrap") * strength
    dy = sobel(h, axis=0, mode="wrap") * strength
    nx, ny, nz = -dx, dy, np.ones_like(dx)
    nlen = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    out = np.zeros_like(rgba)
    out[..., 0] = np.where(mask, np.clip((nx / nlen * 0.5 + 0.5) * 255, 0, 255), 128).astype(np.uint8)
    out[..., 1] = np.where(mask, np.clip((ny / nlen * 0.5 + 0.5) * 255, 0, 255), 128).astype(np.uint8)
    out[..., 2] = np.where(mask, np.clip((nz / nlen * 0.5 + 0.5) * 255, 0, 255), 255).astype(np.uint8)
    out[..., 3] = np.where(mask, 255, 0).astype(np.uint8)
    return out


def make_emissive_amber(rgba: np.ndarray) -> np.ndarray:
    rgb = rgba[..., :3].astype(np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mask = (rgba[..., 3] > 0) & (r > 0.80) & (g > 0.52) & (b < 0.78) & ((r - b) > 0.24)
    em = np.zeros((rgba.shape[0], rgba.shape[1]), dtype=np.uint8)
    em[mask] = 255
    return em


def make_seamless_tile_x(rgba: np.ndarray, size: int) -> np.ndarray:
    """Scale trimmed block to size x size, keep overhanging top silhouette intact, make X seamless."""
    # Resize full opaque content squarely by cropping outer ragged edges slightly inward
    arr = premul_resize(Image.fromarray(rgba, "RGBA"), size + 6, size + 6)
    crop = arr[3:3 + size, 3:3 + size].copy()
    # Cross-fade left/right 4px columns in RGB for seamless horizontal repeat
    blend = crop.astype(np.float32)
    half_w = 5
    res = blend.copy()
    for i in range(half_w):
        t = i / half_w
        res[:, i, :3] = blend[:, size - half_w + i, :3] * (1 - t) + blend[:, i, :3] * t
        res[:, i, 3] = np.maximum(blend[:, size - half_w + i, 3], blend[:, i, 3])
    res_u8 = np.clip(res, 0, 255).astype(np.uint8)
    res_u8[..., 3] = 255
    # Top row gets organic rounded moss lip / dark outline cue via quantize without outer box border
    q = quantize_rgba(res_u8, alpha_thresh=128, add_outline=False)
    return q


def save_prop(name: str, cell_rgba: np.ndarray, target_h: int, add_outline: bool = True) -> dict:
    trimmed = trim_rgba(cell_rgba, pad=2)
    th, tw = trimmed.shape[:2]
    new_h = target_h
    new_w = max(8, int(round(tw * (target_h / th))))
    resized = premul_resize(Image.fromarray(trimmed, "RGBA"), new_w, new_h)
    pad = 2
    padded = np.zeros((new_h + pad * 2, new_w + pad * 2, 4), dtype=np.uint8)
    padded[pad:pad + new_h, pad:pad + new_w] = resized
    # Erode 1px of soft halo fringe before outline pass so NO pale/cyan halo pixels survive!
    from scipy.ndimage import binary_erosion
    a_bin = padded[..., 3] >= 195
    a_eroded = binary_erosion(a_bin, iterations=1) if a_bin.sum() > 200 else a_bin
    padded[..., 3] = np.where(a_eroded, 255, 0).astype(np.uint8)
    q = quantize_rgba(padded, alpha_thresh=128, add_outline=add_outline)
    Image.fromarray(q, "RGBA").save(OUT_DIR / f"{name}.png")
    Image.fromarray(make_obj_normal(q), "RGBA").save(OUT_DIR / f"{name}_n.png")
    Image.fromarray(make_emissive_amber(q), "L").save(OUT_DIR / f"{name}_e.png")

    qa = Image.fromarray(q, "RGBA").resize((q.shape[1] * 4, q.shape[0] * 4), Image.Resampling.NEAREST)
    bg = Image.new("RGBA", qa.size, (26, 36, 48, 255))
    bg.alpha_composite(qa)
    bg.save(QA_DIR / f"{name}_4x.png")

    ys, xs = np.where(q[..., 3] > 0)
    em = make_emissive_amber(q)
    eys, exs = np.where(em > 0)
    meta = {
        "file": f"assets/{name}.png",
        "normal": f"assets/{name}_n.png",
        "emissive": f"assets/{name}_e.png",
        "w": int(q.shape[1]),
        "h": int(q.shape[0]),
        "ax": int(q.shape[1] // 2),
        "ay": int(ys.max() + 1) if len(ys) else int(q.shape[0]),
    }
    if len(exs):
        meta["lightX"] = int(round(exs.mean()))
        meta["lightY"] = int(round(eys.mean()))
    print(f"OK prop {name}: {meta['w']}x{meta['h']} (ay={meta['ay']})")
    return meta


def build_tiles_and_props(sheet_path: pathlib.Path) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    sheet = Image.open(sheet_path)
    rgba = key_magenta(sheet)
    H, W = rgba.shape[:2]
    cw, ch = W // 3, H // 2
    cells = [
        [rgba[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw] for c in range(3)]
        for r in range(2)
    ]

    # Clean non-stretched 32x32 repeating earth & ruin tiles (+ clean ashlar & rare amber crack variants!)
    earth_raw = trim_rgba(cells[0][0], pad=0)
    ruin_raw = trim_rgba(cells[0][1], pad=0)
    # Use inset clean interior crop so outer ragged silhouettes never create sliced seam slivers
    eh, ew = earth_raw.shape[:2]
    rh, rw = ruin_raw.shape[:2]
    earth_core = earth_raw[int(eh * 0.08):int(eh * 0.92), int(ew * 0.10):int(ew * 0.90)]
    ruin_core = ruin_raw[int(rh * 0.08):int(rh * 0.92), int(rw * 0.08):int(rw * 0.92)]

    # Build 64x32 wide earth strip by pairing tile with mirrored twin so rocks/roots vary organically!
    e_a = premul_resize(Image.fromarray(earth_core, "RGBA"), 32, 32)
    e_a[..., 3] = 255
    e_b = np.fliplr(e_a).copy()
    earth_64 = np.hstack([e_a, e_b])
    earth_q = quantize_rgba(earth_64, alpha_thresh=128, add_outline=False)
    # Add crisp 1px dark soil/moss edge line at top (y=0) & dark shadow bevel directly under moss overhang!
    earth_tile = earth_q[:, :32].copy()
    earth_tile_b = earth_q[:, 32:].copy()
    # Clean organic earth fill: pure dark soil + pebbles mirrored cleanly (zero vertical stretching!)
    ef_src = np.vstack([earth_tile[14:30], earth_tile_b[14:30]])
    earth_fill_q = quantize_rgba(ef_src, alpha_thresh=128, add_outline=False)
    # Soften horizontal seam in fill by mirroring bottom strip cleanly
    earth_fill_q[0:2] = earth_fill_q[30:32]

    # Build clean ruin wall tile (suppress amber crack on clean variant so cracks appear sparingly!)
    ruin_crack = make_seamless_tile_x(ruin_core, 32)
    ruin_clean = ruin_crack.copy()
    # Replace glowing amber/orange crack pixels with surrounding cool slate stone color (#566770 / #3d4d5b)
    r_rgb = ruin_clean[..., :3].astype(np.float32) / 255.0
    crack_mask = (r_rgb[..., 0] > 0.42) & ((r_rgb[..., 0] - r_rgb[..., 2]) > 0.14)
    slate_mid = np.array(hex_to_rgb("#566770"), dtype=np.uint8)
    slate_dk = np.array(hex_to_rgb("#3d4d5b"), dtype=np.uint8)
    # Keep moss greens untouched, only swap warm amber seam crack pixels!
    is_amber = crack_mask & (r_rgb[..., 0] > r_rgb[..., 1] * 0.95)
    ruin_clean[is_amber, :3] = slate_dk
    # Smooth isolated replaced specks with neighbor slate_mid
    ys, xs = np.where(is_amber)
    for y, x in zip(ys, xs):
        if (x + y) % 3 != 0:
            ruin_clean[y, x, :3] = slate_mid
    ruin_fill_q = np.vstack([ruin_clean[14:30], np.fliplr(ruin_clean[14:30])])
    ruin_fill_q = quantize_rgba(ruin_fill_q, alpha_thresh=128, add_outline=False)

    # Save 32x32 clean top/fill earth & ruin tiles + rare glowing crack tile
    for name, arr in [
        ("tile_earth", earth_tile),
        ("tile_earth_b", earth_tile_b),
        ("tile_earth_fill", earth_fill_q),
        ("tile_ruin", ruin_clean),
        ("tile_ruin_crack", ruin_crack),
        ("tile_ruin_fill", ruin_fill_q),
    ]:
        Image.fromarray(arr, "RGBA").save(OUT_DIR / f"{name}.png")
        Image.fromarray(make_tile_normal(arr), "RGBA").save(OUT_DIR / f"{name}_n.png")
        Image.fromarray(make_emissive_amber(arr), "L").save(OUT_DIR / f"{name}_e.png")

    # Save 4x2 repeating QA preview strip for seam verification!
    strip = Image.new("RGBA", (32 * 4 * 4, 32 * 2 * 4), (20, 28, 38, 255))
    for i in range(4):
        top = earth_tile if i % 2 == 0 else earth_tile_b
        strip.paste(Image.fromarray(top).resize((128, 128), Image.Resampling.NEAREST), (i * 128, 0))
        strip.paste(Image.fromarray(earth_fill_q).resize((128, 128), Image.Resampling.NEAREST), (i * 128, 128))
    strip.save(QA_DIR / "tiles_earth_qa.png")
    rstrip = Image.new("RGBA", (32 * 4 * 4, 32 * 2 * 4), (20, 28, 38, 255))
    for i in range(4):
        top = ruin_crack if i == 1 else ruin_clean
        rstrip.paste(Image.fromarray(top).resize((128, 128), Image.Resampling.NEAREST), (i * 128, 0))
        rstrip.paste(Image.fromarray(ruin_fill_q).resize((128, 128), Image.Resampling.NEAREST), (i * 128, 128))
    rstrip.save(QA_DIR / "tiles_ruin_qa.png")

    # Save 4 crisp props
    props_meta = {
        "tile_earth": {"file": "assets/tile_earth.png", "normal": "assets/tile_earth_n.png", "emissive": "assets/tile_earth_e.png", "size": 32},
        "tile_earth_b": {"file": "assets/tile_earth_b.png", "normal": "assets/tile_earth_b_n.png", "emissive": "assets/tile_earth_b_e.png", "size": 32},
        "tile_earth_fill": {"file": "assets/tile_earth_fill.png", "normal": "assets/tile_earth_fill_n.png", "emissive": "assets/tile_earth_fill_e.png", "size": 32},
        "tile_ruin": {"file": "assets/tile_ruin.png", "normal": "assets/tile_ruin_n.png", "emissive": "assets/tile_ruin_e.png", "size": 32},
        "tile_ruin_crack": {"file": "assets/tile_ruin_crack.png", "normal": "assets/tile_ruin_crack_n.png", "emissive": "assets/tile_ruin_crack_e.png", "size": 32},
        "tile_ruin_fill": {"file": "assets/tile_ruin_fill.png", "normal": "assets/tile_ruin_fill_n.png", "emissive": "assets/tile_ruin_fill_e.png", "size": 32},
        "prop_lantern": save_prop("prop_lantern", cells[0][2], target_h=62),
        "prop_fence": save_prop("prop_fence", cells[1][0], target_h=28),
        "prop_boulder_sign": save_prop("prop_boulder_sign", cells[1][1], target_h=34),
        "prop_shrine": save_prop("prop_shrine", cells[1][2], target_h=64),
    }
    (OUT_DIR / "world_meta.json").write_text(json.dumps(props_meta, indent=2), encoding="utf-8")
    print("OK: built tiles & props + world_meta.json")


def build_bg_plate(bg_path: pathlib.Path, out_w: int = 480, out_h: int = 270) -> None:
    """Quantize flat-art dusk forest-ruin painting cleanly onto 480x270 locked palette + normal + emissive."""
    src = Image.open(bg_path).convert("RGB")
    sw, sh = src.size
    # Cover-crop to exact 16:9
    target_ar = out_w / out_h
    if sw / sh > target_ar:
        nw = int(round(sh * target_ar))
        x0 = (sw - nw) // 2
        src = src.crop((x0, 0, x0 + nw, sh))
    else:
        nh = int(round(sw / target_ar))
        y0 = (sh - nh) // 2
        src = src.crop((0, y0, sw, y0 + nh))

    # Downsample to 480x270 using crisp BOX area resampling, then snap to locked dusk palette!
    small = src.resize((out_w, out_h), Image.Resampling.BOX)
    rgb = np.asarray(small, dtype=np.float32) / 255.0
    # Gentle cool atmospheric contrast pull so foreground characters POP cleanly
    rgb = np.clip(rgb * np.array([0.86, 0.90, 0.94], dtype=np.float32) * 0.92, 0.0, 1.0)
    lab = srgb_to_oklab(rgb)
    dists = np.sum((lab.reshape(-1, 3)[:, None, :] - PAL_LAB[None, :, :]) ** 2, axis=-1)
    idx = np.argmin(dists, axis=-1).reshape(out_h, out_w)
    # 1-pass majority cleanup for clean paper-cut hi-bit clusters (preserves bright amber accents!)
    from scipy.ndimage import median_filter
    q_rgb = (PAL_RGB[idx] * 255.0).round().astype(np.uint8)
    # Keep tiny glowing sparks/amber highlights un-blurred
    lum = rgb[..., 0] * 0.3 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11
    warm = (rgb[..., 0] - rgb[..., 2]) > 0.25
    smoothed = np.stack([median_filter(q_rgb[..., c], size=3) for c in range(3)], axis=-1)
    final = np.where((warm & (lum > 0.45))[..., None], q_rgb, smoothed)

    Image.fromarray(final, "RGB").save(OUT_DIR / "bg_dusk_ruins.png")

    # Background normal map (subtle multi-scale relief for dynamic lantern/slash bounce!)
    fl = final.astype(np.float32) / 255.0
    lum2 = 0.299 * fl[..., 0] + 0.587 * fl[..., 1] + 0.114 * fl[..., 2]
    h = gaussian_filter(lum2, sigma=0.9) * 0.65 + gaussian_filter(lum2, sigma=3.0) * 0.35
    dx = sobel(h, axis=1) * 3.0
    dy = sobel(h, axis=0) * 3.0
    nx, ny, nz = -dx, dy, np.ones_like(dx)
    nlen = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    n_rgb = np.stack([(nx / nlen * 0.5 + 0.5) * 255, (ny / nlen * 0.5 + 0.5) * 255, (nz / nlen * 0.5 + 0.5) * 255], axis=-1)
    Image.fromarray(np.clip(n_rgb, 0, 255).astype(np.uint8), "RGB").save(OUT_DIR / "bg_dusk_ruins_n.png")

    # Emissive mask for glowing amber crystals / warm shafts in background
    r, g, b = fl[..., 0], fl[..., 1], fl[..., 2]
    em_mask = (r > 0.80) & (g > 0.52) & ((r - b) > 0.30)
    em = gaussian_filter(em_mask.astype(np.float32), sigma=0.8) * 255
    Image.fromarray(np.clip(em, 0, 255).astype(np.uint8), "L").save(OUT_DIR / "bg_dusk_ruins_e.png")

    Image.fromarray(final, "RGB").resize((out_w * 2, out_h * 2), Image.Resampling.NEAREST).save(QA_DIR / "bg_dusk_ruins_2x.png")
    print(f"OK bg plate: {out_w}x{out_h}")


if __name__ == "__main__":
    mode = sys.argv[1]
    path = pathlib.Path(sys.argv[2])
    if mode == "props":
        build_tiles_and_props(path)
    elif mode == "bg":
        build_bg_plate(path)
