# Burrowed Mines That Self-Destruct Invincible Sieging Tanks

> Clearing a burrowed Zergling's movement-blocking flags while setting its grounded-building bit lets tanks drive straight over it and park. The moment a tank begins Siege Mode there, the engine's building-overlap check kills the tank outright, bypassing invincibility and Defensive Matrix.

![Demo video](result/video.mp4)

## What the video shows
The left lane holds three stock burrowed Zerglings and the right lane holds three armed burrowed Zerglings configured once. Science Vessels cast real Defensive Matrix on three tanks per lane and make them invincible before both squads roll forward together. The bottom HUD tracks each phase, left sieged count, right destroyed count and unburrowed mines.

- **Advance and park**: all six tanks drive smoothly over the burrowed Zerglings and park on top. Parking checks within 10 px on both axes with movement stopped, while invincibility and active Matrix are checked right before Siege Mode starts.
- **Siege Mode contrast**: 30 ticks after parking, all six tanks receive Siege Mode on the same frame. The three left tanks transform normally, while all three right tanks explode straight through invincibility and Defensive Matrix.
- **Mine recovery**: after the right tanks blow up, the script clears the mine flags and issues a separate Unburrow order so all three Zerglings emerge at full HP. `[J]` reruns the sequence and `[L]` resets to setup.

## Concepts
```
 Burrow complete (Order 117, Movement State 2) ── one-time flag setup per Zergling (0 per-frame upkeep)
   ├─ Clear Pathing Flags bit 0 + Status Flags bits 20 & 21 ──▶ skipped by pathing (tanks drive right over)
   └─ Set Status Flags bit 1 (0x02, grounded building)      ──▶ matched by Siege Mode overlap scan
        │
        ▼ Tank parks and starts Order 98 (Siege Mode)
 ① Pass state 0 ── hull and turret must be stopped and turret not uninterruptible to reach state 2
        │
        ▼
 ② State-2 overlap scan ── searches tank footprint for (bit 1 set && bit 21 clear)
        │                  match calls Order 0 (Die) directly on the tank itself
        ▼
 ③ Bypassed defenses ── ignores invincibility (0x04000000) and Defensive Matrix; Zergling takes 0 damage
```

### ① One-time arming — splits pathing collision from Siege overlap
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md) · [Unit collision boxes and building footprints](../../concepts/collision-box.md)

After a [Zerg Zergling](ref:dat-units-37) finishes [Burrow](ref:dat-orders-116) into [Idle (Burrowed)](ref:dat-orders-117), wait until [Movement State](ref:cunit-97) settles to `2` before writing the flags once; otherwise the post-burrow movement init rewrites bit 0 of [Pathing Flags](ref:cunit-105).
- Clearing the pathing block bit (`0x01`) in [Pathing Flags](ref:cunit-105) and ground-collision/no-collide bits (bits 20 and 21, `0x00300000`) in [Status Flags](ref:cunit-dc) lets tanks roll over the Zergling and park directly above it.
- Setting the grounded-building bit (`0x02`) in [Status Flags](ref:cunit-dc) marks it as a building obstacle. Briefly toggling the building bit in [Units.dat - Advanced Flags](ref:eud-664080) lets the script clear the building union's addon pointer (`+0xC0 = 0`) and set tech/upgrade IDs (`+0xC8 = 0x3D2C`, None) so death or removal while armed never cancels a stray research.

```eps
function armBurrowedMine(u) {
    if (!isBurrowed(u) || bread(u + 0x97) != 2) return 0; // wait for Burrowed + Movement State 2
    var advAddr = 0x664080 + wread(u + 0x64) * 4;
    var oldAdv = dwread(advAddr);
    dwwrite(advAddr, oldAdv | 1);        // safely zero building union slots
    dwwrite(u + 0xC0, 0);
    wwrite(u + 0xC8, 0x3D2C);            // tech = 44 (None), upgrade = 61 (None)
    dwwrite(advAddr, oldAdv);
    bwrite(u + 0x105, bread(u + 0x105) & 0xFE);              // clear pathing block bit 0
    dwwrite(u + 0xDC, (dwread(u + 0xDC) & 0xFFCFFFFF) | 2);  // clear bits 20 & 21 + set bit 1
    return 1;
}
```

### ② Siege overlap callback — kills the tank past invincibility and Matrix
→ Concept card: [Current order](../../concepts/current-order.md)

When a [Terran Siege Tank (Tank Mode)](ref:dat-units-5) begins [Siege Mode](ref:dat-orders-98), [Main Order State](ref:cunit-4e) `0` first verifies the tank type and checks that both hull and turret have stopped moving (`0x02` clear in [Movement Flags](ref:cunit-20)) and the turret is not uninterruptible (`0x2000` clear). Only then does state `2` scan the footprint for another unit with bit 1 (`0x02`) set and bit 21 (`0x00200000`) clear.
- The control Zerglings on the left lack bit 1, so the left tanks morph cleanly into [Terran Siege Tank (Siege Mode)](ref:dat-units-30).
- On the right, the armed Zerglings match the scan. The overlap callback ignores player ownership and immediately issues [Die](ref:dat-orders-0) to the tank itself—bypassing damage calculation, invincibility (`0x04000000`) and [Use Ability (Defensive Matrix)](ref:dat-orders-141) ([Matrix Damage Absorption](ref:cunit-112)).

### ③ Disarming before Unburrow — a separate step after the blast
The Zerglings stay burrowed after the tanks explode. Before issuing [Unburrow](ref:dat-orders-118) or removing the unit, call `disarmBeforeUnburrow()` to clear bit 1 (`0x02`) and restore the stock burrowed collision and pathing bits.

```eps
function disarmBeforeUnburrow(u) {
    dwwrite(u + 0xDC, (dwread(u + 0xDC) & 0xFFFFFFFD) | 0x00300000);
    bwrite(u + 0x105, bread(u + 0x105) | 0x01);
}
```

## Caveats
- **Death does not always land on the exact click frame.** State 0 waits until both hull and turret stop moving and the turret's uninterruptible bit clears before entering state 2; in the demo, Order 98 is written once all tanks are parked.
- **The overlap check ignores alliances and ownership.** An allied Siege Tank that starts Siege Mode on top of an allied armed mine will self-destruct the same way.
- **One-time arming needs no per-frame upkeep, but cleanup before unburrowing is mandatory.** Leaving the grounded-building bit set across unburrow or death invokes building cleanup, so zero the union slots on arm and call `disarmBeforeUnburrow()` beforehand.
- **Defensive Matrix has a finite [Matrix Timer](ref:cunit-114).** The stage verifies active invincibility and Matrix right before writing [Main Order ID](ref:cunit-4d) to Siege Mode.
- **Safe for multiplayer when synced.** All clients must write unit status flags on the same frame; the demo also sends `[J]` and `[L]` through spare [Player Alliances](ref:game-e544) command packets. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
