#!/usr/bin/env python3
"""Key, despill, slice, anchor-align, and pack the 3 Flow 2x2 idle_alt sprite sheets
into horizontal 4-frame RGBA strips in demo/assets/ + generate a QA comparison sheet."""

from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(r"f:\Game Dev")
ACTIONS = ROOT / "art" / "actions"
OUT_ASSETS = ROOT / "demo" / "assets"


def key_magenta_rgba(rgb: np.ndarray, bowstring_protect: bool = False) -> np.ndarray:
    """Spill-free chroma key for JPEG-compressed flat #FF00FF backgrounds.
    Preserves warm gold/brown tones (R>G>B), dark outlines, silver blades, and thin bowstrings.
    """
    f = rgb.astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]

    # Sample actual background key from the 4 corners
    corners = np.concatenate([
        f[:24, :24].reshape(-1, 3),
        f[:24, -24:].reshape(-1, 3),
        f[-24:, :24].reshape(-1, 3),
        f[-24:, -24:].reshape(-1, 3),
    ], axis=0)
    key = np.median(corners, axis=0)
    kr, kg, kb = float(key[0]), float(key[1]), float(key[2])

    # True magenta excess: both R and B exceed G significantly
    mag_ex = np.minimum(r - g, b - g)
    # Distance to measured key color
    dist = np.sqrt((r - kr) ** 2 + (g - kg) ** 2 + (b - kb) ** 2)

    # Hard background vs hard foreground thresholds
    # Bowstrings/silver edges mixed with magenta have lower mag_ex and higher dist
    bg_hard = (mag_ex > 115.0) & (dist < 145.0)
    if bowstring_protect:
        # Thin grey bowstrings blended with magenta JPEG compression have g > 65 or lower saturation
        bg_soft_lo, bg_soft_hi = 28.0, 125.0
    else:
        bg_soft_lo, bg_soft_hi = 22.0, 125.0

    # Smooth alpha ramp from magenta excess
    alpha_from_mag = 1.0 - np.clip((mag_ex - bg_soft_lo) / (bg_soft_hi - bg_soft_lo), 0.0, 1.0)
    alpha = alpha_from_mag.copy()
    alpha[bg_hard] = 0.0

    # Keep interior non-magenta pixels strictly opaque
    # (No pink/magenta exists on any of our 3 characters, bench, or book!)
    alpha[mag_ex < 18.0] = 1.0

    # Extra safeguard: remove tiny JPEG magenta halos strictly adjacent to bg
    near_bg = ndimage.binary_dilation(alpha < 0.05, iterations=3)
    # Within 3px of transparent bg, knock down faint magenta fringe
    fringe = near_bg & (mag_ex > 12.0) & (r > g + 10) & (b > g + 10)
    alpha = np.where(fringe, np.minimum(alpha, 1.0 - np.clip((mag_ex - 10.0) / 55.0, 0.0, 1.0)), alpha)

    # Remove tiny isolated alpha specks (< 25 px) outside main foreground
    # Wait: keep bowstring even if faint (use connectivity threshold 12)
    mask = alpha > 0.12
    lbl, n = ndimage.label(mask)
    if n > 1:
        sizes = ndimage.sum(mask, lbl, range(1, n + 1))
        keep = np.zeros(n + 1, dtype=bool)
        for i, s in enumerate(sizes, 1):
            if s >= 20:
                keep[i] = True
        drop = ~keep[lbl]
        alpha[drop] = 0.0

    # True magenta despill: ONLY touch pixels where BOTH R and B exceed G (purple/pink cast)
    # Never alter golden hair, brown leather, skin, or emerald cloth (where G >= B).
    out = f.copy()
    spill_mask = (r > g) & (b > g) & (alpha > 0.0)
    # Un-mix against pure magenta background for semi-transparent edge pixels first
    inv_a = np.clip(alpha, 0.18, 1.0)
    unmix_edge = near_bg & (alpha < 0.99) & (alpha > 0.01) & spill_mask
    if np.any(unmix_edge):
        for ch, kc in enumerate((kr, kg, kb)):
            c = out[..., ch]
            c_un = (c - (1.0 - alpha) * kc) / inv_a
            out[..., ch] = np.where(unmix_edge, np.clip(c_un, 0.0, 255.0), c)

    # Suppress remaining purple/magenta cast on edge pixels
    r2, g2, b2 = out[..., 0], out[..., 1], out[..., 2]
    m_cast = near_bg & (r2 > g2 + 4.0) & (b2 > g2 + 4.0) & (alpha > 0.0)
    if np.any(m_cast):
        cap = g2 + 4.0
        # Pull R and B smoothly down toward G for neutral dark outlines / silver blade / bowstring
        strength = np.clip((np.minimum(r2 - g2, b2 - g2) - 4.0) / 40.0, 0.0, 1.0)
        out[..., 0] = np.where(m_cast, r2 * (1.0 - strength) + np.minimum(r2, cap) * strength, r2)
        out[..., 2] = np.where(m_cast, b2 * (1.0 - strength) + np.minimum(b2, cap) * strength, b2)

    # Also clean interior faint purple bleed on thin lines (like between bowstring and sky)
    strong_m = (r2 > g2 + 16.0) & (b2 > g2 + 16.0) & (alpha > 0.0)
    if np.any(strong_m):
        # For desaturated/thin lines with strong magenta tint, push toward neutral luminance
        mid = np.minimum(g2, (r2 + b2) * 0.25)
        out[..., 0] = np.where(strong_m, np.minimum(out[..., 0], g2 + 12.0), out[..., 0])
        out[..., 2] = np.where(strong_m, np.minimum(out[..., 2], g2 + 12.0), out[..., 2])
        # Zero residual bright magenta pixels inside enclosed dark gaps
        very_m = (mag_ex > 65.0)
        out[..., 0] = np.where(very_m, 0.0, out[..., 0])
        out[..., 2] = np.where(very_m, 0.0, out[..., 2])

    rgba = np.zeros((*rgb.shape[:2], 4), dtype=np.uint8)
    rgba[..., :3] = np.clip(np.round(out), 0, 255).astype(np.uint8)
    rgba[..., 3] = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)
    # Fully clear RGB where alpha == 0
    rgba[rgba[..., 3] == 0, :3] = 0
    return rgba


