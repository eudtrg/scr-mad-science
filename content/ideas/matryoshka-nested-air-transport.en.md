# Three-Tier Nested Air Transports Carrying Transports

> Lowering two transport-space bytes on the Shuttle and Dropship and unlocking Ventral Sacs lets air transports board one another. One Overlord crosses the map and cascades out two Dropships, four Shuttles and sixteen Zealots onto an enemy outpost.

![Demo video](result/video.mp4)

## What the video shows
On flat Jungle terrain, 16 Zealots, 4 Shuttles, 2 Dropships and 1 Overlord line up on the left, facing an enemy outpost of 6 Marines, a Bunker and a Supply Depot on the right. The bottom HUD tracks each packing, solo-flight, unpacking and assault step.

- **Three-tier packing**: 16 Zealots board 4 Shuttles (four each), the 4 Shuttles board 2 Dropships (two each), and both Dropships board the single Overlord.
- **Solo crossing**: with all three races nested inside, the lone Overlord crosses center stage for 55 ticks and arrives outside the outpost.
- **Cascade drop and assault**: the Overlord stays outside as the carrier and drops 2 Dropships; after 12 ticks of fanning out they drop 4 Shuttles, which fan out and unload all 16 Zealots to wipe out the Marines, Bunker and Supply Depot. `[J]` replays and `[L]` resets.

## Concepts
```
 Units.dat - Transport Space Required (2 bytes) + Overlord Ventral Sacs (upgrade 24)
   Zealot (2) × 4 = 8/8 ──▶ 4 Shuttles  (stock 255 → 4)
   Shuttle (4) × 2 = 8/8 ──▶ 2 Dropships (stock 255 → 4)
   Dropship (4) × 2 = 8/8 ──▶ 1 Overlord  (stock 255 kept + Ventral Sacs 1)
        │
        ▼ stock Order 92 (board) × 3 → Order 112 (move & unload) → Order 111 (unload) cascade
 outer Overlord stays aloft while 2 Dropships → 4 Shuttles → 16 Zealots deploy in order
```

### ① Two space bytes plus Overlord Ventral Sacs
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md)

The transport boarding check neither forbids air passengers nor rejects a unit that already carries cargo of its own. It only checks whether the passenger's [Units.dat - Transport Space Required](ref:eud-664410) fits within the carrier's remaining [Units.dat - Transport Space Provided](ref:eud-660988).
- By default, Shuttle (`69`), Dropship (`11`) and Overlord (`42`) all carry `255` in [Units.dat - Transport Space Required](ref:eud-664410), blocking them from boarding any transport.
- Setting just Shuttle and Dropship to `4` makes every tier pack cleanly at `8/8`: four Zealots (`2` each) per Shuttle, two Shuttles (`4` each) per Dropship, and two Dropships (`4` each) inside the Overlord.
- Because the Overlord (`42`) has a dedicated check for Ventral Sacs (upgrade `24`) in [SC Upgrades Researched (0-45)](ref:game-e1c0), enabling it alongside [SC Upgrades Available (0-45)](ref:game-df98) is required for the third tier to load. The showcase also enables movement upgrades (`26`, `34`, `37`) and Protoss Ground Weapons +3 (`13`) for crisp pacing.

```eps
// Core 2-byte static write + Overlord Ventral Sacs (24) and speed upgrades
bwrite(SPACE_REQUIRED_BASE + SHUTTLE_UID,  4); // 255 -> 4
bwrite(SPACE_REQUIRED_BASE + DROPSHIP_UID, 4); // 255 -> 4

setUpgrade(player, UPG_VENTRAL_SACS,         1);
setUpgrade(player, UPG_PNEUMATIZED_CARAPACE, 1);
setUpgrade(player, UPG_LEG_ENHANCEMENTS,     1);
setUpgrade(player, UPG_GRAVITIC_DRIVE,       1);
```

### ② Stock board and unload orders handle the whole cascade
→ Concept card: [Current order](../../concepts/current-order.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

No custom cargo manipulation is needed — stock transport orders execute every pack and unpack tier.
- Each packing tier points the passenger's [Order Target Unit](ref:cunit-5c) to its carrier and writes order 92 ([Move/Enter Transport](ref:dat-orders-92)) to [Main Order ID](ref:cunit-4d) with [Main Order State](ref:cunit-4e) `0` and [Order Queue Timer](ref:cunit-85) `0`. Once loaded, bit `0x40` in [Status Flags](ref:cunit-dc) turns on.
- After all three tiers pack, the Overlord takes order 112 ([Move&Unload Unit (Transport)](ref:dat-orders-112)), flies solo for 55 ticks and drops the two Dropships.
- The outer Overlord remains aloft while the stage script fans out each emerged tier for 12 ticks and issues order 111 ([Unload Unit (Transport)](ref:dat-orders-111)) to unpack `2 → 4 → 16` in turn.

```eps
function orderBoard(passenger, transport) {
    if (!isAliveUnit(passenger) || !isAliveUnit(transport)) return 0;
    if (isInTransport(passenger)) return 1;
    dwwrite(passenger + 0x5C, transport);
    wwrite(passenger + 0x58, wread(transport + 0x28));
    wwrite(passenger + 0x5A, wread(transport + 0x2A));
    bwrite(passenger + 0x4E, 0);
    bwrite(passenger + 0x4D, ORDER_ENTER_TRANSPORT); // 92
    bwrite(passenger + 0x85, 0);
    return 1;
}
```

## Caveats
- **Modifying the space-required column affects every player's Shuttles and Dropships.** Call `restoreNestedTransport()` to put back the saved `255` values and upgrade levels once you no longer want nested boarding.
- **Overlord boarding requires Ventral Sacs (`24`).** Lowering the two space bytes alone leaves the final Dropship-into-Overlord step blocked.
- **Remove inner passengers before outer carriers when resetting nested ships.** Removing Zealots, then Shuttles, then Dropships, then Overlords ensures all transport slot links clear cleanly.
- **Keep table writes and order dispatch in synced code.** The demo's `[J]` and `[L]` keys read local [Virtual Key Array](ref:eud-596a18) input and relay commands synchronously through unused P7/P8 [Player Alliances](ref:game-e544) bits. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
