# A Fog-Sensing Statue That Freezes Under Vision

> Uses a parked Map Revealer running the fog-check stage of the right-click fog order to test live vision at any point. When an Observer, Scanner Sweep or Marine lights up the spot, reading the order change on the next frame halts the Ultralisk statue until fog returns.

![Demo video](result/video.mp4)

## What the video shows
A mirrored desert stage under explored fog holds a red Ultralisk statue, a Marine and a patrolling Observer acting as a flashlight in each lane. Both panels read a parked Map Revealer's order on the next frame to halt the statue when lit and march it toward the Marine in fog. The bottom HUD shows the left control state and the right statue's live vision state.

- **Left control panel**: resets its probe to stage `0` every frame so it never reaches the vision-check stage. Because the probe always returns `FOG`, the left statue keeps walking through Observer light and scans until it kills the Marine.
- **Right test panel**: sets its probe to stage `1` every frame to test live vision under the statue. Each time the Observer beam crosses it, the statue freezes on the spot; once fog closes back in, it resumes advancing toward the Marine.
- `[K]` **Drop scan**: places a Scanner Sweep over both statues. On the next frame the right probe detects vision and halts the right statue, keeping its movement at 0 pixels while the scan lasts before it resumes walking once the scan fades.
- `[L]` **Restart**: resets statues, Observers and Marines to their starting spots and returns the probes to their idle order.

## Concepts
```
 Each frame, feed a parked Map Revealer Order 133 (Right-Click in Fog) + target (x, y)
   ├─ Stage 0 (control): reset to 0 every frame ─▶ never runs vision check ─▶ stays Order 133 (FOG)
   └─ Stage 1 (test):    runs live vision check right away
         │
         ▼ Engine tests tile (x, y) against the revealer owner's live vision
   ┌─────┴──────────────────────────┐
   ▼ In fog (unseen)                ▼ Visible (Observer, Marine or Scan)
 Stays on Order 133               Falls back to Order 23 (idle)
   │                                │
   ▼ Read Main Order ID next frame  ▼
 Returns FOG ─▶ statue walks      Returns VISIBLE ─▶ statue freezes
```

### ① Right-click fog order — borrow the engine's own visibility check
→ Concept card: [Shared vision, fog and detection](../../concepts/vision-fog.md) · [Current order](../../concepts/current-order.md)

[Script (Right-Click Action)](ref:dat-orders-133) is the order given when a unit right-clicks ground still hidden in fog. Stage `0` sets up the move target and advances to stage `1`, while stage `1` checks whether the target tile is currently visible to the unit's owner.
- If the tile is in fog, the unit keeps [Script (Right-Click Action)](ref:dat-orders-133).
- If the tile is visible, the engine completes the order and falls back to the [Map Revealer](ref:dat-units-101)'s idle order, [Nothing 2 (Normal)](ref:dat-orders-23).
- A parked Map Revealer never walks, attacks or opens fog at its target coordinate, letting a single corner unit query live visibility anywhere on the map at 1-frame cadence.

```eps
const ORD_LOOK = 133;
const ORD_REST = 23;

function aim(eye, x, y, stage) {
    if (isEye(eye) == 0) return;
    wwrite(eye + 0x58, x);      // Order Target X
    wwrite(eye + 0x5A, y);      // Order Target Y
    dwwrite(eye + 0x5C, 0);     // Order Target Unit = 0
    bwrite(eye + 0x4E, stage);  // 1 runs the fog check; 0 resets the control eye
    bwrite(eye + 0x85, 0);      // Order Queue Timer = 0
    bwrite(eye + 0x4D, ORD_LOOK);
}

function read(eye) {            // Call on the next frame to read the verdict
    if (isEye(eye) == 0) return FOG;
    if (bread(eye + 0x4D) == ORD_LOOK) return FOG;
    return VISIBLE;
}
```

### ② The one-frame query loop — read, steer, then aim again
Every frame, the stage script (1) reads [Main Order ID](ref:cunit-4d) on both eyes from the previous frame, (2) steers each statue to stop ([Nothing 2 (Normal)](ref:dat-orders-23)) or attack-move, and (3) loads the statue's current coordinates into [Order Target X](ref:cunit-58) and [Order Target Y](ref:cunit-5a) for the next frame.
- Clearing [Order Target Unit](ref:cunit-5c) to `0` and [Order Queue Timer](ref:cunit-85) to `0` ensures the order executes on the very next tick.
- The left control eye overwrites [Main Order State](ref:cunit-4e) back to `0` every frame so stage `1` never runs.
- On restart, `release()` zeroes the target coordinates and sets [Main Order State](ref:cunit-4e) to `0` and [Main Order ID](ref:cunit-4d) to [Nothing 2 (Normal)](ref:dat-orders-23), putting the probe back into its default idle state.

### ③ Faster fog fade for the flashlight arena
Stock fog refreshes roughly every 100 frames, leaving linger vision after a light moves away. To make the statue resume walking shortly after the Observer sweeps past, the stage trims [Units.dat - Sight Range](ref:eud-663238) and writes `1` to [Fog of War Update Counter](ref:eud-51ce98) every 12 frames.

## Caveats
- **Each answer reflects the previous frame's coordinates.** After calling `look()`, let one engine tick execute the order before reading `FOG` or `VISIBLE` on the following frame.
- **Each probe checks only its own owner's vision.** To test vision for multiple players, park one Map Revealer per player.
- **Sight-range edits are stage-only global tweaks.** Writing [Units.dat - Sight Range](ref:eud-663238) and [Fog of War Update Counter](ref:eud-51ce98) only speeds up fog transitions in the demo; the probe itself modifies no DAT tables.
- **Run probe orders in synced code for multiplayer.** Both probe orders and statue steering are synced state; the demo's `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) directly for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
