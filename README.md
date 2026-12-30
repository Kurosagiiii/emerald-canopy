# THORNVOW: The Amber Debt

A playable 2D HTML5 Canvas gothic dark-fantasy action-platformer *(formerly Emerald Canopy / Aurelveil)* featuring hand-painted HD 2D sprite art, a **0% → 100% Amber Debt blight gradient** across five 2K parallax biomes, scattered readable **Oath-Tablets**, three post-boss **Broken Oaths**, stamina-driven **Hollow-Step** phase-dash, a tough 3-phase Soulslike boss (**Vaelor / Thornhorn**), native HD/2K art inspection with an in-universe **Codex**, and full desktop + mobile touch controls.

> See [art/LORE_BIBLE.md](art/LORE_BIBLE.md) for the canonical dark-fantasy mythos, multi-boss Acts I–IV roadmap, Waystone inscriptions, mob bestiary rules, and Vaelor boss design.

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

- **5 Unique Painted 2K Biomes (`16800px` Spacious Grounded Parkour Stage — Zero Floating Platforms)**
  - **Zone 1 (`0–4070`):** Sunlit Outer Canopy (`demo/assets/bg_elven_jungle.jpg`)
  - **Zone 2 (`4070–7730`):** High Bough Pillars (`demo/assets/bg_zone2_boughs.jpg`)
  - **Zone 3 (`7730–12080`):** Sunken Elven Waterfall Temple (`demo/assets/bg_zone3_temple.jpg`)
  - **Zone 4 (`12080–15100`):** Whispering Roots Gauntlet (`demo/assets/bg_zone4_roots.jpg`)
  - **Zone 5 (`15100–16800`):** Corrupted Elven Shrine Boss Arena (`demo/assets/bg_boss_shrine.jpg`)
- **Multi-Layer Living Parallax:** Painted biome crossfades (`0.36×`), wind-drifting mist wisps & distant gliding birds (`0.42×`), swaying vines & glowing canopy lanterns (`0.56–0.60×`), animated grass tufts & draped moss (`1.00×`), and foreground ferns rising above the floor line (`1.42×`).
- **Spacious Grounded Parkour & Stamina Phase-Dash:** 38 wide grounded terrain blocks (mossy cliffs with soil strata/root tendrils, stone ruin monoliths, temple tiers, gnarled root columns, and twin shrine altar dais steps), 23 glowing thorn-briar ravines (safe respawn to last ledge/checkpoint), 3 giant emerald bounce-cap mushrooms (`vy = -1040`), 4 Elven Waystone checkpoints, 5 Healing Blooms, clamped fixed-step delta time (`1/60`), **Coyote Time** (`0.13s`), **Jump Buffering** (`0.14s`), **Wall-Slide & Wall-Jump** (`0.11s` wall coyote grace), `18px` side-lip ledge snap, and a **Phase-Through Stamina Dash** (`100` stamina, `34` cost, `0.20s` glide with `0.28s` i-frames, class afterimages, and `+12` stamina refund on perfect dodge!).
- **Tactical Mobs & 3-Phase Soulslike Boss (`63` Total Enemies):** 6 mob archetypes (`Briar Slime`, `Bark Goblin`, `Thorn Archer` with amber aim sightline, `Moss Golem`, hovering **Bramble Wasp**, and leaping **Marrow-Hound / `thorn_stalker`** with 4-frame HD pounce strip) — plus **Thornhorn / Vaelor (`84 HP`)** with **3 escalating phases**, roar transitions (`66%`/`33%`), `cleave`, `leap_slam`, double `charge`, `thorn_fan`, **`1.5× CRIT!` on stagger**, weeping amber Shrine drips, 3-segment HP bar, and golden **fog gate**.
- **Interactive Lore & Act II Preview:** 5 readable **Waystone Oath-Tablets** (`[E] Read Tablet`), `0% → 100%` **Amber Debt** zone epigraphs + terrain fissures/veins/crystals, **The Three Broken Oaths** modal, and **17-item `[Z] Zoom Art` Codex** including the **Zone 6 *The Drowned Reliquary* 2K concept painting** (generated via Google Flow, 0 credits).
- **Post-Boss 3-Path Evolution & Distinct Combat:**
  - **Bladewarden (Sword):** Fixed-forward 4-auto combo (`Cleave → Uppercut → Thrust → Tempest Slam`), weapon run cycle, aerial crescent cleave with pogo bounce.
  - **Windbow Ranger (Archer):** 360° mouse/touch-aimed 4-auto combo (`Quick → Snipe → Twin Fan → Gale Vault`), weapon run cycle, aerial shot with recoil.
  - **Grove Arcanist (Magic):** Mouse/touch-targeted AoE 4-auto combo (`Pulse → Twin Bolts → Sky Call → Cataclysm`), weapon run cycle, levitating aerial cast.
