# A Rolling Ball of 40 Living Soldiers

> An Archon rolls across the field and sticks 40 living enemies onto its surface to form a moving sphere. While rolling, the attached troops fire in every direction to tear down a base, then burst free to walk or fight on foot again.

![Demo video](result/video.mp4)

## What the video shows
The left half is a control group pulling units with `MoveUnit` every frame, while the right half drives the rolling sphere through velocity fields and draw layers. Both sides use the same 40 soldiers (15 Marines, 15 Hydralisks, 5 Firebats, 5 Zealots) and the same seat layout formula.

- **Collection phase**: on the left, per-frame `MoveUnit` disrupts collision and movement so units fail to hold their seats. On the right, registered enemies within `radius + 30px` of the Archon are handed over at up to three per tick, putting all 40 onto the sphere by tick 124.
- **Base siege phase**: the camera pans east into a 9-building enemy base (60–100 HP each) as the ball rolls along 12 waypoints and fires in all directions, destroying all 9 buildings and logging 212 attack starts by tick 283.
- **Release phase**: at tick 284 the ball bursts, launching 10 riders per tick to outer landing spots. By tick 304 all 40 are free with their stock movement, collision and elevation restored, engaging 14 incoming Zerglings.

## Concepts
```
 ① Capture & roll  ── transfer enemies within r+30px → clear collision · rotate 40 seats with a 3×3 matrix
        │
        ▼
 ② Velocity lock   ── ease at 1/4 delta for the first 9 ticks, then write full delta to X/Y velocity (0 error)
        │
        ▼
 ③ Layer flip      ── alternate elevation table (17 / 3) with order 169 one side per tick for 3D depth
        │
        ▼
 ④ 360° fire & end ── widen weapon angle to 128 + Hold Position, then burst 15 ticks and restore physics
```

### ① Velocity-field lock — sticking troops to a sphere without `MoveUnit`
→ Concept card: [Flingy](../../concepts/flingy.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

After clearing collision (`0x00100000` in [Status Flags](ref:cunit-dc)) and setting [Flingy Movement Type](ref:cunit-27) to `3` and [Movement State](ref:cunit-97) to `9`, each frame computes the delta from the unit's fixed-point position ([Halt X Coordinate](ref:cunit-2c), [Halt Y Coordinate](ref:cunit-30)) to its target seat `(gx, gy)` and writes it straight into [Move Speed On X-Axis](ref:cunit-40) and [Move Speed On Y-Axis](ref:cunit-44).
- On the next movement step the engine adds those velocity components directly to the unit's position. For the first 9 ticks (`rAge < 9`), only one quarter of each axis delta is written so newly caught units pull smoothly onto the shell; from tick 10 onward the full residual is written, holding seat error at `0` from tick 12 onward.
- Keeping [Target Pos X](ref:cunit-10) and [Next Movement Waypoint X](ref:cunit-18) pointed at a distant corner while holding [Flingy Top Speed](ref:cunit-34) at `0x2000`, [Current Speed 1](ref:cunit-38) and [Move Speed](ref:cunit-3c) at `0x1000`, and [Flingy Acceleration](ref:cunit-48) at `0` prevents arrival braking from ever cutting the glide.

```eps
function glideTo(i, gx, gy, face, ease) {
    const e = rE[i];
    var px = dwread_epd(e + 0x2C / 4);
    var vx = gx - px;
    var vy = gy - dwread_epd(e + 0x30 / 4);
    if (ease != 0) { vx = sar2(vx); vy = sar2(vy); }
    var far = 16 | (16 << 16);
    if (px < 512 * 256) far = 1008 | (16 << 16);
    dwwrite_epd(e + 0x10 / 4, far); dwwrite_epd(e + 0x18 / 4, far);
    maskwrite_epd(e + 0x20 / 4, 0x00010006 | (face << 8), 0xFFFFFFF7);
    maskwrite_epd(e + 0x24 / 4, 3 << 24, 0xFF000000);
    dwwrite_epd(e + 0x34 / 4, 0x2000);
    dwwrite_epd(e + 0x38 / 4, GLIDE_SPEED); dwwrite_epd(e + 0x3C / 4, GLIDE_SPEED);
    dwwrite_epd(e + 0x40 / 4, vx); dwwrite_epd(e + 0x44 / 4, vy);
    dwwrite_epd(e + 0x48 / 4, 0);
    maskwrite_epd(e + 0x94 / 4, 9 << 24, 0xFF000000);
}
```

### ② 3D sphere rotation and alternating draw layers
→ Concept card: [Current order](../../concepts/current-order.md)

Each frame the center Archon moves by `(dx, dy)`, a fixed-point 3×3 rotation matrix turns proportionally to the roll distance and projects all 40 seats into screen offsets plus a signed depth value (`depth`).
- Because [Units.dat - Elevation Level](ref:eud-663150) has only one slot per unit type, each idle update tick switches only one hemisphere at a time — front (`17`) on one pass, back (`3`) on the next.
- Units crossing hemispheres receive `0x1000` in [Status Flags](ref:cunit-dc), [Main Order ID](ref:cunit-4d) `169` ([Close Door](ref:dat-orders-169)) and [Order Signal](ref:cunit-4f) `1`, which makes the engine copy the current [Units.dat - Elevation Level](ref:eud-663150) onto the sprite's draw layer. Once finished, `settleLayers()` restores Hold Position.

```eps
function askLayer(i, e) {
    maskwrite_epd(e + 0xDC / 4, FLAG_BUSY, FLAG_BUSY);
    maskwrite_epd(e + 0x84 / 4, 0, 0xFF00);
    maskwrite_epd(e + 0x4C / 4, 0x01000000 | (ORDER_LAYER << 8), 0x01FFFF00);
    rWait[i] = 1;
}
```

### ③ Firing in every direction while rolling and clean release
- Widening [Weapons.dat - Attack Angle](ref:eud-656990) from `16` to `128` on the four rider weapons (`0`, `25`, `38`, `64`) and issuing order 107 ([Hold Position (Normal)](ref:dat-orders-107)) with zeroed [Main Order Timer](ref:cunit-54) and [Order Queue Timer](ref:cunit-85) lets attached troops engage targets behind them without stopping to turn. The HUD counter (`Shots fired`) counts attack starts detected by increases in [Ground Weapon Cooldown](ref:cunit-55).
- Calling `burst()` dispatches 10 riders per tick toward 40 scattered landing spots over 15 ticks of eased flight, restores [Units.dat - Elevation Level](ref:eud-663150) to stock (`4`) via order 169, and writes back each unit's original speed, acceleration, turn radius, collision bit and [Movement State](ref:cunit-97) `0x0B`.

## Caveats
- **Weapon attack angle and elevation level are global DAT tables.** Changes made by `setup()` to [Weapons.dat - Attack Angle](ref:eud-656990) and per-tick swaps on [Units.dat - Elevation Level](ref:eud-663150) affect every unit of those four types; call `restoreTables()` when done.
- **Keep showcase tuning separate from the core lock.** The stage limits capture to 40 pre-registered units within `radius + 30px` (at most 3 per tick), tops up rider HP each tick while rolling, and sets enemy base buildings to 60–100 HP.
- **Left and right side comparisons use different sampling windows.** The left control stops its center X at the divider (`676`) and halts updates off-screen; right-side settlement checks within 2px at 14 ticks after full boarding, while the left checks within 8px on the 11th sample after boarding.
- **Drive velocity and order writes in synced code.** Every client must call `stepBall()` on the same frame to keep seat positions and combat in sync. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
