# Archons That Meld Straight Through a Stasis Cube

> Normally Stasis clears a frozen Templar's target link and breaks an Archon or Dark Archon meld. Flipping one Orders.dat byte to keep targets while disabled lets the free twin absorb the frozen partner, inheriting the remaining Stasis duration and invincibility.

![Demo video](result/video.mp4)

## What the video shows
A split sand studio pits vanilla on the left against the 1-byte patch on the right. On both halves an Arbiter casts Stasis Field on the right-hand twin as each pair walks to merge. The bottom HUD shows the stage state, nearby shell hits (`Nearby Shells`) and maximum Archon durability drop (`Archon Damage`).

- `[J]` **High Templar → Archon**: on the vanilla left, freezing clears the partner link and the walking Templar aborts. On the patched right, the free High Templar walks into the ice, absorbs its frozen twin into an Archon that inherits Stasis and invincibility, and sits inside the ice through shells from two Siege Tanks.
- `[K]` **Dark Templar → Dark Archon**: with off-screen Observers detecting the cloaked Dark Templars, the same split repeats and produces a Stasis-encased invincible Dark Archon on the right.
- `[L]` **Reset**: replays the active pair from the start.

## Concepts
```
 178 of 189 stock orders have Orders.dat - Keep Target When Disabled = 0 (including 105 & 183)
        │
        ├─ ① Vanilla (0) ── Stasis hits → frozen twin's Order Target Unit cleared to 0
        │                   → walking twin checks mutual partner next tick and aborts merge
        │
        └─ ② Patched (1) ── Stasis hits → frozen twin keeps Order Target Unit intact
                            → walking twin passes mutual check → merges through ice → inherits Stasis
```

### ① One Orders.dat byte — when the merge breaks and how to keep it alive
→ Concept card: [Current order](../../concepts/current-order.md) · [Status timers and disable checks](../../concepts/status-timers.md)

Out of 189 stock orders, 178 hold `0` in [Orders.dat - Keep Target When Disabled](ref:eud-6651c0), which wipes [Order Target Unit](ref:cunit-5c) to `0` whenever Stasis, Lockdown or Maelstrom hits. Both Archon merge order 105 ([Move and Morph Archon](ref:dat-orders-105)) and Dark Archon merge order 183 ([Dark Archon Meld](ref:dat-orders-183)) default to `0`.
- Merging requires both Templars' [Order Target Unit](ref:cunit-5c) fields to point at each other. On stock settings, once order 147 ([Use Ability (Stasis Field)](ref:dat-orders-147)) freezes one twin, its target pointer is cleared and the walking twin cancels on its next mutual-partner check.
- The demo flips [Orders.dat - Keep Target When Disabled](ref:eud-6651c0) to `1` for the active merge order (`105` or `183`) right after the left impact lands, then immediately restores `0` once the right impact lands.

```eps
const ORD_KEEP_TARGET = 0x6651C0; // Orders.dat - Keep Target When Disabled (1B x 189)

function enableMeldKeepTarget(ord) {
    backupOriginals();
    if (ord == ORD_ARCHON_WARP || ord == ORD_DARK_MELD) {
        bwrite(ORD_KEEP_TARGET + ord, 1);
    }
}
```

### ② Absorbing through ice and inheriting Stasis invincibility
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

Because the frozen twin's target pointer survives Stasis, the walking twin passes the mutual-partner check and executes the stock merge routine.
- During the merge, the higher status timers copy over to the merged unit; after [Unit Type](ref:cunit-64) switches, the remaining [Stasis Timer](ref:cunit-119) reapplies the ice overlay and invincibility bit (`0x04000000` in [Status Flags](ref:cunit-dc)).
- Invincibility lasts strictly for the remaining [Stasis Timer](ref:cunit-119) and ends naturally once Stasis thaws.
- Because enemy tanks cannot directly target an invincible Archon, the demo parks a non-colliding marker Probe (8,192 HP) two pixels behind the Archon (`oy - 2`) and has two Siege Tanks alternate order 10 ([Attack Unit (Normal)](ref:dat-orders-10)) on it. `Nearby Shells` counts hits on that marker Probe, and `Archon Damage` tracks the maximum drop seen in the Archon's combined [HP](ref:cunit-08) and [Shield Points](ref:cunit-60).

```eps
// Flip the 1-byte order flag only between the left and right Stasis impacts, then restore
if (leftIce == 0 && T.getStasisTimer(lIce) > 0) {
    leftIce = sTick;
    T.enableMeldKeepTarget(mergeOrder);
}
if (phase == 0 && leftIce != 0 && rightIce != 0) {
    T.restoreAll();
    phase = 1;
}
```

## Caveats
- **Invincibility lasts only for the remaining Stasis duration.** Once the inherited [Stasis Timer](ref:cunit-119) ticks down to `0` and thaws, the Archon or Dark Archon takes damage normally.
- **The order-table byte applies to every player's merge orders.** Call `restoreAll()` right after the target window if you do not want the behavior map-wide.
- **Cloaked Dark Templars need detection before Arbiters can cast Stasis.** Scene 2 waits for off-screen Observers to update [Visibility Status](ref:cunit-e4) before casting on the Dark Templars.
- **Write the order flag in synced code.** The demo's `[J]`, `[K]` and `[L]` scene keys read local [Virtual Key Array](ref:eud-596a18) input for single-player viewing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
