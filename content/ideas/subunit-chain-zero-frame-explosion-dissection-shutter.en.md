# Frozen Eight-Stage Explosion Dissection and 1-Tick Shutter

> Chains 24 hidden Civilians across 3 Dropships into three 8-unit subunit rows running at 1× to 8× sprite speed. After detaching 24 explosion sprites and lending them for 2 ticks, all 24 freeze as an 8-stage dissection while a central blast steps 1 tick per keypress.

![Demo video](result/video.mp4)

## What the video shows
Eight Battlecruisers, eight Carriers and eight lifted Command Centers (3 rows × 8 = 24 units) form a grid while one reference Battlecruiser at upper right explodes first at normal speed. Another lifted Command Center stands further right for the manual shutter.

- `[J]` **Freeze three rows into eight ages**: kills all 24 units, detaches their explosion sprites on the next tick, and lends them to the hidden chains for 2 ticks so each row freezes across `+2` to `+16` ticks (8 stages, 2 ticks apart). Four live Wraiths then weave through the frozen blasts.
- `[K]` **One-tick manual shutter on the central blast**: the camera pans right, detonates the Command Center and freezes its blast. Each `[K]` press and release advances it by 1 tick, finishing on tick 28 (27 presses plus the initial death tick).
- `[L]` **Staggered 24-blast thaw**: back on the grid, `[L]` resumes all 24 explosions at 1× speed so the oldest right-hand blasts (`+16` ticks) finish first, cascading right to left.

## Concepts
```
 Hidden-list loop (3 Dropships × 8 loaded Civilians = 24 dummies, one chain per row)
   D[0] ──Sub Unit──▶ D[1] ──Sub Unit──▶ … ──Sub Unit──▶ D[7]
    (1×/tick)          (2×/tick)                          (8×/tick)  → 36/row, 108 total
        │
 ① Detach & expose (2 ticks) ── next tick after death, zero Sprite and lend to D[0..23] (+2..+16 ticks)
 ② Freeze & park             ── clear all Sub Unit links and restore each dummy's Sprite (4 Wraiths pass)
 ③ 1-tick manual shutter     ── lend central blast to unlinked D[0] for 1 tick per keypress (27 steps)
 ④ Staggered thaw            ── lend all 24 back to unlinked D[0..23] → right-to-left 1× finish
```

### ① Hidden Dropship subunit chains — 1× to 8× sprite speed per row
→ Concept card: [Unit linked lists and free pool](../../concepts/unit-lists.md) · [Transport slots and subunits](../../concepts/transport-and-subunits.md)

Loading 8 Civilians into each of 3 off-screen invincible Dropships places all 24 dummies (`D[0..23]`) in the hidden list at [Hidden Unit List Head](ref:eud-628428).
- The hidden-list loop advances each passenger's sprite and recursively walks its [Sub Unit](ref:cunit-70) chain.
- Chaining each row serially (`D[0] → D[1] → ... → D[7]`, never crossing rows) makes dummy `k` step its sprite `k + 1` times per tick (`36` per row, `108` total). All 24 stay completed and loaded ([Status Flags](ref:cunit-dc) `0x41`, [Connected Unit](ref:cunit-80) set to their Dropship) with [Main Order ID](ref:cunit-4d) and [Secondary Order ID](ref:cunit-a6) on [Nothing 2 (Normal)](ref:dat-orders-23) and [Movement State](ref:cunit-97) `2`.

### ② Detaching blasts and 2-tick exposure — freezing an 8-stage dissection
→ Concept card: [Images and iscript](../../concepts/iscript.md)

