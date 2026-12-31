# Zerg Twin Mitosis From Every Egg and Cocoon

> Pairing the two-in-one-egg flag (0x400) with a construction image that carries a two-point landing-dust overlay (.lob) hatches two real units from every egg and cocoon. Three Larvae morph in two stages into two Ultralisks, four Lurkers and four Guardians.

![Demo video](result/video.mp4)

## What the video shows
Three Larvae sit on Hatchery creep on the left while 14 Blue Terran defenders hold position on the desert sand to the right. The bottom HUD tracks Larvae, Stage 1 and Stage 2 units, and the total real army count.

- `[J]` **Twin Mitosis ON (default)**: morphing the three Larvae into Ultralisk, Hydralisk and Mutalisk hatches 2 Ultralisks, 2 Hydralisks and 2 Mutalisks (6 units). Morphing the 2 Hydralisks into Lurker Eggs and the 2 Mutalisks into Cocoons doubles them again into 2 Ultralisks, 4 Lurkers and 4 Guardians (10 real units, 0 hallucinations). The 4 Lurkers burrow and attack the Terran defenders alongside the Ultralisks and Guardians, scoring 5 kills before switching rounds.
- `[K]` **Stock Morph contrast**: restores all modified tables so each egg hatches a single unit as in stock play.
- `[L]` **Reset**: rebuilds the 3 Larvae and 14 defenders under the current mode.

## Concepts
```
 ① One-time DAT setup (5 types: Ultralisk 39, Hydralisk 38, Lurker 103, Mutalisk 43, Guardian 44)
    Units.dat - Advanced Flags         |= 0x00000400 (Two Units in 1 Egg)
    Units.dat - Construction Animation  = 56 (ground: zzebirth.lob) / 2 (air: zavbirth.lob)
         │
         ▼ Order 41 (Zerg Birth) hatches the egg/cocoon
 ② Reads spawn points 0 and 1 from the .lob table and places two real units side by side
         │
         ├──▶ Stage 1: 3 Larvae → 2 Ultralisks + 2 Hydralisks + 2 Mutalisks
         └──▶ Stage 2: 2 Hydralisks → 2 Lurker Eggs → 4 Lurkers / 2 Mutalisks → 2 Cocoons → 4 Guardians
```

### ① The two-in-one-egg flag (0x400) — works on eggs, cocoons and Lurker eggs
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md) · [Build queue](../../concepts/build-queue.md)

Zerglings, Scourge and the Devouring One carry bit `0x00000400` (Two Units in 1 Egg) in [Units.dat - Advanced Flags](ref:eud-664080), which makes one egg hatch two units.
- [Zerg Birth](ref:dat-orders-41) checks this bit on the hatching unit type and spawns a second real unit—without the hallucination flag (`0x40000000`)—alongside the original.
- Setting `0x400` on Ultralisk (`39`), Hydralisk (`38`), Lurker (`103`), Mutalisk (`43`) and Guardian (`44`) applies twin hatching not only to Stage 1 Larva eggs but also to Stage 2 Lurker Eggs and Mutalisk Cocoons for chained doubling.

### ② Landing Dust Overlay (.lob) — pairing a birth image with two spawn points
→ Concept card: [Images and iscript](../../concepts/iscript.md)

When hatching a twin unit under `0x400`, the engine reads points 0 and 1 (X and Y spawn offsets) from the [Images.dat - Landing Dust Overlay](ref:eud-666778) (`.lob`) table attached to the unit's [Units.dat - Construction Animation](ref:eud-6610b0).
- Stock construction images for Ultralisk (`52`), Hydralisk (`31`), Lurker (`919`), Mutalisk (`40`) and Guardian (`27`) have `0` in their Landing Dust Overlay column, so setting `0x400` alone leaves the hatch routine without a spawn-offset table.
- Assigning Zergling's birth image `56` (7-frame, 2-point `zzebirth.lob`) to the three ground types and Scourge's birth image `2` (7-frame, 2-point `zavbirth.lob`) to the two air types gives the engine valid paired offsets.

```eps
// Set twin bit (0x400) and 2-point .lob birth images (56/2) on all 5 types (tech.eps)
const TARGET_UIDS    = [39, 38, 103, 43, 44];   // Ultra, Hydra, Lurker, Muta, Guardian
const TARGET_LOB_IMG = [56, 56,  56,  2,  2];   // ground 56 (zzebirth), air 2 (zavbirth)

function enableTwinMitosis() {
    saveStockTables();
    for (var i = 0; i < 5; i++) {
        var uid = TARGET_UIDS[i];
        dwwrite(U_SPECIAL_FLAGS + uid * 4, bakFlags[i] | FLAG_TWO_IN_EGG); // 0x664080
        dwwrite(U_CONSTR_IMAGE  + uid * 4, TARGET_LOB_IMG[i]);             // 0x6610B0
        wwrite(U_BUILD_TIME     + uid * 2, DEMO_BUILD_TIME);               // 40-tick demo pace
    }
    enabled = 1;
}
```

### ③ Zero per-frame morph hooks and demo setup
The twin-morph mechanism itself needs only a one-time write to [Units.dat - Advanced Flags](ref:eud-664080) and [Units.dat - Construction Animation](ref:eud-6610b0). Every hatched unit comes from genuine command-card morph clicks with working burrow and attacks.
- To fit two morph stages into one clip, the demo also shortens [Units.dat - Build Time](ref:eud-660428) to `40` ticks (stock `420–900`), unlocks Burrowing and Lurker Aspect, and puts the right defenders on Hold Position. Pressing `[K]` restores all three tables to stock values.

## Caveats
- **Never set `0x400` without a two-point `.lob` birth image.** Always pair it with a [Units.dat - Construction Animation](ref:eud-6610b0) whose [Images.dat - Landing Dust Overlay](ref:eud-666778) points to a valid 2-point table (`56` for ground, `2` for air).
- **Global DAT writes affect every Zerg player on the map.** Call `restoreStockTables()` to revert all three tables when confining twin morphs to a single phase.
- **Extra hatched units consume normal supply.** Keep enough Overlords off-screen so rapid two-stage doubling never stalls on supply cap.
- **Keep table writes and mode switches synced.** The demo sends `[J]`, `[K]` and `[L]` through a command packet over unused bits of [Player Alliances](ref:game-e544) so all clients toggle on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
