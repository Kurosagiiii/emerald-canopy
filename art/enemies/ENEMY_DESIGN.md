# THORNVOW: The Amber Debt — Mob & Boss Design Bible

> **Canon:** Aligned with [LORE_BIBLE.md](../LORE_BIBLE.md) (**0% → 100% Amber Debt Blight Gradient**). Clean **emerald/cyan/bone** marks uncorrupted life; glowing **molten amber/ochre** marks Gilded Marrow corruption.
> **Status:** All **6 mob types + Thornhorn boss** (`briar_slime`, `bark_goblin`, `thorn_archer`, `moss_golem`, `bramble_wasp`, `thorn_stalker` *Marrow-Hound*) + **Zone 6 *The Drowned Reliquary* 2K concept BG** are live in `demo/assets/` (Google Flow `Nano Banana 3`, 2K, 0 credits). Next optional Flow asset: `bramble_wasp` 4-frame attack strip (drag `bramble_wasp/master/master.png` into Flow).

## Reference Hero
- **Elf Hero:** [master.png](../master/elf/master.png) — `hero` preset (`788 px` gen, **`256 px` in-game = `1.00×`**), facing **RIGHT**, ~4.5 heads tall.
- Every enemy faces **LEFT** (toward the player), uses `#FF00FF` magenta key (zero pink/purple/magenta tones), and attaches `../master/elf/master.png` as `style_ref` to lock HD cel-shading, outline weight, and palette saturation while keeping each creature's **own build in heads**.

## Scale & Palette Roster

| Enemy | Role | Preset (`facing`) | Build | Target Display Size | Scale vs Elf | Key Palette (No Pink/Purple) | Spec / Prompt |
|---|---|---|---|---|---|---|---|
| **Briar Slime** | Swarm / Floor-hopper | `mob` (`left`) | 1.5 heads | `128×96 px` | `0.37×` | Deep jade, moss green, dark-brown thorns, golden-amber eyes | [briar_slime.json](../specs/briar_slime.json) · [prompt.txt](briar_slime/prompt-v2/prompt.txt) |
| **Bark Goblin** | Melee skirmisher | `mob` (`left`) | 3.0 heads | `150×184 px` | `0.72×` | Olive-ash skin, russet leather, dark bark, rusted iron | [bark_goblin.json](../specs/bark_goblin.json) · [prompt.txt](bark_goblin/prompt-v2/prompt.txt) |
| **Thorn Archer** | Ranged perch mob | `mob` (`left`) | 3.5 heads | `145×210 px` | `0.82×` | Charred bark, ochre leaf cowl, olive cloak, pale-gold eyes | [thorn_archer.json](../specs/thorn_archer.json) · [prompt.txt](thorn_archer/prompt-v2/prompt.txt) |
| **Moss Golem** | Heavy tank / bruiser | `mob` (`left`) | 3.0 heads | `228×248 px` | `0.97×` | Slate-grey granite, lush olive moss, dark roots, amber rune | [moss_golem.json](../specs/moss_golem.json) · [prompt.txt](moss_golem/prompt-v2/prompt.txt) |
| **Bramble Wasp** *(Live)* | Aerial ravine gatekeeper | `mob` (`left`) | Compact wing-span | `150×152 px` | `0.58×` | Dark-bark chitin, russet-ochre & moss stripes, parchment leaf wings, amber eyes | [bramble_wasp.json](../specs/bramble_wasp.json) · [master_rgba.png](bramble_wasp/master/master_rgba.png) |
| **Thorn Stalker** *(Live — Flow 2K!)* | Zone 4 bridge leaper (*Marrow-Hound*) | `mob` (`left`) | Low-slung hound | `224×148 px` | `0.58×` | Ash-olive hide, ironwood-bark mane & spine thorns oozing amber sap, vine wraps, amber eyes | [thorn_stalker.json](../specs/thorn_stalker.json) · [thorn_stalker_attack.png](../../demo/assets/thorn_stalker_attack.png) |
| **Thornhorn** *(Caelorn)* | 3-Phase Soulslike Boss | `boss` (`left`) | 5.5 heads | `370×512 px` | `2.00×` | Ironwood black-grey bark, birch-bone skull, moss, molten Heart-Sap core | [thornhorn_boss.json](../specs/thornhorn_boss.json) · [prompt.txt](thornhorn_boss/prompt-v2/prompt.txt) |

Scale chart: [enemy_roster_scale.png](enemy_roster_scale.png)

