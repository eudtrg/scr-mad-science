# Enemy AI Rushing From Afar at Four Acid Spores

> Distant enemy computer squads stay completely still while a unit carries up to three Acid Spores, yet rush across the screen the moment a fourth spore lands. Even an unarmed Science Vessel draws Hydralisks and Mutalisks from 14–17 tiles away as long as it follows an enemy unit.

![Demo video](result/video.mp4)

## What the video shows
Top (3-spore control, P2) and bottom (4-spore test, P3) lanes have identical layouts. On the left of each lane, a blue Science Vessel runs a stock [Follow](ref:dat-orders-49) order on a red Drone while a yellow Devourer fires Acid Spores at the Vessel. About 14–17 tiles (456–538 px) to the right waits a computer squad of 5 Hydralisks and 6 Mutalisks (11 units).

- `[J]` **Run**: both Vessels take 3 Acid Spores in step and hold for about 2 seconds; neither squad moves at 3 spores. The bottom Devourer then lands a 4th spore, and all 5 Hydralisks and 6 Mutalisks in the bottom lane charge across to shoot down the bottom Vessel while the top squad stays put.
- `[L]` **Reset**: rebuilds both lanes and resets all spore counts from scratch.
- During the 3-spore hold, the bottom HUD shows top movement (>4 px) beside bottom charges (>120 px left); after the 4th spore it tracks the bottom charge count (`Charged N/11`).

## Concepts
```
 Normal main-order periodic tick (Order Queue Timer hits 0, normally every 9 frames)
     │
     ▼
 ① Spore threshold check ── 3 or fewer skips · 4 or more enters wide alert broadcast
     │
     ▼
 ② Target-owner check ── Vessel's Order Target Unit belongs to hostile computer (P2/P3)
     │
     ▼
 ③ Two-box search ── ±640 px (20 tiles, ground+air) · ±1,280 px (40 tiles, air only)
     │
     ▼
 ④ Computer squad launch ── units with AI Data, hostile, empty Auto-Target and valid weapon charge
```

### ① The 4-spore threshold and periodic check — where 3 and 4 diverge
→ Concept card: [Status timers and disable checks](../../concepts/status-timers.md) · [Current order](../../concepts/current-order.md)

During normal main-order processing, when a unit's [Order Queue Timer](ref:cunit-85) reaches `0`, the engine reloads it to `8` (normally every 9 frames) and checks [Acid Spore Count](ref:cunit-126).
- Up to 3 spores produce no broadcast; **4 or more spores** trigger the wide-area alert routine.
- The alert runs purely from stock engine logic without writing spore counts or AI targets. Frames that return early due to disable states or specific attack-cooldown resets skip this periodic pass.

```eps
// tech.eps is strictly read-only, inspecting spore stacks, Follow and targets
function getAcidSporeCount(u) {
    if (!isAliveUnit(u)) return 0;
    return bread(u + 0x126);      // Acid Spore Count
}
function isFollowingTarget(u, target) {
    if (!isAliveUnit(u) || !isAliveUnit(target)) return 0;
    if (bread(u + 0x4D) != ORDER_FOLLOW) return 0;
    if (dwread(u + 0x5C) != target) return 0;
    return 1;
}
```

### ② 20-tile and 40-tile search boxes and receiver filters
Once the 4-spore alert triggers, the engine scans two square regions centered on the spored unit.
- The first scan covers **±640 pixels (20 tiles)** and checks both ground and air computer units.
- The second scan covers **±1,280 pixels (40 tiles)** and adds air computer units only. In the demo, the 5 Hydralisks and 6 Mutalisks sit 14–17 tiles away, all inside the 20-tile box.
- Even inside the box, a unit accepts the alert only if it has [AI Data](ref:cunit-134) (idling in [Script (Computer)](ref:dat-orders-156)), is hostile to the spored unit, has an empty [Auto-Target Unit](ref:cunit-7c), and can attack that unit.

### ③ How an unarmed Vessel triggers the alert — Follow fills Order Target
For the alert to target an enemy computer player's squad, the spored unit's [Order Target Unit](ref:cunit-5c) must point to a unit owned by that computer player.
- The demo issues a stock [Follow](ref:dat-orders-49) order from the unarmed P1 Science Vessel onto a red P2/P3 Drone.
- Because the Drone takes zero damage, no normal under-attack call fires, yet the Vessel's [Order Target Unit](ref:cunit-5c) stays locked on the Drone. Both lanes stay motionless through 3 spores, isolating the 4-spore trigger cleanly.

```eps
// Idle Guard-AI check: computer units with Guard AI hold order 156 when idle
function hasComputerAI(u) {
    if (!isAliveUnit(u)) return 0;
    if (bread(u + 0x4D) == ORDER_COMPUTER_AI) return 1; // Script (Computer)
    return 0;
}
```

## Caveats
- **The alert reaches 20 tiles for ground+air and 40 tiles for air, not the entire map.** Computer units stationed beyond those square radii do not react to a 4th spore.
- **Units that already hold an auto-target ignore the broadcast.** Only computer units with [AI Data](ref:cunit-134), an empty [Auto-Target Unit](ref:cunit-7c) and a weapon able to hit the spored unit respond.
- **Ground and air units use different range caps.** Between 21 and 40 tiles out, only air units rush while ground units hold position.
- **EUD writes in the demo handle staging and telemetry only.** The 4-spore frenzy itself is stock engine behavior; the demo uses EUD only to pace Devourer shots ([Air Weapon Cooldown](ref:cunit-56)), switch P4–P6 [Player Type](ref:player-08) to Human, mark off-screen anchors invulnerable ([Status Flags](ref:cunit-dc)) and render HUD readouts.
- **Hostile [Player Alliances](ref:game-e544) and active Guard AI ([Guard (Normal)](ref:dat-orders-2) → [Script (Computer)](ref:dat-orders-156)) are required.** Human-owned units or computer units without Guard AI do not receive the broadcast. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
