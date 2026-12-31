# Dragoon Squads Chained to a Tank's Fate

> Chaining 16 Dragoons onto an enemy Siege Tank turret's subunit pointer ties the whole squad to the tank. Destroying the left tank deletes all 16 Dragoons at once, while Mind Controlling the right tank flips all 16 to Blue to focus-fire their own boss.

![Demo video](result/video.mp4)

## What the video shows
Two mirrored Red fortresses sit side by side. Each surrounds one Torrasque boss with 16 Red Dragoons in two staggered octagons (8 inner, 8 outer), fronted by a lone Siege Tank. Five Blue Marines and one Dark Archon wait below the center. The bottom HUD shows surviving Dragoons on both sides, flipped Blue count and the right boss's HP.

- **Act 1 (destroy the left tank)**: five Marines focus-fire the left tank. The instant it dies, all 16 chained Dragoons vanish with no corpses or blasts, leaving the left Torrasque alone while the off-screen terminator Pylon survives.
- **Act 2 (Mind Control the right tank)**: the Dark Archon casts Mind Control on the right tank. All 16 chained Dragoons flip Blue together, and the inner and outer rings focus-fire the right Torrasque boss down while the off-screen terminator Pylon stays Red.
- `[J]` **Auto Demo** / `[L]` **Reset**: replays Act 1 and Act 2 automatically, or safely unlinks the chains and rebuilds both fortresses.

## Concepts
```
 ① Chain link (one forward Sub Unit chain + each Dragoon detached from the active list)
    [Tank body] ──▶ [Turret] ──▶ [Dragoon 1] ──▶ … ──▶ [Dragoon 16] ──▶ [End Pylon (0x10 off)]
                                      ▲                     ▲
    Off-screen uncompleted Overlords ─┘  (tick orders & weapons) ─┘

 ② Left tank dies ── death cleanup walks Sub Unit recursively → all 16 Dragoons deleted, stops at Pylon
 ③ Right Mind Control ── owner transfer walks Sub Unit recursively → all 16 flip Blue, stops at Pylon
```

### ① The subunit chain — tank turret through 16 Dragoons to a terminator Pylon
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md) · [Unit linked lists and free pool](../../concepts/unit-lists.md)

A Siege Tank spawns its hull (`5`) and turret (`6`) as separate units linked by [Sub Unit](ref:cunit-70). When a parent dies or changes owner, the engine follows [Sub Unit](ref:cunit-70) recursively through units whose subunit bit (`0x10`) is set in [Units.dat - Advanced Flags](ref:eud-664080).
- Spawning Dragoons (`66`) with `0x10` temporarily set keeps them out of the spatial finder and click selection so recursive deletion leaves no ghost entries behind.
- Next, each Dragoon is unlinked from the active list ([Previous Unit](ref:cunit-00), [Next Unit](ref:cunit-04)). Native subunits never sit on the active list, so detaching avoids link collisions during recursive removal.
- Finally, [Sub Unit](ref:cunit-70) is chained once as `turret → Dragoon 1 → … → Dragoon 16 → endPylon`, and `0x10` is armed on Dragoon (`66`). The end Pylon (`156`) has `0x10` clear and [Sub Unit](ref:cunit-70) set to `0`, stopping traversal cleanly.

```eps
// Link turret -> 16 Dragoons -> terminator Pylon through Sub Unit (tech.eps)
for (var j = 0; j < n; j++) {
    if (!detachFromActiveList(chain[j])) return 0;
    if (!bindTicker(tickers[j], chain[j])) return 0;
}
dwwrite(turret + 0x70, chain[0]);
for (var k = 0; k < n - 1; k++) dwwrite(chain[k] + 0x70, chain[k + 1]);
dwwrite(chain[n - 1] + 0x70, endPylon);
dwwrite(endPylon + 0x70, 0);
```

### ② Recursive deletion and ownership flip — two stock traversal paths
- When the left tank dies, death cleanup follows [Sub Unit](ref:cunit-70) from the turret and deletes all 16 Dragoons carrying bit `0x10`.
- When [Use Ability (Mind Control)](ref:dat-orders-182) lands on the right tank, ownership transfer walks the same chain recursively, flipping each Dragoon's [Player ID](ref:cunit-4c) and sprite team color to Blue.
- Because [Main Order Timer](ref:cunit-54) was cleared to `0`, the flipped inner and outer Dragoons acquire the boss right away and open fire (raising [Ground Weapon Cooldown](ref:cunit-55)). Both traversals stop before the non-subunit end Pylon.

### ③ Keeping detached Dragoons fighting — off-screen uncompleted tickers
Units detached from the active list no longer tick their own orders or weapons. The stage places 16 invulnerable Overlords off-screen, clears the completed bit (`0x01`) in [Status Flags](ref:cunit-dc), gives them [Nothing 2 (Normal)](ref:dat-orders-23), and points each ticker's [Sub Unit](ref:cunit-70) at one Dragoon.
- An uncompleted parent ticks its subunit's orders and weapons every frame without snapping the subunit onto the parent's coordinates. Placing allied Map Revealers next to the tickers passes P1 visibility to every Dragoon as well.
- Every tick `syncTickers()` forwards any [Order Signal](ref:cunit-4f) from each ticker to its Dragoon and zeroes the ticker's [Sub Unit](ref:cunit-70) as soon as its Dragoon is removed.

```eps
// Bind an uncompleted Overlord so its Dragoon runs orders & weapons each frame (tech.eps)
function bindTicker(ticker, subUnit) {
    if (!isAliveUnit(ticker) || !isAliveUnit(subUnit)) return 0;
    dwwrite(ticker + 0xDC, dwread(ticker + 0xDC) & (~FLAG_COMPLETED));
    bwrite(ticker + 0x4D, 23);     // Nothing 2 (Normal)
    bwrite(ticker + 0xA6, 23);
    bwrite(ticker + 0x4F, 0);
    dwwrite(ticker + 0x70, subUnit);
    return 1;
}
```

## Caveats
- **Always unlink chains and restore active-list links before removing units.** Call `unlinkFortressChain()` to detach tickers and reattach surviving Dragoons, then `restoreSubunitFlags()` to clear `0x10` before clearing the stage.
- **Terminate every chain with a unit that lacks bit `0x10`.** A cyclic subunit chain causes infinite recursion during death cleanup or ownership transfer.
- **In interactive play, destroy the left tank before Mind Controlling the right tank.** The completion HUD reports `Left 0/16 Alive` based on that left-then-right sequence.
- **Keep key triggers and chain writes in synced code.** The demo's `[J]` and `[L]` keys travel through a command packet using unused bits of [Player Alliances](ref:game-e544) so every client runs the same setup. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
