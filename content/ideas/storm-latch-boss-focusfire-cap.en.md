# A Boss That Takes One Hit per Volley from Twelve Dragoons

> Psionic Storm's overlap-damage cap is tied to weapon ID 84, not to the storm cloud itself. Rebuilding weapon 84 into a homing Dragoon shot limits twelve Dragoons to one hit per mark window against a single boss while letting all twelve kill scattered Zerglings at once.

![Demo video](result/video.mp4)

## What the video shows
Both arenas place twelve Dragoons at equal range around a 400 HP Ultralisk boss (0 armor, no regeneration). On the left, Fenix Dragoons fire weapon 67 cloned across all 24 columns from weapon 84; on the right, Dragoons fire weapon 84 itself, leaving only the weapon ID different. The bottom HUD displays boss HP and, after `[K]`, Zergling kills.

- **Boss volley contrast**: every 32 ticks, both squads launch twelve 40-damage shots together. The left boss drops from 400 to 0 on the first volley, while the right boss loses only 40 HP per beat despite all twelve shots landing.
- `[K]` **Twelve scattered Zerglings**: twelve Zerglings unburrow in each arena, one per Dragoon. Because each victim holds its own storm mark, both sides eliminate all twelve Zerglings in one volley. `[L]` resets the stage.

## Concepts
```
 Rebuild weapon 84 (Psi Storm) as a Dragoon shot (Behavior 1 · Graphics 159 · Effect 3 · radii 1/1/1)
     │
     ▼ Twelve Dragoons hit together -> enters splash handler (shared by Effects 2, 3, 5)
 ① Check weapon ID 84 ── inspects victim's Storm Timer
     ├─ 0 (first hit in window) : sets mark and applies 40 damage
     └─ > 0 (already marked)    : skips damage completely
     │
     ▼ Mark clears automatically whenever the victim's own Cycle Counter hits 8
 ② Scattered targets  ── every Zergling has its own Storm Timer, so all 12 take full damage at once
```

### ① Weapon ID 84's private cap — rebuilding Storm into a homing shot
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

The shared splash path (Effects `2`, `3`, `5`, plus Effect `24`'s secondary callback) checks whether the weapon ID is `84` ([Psi Storm](ref:dat-weapons-84)) before dealing damage. For weapon `84`, it reads the target's [Storm Timer](ref:cunit-11b): if non-zero it skips damage, otherwise it sets the mark and applies the hit.
- Because the check keys off weapon number `84` rather than the storm sprite, `enableFocusCap()` writes 13 core table entries: pointing [Protoss Dragoon](ref:dat-units-66)'s [Units.dat - Ground Weapon](ref:eud-6636b8) and [Units.dat - Air Weapon](ref:eud-6616e0) to `84`, and setting [Weapons.dat - Graphics](ref:eud-656ca8) (`159`), [Weapons.dat - Behavior](ref:eud-656670) (`1`, homing), [Weapons.dat - Effect](ref:eud-6566f8) (`3`, spare-owner splash), [Weapons.dat - Splash Inner Radius](ref:eud-656888), [Weapons.dat - Splash Middle Radius](ref:eud-6570c8) and [Weapons.dat - Splash Outer Radius](ref:eud-657780) (`1 / 1 / 1`), and [Weapons.dat - Damage Amount](ref:eud-656eb0) (`40`).
- On the left, [Fenix (Dragoon)](ref:dat-units-78) uses [Phase Disruptor (Fenix-Dragoon)](ref:dat-weapons-67) with all 24 columns copied byte-for-byte from weapon `84`, isolating weapon ID `67` vs `84`.

```eps
// tech.eps: 13 core writes (bind Dragoon to weapon 84 and rebuild row 84 as a homing shot)
const CELL_VALUE = [
    84, 84,   // Dragoon Ground / Air Weapon = 84
    159,      // Graphics = 159 (Dragoon bolt)
    3, 192,   // Target Flags = Air + Ground, Max Range = 192
    3, 1, 3,  // Damage Type = Normal, Behavior = 1 (homing), Effect = 3 (enemy splash)
    1, 1, 1,  // Splash Inner / Middle / Outer = 1 / 1 / 1
    40, 30    // Damage = 40, Cooldown = 30
];
```

### ② Per-unit 8-tick mark cycle and volley pacing
→ Concept card: [Status timers and disable checks](../../concepts/status-timers.md)

A target's [Storm Timer](ref:cunit-11b) does not expire after a fixed 8 frames from impact; instead it decrements whenever that unit's own [Cycle Counter](ref:cunit-122) reaches `8`.
- Shots landing inside the same mark window damage a target at most once, whereas staggered shots straddling the target's wipe tick can deal multiple hits in one salvo.
- To keep every volley cleanly inside one window, the stage aligns its `32`-tick beat (`4 × 8`) to the tick where the [Zerg Ultralisk](ref:dat-units-39) boss's [Cycle Counter](ref:cunit-122) equals `1`, zeroing [Order Queue Timer](ref:cunit-85) and [Ground Weapon Cooldown](ref:cunit-55) across all 24 Dragoons on each beat.

```eps
// stage.eps: lock the 32-tick (4x8) volley beat to boss Cycle Counter == 1
if (base == 0 && sTick >= FIRST && bread(boss[1] + 0x122) == 1) base = sTick;
if (base != 0 && (sTick - base) % 32 == 0) {
    for (var n = 0; n < 24; n++) {
        bwrite(goon[n] + 0x85, 0);   // Order Queue Timer = 0
        bwrite(goon[n] + 0x55, 0);   // Ground Weapon Cooldown = 0
    }
}
```

## Caveats
- **Unsynchronized volleys can still land multiple hits.** Because the mark clears on the victim's own 8-tick counter rather than a fixed post-hit cooldown, shots arriving on opposite sides of that boundary both register.
- **Splash radii `1 / 1 / 1` remain a small area hit.** The splash test checks each enemy's collision box against the impact spot, so stacked or tightly touching enemies can share a blast.
- **Effect `3` is not the only path to the rule.** Effects `2` (stock Storm), `3`, `5` and Effect `24`'s secondary callback all hit the same check; Effect `3` is picked here to spare units owned by the shooter.
- **Keep High Templars off the map.** Overwriting weapon `84` globally rewrites Psionic Storm for every caster.
- **In multiplayer every player runs this on the same frame.** The 13 table writes happen once at boot, while volley timing and `[K]`/`[L]` ([Virtual Key Array](ref:eud-596a18)) run per frame; replace local keys with synced commands for multiplayer. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
