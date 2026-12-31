# Medics That Set Off a Blast When Healing

> Swapping the Medic shadow's iscript to the Infested Terran's causes a healing start to fire an area blast at the patient's position. Pairing enemy splash with a mechanical-only target filter spares Marines while clearing surrounding enemies.

![Demo video](result/video.mp4)

## What the video shows
Six stock Medics and six Marines hold the left arena, while six nova Medics and six Marines stand in the same formation on the right. The bottom HUD tracks surviving team members and the combined kill count of living Medics on each side.

- **Wave 1 (40 Zerglings per side)**: identical packs surround both squads. The stock team on the left is overrun, while on the right every fresh heal launches a blast that wipes out the surrounding Zerglings.
- **Waves 2 and 3 (Hydralisks and mixed assault)**: 24 Hydralisks (set to 70 HP) followed by 40 Zerglings and 20 Hydralisks swarm the right squad, and healing blasts cut down each wave in turn.
- `[K]` launches the assault immediately without waiting, and `[L]` resets both arenas after a 14-frame pause so blasts already in flight finish first.

## Concepts
```
 Medic starts healing ── engine sends the heal animation to the Medic and all overlays (including shadow)
     │
     ▼
 ① Shadow hijack ── set Medic Shadow Use Full Iscript=1, Iscript ID=6 (Infested Terran)
     │              the heal animation slot runs Infested Terran's ground-attack command
     ▼
 ② Blast at patient ── Medic Ground Weapon = Plague (Behavior 4): spawns projectile at order target (patient)
     │                 detonates shortly after for 300 armor-ignoring damage (radii 48 / 64 / 80)
     ▼
 ③ Mechanical filter ── Effect 3 (spare owner) + Target Flags mechanical-only (0x0004)
                        non-mechanical Marines and Medics are skipped; mechanical-flagged foes take the hit
```

### ① Replacing the shadow iscript — turns healing into weapon fire
→ Concept card: [Images and iscript](../../concepts/iscript.md)

When a Medic begins healing, the engine plays the heal animation on her body and on [Medic Shadow](ref:dat-images-945). Setting [Images.dat - Use Full Iscript](ref:eud-66d4d8) to `1` and [Images.dat - Iscript ID](ref:eud-66ec48) from stock `275` to the Infested Terran's `6` makes that animation slot run `attackwith 1` and fire her ground weapon.
- The Medic body continues healing normally; once the patient reaches full health, [Order Signal](ref:cunit-4f) clears and the next heal triggers another blast.
- No per-frame firing trigger is needed—patching the tables once before creating the Medics drives every blast.

```eps
const SHADOW = 945;  // Medic Shadow
const MEDIC  = 34;   // Terran Medic
const PLAGUE = 60;   // Behavior 4 (spawns at target point)

function enable() {
    bwrite(0x66D4D8 + SHADOW, 1);         // Use Full Iscript = 1
    dwwrite(0x66EC48 + SHADOW * 4, 6);    // Iscript ID = 6 (Infested Terran)
    bwrite(0x6636B8 + MEDIC, PLAGUE);     // Medic Ground Weapon = Plague
    bwrite(0x6566F8 + PLAGUE, 3);         // Effect = 3 (Enemy Splash)
    bwrite(0x657258 + PLAGUE, 4);         // Damage Type = 4 (Ignore Armor)
    wwrite(0x657998 + PLAGUE * 2, wread(0x657998 + PLAGUE * 2) | 0x0004);
    wwrite(0x656888 + PLAGUE * 2, 48);    // Inner / Middle / Outer radii
    wwrite(0x6570C8 + PLAGUE * 2, 64);
    wwrite(0x657780 + PLAGUE * 2, 80);
}
```

### ② Patient-centered detonation — Behavior 4 and armor-ignoring splash
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

[Plague](ref:dat-weapons-60) is assigned as [Terran Medic](ref:dat-units-34)'s [Units.dat - Ground Weapon](ref:eud-6636b8). Because its [Weapons.dat - Behavior](ref:eud-656670) is `4`, the projectile spawns directly at the caster's order target coordinates—the patient's spot—and detonates shortly afterward.
- Keeping stock `300` base damage, [Weapons.dat - Effect](ref:eud-6566f8) is set to `3` and [Weapons.dat - Damage Type](ref:eud-657258) to `4` (ignore armor).
- [Weapons.dat - Splash Inner Radius](ref:eud-656888), [Weapons.dat - Splash Middle Radius](ref:eud-6570c8) and [Weapons.dat - Splash Outer Radius](ref:eud-657780) are set to `48`, `64` and `80`, dealing 75 damage even at the outer rim—matching the 70 HP Hydralisks on stage.

### ③ Mechanical-only filter and friendly-fire rules
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

Splash Effect `3` skips other units owned by the same player, but it still tests the weapon's primary target—here, the patient—for damage. Adding the mechanical-only bit (`0x0004`) to [Weapons.dat - Target Flags](ref:eud-657998) excludes non-mechanical Marines and Medics from the blast.
- Because stock Zerglings and Hydralisks are not mechanical, the stage adds the Mechanical bit (`0x40000000`) to their [Units.dat - Advanced Flags](ref:eud-664080) so the nova damages them.
- The HUD kill counter sums [Kill Count](ref:cunit-8f) across living Medics; Marines never take nova damage, though enemy attacks can still wound or kill them.

```eps
function hurts(uid) {
    // Add Mechanical bit (0x40000000) to a chosen enemy unit type
    dwwrite(0x664080 + uid * 4, dwread(0x664080 + uid * 4) | 0x40000000);
}
```

## Caveats
- **SCVs are both organic and mechanical, so the blast hits them.** [Terran SCV](ref:dat-units-7) carries both flags, allowing Medics to heal it while letting the mechanical-only blast pass. Any organic unit granted the Mechanical flag via `hurts()` shares this behavior and also becomes repairable by SCVs.
- **Allied mechanical units owned by another player are not spared by Effect `3`.** Effect `3` automatically skips only non-primary units that share the shooter's owner.
- **A Medic keeps the shadow script active at creation time.** Medics spawned before `enable()` stay normal, and `disable()` restores stock shadows only for Medics created afterwards.
- **Do not share the map with Defilers.** Rewriting [Plague](ref:dat-weapons-60) globally changes Defiler casts as well.
- **In multiplayer every player must apply the table changes on the same frame.** The demo's `[K]` and `[L]` keys read [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
