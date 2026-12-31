# A Geyser Turned Into an Invincible Parasite Ward

> Clearing one target-flag byte lets Parasite hit an enemy Extractor; once demolished, the same unit slot reverts to an invulnerable neutral geyser while keeping Parasite vision alive. Rebuilding and finishing a new gas building clears the infection.

![Demo video](result/video.mp4)

## What the video shows
Two mirrored enemy Zerg gas bases hold an Extractor each, faced by a friendly Queen and four Wraiths on each side. The bottom HUD tracks how many Zerglings are visible on the left versus right (`L / R`) and the right ward's current stage.

- `[J]` **Full run (default)**: only the right Queen casts Parasite on its Extractor before both Wraith squads destroy the Extractors and retreat. The left base falls into fog (`0/8` Zerglings seen), while the right invulnerable geyser keeps Parasite alive and reveals all `8/8` passing Zerglings. Enemy Medics fail to cast Restoration on the geyser; only when an enemy Drone rebuilds and finishes a new Extractor does Parasite clear, with fog closing 1 tick later.
- `[K]` **Empty geyser contrast**: both Queens cast Parasite simultaneously—left onto a completed Extractor, right onto an empty invulnerable geyser. The Extractor is infected while the empty geyser refuses the spell.
- `[L]` **Reset**: restores and re-enables the single target-flag byte and rebuilds the current scene.

## Concepts
```
 ① Clear 1 target-flag byte (Weapons.dat - Target Flags [Parasite]: 0x13 → 0x03)
    Lifts only non-building bit (0x10) · invincibility check stays → completed Extractor can be infected
         │
         ▼ Extractor destroyed
 ② Same unit slot reverts to neutral, invulnerable Vespene Geyser (188)
    Parasite Flags stays lit → keeps 9-tile sight · untargetable · refuses Restoration
         │
         ▼ Enemy rebuilds Extractor (4-tile sight while constructing)
 ③ Completion tick → completion handler clears Parasite Flags = 0 → fog closes on next fog tick
```

### ① One Parasite target-flag byte — allows buildings while blocking invincibles
→ Concept card: [Shared vision, fog and detection](../../concepts/vision-fog.md) · [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

In stock data, [Parasite](ref:dat-weapons-56)'s entry in [Weapons.dat - Target Flags](ref:eud-657998) (`0x657A08`) sets the non-building bit (`0x10`), rejecting every building.
- Writing `0x03` (Ground and Air, bit `0x10` clear) lets [Use Ability (Parasite)](ref:dat-orders-120) land on a completed Zerg Extractor (`149`).
- Invincible targets are rejected by a separate check, so casting directly onto an empty Vespene Geyser (`188`) is still refused in Scene `[K]`.

```eps
// Clear only the non-building bit (0x10) from Parasite's target flags (tech.eps)
const PARASITE_TARGETS = 0x657A08; // Weapons.dat - Target Flags [56 Parasite]
const ALLOW_BUILDINGS  = 0x03;     // ground + air, non-building bit cleared

function enableGeyserWard() {
    backupOriginals();
    bwrite(PARASITE_TARGETS, ALLOW_BUILDINGS);
}
```

### ② Same unit slot survives demolition — the geyser keeps Parasite
→ Concept card: [Temporary unit type swap](../../concepts/type-swap.md)

A gas building and its Vespene Geyser share **one unit slot** instead of destroying and recreating separate units.
- Destroying the infected Extractor switches [Unit Type](ref:cunit-64) back to Vespene Geyser (`188`), sets [Player ID](ref:cunit-4c) to neutral (`11`), and turns on invincibility (`0x04000000`) in [Status Flags](ref:cunit-dc)—without clearing [Parasite Flags](ref:cunit-121).
- Because the geyser cannot be attacked and rejects Medic [Use Ability (Restoration)](ref:dat-orders-180), its 9-tile vision (up from the Extractor's 7 tiles) stays open to the caster even after all friendly units leave.

### ③ Cleared on rebuild completion — sight narrows during build, fog returns next tick
When an enemy Drone starts rebuilding an Extractor on the geyser, sight shrinks from `9` tiles to `4` while constructing, yet [Parasite Flags](ref:cunit-121) remains set.
- On the exact tick the rebuilt Extractor **finishes**, the completion handler zeroes [Parasite Flags](ref:cunit-121).
- Terrain fog closes on the next fog recalculation pass; the demo snaps [Fog of War Update Counter](ref:eud-51ce98) to `1` right after completion so fog returns 1 tick later.

## Caveats
- **Clearing that 1 byte opens Parasite to every non-invincible building.** AI-controlled Queens still skip already-infected targets inside [Use Ability (Parasite)](ref:dat-orders-120); call `restoreAll()` when you want stock building rejection back.
- **Sight radius depends on gas building type and state.** The demo's Zerg Extractor (`149`) has sight `7`, an empty geyser `9`, a constructing building `4`, and a Terran Refinery (`110`) `8`.
- **Fast rebuild and 8-tick fog repaints belong only to the demo stage.** The mechanism needs only the 1-byte flag edit with zero running triggers, while `stage.eps` trims Extractor HP to `64`, [Units.dat - Build Time](ref:eud-660428) to `76` ticks and fog repaints to every 8 ticks for clip pacing.
- **Write the target-flag byte in synced code.** Only the demo's `[J]`, `[K]` and `[L]` hotkeys poll [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
