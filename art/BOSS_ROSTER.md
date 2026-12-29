# THORNVOW: The Amber Debt — Master 11-Boss Design Bible

> **Structure:** **10 Debtor Bosses** (each holding one **Debt-Seal** and granting one **unique acquired ability** for combat + parkour traversal) + **Boss #11 Final Boss** (**Malveth**, who mirrors all 10 powers and closes the story).
> **Status:** Design Blueprint (awaiting user approval before implementing/generating new assets).
> **Canon:** Aligned with [LORE_BIBLE.md](LORE_BIBLE.md) and per-boss zone mobs in [ZONE_MOB_ROSTER.md](ZONE_MOB_ROSTER.md) (**0% → 100% Amber Debt Gradient** · clean **emerald/cyan/bone** = uncorrupted, **molten amber/ochre/obsidian** = Gilded Marrow).

---

## Progression & Ability Slot Architecture

To avoid button bloat as the player grows from `0` → `10` absorbed abilities, every acquired power maps cleanly to **intuitive contextual inputs** sharing our existing **Stamina (`100`) / Hollow-Step** loop:

| Control Slot | Input (Desktop / Touch) | Acquired Abilities That Upgrade / Plug Into It |
|---|---|---|
| **Down-Air Slam** | `S` / `↓` + `Attack` in air | **#01 Antler Breaker** |
| **Parry / Counter** | `F` / `PARRY` button | **#02 Resonant Veil** · **#04 Gilded Plating** *(hold `F`)* |
| **Grapple Hook** | `Q` / `HOOK` *(near lantern/mob)* | **#03 Lantern Hook** |
| **Jump / Mid-Air** | `Space` *(double tap / hold)* | **#05 Twin-Fang Pounce** *(2nd air leap)* · **#07 Blind-Gale Glide** *(hold in air)* |
| **Summon Prop** | `G` / `SPORE` | **#06 Spring-Bloom Spore** *(portable Bounce-Cap)* |
| **Hollow-Step Dash** | `Shift` / `DASH` *(34 stam)* | **#09 Amber Blink** *(decoy husk on perfect phase)* |
| **Ranged Skill** | `E` / `Right-Click` *(outside tablet)* | **#08 Debt-Sigil Volley** *(3 piercing amber runes)* |
| **Ultimate Finisher** | `U` / `R+ATK` *(full resonance)* | **#10 Vow-Sever** *(armor-breaking execution slash)* |

---

## ACT I — The Outer Rim

### Boss #01 — **THORNHORN (*Vaelor, First of the Five*)** · *(LIVE)*
- **Zone:** Z5 — *Charnel Shrine of Vaelor* (`100%` localized Debt · `bg_boss_shrine.jpg`)
- **Sin:** **Hoarding.** Tore the cracking Heart-Sap Core from the Shrine arch and nailed it inside his ironwood ribs to stop anyone from claiming it.
- **Silhouette & Palette:** Colossal (`2.0×` hero) black-grey ironwood bark, hollow birch-bone stag skull mask, towering crystal-tipped antlers, blazing **molten amber core** behind cracked ribs.
- **3-Phase Soulslike Fight (`84 HP`):**
  - *P1 (100–66% · The Iron Vigil):* `Root Slam` (single wave), `Root Cleave` (close warning zone), `Antler Charge` (dais crash → **`STAGGERED! 1.5× CRIT!`**), `Bramble Volley` (`4` seeds).
  - *P2 (66–33% · Cracked Ribs):* Roar burst → unlocks **`Leap Slam`** (`2 DMG` meteor + danger reticle + twin waves), twin-wave `Slam`, `Charge → Slam` combo.
  - *P3 (<33% · The Marrow Breaks):* Double `Antler Charge`, aimed 5-thorn **`Thorn Fan`**, `Leap Slam → Thorn Fan` mix-ups.
