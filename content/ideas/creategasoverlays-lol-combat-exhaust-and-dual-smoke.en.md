# Combat Units Venting Dual Vespene Gas and Steam

> Attaching the Refinery script (125) to combat units and pulsing secondary order 38 makes `creategasoverlays` spawn Vespene gas or gray steam from each unit's special overlay (`.lol`) coordinates. Toggling one resource count field flips both colors live without respawning.

![Demo video](result/video.mp4)

## What the video shows
Two symmetric 8-unit formations (air row: 2 Wraiths and 2 Battlecruisers; ground row: 2 Goliaths and 2 Siege Tanks) flank a central black strip and patrol in 4-leg maneuvers. The bottom text shows how many units are set to each smoke mode and the controls.

- **`[J]` Vanilla vs Emerald (Act 1)**: the left 8 units maneuver normally while the right 8 — Battlecruisers and Wraiths flying, Tanks and Goliaths rolling on the ground — vent emerald Vespene gas from each unit's direction-dependent `.lol` coordinates.
- **`[K]` Emerald vs Steam (Act 2)**: the left 8 run with resource count `228` (emerald gas) while the right 8 run with `0` (gray steam) side by side.
- **`[H]` Live Color Swap (Act 3)**: flips the gas and steam polarity on both sides in place with zero unit respawns.
- **`[L]` Reset**: restores every modified DAT entry and resets cleanly to Act 1.

## Concepts
```
 ① Assign Refinery script 125 ── for 1 spawn tick set main image Iscript ID = 125, shadow (308) = 250
        │                        restore immediately · set Movement Flags 0x08 to block walk anims
        ▼
 ② Pulse secondary order 38   ── write Secondary Order ID = 38 (Train) every 7–8 ticks
        │                        when buildQueue[currentBuildSlot] == 228 (empty),
        │                        engine resets secondary order to 23 and runs anim 20 (WorkingToIdle)
        ▼
 ③ Execute creategasoverlays  ── reads main image Special Overlay (.lol) for current frame
        │                        negates X when flipped · picks color from Resource Count (+0xD0)
        ├─ count != 0 ── image 430 (emerald Vespene gas, 16 ticks)
        └─ count == 0 ── image 435 (depleted gray steam, 10 ticks)
```

### ① `creategasoverlays` and special overlay (`.lol`) coordinates
→ Concept card: [Images and iscript](../../concepts/iscript.md) · [Current order](../../concepts/current-order.md)

The stock [Refinery](ref:dat-images-307) script `125` runs `playfram 0 → wait 5 → creategasoverlays 0` inside animation `20` (`WorkingToIdle`). The `creategasoverlays` opcode itself performs no resource-building check.
- It reads the **special overlay table** ([Images.dat - Special Overlay](ref:eud-667b00), `.lol` files) for the executing image's current facing frame and negates X automatically when horizontally flipped.
- [Terran Battlecruiser](ref:dat-units-12) ([Battlecruiser](ref:dat-images-218)), [Terran Wraith](ref:dat-units-8) ([Wraith](ref:dat-images-243)), [Terran Siege Tank (Tank Mode)](ref:dat-units-5) ([Siege Tank (Tank) Base](ref:dat-images-250)) and [Terran Goliath](ref:dat-units-3) ([Goliath Base](ref:dat-images-234)) all carry `.lol` tables, so smoke spawns at each unit's heading-dependent special overlay point (for instance, east-facing frame 8 sits at `(44, -5)` on Battlecruiser and `(21, -2)` on Wraith).
- Only for the single spawn tick, set the main image's [Images.dat - Iscript ID](ref:eud-66ec48) to `125`, [Units.dat - Start Direction](ref:eud-6605f0) to `0`, and [Refinery Shadow](ref:dat-images-308) to `250` (`wait 2; end`), then restore all three immediately.

### ② Pulsing secondary order 38 and flingy ground movement
→ Concept card: [Flingy](../../concepts/flingy.md)

In the training handler, when the current slot selected by [Build Queue Slot](ref:cunit-a4) holds `228` (empty), setting [Secondary Order ID](ref:cunit-a6) to Order 38 ([Train (Normal)](ref:dat-orders-38)) resets it to Order 23 ([Nothing 2 (Normal)](ref:dat-orders-23)) and invokes animation `20` directly.
- This never interrupts movement orders, though transitioning `38 → 23` clears [Secondary Order State](ref:cunit-e2), [Secondary Order Pos X](ref:cunit-e8) and [Unit beingBuilt](ref:cunit-ec) to `0`.
- Pulsing `Secondary Order ID = 38` every 8 ticks for emerald gas and every 7 ticks for shorter-lived gray steam keeps dense plumes flowing continuously during maneuvers.
- Because script `125` lacks walking animations, setting bit `0x08` in [Movement Flags](ref:cunit-20) blocks `Walking`/`WalkingToIdle` requests. Tanks and Goliaths stay on the ground with [Flingy Movement Type](ref:cunit-27) set to `0` and tuned speed/acceleration/turn values so they roll and rotate cleanly.

```eps
// Temporarily set the Resource Container bit to write Resource Count (+0xD0) on a combat unit
function setSmokeMode(u, uid, steamMode) {
    if (isAliveUnit(u) == 0) return 0;
    saveStock();
    var si = stockIdxForUnit(uid);
    var oldFlags = savedTraitFlags[si];
    dwwrite(UNITS_TRAIT_FLAGS + uid * 4, oldFlags | FLAG_RES_CONTAINER); // toggle 0x2000 on
    if (steamMode != 0) wwrite(u + 0xD0, GAS_STEAM_VAL);                 // 0 -> image 435 steam
    else                wwrite(u + 0xD0, GAS_EMERALD_VAL);               // 228 -> image 430 gas
    dwwrite(UNITS_TRAIT_FLAGS + uid * 4, oldFlags);                      // restore immediately
    return 1;
}
```

### ③ Live switching between emerald gas and gray steam via resource count
`creategasoverlays 0` checks [Resource - Resource Count](ref:cunit-d0): non-zero values spawn [Vespene Geyser Smoke1](ref:dat-images-430) (emerald gas, 16 ticks), whereas `0` adds `5` to spawn [Vespene Geyser Smoke1 Overlay](ref:dat-images-435) (gray steam, 10 ticks). Because EUD writes to `+0xD0` check resource traits, briefly enabling bit `0x2000` (Resource Container) in [Units.dat - Advanced Flags](ref:eud-664080) around the 16-bit write lets live combat units flip color on the fly.

## Caveats
- **The `38 → 23` secondary order reset zeroes production/secondary helper fields.** Do not combine this pulse on units actively using [Secondary Order State](ref:cunit-e2), [Secondary Order Pos X](ref:cunit-e8) or [Unit beingBuilt](ref:cunit-ec).
- **The current build queue slot must hold `228` to fire animation `20`.** On units with prior production history, confirm the active queue slot is empty before pulsing.
- **Keep walk-animation suppression bit `0x08` set.** If `0x08` clears on a ground unit running Refinery script `125`, missing walk animations can corrupt its sprite, so re-assert it every tick.
- **Run all spawns, pulses and table toggles in synced code.** The demo synchronizes `[J]`, `[K]`, `[H]` and `[L]` via an alliance command packet and restores temporary DAT writes immediately. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
