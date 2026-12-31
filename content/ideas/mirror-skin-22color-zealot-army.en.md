# A Protoss Army Shifting Colors Mid-Battle

> Uses the fact that six Protoss unit types share their hull graphics with their warp-flash images to stack translucent, tinted and white layers in real time. Through a full battle the army cycles 25 color recipes, matches projectile effects, parades 12 uniform colors, and detonates together.

![Demo video](result/video.mp4)

## What the video shows
On a clean arena with zero Supply Depots, 20 P7 Protoss units of 6 types (6 Zealots, 6 Dragoons, 2 Reavers, 3 Scouts, 1 Arbiter, 2 Carriers) battle a 20-slot purple P8 Terran and Zerg force. A single bottom HUD line displays the current act, uniform parade index (`01/12`–`12/12`), and final countdown.

- **Acts 1 & 2 (`First light` · `Rainbow rush`)**: P7 tints through 8 opening hues on an 18-tick beat, then shuffles every 6 ticks as projectiles, impacts, Interceptors and Scarabs track each wave's lead color.
- **Act 3 (`ONE ARMY 01/12 ~ 12/12`)**: every 18 ticks all 20 P7 units unify into one color (Pearl White through Smoked Steel) with matching shot modes.
- **Act 4 (`FINAL COLOR` → `One last flash`)**: after beat 12 closes, a `72`-tick countdown (`3, 2, 1`, ~3s on Fastest) ends in a mass `KillUnit` of P7.

## Concepts
```
 ① Same layer stack   ── swap sprite Player ID only (instant trim change, no rebuild)
     │
 ② Different stack    ── Order 174 (Warp In) clears old layers + rebuilds shaded hull and top layer
     │                   Order 119 (anim 21) casts stack lower overlays one by one
     │                   pose follow (275) & antiphase white blink (291) track live animations
     ▼
 ③ Order resume & FX  ── restore saved combat order & target (checking life and generation)
                         update 10 shot draw modes + tint active flight sprites by slot
```

### ① Coaxial warp-flash stacking — building 25 layered color recipes live
→ Concept card: [Images and iscript](../../concepts/iscript.md)

