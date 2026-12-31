# A Recall Firewall That Filters Ships by Building

> With no rule edits, a 2x3 pad of Starports or Stargates splits a recalled fleet by ship type. Over Starports only all six Carriers arrive while six Battlecruisers stay behind; over Stargates the result flips completely.

![Demo video](result/video.mp4)

## What the video shows
On the left side in deep space, six Battlecruisers and six Carriers wait in two 2×3 blocks; on the right platform, one Arbiter hovers at the center of a 2×3 building pad. The bottom HUD shows how many Battlecruisers and Carriers sit on the pad versus the waiting area.

- `[J]` **Starport pad**: the Arbiter over six Starports casts Recall on the gap between the waiting ships. Only all six Carriers land on the right pad (`6/6 Carriers, 0/6 Battlecruisers`), while all six Battlecruisers remain on the left.
- `[K]` **Stargate pad**: switching the pad to six Stargates (powered by off-screen Pylons) and casting Recall on the same fleet flips the outcome—all six Battlecruisers arrive (`6/6 Battlecruisers, 0/6 Carriers`), while all six Carriers stay behind.
- `[L]` **Reset**: rebuilds the current pad and resets all 12 waiting ships.

## Concepts
```
 Left waiting fleet (6 Battlecruisers + 6 Carriers)
        │
        ▼ Arbiter Recall (Order 137) → per-unit open-spot placement search
   ┌───────────────────────────────────────────────────────────┐
   │ Air placement collision filter: per-building unit ID list │
   ├────────────────────────────┬──────────────────────────────┤
   │ Starport (114) 2×3 pad     │ Stargate (167) 2×3 pad       │
   │ Battlecruiser blocked      │ Carrier blocked              │
   │ Carrier passes → 6/6 land  │ Battlecruiser passes → 6/6   │
   └────────────────────────────┴──────────────────────────────┘
```

### ① Per-unit Recall placement — failed ships snap back to origin
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md)

When an Arbiter casts [Use Ability (Recall)](ref:dat-orders-137), the engine collects eligible allied units whose collision boxes overlap a ±64-pixel box around the target point and tries to place them one by one near the Arbiter.
- Each ship searches outward from the Arbiter's position for a collision-free spot.
- If no open spot exists inside the search area, placement fails for that ship alone and the engine puts it back at its starting coordinates.
- The demo positions the 12 ships so the outer Battlecruisers (`12`) and Carriers (`72`) overlap the ±64 search box around `(864, 960)` with their [Units.dat - Unit Dimensions](ref:eud-6617c8), ensuring every ship enters the placement check.

### ② Per-building air collision lists — explicit unit IDs, not races
The stock air-placement collision check treats specific production buildings as walls only against an explicit list of air unit IDs built there. Rather than filtering by race, it checks the airborne bit (`0x04` in [Status Flags](ref:cunit-dc)) and matches [Unit Type](ref:cunit-64) against each building's list.
- **Starport (`114`) blocks**: Wraith (`8`), Dropship (`11`), Science Vessel (`9`), Battlecruiser (`12`), Valkyrie (`58`).
- **Stargate (`167`) blocks**: Scout (`70`), Carrier (`72`), Arbiter (`71`), Corsair (`60`).
- **Robotics Facility (`155`) blocks**: Shuttle (`69`), Observer (`84`). Even though Shuttles and Observers are Protoss air units, they are not in the Stargate list, and Interceptor (`73`) is not listed either.
- Over a 2×3 Starport pad, only the six Battlecruisers fail to find space and stay on the left while all six Carriers arrive. Over a 2×3 Stargate pad, Carriers are blocked and all six Battlecruisers arrive.

### ③ Zero placement-rule edits — Arbiter first and a 2×3 pad
Filtering runs strictly on stock placement rules without editing a single byte of unit or collision data. The demo map uses only [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0) acceleration and read-only HUD telemetry.
- Because Arbiter (`71`) is also on the Stargate block list, Scene 2 spawns the Arbiter at pad center `(1184, 976)` first and surrounds it with the six Stargates afterward.
- Six buildings (`8×9` tiles, `256×288px`) cover the Arbiter's placement search area so blocked ships cannot slip out onto open space at the pad edges.

```eps
// Spawn the Arbiter at pad center first, then surround it with the 2x3 pad (stage.eps)
arbiterUnit = spawnUnit(T.UID_ARBITER, P1, ARBITER_X, ARBITER_Y, 2);
if (arbiterUnit != 0) {
    boxLoc(LOC_WORK, ARBITER_X, ARBITER_Y, 48);
    ModifyUnitEnergy(All, T.UID_ARBITER, P1, LOC_WORK, 100);
}
var bldUid = T.UID_STARPORT;
if (scene == 2) bldUid = T.UID_STARGATE;
for (var b = 0; b < PAD_COUNT; b++) {
    padUnits[b] = spawnUnit(bldUid, P1, PAD_X[b], PAD_Y[b], 8);
}
```

## Caveats
- **Each building blocks an explicit list of unit IDs, not a whole race.** Stargates block Scouts, Carriers, Arbiters and Corsairs, but let Shuttles and Observers land; use Robotics Facilities to block Shuttles and Observers.
- **A single building leaves room around the edges.** If open air remains inside the Recall placement search box, blocked ships will land there instead of returning. Cover the search area with at least a 2×3 pad.
- **Place the Arbiter before spawning Stargates.** Arbiters are on the Stargate collision list, so building the Stargates first prevents the Arbiter from spawning at the center.
- **Scene-switch hotkeys read local keys.** The Recall filter itself is stock synced logic that works identically in multiplayer, while `[J]`, `[K]` and `[L]` read [Virtual Key Array](ref:eud-596a18) for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
