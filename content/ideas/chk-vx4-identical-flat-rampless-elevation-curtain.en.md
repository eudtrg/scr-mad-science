# Open Flat Ground That Blocks Ground Vision

> Uses stock tile sight-blocking and elevation properties to place invisible vision walls across fully walkable flat ground. In Act 1 an ice dirt patch caps each ground unit to a 3×3 tile view until a Wraith flies over, and in Act 2 a sand plain splits into a one-way right-angle curtain that ground troops walk straight across.

![Demo video](result/video.mp4)

## What the video shows
Both acts create ground-vision barriers across flat terrain using only stock tile placement. Act 1 shows a 3×3 sight-blocking patch on Ice, and Act 2 shows a right-angle elevation curtain on Desert.

- **Act 1 — 3×3 ground vision on flat Ice dirt**: Six Marines and two Siege Tanks march four tiles east from open snow (7–10 tile sight) onto a 10×7 dark dirt plain. Once natural fog refresh runs, each ground unit's vision shrinks to a 3×3 tile box around itself, so six enemy Zealots patrolling roughly two tiles east (72 pixels horizontally from the front Marines) stay unseen and unshot inside weapon range. When a friendly Wraith flies in from the left, air vision reveals the Zealots and triggers a close-quarters fight; after the Wraith leaves off-screen, the next fog refresh collapses ground sight back to 3×3 tiles.
- **Act 2 — Identical-art right-angle curtain on flat Desert sand**: In the top lane (low vs. low), Dragoons and Tanks spot each other and fight across open sand right away. Directly below on identical sand art, only the bottom-right quadrant (`tx >= 32`, `ty >= 28`) sits behind a sharp 90-degree shroud curtain. Four hidden Siege Tanks and four Dragoons fire one-way volleys before four Zealots and six Dragoons walk straight across the rampless seam (showing `8/10` cumulative crossings in the video). After clearing the eight ambushers, the squad holds the mid-elevation plain and defeats eight charging low-ground Marines.

## Concepts
```
 Stock tileset (MTXM → CV5 → 16 VF4 minitiles)
        │   tile graphics (VX4) are separate from walkability, sight and elevation (VF4)
        │
        ├─ ① Act 1 · two Ice (ERA 6) dirt tiles (0x5160, 0x5161 — 35 tiles each)
        │    16/16 walkable + 2 edge minitiles carry BlocksView (0x0008) → whole tile promoted (0x01000000)
        │    → after 100-frame fog refresh, each ground unit reveals only its 3×3 center · air Wraith ignores it
        │
        └─ ② Act 2 · eight Desert (ERA 5) identical-sand pairs (low 0x00C0–D3 ↔ mid 0x0160–73)
             16/16 walkable · 0 ramps · 0 sight blockers · identical art assets per pair
             → low ground stops at mid-elevation flag (0x02000000), while mid looks down freely
             → walkable across the seam with no ramp + ~46.9% miss rate shooting uphill
```

### ① Act 1 — two sight-blocking minitiles promote the entire tile
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md) · [Shared vision, fog and detection](../../concepts/vision-fog.md)

Every 32×32 `MTXM` tile references 16 `VF4` minitiles (8×8 pixels each). In Ice ([Tileset](ref:game-ec) `6`), the 10×7 center patch (`tx 29–38`, `ty 25–31`) alternates 35 tiles each of dark dirt `0x5160` and `0x5161`.
- All 16 minitiles on both tiles are low-elevation walkable (`0x0001`), yet two edge minitiles carry the sight-blocker bit (`0x0008`). During map load, even a single blocking minitile sets the tile-wide sight-blocker flag (`0x01000000`) in the runtime flags under [Tile Flags Pointer](ref:eud-6d1260).
- Ground vision reveals each unit's center 3×3 tiles first, then tests preceding tiles before spreading outward. Surrounded by blocking tiles, Marines (base radius 7) and Tanks (base radius 10) each light only their own 3×3 square, while the squad sees the union of all units' 3×3 squares.
- A flying Wraith (radius 7) skips ground sight-blocker checks and reveals enemies below. Because current sight recalculates every 100 game frames via [Fog of War Update Counter](ref:eud-51ce98), ground sight collapses to 3×3 on the next refresh after entering or after the Wraith departs.

### ② Act 2 — a right-angle elevation curtain from eight matching sand pairs
Desert ([Tileset](ref:game-ec) `5`) contains eight low-ground (`0x0001`) sand tiles (`0x00C0–0x00C3`, `0x00D0–0x00D3`) paired with eight mid-elevation (`0x0003`) tiles (`0x0160–0x0163`, `0x0170–0x0173`) that share identical `VX4EX`, HD2 and HD4 art per pair.
- Placing the eight mid-elevation tiles only in the bottom-right quadrant (`tx >= 32`, `ty >= 28`, starting at pixel `(1024, 896)`) and starting unexplored (`MASK = 0xFF`) stops low-ground vision at the mid-elevation flag (`0x02000000`), leaving a crisp 90-degree dark curtain while units on the mid side look down freely.
- Because all 16 minitiles on both sides are walkable, ground squads cross the straight border with no ramp. Once explored, retreating leaves dimmed explored fog instead of black shroud.
- Eligible ground-to-ground ranged shots fired uphill without other modifiers miss roughly `46.9%` of the time (`120/256`), an increase of about `+46.5` percentage points over flat ground (`1/256`).

```python
# Act 2 (Desert): fill only tx >= 32, ty >= 28 with identical-art mid tiles (groups 22 & 23)
SPLIT_TX, SPLIT_TY = 32, 28
def tile_for(tx, ty):
    s = ((tx >> 1) + ty * 3) & 3
    if tx >= SPLIT_TX and ty >= SPLIT_TY:
        g = 22 if (tx & 1) == 0 else 23  # mid ground (0x0160..0x0173, VF4 = 0x0003)
    else:
        g = 12 if (tx & 1) == 0 else 13  # low ground (0x00C0..0x00D3, VF4 = 0x0001)
    return (g << 4) | s
```

```eps
// Act 2 telemetry helper: check whether a live unit has crossed into tx >= 32, ty >= 28
function isOnMidQuadrant(u) {
    if (u == 0 || bread(u + 0x4D) == 0) return 0;
    if ((wread(u + 0x28) >> 5) >= 32 && (wread(u + 0x2A) >> 5) >= 28) return 1;
    return 0;
}
```

## Caveats
- **Stock tiles drive the vision behavior; triggers and EUD handle demo pacing.** Sight blocking and elevation come solely from `ERA ` and `MTXM`, while the showcase uses triggers and EUD for fog-cycle timing, [Hold Position (Normal)](ref:dat-orders-107) checks ([Main Order ID](ref:cunit-4d)), HP/upgrade tuning and [Position X](ref:cunit-28)/[Position Y](ref:cunit-2a) counters.
- **Air units or shared vision lift the barrier immediately.** Turn off enemy [Shared Vision (target-index / trigger-owner bits)](ref:game-fc) and avoid Map Revealers so ground sight blocking and one-way elevation stay intact.
- **Act 1's dark Ice dirt tiles are also unbuildable.** Ice `0x5160` and `0x5161` carry the `CV5` unbuildable flag, so ground units walk and fight freely on them but cannot place buildings.
- **Spread-out squads widen their combined view in Act 1.** Each unit keeps a 3×3 square and the player sees their union, so wider spacing exposes more ground.
- **Act 2's pitch-black edge requires unexplored tiles.** Once a ground unit crosses and reveals the mid quadrant, leaving again leaves dim explored terrain rather than black shroud.
