# Pylons and Supply Depots That Hatch Drones on Cancel

> Adds the Zerg bit to the group flags of Pylons and Supply Depots. Canceling either building mid-construction refunds 75% of its minerals, triggers the Zerg blood burst and morphs the structure in place into a controllable Zerg Drone that heads to minerals and starts a Hatchery.

![Demo video](result/video.mp4)

## What the video shows
On a flat grass arena, 3 Protoss Probes wait on the left, 3 Terran SCVs wait on the right, and 4 neutral Mineral Fields sit along the top center. The bottom HUD shows the active mode (cross-race hatch vs. stock cancel), buildings under construction and hatched Zerg Drones.

- `[J]` **Cross-Race Hatch ON (default)**: the 3 Probes warp in 3 Pylons and the 3 SCVs start 3 Supply Depots. Pressing `ESC` on each incomplete building refunds 75% of its cost (75 minerals), triggers a red blood burst and hatches a live Zerg Drone right on the spot—6 Drones in total (3 from Pylons, 3 from Supply Depots).
- **Live control**: the 6 hatched Drones are selected and sent toward the mineral line, and one begins morphing into a Hatchery in the center.
- `[K]` **Stock Cancel comparison**: restoring the original group flags makes canceling a Pylon leave 0 Drones behind and clear the structure normally.
- `[L]` **Reset**: clears the arena and respawns the 3 Probes and 3 SCVs.

## Concepts
```
 Units.dat - Group Flags (1 byte per type, 2 bytes total)
   Supply Depot (109): 0x12 (Terran)  ──▶ 0x13 (Terran + Zerg bit 0x01)
   Pylon        (156): 0x14 (Protoss) ──▶ 0x15 (Protoss + Zerg bit 0x01)
        │
        ▼ cancel incomplete building (ESC)
 ① Zerg bit checked first ── engine tests Zerg (0x01) ahead of Terran (0x02) and Protoss (0x04)
        │
        ▼ Zerg morph-cancel routine
 ② Refund + burst + morph ── refunds 75 minerals · spawns sprite 182 · morphs slot into Drone (41)
```

### ① Adding the Zerg bit to each building's group flags
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md) · [Temporary unit type swap](../../concepts/type-swap.md)

When a player cancels an unfinished structure, the engine checks [Units.dat - Group Flags](ref:eud-6637a0) to choose the race-specific cancel routine, testing the Zerg bit (`0x01`) before Terran (`0x02`) and Protoss (`0x04`).
- [Terran Supply Depot](ref:dat-units-109) starts at `0x12` and [Protoss Pylon](ref:dat-units-156) starts at `0x14`. ORing `0x01` without clearing the original race bit gives `0x13` and `0x15`.
- Writing one byte per building type (two bytes total) once is enough—no per-frame loop and no forced orders are needed beyond regular build and cancel inputs.

```eps
const UID_DEPOT       = 109;
const UID_PYLON       = 156;
const U_GROUP_FLAGS   = 0x6637A0;   // Units.dat - Group Flags (1B per type)
const GROUP_FLAG_ZERG = 0x01;

function enableCrossRaceHatch() {
    saveStockGroupFlags();
    bwrite(U_GROUP_FLAGS + UID_DEPOT, bakDepotFlags | GROUP_FLAG_ZERG); // 0x12 -> 0x13
    bwrite(U_GROUP_FLAGS + UID_PYLON, bakPylonFlags | GROUP_FLAG_ZERG); // 0x14 -> 0x15
    enabled = 1;
    return 1;
}
```

### ② In-place morphing and mineral refund
Canceling a Supply Depot or Pylon with the Zerg bit set sends the building straight into Zerg morph cancellation.
- Both structures cost 100 minerals, so 75% (75 minerals) returns to [Player Minerals](ref:game-00).
- The engine spawns [Zerg Building Spawn (Small)](ref:dat-sprites-182) at the site and converts that exact building slot's [Unit Type](ref:cunit-64) in place into a live [Zerg Drone](ref:dat-units-41) rather than allocating a new unit.
- Because the resulting Drone keeps normal [Status Flags](ref:cunit-dc) and command card, it responds immediately to selection, move orders toward minerals and morphing into a [Zerg Hatchery](ref:dat-units-131). Off-screen invincible Nexus and Command Center anchors supply capacity while the stage watches each constructing pointer transform into a Drone.

## Caveats
- **Group Flags are global per unit type.** Every [Terran Supply Depot](ref:dat-units-109) and [Protoss Pylon](ref:dat-units-156) on the map shares the Zerg flag while enabled. Write back the saved bytes (`bakDepotFlags`, `bakPylonFlags`) to return to normal cancellation.
- **Zerg classification side effects apply at the same time.** While bit `0x01` is set, those structures also pick up Zerg health regeneration and Zerg race checks.
- **Check the net mineral cost in custom maps.** Because 75% of a 100-mineral structure is refunded, each Drone effectively costs 25 minerals instead of 50—adjust allowed buildings or costs to fit map balance.
- **Toggle the flags on the same frame for every player in multiplayer.** The demo polls `[J]`, `[K]` and `[L]` from [Virtual Key Array](ref:eud-596a18) and relays requests through synced alliance packets. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
