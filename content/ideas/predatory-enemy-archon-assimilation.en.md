# Predatory Archon Assimilation of Enemy Units

> Transferring a right-clicked enemy ground unit while keeping its enemy tint, binding mutual meld orders and freezing only the prey lets the predator absorb even invincible bosses, inheriting buffs and kills as it chains into an Archon and Dark Archon.

![Demo video](result/video.mp4)

## What the video shows
On an Installation arena stand a 0-kill Dark Templar on the left, an invincible Stimmed and Matrixed 12-kill Ultralisk with 4 escort Marines in the middle, and an invincible Stimmed 8-kill Siege Tank with 4 Hydralisks on the right. The bottom HUD shows form, kills, Stim, energy and devour count.

- **First devour (Archon evolution)**: right-clicking the invincible Ultralisk pulls both together while keeping its red tint; the Ultralisk disappears into the meld and a Blue Archon emerges with Stim, Matrix and 12 kills, clearing the 4 Marines (`16` kills).
- **Second chain devour (Dark Archon evolution)**: right-clicking the invincible Siege Tank erases both hull and turret, evolving into a Red Dark Archon with `24` kills and `50` meld energy. `[E]` casts Maelstrom onto the 4 Hydralisks and `[L]` resets.

## Concepts
```
 ① Click detect & transfer ── catches Move onto invincible foes · GiveUnits matches owner + repaints tint
        │
        ▼ link mutual Order Target Unit + Order 105 (odd) / Order 183 (even)
 ② Host priority lock      ── freezes tank turret right away · freezes prey hull (0x0400) within 24/34px
        │
        ▼ passes engine meld range (Order 183 checks distance ≤ 20)
 ③ Erase, inherit & morph  ── removes invincible prey · keeps max buffs · adds kills · grants 50 DA energy
```

### ① Matching ownership and binding mutual meld orders
→ Concept card: [Current order](../../concepts/current-order.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

Neither order 105 ([Move and Morph Archon](ref:dat-orders-105)) nor order 183 ([Dark Archon Meld](ref:dat-orders-183)) checks unit type IDs, yet both strictly require the two units to share the same [Player ID](ref:cunit-4c).
- When the player explicitly right-clicks a ground non-building enemy (ignoring guard auto-targets with bit `0x08000000`, and catching order 6 ([Ignore (Normal)](ref:dat-orders-6)) within `14px` of an invincible enemy), `bindPredatoryMeld()` first transfers the prey via `GiveUnits`.
- Immediately afterward, `paintUnitTint()` writes the enemy's original player color back onto the prey's [Sprite](ref:cunit-0c) and turret [Sub Unit](ref:cunit-70) [Player ID](ref:csprite-0a) so it still looks hostile while being pulled in.
- Pointing both units' [Order Target Unit](ref:cunit-5c) fields at each other with order `105` on odd devours and `183` on even devours pulls them together regardless of unit type.

```eps
// Preserve enemy tint, lock any turret subunit, and link both units into a mutual meld
paintUnitTint(prey, preyOwner);
var sub = dwread(prey + 0x70);
if (sub != 0 && isAlive(sub) == 1) {
    dwwrite(sub + 0xDC, dwread(sub + 0xDC) | STATUS_FREEZE); // block turret fire
}
dwwrite(predator + 0x5C, prey); dwwrite(prey + 0x5C, predator);
bwrite(predator + 0x4D, meldOrder); bwrite(prey + 0x4D, meldOrder);
```

### ② Freezing the prey so the predator always keeps the slot
At contact, whichever unit runs its meld step first survives as the host while the other is removed.
- Any turret [Sub Unit](ref:cunit-70) is frozen (`0x0400`) on transfer so it never shoots its former allies.
- Once approximate distance drops within `24` (order 105) or `34` (order 183), `stepPredatoryPull()` sets bit `0x0400` in [Status Flags](ref:cunit-dc) exclusively on the prey hull. The prey skips its order tick while the predator crosses the engine merge distance (`≤ 20` on order 183), executes the merge, and keeps its slot and selection.

```eps
var d = approxDist(predator, prey);
var threshold = (meldOrder == ORD_ARCHON_MELD) ? FREEZE_DIST_105 : FREEZE_DIST_183;
if (d <= threshold) {
    dwwrite(prey + 0xDC, dwread(prey + 0xDC) | STATUS_FREEZE); // freeze prey only
}
```

### ③ Invincible removal, inherited buffs, kill sum and fixed energy
→ Concept card: [Status timers and disable checks](../../concepts/status-timers.md)

- When the merge fires, the engine ignores the invincibility bit (`0x04000000`), queues removal on the prey and its turret, and moves the predator into order 106 ([Completing Archon Summon](ref:dat-orders-106)).
- The status-merge helper keeps the larger of both units' [Stim Timer](ref:cunit-115), [Matrix Damage Absorption](ref:cunit-112) and [Matrix Timer](ref:cunit-114), while a separate step adds the prey's [Kill Count](ref:cunit-8f) onto the predator (`12 → 16 → 24` kills in the demo).
- Rather than draining mana from the prey, order 183 grants a fixed `12800` (`50`) [Energy](ref:cunit-a2) upon Dark Archon completion. The demo lowers Maelstrom's (`31`) [Techdata.dat - Energy Cost](ref:eud-656380) from `100` to `50` and unlocks it in [BW Technologies Researched (24-43)](ref:game-10050), letting order 186 ([Use Ability (Maelstrom)](ref:dat-orders-186)) raise [Maelstrom Timer](ref:cunit-124) on all 4 Hydralisks right away.

## Caveats
- **Skipping ownership transfer causes both meld orders to reject the target.** Orders 105 and 183 require identical [Player ID](ref:cunit-4c), so transfer with `GiveUnits` first and repaint the enemy tint.
- **Fast morphing and instant Maelstrom modify global DAT rows.** The demo trims Archon and Dark Archon [Units.dat - Build Time](ref:eud-660428) from `300` to `46`, lowers Maelstrom [Techdata.dat - Energy Cost](ref:eud-656380) from `100` to `50`, and clears Permanent Cloak (`0x400000`) on Dark Templar in [Units.dat - Advanced Flags](ref:eud-664080); call `restoreStockTables()` to revert.
- **Exclude air units, buildings and subunits from prey detection.** `detectRightClickedPrey()` filters out buildings (`0x01`), subunits (`0x10`) in [Units.dat - Advanced Flags](ref:eud-664080) and airborne units (`0x04`).
- **Keep meld binding and freeze bits in synced code.** `[L]` reset reads local [Virtual Key Array](ref:eud-596a18) input and relays it via P7's [Player Alliances](ref:game-e544) bit. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
