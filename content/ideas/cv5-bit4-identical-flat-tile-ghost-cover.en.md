# Ghost Cover Hidden Inside Identical Flat Grass

> Jungle flat grass 0x5580 shares the exact same megatile 63 as ordinary grass 0x0083 while carrying CV5 cover bit 4. On bare flat grass with no trees, 46.875% of ranged attacks against ground targets miss, tilting a mirrored 6v6 dragoon duel decisively.

![Demo video](result/video.mp4)

## What the video shows
Two mirrored 6v6 Dragoon arenas sit side by side on flat Jungle grass. The left arena uses standard grass (`0x0083`), while the right Blue squad stands on hidden cover grass (`0x5580`). The bottom HUD compares surviving Dragoon counts on both sides in real time.

- **Act 1 (6v6 mirror duel)**: both sides open fire at once. On the left normal grass, both squads trade down evenly; on the right, Red shots miss repeatedly into empty grass and Blue wins decisively.
- **Act 2 (Battlecruiser strike and flat-grass march)**: two Red Battlecruisers sweep in over the surviving Blue Dragoons, firing ground lasers continuously while the Dragoons march freely across the `0x5580` grass under the same cover rule.
- `[J]` **Run** / `[L]` **Reset**: replays the 6v6 duel and Battlecruiser strike or resets to standby.

## Concepts
```
 Jungle tileset (ERA = 4) — both point to megatile 63 (16/16 walkable · no sight block · flat grass)
   ├─ Left normal grass 0x0083 : CV5 bit 4 off → Active Tile cover bit 0
   │                              → base threshold 0 (1/256 miss)
   └─ Right cover grass 0x5580 : CV5 bit 4 (0x0010) on → Active Tile cover bit 0x00100000
                                  → ground-target miss threshold 119 (rolls 0–119 inclusive = 120/256 = 46.875%!)
```

### ① Same megatile 63, different `CV5` bit 4 — bare grass acts like tree cover
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md)

In the Jungle (`ERA = 4`) tileset, normal grass `0x0083` and cover grass `0x5580` both reference **megatile `63`**. Both are 16/16 walkable, block no vision, and draw identical flat grass.
- Their only difference is **bit 4 (`0x0010`, terrain cover)** in the `CV5` group flags.
- At map load, the engine copies that bit into cover bit `0x00100000` of [Active Tile Buffer](ref:legacy-6d0e84) ([Tile Flags Pointer](ref:eud-6d1260)).
- Painting `0x5580` into `MTXM` gives bare, flat grass the same cover flag as tiles hidden beneath doodad trees.

### ② Threshold 119, `120/256` (46.875%) misses against ground targets
When a ranged weapon subject to miss rolls fires at a ground target, the engine checks bit `0x00100000` on the tile beneath the target.
- With cover set, the miss threshold becomes `119` (`0x77`) and rolls `0–119` inclusive miss—an exact miss rate of **`120/256 = 46.875%`** (about 46.9%, compared with `1/256` at threshold `0`).
- Both Dragoon phase disruptors and Battlecruiser ground lasers take this miss branch; missed shots shift their impact point and skip direct hit damage.

```eps
// Check whether a live unit stands inside the right 0x5580 cover rectangle (tx 32..37, ty 25..35) (tech.eps)
function expectedTileId(tx, ty) {
    if (tx >= COVER_TX_MIN && tx <= COVER_TX_MAX && ty >= COVER_TY_MIN && ty <= COVER_TY_MAX) {
        return TILE_COVER_GRASS;    // 0x5580 (CV5 bit 4 set)
    }
    return TILE_FLAT_GRASS;         // 0x0083 (normal flat grass)
}

function isOnCoverTile(u) {
    if (!isAliveUnit(u)) return 0;
    if (expectedTileId(wread(u + 0x28) / 32, wread(u + 0x2A) / 32) == TILE_COVER_GRASS) return 1;
    return 0;
}
```

### ③ CHK cover versus stage scripts
The evasion effect itself comes strictly from placing `0x5580` in CHK `MTXM`, with zero memory writes to combat stats or miss tables.
- The demo stage only configures non-AI enemy slots, invulnerable anchors, [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0) and read-only telemetry for a clean 6v6 comparison.

## Caveats
- **Cover misses apply to ranged attacks against ground targets that run the miss check.** Air targets and spells or weapon behaviors outside that branch are unaffected.
- **The exact miss chance is `120/256` (46.875%), so results vary with RNG.** Cover heavily favors the defending squad, though exact survivor counts vary from run to run.
- **The `0x0083` / `0x5580` pair is specific to the Jungle tileset.** On any other [Tileset](ref:game-ec), pick a flat-ground tile pair matching `CV5` bit `0x0010` for that tileset.
- **Cover stays synced because every client loads the same CHK.** The demo's `[J]` and `[L]` keys also stay synced via command packets over unused bits of [Player Alliances](ref:game-e544). → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
