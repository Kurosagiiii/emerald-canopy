#!/usr/bin/env python3
"""Key, despill, slice (with zero-alpha valley fallback), anchor-align, and pack
Act II Zone 6 (The Drowned Reliquary) 2x2 #FF00FF sprite sheets into horizontal 4-frame strips
in demo/assets/ + master stills + HD previews + QA contact sheet."""
from __future__ import annotations

import json
import pathlib
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parent.parent
ART_Z6 = ROOT / "art" / "z6"
ASSETS = ROOT / "demo" / "assets"
HD_DIR = ASSETS / "hd"


def key_magenta_rgba(rgb: np.ndarray) -> np.ndarray:
    f = rgb.astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    corners = np.concatenate([
        f[:24, :24].reshape(-1, 3),
        f[:24, -24:].reshape(-1, 3),
        f[-24:, :24].reshape(-1, 3),
        f[-24:, -24:].reshape(-1, 3),
    ], axis=0)
    kr, kg, kb = [float(x) for x in np.median(corners, axis=0)]
    mag_ex = np.minimum(r - g, b - g)
    dist = np.sqrt((r - kr) ** 2 + (g - kg) ** 2 + (b - kb) ** 2)
    bg_hard = (mag_ex > 110.0) & (dist < 150.0)
    alpha = 1.0 - np.clip((mag_ex - 22.0) / (125.0 - 22.0), 0.0, 1.0)
    alpha[bg_hard] = 0.0
    alpha[mag_ex < 18.0] = 1.0
    near_bg = ndimage.binary_dilation(alpha < 0.05, iterations=3)
    fringe = near_bg & (mag_ex > 12.0) & (r > g + 10) & (b > g + 10)
    alpha = np.where(fringe, np.minimum(alpha, 1.0 - np.clip((mag_ex - 10.0) / 55.0, 0.0, 1.0)), alpha)

    mask = alpha > 0.12
    lbl, n = ndimage.label(mask)
    if n > 1:
        sizes = ndimage.sum(mask, lbl, range(1, n + 1))
        keep = np.zeros(n + 1, dtype=bool)
        for i, s in enumerate(sizes, 1):
            if s >= 24:
                keep[i] = True
        alpha[~keep[lbl]] = 0.0

    out = f.copy()
    spill = (r > g) & (b > g) & (alpha > 0.0)
    inv_a = np.clip(alpha, 0.18, 1.0)
    unmix = near_bg & (alpha < 0.99) & (alpha > 0.01) & spill
    if np.any(unmix):
        for ch, kc in enumerate((kr, kg, kb)):
            c = out[..., ch]
            out[..., ch] = np.where(unmix, np.clip((c - (1.0 - alpha) * kc) / inv_a, 0.0, 255.0), c)

    r2, g2, b2 = out[..., 0], out[..., 1], out[..., 2]
    m_cast = near_bg & (r2 > g2 + 4.0) & (b2 > g2 + 4.0) & (alpha > 0.0)
    if np.any(m_cast):
        cap = g2 + 4.0
        strength = np.clip((np.minimum(r2 - g2, b2 - g2) - 4.0) / 40.0, 0.0, 1.0)
        out[..., 0] = np.where(m_cast, r2 * (1.0 - strength) + np.minimum(r2, cap) * strength, r2)
        out[..., 2] = np.where(m_cast, b2 * (1.0 - strength) + np.minimum(b2, cap) * strength, b2)

    strong_m = (r2 > g2 + 16.0) & (b2 > g2 + 16.0) & (alpha > 0.0)
    if np.any(strong_m):
        out[..., 0] = np.where(strong_m, np.minimum(out[..., 0], g2 + 12.0), out[..., 0])
        out[..., 2] = np.where(strong_m, np.minimum(out[..., 2], g2 + 12.0), out[..., 2])
        very_m = mag_ex > 65.0
        out[..., 0] = np.where(very_m, 0.0, out[..., 0])
        out[..., 2] = np.where(very_m, 0.0, out[..., 2])

    rgba = np.zeros((*rgb.shape[:2], 4), dtype=np.uint8)
    rgba[..., :3] = np.clip(np.round(out), 0, 255).astype(np.uint8)
    rgba[..., 3] = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)
    rgba[rgba[..., 3] == 0, :3] = 0
    return rgba


