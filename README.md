# Emerald Canopy

A playable 2D HTML5 Canvas action-platformer prototype featuring hand-painted HD 2D sprite art, five distinct 2K parallax biomes, three post-boss class evolutions, mid-air attacks, four-hit combos with anti-spam recovery delays, native HD/2K art inspection zoom, and full desktop + mobile touch controls.

## Play Locally

Serve the `demo/` directory with any static HTTP server and open `http://localhost:8765/`:

```bash
python -m http.server 8765 --bind 127.0.0.1 --directory demo
```

*(Opening `demo/index.html` directly over `file://` may block canvas pixel inspection in some browsers; use a local static server.)*

### GitHub Pages
A root [`index.html`](index.html) launcher and `.nojekyll` marker are included so enabling **Settings → Pages → Deploy from branch (`main`, `/ (root)`)** serves the playable game directly.

### Automated Verification
Run the same sanity checks that GitHub Actions runs on every push and Pull Request:

```bash
python scripts/verify_demo.py
```

This checks `node --check` JS syntax, verifies zero undefined bare function calls, ensures all referenced `demo/assets/*` files exist on disk, enforces a `< 50 MB` file size cap, and scans for accidental API key patterns.

## Features

- **5 Unique Painted 2K Biomes (`8400px` Stage)**
  - **Zone 1 (`0–1700`):** Sunlit Outer Canopy (`demo/assets/bg_elven_jungle.jpg`)
  - **Zone 2 (`1700–3400`):** High Bough Canopy Bridges (`demo/assets/bg_zone2_boughs.jpg`)
  - **Zone 3 (`3400–5100`):** Sunken Elven Waterfall Temple (`demo/assets/bg_zone3_temple.jpg`)
  - **Zone 4 (`5100–6750`):** Whispering Roots Twilight (`demo/assets/bg_zone4_roots.jpg`)
  - **Zone 5 (`6750–8400`):** Corrupted Elven Shrine Boss Arena (`demo/assets/bg_boss_shrine.jpg`)
- **Multi-Layer Living Parallax:** Painted biome crossfades (`0.36×`), wind-drifting mist wisps & distant gliding birds (`0.42×`), swaying vines & glowing canopy lanterns (`0.56–0.60×`), animated grass tufts & hanging platform moss (`1.00×`), and foreground ferns rising above the floor line (`1.42×`).
- **Platformer Feel:** Clamped fixed-step delta time (`1/60` accumulator + exponential smoothing), tuned **Coyote Time** (`0.13s`), **Jump Buffering** (`0.14s`), variable jump height, and Celeste-style **Corner Correction** (`18px` upward head-bonk nudge + `16px` side-step ledge-lip snap) across 10 solid stone ruin blocks.
- **Enemies & Boss:** 4 animated mob archetypes (`Briar Slime`, `Bark Goblin`, `Thorn Archer`, `Moss Golem`) + multi-phase stage boss **Thornhorn**, each with 4-frame registered attack strips and hit telegraphs.
- **Post-Boss 3-Path Evolution & Distinct Combat:**
  - **Bladewarden (Sword):** Fixed-forward 4-auto combo (`Cleave → Uppercut → Thrust → Tempest Slam`), weapon run cycle, aerial crescent cleave with pogo bounce.
  - **Windbow Ranger (Archer):** 360° mouse/touch-aimed 4-auto combo (`Quick → Snipe → Twin Fan → Gale Vault`), weapon run cycle, aerial shot with recoil.
  - **Grove Arcanist (Magic):** Mouse/touch-targeted AoE 4-auto combo (`Pulse → Twin Bolts → Sky Call → Cataclysm`), weapon run cycle, levitating aerial cast.
- **Detailed Art Zoom (`[Z] Zoom Art` / Mouse Wheel / Pinch):**
  - Live camera wheel/pinch zoom (`1.0×`–`4.0×`, `0` to reset) with zoom-accurate aiming.
  - `[Z] Zoom Art` loupe + full-screen `#artInspector` with a 14-item Quick-Gallery Strip backed by lazy-loaded native `1024×1024` HD masters (`demo/assets/hd/`) and `2720×1530` 2K biome maps.
- **Desktop & Mobile Ready:** Slideable multi-touch D-pad, simultaneous `JUMP` / `ATK` / `DASH` buttons with live combo badges, canvas drag-to-aim & pinch-to-zoom, top toolbar + stacked controller tray in portrait phones, and `[T] Touch` preview toggle on desktop.

## Controls

| Action | Desktop | Mobile / Touch |
|---|---|---|
| Move | `A` / `D` or `←` / `→` | Slideable `◀` / `▶` pad |
| Jump (variable height) | `Space` / `W` / `↑` | Hold/tap `▲ JUMP` |
| Attack / 4-Auto Combo | `J` / `Enter` / Left-Click | Tap `ATK` or tap/drag canvas |
| Dash | `Shift` / `K` / `X` | Tap `DASH` |
| Aim (Bow & Staff) | Mouse cursor | Touch/drag on canvas |
| Live Zoom / HD Art Inspector | Mouse Wheel / `Z` / Right-Click | 2-finger pinch / `Zoom Art` button |
| Reset Zoom | `0` or `1.0×` pill | `1.0×` pill |
| Class Switch / Boss Warp / Debug | `C` / `B` / `H` | Top toolbar buttons |

## Repository Structure

```text
index.html             Root GitHub Pages launcher (redirects to demo/index.html)
demo/                  Playable HTML5 game (index.html, runtime strips, 5x 2K biomes, hd/ masters)
art/                   Source masters, raw 2K sheets, QC JSON reports, showcases, specs, asset-index.json
scripts/               verify_demo.py CI & pre-push sanity check
.github/               GitHub Actions CI workflow & PR template
project handover/      Session handover notes
```

*(Note: the third-party `agent-sprite-forge` clone, `.context-library/`, and `.forge/` are intentionally excluded via `.gitignore`.)*

## Asset Provenance & Known QA Notes

- **Base Elf core actions & slash FX:** `host-image_gen` (`master.png`, `idle`, `jump`, `hurt`, `attack`, `elf-slash-fx`).
- **Enemies, backgrounds, ninja run, evolved class masters, weapon attack/run/combo/air strips, and Zone 2–4 biomes:** `google-flow-nano-banana-3` (Image mode, 2K).
- **Known QC advisories:**
  - `ninja_run` uses the 4 distinct frames from row 1 only.
  - Evolved weapon run sheets (`elf_*_run`) carry raw `leg_alternation` advisories in `sheet_qc.py` (`qc-frames/sheet-qc.json`), with head/torso-X re-registration applied for runtime strips.
  - Several raw `2×2` attack/combo/air sheets carry `safe_frame` (and `cross_cell_components` / `boundary_band` on `elf_sword/attack` & `elf_magic/attack`, ownership-sliced cleanly with `scale_frames.py`).

## Ownership & Contributing

This repository is owned and maintained by **@Kurosagiiii**. Bug fixes and improvements from contributors are welcome via pull requests — see [CONTRIBUTING.md](CONTRIBUTING.md).
