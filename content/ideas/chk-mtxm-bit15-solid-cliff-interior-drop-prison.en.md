# Solid-Rock Drops and Cliff-Jumping Bunker Unloads

> Setting only bit 15 on selected map tiles turns on internal creep with no visible creep graphics. In Act 1 a Dropship unloads a Siege Tank and two Goliaths inside an impassable rock mountain, and in Act 2 a rampless cliff accepts a build grid and unloads four boxed-in Bunker Marines onto the ledge.

![Demo video](result/video.mp4)

## What the video shows
Both acts compare a stock left half against a right half where only bit 15 (`0x8000`) is set on selected tiles. The matching rock and fortress tiles share the same graphics with zero visible creep anywhere.

- **Act 1 — Dropship unload inside solid ice rock**: Twin 8×4 ice rock mountains sit on snow, each under a Dropship carrying one Siege Tank and two Goliaths. Unloading over the stock left mountain fails (`0/3`), while over the right mountain the Tank and both Goliaths drop straight inside the impassable rock. Once the Tank enters Siege Mode inside the rock, ten enemy melee units (one Ultralisk, four Zealots, five Zerglings) surge in two waves, stop against the outer contour without entering, and nine of ten are down by the end of the video.
- **Act 2 — Build grid and Bunker unload across a sheer cliff**: Twin rampless high-ground fortresses on Space Platform each hold an SCV, a Bunker sealed by Armories with four Marines inside, and two enemy Zealots below the wall. Placing a Supply Depot on the stock left ledge shows a red grid and fails, while the right ledge turns green and the SCV accepts the build order. Unloading both Bunkers leaves all four left Marines trapped inside, while all four right Marines pop out onto the high ledge and fire down at the Zealots.

## Concepts
```
 Map file MTXM tile word (16-bit) ── set only bit 15 (0x8000)
        │   low 15 bits (graphics) and VF4 walk contours stay unchanged
        ▼ map load
 ① Runtime tile flags
      internal creep bit 0x00400000 = 1 · visible creep bit 0x40000000 = 0
        │
        ├─ ② Act 1 · 19 interior rock tiles (0/16 walkable)
        │    center-tile walk exception passes + unit box fits inside → Tank + 2 Goliaths unload
        │    outer VF4 contour stays solid → melee units outside cannot step in
        │
        └─ ③ Act 2 · 4 cliff-ridge tiles (mid/high, <13/16 walkable)
             internal creep reclassifies initial pathing cells → lower ground and plateau pass connectivity
             → SCV accepts high-ground build order · sealed Bunker unloads 4 Marines onto the ledge
```

### ① One top bit — keep the art and walls while turning on internal creep
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md)

Each `MTXM` tile entry is a 16-bit word. Keeping the low 15 bits (`0x7FFF`) that pick the tile group and slot while setting bit 15 (`0x8000`) tells the map loader to raise only the internal creep bit (`0x00400000`) in the runtime tile flags pointed to by [Tile Flags Pointer](ref:eud-6d1260).
- Because zero tiles have the `CV5` visual-creep flag (`0x4000`), the visible creep bit (`0x40000000`) stays off. The 28 paired rock tiles in Act 1 Ice ([Tileset](ref:game-ec) `6`) and 54 paired fortress tiles in Act 2 Space Platform (`1`) keep identical tile graphics and `VF4` walk contours.
- The terrain, unload and placement differences come purely from stock `MTXM` tile words in the map file, while the demo stages use triggers and EUD for loading, camera control, combat pacing and HUD counters.

```python
# Act 1 (Ice): apply bit 15 (0x8000) only to the 19 interior 0/16-walkable rock tiles
if apply_bit15 and (dx + sub_dx, dy) in w0_rel:
    tid |= 0x8000
grid[ty][tx] = tid
```

### ② Act 1 — the rock interior itself becomes the drop zone
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md) · [Transport slots and subunits](../../concepts/transport-and-subunits.md)

When checking whether a unit can stand on a spot, the engine checks the center tile first and then tests whether the unit's collision box intersects terrain contours. Internal creep (`0x00400000`) on the center tile opens a walkability exception, so unloading succeeds wherever the rock interior is wide enough for the unit's box.
- Setting `0x8000` on the 19 unwalkable (`0/16`) tiles inside the right mountain (7 low, 12 mid) lets [Unload Unit (Transport)](ref:dat-orders-111) and [Move&Unload Unit (Transport)](ref:dat-orders-112) place the Siege Tank (centered at `(1184, 884)`, tile `(37, 27)`) and two Goliaths inside, where the Tank deploys [Siege Mode](ref:dat-orders-98).
- The outer walkability contour built from `VF4` minitiles remains intact, leaving no walking path through the cliff. The 12 mid-elevation tiles among the 19 also trigger the same initial pathing reclassification seen in Act 2.

### ③ Act 2 — four ridge tiles open connectivity so units land past the cliff
Act 2 sets `0x8000` on four ridge tiles along the right Space Platform cliff wall (`(35–38, 23)`, walkability 3, 2, 7 and 10 of 16; one mid, three high).
- During map load, internal creep on those mid/high ridge tiles alters their initial pathing classification to walkable low-ground style while still building physical contours from the unmasked minitiles. That lets connectivity checks pass between the lower floor and the rampless high plateau.
- Hovering a Supply Depot (3×2 grid) over the right plateau shows a green placement grid and accepts [Build (SCV)](ref:dat-orders-30) (the build demo covers order acceptance).
- Ordering Unload All on the sealed right Bunker lets the outward search pass the connectivity check and drop all four Marines onto the high ledge (for example, the first Marine lands at `(37, 27)` on the high rim), whereas the stock left Bunker keeps all four trapped. The four ridge tiles bridge the check rather than acting as the build or landing tiles themselves.

```eps
// Act 1 telemetry helper: check whether an unloaded unit sits inside the 19 rock tiles
function isInsideRightMountain(u) {
    if ((dwread(u + 0xDC) & 0x40) != 0) return 0; // skip units still in transport
    var tx = wread(u + 0x28) >> 5;
    var ty = wread(u + 0x2A) >> 5;
    if (ty == 26 && tx >= 36 && tx <= 37) return 1;
    if (ty == 27 && tx >= 35 && tx <= 38) return 1;
    if (ty == 28 && tx >= 33 && tx <= 39) return 1;
    if (ty == 29 && tx >= 34 && tx <= 39) return 1;
    return 0;
}
```

## Caveats
- **If the unit's collision box hits the outer contour, unloading fails.** The Act 1 center-tile exception is not unique to Dropships, and narrow cliffs or interiors smaller than the unit's box still reject placement.
- **Act 2 opens order acceptance and unloads without making cliffs walkable.** Physical contours stay impassable, so SCVs cannot walk up the cliff to start building and Zealots below cannot climb up.
- **Keep bit-15 tiles away from the map's bottom edge.** The map loader clears internal creep on the bottom row and on five tiles at both ends of the row above it.
- **Real Zerg creep receding wipes the bit.** If creep spreads over these tiles and later recedes, the engine restores base terrain flags without bit 15.
- **Keep read-only telemetry separate from the terrain effect.** Reading [Main Order ID](ref:cunit-4d), [Status Flags](ref:cunit-dc), [Position X](ref:cunit-28), [Position Y](ref:cunit-2a) and [Unit Type](ref:cunit-64) only tracks the demo; the terrain behavior runs strictly from stock `MTXM` tiles.
