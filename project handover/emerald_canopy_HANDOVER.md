# Project Handover — Emerald Canopy

- **Project Slug:** `emerald_canopy`
- **Status:** `PLAYABLE / PUBLISHED PUBLICLY`
- **Last Updated:** `2026-12-29 UTC+6`
- **Workspace Root:** `f:\Game Dev`
- **Public Repository:** `https://github.com/Kurosagiiii/emerald-canopy` (owner: `Kurosagiiii`, branch `main`)
- **Local Preview:** `http://localhost:8765/` (`C:\Python313\python.exe -m http.server 8765 --bind 127.0.0.1 --directory "f:\Game Dev\demo"`)

## Current Feature Set
- **8400px 5-Biome Parallax World:** 5 unique `2720×1530` painted 2K biomes (`bg_elven_jungle.jpg`, `bg_zone2_boughs.jpg`, `bg_zone3_temple.jpg`, `bg_zone4_roots.jpg`, `bg_boss_shrine.jpg`), immediate camera follow, wind-drifting mist, gliding distant birds, swaying vines, canopy lanterns, Zone 3 waterfall spray, animated grass tufts, hanging platform moss, zone signposts/banners, and foreground ferns (`1.42×`) rising above `GROUND_Y`.
- **Platformer Physics:** Fixed `1/60` delta-time accumulator (`rawDt <= 0.05s`), exponential damping/smoothing, `0.13s` coyote time, `0.14s` jump buffering, variable jump height, and Celeste-style corner correction (`18px` upward head-bonk nudge + `16px` side-step ledge-lip snap) on 10 solid stone ruin blocks.
- **Combat & Evolution:** 4 animated mob types + Thornhorn Boss with 4-frame attack strips; post-boss 3-path evolution (`Bladewarden` sword, `Windbow Ranger` archer, `Grove Arcanist` magic); dedicated weapon run cycles, distinct 4-auto combos with anti-spam recovery delays, mid-jump aerial attacks with hangtime/pogo/recoil, forward Sword cleave vs 360° mouse/touch Archer & Magic aiming.
- **Detailed Zoom & Mobile:** Mouse-wheel/pinch live zoom (`1.0×`–`4.0×`) + `HD Detail` pill, `[Z] Zoom Art` loupe + full-screen `#artInspector` with 14-item swipeable Quick-Gallery backed by lazy-loaded `1024×1024` HD masters (`demo/assets/hd/`) and `2720×1530` 2K maps, responsive Desktop / Mobile Landscape / Mobile Portrait layouts with slideable multi-touch D-pad and stacked portrait controller tray.
- **GitHub Readiness:** Root `index.html` GitHub Pages launcher, `.nojekyll`, `CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `scripts/verify_demo.py`, and `.github/workflows/ci.yml`.
