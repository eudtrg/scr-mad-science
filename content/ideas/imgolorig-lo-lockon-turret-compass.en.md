# Siege Barrels Painting Three-Color Light Rings

> Borrows the Battlecruiser's special overlay command to attach a glowing brush image to Siege Turrets and a Wraith nose, letting the engine compute barrel-tip world coordinates and stamp three-color rings plus a figure-8 ribbon in midair.

![Demo video](result/video.mp4)

## What the video shows
On dark Twilight terrain, three Siege Tanks sit locked in an equilateral triangle on the left while one Wraith waits on the right. The bottom HUD shows the current phase and the live count of stamped `Light Dots`.

- **Deploy and attach**: the three Siege Tanks unfold their legs and aim East at an unarmed Corsair, then glowing brush nibs attach to each turret and the Wraith.
- **Three-color compass and figure-8 ribbon**: as the Corsair orbits 16 waypoints, all three tanks hold `0` px chassis drift while their barrels sweep overlapping gold, cyan and green rings. On the right, the Wraith weaves a 12-waypoint figure-8 painting a cyan nose ribbon.
- **Detach and reset**: brush nibs detach cleanly, the Corsair exits, and the Wraith parks above the finished shapes. `[J]` reclaims dots and replays; `[L]` reclaims dots via off-screen Pylons and restores stock tables.

## Concepts
```
 ① Special attach (imgolorig 543) ── borrow Battlecruiser anim 7 for 1 tick to spawn child image 543
     │                               engine updates offsets from stankt.loa / phoenix.lol on every turn
     ▼
 ② Periodic stamping (sprol)      ── redirect image 543 to script 249 (3f -> 309) or 232 (2f -> 373)
     │                               stagger 3 turrets mod 3 so sprite 309 cycles gold, cyan and green
     ▼
 ③ Hold and cleanup               ── stamped dots stay in wait loop 289 until reset
                                     Order 174 strips the brush nib; Pylon auxiliary cleanup reclaims dots
```

### ① LO-tracked brush attach — the engine computes barrel and nose coordinates
→ Concept card: [Images and iscript](../../concepts/iscript.md) · [Transport slots and subunits](../../concepts/transport-and-subunits.md)

Animation `7` (CastSpell) of Battlecruiser iscript `66` runs `imgolorig(543)`, the command that spawns the Yamato charge orb. It creates child image `543` on the same sprite with the special-overlay (LO) tracking flag set. Whenever the main image has a special LO file (`stankt.loa` on Siege Turret `254`, `phoenix.lol` on Wraith `243`), every facing change automatically reads the first coordinate pair and updates child image `543`'s offset.
- Only during spawn do we set [Images.dat - Iscript ID](ref:eud-66ec48) `66` and [Images.dat - Use Full Iscript](ref:eud-66d4d8) `1`, restoring them immediately; shadow `219` uses script `250` (`wait 2`, `end`).
- Order 144 ([Use Ability (Plague)](ref:dat-orders-144)) with [Orders.dat - Energy Technology](ref:eud-664e00) `44` and [Orders.dat - Animation](ref:eud-664d40) `7` fires at the unit's own feet for 1 tick. Aligning waypoints and targets to current [Position X](ref:cunit-28)/Y and clearing turning/nobrk bits in [Movement Flags](ref:cunit-20) reaches [Main Order State](ref:cunit-4e) `2` in 1 tick.
- Trigger coordinate math is skipped specifically for barrel/nose dot positions; the Corsair orbit and Wraith figure-8 still use waypoint arrays and distance checks.