def slice_quadrants(im: np.ndarray):
    h, w = im.shape[:2]
    mx, my = w // 2, h // 2
    # Check zero crossing pixels along divider lines
    row_cross = int(np.sum(im[my - 1:my + 2, :, 3] > 128))
    col_cross = int(np.sum(im[:, mx - 1:mx + 2, 3] > 128))
    quads = [
        im[:my, :mx].copy(),
        im[:my, mx:].copy(),
        im[my:, :mx].copy(),
        im[my:, mx:].copy(),
    ]
    return quads, (row_cross, col_cross)


def crop_and_measure_pose(q: np.ndarray, head_x_hint: float = None):
    ys, xs = np.where(q[..., 3] > 128)
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    h = y1 - y0 + 1
    w = x1 - x0 + 1

    # Measure head/hair crown center X (using top 2%..22% of character height where golden hair lives,
    # filtered to golden/skin tones so tall bow limb tip doesn't skew head centroid!)
    sub = q[y0:y0 + int(h * 0.28), x0:x1 + 1]
    a = sub[..., 3] > 128
    r, g, b = sub[..., 0].astype(int), sub[..., 1].astype(int), sub[..., 2].astype(int)
    # Golden hair / warm skin mask: R > 120, R > G, G > B
    warm = a & (r > 120) & (r > g - 5) & (g > b + 20)
    if np.sum(warm) > 120:
        wys, wxs = np.where(warm)
        head_top = y0 + int(wys.min())
        head_cx = x0 + float(np.median(wxs))
        head_bot = y0 + int(wys.max())
    else:
        head_top = y0
        head_cx = float((x0 + x1) * 0.5)
        head_bot = y0 + int(h * 0.20)

    # Measure stance/boot center X (bottom 6% of solid pixels)
    boot_band = q[max(y0, y1 - int(h * 0.08)):y1 + 1, x0:x1 + 1, 3] > 128
    bys, bxs = np.where(boot_band)
    boot_cx = x0 + float(np.median(bxs))

    # Grounded baseline y1 (bottom opaque pixel)
    return {
        "bbox": (x0, y0, x1, y1),
        "w": w, "h": h,
        "head_top": head_top,
        "head_bot": head_bot,
        "head_h": head_bot - head_top + 1,
        "head_cx": head_cx,
        "boot_cx": boot_cx,
        "bot_y": y1,
    }


