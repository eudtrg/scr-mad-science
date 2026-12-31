# A Self-Replicating Broodling Outbreak Loop

> Gives the Broodling's own weapon the Spawn Broodlings effect and swaps its hull to a Hydralisk so attacks fire a real projectile. Each victim spawns up to two more Broodlings that inherit the same weapon, turning one unit into a swarm of roughly 120 that consumes tanks and buildings.

![Demo video](result/video.mp4)

## What the video shows
Two mirrored 60-unit snow plazas (50 Marines, 6 Civilians, 2 tank-mode Siege Tanks, 1 Barracks, 1 Supply Depot) stand across an impassable black gap. Both Broodlings share `800` HP, the same weapon range and cooldown, and receive Attack-Move orders toward their plaza center every 24 ticks. The bottom HUD counts live Broodlings and remaining city defenders on each side.

- **Left (`Left, bite only`)**: spawned with the stock Broodling hull. It charges in and deals minor melee damage, but never triggers the weapon effect, spawns zero offspring, and is gunned down with all 60 defenders alive.
- **Right (`Right, bite breeds two`)**: one closed-loop Broodling enters the plaza. Each victim spawns up to two newborns around its spot, snowballing to roughly `118–121` live Broodlings that wipe all 60 targets including tanks, Barracks and Supply Depot.
- **`[L]` Reset**: restores the tables to stock and rebuilds both plazas and Broodlings from scratch.

## Concepts
```
 ① Hull swap (Hydralisk)   ── Broodling (40) Graphics (Flingy ID) = 8
     │                        replaces stock attackmelee (no bullet) with attack (spawns weapon 42 bullet)
     ▼
 ② Weapon 42 + Effect 7    ── Weapon 42 (Toxic Spores): graphics 171 · behavior 2 (on target) · effect 7 (Spawn Broodlings)
     │                        ground target flags (0x02) kill tanks and buildings too, attempting 2 spawns per kill
     ▼
 ③ Self-closing loop       ── every newborn Broodling inherits hull 8 and weapon 42 automatically
                              no spawn triggers needed; stock 1,800-frame lifetime lets the swarm die out later
```

### ① Closing the replication loop in four DAT cells — routing melee bites into projectiles
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md) · [Images and iscript](../../concepts/iscript.md)

Weapon effect `7` (Spawn Broodlings) kills its non-hallucination target outright and attempts two Broodling spawns around it. Putting effect `7` on the Broodling's (`40`) own ground weapon `42` (Toxic Spores) lets every newborn replicate on its own kills.
- Stock Broodling attack iscript runs `attackmelee`, which resolves melee damage without creating a projectile or inspecting weapon effects — so writing effect `7` alone does nothing.
- Setting Broodling's [Units.dat - Graphics (Flingy ID)](ref:eud-6644f8) to `8` (Hydralisk) makes the attack animation execute `attack`, which reads unit `40`'s ground weapon `42` and spawns a real projectile.
- Because weapon `42` has no stock projectile art, assign [Weapons.dat - Graphics](ref:eud-656ca8) `171` (Hydralisk needle spine: sprite `353` → image `504` → script `256` calling `domissiledmg`), [Weapons.dat - Behavior](ref:eud-656670) `2` (appear on target), and [Weapons.dat - Effect](ref:eud-6566f8) `7` (Spawn Broodlings).

```eps
function enableOutbreak(range, wait) {
    backupOriginals();
    bwrite(BODY, BODY_HYDRALISK);          // 0x664520: Broodling hull -> Hydralisk (8)
    dwwrite(SHOT_PICTURE, PICTURE_SPINE);  // 0x656D50: Weapon 42 graphics -> 171 (domissiledmg)
    bwrite(SHOT_MOVE, MOVE_ON_TARGET);     // 0x65669A: Weapon 42 behavior -> 2 (on target)
    bwrite(SHOT_EFFECT, EFFECT_BROODLINGS);// 0x656722: Weapon 42 effect -> 7 (Spawn Broodlings)
    dwwrite(SHOT_RANGE, range);            // stage range tuning (32)
    bwrite(SHOT_WAIT, wait);               // stage cooldown tuning (22)
}
```

### ② Why buildings fall too and how the two sides split
- The Queen's stock spell weapon `57` enforces organic/non-building restrictions, whereas Broodling's basic ground weapon `42` uses plain ground flags (`0x02`). Once weapon `42` runs through a projectile with effect `7`, Marines, Civilians, tank-mode Siege Tanks, Barracks and Supply Depots all fall in one hit and spawn Broodlings.
- [Units.dat - Graphics (Flingy ID)](ref:eud-6644f8) is sampled only at unit creation. `release()` momentarily restores the stock hull (`useStockBody()`) while spawning the left control unit (P4), then switches back to the Hydralisk hull (`useOutbreakBody()`) for the right starter (P1). Both share the weapon table, yet only the right hull spawns projectiles.

```eps
function release() {
    T.enableOutbreak(BITE_RANGE, BITE_WAIT);
    T.useStockBody();                                    // left control: stock melee hull
    spawnU(UID_BROODLING, P4, MIRROR - ENTRY_X, ENTRY_Y);
    T.useOutbreakBody();                                 // right starter: Hydralisk bullet hull
    spawnU(UID_BROODLING, P1, ENTRY_X, ENTRY_Y);
    loopOk = T.isLoopClosed();
}
```

### ③ Spawn attempts, lifetime and stage tuning
- **Up to two spawns per kill**: on each non-hallucination victim, the engine attempts two placements near `(-2, -2)` and `(+2, +2)` with position adjustment. Blocked terrain can skip an attempt, and hallucinations skip spawning altogether; across 60 defenders the swarm peaks around `118–121` live Broodlings.
- **Natural expiration**: Broodlings created by effect `7` receive the stock `1,800`-frame [Remove Timer](ref:cunit-110), so an outbreak fades away once victims are gone.
- **Core four cells vs stage tuning**: four DAT cells close the replication loop with zero spawn triggers. For showcase pacing and survival against 50 Marines, the stage tunes three extra DAT cells — [Units.dat - Max HP](ref:eud-662350) `800`, [Weapons.dat - Maximum Range](ref:eud-657470) `32`, [Weapons.dat - Cooldown](ref:eud-656fb8) `22` — and issues Attack-Move every `24` ticks.

## Caveats
- **Every valid ground unit and structure dies in one hit regardless of HP.** Protect bosses and key buildings with the invincible bit (`0x04000000`) in [Status Flags](ref:cunit-dc).
- **Tight terrain or a full unit pool can yield fewer than two spawns per kill.** Failed placement skips that spawn attempt, and hallucinations never trigger the spawn loop.
- **Broodling hull and weapon `42` rows are global.** To keep individual Broodlings on the stock melee hull, toggle the hull byte only around creation as shown above, and call `restoreAll()` when the outbreak ends.
- **Keep table edits and resets in synced code.** The demo's `[L]` key reads local [Virtual Key Array](ref:eud-596a18) for single-player testing; in multiplayer, every client must apply and restore DAT changes on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
