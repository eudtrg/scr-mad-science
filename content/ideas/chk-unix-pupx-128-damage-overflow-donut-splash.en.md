# 128-Upgrade Overflow Donut Splash and 64-Up Clones

> Uses only standard map CHK `UNIx` and `PUPx` chunks to set weapon base and bonus damage to 65,535 at upgrade level 128. Once 32-bit fixed-point math sets the sign bit, direct hits clamp to 0.5 HP while unsigned splash division turns the outer ring back into massive lethal damage.

![Demo video](result/video.mp4)

## What the video shows
Three arenas on red desert ground show how damage changes with upgrade level. Every damage value, upgrade level and hallucination flag comes from standard CHK sections (`UNIx`, `PUPx`, `UPRP`) and unit properties. The bottom HUD shows the center target's HP and ring kills.

- **`[H]` Tank 127 vs 128 (Siege Tank)**: on the left, a 127-upgrade Siege Tank wipes both the 40 HP Marine and all 16 surrounding Zerglings in one shell. On the right, the 128-upgrade Siege Tank vaporizes all 16 Zerglings while the direct-hit Marine loses only `0.5` HP (`39.5/40`), then survives a second 16-Zergling wave at `39.0/40`.
- **`[J]` Reaver 8 Ultras (Reaver Scarab)**: on the left, a 127-upgrade Reaver clears the Marine and all 8 surrounding 400 HP Ultralisks. On the right, the 128-upgrade Reaver's wider splash (`20/40/60`) kills all 8 Ultralisks in one shot while the center Marine lives at `39.5/40`.
- **`[K]` 64-up Hallucination (64-up inversion)**: both sides fire 64-upgrade Siege Tanks. On the left, a real 125 HP Goliath dies in one hit; on the right, the hallucinated Goliath's 2× damage multiplier flips the sign bit so it survives at `124.5/125` while its 16-Zergling ring explodes. `[L]` resets the current scene.

## Concepts
```
 ① 32-bit fixed-point damage ── u16 base (65535) + u16 bonus (65535) * upgrade -> * 256 (<< 8)
     │                          127-up: 0x7FFF8000 (positive) -> direct & splash all lethal
     │                          128-up: 0x80FF7F00 (bit 31 set = signed 32-bit negative)
     ▼
 ② Direct (/1) vs Splash     ── direct (/1): signed check < 0x80 -> clamped to 0.5 HP minimum
     │                          middle (/2) & outer (/4): unsigned right shift -> huge positive damage
     ▼
 ③ 64-up Hallucination flip  ── 64-up damage 0x40FFBF00 (positive) -> one-shots real Goliath
                                Hallucination 2x -> 0x81FF7E00 (negative) -> survives for 0.5 HP
```

### ① 32-bit fixed-point arithmetic and the 128-upgrade sign flip
→ Concept card: [Damage multipliers, armor and upgrades](../../concepts/damage-armor.md) · [CHK chunks and map load order](../../concepts/chk-chunks.md)

The engine reads two unsigned 16-bit weapon fields ([Weapons.dat - Damage Amount](ref:eud-656eb0) and [Weapons.dat - Upgrade Bonus](ref:eud-657678)) plus the player's upgrade level ([SC Upgrades Researched (0-45)](ref:game-e1c0)), computes the sum in 32-bit arithmetic, and shifts left by `8` (`× 256`) for internal HP units.
- Map `UNIx` sets both base and bonus damage of Arclite Shock Cannon (`27`, splash `10/25/40`) and Scarab (`82`, splash `20/40/60`) to `65,535`, while `PUPx` starts both weapon upgrades at level `127` for P3 and `128` for P1. P4 starts with only Terran Vehicle Weapons at level `64`.
- At `127` upgrades, `(65,535 × 128) × 256 = 0x7FFF8000`, near the maximum positive signed 32-bit integer, so direct hits and splash deal massive lethal damage.
- At `128` upgrades, `(65,535 × 129) × 256 = 0x80FF7F00`, setting bit 31 so signed comparisons treat it as negative.

### ② Unsigned splash division vs the `0.5` HP direct-hit floor
The engine divides damage by splash tier before checking the minimum. The splash values below are intermediate amounts, before armor and unit size modifiers.
- **Middle (`/2`) and outer (`/4`) splash**: in [Weapons.dat - Splash Middle Radius](ref:eud-6570c8) and [Weapons.dat - Splash Outer Radius](ref:eud-657780), an **unsigned right shift** of `0x80FF7F00` by one or two bits yields positive values of `0x407FBF80` (`4,227,007.5` HP) and `0x203FDFC0` (`2,113,503.75` HP), respectively. Small Zerglings have 0 armor and take 50% explosive damage from the Tank. Large Ultralisks have 1 armor and take 100% normal damage from the Scarab after armor. One shot kills all 16 Zerglings or all 8 Ultralisks.
- **Direct hit (`/1`) and inner radius ([Weapons.dat - Splash Inner Radius](ref:eud-656888))**: as a signed 32-bit integer, the undivided `0x80FF7F00` is negative. The condition `damage < 0x80` is true, so the engine raises damage to the minimum of `0x80` (`0.5` HP). The center Marine has 0 armor. Two Tank hits reduce its raw HP from `10,240` to `10,112` to `9,984` (`40 → 39.5 → 39.0` HP).

```eps
// tech.eps: read-only verification of CHK UNIx/PUPx values and 1/256 internal HP (zero combat writes)
function getWeaponBaseDmg(wid)  { return wread(WPN_DMG_BASE + wid * 2); }
function getWeaponBonusDmg(wid) { return wread(WPN_BON_BASE + wid * 2); }
function getUpgradeLevel(playerIdx, upgId) {
    return bread(UPG_LV_BASE + playerIdx * 46 + upgId);
}
// Half-HP direct hit loss: (MARINE_MAX_HP256 - hp256) >> 7  (0x80 = 0.5 HP per hit)
```

### ③ The 64-upgrade hallucination inversion
- At `64` upgrades, internal damage is `(65,535 × 65) × 256 = 0x40FFBF00` (positive), killing the real 125 HP Goliath on the left in one shell.
- On the right, the hallucinated Goliath ([Status Flags](ref:cunit-dc) `0x40000000`) doubles incoming damage to `0x81FF7E00`, flipping bit 31 negative. The direct hit clamps to `0.5` HP (`124.5/125`) while the surrounding Zerglings die in the donut splash.

## Caveats
- **Direct hits deal `0.5` HP damage rather than zero.** The UI can round `39.5` up to `40`, yet internal HP drops by `0x80` each hit and repeated shells will eventually kill the center target.
- **Donut radii differ between Siege Tank and Reaver.** Shock Cannon (`27`) uses `10/25/40` pixels and Scarab (`82`) uses `20/40/60`; targets standing inside the inner radius share the `0.5` HP clamp while only middle and outer rings explode.
- **The sign flips when the damage sum reaches `8,388,608` before scaling by 256.** For the flip to occur at level `128`, `base + bonus × level` must be below that threshold at `127` and reach or exceed it at `128`. With both fields set to `65,535`, the sum rises from `8,388,480` to `8,454,015`.
- **The damage rules live purely in standard CHK chunks.** The demo's `[H]`/`[J]`/`[K]`/`[L]` scene switches read local [Virtual Key Array](ref:eud-596a18) for single-player browsing, while the `UNIx`/`PUPx`/`UPRP` combat math applies identically to every player without runtime writes. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