## Combat Design & Animation Plan (60 Hz Ticks)

All enemy attacks enforce **`>= 28 ticks` (`467 ms`) telegraph** (`tell` → `hit`) per `generate2dsprite` animation planning lint rules.

### 1. Briar Slime (HP: 2 · Contact + Hop)
- **Actions:** `idle` (`2×2` cycle breathe/jiggle), `hop` (`2×2` coil → rise → fall → squash), `attack_lunge` (`2×2` coil `tell` `30t` → leap lunge `hit` → recover), `hurt` (`2×2`).
- **Behavior:** Patrols floors in short rhythmic hops; compresses flat before a telegraph hop lunge. Teaches jump-over & slash timing in Room 1.

### 2. Bark Goblin (HP: 4 · Dash Cleave)
- **Actions:** `idle` (`2×2`), `run` (`2×4` alternating NEAR/FAR with `guide.png`), `cleave` (`2×3`: crouch → raise cleaver high `tell` `30t` → dash slash `hit` → follow-through → recover → guard), `hurt` (`2×2`).
- **Separate FX:** `rust_arc_fx` (`2×2` pale bone-white/ochre swing arc).

### 3. Thorn Archer (HP: 3 · Perch Volley)
- **Actions:** `idle` (`2×2`), `aim_shoot` (`2×3`: draw → full tension hold `tell` `34t` → loose `hit/spawn_proj` → recoil → nock → idle), `hop_back` (`2×2`), `hurt` (`2×2`).
- **Separate FX:** `thorn_arrow_proj` (`1×4` horizontal flying arrow), `bark_hit_fx` (`2×2` splinter burst).

### 4. Moss Golem (HP: 10 · Armored Slam)
- **Actions:** `idle` (`2×2` heavy breathing + steady planted roots), `walk` (`2×4` lumbering alternating stride), `ground_slam` (`2×3`: raise both granite fists high `tell` `40t` → hold apex → slam `hit` → dust recoil → pry up → guard), `hurt` (`2×2` short flinch, amber rune flicker).
- **Separate FX:** `stone_shockwave_fx` (`2×2` ground burst).
- **Counterplay:** Slow turn speed lets the Elf jump behind the golem and punish its recovery window.

### 5. Stage Boss — **Thornhorn, Warden of the Blighted Grove** (HP: 48 · 2 Phases)
- **Identity hooks:** Hollow birch-bone stag skull mask, glowing **amber heart-sap core** behind ironwood ribs (hit weak-point visual!), towering asymmetric **antlers** (breakable/chip state candidate for Phase 2!).
- **Phase 1 (100%–50% HP):**
  1. **Root Slam** (`tell` `42t` → slams NEAR gauntlet down sending a flat low amber-stone wave; jumpable!)
  2. **Antler Sweep / Charge** (`tell` `44t` low stag bow scraping hoof → heavy short dash left → wall bonk stagger `36t` opening!)
  3. **Bramble Volley** (`tell` `38t` raises antler rack → spawns 3 falling amber-thorn seeds as separate `thorn_seed_proj` FX)
- **Phase 2 (<50% HP — Cracked Core Enrage):**
  - Ironwood chest ribs glow brighter molten amber; combos **Root Slam → Back-step → Double Briar Wave** and speeds up recovery by ~20% while keeping **`>= 30t`** readable telegraphs.
- **Separate FX:** `amber_shockwave_fx` (`2×2`), `thorn_seed_proj` (`1×4`), `sap_burst_fx` (`2×2`).

## Generation Commands (Ready Once Quota Resets or Paid Key/Local SD Configured)

Run sequentially (one take at a time via `host_image` if using Antigravity `image-generator` per `ERR-053`), or with `master_still.py generate --takes 3` once `GEMINI_API_KEY` has paid image quota:

```powershell
$env:PYTHONUTF8='1'
foreach ($name in @("briar_slime", "bark_goblin", "thorn_archer", "moss_golem", "thornhorn_boss")) {
  & "C:\Python313\python.exe" "C:\Users\Tempest\.agents\skills\generate2dsprite\scripts\master_still.py" generate `
    --spec "f:\Game Dev\art\specs\$name.json" --takes 3 --output-dir "f:\Game Dev\art\enemies\$name\gen"
}
```
After picking your favorite take for each enemy, run `master_still.py approve --run ... --take N --output-dir "f:\Game Dev\art\enemies\$name\master"`, then line up all 6 approved masters together beside `elf/master.png` before animating!
