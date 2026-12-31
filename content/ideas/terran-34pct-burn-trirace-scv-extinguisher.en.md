# Burning Nexuses, Hatcheries and an SCV Fire Brigade

> Editing three DAT fields on Nexus and Hatchery unlocks Terran low-HP burn and SCV repair across all three races. A full-shield Nexus and a regenerating Hatchery burn down and explode, and an SCV brigade welds and repairs all three headquarters.

![Demo video](result/video.mp4)

## What the video shows
Three Desert arenas contrast Terran low-HP burn and SCV repair across three acts. The bottom HUD tracks building HP and shields, peak SCV repair orders, minerals spent and how many headquarters cleared the burn threshold.

- `[H]` **Full-shield Nexus burn contrast**: a patched Nexus (`7/750` HP, `750/750` shields) stands beside a stock Gateway (`7/500` HP, `500/500` shields). The Nexus ignites and explodes with `750` shields untouched, while the stock Gateway loses `0` HP.
- `[J]` **Hatchery burn vs Lair regeneration**: a stock Lair (`6/1800` HP) heals upward via Zerg regeneration and survives, while the patched Hatchery (`6/1250` HP) loses to burn five times faster than its regen and explodes.
- `[K]` **Tri-race SCV fire brigade**: a Nexus (`225/750`), Hatchery (`375/1250`) and Command Center (`450/1500`) burn at `30%` HP. Twelve SCVs (4 per building) weld with stock Repair, spend minerals and lift all three past the burn threshold (to `366`, `610` and `739` HP).
- `[L]` **Reset**: restores and re-applies the DAT patch, then restarts the current act.

## Concepts
```
 ① Edit 3 DAT fields (6 bytes wide)
    Units.dat - Group Flags    : clear Zerg (0x01) & Protoss (0x04), set Terran (0x02) on Nexus (154) & Hatchery (131)
    Units.dat - Advanced Flags : add Mechanical (0x40000000) to Hatchery (131) (Nexus already has it)
         │
         ├──▶ ② Low-HP burn (integer HP% ≤ 33)
         │       -20/256 HP per frame (bypasses shields · beats Zerg regen +4/256 for net -16/256)
         │
         └──▶ ③ SCV Repair (Order 34)
                 completed + damaged + Terran race + Mechanical → spends minerals → clears burn zone
```

### ① Race bits and Mechanical flag — three fields open burn and repair
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

The engine resolves a unit's race from [Units.dat - Group Flags](ref:eud-6637a0) in priority order: Zerg (`0x01`), Protoss (`0x04`), Terran (`0x02`). Clearing `0x05` and setting `0x02` makes both Nexus (`154`) and Hatchery (`131`) resolve as Terran.
- SCV repair also checks the Mechanical bit (`0x40000000`) in [Units.dat - Advanced Flags](ref:eud-664080).
- Nexus already carries the Mechanical bit in stock data; adding it to Hatchery unlocks both Terran burn and SCV repair across all three race headquarters.

```eps
// Set Terran race bits (1B each) on Nexus & Hatchery + Mechanical (4B) on Hatchery (tech.eps)
function enableTerranBurnPatch() {
    saveStockFlags();
    bwrite(U_GROUP_FLAGS + UID_NEXUS,    (bakNexusGrp & 0xFA) | 0x02);      // 0x6637A0
    bwrite(U_GROUP_FLAGS + UID_HATCHERY, (bakHatchGrp & 0xFA) | 0x02);      // 0x6637A0
    dwwrite(U_SPEC_FLAGS + UID_HATCHERY * 4, bakHatchSpec | 0x40000000);    // 0x664080
    patchActive = 1;
}
```

### ② Burn at 33% integer HP — ignores shields and overwhelms regen
A completed building resolving to Terran—either grounded (bit `0x02` in [Status Flags](ref:cunit-dc)) or carrying the flying-building trait (`0x20` in [Units.dat - Advanced Flags](ref:eud-664080))—loses `20/256` [HP](ref:cunit-08) every frame whenever its integer HP percentage is `33` or below.
- Burn subtracts straight from [HP](ref:cunit-08) without touching [Shield Points](ref:cunit-60), so a Nexus with `750/750` shields still burns to death.
- Hatchery retains Zerg regeneration (`+4/256`), yet Terran burn (`-20/256`) is five times stronger for a net drain of `-16/256` per frame.
- Both Nexus and Hatchery already ship with stock fire and smoke overlays, so [Building Overlay State](ref:cunit-a7) shifts automatically with zero image-table edits.

### ③ Extinguishing all three headquarters — repair checks and burn exit
[Repair Unit (SCV)](ref:dat-orders-34) checks that the target is completed, damaged, resolved as Terran and flagged Mechanical (`0x40000000`). That check applies to any matching Terran mechanical unit, not just buildings.
- At stock max HP, burn stops once HP reaches `255` on Nexus, `425` on Hatchery and `510` on Command Center.
- In Scene 3, 12 SCVs spend [Player Minerals](ref:game-00) while welding all three `30%`-HP buildings above those thresholds.

```eps
// Issue stock SCV Repair (Order 34) to a Terran-flagged Mechanical building (tech.eps)
function orderScvRepair(scv, target) {
    if (!isAlive(scv) || !isAlive(target)) return 0;
    wwrite(scv + 0x58, wread(target + 0x28));
    wwrite(scv + 0x5A, wread(target + 0x2A));
    dwwrite(scv + 0x5C, target);       // Order Target Unit
    bwrite(scv + 0x4E, 0);
    bwrite(scv + 0x85, 0);
    bwrite(scv + 0x4D, ORD_REPAIR);    // 34
    return 1;
}
```

## Caveats
- **These three global DAT fields affect every player's Nexuses and Hatcheries.** Temporarily restore before spawning new Hatcheries on creep as the demo does, and call `restoreTerranBurnPatch()` when finished.
- **Changing resolved race also affects other race-specific checks.** A Terran-flagged Nexus or Hatchery can be skipped by rules that look for its original race, so keep the patch scoped to when it is needed.
- **Scene 3's HUD tracks peak repair orders and burn-zone exit.** `SCV Firefighters` records the peak count of SCVs holding [Repair Unit (SCV)](ref:dat-orders-34) (up to 12), and `Fires Out` counts how many headquarters cleared their burn HP threshold with rising [Building Overlay State](ref:cunit-a7).
- **Scene hotkeys read local input.** `[H]`, `[J]`, `[K]` and `[L]` poll [Virtual Key Array](ref:eud-596a18) for single-player testing. In multiplayer, apply the DAT patch and repair orders in synced code on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
