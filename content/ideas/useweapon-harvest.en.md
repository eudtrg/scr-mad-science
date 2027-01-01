# SCVs That Fire Missiles and EMP While Mining

> While an SCV mines, it fires the hidden weapon Fusion Cutter (Harvest) every 9 to 11 frames. Change only the projectile fields of that weapon, and every mining stroke launches two Anti-Matter Missiles in a V, or bursts an EMP on the mined mineral that strips the shields of the Protoss standing next to it. No trigger creates the projectiles, and the workers keep bringing their minerals home.

![Demo video](result/video.mp4)

## What the video shows
The first line at the bottom shows the mode, the projectiles fired in this scene, the minerals mined and the total enemy shields.

- `[J]`: 4 SCVs mine 4 mineral fields and 2 Probes mine 2. Every stroke, an SCV fires two Anti-Matter Missiles split ±67.5° and a Probe fires two Yamato Gun shots split ±45°. Meanwhile the mineral count at the top rises by 8 at a time.
- `[K]`: the SCVs' weapon 14 becomes an EMP. A Dragoon, two Archons and a Dragoon stand right above the minerals, and every stroke bursts an EMP on that mineral, dropping 860 shields to 0. The SCVs take no damage and keep bringing minerals home.
- `[L]`: restarts the current scene with the stock weapons. The SCVs only throw their usual welding sparks and the enemy shields stay at 860. Press it again to go back to the changed weapons. Workers you select and send to another mineral fire the same projectiles.

## Concepts
```
 ① Mining animation 15 ── while mining, SCV iscript 84 runs useweapon 14 every 9-11 frames
        │                 (Probes: useweapon 63 in iscript 156) · no range, cooldown or target checks
        ▼
 ② Projectile birth    ── 20 px in front of the worker · worker's facing · target is the mined mineral
        │                 one bullet when Graphics is not 0, one more in the same tick with Damage Factor 2
        ├─▶ ③ V-split pair [J] ── Launch Spin splits the two bullets to + and −
        │                         Behavior 9: straight out to Maximum Range + 20 px
        └─▶ ④ EMP [K]          ── Effect 8: shields and energy around the spot where the bullet ends drop to 0
                                  area size = Splash Inner Radius of weapon 33 · only the firing SCV is left out
```

### ① The mining animation fires a weapon — useweapon in animation 15
→ Concept card: [Images and iscript](../../concepts/iscript.md)

A worker on [Harvesting Minerals](ref:dat-orders-87) runs animation 15. That animation has fired a weapon since the stock game.
- [Terran SCV](ref:dat-units-7) graphics ([SCV](ref:dat-images-247), iscript 84) repeat `playfram 34` → `useweapon 14` → `wait 1` → `playfram 17` → `waitrand 8 10`.
- [Protoss Probe](ref:dat-units-64) graphics ([Probe](ref:dat-images-137), iscript 156) repeat `useweapon 63` → `wait 1` → `waitrand 8 10`, firing [Particle Beam (Harvest)](ref:dat-weapons-63) at the same pace.
- `useweapon` does not look at range, cooldown or target flags. It creates a bullet when [Weapons.dat - Graphics](ref:eud-656ca8) is not 0, and one more in the same tick when [Weapons.dat - Damage Factor](ref:eud-6564e0) is `2`.
- Stock weapon 14, [Fusion Cutter (Harvest)](ref:dat-weapons-14), fires [Fusion Cutter Hit](ref:dat-flingy-141) with [Weapons.dat - Behavior](ref:eud-656670) `5` (appear on attacker), and its [Weapons.dat - Effect](ref:eud-6566f8) and damage are 0. The welding sparks on the mineral are this bullet.

### ② Projectile birth — 20 px in front of the worker, aimed at the mineral
→ Concept card: [Current order](../../concepts/current-order.md)

- Once the worker has turned toward the mineral, Harvesting Minerals sets [Order Target X](ref:cunit-58) and [Order Target Y](ref:cunit-5a) to the point 20 px in front of it along its facing. That is the edge of the mineral where the cutter touches.
- A `useweapon` bullet is born at that point with the worker's [Current Direction 1](ref:cunit-21). Its target is the [Order Target Unit](ref:cunit-5c), the mined mineral, and its target position is the center of that mineral.
- So Behavior `0` (fly, do not follow) flies only a short way to the mineral's center and ends right there. To show a missile in flight, use `9` (go to max range). `9` fixes the end point [Weapons.dat - Maximum Range](ref:eud-657470) + 20 px ahead and does not follow the target.

### ③ V-split pair — Damage Factor 2 and Launch Spin
→ Concept card: [flingy](../../concepts/flingy.md)

