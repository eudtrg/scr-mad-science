# Workers That Uproot and Replant Mineral Patches

> Assigning the power-up idle order to a Mineral Field lets a worker pick up the entire 1,500-ore patch with a glowing halo overhead, bypassing the stock Move Unit restriction. When the carrier dies on open ground, the patch drops in place and locks back into a harvestable mineral field.

![Demo video](result/video.mp4)

## What the video shows
On flat Jungle terrain, an empty P1 Command Center natural and 4 standby harvesting SCVs sit on the left, one allied Marine stands in the middle, and 4 Neutral Mineral Fields (Type 3, 1,500 ore each) plus 4 low-HP (5 HP) carrier SCVs sit on the right. The bottom HUD shows carried count, replanted count and live remaining ore sum (`Ore`, starting at 1,500 per patch).

- `[J]` **Mineral Heist (default)**: the 4 carrier SCVs walk up to the 4 patches, pick them up under spinning halos and carry them west to the empty natural. The allied Marine one-shots each carrier to drop all 4 patches (6,000 ore preserved), and the 4 standby SCVs immediately mine and return 8 minerals per trip.
- `[K]` **Stock Mineral**: restores stock order 23 so the patches stay immovable.
- `[L]` **Reset**: round 1 uses the 4 CHK-placed Mineral Fields directly, and subsequent rounds spawn fresh 1,500-ore patches.

## Concepts
```
 ① Order 97 write (0B DAT) ── change Mineral (178) Main Order ID from 23 to 97 ([Idle (Power-Up)])
        │                      (leaves Advanced Flags untouched, preserving all 1,500 minerals)
        ▼ worker's bounding box overlaps the mineral's ±24px search square
 ② Power-up pickup         ── hides mineral · binds to carrier · spawns overlay 355 (178+177 halo)
        │
        ▼ carrier dies on clear ground
 ③ Drop & unhide           ── engine drop routine places mineral on open ground and unhides next tick
        │
        ▼ confirmed visible for 2 ticks at new site
 ④ Order 23 lock           ── restores [Nothing 2 (Normal)] (23) to prevent re-pickup · normal mining
```

### ① One byte per mineral patch — zero DAT changes
→ Concept card: [Current order](../../concepts/current-order.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

The standard `Move Unit` trigger action rejects resource units, leaving stock Mineral Fields immovable. Writing `97` ([Idle (Power-Up)](ref:dat-orders-97)) into a Type 3 Mineral Field's (`178`) [Main Order ID](ref:cunit-4d) in place of stock `23` ([Nothing 2 (Normal)](ref:dat-orders-23)) activates the power-up pickup path instead.
- Because the Powerup flag (`0x800`) in [Units.dat - Advanced Flags](ref:eud-664080) is never set, [Resource - Resource Count](ref:cunit-d0) (`1500`) and all mining properties stay intact.
- When a worker's bounding box overlaps the square extending `±24px` along each axis from the mineral's center, order 97 hides the patch, binds it to the worker's power-up slot and sets bit `0x04` in [Resource Type](ref:cunit-e0). The spinning halo spawned overhead is image `178 + 177 = 355` (`zCirGlow`) from the stock power-up overlay formula.

```eps
function armMineral(m) {
    if (!isAlive(m)) return 0;
    if (wread(m + 0x64) != UID_MINERAL_3) return 0;
    bwrite(m + 0x4D, ORD_POWERUP_IDLE); // 97: Idle (Power-Up)
    return 1;
}
```

### ② Carrier-death drop and locking back to order 23
When a carrying SCV dies over clear flat ground, the engine's drop handler searches nearby open ground, relocates the Mineral Field there with order `97`, and unhides the full `1,500`-ore patch on the next tick.
- Because the dropped patch still runs order `97`, leaving it unlocked lets the next harvesting worker pick it right back up.
- Once a patch has shifted west by at least `200px`, has no carrier, and stays truly visible for `2` consecutive ticks (tested via four distinct `Bring` locations to defeat single-location caching), `lockReplanted()` writes stock order `23` ([Nothing 2 (Normal)](ref:dat-orders-23)) back into [Main Order ID](ref:cunit-4d) so workers harvest it normally.

```eps
function lockReplanted(m, originX, minShiftPx, isVisible) {
    if (!isAlive(m) || isVisible == 0) return 0;
    if (dwread(m + 0xD4) != 0) return 0;                  // no active carrier
    if (bread(m + 0x4D) != ORD_POWERUP_IDLE) return 0;
    if (wread(m + 0x28) + minShiftPx > originX) return 0; // shifted west far enough
    bwrite(m + 0x4D, ORD_MINERAL_STOCK);                  // 23: lock against re-pickup
    return 1;
}
```

## Caveats
- **The carrier must die on clear open ground to plant the patch.** Living carriers cannot drop the mineral on demand, and the death tile needs free ground for placement to succeed.
- **Restore order 23 after unhiding at the destination.** Leaving order 97 active causes incoming harvesters to pick the patch up again instead of mining it.
- **Remove carrier SCVs before removing minerals on reset.** Clearing carriers first drops any carried patches cleanly before cleanup.
- **Run order writes and locks in synced code.** The demo's `[J]`, `[K]` and `[L]` hotkeys read local [Virtual Key Array](ref:eud-596a18) input and sync commands through unused P7/P8 [Player Alliances](ref:game-e544) bits. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
