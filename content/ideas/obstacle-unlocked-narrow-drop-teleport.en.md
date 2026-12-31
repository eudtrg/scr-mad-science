# Drop Teleport Across a River Unlocked by a Blocker

> Over an empty 1-tile dike an Overlord fails to unload Ultralisks, yet once a single Zergling blocks the drop tile beneath it, retrying Unload skips the early terrain abort and lands both Ultralisks one after another across a 2-tile river on the mainland.

![Demo video](result/video.mp4)

## What the video shows
Twin mirror-symmetric U-peninsulas on Jungle terrain link each mainland to a 1-tile (`32px`) dike across a 2-tile (`64px`) blue river via a bottom 1-tile neck. Both Overlords carry two Ultralisks over their dikes, while the bottom HUD reports boarding and mainland counts.

- **Step 1 (left empty dike)**: with the left Zergling waiting at the bridge entrance, clicking Unload All on the left Overlord aborts immediately with `0/2` dropped.
- **Step 2 (right blocked dike)**: with a Zergling already standing beneath the right Overlord on the 1-tile dike, Unload All lands `2/2` Ultralisks one by one across the 2-tile river onto the right mainland.
- **Step 3 (left blocker moves in)**: the waiting left Zergling runs around the U-neck onto the left 1-tile dike; retrying Unload All now lands `2/2` Ultralisks across the river onto the left mainland. `[L]` resets the stage.

## Concepts
```
 Stock unload placement (0 bytes of rules or DAT modified)
   Check center drop box under Overlord (Ultralisk width 38px)
        │
        ├─ ① No unit underneath ──▶ terrain fit fails (32px dike < 38px) ──▶ early abort (0/2)
        │
        └─ ② Zergling overlaps  ──▶ skips terrain-only early abort ──▶ enters -128..+127px spiral search
                                                                           │
                                                                           ▼ same walkable region via U-neck
                                                        lands across 2-tile river one by one (15-tick delay)
```

### ① How a unit collision unlocks the spiral search
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md) · [Unit collision boxes and building footprints](../../concepts/collision-box.md)

Not a single byte of game rules, unit flags or terrain data is modified — this runs purely on stock drop placement. When a flying transport runs order 111 ([Unload Unit (Transport)](ref:dat-orders-111)) or order 112 ([Move&Unload Unit (Transport)](ref:dat-orders-112)) for a ground passenger, the engine first tests the center drop box beneath the transport.
- An Ultralisk's stock collision box is `38px` wide (`19` left, `18` right, `16` top, `15` bottom), wider than the `32px` 1-tile dike.
- When no ground unit blocks the center box, the engine checks map bounds, airborne status, terrain fit and call flags, and aborts without searching around if the tile cannot hold the unit.
- When a Zergling (`8` left, `7` right, `4` top, `11` bottom) overlaps that center box, the engine skips the terrain-only early abort and jumps straight into its surrounding spiral search.

```eps
// Read-only check: whether Zergling z overlaps the Ultralisk drop box beneath Overlord ovl
function isZerglingBlockingDrop(ovl, zl) {
    if (!isAliveUnit(ovl) || !isActiveOnGround(zl)) return 0;
    const ox = getXRaw(ovl); const oy = getYRaw(ovl);
    const zx = getXRaw(zl);  const zy = getYRaw(zl);
    if (zx + ZL_R < ox - ULTRA_L || zx - ZL_L > ox + ULTRA_R) return 0;
    if (zy + ZL_B < oy - ULTRA_T || zy - ZL_T > oy + ULTRA_B) return 0;
    return 1;
}
```

### ② The `-128..+127px` spiral window and shared walkable region
→ Concept card: [Current order](../../concepts/current-order.md)

Once the spiral search opens, the engine scans outward inside a `−128..+127px` window around the center, testing each candidate for collision, terrain fit and walkable region reachability.
- Because the bottom 1-tile U-neck joins the narrow dike to the wide mainland in the same walkable region group, free ground across the 2-tile (`64px`) river qualifies as a valid landing spot.
- Unlike a grounded Bunker's batch unload, a mobile transport sets a cooldown of `15` on [Main Order Timer](ref:cunit-54) after each dropped unit. Both Ultralisks therefore land one after another across the river rather than on the same tick.

```eps
// Stage observer: read-only inspection of unload orders (111/112) and in-transport bit (0x40)
function isInTransport(u) {
    if (!isAliveUnit(u)) return 0;
    if ((dwread(u + 0xDC) & STATUS_IN_TRANSPORT) != 0) return 1;
    return 0;
}

function isUnloadOrder(ord) {
    if (ord == ORD_UNLOAD || ord == ORD_MOVE_UNLOAD) return 1;
    return 0;
}
```

## Caveats
- **Drop rules and DAT changes are 0 bytes; the demo map uses EUD only for telemetry and UI.** The drop teleport itself runs on stock terrain and Ventral Sacs (`24` in [SC Upgrades Researched (0-45)](ref:game-e1c0)), while the stage scripts use EUD strictly for metrics, dynamic locations, HUD text and `[L]` reset.
- **The far ground must share a walkable region and sit within `−128..+127px`.** Disconnected islands, gaps wider than the search window, or blocked landing tiles still make the spiral fail.
- **Re-issue Unload after moving the blocker in, and expect per-unit cooldowns.** Walking a unit under the ship does not drop cargo automatically, and mobile transports wait `15` ticks on [Main Order Timer](ref:cunit-54) between passengers.
- **The demo's `[L]` reset hotkey reads local input for single-player viewing.** Polling [Virtual Key Array](ref:eud-596a18) is purely for the standalone showcase. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
