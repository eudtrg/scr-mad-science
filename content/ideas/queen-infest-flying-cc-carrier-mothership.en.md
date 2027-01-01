# A Flying Command Center Infested Into Protoss Ships

> Queen infestation checks HP and unit type without testing whether the Command Center is grounded. Patching the infestation target and construction graphic lets a Queen turn a flying Command Center into a Carrier, Dark Archon or Arbiter.

![Demo video](result/video.mp4)

## What the video shows
Two Space Platform islands face each other across a canyon. A P1 Zerg Queen and a burning P2 Terran Command Center (`430 / 1500 HP`) hover over the left island. Each hotkey starts a new round with a fresh Queen and Command Center to show a different morph. The bottom HUD shows the selected morph and the Command Center's HP before infestation. Afterward, it shows shields, energy, Interceptor counts, kills or the number of troops recalled, depending on the round.

- `[H]` **Carrier (`72`)**: after infesting the airborne Command Center and loading 8 Interceptors 12 frames later, up to 8 Interceptors launch across the canyon to strike 6 Marines and a Bunker.
- `[J]` **Dark Archon (`63`)**: infesting a fresh airborne Command Center and topping up energy lets it cast Mind Control to hijack the enemy Battlecruiser across the canyon.
- `[K]` **Arbiter (`71`)**: infesting a fresh airborne Command Center and topping up energy lets it cast Recall to warp all 2 Siege Tanks and 4 Zealots (`6/6`) across the gap.
- `[L]` **Stock Infest (`130`)**: restores the original infestation target and construction graphic to show a vanilla Infested Command Center.

## Concepts
```
 Queen infest check ── Completed bit (0x01) + Unit Type == 106 + HP < 50% (never checks Grounded)
        │
        ▼ 6-byte DAT patch
 ① Units.dat - Infestation Unit (2B)         ── 130 → 72 (Carrier) / 63 (Dark Archon) / 71 (Arbiter)
 ② Units.dat - Construction Animation (4B)   ── 0 → 999 (skips infestation construction overlay)
        │
        ▼ Infestation completes (changes Unit Type, owner, HP/shields while staying airborne)
 ③ Zero 16B building union (+0xC0..+0xCF = 0) ── clears residual tech(44)/upg(61) to prevent hangar crash
        │
        ▼ Round readiness (Carrier: 8 Interceptors at +12 frames / Dark Archon & Arbiter: 200 energy)
```

### ① Infesting a flying Command Center with a 6-byte DAT patch
→ Concept card: [Temporary unit type swap](../../concepts/type-swap.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

The Queen's infestation eligibility check tests only the completed bit (`0x01` in [Status Flags](ref:cunit-dc)), [Unit Type](ref:cunit-64) `106` (Command Center) and integer HP below 50%, ignoring the grounded bit (`0x02`). A burning Command Center (`430 / 1500 HP`) lifted off via order 72 ([Lift Off (Building)](ref:dat-orders-72)) and order 74 ([Is Lifting Off](ref:dat-orders-74)) therefore enters order 15 ([Building Is Being Infested](ref:dat-orders-15)) in midair.
- Changing [Units.dat - Infestation Unit](ref:eud-664980) (2 bytes) from stock `130` to `72` (Carrier), `63` (Dark Archon) or `71` (Arbiter) makes the completion routine directly rewrite [Unit Type](ref:cunit-64), ownership, HP and shields to that Protoss class.
- Setting that target's [Units.dat - Construction Animation](ref:eud-6610b0) (4 bytes) from `0` (Scourge graphic) to `999` suppresses the infestation construction overlay while keeping the unit airborne with its new class abilities.

```eps
function setInfestMorph(targetUid) {
    saveStock();
    restoreStock();
    if (targetUid == UID_INFESTED_CC) return 1;
    wwrite(UNITS_INFEST_CC, targetUid);                         // 0x664980 (2B)
    dwwrite(UNITS_CONSTRUCT_BASE + targetUid * 4, 999);         // 0x6610B0 + uid*4 (4B)
    return 1;
}
```

### ② Clearing the building union and preparing hangar or energy
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md)

Buildings initialize their union bytes (`+0xC0..+0xCF`) with no-tech (`44`) and no-upgrade (`61`), which overlap a Carrier's [Carrier/Reaver - In Hangar Count](ref:cunit-c8) and [Carrier/Reaver - Out Hangar Count](ref:cunit-c9).
- Without cleanup, the morphed Carrier sees `44 + 61 = 105` Interceptors already aboard, blocking new launches and crashing on death. Calling `clearInfestedHangarUnion()` once on completion zeroes all 16 union bytes cleanly.
- Infestation alone does not grant Interceptors or spell energy. The demo refills [Energy](ref:cunit-a2) to `200` via `ModifyUnitEnergy(100)` for Dark Archon order 182 ([Use Ability (Mind Control)](ref:dat-orders-182)) and Arbiter order 137 ([Use Ability (Recall)](ref:dat-orders-137)), and calls `ModifyUnitHangarCount(8)` `12` frames after Carrier morph to load 8 Interceptors.

```eps
// Zero building union bytes (+0xC0..+0xCF) right after CC morphs into a non-building unit
function clearInfestedHangarUnion(u) {
    if (u == 0) return 0;
    dwwrite(u + 0xC0, 0);
    dwwrite(u + 0xC4, 0);
    dwwrite(u + 0xC8, 0);
    dwwrite(u + 0xCC, 0);
    return 1;
}
```

## Caveats
- **One Command Center cannot be re-infested through all three classes in sequence.** Once [Unit Type](ref:cunit-64) leaves `106`, the Queen rejects it as a target, so each hotkey rebuilds the round with a fresh Queen and Command Center.
- **Always zero the 16-byte union right after infesting into a non-building.** Leaving building values `44` and `61` in the hangar counters on a Carrier or Reaver blocks ammo and crashes on destruction.
- **Infestation result and construction graphic are global DAT rows.** They apply to every player's Command Center infestation and unit type; call `restoreStock()` to revert all 6 bytes.
- **Run DAT updates and round switches in synced code.** The demo's `[H]`, `[J]`, `[K]` and `[L]` hotkeys read local [Virtual Key Array](ref:eud-596a18) input and sync commands through unused P7/P8/P9 [Player Alliances](ref:game-e544) bits. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
