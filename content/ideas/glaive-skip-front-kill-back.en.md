# A Glave Wurm That Skips Front Targets and Kills Last

> Gives a bouncing shot the Spore Colony projectile graphic (which ignores bounce animations) and switches its effect to Yamato Gun. Intermediate bounces deal zero damage while the final target takes the full undivided hit.

![Demo video](result/video.mp4)

## What the video shows
Two mirrored snow halves each place two 400 HP Ultralisks within `96`-pixel bounce range in front of Medics (`100` HP, `0` energy for the comparison). Both weapons use `120` base damage. The bottom HUD compares the front and second Ultralisks' HP and live Medic counts side by side.

- **Left (`Normal bounce`)**: a regular Mutalisk (weapon `48`, base damage raised to `120` while keeping stock graphics `165` and effect `1`) fires. The first Ultralisk takes `119` damage (after `1` armor), the second takes `1/3`, and the Medic behind them takes `1/9`, so all three Medics survive.
- **Right (`Skip bounce`)**: Kukulza Mutalisk (weapon `49`) fires 3 shots on the same beats. Every shot passes through both front Ultralisks for `0` damage (`400` HP intact) and slams the final target — each Medic in turn — for a full `119`-damage one-shot.
- **`[L]` Reset**: restores and re-applies the patch and resets both halves.

## Concepts
```
 ① Drop bounce anim (13) ── Weapon 49 Graphics = 166 (Spore Colony shot, Use Full Iscript = 0)
     │                      bounce animation 13 on targets 1 & 2 is dropped -> 0 intermediate damage
     ▼
 ② Keep final Death hit  ── stock bounce Behavior still chains to the next target normally
     │                      only the last target (remainingBounces == 0) runs Death -> damage triggers
     ▼
 ③ Full damage (Eff 15)  ── Weapon 49 Effect = 15 (Yamato Gun: skips 1/3 and 1/9 bounce division)
                            final target takes full 120 base damage minus armor
```

### ① Suppressing intermediate bounce hits via `Use Full Iscript = 0`
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md) · [Images and iscript](../../concepts/iscript.md)

Bouncing projectiles (Behavior `7`) visit up to three enemies while decrementing [remainingBounces](ref:cbullet-63).
- On the first two targets, the engine requests **bounce animation `13`**; only on the last target (`remainingBounces == 0`) does it request **Death animation**. Stock Glave Wurm (`165`) runs `domissiledmg` in both animations, damaging all three targets.
- Pointing weapon `49`'s [Weapons.dat - Graphics](ref:eud-656ca8) to `166` (Spore Colony projectile) changes this: its stock image sets [Images.dat - Use Full Iscript](ref:eud-66d4d8) to `0`, letting only start and Death animations through while **dropping animation `13`**.
- Because the Spore Colony graphic launches into flight on its own, the bounce chain still hops across targets, skipping damage on the first two and dealing damage only on the final target's Death block.

```eps
const WPN_SKIP      = 49;      // Kukulza Mutalisk weapon
const PICTURE_SPORE = 166;     // Spore Colony shot (Use Full Iscript = 0 -> drops bounce 13)
const EFFECT_YAMATO = 15;      // Yamato Gun effect (divisor 1, skips bounce falloff)
const SHOT_DAMAGE   = 120;

function enableSkip() {
    backupOriginals();
    dwwrite(GRAPHICS + WPN_SKIP * 4, PICTURE_SPORE); // 0x656CA8: graphics = 166
    bwrite(EFFECT + WPN_SKIP, EFFECT_YAMATO);        // 0x6566F8: effect = 15
    wwrite(DAMAGE + WPN_SKIP * 2, SHOT_DAMAGE);      // 0x656EB0: base damage = 120
}
```

### ② Removing the `1/9` falloff with Yamato effect `15`
→ Concept card: [Damage multipliers, armor and upgrades](../../concepts/damage-armor.md)

Normal weapon effect `1` divides damage by `1`, `3`, and `9` across successive bounces. Swapping only graphics `166` would leave the third target taking `1/9` damage.
- Setting [Weapons.dat - Effect](ref:eud-6566f8) to `15` (Yamato Gun) bypasses bounce division and keeps the divisor at `1`.
- The final target takes full `120` base damage minus its [Units.dat - Armor](ref:eud-65fec8) (`1` on Medic → `119`), dropping each 100 HP Medic in a single shot.

### ③ Core three cells vs showcase stage tuning
- **The technique itself writes three cells on weapon `49`** with zero running triggers once applied.
- To keep left and right numbers comparable, `initStage()` also sets regular Mutalisk weapon `48`'s [Weapons.dat - Damage Amount](ref:eud-656eb0) to `120` (stock `9`) and raises Medic [Units.dat - Max HP](ref:eud-662350) to `100` (stock `60`).

## Caveats
- **It hits the last bounce target, not specifically the back row or Medics.** If no next enemy stands within `96` pixels, a lone front-line target is the final target and takes the full hit immediately.
- **Armor and damage multipliers still apply.** Equal `120` base damage does not mean identical net damage: the left side applies `1/3` and `1/9` falloff plus armor, while the right side applies armor on the final target only.
- **Weapon `49` is a global row.** Separating Kukulza (`49`) from regular Mutalisks (`48`) isolates the effect cleanly; call `restoreAll()` to revert.
- **Keep table writes and resets synced.** The demo's `[L]` reset key reads local [Virtual Key Array](ref:eud-596a18) for single-player viewing; in multiplayer, apply and restore weapon rows on the same frame for every player. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
