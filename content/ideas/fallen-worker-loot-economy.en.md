# Looting Dropped Minerals from Fallen Workers

> Spawns a campaign mineral or gas chunk where a watched worker dies carrying cargo. Any worker passing within 24 pixels picks up the chunk, converts it into 8 real minerals or gas and runs the stock return order to bank it at its own base.

![Demo video](result/video.mp4)

## What the video shows
The desert arena is split into left and right panels, each holding a blue Nexus, a red Command Center, one shared Mineral Field between them, a blue Dragoon and a red Ghost. The bottom HUD prints `Lost` on the left, `Looted` on the right and mineral banks for Blue and Red.

- **Left stock rules**: when the blue Probe dies to the red Ghost while hauling minerals, its cargo vanishes. When the red SCV later dies to the blue Dragoon carrying minerals, that cargo vanishes too, leaving both sides at 0.
- **Right loot economy — first heist**: when the blue Probe dies carrying minerals, a mineral chunk drops on the sand. A red SCV walks across it, picks it up and deposits it at the red Command Center for `+8` minerals.
- **Second heist**: after banking that load, the red SCV mines a fresh load from the patch and gets sniped by the blue Dragoon, dropping a new chunk. A new blue Probe picks it up and banks `+8` at the blue Nexus.
- `[L]` **Restart**: resets both panels, workers and banks.

## Concepts
```
 Watched workers (up to 32) ── track carry count (+0xCF > 0) every frame
        │
        ▼ worker dies while hauling (Main Order ID == 0)
 ① Drop chunk   ── briefly set bit 0x02 in Staredit Availability Flags → spawn chunk (220/222/224/226) & restore
        │
        ▼ stock Order 97 (Idle Power-Up) scans 24 px radius for an eligible worker (any owner)
 ② Auto pickup  ── chunk attaches to the worker and writes its carrier pointer (+0xD4)
        │
        ▼ stepLoot() detects pickup → convert()
 ③ Real cargo   ── write cargo mark (+0xE0) + fixed 8 (+0xCF) · expire chunk · issue Return (90/84)
```

### ① Dropping campaign resource chunks where a worker falls
→ Concept card: [Current order](../../concepts/current-order.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

Under stock rules, carried minerals or gas disappear whenever a worker dies. Campaign power-ups—[Mineral Cluster Type 1](ref:dat-units-220), [Protoss Vespene Gas Orb Type 1](ref:dat-units-222), [Zerg Vespene Gas Sac Type 1](ref:dat-units-224) and [Terran Vespene Gas Tank Type 1](ref:dat-units-226)—turn that lost cargo into real loot on the ground.
- `stepLoot()` watches up to 32 registered workers each frame for [Worker - Resource Carry Count](ref:cunit-cf) > `0`. The frame a watched worker enters [Main Order ID](ref:cunit-4d) `0` while carrying cargo, `dropLoot()` requests the matching chunk at its position (up to 16 active chunks on the ground).
- Because triggers cannot normally create campaign power-ups, `dropLoot()` temporarily enables bit `0x02` in [Units.dat - Staredit Availability Flags](ref:eud-661518), calls `CreateUnit`, and restores the original flags on the very next line.

```eps
function convert(u, c) {
    var uid  = wread(c + 0x64);
    var mark = CARRY_GAS;
    var home = ORD_RETURN_GAS;                          // Order 84: Return Gas
    if (uid == LOOT_MINERALS) { mark = CARRY_MINERALS; home = ORD_RETURN_MINERALS; } // Order 90

    var seenBy = dwread(u + 0xE4);                      // preserve adjacent Visibility Status
    dwwrite(u + 0xE0, mark);                            // Resource Type (1=gas, 2=minerals)
    dwwrite(u + 0xE4, seenBy);                          // restore visibility dword
    bwrite(u + 0xCF, LOAD_SIZE);                        // fixed load of 8
    dwwrite(u + 0xC0, 0);                               // detach power-up link
    discard(c);                                         // clear carrier + Remove Timer = 1
    dwwrite(u + 0x5C, 0); bwrite(u + 0x4E, 0); bwrite(u + 0x4D, home);
}
```

### ② 24-pixel pickup and conversion into a fixed load of 8
A dropped mineral chunk (`220`) runs default order [Idle (Power-Up)](ref:dat-orders-97), scanning a 24 px square around itself and attaching to an eligible worker (completed, unburrowed, non-hallucination, not already carrying a power-up) regardless of [Player ID](ref:cunit-4c).
- A campaign power-up by itself does not pay out at a town hall. As soon as `stepLoot()` sees a live worker stored in the chunk's carrier pointer (`+0xD4`), `convert()` turns the trophy into real mined cargo.
- `convert()` writes minerals (`2`) or gas (`1`) to [Resource Type](ref:cunit-e0) while restoring the adjacent [Visibility Status](ref:cunit-e4) dword, sets [Worker - Resource Carry Count](ref:cunit-cf) to a fixed `8`, detaches and expires the chunk via [Remove Timer](ref:cunit-110) `1`, clears [Order Target Unit](ref:cunit-5c) and issues [Return Minerals](ref:dat-orders-90) or [Return Gas](ref:dat-orders-84) so the looter banks 8 into its own [Player Minerals](ref:game-00).
- Every looter is added to the watch list automatically, so intercepting a looter before it banks lets the same load change hands repeatedly (in the demo, the second heist steals the fresh load the red SCV mines after banking the first).

## Caveats
- **Watched workers and ground loot have fixed array limits.** `tech.eps` tracks up to 32 watched workers and 16 simultaneous chunks; a full unit pool or blocked drop spot can also skip spawning.
- **Each picked-up chunk always converts into a fixed load of 8.** Even if the fallen worker carried less than 8, the looter receives 8, and picking up a chunk overwrites any cargo the looter was already holding.
- **The 24-pixel scan does not guarantee the closest worker wins.** If several eligible workers stand inside the 24 px square at once, whichever passes the engine's search order first grabs the chunk.
- **Run `stepLoot()` on the same frame for every player in multiplayer.** Chunk creation and cargo conversion are synced state; only `[L]` reads local [Virtual Key Array](ref:eud-596a18) input for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
