# Boomerang Shots That Curve Behind the Shooter

> Setting one weapon launch-spin byte to about 169 degrees makes Valkyrie and Missile Turret rockets sweep behind the shooter like butterfly wings before striking the target. With tuned turn speeds on Yamato and Dragoon shots—and extended lifetime on Scout missiles—all three swing backward and loop back onto their targets.

![Demo video](result/video.mp4)

## What the video shows
The bottom HUD displays the active mode and total kills. Friendly units near center fire toward enemies to the right or north, leaving wide open space behind them so each backward arc reads clearly.

- `[H]` **Valkyrie & Turret butterfly boomerang**: two Valkyries and two Missile Turrets engage a Battlecruiser and Carrier group. For the first 1.5 seconds (37 ticks) they fire with stock settings; flipping one launch-spin byte per weapon to `120` sends their missiles fanning backward in twin butterfly arcs before curving into the fleet.
- `[J]` **Tri-race boomerang showcase**: two Battlecruisers (Yamato Gun), two Scouts and two Dragoons fire north at two Carriers (180 HP, 90 Shield) and four ground targets (Siege Tanks and Ultralisks at 18 HP) across two waves. Every projectile peels off behind its shooter and swings back to finish the targets.
- `[K]` **Lurker 90-degree twin wings**: an extra hotkey built into the map sets Lurker launch spin to `64` (±90°), so four burrowed Lurkers aiming north at a lone Nexus deal zero damage to it while carving corridors to their left and right. `[L]` restores every modified table byte to stock.

## Concepts
```
 Weapon fires ── computes aim angle toward the target
     │
     ▼
 ① Add launch spin ── adds Weapons.dat - Launch Spin with a left/right sign to pick initial heading
     │                120 = ±168.75° (11.25° off straight behind), 64 = ±90°
     ▼
 ② Turn back in flight ── stock Behavior (0, 1, 8) stays intact; projectile turns by Flingy.dat - Turn Radius
     │
     ▼
 ③ Complete the arc ── Valkyrie/Turret need only 1 spin byte; Yamato/Dragoon tune turn rate, Scout also adds lifetime
```

### ① Launch spin — bends the starting angle behind the shooter
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

When a projectile spawns, the engine adds [Weapons.dat - Launch Spin](ref:eud-657888) with a chosen left or right sign to the line-of-sight heading. On the 256-direction circle, `120` equals ±168.75° (11.25° to either side of straight behind) and `64` equals an exact ±90°.
- [Longbolt Missiles](ref:dat-weapons-29) (stock `0`) and [Halo Rockets](ref:dat-weapons-103) (stock `64`) already have generous turning and flight duration, so changing just that single launch-spin byte to `120` produces wide backward butterfly loops.
- [Subterranean Spines](ref:dat-weapons-109) travel in straight lines, so setting launch spin to `64` sends spines straight east and west at right angles while the Lurkers aim north.

```eps
const W_LAUNCH_SPIN  = 0x657888;  // per-weapon launch spin (1B)
const SPIN_BOOMERANG = 120;       // ±168.75 deg rear butterfly angle

function applyScene1Boomerang() {
    restoreAll();
    bwrite(W_LAUNCH_SPIN + 29,  SPIN_BOOMERANG); // Longbolt Missiles
    bwrite(W_LAUNCH_SPIN + 103, SPIN_BOOMERANG); // Halo Rockets
}
```

### ② Turn speed and lifetime tuning — shapes a wide U-turn
→ Concept card: [Flingy](../../concepts/flingy.md)

[Yamato Gun](ref:dat-weapons-30), [Phase Disruptor (Normal)](ref:dat-weapons-66) and [Anti-matter Missiles (Normal)](ref:dat-weapons-74) keep their stock [Weapons.dat - Behavior](ref:eud-656670) values (`0`, `1` and `8`), with only turning and lifetime adjusted where needed so the backward launch forms a clean return loop.
- [Flingy.dat - Turn Radius](ref:eud-6c9e20) is set to `13→20` on Scout missiles (`154`), `127→28` on Dragoon shots (`159`) and `127→24` on Yamato fireballs (`158`). Dragoon and Yamato turn so fast at stock `127` that they snap forward immediately; lowering their turn rate opens a wide sweeping arc.
- [Weapons.dat - Remove After](ref:eud-657040) is already `255` in stock for Dragoon and Yamato and is left untouched. Only Scout missiles (stock `30`) are raised to `255` so they survive the long rear detour back to the target.

```eps
const W_REMOVE_AFTER = 0x657040;  // per-weapon projectile lifetime (1B)
const F_TURN_SPEED   = 0x6C9E20;  // flingy turn speed (1B)

function applyScene2TriRace() {
    restoreAll();
    bwrite(W_LAUNCH_SPIN  + 74, 120);  // Scout: spin + lifetime + turn
    bwrite(W_REMOVE_AFTER + 74, 255);
    bwrite(F_TURN_SPEED   + 154, 20);
    bwrite(W_LAUNCH_SPIN  + 66, 120);  // Dragoon: spin + turn
    bwrite(F_TURN_SPEED   + 159, 28);
    bwrite(W_LAUNCH_SPIN  + 30, 120);  // Yamato: spin + turn
    bwrite(F_TURN_SPEED   + 158, 24);
}
```

### ③ Saving and restoring stock rows
At startup, the script backs up the launch spin and lifetime of all six weapons plus the turn speed of the three flingy entries. Switching scenes or pressing `[L]` runs `restoreAll()` to write every byte back cleanly.

## Caveats
- **Weapon and flingy tables are shared across all players and matching units.** Restore modified rows once a scene or attack finishes if other units on the map need stock arcs.
- **Never lower turn speed to `0`.** At `0`, projectiles fly straight backward and never turn around toward the target; this demo keeps all three tuned projectiles at `20` or above.
- **Valkyries do not start from a `0` launch spin.** Stock [Halo Rockets](ref:dat-weapons-103) already use `64`, so Scene 1 contrasts `64` against `120` on Valkyries and `0` against `120` on Missile Turrets.
- **In multiplayer every player must modify tables on the same frame.** The demo's `[H]`, `[J]`, `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
