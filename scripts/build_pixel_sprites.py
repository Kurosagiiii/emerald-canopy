#!/usr/bin/env python3
"""Convert THORNVOW RGBA sprite strips into crisp, zero-mixel hi-bit pixel art + normal maps.

Pipeline per strip (preserves exact frame count & bottom-center anchor registration):
  1. Premultiplied LANCZOS downscale to target pixel height (uniform across all strips per character).
  2. Binary alpha snap (alpha >= threshold -> 255, else 0).
  3. Quantize RGB in perceptual OKLab-like weighted space to the locked THORNVOW 36-color dusk palette.
  4. Optional 1px chromatic dark outline (#0b0e18) around opaque silhouette (Blasphemous/Celeste pop!).
  5. Lone-pixel despeckle cleanup.
  6. Generate matching 1:1 OpenGL tangent-space normal map (EDT rounded bevel + luminance detail).
  7. Emit crisp @4x nearest contact sheet for visual QA.
"""
from __future__ import annotations

import json
import pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, sobel

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC_ASSETS = ROOT / "demo" / "assets"
OUT_DIR = ROOT / "demo-pixel" / "assets"
QA_DIR = ROOT / "demo-pixel" / "qa"

# Locked THORNVOW Dusk 36-color palette (cool midnight-indigo shadows, slate ruin stone,
# sage/emerald moss, warm bark, glowing molten amber, arcane blade cyan, bone & crimson)
PALETTE_HEX = [
    # Outlines & midnight indigo shadows
    "#0b0e18", "#141a29", "#1e273a", "#2b384d",
    # Weathered limestone & slate rock
    "#3d4d5b", "#566770", "#768789", "#9ba8a3", "#c4ccb8",
    # Forest emerald / teal / moss
    "#0f2625", "#193c34", "#275942", "#3d7a4c", "#5fa352", "#8bc762", "#bcdb7c",
    # Warm soil / ironwood bark / leather
    "#211512", "#36221b", "#523526", "#744c33", "#9b6b45", "#c29262",
    # Molten amber / lantern fire / gold
    "#5c2212", "#963c18", "#cf6a20", "#f29e2e", "#ffd45c", "#fff3b8",
    # Arcane blade / Riposte cyan
    "#183c54", "#2a6980", "#4ea8ba", "#88e0e6", "#d6fbff",
    # Bone / peach skin / crimson danger
    "#e8c3a0", "#d4b898", "#d94638",
]


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL_RGB = np.array([hex_to_rgb(h) for h in PALETTE_HEX], dtype=np.float32) / 255.0


def srgb_to_oklab(rgb: np.ndarray) -> np.ndarray:
    """Vectorized sRGB [0..1] -> OKLab conversion for accurate pixel quantization."""
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    r, g, b = lin[..., 0], lin[..., 1], lin[..., 2]
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = np.cbrt(np.maximum(l, 0.0)), np.cbrt(np.maximum(m, 0.0)), np.cbrt(np.maximum(s, 0.0))
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    bb = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return np.stack([L, a, bb], axis=-1)


PAL_LAB = srgb_to_oklab(PAL_RGB)


def quantize_rgba(arr: np.ndarray, alpha_thresh: int = 108, add_outline: bool = True) -> np.ndarray:
    """Snap RGBA [H,W,4] uint8 to locked palette + binary alpha + optional 1px chromatic outline."""
    alpha = arr[..., 3]
    mask = alpha >= alpha_thresh
    rgb = arr[..., :3].astype(np.float32) / 255.0
    lab = srgb_to_oklab(rgb)
    h, w = mask.shape
    flat = lab.reshape(-1, 3)
    dists = np.sum((flat[:, None, :] - PAL_LAB[None, :, :]) ** 2, axis=-1)
    idx = np.argmin(dists, axis=-1).reshape(h, w)
    out_rgb = (PAL_RGB[idx] * 255.0).round().astype(np.uint8)

    # Remove isolated 1px noise specs outside body mass
    from scipy.ndimage import convolve
    k = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=np.int32)
    nbr = convolve(mask.astype(np.int32), k, mode="constant", cval=0)
    mask = mask & (nbr >= 1)

    if add_outline:
        # 4-neighbor chromatic dark slate-indigo outline
        struct = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], dtype=bool)
        # Pad by 1 px cleanly? Caller ensures padding margin already!
        dil = binary_dilation(mask, structure=struct)
        ring = dil & (~mask)
        outline_rgb = np.array(hex_to_rgb("#0b0e18"), dtype=np.uint8)
        out_rgb[ring] = outline_rgb
        final_mask = mask | ring
    else:
        final_mask = mask

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[final_mask, :3] = out_rgb[final_mask]
    out[final_mask, 3] = 255
    return out


def premul_resize(img: Image.Image, new_w: int, new_h: int) -> np.ndarray:
    arr = np.asarray(img.convert("RGBA"), dtype=np.float32)
    a = arr[..., 3:4] / 255.0
    pm = np.concatenate([arr[..., :3] * a, arr[..., 3:4]], axis=-1)
    pm_img = Image.fromarray(np.clip(pm, 0, 255).astype(np.uint8), "RGBA").resize((new_w, new_h), Image.Resampling.LANCZOS)
    pm_out = np.asarray(pm_img, dtype=np.float32)
    ao = np.maximum(pm_out[..., 3:4] / 255.0, 1e-5)
    rgb = np.where(pm_out[..., 3:4] > 0, np.clip(pm_out[..., :3] / ao, 0, 255), 0.0)
    return np.concatenate([rgb, pm_out[..., 3:4]], axis=-1).astype(np.uint8)