Pressing `[J]` calls `KillUnit` on all 24 units, running 1 death tick that opens their explosion sprites.
- On the next tick (`start + 1`), each dying unit ([Main Order ID](ref:cunit-4d) `0` [Die](ref:dat-orders-0), [Main Order State](ref:cunit-4e) `1`) has its [Sprite](ref:cunit-0c) zeroed to detach the blast. The unit slots are freed ([Unit Pool In-Use Count](ref:eud-6283f0) drops) while the explosion sprites stay alive.
- `expose()` turns on `links(1)` and lends `S[0..23]` to `D[0..23]`'s [Sprite](ref:cunit-0c) for 2 ticks, then `freezeRows()` at `start + 3` clears every link and restores `orig[i]` (`park(i)`). While all 24 blasts stay frozen across `+2` to `+16` ticks, four live Wraiths with boosted [Flingy Top Speed](ref:cunit-34) and [Flingy Acceleration](ref:cunit-48) fly right through them.

```eps
function links(on) {
    for (var i = 0; i < 24; i++) {
        var next = 0;
        if (on && i % 8 < 7) next = D[i + 1];
        dwwrite(D[i] + 0x70, next);     // per-row Sub Unit chain (no cross-row links)
    }
}
function expose() {                     // detach one tick after death, lend for 2 ticks
    for (var i = 0; i < 24; i++) { detach(U[i], S[i]); U[i] = 0; }
    links(1);
    for (var i = 0; i < 24; i++) dwwrite(D[i] + 0x0C, S[i]);
}
function freezeRows() {                 // break chains after 2 ticks and park original Sprites
    links(0);
    for (var i = 0; i < 24; i++) park(i);
}
```

### ③ One-tick manual shutter on `D[0]` and right-to-left domino thaw
With subunit links cleared, a single hidden dummy advances its sprite by exactly 1 tick per game tick.
- After detaching the right Command Center's blast `S[24]`, the shutter borrows the unlinked first dummy `D[0]` (not the tail). Each `[K]` press runs `step()` to assign `S[24]` to `D[0]`'s [Sprite](ref:cunit-0c) for 1 tick and `closeShutter()` parks `orig[0]` on the next tick until it finishes on tick 28 (27 presses).
- Pressing `[L]` lends `S[0..23]` back to unlinked `D[0..23]` at 1× speed. Battlecruisers and Carriers finish in `17 - 2 × (i % 8)` ticks and Command Centers take 8 ticks more, clearing right to left before `restore(24)` restores all 24 dummies and the wreck image.

```eps
function step() {                       // lend central blast to unlinked D[0] for 1 tick
    if (busy || !S[24] || steps >= 27 || dwread(D[0] + 0x70)) { errors++; return; }
    dwwrite(D[0] + 0x0C, S[24]); busy = 1;
}
function closeShutter() {               // park orig[0] immediately on the next tick
    if (!dwread(D[0] + 0x0C)) { S[24] = 0; returned = 1; }
    steps++; busy = 0; park(0);
}
```

## Caveats
- **Never leave a live dummy's sprite pointer at `0` across an update.** Always call `park(i)` in the same tick to put `orig[i]` back into [Sprite](ref:cunit-0c).
- **Never cross row boundaries or form a cycle in subunit links.** Pointing [Sub Unit](ref:cunit-70) back to an earlier dummy or itself traps the hidden-list recursion in an infinite loop.
- **Enable chains only once all 24 dummies are boarded.** Confirm each Civilian boarded its Dropship via [Move/Enter Transport](ref:dat-orders-92) with valid [HP](ref:cunit-08) and [Sprite](ref:cunit-0c) first.
- **Restore temporary staging table edits after use.** [Units.dat - Start Direction](ref:eud-6605f0), the flyby Wraiths' [Flingy.dat - Top Speed](ref:eud-6c9ef8) and [Flingy.dat - Acceleration](ref:eud-6c9c78), and wreck sprite `274`'s [Sprites.dat - Image](ref:eud-666160) (`542`) are restored after spawning or thaw; in a live map also restore the tightened [Units.dat - Unit Dimensions](ref:eud-6617c8).
- **The demo's hotkeys read local keys.** `[J]`, `[K]` and `[L]` poll [Virtual Key Array](ref:eud-596a18) for single-player viewing. Because [Sprite](ref:cunit-0c) and [Sub Unit](ref:cunit-70) are synced state, run them on the same frame for every client in multiplayer. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
