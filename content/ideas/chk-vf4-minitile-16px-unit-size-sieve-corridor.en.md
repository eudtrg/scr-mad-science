# Invisible Walls and Size Sieves Hidden in Plain Ground

> Placing flat-looking tiles marked unwalkable in the map file builds invisible walls on open ground. Choosing tiles with only part of a cell blocked turns that wall into a two-stage size sieve that lets only Zerglings pass.

![Demo video](result/video.mp4)

## What the video shows
Act 1 shows invisible walls on flat Ice ground, followed by Act 2 showing a two-stage size sieve on flat Desert sand. Black tiles above and below the lanes mark where the invisible gates sit.

- **Act 1 Ice ground (`[H]` two lanes · `[J]` glass prison · `[K]` S-shaped maze)**: on the two lanes, the top army walks straight through while the bottom army stops on empty ice as enemies shoot across the wall. In the glass prison, Ultralisks and Zealots stay trapped inside an invisible square until Dropships ferry them out, and in the S-maze Vultures and Zerglings weave around three invisible partitions.
- **Act 2 Desert ground (`[J]` two lanes · `[K]` wide 4-tile lane)**: on the top open lane all 12 units pass. On the bottom lane, the Ultralisk, Siege Tank and Dragoon are caught at Gate 1 (`tx = 28`, 24px), the 2 Zealots and 2 Marines stop at Gate 2 (`tx = 33`, 16px), and only the 5 Zerglings slip through (past `tx = 34`) to attack the enemy Probes and Pylon. Widening the lane to four tiles sorts them the same way.

## Concepts
```
 One tile = graphics + 16 walk cells of 8×8 pixels (VF4)    ← stored separately
        │
        ├─ ① Act 1 Ice wall: flat graphics, 0/16 walkable   → invisible wall blocking all ground units
        │
        └─ ② Act 2 Desert sieve: flat graphics, 14/16 walk  → invisible sieve with narrow gaps
                 Gate 1 0x1700 (24px gap) : catches Ultralisk, Siege Tank and Dragoon
                 Gate 2 0x7392 (16px gap) : catches Zealots and Marines, passes Zerglings
```

### ① Invisible wall — flat graphics with zero walkable cells
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md)

Terrain tiles store their graphics separately from the 16 walk bits (8×8 pixels each) in `VF4`. At map load, the engine resolves each `MTXM` tile through `CV5` for the map's [Tileset](ref:game-ec), then builds an 8-pixel terrain contour and [Active Tile Buffer](ref:legacy-6d0e84) ([Tile Flags Pointer](ref:eud-6d1260)) from `VF4` for ground collision.
- On Ice (`ERA = 6`), floor tile `0x0067` has all 16 cells walkable while wall tile `0x0984` has 0. Their HD graphics match identically, and in SD only 7 of 1,024 pixels differ slightly in color.
- `0x0984` does not block sight, so units see across the wall and ranged shots and air units pass right over it.

### ② Two-stage size sieve — 14/16 walkable tiles leave 24px and 16px gaps
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md)

Desert (`ERA = 5`) includes sand-colored tiles with only 2 of 16 cells blocked: `0x1700` (Gate 1 at `tx = 28`) and `0x7392` (Gate 2 at `tx = 33`). Stacking them vertically across a lane leaves uniform vertical gaps.
```
 Gate 1 0x1700 (tx=28)    Gate 2 0x7392 (tx=33)    ■ blocked cell  · walkable cell
    · · · ·                  · · · ■
    · · · ·                  · · · ■
    · · · ·                  · · · ·
    · · ■ ■                  · · · ·
   24-pixel gap             16-pixel gap
```
- Both gate tiles have 14/16 walkable cells. From 13/16 up, pathfinding treats a tile as a walkable region while keeping individual blocked minitiles active, so armies charge straight into the gate instead of detouring.
- Because units cross horizontally, collision-box height from [Units.dat - Unit Dimensions](ref:eud-6617c8) decides who gets through.

| Unit | Collision box (W×H) | 24px gate (`0x1700`) | 16px gate (`0x7392`) |
|---|---|---|---|
| Ultralisk | 38×32px | Blocked | - |
| Siege Tank, Dragoon | 32×32px | Blocked | - |
| Marine | 17×20px | Passes | Blocked |
| Zealot | 23×19px | Passes | Blocked |
| Zergling | 16×16px | Passes | Passes |

```python
# Desert 2-stage size sieve MTXM placement: Gate 1 tx=28 (0x1700), Gate 2 tx=33 (0x7392) (build_base.py)
GATE1_TX, GATE2_TX = 28, 33
TILE_SIEVE_24, TILE_SIEVE_16 = 0x1700, 0x7392
if tx == GATE1_TX: return TILE_SIEVE_24
if tx == GATE2_TX: return TILE_SIEVE_16
return flat_sand(tx, ty)
```

### ③ Terrain rules versus demo scripts
The invisible wall and size-filtering behavior rely strictly on CHK `MTXM` tile IDs and stock unit collision boxes. The demo maps use [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0) and read-only HUD telemetry, plus direct order writes in the Ice clip for the Dropship prison rescue.

## Caveats
- **Desert gate tiles are not a 100% pixel match to flat sand.** Comparing `0x00C0` vs `0x1700` and `0x00C1` vs `0x7392` shows small color differences on 13–14% of HD pixels, hard to spot by eye. Ice `0x0067` and `0x0984` match identically in HD.
- **This is not the damage size class.** Zealots and Marines count as Small for damage just like Zerglings, yet the sieve separates them by box height (`19px` and `20px` vs `16px`).
- **Choose different tiles for a vertical lane.** Vertical movement checks collision-box width, so pick tiles that leave horizontal gaps instead.
- **Building grids can expose the gates.** Desert flat sand is buildable whereas `0x1700` and `0x7392` are unbuildable; on Ice, both `0x0067` and `0x0984` are unbuildable.
- **Walls cannot be toggled mid-game, and keep partly blocked tiles under the map cap.** Terrain contours are baked at map load; on a 256×256 map, 25,000 partly blocked tiles loaded while 25,100 crashed on load.
- **Terrain collision stays synced because every client loads the same CHK.** Only the demo's `[J]`, `[K]` and `[L]` hotkeys poll [Virtual Key Array](ref:eud-596a18) locally. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