- **Detailed Art Zoom (`[Z] Zoom Art` / Mouse Wheel / Pinch):**
  - Live camera wheel/pinch zoom (`1.0×`–`4.0×`, `0` to reset) with zoom-accurate aiming.
  - `[Z] Zoom Art` loupe + full-screen `#artInspector` with a 15-item Quick-Gallery Strip backed by lazy-loaded native `1024×1024` HD masters (`demo/assets/hd/`) and `2720×1530` 2K biome maps.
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

## Asset Provenance, Credits & Known QA Notes

- **Base Elf core actions & slash FX:** `host-image_gen` (`master.png`, `idle`, `jump`, `hurt`, `attack`, `elf-slash-fx`).
- **HD-2D biome plates (Z1–Z5) & Z1/Z4 terrain strips:** Antigravity `image-generator` (`bg_z1..z4_hd2d.jpg`, `bg_shrine_hd2d.jpg`); Z2/Z3/Z5 terrain strips derived via `scripts/bake_world_hd2d.py`.
- **Soundtrack (6 instrumental biome/boss loops):** Generated in **Google Flow Music (Lyria 4)**, loudness-normalized (`-16.5` to `-14.0 LUFS`), and loop-faded into `demo/assets/audio/*.mp3`.
- **Bundled Combat VFX Sprite Strips (`demo/assets/vfx/`, via `scripts/pack_itch_vfx.py`):**
  - *Super Pixel Effects Gigapack (Free Version)* by unTied Games (`untiedgames.com`) — explosions, looping brazier fire, cyan/gold impact bursts.
  - *PixelHolyEffectsPack01* by Sentient Dream Studio (`sentient-dream-studio.itch.io`) — Heaven's Fury sky beam, Nova ring, Heal sparkles.
  - *SlashFX Combos* & *Smoke FX Lite* — cyan combo slashes and dust/dash smoke puffs.
  - *(Raw downloaded archives live in `Itch.io zips/`, excluded via `.gitignore`; `ExplosionFXFree` is a Godot 3D CC0 pack not used in the 2D HTML5 build.)*
- **Enemies, backgrounds, ninja run, evolved class masters, weapon attack/run/combo/air strips:** `google-flow-nano-banana-3` (Image mode, 2K).
- **Known QC advisories:**
  - `ninja_run` uses the 4 distinct frames from row 1 only.
  - Evolved weapon run sheets (`elf_*_run`) carry raw `leg_alternation` advisories in `sheet_qc.py` (`qc-frames/sheet-qc.json`), with head/torso-X re-registration applied for runtime strips.
  - Several raw `2×2` attack/combo/air sheets carry `safe_frame` (and `cross_cell_components` / `boundary_band` on `elf_sword/attack` & `elf_magic/attack`, ownership-sliced cleanly with `scale_frames.py`).

## Ownership & Contributing

This repository is owned and maintained by **@Kurosagiiii**. Bug fixes and improvements from contributors are welcome via pull requests — see [CONTRIBUTING.md](CONTRIBUTING.md).