```eps
function armAttachBrush(u, brushIscriptId) {
    if (u == 0) return 0;
    bwrite(IMAGES_FULL_ISC + IMG_BRUSH_NIB, 0);          // 543: survives parent order changes
    dwwrite(IMAGES_ISCRIPT + IMG_BRUSH_NIB * 4, brushIscriptId); // 249 (3f) or 232 (2f)
    var ux = wread(u + 0x28); var uy = wread(u + 0x2A);  // align target & waypoints to unit pos
    wwrite(u + 0x10, ux); wwrite(u + 0x12, uy);
    wwrite(u + 0x18, ux); wwrite(u + 0x1A, uy);
    wwrite(u + 0x1C, ux); wwrite(u + 0x1E, uy);
    wwrite(u + 0x58, ux); wwrite(u + 0x5A, uy);
    dwwrite(u + 0x5C, 0); bwrite(u + 0x57, 0);
    bwrite(u + 0x20, bread(u + 0x20) & 0xF5);            // clear turning & nobrk bits
    bwrite(u + 0x4E, 0); bwrite(u + 0x85, 0);
    bwrite(u + 0x4D, ORD_ATTACH_CAST);                   // Order 144: plays anim 7
    return 1;
}
```

### ② Periodic stamping and three-color split — one sprite paints three rings
Setting [Images.dat - Use Full Iscript](ref:eud-66d4d8) to `0` on child image `543` prevents parent idle or move transitions from interrupting its loop. The turrets run script `249` (`sprol 309` every `3` ticks), while the Wraith runs script `232` (`sprol 373` every `2` ticks).
- Staggering the three turrets' attach ticks by `1 mod 3` puts each turret's `sprol 309` on its own residue frame; each frame, [Sprites.dat - Image](ref:eud-666160) `309` cycles gold (`531`, [Images.dat - Drawing Function](ref:eud-669e28) `9`), cyan (`524`, `9`) and green (`523`, `13`).
- All three dot images use script `289` (`wait 125` loop) so stamped dots stay visible until reset.
- Turret tracking assigns siege cannon to [Units.dat - Air Weapon](ref:eud-6616e0) on [Sub Unit](ref:cunit-70) with [Weapons.dat - Target Flags](ref:eud-657998) `3` and [Weapons.dat - Minimum Range](ref:eud-656a18) `0`, pinning [Ground Weapon Cooldown](ref:cunit-55) and [Air Weapon Cooldown](ref:cunit-56) to `15` so [Attack (Subunit)](ref:dat-orders-22) tracks without firing.

```eps
function prepareNextTurretStampColor() {
    if (goldModLocked == 0) { T.setTurretStampImage(T.IMG_DOT_GOLD); return; }
    var nextMod = (tick + 1) % 3;                        // prepare sprite 309 for next tick
    if (nextMod == goldMod) T.setTurretStampImage(T.IMG_DOT_GOLD);
    else if (nextMod == (goldMod + 1) % 3) T.setTurretStampImage(T.IMG_DOT_CYAN);
    else T.setTurretStampImage(T.IMG_DOT_GREEN);
}
```

### ③ Brush detach and dot reclamation — two separate cleanup paths
Removing the brush nib from a unit and reclaiming the stamped dots in midair target two different structures.
- **Brush detach**: point the main image to script `289` (`full_iscript = 0`) and issue Order 174 ([Warp In (Unused)](ref:dat-orders-174)) with [Order Signal](ref:cunit-4f) `1` for 1 tick to strip child `543` at its exact facing, then restore DAT rows next tick and return turrets to [Guard (Subunit)](ref:dat-orders-4) and the Wraith to [Nothing 2 (Normal)](ref:dat-orders-23).
- **Independent dot cleanup**: scan [Sprite ID](ref:csprite-08) for `309`/`373`, link up to `24` per batch to off-screen Pylons' auxiliary sprite field (`0xD0`), call `RemoveUnit`, then clear sprite IDs after 3 ticks and restore all DAT rows.

## Caveats
- **Standalone effect and sprite pools are finite.** Leaving script `289` dots unchecked fills the pools and blocks further spawns, so cap the draw phase and reclaim on reset.
- **Global DAT rows are shared by all players.** Isolate turret, Wraith, sprite `309`/`373` and Order `144` changes from unrelated units and restore stock rows on reset.
- **Avoid reusing freed sprite slots mid-cleanup.** Pylon auxiliary cleanup waits 3 ticks before zeroing sprite IDs, so run reclamation together during a reset phase.
- **Sync hotkey input in multiplayer.** The demo forwards local [Virtual Key Array](ref:eud-596a18) input via alliance packets so every client executes on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