def make_normal_sheet(rgba_sheet: np.ndarray, frames: int) -> np.ndarray:
    """OpenGL tangent-space (+Y up) 1:1 pixel normal map for WebGL2 lantern & slash lighting."""
    h, w, _ = rgba_sheet.shape
    fw = w // frames
    out = np.zeros((h, w, 4), dtype=np.uint8)
    for fi in range(frames):
        sub = rgba_sheet[:, fi * fw:(fi + 1) * fw, :]
        mask = sub[..., 3] > 0
        rgb = sub[..., :3].astype(np.float32) / 255.0
        lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
        dist = distance_transform_edt(mask).astype(np.float32)
        dome = np.sqrt(np.clip(dist / 7.5, 0.0, 1.0))
        dome = gaussian_filter(dome, sigma=0.75)
        height = dome * 0.72 + lum * mask * 0.28
        dx = sobel(height, axis=1) * 2.2
        dy = sobel(height, axis=0) * 2.2
        nx, ny, nz = -dx, dy, np.ones_like(dx)
        nlen = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
        blk = np.zeros_like(sub)
        blk[..., 0] = np.where(mask, np.clip((nx / nlen * 0.5 + 0.5) * 255, 0, 255), 128).astype(np.uint8)
        blk[..., 1] = np.where(mask, np.clip((ny / nlen * 0.5 + 0.5) * 255, 0, 255), 128).astype(np.uint8)
        blk[..., 2] = np.where(mask, np.clip((nz / nlen * 0.5 + 0.5) * 255, 0, 255), 255).astype(np.uint8)
        blk[..., 3] = np.where(mask, 255, 0).astype(np.uint8)
        out[:, fi * fw:(fi + 1) * fw, :] = blk
    return out


def convert_strip(name: str, src_name: str, frames: int, src_ax: int, src_ay: int, scale: float, pad: int = 2) -> dict:
    src = Image.open(SRC_ASSETS / src_name).convert("RGBA")
    sw, sh = src.size
    sfw = sw // frames
    nw = max(12, int(round(sfw * scale)))
    nh = max(12, int(round(sh * scale)))
    cw, ch = nw + pad * 2, nh + pad * 2
    sheet = np.zeros((ch, cw * frames, 4), dtype=np.uint8)
    for fi in range(frames):
        crop = src.crop((fi * sfw, 0, (fi + 1) * sfw, sh))
        resized = premul_resize(crop, nw, nh)
        padded = np.zeros((ch, cw, 4), dtype=np.uint8)
        padded[pad:pad + nh, pad:pad + nw] = resized
        sheet[:, fi * cw:(fi + 1) * cw] = quantize_rgba(padded, alpha_thresh=104, add_outline=True)

    out_png = OUT_DIR / f"{name}.png"
    out_n = OUT_DIR / f"{name}_n.png"
    Image.fromarray(sheet, "RGBA").save(out_png)
    Image.fromarray(make_normal_sheet(sheet, frames), "RGBA").save(out_n)

    # Save @4x nearest QA sheet
    qa = Image.fromarray(sheet, "RGBA").resize((cw * frames * 4, ch * 4), Image.Resampling.NEAREST)
    bg = Image.new("RGBA", qa.size, (26, 36, 48, 255))
    bg.alpha_composite(qa)
    bg.save(QA_DIR / f"{name}_4x.png")

    meta = {
        "file": f"assets/{name}.png",
        "normal": f"assets/{name}_n.png",
        "frames": frames,
        "fw": cw,
        "fh": ch,
        "ax": int(round(src_ax * scale)) + pad,
        "ay": int(round(src_ay * scale)) + pad,
    }
    print(f"OK {name}: {cw}x{ch} x {frames}f (ax={meta['ax']}, ay={meta['ay']})")
    return meta


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    # Uniform hero scale (~48px tall body on 480x270 canvas = 17.8% screen height!)
    hero_scale = 0.205
    goblin_scale = 0.215
    slime_scale = 0.22
    manifest = {
        "palette": PALETTE_HEX,
        "hero_idle": convert_strip("hero_idle", "elf_sword.png", 1, 51, 256, hero_scale),
        "hero_run": convert_strip("hero_run", "elf_sword_run.png", 4, 130, 269, hero_scale),
        "hero_combo": convert_strip("hero_combo", "elf_sword_combo.png", 4, 171, 274, hero_scale),
        "hero_air": convert_strip("hero_air", "elf_sword_air.png", 4, 118, 282, hero_scale),
        "goblin_atk": convert_strip("goblin_atk", "bark_goblin_attack.png", 4, 182, 208, goblin_scale),
        "slime_atk": convert_strip("slime_atk", "briar_slime_attack.png", 4, 76, 104, slime_scale),
    }
    (OUT_DIR / "sprites_meta.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("OK: wrote sprites_meta.json")


if __name__ == "__main__":
    main()
