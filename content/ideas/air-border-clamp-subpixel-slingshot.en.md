# Air Border Clamp Slingshot and 12-Ship Elastic Leap

> Uses the split where air boundary clamping pins integer X to a wall while leaving subpixel X past the edge. Six Wraiths spool to top speed in place before bursting over 500 pixels west, and restoring a two-byte margin leaps twelve Battlecruisers an average of 415 pixels in one tick to destroy twelve Turrets together.

![Demo video](result/video.mp4)

## What the video shows
Two bands on a 66-tile-wide map share the same invisible wall (`X = 1507`) in sequence. The bottom text shows the stage, ticks pinned to the wall, remaining subpixel distance, speed, leap distance and destroyed turrets.

- **Act 1 — Wraith slingshot (`01 SLINGSHOT` → `03 RELEASE`)**: Six Wraiths pinned at wall `1507` and one free control Wraith just to their left receive the same west move order. While the control Wraith flies off at once, the six pinned ships keep integer X fixed at `1507` for 79 ticks as their speed climbs to top speed (`1707/256`). After equalizing their remaining subpixel distance right before the final four updates, all six break loose on the same tick at top speed and cross `503–520` pixels west.
- **Act 2 — 12-ship elastic leap (`04 ELASTIC JUMP` → `06 IMPACT`)**: Twelve Battlecruisers sit pinned against wall `1507` while holding subpixel coordinates beyond it. On the tick before release, each ship locks Yamato Gun onto one of twelve Missile Turrets (three columns of four), and on the release tick only the two-byte right dimension of the Battlecruiser is restored. On the very next tick, without `MoveUnit`, all twelve leap `383–448` pixels forward (averaging `+415` pixels), keep their Yamato locks intact, and destroy all twelve Turrets on the same game tick.

## Concepts
```
 Units.dat - Unit Dimensions (right margin u16) ── pulls the map's right clamp wall to X = 1507
        │
        ▼ air movement update
 ① Coordinate split ── integer Position X pins at 1507 while 256× subpixel Halt X stays past the wall
        │
        ├─ ② Slingshot launch (Act 1)
        │    West move order → Position X stays at 1507 for 79 ticks while speed builds to top speed
        │    → once subpixel X crosses back inside 1507, launches at full speed across 503–520 px
        │
        └─ ③ One-tick elastic leap (Act 2)
             Prepare subpixel X, heading and Yamato locks → restore only the 2-byte right margin on release
             → 12 ships leap next tick (avg +415 px) · Yamato orders & targets survive → all 12 fall same tick
```

### ① The boundary clamp split — integer and subpixel coordinates diverge
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md) · [flingy](../../concepts/flingy.md)

Air movement updates a unit's 256× subpixel coordinates ([Halt X Coordinate](ref:cunit-2c), [Halt Y Coordinate](ref:cunit-30)) first, then divides by 256 to write the integer display and gameplay coordinate ([Position X](ref:cunit-28)). Clamping against the map's right edge uses the two-byte right extent in [Units.dat - Unit Dimensions](ref:eud-6617c8) to cap only the integer coordinate, leaving the subpixel value untouched beyond the wall.
- On a 66-tile map (`2112` pixels wide), widening the right extent of [Terran Wraith](ref:dat-units-8) or [Terran Battlecruiser](ref:dat-units-12) to `66 * 32 - 1 - 1507 = 604` puts an invisible right wall for air movement at `X = 1507` across open terrain.
- Setting the subpixel X larger than `1507 * 256` keeps the ship visibly pinned at `1507` while its internal position sits hundreds of pixels farther east.

```eps
const WR = 0x6617C8 + 8 * 8 + 4;   // Wraith right extent (u16)
const BC = 0x6617C8 + 12 * 8 + 4;  // Battlecruiser right extent (u16)
const WALL = 1507;
var oldW, oldB;

function save() { oldW = wread(WR); oldB = wread(BC); }
function release() { wwrite(BC, oldB); }  // release tick: restore Battlecruiser's 2-byte right extent
```