- When [Weapons.dat - Launch Spin](ref:eud-657888) is not 0, consecutive bullets from the same unit get +spin and −spin added to their direction in turn. With Damage Factor `2`, one `useweapon` makes two bullets, so every stroke is one V.
- A full turn is 256 directions, so `48` is ±67.5° and `32` is ±45°. Each bullet starts in its direction and travels to its end point with the flingy's acceleration and speed.
- In `[J]` the SCVs use [Anti-Matter Missile](ref:dat-flingy-154) and the Probes use [Yamato Gun](ref:dat-flingy-158). Both get range `48` (a 68 px flight), with Spin `48` and `32`.
- Effect stays at the stock `0`. When the bullet ends, the hit handling does nothing and only the explosion graphic remains.

```eps
function patchHarvestWeapon(w, flingy, behavior, range, hits, spin) {
    restoreHarvestWeapon(w);                // start from the stock row saved at boot
    dwwrite(0x656CA8 + w * 4, flingy);      // Graphics: the projectile
    bwrite(0x656670 + w, behavior);         // Behavior: 9 = straight to Maximum Range + 20 px
    dwwrite(0x657470 + w * 4, range);       // Maximum Range: Behavior 9 uses it for the end point
    bwrite(0x6564E0 + w, hits);             // Damage Factor: 2 = a second bullet in the same tick
    bwrite(0x657888 + w, spin);             // Launch Spin: the pair splits to +spin and -spin
}
// [J] patchHarvestWeapon(14, 154, 9, 48, 2, 48) · patchHarvestWeapon(63, 158, 9, 48, 2, 32)
```

### ④ EMP — Effect 8, sized by weapon 33's field
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

`[K]` moves just three projectile fields of the stock [EMP Shockwave](ref:dat-weapons-33) onto weapon 14: Graphics = [EMP Missile](ref:dat-flingy-151), Behavior `0`, Effect `8`. Damage 0, Damage Factor 1 and Launch Spin 0 stay as in stock weapon 14.
- When the EMP Missile reaches the mineral's center and ends, it attaches the EMP explosion graphic and calls the bullet hit handling. That handling sees Effect `8` and writes 0 to the [Shield Points](ref:cunit-60) and [Energy](ref:cunit-a2) of every unit in a square centered on the bullet.
- It does not touch hit points. Hallucinations ([Status Flags](ref:cunit-dc) `0x40000000`) are removed and units in stasis are skipped. Only the SCV that fired and its [Sub Unit](ref:cunit-70) are left out; the owner is not checked.
- The half side of the square comes from weapon 33's [Weapons.dat - Splash Inner Radius](ref:eud-656888), not from the firing weapon. Stock is `64`, so it covers 64 px each way, horizontally and vertically, from the mineral's center. The demo puts the Protoss 40 px above the mineral centers.
- An Archon has 350 shields and 10 hit points, yet the EMP alone never kills it. Shields refill at the stock rate, so they stay near 0 only while the SCVs keep mining next to them.

```eps
function patchHarvestEmp(w) {
    restoreHarvestWeapon(w);                // start from the stock row saved at boot
    dwwrite(0x656CA8 + w * 4, 151);         // Graphics: EMP Missile
    bwrite(0x656670 + w, 0);                // Behavior 0: fly to the mineral's center and end there
    bwrite(0x6566F8 + w, 8);                // Effect 8: shields and energy around that spot drop to 0
}
```

### Saving and restoring the stock rows
- At boot, the rows of weapons 14, 63 and 33 are saved with all 24 fields. Both patches restore the saved row first and then write, so the range and Spin from `[J]` never leak into `[K]`.
- `[L]` rewrites only the fields that differ from the saved values. Every 4 frames the demo reads the three rows again and checks that everything but the patched fields matches the saved values, and that weapon 33's row is unchanged.

## Caveats
- **The weapon table is shared by the whole map.** Changing weapon 14 makes every player's SCVs fire the same projectile while mining. Drone graphics have no `useweapon` in animation 15, so this does not work for Drones.
- **The EMP does not spare allies.** Your own Probes, Zealots and Shield Batteries within 64 px of the mined mineral's center, horizontally and vertically, lose their shields and energy too. SCVs and the Command Center have neither, so nothing changes for them.
- **To resize the EMP, change weapon 33's field.** Weapon 14's splash fields are never read. Changing weapon 33 also enlarges the Science Vessel's EMP and every bullet that uses Effect 8.
- **Bullets in flight end with the new Effect.** The hit handling reads the weapon's Effect at the moment the bullet ends. Switch to the EMP patch while a missile is still flying, and that missile ends as an EMP too.
- **The worker's facing decides where Behavior 9 ends.** An SCV mining from below fires upward, one mining from the side fires sideways. A large Maximum Range carries the bullets past the neighboring minerals.
- **A splash Effect with damage hits the next worker.** Splash (Radial) leaves out only the firing SCV, so other workers on the same mineral line get hurt. Keep the stock damage 0, or use Effect `0` or `8`.
- **When the bullet slots are full, that stroke fires nothing.** On a map with many workers, Damage Factor 2 also pushes other units' attack projectiles into the same limit.
