# Live Start Location That Accepts Mineral Returns

> Start Location (ID 214) normally vanishes as a spawn marker in the `UNIT` chunk, but placing it as a `THG2` unit record spawns a real building. Because stock data already marks it as a ResourceDepot with 800 HP, workers of all three races return minerals to it and enemies can attack it.

![Demo video](result/video.mp4)

## What the video shows
Six Neutral Mineral Fields and six workers (2 SCVs, 2 Probes, 2 Drones) sit on the left, a red P1 [Start Location](ref:dat-units-214) (800 HP) from `THG2` stands in the center, and a teal P3 [Start Location](ref:dat-units-214) outpost set to 2% HP (16 HP nominal) stands on the right. The bottom HUD shows P1 minerals, per-race deposits and the red main HP.

- **Mining and selection**: even with zero normal bases on stage, SCVs, Probes and Drones all deposit minerals directly into the red Start Location. Clicking it selects it alone with its stock sprite and 800/800 HP.
- `[K]` **Enemy siege raid**: P2's blue raiding force (3 Tanks, 4 Ultralisks, 4 Marines) enters from the right, destroys the 2% HP teal Start Location outpost first, and then focuses fire on the 800 HP red Start Location.
- **0.5 HP minimum-damage durability**: Start Location uses size class `0` (Independent), triggering the engine's `0.5 HP` minimum-damage floor on standard weapons so the 800 HP structure absorbs heavy fire slowly.

## Concepts
```
 CHK UNIT chunk ID 214 ── stores player start coordinates only, never creates a unit
     │
 CHK THG2 chunk ID 214 (flags = 0, bit 0x1000 off + UMS owner rules met)
     │
     ▼
 ① Bypass UNIT filter ── THG2 unit loader spawns ID 214 as a real 800-HP building
     │
     ▼
 ② Stock ResourceDepot flag ── Units.dat Advanced Flags 0x00001000 is already set
     │                         (an off-screen CC prevents search early-exit → workers return to 214)
     ▼
 ③ Size class 0 (Independent) ── standard weapon multiplier 0 → clamped up to 0.5 HP minimum hit
```

### ① Bypassing the `UNIT` start-location filter with a `THG2` unit record
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md)

When the map loader parses the `UNIT` chunk, ID `214` ([Start Location](ref:dat-units-214)) only records spawn coordinates and creates no unit. In the `THG2` chunk, any entry with bit `0x1000` (pure sprite) cleared is parsed as a unit record; once UMS owner checks pass, it skips the `UNIT` filter and creates a live ID `214` building.
- The spawned [Start Location](ref:dat-units-214) appears as a real 800-HP `128×96` structure using its stock sprite and enters [Player 1 Selection Group](ref:eud-6284e8) as a single selectable building.
- Spawning ID `214` and giving it mineral-return capability require zero DAT or unit-memory writes.

### ② Stock `ResourceDepot` flag and the off-screen base condition
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

In stock [Units.dat - Advanced Flags](ref:eud-664080), ID `214` ([Start Location](ref:dat-units-214)) already carries both the Building bit and the ResourceDepot bit (`0x00001000`).
- However, the engine's automatic depot search exits early if the player owns zero normal town halls anywhere on the map.
- The demo hides one invulnerable Command Center far off-screen at `(160, 160)` to satisfy that gate while leaving zero normal bases on stage. SCVs, Probes and Drones then pick the nearby same-owner Start Location as their [Order Target Unit](ref:cunit-5c) and loop [Return Minerals](ref:dat-orders-90) and [Move to Harvest Minerals](ref:dat-orders-85).

```eps
// tech.eps is read-only, verifying the stock ResourceDepot flag, HP and return target
function hasStartLocDepotFlag() {
    if ((dwread(U_SPECIAL_FLAGS + UID_START_LOCATION * 4) & FLAG_RESOURCE_DEPOT) != 0) return 1;
    return 0;
}
function findOwnerStartLocation(headAddr) {
    var u = dwread(headAddr);
    var guard = 0;
    while (u != 0 && guard < 128) {
        guard += 1;
        if (isAliveUnit(u) && getUnitId(u) == UID_START_LOCATION) return u;
        u = dwread(u + 0x6C); // Next Player Unit
    }
    return 0;
}
```

### ③ Size class `0` (Independent) and the `0.5 HP` floor
→ Concept card: [Damage multipliers, armor and upgrades](../../concepts/damage-armor.md)

Stock [Start Location](ref:dat-units-214) has [Units.dat - Max HP](ref:eud-662350) `800` and [Units.dat - Size Class](ref:eud-662180) `0` (Independent).
- Standard weapon damage calculation multiplies size class `0` by `0`, then applies the minimum-damage floor of `0.5 HP` per hit.
- The teal outpost starts at 2% (`ModifyUnitHitPoints(..., 2)`, 16 HP nominal) so raiders demolish it quickly, while the full 800-HP red Start Location endures sustained fire.

## Caveats
- **Bit `0x1000` must be cleared (`flags = 0`) in `THG2`.** A sprite-only `THG2` entry (`0x1000` set) or a `UNIT` entry will not create a live building.
- **Keep at least one standard base for that player somewhere on the map for auto-return.** Hiding an invulnerable Command Center, Nexus or Hatchery off-screen lets workers automatically choose the closer Start Location on stage.
- **Workers only return minerals to a Start Location with the same [Player ID](ref:cunit-4c).** Allied or enemy Start Locations are ignored for drop-off.
- **The demo's `[K]` raid key reads local keyboard state.** Spawning and mineral drop-off are pure CHK, while the demo uses EUD for [Virtual Key Array](ref:eud-596a18), [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0), [Player Minerals](ref:game-00) and [firstPlayerUnit[0..11]](ref:eud-6283f8) HUD tracking. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
