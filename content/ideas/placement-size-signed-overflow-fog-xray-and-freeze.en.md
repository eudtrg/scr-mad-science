# Fog X-Ray and Daylight Ghosts via Placement Size

> Enlarging a moving unit's 4-byte building placement box lets a single lit tile reveal enemies deep inside explored fog. Writing a large negative size pushes the scan origin past the map edge, freezing current visibility so enemies stay visible in fog or attack unseen in broad daylight.

![Demo video](result/video.mp4)

## What the video shows
Two arenas use the same 4-byte placement-size table in opposite directions: positive expansion and negative boundary clipping. The bottom HUD tracks currently visible enemies, hits taken and defender shots during the ghost raid.

- `[J]` **Act 1 — Fog X-ray and dark freeze**: 18 red enemies (6 Ultralisks, 6 Siege Tanks, 6 Battlecruisers) wait in explored gray fog on the southeastern desert plain. A scout Marine on the left edge moves toward a point 112 pixels (3.5 tiles) to the right. As its sight reaches the enlarged boxes, all 18 enemies come into view through the fog. Stepping back lets the natural fog refresh hide all 18 again, and stepping forward flashes them back. Applying `(-8192, -8192)` to all three types and removing the scout leaves the arena with 0 friendly scouts under gray fog, yet all 18 enemies remain visible and march west.
- `[K]` **Act 2 — Daylight ghost raid and restore**: 6 Ultralisks and 6 Siege Tanks spawn in dark southeastern fog at stock sizes so their visibility bit starts at `0`, then both types get the `(-8192, -8192)` freeze. Moved onto the sunlit flanks of a base guarded by a Command Center, 16 Marines, 2 Observers and 2 Missile Turrets, they attack and kill Marines right beside 4 detectors while staying completely unseen and taking 0 return shots. Restoring the placement bytes resumes normal visibility updates, revealing the raiders so surviving Marines lock on immediately.
- `[L]` **Reset**: restores stock placement sizes for all types and restarts from Act 1.

## Concepts
```
 Per-frame sprite visibility pass (shared by buildings and mobile units)
   Units.dat - Building Dimensions (4 bytes per type: int16 width, int16 height)
     startTile = (Position X - width/2) / 32,   spanTiles = (width + 31) >>> 5
                                       │
          ┌────────────────────────────┴────────────────────────────┐
          ▼ Large positive (288–448 × 1024)                         ▼ Large negative (0xE000 = -8192)
   Sampled tile box stretches far outward                     startTile = tileX + 128
   Touching even 1 lit friendly tile                          Clamping against map edge leaves span ≤ 0
   reveals enemies deep in fog (X-Ray)                        ─▶ early return: Visibility Flags untouched
                                                                ├─ Frozen while lit: visible in dark fog
                                                                └─ Frozen while hidden: unseen in daylight
```

### ① Fog X-ray — mobile units also scan sight with their building footprint
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md) · [Shared vision, fog and detection](../../concepts/vision-fog.md)

Every frame, the engine decides whether a unit's [Sprite](ref:cunit-0c) is visible by reading the 4-byte signed 16-bit width and height in [Units.dat - Building Dimensions](ref:eud-662860), even for mobile units. It scans that rectangle around [Position X](ref:cunit-28) and [Position Y](ref:cunit-2a), and if any covered tile is lit by a player, it sets that player's bit in [Visibility Flags](ref:csprite-0c).
- Expanding width and height after spawning (Act 1 uses 288 for Ultralisk, 416 for Siege Tank, 448 for Battlecruiser, and 1024 height) extends the probed tile box many tiles beyond the unit's body.
- As soon as a scout's sight touches one corner tile of that oversized box, enemies deep inside explored fog pop into view, and when the scout backs away and [Fog of War Update Counter](ref:eud-51ce98) triggers a natural refresh, they vanish again.

```eps
const PLACEMENT_TABLE = 0x662860;  // Units.dat - Building Dimensions (4B per type)
const FREEZE_DIM      = 0xE000E000; // (-8192, -8192) -> shifts start tile by +128

function setPlacement(uid, w, h) {
    var packed = ((h & 0xFFFF) << 16) | (w & 0xFFFF);
    dwwrite(PLACEMENT_TABLE + uid * 4, packed);
}

function applyXray(uid, w, h) {
    setPlacement(uid, w, h);       // positive expansion: fog X-ray
}

function applyFreeze(uid) {
    dwwrite(PLACEMENT_TABLE + uid * 4, FREEZE_DIM); // boundary-clamp early exit: visibility freeze
}
```

### ② Boundary-clamp visibility freeze — push the scan origin past the map edge
The visibility helper subtracts the signed 16-bit half-width to compute the start tile, computes the tile span with a logical right shift (`>>> 5`), and clamps the rectangle to the map's edges.
- Writing `-8192` (`0xE000`) shifts the start tile by `-(-8192)/2 = +4096 px = +128` tiles east and south.
- Whenever that shifted origin lands past the map boundary so the clamped width or height is `<= 0` (everywhere on 64×64 and 128×128 maps), the function returns early without overwriting [Visibility Flags](ref:csprite-0c). Units frozen while lit stay visible in fog; units frozen while hidden remain invisible even in daylight beside detectors.
- Unlike writing `0` dimensions (which lets the scan run and compute `0`), this early return locks whatever visibility bitmask the sprite already held. The demo tracks live visibility using off-screen Marines given [Attack (Building)](ref:dat-orders-19), which immediately drops to [Guard (Normal)](ref:dat-orders-2) when a target is hidden.

## Caveats
- **Freezing depends on map size and unit coordinates.** Because `0xE000` (-8192) shifts the origin by `+128` tiles, on a 256×256 map a unit at tile `(32, 32)` lands at `(160, 160)` with `96×96` tiles still inside the map and scans normally. Pick a negative dimension large enough to push the origin past the map's far edge.
- **The 4-byte entry is shared per unit type across all players.** Act 1 patches 3 types (12 bytes) and Act 2 freezes 2 types (8 bytes). Always restore stock placement sizes before spawning units or placing buildings so tile-occupancy checks stay intact.
- **Units frozen with a nonzero visibility mask can lose selection.** On early return, a nonzero mask triggers loss-of-sight processing every frame. Selected units are deselected and eligible units leave fog ghosts. A zero mask skips this branch.
- **Apply changes in synced code for multiplayer.** Visibility masks govern targeting and combat across all clients. The demo reads local keys from [Virtual Key Array](ref:eud-596a18) and relays them via unused [Player Alliances](ref:game-e544) bits. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
