# Over-HP Battlecruisers and a 22,500-HP Siege Tank

> Because the map loader spawns `THG2` units before applying `UNIx`, setting max HP to 10 and 1 still produces a 500/10 Battlecruiser and a 150/1 Tank. A 100% heal beacon cuts the Battlecruiser down to 10/10 for an ambush kill, while Siege Mode scales the Tank 150× to 22,500/150.

![Demo video](result/video.mp4)

## What the video shows
Two arenas place a `UNIT` control (left) beside a `THG2` over-HP unit (right). The bottom HUD tracks live HP, enemy kills and total damage absorbed by the Siege Tank.

- `[J]` **500/10 Battlecruiser and 100% heal cut**: `UNIx` lowers Battlecruiser max HP to `10`. The left `10/10` control explodes quickly under 4 Marines, while the right `500/10` Battlecruiser clears 2 Marines and a Goliath with over 400 HP left. Stepping onto the green 100% heal beacon drops its HP from `431` to `10`, and 3 ambushing Marines north of the beacon immediately finish it off.
- `[K]` **150/1 Tank → 22,500/150 Siege Tank**: `UNIx` lowers only Tank Mode max HP to `1` while leaving Siege Mode at stock `150`. The left `1/1` Tank dies in one volley, while the right `150/1` Tank morphs into a `22,500/150` Siege Tank that absorbs over 1,600 damage from 3 Battlecruisers, 3 Siege Tanks, 2 Reavers and 5 Dragoons while shelling the enemy ground force.
- `[L]` **Reset**: pulls a fresh `THG2` backup unit from off-screen and restarts the active scene.

## Concepts
```
 Map load order:  ① Spawn THG2 units (stock max HP) ─▶ ② Apply UNIx (max HP 10 & 1) ─▶ ③ Spawn UNIT (10/10 & 1/1)
                      │
                      ├─ 500/10 Battlecruiser ── ModifyUnitHitPoints(100%) → clamps to new max HP (10)
                      │                                                      → ambush Marines finish it
                      │
                      └─ 150/1 Tank           ── Siege transform: curHP (150) × newMax (150) ÷ oldMax (1)
                                                 → no upper clamp → 22,500/150 Siege Tank
```

### ① `THG2` loads before `UNIx` — creating 500/10 and 150/1 units
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md)

The map loader creates `THG2` unit records (`flags = 0`) first, then writes `UNIx` custom stats into [Units.dat - Max HP](ref:eud-662350), and finally spawns normal `UNIT` entries.
- Even though `UNIx` sets [Terran Battlecruiser](ref:dat-units-12) max HP to `10` and [Terran Siege Tank (Tank Mode)](ref:dat-units-5) max HP to `1`, the earlier `THG2` units keep stock `500` and `150` in [HP](ref:cunit-08).
- The `UNIT` controls created after `UNIx` receive the modified max HP and start at `10/10` and `1/1`.

### ② The 100% heal paradox — resetting HP to the lowered maximum
The stock trigger action `ModifyUnitHitPoints(..., 100)` multiplies the unit's current [Units.dat - Max HP](ref:eud-662350) by the given percentage and writes the result directly into [HP](ref:cunit-08).
- When the Battlecruiser reaches the green 100% heal beacon with 431 HP left, the engine writes `10 × 100% = 10`, slashing HP from 431 down to `10/10` (about a 97.7% loss).
- The 100% heal action itself leaves 10 HP intact rather than killing outright, so the 3 Marines ambushing north of the beacon destroy the Battlecruiser immediately afterward.

```eps
// tech.eps is read-only, inspecting unit IDs, coordinates and whole HP
function getHpWhole(u) {
    if (!isAliveUnit(u)) return 0;
    return dwread(u + 0x08) >> 8; // whole-number part of fixed-point HP
}
```

### ③ Siege Mode proportional HP scaling — 150× with no upper clamp
→ Concept card: [Temporary unit type swap](../../concepts/type-swap.md)

When [Terran Siege Tank (Tank Mode)](ref:dat-units-5) transforms into [Terran Siege Tank (Siege Mode)](ref:dat-units-30), the engine preserves its HP ratio using `curHP × newMaxHP ÷ oldMaxHP` without clamping to the new maximum.
- With Tank Mode max HP set to `1` in `UNIx` and Siege Mode left at stock `150`, the ratio multiplier is `150 ÷ 1 = 150×`.
- Reaching the transform step at full `150` HP yields `150 × 150 ÷ 1 = 22,500`, creating a `22,500/150` Siege Tank. Any damage taken before the transform step lowers the scaled total proportionally.

```eps
// Beacon trigger in stage.eps: one stock 100% heal cuts over-HP down to 10
if (hx >= S1_BEACON_X - 44 && hx <= S1_BEACON_X + 44
    && hy >= S1_ROW_Y - 44 && hy <= S1_ROW_Y + 44) {
    s1HpBeforeHeal = s1HeroHpNow;
    boxLoc(LOC_BEACON, S1_BEACON_X, S1_ROW_Y, 56);
    ModifyUnitHitPoints(All, T.UID_BC, P1, LOC_BEACON, 100);
}
```

## Caveats
- **The 100% heal trigger alone does not kill the unit.** `ModifyUnitHitPoints(100%)` clamps HP to the lowered max (`10`); the destruction comes from follow-up fire by the ambushing Marines beside the beacon.
- **Siege Tank HP scales from its HP at the moment of transformation.** Losing HP before sieging produces `remaining HP × 150`, and unsieging back to Tank Mode divides by `150` again.
- **Over-HP units must be pre-placed in `THG2` at map load.** Units created later via `CreateUnit` use the modified `UNIx` max HP, so the demo parks extra `THG2` units off-screen and moves them in on `[L]` reset.
- **Over-HP spawning and 150× scaling need no direct HP or DAT writes.** The demo uses EUD only for [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0), local scene hotkeys ([Virtual Key Array](ref:eud-596a18)) and [firstPlayerUnit[0..11]](ref:eud-6283f8) HUD telemetry. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