- **Acquired Ability — `Antler Breaker` *(Down-Air Ground Slam)*:**
  - *Trigger:* `↓` + `Attack` while airborne (costs `18` stamina).
  - *Combat:* Drops swiftly into the floor, releasing twin mini amber shockwaves (`4 DMG` + stun on light mobs).
  - *Parkour / Gate:* **Shatters cracked glowing floor-seals** — opening the drop straight down into **Act II · Zone 6 (*The Drowned Reliquary*)**!

---

## ACT II — The Sunken & Hanging Sanctuaries

### Boss #02 — **Sister Mirelle, the Sunken Choir**
- **Zone:** Z6 — *The Drowned Reliquary* *(2K BG already generated: [drowned_reliquary.jpg](environments/drowned_reliquary.jpg)!)*
- **Sin:** **Silence.** Drowned the temple priests in clean spring water to mute their Marrow-screams; her cracked brass lantern-bell still rings beneath the dark tide.
- **Silhouette & Palette:** Tall levitating elven shade (`1.5×` hero) in soaked slate-teal & tarnished emerald vestments, blindfold of braided wet roots, trailing chain holding a **cracked brass bell oozing golden Marrow**; zero pink/purple.
- **3-Phase Soulslike Fight (`105 HP`):**
  - *P1:* `Chime Ring` (expanding circular soundwave — jump or phase!), `Tide Sweep` (horizontal dark-water surge), `Dropping Chains` (3 vertical amber-hooked plunges).
  - *P2:* Raises flooded arena floor periodically (only **grounded arched plinths** stay dry!); casts dual alternating `Bell Echo` rings.
  - *P3:* Arena dims to cold cyan lanterns; **3-beat Toll Combo** (`Chime → Teleport Dive → Flood Surge`). Striking her cracked bell during wind-up triggers **`CHIME BREAK!`** stagger.
- **Acquired Ability — `Resonant Veil` *(Timed Parry / Reflect)*:**
  - *Trigger:* `F` (`PARRY`, `14` stamina, generous `0.22s` bell-ring window).
  - *Combat:* Parrying arrows, thorn fans, or bell waves **reflects them back at `2.0×` damage** and triggers a stun chime!
  - *Parkour / Gate:* Rings **sealed Brass Echo-Gates** across Zones 7 & 10.

