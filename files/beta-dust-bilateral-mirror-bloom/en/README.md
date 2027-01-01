# Mirrored Sprite Clusters From Airship Dust Tables

## What the video shows
On dark Twilight terrain, two acts contrast ordinary Terran landing dust against airship-stamped mirror clusters and gates. The bottom text shows stamped clusters or gates, added units, squad passage count and controls.

- **`[J]` Stock vs 9-Slot Mirror (Act 1)**: on the left, a stock Barracks lifts off and lands under stock dust tables, leaving brief grey puffs that fade away. On the right, a Science Vessel fires two 1-tick pulses 168 pixels apart — landing dust (`.lou`, slots `0`–`4`) then liftoff dust (`.lod`, slots `5`–`8`) — stamping 10 mirrored sprites (Flags, Psi Emitter, Turrets and Forge Overlays) across all 9 dust slots with `0` added units before parking above them.
- **`[K]` Valkyrie Mirror Corridor (Act 2)**: a Valkyrie flies a 4-waypoint curve pulsing `.lou` at each point to stamp four twin mirrored gates (8 sprites: Turret, Chrysalis, Comsat and Flag), after which five Vultures drive cleanly through all four gates (`Squad Passed: 5/5`).
- **`[L]` Reset**: reclaims all stamped standalone sprites via off-screen Pylon links and restores every modified table to stock.

## Concepts
```
 Stock 25-slot dust tables on airships (.lou / .lod)
   Pass 1 (slots  0..8)  ── spawns dust sprites 323..331 facing normally (flip=0)
   Pass 2 (slots 16..24) ── spawns dust sprites 323..331 forced horizontal flip (flip=1)
        │
 ① Swap dust art ── for 1 tick, swap image, drawing mode and hold script (289) on 323..331
        ▼
 ② 1-tick pulse  ── Order 71 state 3 runs .lou; Order 74 state 2 runs .lod
        │           temporarily zero Building Dimensions during Order 71 so tiles stay clear
        ▼
 ③ Fast restore  ── next tick restores DAT tables + Order 74 state 3 (shadow) + Order 150 (elevation)
```

### ① Calling stock airship `.lou`/`.lod` tables with forced horizontal mirror
→ Concept card: [Images and iscript](concepts/iscript.md) · [Current order](concepts/current-order.md)

[Terran Science Vessel](reference.md#dat-units-9) (image [Science Vessel (Base)](reference.md#dat-images-260)) and [Terran Valkyrie](reference.md#dat-units-58) (image [Valkyrie](reference.md#dat-images-939)) still carry 25-slot [Images.dat - Landing Dust Overlay](reference.md#eud-666778) (`.lou`, [Images Landing Dust Overlay Array](reference.md#eud-52217c)) and liftoff dust (`.lod`, [Images Liftoff Dust Overlay Array](reference.md#eud-523118)) tables.
- The engine reads those existing LO tables directly without replacing them. Pass 1 (slots `0`–`8`) spawns standalone sprites [Building Landing Dust Type1](reference.md#dat-sprites-323)–[Building Lifting Dust Type4](reference.md#dat-sprites-331) unflipped, while Pass 2 (slots `16`–`24`) applies an explicit horizontal mirror (`flip = 1`).
- That forced mirror applies even to non-turning images (`Graphics Turns = 0`). All six artwork IDs used here — [Flag](reference.md#dat-images-392), [Psi Emitter](reference.md#dat-images-394), [Missile Turret (Base)](reference.md#dat-images-296), [Forge Overlay](reference.md#dat-images-168), [Mature Chrysalis](reference.md#dat-images-78) and [Comsat Station](reference.md#dat-images-271) — have `Graphics Turns = 0`, yet spawn as crisp mirrored pairs.
- For one tick before the pulse, update [Sprites.dat - Image](reference.md#eud-666160) (`323`–`331`), [Images.dat - Drawing Function](reference.md#eud-669e28) (modes `0`, `13`, `14`, `16`) and [Images.dat - Iscript ID](reference.md#eud-66ec48) (`289`: `wait 125; goto` static frame-0 hold), then restore all rows on the very next tick.

### ② One-tick order pulses and protecting airship state
The landing and liftoff dust spawners live in Order 71 ([Land (Building)](reference.md#dat-orders-71)) state `3` and Order 74 ([Is Lifting Off](reference.md#dat-orders-74)) state `2`.
- While spawning the airship, temporarily clear [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) on its body/turret/shadow images (`260`–`262`, `939`–`940`) so lift-off animation calls become harmless no-ops.
- For the single Order 71 pulse tick, set [Units.dat - Building Dimensions](reference.md#eud-662860) to `0` on Vessel/Valkyrie so no building blockage stamps onto terrain, clear the grounded-building bit (`0x02`) in [Status Flags](reference.md#cunit-dc), set [Main Order State](reference.md#cunit-4e) to `3` and [Order Signal](reference.md#cunit-4f) `0x10`, and issue Order 71.
- On the next tick, restore all DAT tables, run Order 74 state `3` after `.lou` pulses to restore shadow height, and run Order 150 ([Reset Collision (2 Units)](reference.md#dat-orders-150)) to restore native airship elevation and flags.

```eps
function armLandLouPulse(u, uid) {
    if (uid == UID_VESSEL || uid == UID_VALKYRIE) {
        dwwrite(UNIT_PLACE_TBL + uid * 4, 0);          // zero footprint: no tile blockage
    }
    var ux = wread(u + 0x28); var uy = wread(u + 0x2A);
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFFFFFD);  // clear GroundedBuilding (0x02)
    bwrite(u + 0x20, bread(u + 0x20) & 0xBC);          // stop movement
    wwrite(u + 0x58, ux); wwrite(u + 0x5A, uy);
    bwrite(u + 0x4E, 3);                               // state 3: .lou dust spawner
    bwrite(u + 0x4F, bread(u + 0x4F) | 0x10);
    bwrite(u + 0x4D, ORD_LAND);                        // Land (Building) (71)
}
```

### ③ Reclaiming static standalone sprites
Because the clusters and gates are standalone sprites held by script `289`, stamping them adds zero units. On scene change or reset, the tracked sprite pointers from slots `323`–`331` are attached to off-screen temporary Pylons' auxiliary sprite field (`+0xD0`) and removed via `RemoveUnit` to return them cleanly to the sprite pool.

## Caveats
- **Dust sprites `323`–`331` are shared by all Terran buildings.** Restore them on the tick right after each pulse so normal Terran buildings like the left Barracks keep stock grey dust.
- **Order timer rebalancing can delay Order 74 by one tick.** Check whether the airship is still in Order 74 state `2` at the start of the next tick and hold restoration until the pulse completes.
- **Static standalone sprites consume the 2,500-slot sprite pool.** Reclaim old stamps through temporary Pylons when switching scenes or resetting.
- **Global DAT writes and order pulses must run in synced code.** The demo synchronizes `[J]`, `[K]` and `[L]` requests through an alliance command packet. → Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