def measure_ref_head_height(path: Path) -> dict:
    im = np.array(Image.open(path).convert("RGBA"))
    ys, xs = np.where(im[..., 3] > 128)
    y0, y1 = int(ys.min()), int(ys.max())
    h = y1 - y0 + 1
    sub = im[y0:y0 + int(h * 0.28)]
    a = sub[..., 3] > 128
    r, g, b = sub[..., 0].astype(int), sub[..., 1].astype(int), sub[..., 2].astype(int)
    warm = a & (r > 120) & (r > g - 5) & (g > b + 20)
    wys, wxs = np.where(warm)
    return {
        "total_h": h,
        "head_top": y0 + int(wys.min()),
        "head_bot": y0 + int(wys.max()),
        "head_h": int(wys.max() - wys.min() + 1),
        "head_cx": float(np.median(wxs)),
    }


def pack_class(cls_name: str, scale_mode: str, bowstring_protect: bool = False):
    raw_path = ACTIONS / f"elf_{cls_name}_idle_alt" / "raw-sheet.jpg"
    ref_path = OUT_ASSETS / f"elf_{cls_name}.png"
    out_path = OUT_ASSETS / f"elf_{cls_name}_idle_alt.png"

    raw = np.array(Image.open(raw_path).convert("RGB"))
    keyed = key_magenta_rgba(raw, bowstring_protect=bowstring_protect)
    quads, cross = slice_quadrants(keyed)
    if cross != (0, 0):
        print(f"WARN {cls_name}: divider crossing pixels row/col = {cross}")

    ref = measure_ref_head_height(ref_path)
    measures = [crop_and_measure_pose(q) for q in quads]

    # Single shared scale across ALL 4 frames (never per-frame distortion!)
    if scale_mode == "standing_head_to_boot":
        # Match elf standing body height (head_top -> bot_y) to 256px
        # Use median across poses so a raised bow doesn't shrink the archer!
        body_hs = [m["bot_y"] - m["head_top"] + 1 for m in measures]
        med_body_h = float(np.median(body_hs))
        scale = 256.0 / med_body_h
    elif scale_mode == "head_match":
        # Seated Grove Arcanist: match head/face height directly to standing elf_magic.png!
        # Wait: seated head is slightly tilted down in poses 0-2, so use max/median head_h AND shoulder width
        head_hs = [m["head_h"] for m in measures]
        # Standing elf_magic head_h -> seated mage ~212px body+bench visual height feels right
        scale = ref["head_h"] / float(np.median(head_hs))
        # Clamp within sensible visual bounds (elf_magic sitting on bench ~210-238px tall)
        max_h = max(m["h"] for m in measures)
        scaled_h = max_h * scale
        if scaled_h > 218 or scaled_h < 194:
            print(f"  [{cls_name}] raw head_match scaled_h={scaled_h:.1f} -> blending to 206px (ref head_h={ref['head_h']}, q_head_hs={head_hs})")
            scale = 206.0 / float(np.median([m["h"] for m in measures]))
    else:
        raise ValueError(scale_mode)

    # Scale each quadrant with Lanczos (premultiplied alpha so edges stay spotless!)
    scaled_quads = []
    scaled_anchors = []
    for i, (q, m) in enumerate(zip(quads, measures)):
        x0, y0, x1, y1 = m["bbox"]
        # Generous crop padding for soft edge alpha pixels
        pad = 6
        cy0, cy1 = max(0, y0 - pad), min(q.shape[0], y1 + pad + 1)
        cx0, cx1 = max(0, x0 - pad), min(q.shape[1], x1 + pad + 1)
        crop = q[cy0:cy1, cx0:cx1].copy()

        # Premultiply RGB by alpha before LANCZOS downscale
        cf = crop.astype(np.float32)
        af = cf[..., 3:4] / 255.0
        cf[..., :3] *= af
        nw = max(1, int(round(crop.shape[1] * scale)))
        nh = max(1, int(round(crop.shape[0] * scale)))

        rgb_img = Image.fromarray(np.clip(cf[..., :3], 0, 255).astype(np.uint8), "RGB").resize((nw, nh), Image.LANCZOS)
        a_img = Image.fromarray(crop[..., 3], "L").resize((nw, nh), Image.LANCZOS)

        sr = np.array(rgb_img, dtype=np.float32)
        sa = np.array(a_img, dtype=np.float32)
        saf = np.clip(sa[..., None] / 255.0, 1e-4, 1.0)
        sr = np.where(sa[..., None] > 1, np.clip(sr / saf, 0, 255), 0)
        out_q = np.zeros((nh, nw, 4), dtype=np.uint8)
        out_q[..., :3] = np.round(sr).astype(np.uint8)
        out_q[..., 3] = np.round(sa).astype(np.uint8)

        # Anchor X: lock on head_cx (for sword & archer) or center between head & bench for seated mage
        if cls_name == "magic":
            # Keep bench & mage centered nicely around head/torso
            ax_local = (m["head_cx"] - cx0) * scale
        else:
            # Blend 70% head_cx + 30% boot_cx so torso & feet both stay locked!
            ax_local = ((m["head_cx"] * 0.65 + m["boot_cx"] * 0.35) - cx0) * scale
        # Anchor Y: exact solid opaque bottom (alpha > 128)
        ys_s, _ = np.where(out_q[..., 3] > 128)
        ay_local = int(ys_s.max()) + 1

        scaled_quads.append(out_q)
        scaled_anchors.append((ax_local, ay_local, nw, nh, int(ys_s.min())))

    # Compute uniform canvas fw, fh, ax, ay with clean margins
    pad_x, pad_top, pad_bot = 8, 8, 10
    max_left = max(int(np.ceil(a[0])) for a in scaled_anchors)
    max_right = max(int(np.ceil(a[2] - a[0])) for a in scaled_anchors)
    max_above = max(a[1] for a in scaled_anchors)
    fw = max_left + max_right + pad_x * 2
    fh = max_above + pad_top + pad_bot
    ax = max_left + pad_x
    ay = max_above + pad_top

    strip = np.zeros((fh, fw * 4, 4), dtype=np.uint8)
    for i, (sq, (ax_l, ay_l, nw, nh, ymin_s)) in enumerate(zip(scaled_quads, scaled_anchors)):
        px = i * fw + int(round(ax - ax_l))
        py = int(round(ay - ay_l))
        # Clamp safely
        dst_x0, dst_y0 = max(i * fw, px), max(0, py)
        src_x0, src_y0 = dst_x0 - px, dst_y0 - py
        cw = min(nw - src_x0, (i + 1) * fw - dst_x0)
        ch = min(nh - src_y0, fh - dst_y0)
        strip[dst_y0:dst_y0 + ch, dst_x0:dst_x0 + cw] = sq[src_y0:src_y0 + ch, src_x0:src_x0 + cw]

    Image.fromarray(strip, "RGBA").save(out_path, optimize=True)

    # Measure residual magenta pixels inside final strip
    sa = strip[..., 3] > 64
    sr, sg, sb = strip[..., 0].astype(int), strip[..., 1].astype(int), strip[..., 2].astype(int)
    mag_leak = int(np.sum(sa & (sr > sg + 30) & (sb > sg + 30)))

    meta = {
        "class": cls_name,
        "url": f"assets/elf_{cls_name}_idle_alt.png",
        "fw": fw, "fh": fh, "ax": ax, "ay": ay,
        "scale": round(scale, 4),
        "divider_cross": list(cross),
        "magenta_leak_px": mag_leak,
        "file_kb": round(out_path.stat().st_size / 1024.0, 1),
        "frames_info": [
            {
                "raw_h": m["h"],
                "raw_body_h": m["bot_y"] - m["head_top"] + 1,
                "raw_head_h": m["head_h"],
                "scaled_h": int(round(m["h"] * scale)),
                "scaled_bot_pad": int(ay - (round(ay - a[1]) + (a[1] - 1))),
            }
            for m, a in zip(measures, scaled_anchors)
        ],
    }
    print(json.dumps(meta))
    return strip, meta


