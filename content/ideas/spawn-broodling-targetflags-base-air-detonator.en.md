# Spawn Broodlings That Detonate Buildings and Air Capitals

> Changing two bytes of Spawn Broodlings' target flags to accept air and ground targets lets Queens one-shot main buildings, air capital ships, Reavers, Archons and Bunkers while spawning Broodlings. Because the impact handler has no type filter, unlocking target selection is all it takes.

![Demo video](result/video.mp4)

## What the video shows
Seven Zerg Queens with 200 energy wait on the left of a desert arena, facing seven enemy targets on the right: a Command Center, Battlecruiser, Carrier with 8 Interceptors, Nexus, Reaver, Archon and a Bunker holding 4 Marines. The bottom HUD shows the active mode, targets killed (`Kills`) and cumulative Broodlings spawned (`Broodlings`).

- `[K]` **Stock mode (`0x00B2`)**: the first Queen tries to cast Spawn Broodlings on the Command Center and is rejected by the target check.
- `[J]` **Unlocked (`0x0003`)**: after the 2-byte write, the seven Queens cast once each—seven casts total—destroying the Command Center, airborne Battlecruiser and Carrier, Nexus (750 HP + 750 Shield), Archon, Reaver and Bunker in one shot each while spawning 14 Broodlings cumulatively.
- **Bunker breach**: destroying the Bunker spills its 4 Marines straight into the Broodling swarm. `[L]` resets the stage.

## Concepts
```
 Queen casts (Order 121: Use Ability (Spawn Broodling))
     │
     ▼
 ① Target validation ── rejects invincible units (0x04000000) first -> reads Weapons.dat - Target Flags
     │                  stock 0x00B2 : Ground + Non-Building + Non-Robotic + (Organic or Mechanical)
     │                  patch 0x0003 : Air (0x01) + Ground (0x02) — lifts building, robotic, air & Archon blocks
     ▼
 ② Effect 7 handler  ── checks live caster and target only; no building, air or robotic exclusion
     │
     ▼
 ③ Spawn & kill      ── for non-hallucinations, attempts 2 Broodling spawns near target then kills target
```

### ① Two-byte target flags — lifts five stock restrictions at once
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

[Use Ability (Spawn Broodling)](ref:dat-orders-121) checks [Weapons.dat - Target Flags](ref:eud-657998) of [Spawn Broodlings](ref:dat-weapons-57) when validating a target. Stock `0x00B2` combines Ground (`0x02`), Non-Building (`0x10`), Non-Robotic (`0x20`) and Organic-or-Mechanical (`0x80`).
- Under stock rules, non-robotic ground mechanical units such as Siege Tanks already qualify, while structures like [Terran Command Center](ref:dat-units-106), [Protoss Nexus](ref:dat-units-154) and [Terran Bunker](ref:dat-units-125), air units like Battlecruisers and Carriers, robotic [Protoss Reaver](ref:dat-units-83)s and pure psionic [Protoss Archon](ref:dat-units-68)s are all blocked.
- Writing `0x0003` (Air `0x01` | Ground `0x02`) to those two bytes (`0x657A0A`) removes the building, air, robotic and Archon restrictions in one write.

```eps
const WEAPON_TARGET_FLAGS_BROODLING = 0x657A0A; // 0x657998 + 57 * 2 (2B)
const STOCK_TARGET_FLAGS            = 0x00B2;   // Ground | NonBldg | NonRobotic | OrgOrMech
const ALL_TARGET_FLAGS              = 0x0003;   // Air | Ground

function enableAllTargetBroodlings() {
    wwrite(WEAPON_TARGET_FLAGS_BROODLING, ALL_TARGET_FLAGS);
}

function restoreBroodlingTargetFlags() {
    wwrite(WEAPON_TARGET_FLAGS_BROODLING, STOCK_TARGET_FLAGS);
}
```

### ② Effect 7 impact — spawns Broodlings and kills without type checks
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

When a [Zerg Queen](ref:dat-units-45)'s shot lands, [Weapons.dat - Effect](ref:eud-6566f8) `7` verifies only that the caster and target are valid and jumps straight into the Broodling routine without filtering buildings, flyers or robotics.
- For non-hallucination targets, the handler attempts two [Zerg Broodling](ref:dat-units-40) spawns near the target's coordinates (first candidate offset −2 px on X/Y, next +4 px). Even beneath airborne capital ships or demolished structures, open ground lets both spawns succeed; all 14 attempts succeed in the demo.
- After the spawn loop, the target is killed outright regardless of remaining HP or shields. Destroying a Bunker ejects its loaded Marines just like any normal destruction.

```eps
// The technique changes only those 2 target-flag bytes; everything else is read-only tracking
function isAllTargetEnabled() {
    if (wread(WEAPON_TARGET_FLAGS_BROODLING) == ALL_TARGET_FLAGS) return 1;
    return 0;
}
```

## Caveats
- **Invincible units and bare terrain remain off-limits.** Target validation rejects the invincibility bit (`0x04000000`) in [Status Flags](ref:cunit-dc) before reading target flags, and ground-tile targeting (`0x40`) stays clear.
- **Hallucinations or blocked ground can yield fewer Broodlings.** Hallucination targets skip the spawn loop altogether, and any regular spawn attempt whose placement or unit creation fails is skipped while the target still dies.
- **Each cast hits one target.** The showcase uses seven Queens casting once each (seven casts total), and the HUD's `Broodlings` readout tracks cumulative spawned count (`14`) rather than current living Broodlings (`8` at the end).
- **The weapon table is shared by every Queen on the map.** Restore `0x00B2` with `restoreBroodlingTargetFlags()` right away if only specific players or moments should allow expanded targets.
- **Multiplayer-safe with synced input.** The demo's `[J]`, `[K]` and `[L]` toggles pass through spare [Player Alliances](ref:game-e544) command bits so every client switches on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
