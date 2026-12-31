# Tri-Race Town Halls Built Flush Against Minerals

> Setting the Requires Creep flag bit on the Command Center, Nexus and Hatchery routes placement through the creep-building branch, skipping the 3-tile resource clearance check. All three town halls sit flush against minerals at 0px box gap while 18 workers mine.

![Demo video](result/video.mp4)

## What the video shows
Three 4×3 purple Zerg creep bays sit side by side on a snowfield, each bordered top and bottom by four neutral mineral patches (12 total). Left holds a lifted Command Center with 6 SCVs, center holds 6 Probes, and right holds 7 Drones (one morphs into the Hatchery, six mine). The bottom HUD shows each flag state plus positive mineral gains (`Mined`) and return transitions (`Trips`).

- **Stock baseline**: all three Requires Creep bits start off, so the stock 3-tile clearance check blocks landing, warping and morphing in all three bays.
- `[H]`, `[J]`, `[K]` **Per-race toggle**: flipping the Requires Creep bit on Command Center (`106`), Nexus (`154`) and Hatchery (`131`) opens flush placement at `0px` box gap over purple creep. The Command Center lands, the Probe warps a Nexus, the Drone morphs a Hatchery, and all 18 workers mine and return ore.
- `[L]` **Reset**: restores stock flags on all three town halls and resets the stage with 800 starting minerals.

## Concepts
```
 Placement validation (all three town halls are 4×3 with the ResourceDepot flag set)
        │
        ├─ ① Stock (RequiresCreep = 0) ── standard ground-building branch
        │                                 → runs 3-tile mineral/geyser clearance check → blocks flush build
        │
        └─ ② Bit set (0x00020000)      ── creep-building branch
                                          → omits 3-tile clearance check · checks creep + normal terrain/occupancy
                                          → builds flush at 0px box gap · keeps ResourceDepot flag for normal returns
```

### ① How one flag bit bypasses the 3-tile resource clearance check
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

Command Center (`106`), Nexus (`154`) and Hatchery (`131`) all share a 4×3 tile footprint and carry the ResourceDepot bit in [Units.dat - Advanced Flags](ref:eud-664080). In stock placement validation, the standard ground-building branch scans a 3-tile buffer around minerals and geysers and rejects ResourceDepot buildings inside it.
- When bit `0x00020000` (Requires Creep) is set in [Units.dat - Advanced Flags](ref:eud-664080), validation enters the creep-building branch instead, which completely lacks the 3-tile resource clearance scan.
- Setting that single bit on each of the three town hall entries lets them land, warp or morph flush (`0px` placement-box gap) beside minerals wherever creep and ordinary terrain/occupancy checks pass.
- Because the ResourceDepot flag stays untouched, SCVs, Probes and Drones mine and return minerals through normal stock harvesting.

```eps
const U_SPECIAL_FLAGS     = 0x664080; // Units.dat - Advanced Flags (4B x 228)
const FLAG_REQUIRES_CREEP = 0x00020000;

function setCCCreep(on) {
    saveStockFlags();
    if (on != 0) dwwrite(U_SPECIAL_FLAGS + UID_CC * 4, bakCCFlags | FLAG_REQUIRES_CREEP);
    else         dwwrite(U_SPECIAL_FLAGS + UID_CC * 4, bakCCFlags);
    return 1;
}
```

### ② Automated worker dispatch and stage telemetry
The placement bypass itself is purely the per-type DAT toggle. Once each town hall finishes landing or building, the stage issues order 85 ([Move to Harvest Minerals](ref:dat-orders-85)) to its waiting workers and refills any mineral patch whose [Resource - Resource Count](ref:cunit-d0) drops below `2000` back to `5000`.
- Each time a worker transitions out of order 90 ([Return Minerals](ref:dat-orders-90)) back into order 85, 86 ([Can Harvest Minerals](ref:dat-orders-86)) or 87 ([Harvesting Minerals](ref:dat-orders-87)), the HUD increments `Trips`, and sums positive Player 1 mineral deltas into `Mined`.

```eps
// Dispatch standby workers onto their bay's mineral patches once a depot finishes
function issueHarvest(u, targetUnit) {
    if (!T.isAlive(u) || !T.isAlive(targetUnit)) return;
    dwwrite(u + 0x58, dwread(targetUnit + 0x28));
    dwwrite(u + 0x5C, targetUnit);
    bwrite(u + 0x4E, 0);
    bwrite(u + 0x4D, ORD_MOVE_TO_MINERALS); // 85
}
```

## Caveats
- **Each town hall requires writing its own global Advanced Flags entry.** Enabling all three writes three separate rows and affects every player's placement and stock creep behavior for those types while active.
- **Creep and ordinary placement checks still apply.** Tiles without creep, unbuildable terrain, or occupying units still block placement, and bare ground cannot accept a toggled town hall until the bit is restored.
- **Stage counters include automated dispatch and mineral refills.** Deposits are genuine stock returns, but the showcase starts with 800 minerals and refills patches so treat `Mined` and `Trips` as stage indicators rather than a controlled economy benchmark.
- **Toggle the flag bits in synced code.** The demo's `[H]`, `[J]`, `[K]` and `[L]` hotkeys read local [Virtual Key Array](ref:eud-596a18) input and sync commands through unused P7/P8/P9 [Player Alliances](ref:game-e544) bits. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
