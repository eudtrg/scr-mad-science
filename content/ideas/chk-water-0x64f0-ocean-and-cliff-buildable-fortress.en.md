# A Sea Fortress Landing on Deep Ocean and Sheer Cliffs

> Specific Badlands deep-ocean and sheer-cliff tiles have zero walkable cells yet lack both the unbuildable and partial-walkable flags. Zerglings stop dead at the shore while flying Terran bases land in mid-ocean and on the cliff face, and a Probe overhangs Photon Cannons over the water.

![Demo video](result/video.mp4)

## What the video shows
A narrow Badlands (`ERA = 0`) grass peninsula with two single-tile eastern piers sits between normal water on the left, deep ocean on the right and a sheer cliff in the southeast. The bottom HUD tracks sea landings, cliff landings, over-water cannon warps, water-entry count and kills.

- **Shoreline block and left-water control**: Red Zerglings charge both coasts and stop dead at the shoreline (`0` water entries). On the left normal ocean, the flying Barracks gets a red grid and stays airborne.
- **Mid-ocean and cliff landings**: on the right deep ocean, a flying Command Center, Barracks and Factory land directly on the water with green grids, and a second Barracks lands straight onto the southeast sheer cliff (`0x4B10`).
- **75% over-ocean cannon warp and bombardment**: the shoreline Probe anchors one corner of two Photon Cannons on the single-tile piers while extending three tiles (75% of the footprint) over deep water. After confirming both warp-ins, the stage script swaps in completed cannons via standard triggers and lowers 10 rushing Zerglings to 55% HP for the naval bombardment finale. Press `[L]` to reset.

## Concepts
```
 VF4 walkable count at map load → Active Tile flags
   ├─ 1–15/16 walkable : sets partially-walkable (0x20000000) → blocks regular buildings
   └─ 0/16 walkable    : sets unwalkable (0x00040000) ONLY, leaving 0x20000000 clear!
                              │
                              ▼ standard non-Zerg terrain mask
                              Execution 0x20C00000 (partial-walk | unbuildable | creep)
                              Preview   0x60800000 (partial-walk | unbuildable | display creep)
                              → Unwalkable (0x00040000) is NOT in either rejection mask!
                              → 0/16 water/cliff tiles without unbuildable = impassable + buildable!
```

### ① The 0/16 unwalkable gap — passing the regular building mask
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md) · [Unit collision boxes and building footprints](../../concepts/collision-box.md)

When loading a map, the engine counts walkable `VF4` minitiles (out of 16) to populate [Active Tile Buffer](ref:legacy-6d0e84) ([Tile Flags Pointer](ref:eud-6d1260)).
- Tiles with 1–15 walkable cells get the **partially walkable (`0x20000000`)** bit, whereas tiles with **0/16** walkable cells set only **unwalkable (`0x00040000`)** and leave `0x20000000` clear.
- Non-Zerg building checks test `0x20C00000` (partial-walk, unbuildable, creep) at execution and `0x60800000` (partial-walk, unbuildable, display creep) during preview—neither mask includes **unwalkable (`0x00040000`)**.
- Any `0/16` tile that also omits the unbuildable flag (`0x00800000`) therefore blocks every ground unit while letting buildings land and build.

### ② Ten Badlands deep-ocean tiles and sheer cliff `0x4B10`
In Badlands (`ERA = 0`), a single `MTXM` tile ID separates blocked water from buildable ocean and cliffs.
- **Left normal ocean (`0x0060`–`0x0063`)**: `0/16` walkable with the unbuildable bit set, blocking [Land (Building)](ref:dat-orders-71).
- **Right deep ocean (`0x64F0`, `0x6500`, `0x6510`, `0x6520`, `0x6530`, `0x6540`, `0x6550`, `0x6560`, `0x6570`, `0x6580`)** and **southeast sheer cliff (`0x4B10`)**: `0/16` walkable without the unbuildable bit, letting 4×3 Command Centers, Barracks and Factories (`128×96px`) land directly on them.

### ③ Over-water Photon Cannons on single-tile piers
Starting [Build (Probe)](ref:dat-orders-31) still requires a ground Probe to walk within build distance.
- Adding single-tile land piers at `(30, 29)` and `(30, 31)` along the east shore (`0x0080`–`0x0083`) lets the Probe place 2×2 (`64×64px`) Photon Cannons with one tile on the pier and three tiles (75%) overhanging deep water inside Pylon power.
- After holding 20 ticks to display both live warp-in orbs, the demo script replaces them with completed cannons via standard triggers and trims Zerglings to 55% HP for combat pacing. Terrain buildability itself relies solely on stock CHK tiles, while the script uses [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0) and read-only telemetry.

```eps
// Check whether (wx, wy) sits strictly on impassable water or cliff to verify 0 Zergling entry (tech.eps)
function isImpassableOceanOrCliff(wx, wy) {
    if (wx >= LEFT_OCEAN_X_END && wx < RIGHT_OCEAN_X_BEG && wy >= 864 && wy < 1152) return 0;
    if (wx >= RIGHT_OCEAN_X_BEG && wx < PIER_X_END) {
        if (wy >= 928 && wy < 960) return 0;     // north 1-tile pier (30, 29)
        if (wy >= 992 && wy < 1024) return 0;    // south 1-tile pier (30, 31)
    }
    return 1;
}
```

## Caveats
- **Use only the ten verified Badlands deep-ocean IDs, not a contiguous range.** Place `0x64F0` through `0x6580` in steps of `0x10` plus cliff `0x4B10`; other nearby IDs or 1–15/16 partial-walk tiles still trigger rejection.
- **All non-terrain placement rules remain active.** Tile occupancy, unit overlap, map bounds, Pylon power, Forge tech and mineral costs are still checked.
- **Probe warp-ins need a shoreline or pier within build range.** A full 2×2 patch out in deep ocean only supports landing flying Terran buildings unless a ground worker can reach its edge.
- **Terrain buildability stays synced because every client loads the same CHK.** Only the demo's `[L]` reset key polls [Virtual Key Array](ref:eud-596a18) locally. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
