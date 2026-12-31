# Mid-Battle Timeslip Back to Original StarCraft Rules

> Flipping the engine's 1-byte expansion flag mid-match switches requirement evaluation, hero range bonuses and Charon trail branches between Brood War and Original rules. Selected Barracks and Hydralisks lose their Medic and Lurker buttons on the spot while distant heroes stop firing.

![Demo video](result/video.mp4)

## What the video shows
On a Space Platform arena, a Barracks and Hydralisk sit on the left, a near Alan Schezar sits top-left (100–115 px from an enemy Overlord), and across the right chasm sit 3 far Alan Schezars (184 px from enemy Carriers) and 2 Fenix Dragoons (151 px from an enemy Pylon) on Hold Position. The bottom HUD shows the active rule era, long-range shots and Medic/Lurker status.

- `[J]` **Brood War rules**: Medic training on the Barracks and Lurker morph on the Hydralisk stay open and functional. Both far hero groups fire steadily across the chasm.
- `[K]` **Original rules**: without dropping selection, the Medic and Lurker buttons vanish and their commands are rejected. Far Alan Schezars and Fenix Dragoons lose their expansion range bonuses and stop firing, while the near Alan keeps shooting with its missile effect reverting to the non-Charon sprite because Charon Booster is at level 0.
- `[L]` **Reset**: rebuilds the Space Platform arena in Brood War mode.

## Concepts
```
 ① Shared 1-byte flip ── Is Expansion (0x58F440): 1 (Brood War) ↔ 0 (Original)
 ② Local card cache invalidate ── Current Button Set (0x68C14C) = 0xFFFF (live redraw, keeps selection)
     │
     ├─ Requirement 0xFF24 ── enables/blocks Medic training and Lurker morph buttons and orders
     ├─ Hero range branch  ── Alan air 256 px ↔ 160 px · Fenix 192 px ↔ 128 px (Weapons.dat untouched)
     └─ Trail branch       ── Hero Goliath with Charon lvl 0: Charon sprite (505) ↔ base missile sprite
```

### ① The 1-byte expansion flag and `0xFF24` — hiding buttons without dropping selection
→ Concept card: [Requirement table](../../concepts/unit-reqs.md) · [Command card](../../concepts/button-set.md)

[Is Expansion](ref:game-10350) is a shared 1-byte flag distinguishing Brood War (`1`) from Original (`0`). Both [Terran Medic](ref:dat-units-34) training and [Zerg Hydralisk](ref:dat-units-38) to [Zerg Lurker](ref:dat-units-103) morphing include the stock Brood War requirement opcode `0xFF24`.
- In Brood War mode, once an Academy and Lurker Aspect ([BW Technologies Researched (24-43)](ref:game-10050)) are present, both buttons appear and queue or morph normally.
- Clearing [Is Expansion](ref:game-10350) to `0` and writing `0xFFFF` to the local [Current Button Set](ref:eud-68c14c) cache redraws the active command card immediately without losing selection, hiding both buttons and blocking their orders.

```eps
const IS_EXPANSION = 0x58F440; // 1B shared flag: 1 = Brood War, 0 = Original
const CUR_BTNSET   = 0x68C14C; // 2B local command-card cache

function setExpansionEra(isBroodWar) {
    saveExpansionFlag();
    var flag = (isBroodWar != 0) ? 1 : 0;
    bwrite(IS_EXPANSION, flag);
    wwrite(CUR_BTNSET, 0xFFFF); // force live card rebuild while keeping selection
    return flag;
}
```

### ② Hero range changes without editing `Weapons.dat` and the Charon sprite branch
After reading [Weapons.dat - Maximum Range](ref:eud-657470), the engine checks [Is Expansion](ref:game-10350) for specific hero bonuses.
- On [Hold Position (Normal)](ref:dat-orders-107), [Alan Schezar (Goliath)](ref:dat-units-17) air range drops from `256 px` (8 tiles) to `160 px` (5 tiles), and [Fenix (Dragoon)](ref:dat-units-78) range drops from `192 px` (6 tiles) to `128 px` (4 tiles), halting shots across the 184 px and 151 px chasms.
- For Alan Schezar's air missile trail, the engine checks [Charon Booster](ref:dat-upgrades-54) first and picks sprite `505` immediately if researched. Only when Charon Booster is `0` does it test the hero bit and [Is Expansion](ref:game-10350), so with Charon unresearched, clearing the flag returns the near Alan's missiles (100–115 px) to the base missile sprite.
- Shot counters monitor [Air Weapon Cooldown](ref:cunit-56) on Alan's [Sub Unit](ref:cunit-70) turret and [Ground Weapon Cooldown](ref:cunit-55) on Fenix, while pinning target [Flingy Top Speed](ref:cunit-34) to `0` keeps the Overlord from fleeing when hit.

```eps
function enableLurkerAspectFor(player) {
    if (player >= 12) return 0;
    bwrite(BW_TECH_RES + player * 20 + (TECH_LURKER - 24), 1);
    return 1;
}
```

## Caveats
- **Changes take effect as requirements, ranges and trails are re-evaluated.** Any attack windup already underway finishes before far heroes halt, and live button redraw requires writing `0xFFFF` to [Current Button Set](ref:eud-68c14c).
- **Alan Schezar's trail switch applies only when [Charon Booster](ref:dat-upgrades-54) is level `0`.** If Charon Booster is already researched for that player, range still changes while the Charon sprite stays active.
- **This flag toggles the current client's Original/Brood War rule checks.** It switches `0xFF24` requirements, hero range/seek bonuses and the Charon sprite check rather than rewriting legacy balance tables.
- **[Is Expansion](ref:game-10350) is shared sync state while [Current Button Set](ref:eud-68c14c) is local UI cache.** The demo syncs [Virtual Key Array](ref:eud-596a18) hotkeys over unused [Player Alliances](ref:game-e544) slots (`0x0E` packet) so every client flips the flag on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
