# Parasited Overlords That Expose Their Own Lurkers

> With zero friendly detectors on the map, casting Parasite on an enemy Overlord makes it reveal its own burrowed Lurkers to the caster's army. The betrayal comes straight from stock detection rules without editing a single byte of game data.

![Demo video](result/video.mp4)

## What the video shows
A symmetric ice arena has zero friendly detectors, with only Map Revealers keeping the ground lit. Both sides pit 1 red P2 Overlord and 5 burrowed Lurkers against 10 blue P1 Marines on Hold Position. The bottom HUD shows surviving Marines and Lurkers in both lanes. It also counts revealed Lurkers on the right.

- **Left control lane**: the un-parasited enemy Overlord hovers above 5 hidden Lurkers that impale the Marines uncontested. The Marines fire zero shots while their numbers drop.
- **Right test lane**: a blue Queen casts Parasite solely onto the enemy Overlord overhead, never touching the Lurkers. Within 31 frames of impact, all 5 burrowed Lurkers flip to detected and the 10 Marines open fire and wipe them out.
- `[L]` **Reset**: clears both lanes and spawns the symmetric standoff again.

## Concepts
```
 Periodic detection pass on a burrowed/cloaked unit (Cloak Detection Timer countdown)
        │
        ▼ Scans valid detectors within 352 px & detector sight radius (no friend/foe split)
   Finds [Enemy Overlord] (same owner as the burrowed Lurkers)
        │
        ├─ Passes owner vision, valid detector state and range checks
        ▼
   ORs the Overlord's Parasite Flags bit ──▶ into each Lurker's Visibility Status
        │
        ▼
   Lurkers count as detected by the Parasite caster (P1) ─▶ Marines lock on and fire
```

### ① Detector scans copy Parasite flags — even onto same-side cloaked units
→ Concept card: [Shared vision, fog and detection](../../concepts/vision-fog.md)

Every cloaked or burrowed ([Idle (Burrowed)](ref:dat-orders-117)) unit periodically scans nearby detectors to rebuild its [Visibility Status](ref:cunit-e4). The engine does not filter out detectors belonging to the same player: any valid detector that passes its owner's vision check, active detector state check and range limit (352 px spatial scan and the detector's sight radius, 288 px for a stock Overlord) is applied.
- Whenever a qualifying detector carries Parasite, the engine bitwise-ORs its [Parasite Flags](ref:cunit-121) into the scanned unit's [Visibility Status](ref:cunit-e4).
- When P1 casts Parasite on an enemy Overlord with [Use Ability (Parasite)](ref:dat-orders-120), each burrowed Lurker beneath it adds the Overlord’s P1 Parasite bit to its own detection mask on each scan.
- Not a single byte of game rules, DAT tables or unit state is altered; the entire effect runs under stock engine logic.

```eps
// The demo writes zero game-rule bytes and only reads stock fields for telemetry
function isDetectedByPlayerBit(u, playerBit) {
    if (!isAlive(u)) return 0;
    if ((dwread(u + 0xE4) & playerBit) != 0) return 1; // Visibility Status
    return 0;
}

function hasParasiteFromPlayerBit(u, playerBit) {
    if (!isAlive(u)) return 0;
    if ((bread(u + 0x121) & playerBit) != 0) return 1; // Parasite Flags
    return 0;
}
```

### ② Refresh cadence and arena setup — the 31-frame detection cycle
→ Concept card: [Current order](../../concepts/current-order.md)

A cloaked or burrowed unit runs its detection pass whenever [Cloak Detection Timer](ref:cunit-91) reaches `0`, then reloads it to `30`.
- Scans normally run every 31 frames. The time to reveal each Lurker depends on how much time remains on its own timer when Parasite hits.
- Every 300 frames the engine redistributes timers across `0..29` in active-list order, which can stretch the wait before the first reveal if a redistribution falls right after Parasite lands.
- The arena uses [Map Revealer](ref:dat-units-101) units for plain map vision (Map Revealers are not detectors), places Marines on [Hold Position (Normal)](ref:dat-orders-107) and spawns Lurkers with the burrowed bit set in [Status Flags](ref:cunit-dc).

## Caveats
- **Only cloaked allies inside the detector's valid sight and range are exposed.** Units outside the detector's sight radius (288 px for a stock Overlord, capped at 352 px spatial scan) or under a disabled or blinded detector stay hidden.
- **The caster still needs vision over the tile to shoot.** The demo lights the field with Map Revealers; in normal play Parasite itself grants shared vision from the infected Overlord over that same radius.
- **Zero bytes of gameplay state are patched.** The demo's EUD code only polls stats for the HUD and reads `[L]` from [Virtual Key Array](ref:eud-596a18); the mechanic works in any unmodified custom map.
- **Each Lurker checks the Overlord on its next scan.** Parasite sets P1’s bit on the Overlord. The Lurker picks up that bit only if the Overlord still meets the detection conditions when the scan runs.