### Boss #03 — **Korrath, Keeper of the Hanging Lanterns**
- **Zone:** Z7 — *The Hanging Ossuary* (wind-swept ironwood spires high above Z2's rope bridges; cold grey-green mist + flickering tarnished brass cages)
- **Sin:** **Abandonment.** Hung deserters inside ironwood lantern cages to starve over the mist while he locked himself inside the upper belfry.
- **Silhouette & Palette:** Gaunt towering skeletal warden (`1.75×` hero) in ragged olive watch-cloak, wearing a **crown of tiny chained ironwood cages** swinging with pale ember sparks; wields a **long brass lantern-chain flail**.
- **3-Phase Soulslike Fight (`115 HP`):**
  - *Arena:* **3 tall grounded stone spires** separated by abyss gaps with **overhead brass lantern hooks**!
  - *P1:* `Chain Whip` (cross-gap sweep), `Cage Drop` (hurls a burning amber cage onto one spire forcing a jump!), `Reel-In` (tethers player unless Hollow-Stepped).
  - *P2:* Swings dynamically from pillar to pillar; ignites 1 spire floor briefly per combo.
  - *P3:* **Triple-Lantern Pendulum** — swings across all 3 spires raining embers; severing his lantern tether mid-swing drops him to a spire for massive `CRIT!` punish.
- **Acquired Ability — `Lantern Hook` *(Grapple-Tether)*:**
  - *Trigger:* `Q` (`HOOK`, `12` stamina) when near any glowing brass hook, Lantern-Post, or airborne enemy.
  - *Combat:* Zips cleanly into airborne enemies (**Bramble Wasps**, **Tamsin**, **Serrin**) resetting your jump momentum!
  - *Parkour / Gate:* Crosses massive **wide chasms & high brass anchors** in Zones 8–14.

### Boss #04 — **Orrin, the Sap-Forger**
- **Zone:** Z8 — *The Amber Foundry* (subterranean furnace carved into petrified roots; warm iron-soot, crucible glow, spilling liquid gold Marrow!)
- **Sin:** **Avarice.** Harvested and boiled the Root-Mother's sap into molten armor plates for the Conclave, sealing miners alive inside cooled amber moulds.
- **Silhouette & Palette:** Massive broad-shouldered bark-smith (`1.85×` hero), dark soot-ironwood carapace plated in jagged forged **molten amber pauldrons**, furnace-vent helmet glowing hot gold, dragging a **colossal stone crucible hammer**.
- **3-Phase Soulslike Fight (`135 HP`):**
  - *P1:* Slow terrifying `Crucible Slam` (delayed overhead smash → lava-like amber puddle), `Molten Backhand`, `Anvil Charge`.
  - *P2:* **Pours boiling Marrow** across outer thirds of the floor, shrinking safe space into a tense center duel; gains **Hardened Amber Guard** (must break with `Antler Breaker` or behind-back strikes!).
  - *P3:* Hammer ignites crimson-gold; chains `3-Hit Furnace Combo` ending in a **Meteor Pour** that creates hardened pillars you can jump/wall-jump onto!
- **Acquired Ability — `Gilded Plating` *(Charged Guard / Amber Burst)*:**
  - *Trigger:* Hold `F` (`20` stamina drain while braced).
  - *Combat:* Forms a jagged amber-bark shell absorbing **1 full heavy blow (`0 DMG`)**, then erupts in a knockback shard burst (`5 DMG`)!
  - *Parkour / Gate:* Lets you walk safely across brief **scorched amber-hazard floors** inside Acts III–IV.

---

## ACT III — The Briar Depths & Sky Belfry

### Boss #05 — **Kestrel & Fang, the Briar-Twins** *(Duo Boss!)*
- **Zone:** Z9 — *The Briar Kennels* (gnarled root cages, splintered bone troughs, deep twilight forest fog matching Z4's roots!)
- **Sin:** **Cruelty.** Bred starved **Marrow-Hounds** (`thorn_stalker` family!) chained together on poisoned sap until their bodies grew back fused by glowing root-tethers.
- **Silhouette & Palette:** **Two distinct giant wolf-hounds** (`1.2×` hero length each) — **Kestrel** (lean ash-olive jumper with pale bone crown) & **Fang** (broader dark-ironwood bruiser oozing molten amber), linked by a **glowing elastic briar-chain**.
- **3-Phase Soulslike Fight (`90 HP` each, shared Phase triggers):**
  - *P1:* Alternating pincer attacks! `Kestrel` leaps overhead from far wall while `Fang` charges low along the floor — jump/pogo one, Hollow-Step the other!
  - *P2:* Pulling their **Briar-Chain taut** across the arena creates a razor glowing clothesline (jump or **Lantern Hook** over it!).
  - *P3:* Killing one triggers **Last Hound Howl** — the survivor absorbs the tether, doubling speed and chaining rapid double-pounce combos!
- **Acquired Ability — `Twin-Fang Pounce` *(Directional Double-Jump / Air-Dash Reset)*:**
  - *Trigger:* Tap `Space` again in mid-air (`15` stamina) for a crisp forward-up feral leap!
  - *Combat & Parkour:* Extends every parkour jump arc AND **resets automatically** when landing an aerial pogo strike on any enemy!

### Boss #06 — **Mycelia, Matron of Rot**
- **Zone:** Z10 — *The Spore Catacombs* (vast damp root-cavern glowing with oversized pale-jade **Spring-Cap** mycelia, ancient mossy tombs & hanging fungal sacs)
- **Sin:** **Decay.** Refused to let Oakharrow's dead turn to ash — cultured endless living fungal husks over their graves to pretend the kingdom stayed alive.
- **Silhouette & Palette:** Serene yet grotesque **giant pale-emerald mushroom canopy** (`1.8×` hero) draped over a hunched skeletal root-oracle holding a glowing jade censer; amber blight only burns in her hollow eye sockets.
- **3-Phase Soulslike Fight (`140 HP`):**
  - *P1:* Launches drifting **burst spore mines** (pop or parry!), spawns **Marrow-Ticks (`briar_slime`)** from tomb mounds, casts `Root Eruption`.
  - *P2:* **Giant Arena Bounce-Caps** burst up from floor — she floods the low ground with toxic jade fog, forcing you to duel **mid-air between giant mushrooms**!
  - *P3:* Overhead cap splits wide firing cascading amber-green spore rings; knock her off her perch with `Lantern Hook` + `Antler Breaker` for huge damage!
- **Acquired Ability — `Spring-Bloom Spore` *(Portable Bounce-Cap Mushroom)*:**
  - *Trigger:* `G` (`SPORE`, `26` stamina, 1 active cap at a time, lasts `6s`).
  - *Combat & Parkour:* Roots an instant **giant emerald Spring-Cap mushroom** right beneath your feet (`vy = -1040` vertical vault anywhere — unlocks secret vertical shafts & aerial dodges against floor waves!).

### Boss #07 — **Serrin, Blind-Wing Sentinel**
- **Zone:** Z11 — *The Gale Belfry* (open sunlit-to-stormy stone parapet high above the clouds; shredded olive banners whipping horizontally in fierce wind!)
- **Sin:** **Blindness.** Tore out his own eyes with thorns rather than watch the Conclave bleed the Root-Mother — now judges every intruder purely by the sound of wind and footsteps.
- **Silhouette & Palette:** Sleek winged avian-masked warrior (`1.45×` hero), carved bone hawk-helm with ironwood blindfold spike, **huge layered parchment-olive leaf-cloak wings**, wielding **twin curved wind-sabers** with faint amber edges.
- **3-Phase Soulslike Fight (`150 HP`):**
  - *P1:* Ultra-fast horizontal `Gale Dash` slices, diving diagonal `Talon Plunge`, curving `Feather Crescent` blades (great for `Resonant Veil` parry!).
  - *P2:* **Crosswind Shifts** physically push the player left or right across the parapet! He hovers high calling vertical updraft columns.
  - *P3:* **Eye of the Storm** — blindingly crisp 4-hit saber dance culminating in a soaring hurricane slam (**stay airborne via `Twin-Fang Pounce` + `Spring-Bloom Spore`!**).
- **Acquired Ability — `Blind-Gale Glide` *(Aerial Leaf-Glide & Updraft Catch)*:**
  - *Trigger:* Hold `Space` while falling (`6` stam/s drain while gliding).
  - *Combat & Parkour:* Smooth low-gravity horizontal glide riding updraft vents & wind currents — effortless control over high-altitude Zones 12–14!

---

## ACT IV — The Ascent of Debt

### Boss #08 — **Aldous, the Bone-Scribe**
- **Zone:** Z12 — *The Ossuary Steps* (infinite ascending mossy stone archive carved with thousands of stacked Oath-Tablets, floating brass braziers & drifting ash-gold dust)
- **Sin:** **Heretic Hubris.** Rewrote Oakharrow's history into the stone tablets, erasing the Root-Mother's murder so future generations would worship the Five as gods.
- **Silhouette & Palette:** Skeletal robed archivist (`1.6×` hero) levitating inside a **halo of 6 orbiting carved slate Oath-Tablets** inlaid with glowing molten amber runes, gripping a jagged ironwood quill-halberd.
- **3-Phase Soulslike Fight (`160 HP`):**
  - *P1:* Orbiting tablets act as **rotating directional shields** while firing linear `Debt-Rune` lances (parryable!).
  - *P2:* Slams tablets into the floor forming **temporary stone cover walls** & summons glowing floor glyphs that detonate in 1-2-3 order (`memory pattern!`).
  - *P3:* **Unbound Chronicle** — all 6 tablets orbit at blistering speed, collapsing inward for a devastating room-wide crush unless you shatter them with `Antler Breaker` or phase through via Hollow-Step!
- **Acquired Ability — `Debt-Sigil Volley` *(3 Piercing Amber Runes)*:**
  - *Trigger:* `E` / `Right-Click` (`24` stamina, away from Waystone tablets).
  - *Combat:* Fires **3 glowing amber-edged sigils** that hover briefly before piercing straight through targets toward your aim cursor (`3×3 DMG` + shreds stone shields!).

### Boss #09 — **Tamsin, Queen of the Hollow Swarm**
- **Zone:** Z13 — *The Glass Sap-Vats* (massive shattered conservatory dome dripping amber honeycombs inside cracked pale glass & dark bark ribs — homeland of the **`bramble_wasp`** swarm!)
- **Sin:** **Parasitism.** Hatched thousands of ironwood wasps inside the living sap-vats to strip stray travellers dry and feed fresh marrow back to the Spire.
- **Silhouette & Palette:** Towering armored hornet empress (`1.9×` hero) with **4 massive stained-parchment leaf-veined wings**, gilded ochre-obsidian segmented thorax, ironwood crown antennae, and twin curved **blighted thorn-stinger spears**.
- **3-Phase Soulslike Fight (`170 HP`):**
  - *Arena:* Broken vertical glass columns & elevated stone ledges over amber honeycomb pits!
  - *P1:* High-speed aerial `Stinger Dive` chains + summons pairs of **`bramble_wasp`** escorts (grapple/pogo targets!).
  - *P2:* Fires spiraling `Honeycomb Barrage` darts & hangs from the ceiling shaking down jagged amber needles!
  - *P3:* **Royal Frenzy** — vanishes in a blink (`afterimage tell!`) appearing behind you for rapid backstab dives; punish with **timed Hollow-Step!**
- **Acquired Ability — `Amber Blink` *(Upgraded Hollow-Step Decoy)*:**
  - *Passive Upgrade to `Shift` Phase-Dash:* Whenever you trigger a **Perfect Phase-Through (`PHASED!`)**, you leave behind a **glowing amber decoy husk** that explodes `0.6s` later (`6 DMG` AoE stun + keeps `+12` stamina refund!).

### Boss #10 — **Lord Halden, 5th Warden & Gatekeeper**
- **Zone:** Z14 — *The Weeping Spire Bridge* (monumental narrow storm-swept stone cathedral bridge overlooking ALL four biomes below; roaring amber lightning & rain!)
- **Sin:** **Devotion.** The last loyal Warden who refused to break his vow even after the other Four rotted — guarding Malveth's door out of blind, tragic duty.
- **Silhouette & Palette:** Classic colossal *Soul-of-Cinder* duelist (`1.7×` hero): heavily weathered blackened-ironwood plate armor, broken antler greathelm weeping molten streaks through the visor, dragging a **split double-pronged root greatsword**.
- **3-Phase Soulslike Fight (`200 HP` — Pure Duel Mastery!):**
  - *P1:* Crisp, relentless swordplay — delayed Soulslike `Overhead Cleave` (`roll-catch timing!`), `Thrust Lunge`, `Shoulder Bash`, and **guard stance** (requires `Antler Breaker` or `Debt-Sigil` to crack!).
  - *P2:* Blade ignites in blazing **Gilded Marrow**; combos expand to 4-hit arcs with sweeping flame-amber trails and leaping gap-closers.
  - *P3:* **Final Oath** — kneels briefly weeping amber sparks, then unleashes desperate lightning-fast **5-Beat Execution Chains**. No cheap adds — pure dodge, parry, aerial jump, and punish!
- **Acquired Ability — `Vow-Sever` *(Execution Finisher)*:**
  - *Trigger:* `U` *(unlocked once **Resonance Gauge** fills from parries, perfect Hollow-Steps, and crits!)*
  - *Combat:* A dramatic slow-mo **2-tick freeze-frame cross-slash** dealing massive **`18 DMG`**, shattering **ALL enemy shields & armor**, and resetting `50%` stamina!

---

## FINAL ACT — The Root-Mother's Throat

### Boss #11 (FINAL BOSS) — **MALVETH, Sovereign of the Gilded Marrow**
- **Zone:** Z15 — *The Root-Mother's Throat* (colossal circular cavern beneath Z5's empty Heart-Arch; the titanic dying **Root-Mother** pulses overhead bleeding rivers of liquid gold into dark mirror pools around a shattered throne!)
- **Sin:** **The First Sin.** The architect of the Thornvow — who convinced the Five to bleed their own creator alive so he could sit immortal inside her ribs forever.
- **Silhouette & Palette:** Mythic titanic god-figure (`2.4×` hero in Phase I–II, towering **cathedral-sized fused root-crown bust** in Phase III!): alabaster stag-seraph mask split down the middle, **six jagged golden-amber antlers branching into the ceiling roots**, ragged charcoal-ivory mantle, and a **void-bright boiling Heart of pure gold** shining where his heart should be.

#### 4-Phase Ultimate Climax (`320 HP` Total — Tests ALL 10 Acquired Abilities!)
1. **Phase I (100%–70%) — *The Sovereign's Trial***
   - Fights as a majestic fast greatsword-and-spear god mixing **Halden's delayed swings**, **Thornhorn's ground waves**, and **Serrin's wind-dances**.
2. **Phase II (70%–40%) — *Echoes of the Conclave***
   - Summons **blighted golden phantoms of the fallen Wardens** in rotating quick strikes — each countered directly by the power you stole:
     - *Mirelle Echo* bell wave → **`Resonant Veil` parry!**
     - *Orrin Echo* floor melt → **`Gilded Plating` / `Spring-Bloom Spore`!**
     - *Korrath Echo* hanging arena break → **`Lantern Hook` + `Blind-Gale Glide`!**
     - *Aldous Echo* shielded runes → **`Debt-Sigil Volley`!**
3. **Phase III (40%–10%) — *The Unbound Marrow***
   - Shatters the arena floor into **5 grounded floating-root monolith islands** above boiling golden sap. Uses **Tamsin's blink dives**, **Briar-Twins' chain sweep**, and massive **sky-splitting Heart-Beams** — requiring **`Twin-Fang Pounce` + `Lantern Hook` + `Blind-Gale Glide` + `Amber Blink`!**
4. **Phase IV (10%–0%) — *The Dying Heart (Interactive Finale)***
   - Malveth collapses onto the central root altar encased in a crackling amber shell; every beat sends slow desperate rings while the screen narrows. Crack the shell with **`Antler Breaker`**, survive the final **`Gilded Plating`** pulse, and execute him with **`Vow-Sever`**!

#### Ending — *Debt Repaid* (No Ability Drop)
- Malveth shatters into harmless drifting pale-green ash and warm spring rain. The **golden fog** clears across all 15 zones, the **Root-Mother** draws her final peaceful breath, and the **Vowbreaker** lays down the cracked vow-ring beside the silent Heart-Arch.
- Unlocks **New Game+ (*Ashen Oath*)**: replay from Zone 1 keeping **all 10 acquired abilities** and **all 3 Broken Oaths**!

---

## Visual Asset Plan (Google Flow `Nano Banana 3`, `2K`, `0 credits` When Ready)
- **Next highest-value Flow batch (only after your go-ahead!):**
  1. `bramble_wasp` 4-frame attack strip *(drag `art/enemies/bramble_wasp/master/master.png` into Flow)*
  2. **Boss #02 — Sister Mirelle** master still (`1:1`, `2K`, `#FF00FF`) + `2×2` attack strip
  3. **Zone 7 — *The Hanging Ossuary*** 2K BG (`16:9`, `2K`)
  4. **Boss #03 — Korrath** master still + `2×2` attack strip
