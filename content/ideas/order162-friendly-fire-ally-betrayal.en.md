# Allied Sentry That Breaks Alliance on One Friendly Shot

> Assigning the Idle (Neutral) order (`162`) to a single Guard-AI-backed allied sentry makes the engine tear up both sides of the alliance table after one stray friendly shot. Both players flip to hostile and eligible garrison units behind the sentry launch a counterattack.

![Demo video](result/video.mp4)

## What the video shows
Two mirrored arenas each hold a blue allied garrison (1 front Goliath sentry plus 2 Siege Tanks, 3 Goliaths and 1 Battlecruiser in the rear) facing a 5-unit red squad (4 Marines and 1 Tank). Left (P3) is a stock ally, while right (P2) has Idle (Neutral) written to its lone front sentry.

- **Act 1 (peaceful standoff)**: both sides start mutually allied with P1 and stand inside weapon range for 3 seconds with zero fighting.
- **Act 2 (one stray shot each)**: one red Marine on each side fires a single bullet at the blue sentry. The left arena stays completely peaceful.
- **Act 3 (right-side mutiny)**: on the next Idle (Neutral) tick, the right side flips P1↔P2 hostile in both directions and its sentry and garrison wipe the red squad. The HUD `awakened` count tracks cumulative combat engagement across the 6 rear units; `[J]` replays and `[L]` resets.

## Concepts
```
 ① Prerequisite ── spawn P2 & P3 as Computer (1) to attach Guard AI → switch to Human (2), set Order 162 on right sentry
     │
     ▼ (one stray red Marine shot hits)
 ② Hit pre-record ── Guard-AI sentry writes the attacker into its empty Auto-Target Unit without checking alliance
     │
     ▼ (next periodic Order Queue Timer pass, normally 9 frames)
 ③ Order 162 fires ── flips owner Player Type to Computer (1) · clears both directions of Player Alliances to 0
     │
     ▼
 ④ Garrison revolt ── walks owner's unit list to order eligible units into combat and aim valid turrets at the attacker
```

### ① Guard-AI pre-recording and the 1-byte Order `162` hook
→ Concept card: [Current order](../../concepts/current-order.md)

Whenever a unit holding [AI Data](ref:cunit-134) (Guard AI) takes damage from another player, the engine records the attacker into an empty [Auto-Target Unit](ref:cunit-7c) slot without checking whether the attacker is hostile.
- The stage spawns both P2 (right) and P3 (left) with [Player Type](ref:player-08) set to `1` (Computer) so both sentries and garrisons receive real Guard AI records identically.
- Both slots are then switched to `2` (Human) so the computer on-hit defense interrupt cannot overwrite the sentry's order before its tick runs, and only the right sentry gets `162` ([Idle (Neutral)](ref:dat-orders-162)) written into [Main Order ID](ref:cunit-4d).

```eps
const ORDER_IDLE_NEUTRAL = 162; // Idle (Neutral)
const ALLIANCE_TABLE     = 0x58D634;
const PLAYER_TYPE_BASE   = 0x57EEE8; // Player Type (stride 36)

function armNeutralSentry(sentry) {
    if (!isAliveUnit(sentry)) return 0;
    bwrite(sentry + 0x4D, ORDER_IDLE_NEUTRAL); // 1-byte order write
    return 1;
}
```

### ② Two-way alliance break and owner-list counterattack
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md)

Once the stray shot fills [Auto-Target Unit](ref:cunit-7c), the next pass where [Order Queue Timer](ref:cunit-85) reaches `0` (normally a 9-frame cycle) executes the [Idle (Neutral)](ref:dat-orders-162) handler.
- Without checking whether the owner is Neutral (P12), the handler flips the owner's (P2) [Player Type](ref:player-08) to `1` (Computer) and writes `0` (Enemy) into both directions of [Player Alliances](ref:game-e544) between P2 and P1.
- It then orders the sentry to retaliate and walks the owner's unit list, skipping dying units, cleanup entries, subunits and itself while sending eligible units into combat and pointing valid [Sub Unit](ref:cunit-70) turrets directly at the attacker.

```eps
// Track combat activity across the 6 rear units via hull + Sub Unit cooldowns, targets and orders
function unitEngaged(u) {
    if (!alive(u)) return 0;
    if (bread(u + 0x55) > 0 || bread(u + 0x56) > 0) return 1;
    if (bread(u + 0x4D) == 10 || dwread(u + 0x5C) != 0) return 1;
    var sub = dwread(u + 0x70);
    if (sub != 0 && (bread(sub + 0x55) > 0 || dwread(sub + 0x5C) != 0
        || bread(sub + 0x4D) == 10 || bread(sub + 0x4D) == 136)) return 1;
    return 0;
}
```

## Caveats
- **Writing Order `162` to a plain allied unit is not enough on its own.** The sentry must carry [AI Data](ref:cunit-134) from a computer spawn so hits record into [Auto-Target Unit](ref:cunit-7c), and the slot needs [Player Type](ref:player-08) `2` while waiting so computer retaliation does not overwrite [Idle (Neutral)](ref:dat-orders-162).
- **The alliance breaks on the next periodic Idle (Neutral) pass, not always on the hit frame.** Because consumption runs when [Order Queue Timer](ref:cunit-85) hits `0` (typically every 9 frames), a short delay can separate the hit and the revolt.
- **The list walk skips dying entries, subunits and self, and issues type-dependent orders.** Turreted units aim their turrets directly at the attacker, while other eligible units take standard combat orders.
- **Triggering the revolt flips the owner's [Player Type](ref:player-08) to Computer (`1`).** Resetting a round must restore both alliances and slot types, as `stage.eps` does.
- **Hotkeys (`[J]`, `[L]`) sync through alliance packets.** Local [Virtual Key Array](ref:eud-596a18) reads travel in unused slots of [Player Alliances](ref:game-e544) (`0x0E`) so every client runs on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
