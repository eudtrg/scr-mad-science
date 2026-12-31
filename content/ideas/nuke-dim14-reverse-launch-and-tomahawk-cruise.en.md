# Nuclear Missiles That Launch Downward and Cruise Sideways

> Changing the Nuclear Missile's left and top dimension bytes and flight profile only at launch and descent sends a missile plunging south out of its silo, then cruising horizontally, climbing straight north, or fanning out in a four-missile salvo.

![Demo video](result/video.mp4)

## What the video shows
On a desert stage, Nuclear Missiles strike enemy bases along four unconventional paths. The bottom HUD shows the active scene, plus the blast-phase counter and remaining enemies in Scene 3.

- `[H]` **Downward silo launch + horizontal cruise**: instead of rising north from the right-hand silo, the warhead moves south (+180 px) for about 1.5 seconds, then emerges from the right edge and cruises 544 px due west with zero Y drift into the left fortress.
- `[J]` **Bottom upward climb**: the warhead emerges along the bottom edge and flies 240 px straight north into the top enemy base.
- `[K]` **Four-missile fan salvo**: four warheads emerge on the same tick from the right flank along four distinct headings (NW, WNW, W and WSW), wiping out all four enemy outposts (20 units). `[L]` restores stock dimensions and restarts Scene 1.

## Concepts
```
 Two points where Order 125 (Attack (Nuke)) reads the unit dimension box
   ├─ ① Launch (state 0) ── sets move target to (siloX, dim14.top)
   │                        setting dim14.top > siloY aims south below the silo
   │                        on state 1 restore stock (7, 14) and release movement
   │
   └─ ② Descent spawn (state 4 -> 5) ── places warhead at (max(targetX, dim14.left), max(targetY-320, dim14.top))
                                        on the first tick of state 5 restore (7, 14) and resync speed/waypoints
                                        -> horizontal, upward, or 4-way fan cruise into state 6 detonation
```

### ① Launch tick (state 0) — plunging south out of the silo
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md) · [Current order](../../concepts/current-order.md)

When a Ghost calls [Attack Ground (Nuke)](ref:dat-orders-128), the [Nuclear Missile](ref:dat-units-14) enters state 0 of [Attack (Nuke)](ref:dat-orders-125). The engine reads `top` from [Units.dat - Unit Dimensions](ref:eud-6617c8) as the ascent target Y; setting `top` to `1044` (180 px south of the silo) sends the warhead downward instead.
- For that single state-0 tick, bit `0x2000` in [Status Flags](ref:cunit-dc) holds movement so boundary clamping does not snap the warhead off the silo. As soon as [Main Order State](ref:cunit-4e) reaches `1`, the script restores stock `(7, 14)`, clears the bit and zeroes [Movement State](ref:cunit-97).
- Lowering [Flingy.dat - Top Speed](ref:eud-6c9ef8) to `1400` and [Flingy.dat - Acceleration](ref:eud-6c9c78) to `80` makes the downward silo exit clearly visible before orbit.

```eps
const DIM14_LEFT = 0x661838;  // Nuclear Missile dimension box left (2B, stock 7)
const DIM14_TOP  = 0x66183A;  // Nuclear Missile dimension box top  (2B, stock 14)

function armReverseLaunch(u, launchTop) {
    setDim14(savedLeft, launchTop);
    dwwrite(u + 0xDC, dwread(u + 0xDC) | 0x00002000);
}

function releaseReverseLaunch(u) {
    restoreDim14();
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFFDFFF);
    bwrite(u + 0x97, 0);
}
```

### ② Descent emergence (state 4 to 5) — horizontal, upward and fan-spread flight
→ Concept card: [Flingy](../../concepts/flingy.md)

When the warhead transitions from orbit wait (state 4) to descent (state 5), the engine clamps its spawn position to `(max(targetX, dim14.left), max(targetY - 320, dim14.top))` and then orders it straight toward [Order Target X](ref:cunit-58) and [Order Target Y](ref:cunit-5a).
- **Horizontal cruise**: writing `left = 1336, top = 928` and setting bit `2` of [Order Signal](ref:cunit-4f) spawns the warhead at the east edge on the target's exact Y line so it flies dead west.
- **Upward climb**: writing `left = 7, top = 1076` spawns it south of the `Y = 836` target so it climbs due north.
- **Four-missile salvo**: tracking each Ghost's [Connected Unit](ref:cunit-80) during [Nuke Track (Ghost)](ref:dat-orders-129) waits until all four warheads reach state 4, then writes `left = 1328, top = 928` and signals all four on the same tick.

### ③ State-5 unclamping and flight profile sync
On the first tick of state 5, the script restores stock `(7, 14)` and copies cruise speed `3000` and acceleration `80` into the warhead's [Flingy Top Speed](ref:cunit-34) and [Flingy Acceleration](ref:cunit-48). Rewriting [Target Pos X](ref:cunit-10), [Target Pos Y](ref:cunit-12), [Next Movement Waypoint X](ref:cunit-18), [Next Movement Waypoint Y](ref:cunit-1a), [Next Target Waypoint X](ref:cunit-1c), [Next Target Waypoint Y](ref:cunit-1e) and [Movement Flags](ref:cunit-20) frees the missile to cruise smoothly west, north or diagonally.

```eps
function releaseCruiseTarget(u) {
    restoreDim14();
    dwwrite(u + 0x34, dwread(NUKE_TOP_SPEED));
    wwrite(u + 0x48, wread(NUKE_ACCEL));
    var tx = wread(u + 0x58);  var ty = wread(u + 0x5A);
    wwrite(u + 0x10, tx);      wwrite(u + 0x12, ty);
    wwrite(u + 0x18, tx);      wwrite(u + 0x1A, ty);
    wwrite(u + 0x1C, tx);      wwrite(u + 0x1E, ty);
    bwrite(u + 0x20, (bread(u + 0x20) & 0xDB) | 0x01);
    bwrite(u + 0x97, 0);
}
```

## Caveats
- **This takes more than the four dimension bytes alone.** `dim14.left` and `dim14.top` choose the launch and emergence points, while restoring stock values on state 5 and resyncing per-unit speed and waypoints keep the cruise path unclamped.
- **Movement stays on the 2D map plane.** The downward plunge and upward climb are south and north travel across X/Y coordinates rather than separate height layers or altered gravity.
- **Global tables are shared by every Nuclear Missile.** Restore `dim14` to `(7, 14)` immediately on states 1 and 5 so other nukes are unaffected, and restore speed and acceleration to stock (`8533`, `33`) when finished.
- **Scene 3's `Blasts` counter tracks blast-phase entry.** It increments as each warhead enters state 6 or leaves [Main Order ID](ref:cunit-4d), while remaining enemy units across the four outposts are counted separately.
- **Synchronized for multiplayer.** The demo relays `[H]`, `[J]`, `[K]` and `[L]` through command packets so all clients switch scenes on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
