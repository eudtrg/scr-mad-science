# Power Grid Blackout Triggered by One Remote Fuse Pylon

> Severing 8 bytes once between the head of the global pylon list (the last-built fuse Pylon) and the older Pylons behind it isolates the tail. When that lone remote fuse Pylon breaks, the list head becomes null and all 8 cannons beside 4 intact Pylons go dark at once.

![Demo video](result/video.mp4)

## What the video shows
Across a 2-tile chasm on the left island sits one fragile fuse Pylon (`P6`) chewed by 4 red Zerglings. On the right deck sit 5 upper Photon Cannons directly above 4 invulnerable old Pylons (`P1–P4`), and 3 lower Photon Cannons beside a waiting Probe. The bottom HUD displays powered/unpowered cannon counts (Act 1's `Cannons Firing` label counts powered cannons).

- **Act 1 (8 cannons powered)**: while Zerglings chew the fuse Pylon, all 8 upper and lower cannons stay powered and wipe out incoming red Zealots from the east.
- **Act 2 (fuse destroyed → 8 cannons dark)**: the instant the left-island fuse Pylon explodes, all 8 cannons lose power despite 4 intact fortress Pylons right beside them, and red attackers walk straight in.
- **Act 3 (only bottom 3 repowered)**: the Probe warps a new Pylon (`P7`) on the lower deck, restoring power only to the 3 lower cannons in its radius while the 5 upper cannons beside the 4 old Pylons stay dark and get destroyed. `[J]` replays and `[L]` resets.

## Concepts
```
 Pylon provider list ── every newly initialized Pylon prepends onto the global list head
   Initial setup:   head ─▶ [Fuse P6] ⇄ [P4] ⇄ [P3] ⇄ [P2] ⇄ [P1]
                                │
 ① 8-byte sever (one-time)      ▼ P6->next (+0xFC) = 0 · P4->prev (+0xF8) = 0
                    head ─▶ [Fuse P6]      [P4] ⇄ [P3] ⇄ [P2] ⇄ [P1]  (detached chain)
                                │
 ② Fuse destroyed (with other power refreshes held off beforehand)
                                ▼ head = P6->next (NULL) → power refresh → all 8 cannons dark!
 ③ New Pylon P7 built
                                ▼ head ─▶ [P7] → only the 3 bottom cannons in P7's field revive
```

### ① Doubly linked pylon list and the one-time 8-byte sever
→ Concept card: [Unit linked lists and free pool](../../concepts/unit-lists.md)

[Protoss Pylon](ref:dat-units-156) units form a global doubly linked provider list using [Rally - Rally Coordinates](ref:cunit-f8) (`+0xF8`, previous provider) and [Rally - Rally Unit](ref:cunit-fc) (`+0xFC`, next provider). Because each newly initialized Pylon prepends to the head, building `P1–P4` first and the remote fuse Pylon `P6` last guarantees the exact head order `P6 ⇄ P4 ⇄ P3 ⇄ P2 ⇄ P1`.
- After initial power propagation finishes, `severFuseHead(P6, P4)` writes `0` to `P6+0xFC` and `P4+0xF8` — 8 bytes once. Clearing `P4`'s back-pointer as well avoids dangling links if old Pylons are later removed.
- No per-frame loop touches the grid again.

```eps
// Confirm fuse is list head (prev == 0) linked to nextPylon, then sever 8 bytes once
function severFuseHead(fusePylon, nextPylon) {
    if (!isFuseHead(fusePylon, nextPylon)) return 0;
    dwwrite(fusePylon + 0xFC, 0);   // fuse->next = 0
    dwwrite(nextPylon + 0xF8, 0);   // next->prev = 0
    return 1;
}
```

### ② Fuse explosion and partial restore — standard refreshes never relink the tail
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

When the fuse Pylon (`P6`) dies, the engine unlinks the head, sets the global head pointer to `P6->next` (`0`), and runs a power refresh.
- Because standard power refresh walks from the global head pointer, an empty head leaves `P1–P4` skipped even though they survive, setting the unpowered bit ([Status Flags](ref:cunit-dc) `0x00000400`) on all 8 [Protoss Photon Cannon](ref:dat-units-162)s.
- In Act 3, the Probe warps a new Pylon (`P7`) via [Build (Probe)](ref:dat-orders-31) (temporarily shortening [Units.dat - Build Time](ref:eud-660428) to `14` and restoring it on completion). `P7` starts a fresh provider list, reviving only the 3 lower cannons in its field while the 5 upper cannons 160 px north stay dark.

```eps
// Power state check: Status Flags bit 0x400 (Unpowered) must be clear
function isPowered(u) {
    if (!isAliveUnit(u)) return 0;
    if ((dwread(u + 0xDC) & FLAG_UNPOWERED) != 0) return 0;
    return 1;
}
```

## Caveats
- **Avoid triggering other power refreshes between severing and fuse death.** Events such as `CreateUnit` raise the engine's power-refresh flag and will black out the detached fortress before the fuse breaks, which is why the demo pre-spawns all Act 1 attackers before severing.
- **Blackout persists until a new provider covers those buildings or a relink pass runs.** Standard power refreshes do not reattach detached Pylons, though separate provider-relink routines exist in the engine.
- **Never use a Pylon as an off-screen defeat-prevention anchor.** Any Pylon built after the fuse takes over the list head, so the demo uses a Nexus for P1's anchor.
- **Restore [Units.dat - Build Time](ref:eud-660428) right after the new Pylon finishes.** That DAT column is shared by every player.
- **Hotkeys (`[J]`, `[L]`) sync through alliance packets.** Local [Virtual Key Array](ref:eud-596a18) input travels via unused [Player Alliances](ref:game-e544) slots (`0x0E`) so every client stays in sync. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
