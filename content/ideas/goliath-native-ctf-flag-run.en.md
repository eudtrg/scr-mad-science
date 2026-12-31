# Goliaths Running Capture the Flag With Stock Rules

> Sets Elapsed Time to 600 to wake up stock Flag Beacons and adds the Worker flag to Goliaths so they can carry enemy flags. When the first Goliath falls, its teammate picks up the dropped flag, clears the ambush and captures it at home.

![Demo video](result/video.mp4)

## What the video shows
The desert arena splits into mirrored left and right halves, each with a red Flag Beacon at upper-right, a blue Flag Beacon at lower-left, two blue Goliaths and three ambushing red Marines. The left lane uses hero Goliaths (Alan Schezar, sharing the same body art), while the right lane uses regular Goliaths with the Worker flag enabled. The bottom HUD shows each lane's flag state and demo `Score`.

- **Left control lane (hero Goliaths)**: touching the red flag does nothing, leaving the flag on the enemy beacon, and even after the second Goliath returns to the blue beacon the demo score stays at `Score 0`.
- **Right flag run (carrier Goliaths)**: both red beacons raise their flags by tick 2. The lead Goliath grabs the red flag onto its back, gets cut down by the Marine ambush at tick 138 and drops the flag right where it falls.
- **Relay and capture**: the second Goliath picks up the dropped flag at tick 203, wipes out all three Marines and reaches the blue beacon at tick 274, capturing the flag and incrementing the demo counter to `Score 1`.
- `[L]` **Restart**: clears units and flags and commands both beacons to raise fresh flags.

## Concepts
```
 Three functional settings (4 core writes) + two visual adjustments
   ① Elapsed Time (0x58D6F8) = 600    ── bypasses Flag Beacon (198) Order 153 wait → spawns Flag (215)
   ② Goliath Advanced Flags |= 0x08   ── adds Worker flag → qualifies for enemy flag pickup & carry
   ③ Orders 2 & 3 flee bit (0x664C80) = 0 ── stops worker-flagged carrier from fleeing under fire (2 writes)
        │
        ▼ pickup, drop, relay and beacon capture all run inside stock engine flag logic
 ④ Visual tweaks ── body elevation +1 (flag draws over turret) + tint body to flag owner while carrying
```

### ① Elapsed Time 600 and the Worker flag on Goliaths
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md) · [Current order](../../concepts/current-order.md)

A stock [Terran Flag Beacon](ref:dat-units-198) starts in [CTF COP (Initialize)](ref:dat-orders-153), waiting until [Elapsed Time](ref:game-e608) reaches `600` before creating a [Flag](ref:dat-units-215) and switching to [Idle (CTF COP)](ref:dat-orders-154). Three settings (four direct writes at startup) open the engine's built-in flag pickup, drop and capture loop for Goliaths.
- `openFlagBases()` writes `600` to [Elapsed Time](ref:game-e608) once so every Flag Beacon skips its 600-second wait.
- `allowCarrier()` sets the Worker bit (`0x08`) on [Terran Goliath](ref:dat-units-3) in [Units.dat - Advanced Flags](ref:eud-664080) so Goliaths pass the flag-pickup check, and clears [Orders.dat - Can Flee When Attacked](ref:eud-664c80) on both [Guard (Normal)](ref:dat-orders-2) and [Guard (Player)](ref:dat-orders-3) so the worker-flagged carrier stands its ground under fire.
- From there the engine handles linking the carrier (`+0xC0`), the flag's carrier pointer (`+0xD4`) and [Resource Type](ref:cunit-e0), dropping the flag at the death spot when terrain permits, and removing the flag upon reaching a friendly beacon.

```eps
function openFlagBases() {
    dwwrite(ELAPSED_TIME, FLAG_TIME);                   // 0x58D6F8 = 600 (skip beacon wait)
}

function allowCarrier(uid) {
    if (saved == 0) {
        savedLayer = bread(DRAW_LAYER + uid);
        bwrite(DRAW_LAYER + uid, savedLayer + 1);       // body elevation +1 (flag over turret)
        saved = 1;
    }
    dwwrite(ABILITY + uid * 4, dwread(ABILITY + uid * 4) | WORKER); // Worker bit 0x08
    bwrite(RUNS_AWAY + ORD_GUARD_A, 0);                 // disable flee on Order 2
    bwrite(RUNS_AWAY + ORD_GUARD_B, 0);                 // disable flee on Order 3
}
```

### ② Drawing the flag ahead of the turret and tinting the carrier
→ Concept card: [Images and iscript](../../concepts/iscript.md)

Because a Goliath's turret draws on top of its chassis, `allowCarrier()` raises [Units.dat - Elevation Level](ref:eud-663150) by `+1` (from 4 to 5) before spawning, and `paintFlag()` updates the carrier's [Sprite](ref:cunit-0c) [Player ID](ref:csprite-0a) each frame to match the held flag's [Player ID](ref:cunit-4c) (red) so the run reads clearly.
- For visual contrast, the left lane places [Alan Schezar (Goliath)](ref:dat-units-17) (sharing the same body art, armor `3`) alongside the right lane's [Terran Goliath](ref:dat-units-3) (armor `1`), setting lead HP to `15` and `25` respectively so both fall after five 6-damage Marine shots.

## Caveats
- **Verify a unit image's special overlay table before making it a flag carrier.** The engine's flag-attachment updater reads the image's special overlay pointer directly. Goliath image `234` links to special overlay `240`; check any other candidate unit's image table before enabling the Worker flag on it.
- **The HUD's `Score 1` is the stage's own capture counter.** Flag spawning, pickup, drop and capture removal run through stock engine logic, while the demo detects capture within 72 px of the blue beacon to increment its own `score` counter rather than using the official CTF scoreboard. To re-raise a captured flag, reset the beacon's [Main Order ID](ref:cunit-4d) to [CTF COP (Initialize)](ref:dat-orders-153).
- **Elapsed Time 600 and the Worker flag are global.** Triggers checking Elapsed Time immediately see `>= 600`, and both the Goliath Worker flag and cleared flee bytes on Orders 2 and 3 apply to every player. Call `restoreAll()` only while nobody holds a flag.
- **Blocked terrain at the carrier's death spot can shift or reset the dropped flag.** Open ground drops it in place; in multiplayer run startup setup and `paintFlag()` on the same frame for every player. `[L]` polls [Virtual Key Array](ref:eud-596a18) locally. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
