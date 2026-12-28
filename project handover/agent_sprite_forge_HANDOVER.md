# Project Handover — Agent Sprite Forge

- **Project Slug:** `agent_sprite_forge`
- **Status:** `DONE`
- **Last Updated:** `2026-12-28 18:48 UTC+6`
- **Workspace Root:** `f:\Game Dev`
- **Active Project Folder:** `f:\Game Dev\agent-sprite-forge`
- **Latest ContextLibrary Checkpoint:** `de42f334a7fa4371`
- **Git Branch / Commit:** `main @ 6b4e565` (shallow clone `--depth=1` — `ASF 1.1.2: a README one can read, and what each AI can do`)

---

## Quick Resume Prompt (Paste Into a New Chat)
```text
Read `f:\Game Dev\project handover\agent_sprite_forge_HANDOVER.md` completely first, verify `f:\Game Dev\agent-sprite-forge` and `C:\Users\Tempest\.agents\skills\.agent-sprite-forge.install.json` exist, and start creating 2D game sprites, maps, or playable HTML games using the installed Agent Sprite Forge skills.
```

---

## 1. Goal & Resolved User Decisions
- **Objective:** Clone `https://github.com/0x0funky/agent-sprite-forge`, install its Python dependencies, install its agent skills for Antigravity, and verify the installation.
- **Resolved Decisions:**
  - Cloned into `f:\Game Dev\agent-sprite-forge` with `--depth=1` (repo size ~158 MB due to showcase media).
  - Installed `resvg-py==0.5.0` via `requirements-codeart.txt` into user Python site-packages (all other packages in `requirements.txt` and `requirements-dev.txt` were already satisfied).
  - Installed all 5 skills globally to `C:\Users\Tempest\.agents\skills` using `python tools/install_skills.py --apply --host agents` (matching the repo docs and Antigravity's existing `~/.agents/skills` discovery root alongside `agent-reach`).
  - Did not modify system `PATH`, user env vars (`FORGE_BLENDER`), or install external binaries (`pixelfx`, `codex`, `grok`, `agy`).

---

## 2. What We Have (Verified State & Outputs)
| Item | Path | Measured Status / Notes |
|---|---|---|
| Repo clone (v1.1.2) | `f:\Game Dev\agent-sprite-forge` | `main @ 6b4e565`, `gh repo clone ... --depth=1` exit `0` |
| Installed skills (5) | `C:\Users\Tempest\.agents\skills` | `codeart2d`, `generate2dmap`, `generate2dmedia`, `generate2dsprite`, `video2dsprite` (239 files, `in-sync`) |
| Install manifest | `C:\Users\Tempest\.agents\skills\.agent-sprite-forge.install.json` | Written by `install_skills.py --apply --host agents`, matches commit `6b4e565a1471` |
| `forge_doctor.py` | `generate2dmedia/scripts/forge_doctor.py` | Exit `0` — `0 FAIL, 2 WARN, 7 MISSING` |
| `vendor_sync.py --check` | `tools/vendor_sync.py` | Exit `0` — `43` copies in sync |
| `svg_render.py doctor` | `codeart2d/scripts/svg_render.py` | `status: pass`, primary `resvg_py`, `chrome: pass` |
| `route_media.py resolve --kind image` | `generate2dmedia/scripts/route_media.py` | `api:gemini` (`gemini-3.1-flash-image`), `available: ["api:gemini"]` |
| Node test suite | `tests/js/*.test.mjs` | `83 passed, 0 failed` (1.17s) |
| Focused pytest suite (8 files) | `tests/` | `202 passed, 3 skipped, 19 failed` initially -> re-run of 19 with `PYTHONPATH` set to user site-packages: `19 passed in 9.21s` (`221/221` effective pass) |

---

## 3. Blockers, Errors & Known Micro-Flaws
- **Blocker:** None for image-based sprite, map, codeart2d, or living-map workflows.
- **Optional / Missing Capabilities (non-blocking):**
  - No video generation API key (`XAI_API_KEY`, `ARK_API_KEY`, `FAL_KEY`) or local video CLI (`grok`) configured; `video` route resolves to `none` (supplied clips still process via `ffmpeg 8.1.1`).
  - `blender` is installed at `C:\Program Files\Blender Foundation\Blender 4.5\blender.exe` (4.5.10 LTS) but is not on `PATH` and `FORGE_BLENDER` is not set yet (needed only for HD-2D battles / side-scroller lighting bakes).
  - Optional `pixelfx` repo not cloned (only needed for hibit FX route A; image route works without it).
  - Local CLIs `codex`, `grok`, and `agy` are not on `PATH`; `OPENAI_API_KEY`, `XAI_API_KEY`, `ARK_API_KEY`, `FAL_KEY` are not configured.
- **Minor Warnings from `forge_doctor.py`:**
  - `python.path`: WindowsApps alias `python.exe` also exists on `PATH`; prefer `C:\Python313\python.exe`.
  - `paths.cwd`: `f:\Game Dev` contains a space; always quote paths and prefer ASCII output folder names for `ffmpeg` patterns.

---

## 4. Dropped, Failed, or Superseded Approaches (Do Not Repeat)
- **Full `pytest -q` (3,733 tests):** Cancelled at 18% after ~3m because it takes ~15–20m; focused suite (8 core files, 224 tests) verified installation, doctor, vendoring, SVG, CLI routes, and e2e smoke.
- **Isolated pytest failures without `PYTHONPATH`:** 19 tests in `test_forge_doctor.py` and `test_cli_media_antigravity.py` mock `USERPROFILE`/`APPDATA`, which hides user site-packages (`C:\Users\Tempest\AppData\Roaming\Python\Python313\site-packages`). Re-running with `PYTHONPATH` pointing to user site-packages passed all 19/19 in 9.21s. Do not reinstall packages to "fix" those tests.

---

## 5. Next Immediate Actions (Ordered)
1. **Start a fresh session (recommended)** so the 5 newly installed skills in `C:\Users\Tempest\.agents\skills` are loaded cleanly.
2. **Verify skill drift anytime:** `python "f:\Game Dev\agent-sprite-forge\tools\install_skills.py" --check --host agents`
3. **Optional — enable Blender baking for HD-2D/side-scrollers:** set `FORGE_BLENDER=C:\Program Files\Blender Foundation\Blender 4.5\blender.exe`.
4. **Optional — enable video generation:** configure `XAI_API_KEY`, `ARK_API_KEY`, or `FAL_KEY` in environment or `%APPDATA%\agent-sprite-forge\config.json`, or install/sign in to Grok CLI.
5. **Note on image spend:** `GEMINI_API_KEY` is configured in the environment (`api:gemini` is the default image/edit route and uses paid API calls per `route_media.py` rules). Use `host_image` (Antigravity's built-in image generator) or set `FORGE_MAX_PAID_REQUESTS` / `--budget-usd` if you want to cap API spend.

---

## 6. Do-Not-Touch / Constraints
- Do not edit or overwrite `C:\Users\Tempest\.agents\skills\agent-reach` (unrelated pre-existing skill).
- Do not commit or store API keys in repo files, handover docs, or ContextLibrary.
- Keep all 5 ASF skill folders together in `C:\Users\Tempest\.agents\skills` (they call each other by relative path).

---

## 7. Key Environment Facts
- **OS:** Windows (`PowerShell 5.1`)
- **Python:** `3.13.3` at `C:\Python313\python.exe` (user site-packages: `C:\Users\Tempest\AppData\Roaming\Python\Python313\site-packages`)
- **Python Deps:** `numpy 2.5.2`, `Pillow 12.3.0`, `scipy 1.18.1`, `resvg-py 0.5.0`, `pytest 9.2.0`, `PyYAML 6.0.3`, `jsonschema 4.26.0`
- **Node:** `v24.16.0`
- **FFmpeg:** `8.1.1-full_build-www.gyan.dev` (includes `libvpx` and `libx264`)
- **Blender:** `4.5.10 LTS` at `C:\Program Files\Blender Foundation\Blender 4.5\blender.exe`
- **Browsers:** Chrome (`C:\Program Files\Google\Chrome\Application\chrome.exe`), Edge (`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`)
- **API Keys Configured (yes/no only):** `openai=no`, `gemini=yes (env)`, `xai=no`, `byteplus=no`, `fal=no`