### ② Act 1 — 79 ticks of stationary acceleration and full-speed launch
The six Wraiths start with subpixel X set past the wall (`1958 * 256`, `451` pixels beyond `1507`) and receive a west move order ([Ignore (Normal)](ref:dat-orders-6)).
- Each tick, westward velocity pulls subpixel X down toward `1507 * 256`, yet integer [Position X](ref:cunit-28) stays pinned at `1507` for 79 ticks while [Move Speed](ref:cunit-3c) climbs all the way to [Flingy Top Speed](ref:cunit-34) (`1707`).
- Right before the last four updates (`WEST + 76`), the stage aligns all six ships' subpixel X to `1531 * 256` so they break free together. The instant subpixel X drops below `1507 * 256`, all six leave the wall at full speed and travel `503–520` pixels west.

### ③ Act 2 — two-byte restore, one-tick leap and simultaneous Yamato volley
→ Concept card: [Current order](../../concepts/current-order.md)

While pinned against `1507`, the twelve Battlecruisers stage their [Current Direction 1](ref:cunit-21), [Velocity Direction 1](ref:cunit-23), [Current Speed 1](ref:cunit-38), [Move Speed On X-Axis](ref:cunit-40) and subpixel X coordinates past the wall.
- One tick before release (`OPEN - 1`), the stage fills [Energy](ref:cunit-a2) and assigns each ship [Use Ability (Yamato Gun)](ref:dat-orders-113) targeting its paired Missile Turret ([Main Order ID](ref:cunit-4d) `113`, [Main Order State](ref:cunit-4e) `0`, [Order Target X](ref:cunit-58), [Order Target Unit](ref:cunit-5c), [Order Unit Type](ref:cunit-50) `124`, [Order Queue Timer](ref:cunit-85) `3`).
- On the release tick (`OPEN`), `release()` restores only the Battlecruiser's two-byte right extent. On the very next movement update, integer X snaps straight to each ship's subpixel X: `383–448` pixels per ship, averaging `+415` pixels across the fleet without `MoveUnit`.
- Because no teleport trigger runs, every Yamato order and target lock survives intact. All twelve fire together right after landing, and all twelve Turrets are destroyed on the same game tick (`0` ticks from first to last destruction).

```eps
// Tick before release: lock Yamato Gun (main order 113) onto each Turret
function aim(u, v) {
    wwrite(u + 0x50, 124);              // Order Unit Type: Missile Turret
    wwrite(u + 0xA2, 200 * 256);        // Energy
    bwrite(u + 0x85, 0); bwrite(u + 0x4E, 0);
    dwwrite(u + 0x58, dwread(v + 0x28));
    dwwrite(u + 0x5C, v);               // Order Target Unit
    bwrite(u + 0x4D, 113);              // Use Ability (Yamato Gun)
}
```

## Caveats
- **Unit dimension rows are shared by every unit of that type.** While a Wraith or Battlecruiser's right extent in [Units.dat - Unit Dimensions](ref:eud-6617c8) is widened, every other player's ships of the same type hit the same invisible wall. Always restore the original two bytes right after release.
- **Separate preparation from the release write.** Release itself is a single two-byte restore, but landing twelve ships in formation with Yamato locked relies on staging subpixel X, heading, velocity and target orders over the preceding ticks.
- **Jump distance follows each ship's staged subpixel X.** Because the twelve Battlecruisers line up in three staggered columns, individual leaps span `383–448` pixels and `+415` pixels is the fleet average.
- **Keep staged subpixel coordinates inside the real map bounds.** Make sure the stored subpixel X lands within playable map coordinates once the right extent is restored.
- **In multiplayer, run every step on the same frame for all players.** Unit dimensions, subpixel coordinates and orders are synced state, so never write them inside a local-player branch. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