Six Protoss types — Zealot (`65`), Dragoon (`66`), Reaver (`83`), Scout (`70`), Arbiter (`71`) and Carrier (`72`) — share the exact same GRP artwork between their main hull and warp-flash images, letting stacked draw modes create rich colors live without baked sprites.
- `COAT` holds row `0` (unpainted) plus `25` active recipes (26 rows), pairing shaded armor (`10`) above flat fills (`1, 6, 10, 13, 16, 17`) with trim slots `0..9` (skipping P8's `7`). Same-stack swaps update sprite [Player ID](ref:csprite-0a) immediately with no rebuild.
- Different stacks run Order 174 ([Warp In (Unused)](ref:dat-orders-174)) to clear old layers and build hull + top layer, then cast Order 119 ([Use Ability (Dark Swarm)](ref:dat-orders-119), [Orders.dat - Animation](ref:eud-664d40) `21`, [Orders.dat - Use Weapon Targeting](ref:eud-664b00) `0`, [Orders.dat - Energy Technology](ref:eud-664e00) `44`) to insert lower layers.
- Overlay [Images.dat - Iscript ID](ref:eud-66ec48) uses `275` (follow pose) for normal coats and `291` (blink) for white (`17`), spacing double-white pairs by an odd tick count for steady antiphase glow.

```eps
function borrow(k, body, mode) {
    if (borrowed == 0) {
        bwrite(CAST_AIM + CAST, 0); bwrite(CAST_ANIM + CAST, 21);
        bwrite(CAST_TECH + CAST, 44); borrowed = 1;
    }
    bwrite(IMG_DRAW + KIND_BODY[k], body);               // shaded hull
    bwrite(IMG_DRAW + KIND_LAYER[k], mode);              // warp-flash overlay
    dwwrite(IMG_SCRIPT + KIND_LAYER[k] * 4, (mode == WHITE) ? BLINK : FOLLOW);
}
```

### ② Resuming combat orders and keeping hangars running
→ Concept card: [Current order](../../concepts/current-order.md)

Rebuilding a unit's image stack interrupts its active order, so `store()` saves [Main Order ID](ref:cunit-4d), [Order Signal](ref:cunit-4f), [Order Target X](ref:cunit-58), [Order Target Unit](ref:cunit-5c) and the target's [Uniqueness Identifier](ref:cunit-a5) before starting.
- After stacking, `resume()` validates target life, generation and P8 ownership ([Player ID](ref:cunit-4c) `7`), re-entering Reaver ([Idle (Reaver)](ref:dat-orders-58)/[Attack (Reaver)](ref:dat-orders-59)), Carrier ([Idle (Carrier)](ref:dat-orders-50)/[Attack (Carrier)](ref:dat-orders-53)) or [Attack Unit (Normal)](ref:dat-orders-10)/[Attack Move](ref:dat-orders-14). Arbiter init orders ([Units.dat - Computer Init Action](ref:eud-662ea0), [Units.dat - Human Init Action](ref:eud-662268)) are set to [Guard (Normal)](ref:dat-orders-2) to block [Cloak Nearby Units (Freezes the casting unit)](ref:dat-orders-131).
- For battle pacing, P7 types drop shields ([Units.dat - Has Shields](ref:eud-6647b0) `0`) with `1,800` [Units.dat - Max HP](ref:eud-662350), while P8 [Weapons.dat - Damage Amount](ref:eud-656eb0) is scaled down.

```eps
function resume(i) {
    var u = unit[i]; var o = keepOrder[i]; var foe = keepFoe[i];
    if (foe != 0 && (alive(foe) == 0 || bread(foe + 0xA5) != keepGeneration[i] || bread(foe + 0x4C) != 7)) foe = 0;
    if (KIND[i] == 2) o = (foe == 0) ? 58 : 59;          // Reaver order
    else if (KIND[i] == 5) o = (foe == 0) ? 50 : 53;     // Carrier order
    else if (o == 10 && foe == 0) o = 14;                // fallback Attack Move
    bwrite(u + 0x20, bread(u + 0x20) & 0xF5);
    bwrite(u + 0x4E, 0); bwrite(u + 0x4F, keepSignal[i]);
    bwrite(u + 0x54, 0); bwrite(u + 0x85, 0);
    dwwrite(u + 0x58, keepSpot[i]); dwwrite(u + 0x5C, foe);
    bwrite(u + 0x4D, o); kept[i] = 0;
}
```

### ③ Projectile tinting and timed mass detonation
Projectiles and impact overlays are single images, so they cannot stack multiple hull modes. Instead, `effects.eps` tracks each wave's representative draw mode and trim slot.
- `FX.sync()` writes one of five modes (`0, 6, 10, 16, 17`) to [Images.dat - Drawing Function](ref:eud-669e28) for 10 shot/impact images (`SHOTS`), using extended slots `8`/`9` in [Unit Color Table](ref:game-2c86) for white (`255`) and black (`0`).
- `FX.tintFlights()` scans [Sprite ID](ref:csprite-08) and [Player ID](ref:csprite-0a) for 8 flight sprites (`FLIGHTS`), updating every slot except P8's `7`, while `checkEnemies()` guards P8 hulls and turrets ([Sub Unit](ref:cunit-70)) at slot `7`.
- Exactly `72` ticks after beat 12 ends (`f468` → `f540`, ~3s at Fastest `42 ms/tick`), six neutral air bursts (`60`) fire and `KillUnit` clears P7.

## Caveats
- **Projectile draw-mode rows are global.** The 10 `SHOTS` entries have no per-owner split, and `tintFlights()` skips slot `7` rather than tracking the true firer.
- **Changing layer stacks pauses and re-enters combat orders.** Only same-stack trim swaps avoid rebuilding; different stacks rebuild via Order `174` and re-acquire targets through `resume()`.
- **Requires Protoss units whose warp flash matches their hull.** Corsairs and other races cannot use this Order `174` + `119` pair directly.
- **Run coat changes and table edits in synced code.** [Images.dat - Drawing Function](ref:eud-669e28), [Images.dat - Iscript ID](ref:eud-66ec48) and order writes must execute on the same frame on every client. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
