# Boss #02 — Sister Mirelle, the Sunken Choir · Animation & Combat Bible

- **Zone:** Z6 — *The Drowned Reliquary* ([drowned_reliquary.jpg](../../environments/drowned_reliquary.jpg))
- **Sin:** **Silence** — Drowned the temple choir in clean spring water to mute their Marrow-screams; her cracked brass lantern-bell still tolls beneath the tide.
- **Scale & Target Size:** `1.5×` Elf Hero (`~276 px` tall on `1280×720` at `0.72×` sprite scale; `384 px` runtime asset height; `728 px` boss preset inside `1024×1024` master).
- **HP:** **`105 HP`** (3 Phases: `100–66%`, `66–33%`, `<33%`)
- **Hurtbox:** `w: 88 px`, `h: 224 px` (floating hovering root offset `-22 px` above ground/plinth).
- **Palette Contract:** Slate-teal, deep sea-moss, pale limestone-ivory veil, oxidized bronze/brass, dark wet roots, **solid molten golden-amber crack in bell & cheek tears**. **Zero pink / purple / magenta.**

---

## 1. Full Action & Frame-by-Frame Animation Sheet (`60 Hz` Ticks)

All body animations strictly exclude detached water splashes, rings, and glowing particles (rendered as separate FX layers so hitboxes & art stay decoupled). Every offensive action enforces **`>= 30 ticks (500 ms)`** readable telegraph (`tell`) before active frames.

### A. Core Strip #1 — `attack` (`2×2` Sheet · **Generating Now in Google Flow**)
| Cell | Phase | Duration (`60 Hz`) | Pose Description | Combat Role |
|---|---|---|---|---|
| **0 (TL)** | `Wind-up / Tell` | **`34t` (`567 ms`)** | Glides backward slightly, arches torso taut, NEAR arm draws the brass chain **HIGH overhead-right**, cracked lantern-bell raised glowing brighter with molten amber crack. | **`CHIME BREAK!` parry window opens on final `16t`!** |
| **1 (TR)** | `Toll Strike Peak` | **`10t` (`167 ms`)** | Snaps forward-left violently, swinging the cracked brass lantern-bell **straight forward at chest height** on taut chain; tattered veil whips backward. | Spawns `chime_ring_fx` expanding sonic wave (parryable!) OR `tide_surge_fx`! |
| **2 (BL)** | `Follow-Through` | **`18t` (`300 ms`)** | Momentum drives bell **low past her knees**, torso bowed deep in sorrow, wet robes flaring upward behind. | Recovery vulnerability window begins! |
| **3 (BR)** | `Recovery / Idle` | **`14t` (`233 ms`)** | Pulls smoothly upright into her solemn floating vigil stance, bell hanging clear on left. | Seamless return to `idle` / `hover` loop (`0` pop!). |

### B. Planned Additional Action Strips (Future Batches)
| Strip | Grid | Total Duration | Frames Breakdown & Ticks (`60 Hz`) | Gameplay Trigger |
|---|---|---|---|---|
| `idle_hover` | `2×2` loop | `64t` (`1.07s`) | `f0`: low bob → `f1`: rise drift (`16t` each) → `f2`: high sway (bell tilts `6°`) → `f3`: sink drift. | Default glide between attacks & arena patrol. |
| `chime_slam` *(P2/P3)* | `2×2` one-shot | `66t` (`1.10s`) | `f0` (`34t`): raises bell straight above crown (`tell`) → `f1` (`8t`): plunges vertically toward submerged water → `f2` (`14t`): slams floor sending **rising tide** → `f3` (`10t`): rebounds skyward. | Arena flood wave forcing player onto grounded arched stone plinths! |
| `chain_plunge` | `2×2` one-shot | `60t` (`1.00s`) | `f0` (`32t`): snaps head sharply toward player, far censer chain drawn taut → `f1` (`8t`): dives diagonally downward-left → `f2` (`12t`): sweeps low across water → `f3` (`8t`): snaps upward. | Phase II–III aerial punish / teleport follow-up. |
| `stagger_break` | `1×2` hold | `75t` (`1.25s`) | `f0` (`15t`): recoils backward dropping bell low, veil blown back → `f1` (`60t`): kneeling suspended in water, cracked bell flickering, chest exposed. | Triggered by **`Resonant Veil` parry** or **`CHIME BREAK!`** (`1.5× CRIT!`). |
| `phase_roar` | `1×2` one-shot | `54t` (`0.90s`) | `f0` (`18t`): bows deeply clutching cracked bell to chest → `f1` (`36t`): throws veiled head skyward, bell wide open screaming golden amber soundwave. | `66%` (**Tide Awakens**) & `33%` (**Last Tolling**). |

### C. Separate Runtime FX Layers (Procedural Canvas or `2×2` FX Sheet)
- **`chime_ring_fx`:** Expanding crisp concentric **cyan-brass sonic ring** (outer rim golden-amber = blight, inner rim pale-cyan = water resonance). `speed = 460 px/s`, `life = 2.0s`. **Parryable with `Resonant Veil` (`F`) → reflects straight back at `2.0×` DMG (`10 DMG`) and triggers `CHIME BREAK!` stagger!**
- **`tide_surge_fx`:** Dark slate-teal wall of churning spring water rising `92 px` tall across the sunken floor; forces player onto grounded stone plinths or mid-air jump/pogo!
- **`dropping_chain_fx`:** Vertical tarnished brass chain + jagged amber hook plunging straight down from ceiling arches (`tell`: `0.55s` thin vertical amber shimmer before drop!).

---

## 2. 3-Phase Soulslike Arena & Moveset
- **Arena Geometry:** Flooded circular cistern with **central wide stone causeway (`560 px`)** flanked by **2 raised grounded arched stone plinths (`180 px`, `+96 px` height)** that stay dry when the tide rises!
- **Phase I (`100–66%` · *Muffled Prayer*):** `Chime Ring` (single horizontal sonic wave), `Tide Sweep` (jumpable floor surge), `Dropping Chains` (`3` vertical ceiling plunges).
- **Phase II (`66–33%` · *The Flooded Choir*):** Roar → raises arena water level for `7s` (forcing duel across dry stone plinths + aerial jumps!); alternating dual `Bell Echo` rings (jump high / Hollow-Step low).
- **Phase III (`<33%` · *The Last Tolling*):** Cold cyan lanterns dim; **3-beat Toll Combo** (`Chime Ring → Teleport Dive → Flood Surge`). Interrupting her bell glow during the final `16t` of `tell` triggers **`CHIME BREAK!`** stagger (`1.5× CRIT!`).

---

## 3. Acquired Player Ability — **`Resonant Veil`** (*Timed Bell Parry / Reflect*)
- **Input:** `F` (`PARRY` touch button on mobile) · **Cost:** `14` Stamina · **Window:** `0.22s` active chime ring, `0.34s` recovery.
- **Effect:** Emits a crisp cyan-brass sanctuary bell shield around the Vowbreaker. Any projectile (`arrow`, `thorn_fan`, `chime_ring`, `debt_rune`) hitting during the window **reflects at `2.0×` damage**, refunds **`+18` stamina**, plays a resonant bronze chime, and staggers nearby melee attackers!
- **Metroidvania Gate:** Rings sealed **Brass Echo-Gates** opening shortcuts into Zones 7 & 10.
