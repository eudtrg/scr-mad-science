# Trigger That Forces Enemies to Cease Fire via Index 12

> The stock `SetAllianceStatus` trigger action never checks whether a single-player target index is below `12`, so index `12` overflows into the next player's row of the 12-byte alliance matrix. Setting target `12` to Ally from P1 overwrites P2's stance toward P1 and makes enemy squads stop shooting.

![Demo video](result/video.mp4)

## What the video shows
Two mirrored 5v5 Dragoon wedges (Ground Weapons level 3) face off across a black divider. Both comparison alliance triggers in `base.scx` belong only to the red side (P3 left, P1 right), while the blue side (P4, P2) owns zero base-map alliance triggers.

- **Act 1 (opening firefight)**: both arenas open in mutual hostility and focus-fire the enemy vanguard Dragoon.
- `[J]` **Fire CHK `TRIG` Action 57 (auto-fires at ~3.3 s)**: on the left (normal P3 → P4 Ally), Red stops firing immediately and Blue wipes them out. On the right (OOB P1 → target `12` Ally), P1's trigger overwrites P2's alliance row; Blue finishes the dying red vanguard it already targeted, then drops weapons before the remaining four red Dragoons and gets swept.
- **Second wave**: 2 fresh reinforcement Dragoons per losing side confirm the overwritten row holds, taking fire with zero retaliation.
- `[L]` **Reset**: restores mutual hostility across all four players and restarts the 5v5 fight.

## Concepts
```
 Player Alliances (12×12 byte matrix, 12 bytes per player row)
   Row 0 (P1): [0][0]  [0][1]  …  [0][11]
   Row 1 (P2): [1][0]  [1][1]  …  [1][11]
                 ▲
                 │  P1 (row 0) executes SetAllianceStatus(target = 12, Ally)
                 │  offset = 0 × 12 + 12 = 1 × 12 + 0  ──▶  overwrites P2 → P1!
     ┌───────────┴───────────┐
     ▼                       ▼
 ① P1 → P2 stays Enemy (0)   ② P2 → P1 flips to Ally (1) without any P2 trigger
     │                       │
     ▼                       ▼
 ③ P1 keeps firing           ④ After its current target dies, P2 treats P1 as Ally and stops firing
```

### ① Overflowing the 12-column row in `SetAllianceStatus`
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md)

[Player Alliances](ref:game-e544) is a 12×12 byte matrix. When CHK `TRIG` Action `57` (`SetAllianceStatus`) receives a single-player target index, it checks only `< 27` and omits `< 12`, writing the status byte (`0` Enemy, `1` Ally, `2` Allied Victory) straight to `row × 12 + target`.
- On the left control (P3, row `2`), normal target `3` (P4) writes `alliance[2][3] = 1`, so red P3 stops seeing blue P4 as hostile.
- On the right experiment (P1, row `0`), out-of-bounds target `12` (`0x0C`) computes `0 × 12 + 12`, which lands on `alliance[1][0]` (P2 → P1). P1's own view of P2 (`alliance[0][1]`) stays Enemy while P2's view of P1 flips to Ally.

```eps
// tech.eps only observes and resets alliances; the two raw CHK TRIG Action 57
// entries in base.scx execute the actual alliance flip.
const ALLIANCE_TABLE = 0x58D634; // Player Alliances (12x12)

function getAlliance(cp, target) {
    return bread(ALLIANCE_TABLE + cp * 12 + target);
}
function getP1OobSlot12() {
    return bread(ALLIANCE_TABLE + 12); // alliance[0][12] == alliance[1][0]
}
```

### ② Asymmetric target cleanup — instant halt left, post-vanguard halt right
→ Concept card: [Current order](../../concepts/current-order.md)

After writing an alliance byte, Action `57` clears [Order Target Unit](ref:cunit-5c) on units owned by the trigger's executing player (`CP`) so they drop newly allied targets at once.
- On the left (P3 → P4), P3 is the executing player, so P3 Dragoons clear targets immediately and cease fire right away.
- On the right (P1, target `12`), the executing player is P1, so cleanup scans P1 rather than P2. P2 Dragoons finish the wounded red vanguard already locked in their order target, then read the overwritten [Player Alliances](ref:game-e544) on target switch and cease fire against the rest of Red's squad.
- Fresh second-wave reinforcements spawn with no prior target and never fire a shot. The demo samples Dragoons with [Ground Weapon Cooldown](ref:cunit-55) `>= 28` (stock cooldown `30`) starting 3 ticks after firing on the left, 4 ticks after vanguard death on the right, and 2 ticks after reinforcement spawn.

```eps
// Shot counter: scans the active list for Dragoons in a rect with cooldown >= 28
function countFreshShotsInRect(owner, uid, xMin, xMax, yMin, yMax) {
    var shots = 0;
    var u = dwread(FIRST_UNIT);
    var guard = 0;
    while (u != 0 && guard < 1700) {
        if (wread(u + 0x64) == uid && bread(u + 0x4C) == owner && isAlive(u)) {
            var ux = wread(u + 0x28); var uy = wread(u + 0x2A);
            if (ux >= xMin && ux <= xMax && uy >= yMin && uy <= yMax
                && bread(u + 0x55) >= 28) shots += 1;
        }
        u = dwread(u + 0x04); guard += 1;
    }
    return shots;
}
```

## Caveats
- **Indices `12–26` reach into the next two rows only.** Because `SetAllianceStatus` rejects `27` and above, row `p` can reach row `p+1` (`12–23`) and the first three entries of row `p+2` (`24–26`).
- **Immediate target clearing runs only on the executing player's own units.** An enemy already locked onto an existing target keeps firing at that target until it dies or drops target.
- **The overwritten entry lasts until another alliance update, not forever.** Running a normal `SetAllianceStatus` for that player restores hostility cleanly, as `[L]` reset demonstrates.
- **Computer slots (`OWNR=5`) can flip back hostile through AI retaliation.** The demo uses `OWNR=4` (RescueActive) slots to mirror pure human-vs-human alliance behavior without AI retaliation overrides.
- **The alliance flip itself runs from two raw CHK triggers.** `PRT_SetInliningRate(0)` preserves `TRIG` verbatim, while EUD handles reset, local hotkeys (`[J]`, `[L]` via [Virtual Key Array](ref:eud-596a18)), [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0) and [First Unit Pointer](ref:eud-628430) telemetry. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