def make_qa_sheet(results):
    ref_specs = {
        "sword": ("elf_sword_attack.png", 317, 285, 106, 275, 3),
        "archer": ("elf_archer_attack.png", 249, 296, 122, 285, 3),
        "magic": ("elf_magic_attack.png", 318, 285, 114, 275, 3),
    }
    cell_w, cell_h = 300, 320
    cols = 5  # ref + f0..f3
    rows = len(results) * 2  # dark + light per class
    canvas = Image.new("RGBA", (cols * cell_w, rows * cell_h), (18, 27, 30, 255))
    draw = ImageDraw.Draw(canvas)

    for ci, (strip, meta) in enumerate(results):
        cls = meta["class"]
        rfile, rfw, rfh, rax, ray, rf = ref_specs[cls]
        ref_im = np.array(Image.open(OUT_ASSETS / rfile).convert("RGBA"))
        ref_crop = ref_im[:, rf * rfw:(rf + 1) * rfw]
        fw, fh, ax, ay = meta["fw"], meta["fh"], meta["ax"], meta["ay"]

        for mode_i, bg in enumerate([(18, 27, 30, 255), (222, 228, 232, 255)]):
            row = ci * 2 + mode_i
            oy = row * cell_h
            ground_y = oy + cell_h - 32
            # Paint bg
            draw.rectangle([0, oy, cols * cell_w, oy + cell_h], fill=bg)
            # Paste reference standing idle in column 0
            cx = cell_w // 2
            ref_pil = Image.fromarray(ref_crop, "RGBA")
            canvas.alpha_composite(ref_pil, (cx - rax, ground_y - ray))
            # Paste 4 alt idle frames in columns 1..4
            for f in range(4):
                fcx = (f + 1) * cell_w + cell_w // 2
                fr_pil = Image.fromarray(strip[:, f * fw:(f + 1) * fw], "RGBA")
                canvas.alpha_composite(fr_pil, (fcx - ax, ground_y - ay))
                # Guides
                draw.line([(fcx, oy + 8), (fcx, oy + cell_h - 8)], fill=(255, 80, 80, 140), width=1)
                draw.text((fcx - cell_w // 2 + 8, oy + 6), f"{cls} alt f{f}", fill=(255, 220, 120) if mode_i == 0 else (20, 30, 40))
            draw.line([(cx, oy + 8), (cx, oy + cell_h - 8)], fill=(255, 80, 80, 140), width=1)
            draw.line([(0, ground_y), (cols * cell_w, ground_y)], fill=(70, 240, 240, 180), width=2)
            draw.text((8, oy + 6), f"{cls} REF f3", fill=(140, 255, 190) if mode_i == 0 else (20, 60, 40))

    qa_out = ACTIONS / "idle_alts_qa.png"
    canvas.convert("RGB").save(qa_out)
    print(f"Saved QA sheet: {qa_out} ({canvas.size})")


def main():
    results = [
        pack_class("sword", "standing_head_to_boot", bowstring_protect=False),
        pack_class("archer", "standing_head_to_boot", bowstring_protect=True),
        pack_class("magic", "head_match", bowstring_protect=False),
    ]
    make_qa_sheet(results)


if __name__ == "__main__":
    main()
