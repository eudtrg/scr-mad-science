# Corsair Ground Attacks With Unused Wing Lasers

> Wires the retail Corsair's intact ground-attack animations and unused 68-frame twin wing-laser graphic onto Neutron Flare. Normally air-only Corsairs gain an 8-tile homing bolt that engages ground armor, structures and aircraft.

![Demo video](result/video.mp4)

## What the video shows
On a dark Space Platform deck, P1 Corsairs engage P2 mechanical and Protoss targets across three scenes. Enemy HP and shields are tuned down and enemy weapon cooldowns are pinned to `25` so the cyan streams stay clear. The bottom HUD shows the active mode and kill counter.

- **`[H]` Stock vs Beta**: 5 Corsairs wait 6–8 tiles west of 3 Dragoons and 3 Siege Tanks for 1.5 seconds (`36` ticks) under stock rules, firing 0 shots. Once the patch applies, twin cyan bolts stream across 7–8 tiles and destroy all 6 ground units.
- **`[J]` 360 Radial Salvo**: 6 central Corsairs divide up a 12-unit compass ring of 6 ground units (3 Dragoons, 3 Siege Tanks) and 6 air units (2 Battlecruisers, 4 Scouts), firing outward in every direction.
- **`[K]` Base Siege Finale**: 8 Corsairs in a west crescent bombard a fortified outpost of 2 Pylons, 1 Nexus and 5 Photon Cannons from 8 tiles away until all 8 structures fall.

## Concepts
```
 ① Enable ground weapon ── Corsair (60): Ground Weapon = 100 · Max Hits (Ground) = 1
     │                     main script 369 already declares ground-attack start/repeat animations
     ▼
 ② Rewire weapon & flingy ── Weapon 100: Target Flags Air+Ground (3) · Range 256 · Homing (1) · Cooldown 12
     │                       Flingy 206: Sprite 507 (68f twin wing laser) · cruise speed 1600
     ▼
 ③ 68-frame cycle & impact ── Image 932 script 381 (17 dirs x 4 stages + missile damage)
                              Impact overlay 963 uses script 250 + draw function 3 for clean exit
```

### ① Activating the dormant ground-attack animation — the hull script is already intact
→ Concept card: [Images and iscript](../../concepts/iscript.md) · [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

The retail Corsair (`60`) has [Units.dat - Ground Weapon](ref:eud-6636b8) set to `130` (none) and [Units.dat - Max Hits (Ground)](ref:eud-6645e0) set to `0`, blocking ground attacks. Its main iscript `369`, however, still defines both ground-attack start and repeat animations, so assigning a ground weapon works without throwing rocks.
- Set Corsair's ground weapon to `100` (Neutron Flare, matching its air weapon) and ground max hits to `1`.
- Add the ground bit (`0x02`) to weapon `100`'s [Weapons.dat - Target Flags](ref:eud-657998) (`3` = air and ground). Raise [Weapons.dat - Maximum Range](ref:eud-657470) from stock `160` to `256` (8 tiles), switch [Weapons.dat - Behavior](ref:eud-656670) from instant (`2`) to homing (`1`), and raise [Weapons.dat - Cooldown](ref:eud-656fb8) from `8` to `12` so volleys space cleanly.
- Each Corsair aims at one target per shot and runs `attackwith` once (base damage `5`, damage factor `1`). In `[J]`, ground and air targets fall together because the 6 Corsairs split sectors around the ring and weapon `100`'s splash hits nearby enemies.

```eps
function applyBetaCorsair() {
    if (saved == 0) init();
    bwrite(UNIT_GND_WEAP + UID_CORSAIR, WEAP_FLARE);      // Corsair ground weapon = 100
    bwrite(UNIT_GND_HITS + UID_CORSAIR, 1);               // max ground hits = 1
    wwrite(WEAP_TGT_FLAGS + WEAP_FLARE * 2, origTgtFlg | 0x0002); // air + ground
    dwwrite(WEAP_MAX_RANGE + WEAP_FLARE * 4, LASER_RANGE);        // range 256 (8 tiles)
    bwrite(WEAP_BEHAVIOR + WEAP_FLARE, 1);                // homing flight
    bwrite(WEAP_COOLDOWN + WEAP_FLARE, LASER_COOLDOWN);   // cooldown 12
    wwrite(FLINGY_SPRITE + FLINGY_FLARE * 2, SPR_WING_LASER);     // sprite 507
    dwwrite(FLINGY_SPEED + FLINGY_FLARE * 4, LASER_SPEED);        // speed 1600 (~6.25 px/tick)
    dwwrite(IMG_ISCRIPT + IMG_WING_LASER * 4, ISC_WING_CYCLE);    // image 932 -> script 381
    dwwrite(IMG_ISCRIPT + IMG_IMPACT_FX * 4, ISC_CLEAN_END);      // impact 963 -> script 250
    bwrite(IMG_DRAW_FUNC + IMG_IMPACT_FX, DF_COLORLESS);          // draw function 3
    active = 1;
}
```

### ② Linking the 68-frame wing-laser graphic to a cruising projectile
→ Concept card: [Flingy](../../concepts/flingy.md)

Unreferenced retail sprite `507` points to `elbFireC.grp` (image `932`, 60×60), a 68-frame twin wing-laser sheet arranged in four 17-direction stages (`0`, `17`, `34`, `51`).
- Point weapon `100`'s flingy (`206`) [Flingy.dat - Sprite](ref:eud-6ca318) from `506` to `507` and set [Flingy.dat - Movement Control](ref:eud-6c9858) to `1` (weapon/partial control).
- Tune [Flingy.dat - Top Speed](ref:eud-6c9ef8) to `1600` (~`6.25` px/tick), [Flingy.dat - Acceleration](ref:eud-6c9c78) to `1600`, [Flingy.dat - Halt Distance](ref:eud-6c9930) to `800`, and [Flingy.dat - Turn Radius](ref:eud-6c9e20) to `127` so each bolt glides across 7–8 tiles over 35–40 ticks.
- Setting image `932`'s [Images.dat - Iscript ID](ref:eud-66ec48) to `381` cycles all four 17-direction stages cleanly and triggers `domissiledmg` on impact without going out of bounds.

### ③ Cleaning up the impact overlay and restoring stock rows
- Script `381`'s Death block spawns impact image `963` while applying damage. Because stock `963` draws a purple bubble, pointing its [Images.dat - Iscript ID](ref:eud-66ec48) to `250` (`wait 2`, `end`) and [Images.dat - Drawing Function](ref:eud-669e28) to `3` suppresses the stray purple artifact.
- Every modified row is saved in `init()` and restored verbatim by `restoreStock()`, which drives the first 1.5 seconds of scene `[H]`.

## Caveats
- **Every Corsair and Neutron Flare on the map shares these tables.** Unit, weapon, flingy and image rows are global; to restrict ground fire to specific units, assign a separate unit/weapon row or swap only during firing.
- **Stock Neutron Flare deals 5 base damage.** Targets in the demo fall quickly because stage setup lowers enemy HP and shields (Dragoons `12/10`, Tanks `18`, Nexus `34/34`). Adjust [Weapons.dat - Damage Amount](ref:eud-656eb0) to match normal combat durability.
- **The artwork depicts twin beams, but each shot spawns one projectile.** One Corsair fires one bullet at one target per cycle; radiating across multiple targets requires a squad splitting targets around the perimeter.
- **Apply key triggers and DAT switches in synced code.** The demo relays local [Virtual Key Array](ref:eud-596a18) input through alliance packets so every multiplayer client toggles the DAT tables on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
