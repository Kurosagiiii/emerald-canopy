#!/usr/bin/env python3
"""Pack selected Itch.io VFX sprite frames into compact horizontal strips for demo/assets/vfx/.

Preserves zero-purple dark-fantasy palette matching THORNVOW's HD-2D renderer.
"""
from __future__ import annotations

import pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXT = ROOT / "Itch.io zips" / "extracted"
GP = EXT / "Super Pixel Effects Gigapack _Free Version_ v3.4.0" / "Super Pixel Effects Gigapack (Free Version)" / "PNG"
HOLY = EXT / "PixelHolyEffectsPack01 v1_1"
OUT = ROOT / "demo" / "assets" / "vfx"


def pack_frames(folder: pathlib.Path, out_name: str, expected_glob: str = "*.png", smooth_scale: int = 1) -> tuple[int, int, int]:
    frames = sorted(folder.glob(expected_glob))
    if not frames:
        raise FileNotFoundError(f"No frames in {folder}")
    imgs = [Image.open(p).convert("RGBA") for p in frames]
    fw, fh = imgs[0].size
    if smooth_scale > 1:
        fw *= smooth_scale
        fh *= smooth_scale
        imgs = [im.resize((fw, fh), Image.Resampling.LANCZOS) for im in imgs]
    strip = Image.new("RGBA", (fw * len(imgs), fh), (0, 0, 0, 0))
    for i, im in enumerate(imgs):
        strip.paste(im, (i * fw, 0))
    dst = OUT / out_name
    strip.save(dst, optimize=True)
    print(f"OK {out_name:24s}  frames={len(imgs):2d}  cell={fw}x{fh}  size={dst.stat().st_size//1024:3d} KB")
    return len(imgs), fw, fh


def copy_strip(src: pathlib.Path, out_name: str, smooth_scale: int = 1, recolor_amber: bool = False) -> tuple[int, int, int]:
    im = Image.open(src).convert("RGBA")
    if smooth_scale > 1:
        im = im.resize((im.width * smooth_scale, im.height * smooth_scale), Image.Resampling.LANCZOS)
    if recolor_amber:
        # Optional subtle shift for pale golden glow harmony
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a > 0:
                    px[x, y] = (min(255, int(r * 1.06)), min(255, int(g * 0.96)), max(0, int(b * 0.72)), a)
    dst = OUT / out_name
    im.save(dst, optimize=True)
    print(f"OK {out_name:24s}  sheet={im.width}x{im.height}  size={dst.stat().st_size//1024:3d} KB")
    return 1, im.width, im.height


def find_first_subdir(parent: pathlib.Path, contains: str) -> pathlib.Path:
    for d in sorted(parent.iterdir()):
        if d.is_dir() and contains in d.name:
            return d
    raise FileNotFoundError(f"No subdir matching '{contains}' in {parent}")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    # 1. Epic Explosion 001 (large orange — dark smoke + fiery amber burst!)
    pack_frames(find_first_subdir(GP / "Explosions" / "epic_explosion_001", "large_orange"), "vfx_explosion.png")
    # 2. Looping painted brazier fire (large orange)
    pack_frames(find_first_subdir(GP / "Fire" / "fire_looping_003A", "large_orange"), "vfx_brazier_fire.png")
    # 3. Directional cyan hit impact (for Bladewarden / Riposte / parry strikes)
    pack_frames(find_first_subdir(GP / "Impacts" / "directional_impact_001", "large_blue"), "vfx_impact_cyan.png")
    # 4. Symmetrical golden impact burst (for CRIT / Stagger / Boss slam)
    pack_frames(find_first_subdir(GP / "Impacts" / "symmetrical_impact_004", "large_yellow"), "vfx_impact_gold.png")
    # 5. Holy Pack: HeavensFury (golden sky beam for Arcanist Sky Call / Cataclysm)
    pack_frames(HOLY / "HeavensFury" / "Frames", "vfx_sky_fury.png", expected_glob="HeavensFury_*.png", smooth_scale=2)
    # 6. Holy Pack: HolyNova (expanding ground shockwave ring)
    pack_frames(HOLY / "HolyNova" / "Frames", "vfx_nova.png", expected_glob="HolyNova_*.png", smooth_scale=2)
    # 7. Holy Pack: Heal sparkles (Healing Bloom & Waystone bind)
    pack_frames(HOLY / "Heal" / "Frames", "vfx_heal.png", expected_glob="Heal_*.png", smooth_scale=2)
    # 8. SlashFX Combo1 & Combo2 (electric cyan painterly slashes!)
    copy_strip(EXT / "SlashFX Combos" / "SlashFX Combo1 sheet.png", "vfx_slash_c1.png")
    copy_strip(EXT / "SlashFX Combos" / "SlashFX Combo2 sheet.png", "vfx_slash_c2.png")
    # 9. Smoke FX Lite 2A-1 (crisp landing / dash puffs)
    copy_strip(EXT / "Smoke FX Lite Zip 5.25.23" / "SmokeFX Lite SpriteSheet 2A-1.png", "vfx_smoke.png")

    total = sum(p.stat().st_size for p in OUT.glob("*.png"))
    print(f"TOTAL demo/assets/vfx: {total//1024} KB")


if __name__ == "__main__":
    main()