def find_valley_split(proj: np.ndarray, nominal: int, search_rad: int = 160) -> int:
    lo = max(0, nominal - search_rad)
    hi = min(len(proj), nominal + search_rad)
    window = proj[lo:hi]
    min_val = int(window.min())
    candidates = np.where(window == min_val)[0]
    best = lo + int(candidates[len(candidates) // 2])
    return best


def slice_quadrants_smart(im: np.ndarray) -> tuple[list[np.ndarray], list[int]]:
    h, w = im.shape[:2]
    solid = im[..., 3] > 64
    row_sum = solid.sum(axis=1)
    my = find_valley_split(row_sum, h // 2, 180)
    top_col = solid[:my].sum(axis=0)
    bot_col = solid[my:].sum(axis=0)
    mx_t = find_valley_split(top_col, w // 2, 180)
    mx_b = find_valley_split(bot_col, w // 2, 180)
    quads = [
        im[:my, :mx_t].copy(),
        im[:my, mx_t:].copy(),
        im[my:, :mx_b].copy(),
        im[my:, mx_b:].copy(),
    ]
    cross = [int(row_sum[my]), int(top_col[mx_t]), int(bot_col[mx_b])]
    return quads, cross


def premul_resize(crop: np.ndarray, scale: float) -> np.ndarray:
    cf = crop.astype(np.float32)
    af = cf[..., 3:4] / 255.0
    cf[..., :3] *= af
    nw = max(1, int(round(crop.shape[1] * scale)))
    nh = max(1, int(round(crop.shape[0] * scale)))
    sr = np.array(Image.fromarray(np.clip(cf[..., :3], 0, 255).astype(np.uint8), "RGB").resize((nw, nh), Image.LANCZOS), dtype=np.float32)
    sa = np.array(Image.fromarray(crop[..., 3], "L").resize((nw, nh), Image.LANCZOS), dtype=np.float32)
    saf = np.clip(sa[..., None] / 255.0, 1e-4, 1.0)
    sr = np.where(sa[..., None] > 1, np.clip(sr / saf, 0, 255), 0)
    out = np.zeros((nh, nw, 4), dtype=np.uint8)
    out[..., :3] = np.round(sr).astype(np.uint8)
    out[..., 3] = np.round(sa).astype(np.uint8)
    return out


def pack_mob(name: str, target_h: int, flying: bool = False, out_strip_name: str | None = None, write_master: bool = True) -> tuple[np.ndarray, dict]:
    raw_path = ART_Z6 / name / "raw-sheet.jpg"
    raw = np.array(Image.open(raw_path).convert("RGB"))
    keyed = key_magenta_rgba(raw)
    quads, cross = slice_quadrants_smart(keyed)

    # Measure all 4 frames; use frame 3 (idle vigil stance) height to lock consistent world scale!
    bboxes = []
    for q in quads:
        ys, xs = np.where(q[..., 3] > 128)
        bboxes.append((int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())))
    idle_h = bboxes[3][3] - bboxes[3][1] + 1
    scale = target_h / float(idle_h)

    scaled = []
    anchors = []
    for i, (q, (x0, y0, x1, y1)) in enumerate(zip(quads, bboxes)):
        pad = 6
        cy0, cy1 = max(0, y0 - pad), min(q.shape[0], y1 + pad + 1)
        cx0, cx1 = max(0, x0 - pad), min(q.shape[1], x1 + pad + 1)
        sq = premul_resize(q[cy0:cy1, cx0:cx1], scale)
        ys, xs = np.where(sq[..., 3] > 128)
        # Body centroid X (weighted toward core torso/base so lunging censer/bell doesn't pop body X!)
        h_s = int(ys.max() - ys.min() + 1)
        if flying:
            ax_l = float(np.median(xs))
        else:
            # Lower 40% stance center keeps planted feet steady during attack swings
            foot_band = sq[int(ys.max() - h_s * 0.42):int(ys.max() + 1), :, 3] > 128
            _, fxs = np.where(foot_band)
            ax_l = float(np.median(fxs)) if len(fxs) > 30 else float(np.median(xs))
        ay_l = int(ys.max()) + 1
        scaled.append(sq)
        anchors.append((ax_l, ay_l, sq.shape[1], sq.shape[0]))

    pad_x, pad_top, pad_bot = 8, 8, 10
    max_l = max(int(np.ceil(a[0])) for a in anchors)
    max_r = max(int(np.ceil(a[2] - a[0])) for a in anchors)
    max_a = max(a[1] for a in anchors)
    fw = max_l + max_r + pad_x * 2
    fh = max_a + pad_top + pad_bot
    ax = max_l + pad_x
    ay = max_a + pad_top

    strip = np.zeros((fh, fw * 4, 4), dtype=np.uint8)
    for i, (sq, (ax_l, ay_l, nw, nh)) in enumerate(zip(scaled, anchors)):
        px = i * fw + int(round(ax - ax_l))
        py = int(round(ay - ay_l))
        dx0, dy0 = max(i * fw, px), max(0, py)
        sx0, sy0 = dx0 - px, dy0 - py
        cw = min(nw - sx0, (i + 1) * fw - dx0)
        ch = min(nh - sy0, fh - dy0)
        strip[dy0:dy0 + ch, dx0:dx0 + cw] = sq[sy0:sy0 + ch, sx0:sx0 + cw]

    strip_file = out_strip_name or f"{name}_attack.png"
    out_strip = ASSETS / strip_file
    Image.fromarray(strip, "RGBA").save(out_strip, optimize=True)

    # Also save idle master PNG (f3) + 1024x1024 HD Codex preview if requested
    if write_master:
        f3_raw = quads[3]
        x0, y0, x1, y1 = bboxes[3]
        crop3 = f3_raw[max(0, y0 - 8):min(f3_raw.shape[0], y1 + 9), max(0, x0 - 8):min(f3_raw.shape[1], x1 + 9)]
        # Runtime still matching target_h
        m_img = premul_resize(crop3, target_h / float(y1 - y0 + 1))
        Image.fromarray(m_img, "RGBA").save(ASSETS / f"{name}.png", optimize=True)
        # HD 1024x1024 padded square for [Z] Inspector / [L] Codex
        hd_scale = 820.0 / float(max(crop3.shape[0], crop3.shape[1]))
        hd_fg = premul_resize(crop3, hd_scale)
        hd_canvas = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
        hd_canvas.paste(Image.fromarray(hd_fg, "RGBA"), ((1024 - hd_fg.shape[1]) // 2, (1024 - hd_fg.shape[0]) // 2))
        HD_DIR.mkdir(parents=True, exist_ok=True)
        hd_canvas.save(HD_DIR / f"{name}.png", optimize=True)

    sa = strip[..., 3] > 64
    sr, sg, sb = strip[..., 0].astype(int), strip[..., 1].astype(int), strip[..., 2].astype(int)
    mag_leak = int(np.sum(sa & (sr > sg + 30) & (sb > sg + 30)))
    meta = {
        "name": name,
        "url": f"assets/{strip_file}",
        "fw": fw, "fh": fh, "ax": ax, "ay": ay,
        "scale": round(scale, 4),
        "valley_cross": cross,
        "magenta_leak_px": mag_leak,
        "strip_kb": round(out_strip.stat().st_size / 1024.0, 1),
    }
    print(json.dumps(meta))
    return strip, meta


def main() -> None:
    specs = [
        ("choir_thrall", 216, False, None, True),
        ("bell_wisp", 168, True, None, True),
        ("barnacle_husk", 276, False, None, True),
        ("sister_mirelle_slam", 384, True, "sister_mirelle_slam.png", False),
    ]
    results = []
    for name, th, fl, osn, wm in specs:
        p = ART_Z6 / name / "raw-sheet.jpg"
        if not p.exists():
            print(f"SKIP missing {p}")
            continue
        results.append(pack_mob(name, th, flying=fl, out_strip_name=osn, write_master=wm))

    if not results:
        return
    cw, ch = 460, 440
    canvas = Image.new("RGBA", (cw * 4, ch * len(results) * 2), (16, 24, 28, 255))
    draw = ImageDraw.Draw(canvas)
    for ri, (strip, meta) in enumerate(results):
        fw, fh, ax, ay = meta["fw"], meta["fh"], meta["ax"], meta["ay"]
        for mi, bg in enumerate([(16, 24, 28, 255), (220, 228, 232, 255)]):
            oy = (ri * 2 + mi) * ch
            gy = oy + ch - 34
            draw.rectangle([0, oy, cw * 4, oy + ch], fill=bg)
            draw.line([(0, gy), (cw * 4, gy)], fill=(70, 240, 240), width=2)
            for f in range(4):
                cx = f * cw + cw // 2
                fr = Image.fromarray(strip[:, f * fw:(f + 1) * fw], "RGBA")
                canvas.alpha_composite(fr, (cx - ax, gy - ay))
                draw.line([(cx, oy + 8), (cx, oy + ch - 8)], fill=(255, 80, 80), width=1)
                draw.text((f * cw + 8, oy + 6), f"{meta['name']} f{f}", fill=(255, 220, 120) if mi == 0 else (20, 30, 40))
    qa = ART_Z6 / "z6_sprites_qa.png"
    canvas.convert("RGB").save(qa)
    print(f"Saved QA sheet: {qa} ({canvas.size})")


if __name__ == "__main__":
    main()
