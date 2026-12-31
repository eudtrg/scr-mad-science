# Mid-Air Passenger Rescue Between Dropships

> Before a crippled lead Dropship explodes over open space, a failing unload syncs its hidden passengers' coordinates and bumping their generation tag severs death-link. Calling a transport then pulls the trailing empty Dropship in near the blast to pick them up mid-air and land them across the gap.

![Demo video](result/video.mp4)

## What the video shows
Two lanes cross open space with identical setups: a lead Dropship carrying 1 Siege Tank and 4 Marines, a trailing empty Dropship, two intercepting Scourges and an enemy Missile Turret on the far platform. The bottom HUD compares landed counts on both lanes.

- **Top lane (control)**: after the first Scourge hit, the lead Dropship only runs the failing unload while keeping its riders on its manifest. When the second Scourge destroys it, all 5 riders die with it (`0/5` landed).
- **Bottom lane (mid-air rescue)**: the trailing empty Dropship stays selected so its empty cargo slots are visible. Right after the first hit, rescue starts; 9–12 ticks after the lead explodes, the trailing ship scoops up the Tank and 4 Marines near the blast (`34–40px` X gap), lands `5/5` on the far platform and destroys the Turret. `[L]` replays.

## Concepts
```
 Lead Dropship takes first hit (HP ≤ 75, still alive) ── start rescue (0B DAT change, unit fields only)
        │
        ▼
 ① Failing unload (Order 111)  ── updates hidden riders' coords to the lead ship right before abort
        │
        ▼
 ② Generation +1 (+0xA5)       ── breaks (slot, gen) match on lead manifest → blocks co-death on blast
        │
        ▼
 ③ Detach + Order 96 call      ── clears Connected Unit & aboard bit → hidden riders call a healthy ship
        │
        ▼
 ④ Trailing ship loads (94)    ── records new generation tag on pickup, flies Order 112 to far platform
```

### ① Syncing hidden passenger coordinates via a failing unload
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md)

While riding inside a transport, each passenger's [Position X](ref:cunit-28) and [Position Y](ref:cunit-2a) stay back at its original boarding spot. Once the first Scourge drops the lead Dropship to half health (`≤ 75 HP`) while it is still alive, `startRescue()` begins.
- Repeatedly issuing order 111 ([Unload Unit (Transport)](ref:dat-orders-111)) over open space always fails placement, yet right before aborting the engine copies the ship's current position onto each passenger.
- Once a passenger's coordinates sit within `16px` of the lead ship, it advances to release. Because EUD cannot directly overwrite another transport's cargo manifest, syncing coordinates first prepares the hidden unit for a stock pickup at the crash site.

```eps
function releaseRider(p) {
    var counter = bread(p + 0xA5);
    bwrite(p + 0xA5, (counter + 1) & 0x1F); // Uniqueness Identifier +1: breaks lead manifest match
}

function callTransport(p, x, y) {
    dwwrite(p + 0x80, 0);                        // clear Connected Unit
    dwwrite(p + 0xDC, dwread(p + 0xDC) & 0xFFFFFFBF); // clear aboard bit (0x40)
    dwwrite(p + 0x5C, 0);
    wwrite(p + 0x58, x); wwrite(p + 0x5A, y);    // far-platform landing coords
    bwrite(p + 0x4D, ORD_CALL_TRANSPORT);        // Order 96
    bwrite(p + 0x4E, 0); bwrite(p + 0x85, 0);
}
```

### ② Bumping the generation tag to sever co-death
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

A transport's passenger manifest stores each rider as a handle combining its slot index with its 5-bit [Uniqueness Identifier](ref:cunit-a5).
- When `releaseRider()` increments [Uniqueness Identifier](ref:cunit-a5) by `1`, the lead Dropship no longer matches that rider when the second Scourge kills it, skipping the co-death pass for that passenger.
- Each rider stays alive in the hidden list with its original unit slot, HP and Tank turret link ([Sub Unit](ref:cunit-70)) intact.

### ③ Calling the healthy trailing transport for a stock mid-air pickup
→ Concept card: [Current order](../../concepts/current-order.md)

`callTransport()` zeroes [Connected Unit](ref:cunit-80), clears the aboard flag (`0x40`) in [Status Flags](ref:cunit-dc), writes the landing spot to [Order Target X](ref:cunit-58) and [Order Target Y](ref:cunit-5a), and issues order 96 ([Load Unit (Unknown)](ref:dat-orders-96)).
- Hidden units normally tick orders every ninth frame, so `stepWaiting()` zeroes [Order Queue Timer](ref:cunit-85) each tick for brisk pickup.
- During general candidate search, the engine checks displayed HP (at least `112` for a stock `150 HP` Dropship, rounded up against `floor(150×3/4)`), loadability, current order (such as `94` or `111`) and an earlier priority check for ships already targeting the rider. Skipping the damaged unloading lead, it dispatches the healthy trailing Dropship on order 94 ([Load Unit (Mobile Transport)](ref:dat-orders-94)) to scoop up all five riders under their new generation tags and deliver them via order 112 ([Move&Unload Unit (Transport)](ref:dat-orders-112)).

```eps
function stepWaiting(j) {
    for (var i = 0; i < SEATS; i++) {
        var k = j * SEATS + i;
        var p = waiting[k];
        if (p == 0 || isAlive(p) == 0) { waiting[k] = 0; continue; }
        if (dwread(p + 0x80) != 0) { waiting[k] = 0; boarded[j] += 1; continue; } // picked up
        if (bread(p + 0x4D) != ORD_CALL_TRANSPORT) callTransport(p, jobX[j], jobY[j]);
        bwrite(p + 0x85, 0);
    }
}
```

## Caveats
- **Start rescue before the lead Dropship dies.** Once a ship has already exploded or dies in a single hit, there is no window left to sync passenger coordinates via a failing unload.
- **Confirm a healthy allied transport exists before detaching.** `findRescueShip()` only releases riders when another friendly unit with nonzero [Units.dat - Transport Space Provided](ref:eud-660988) has current [HP](ref:cunit-08) at least three-quarters of [Units.dat - Max HP](ref:eud-662350).
- **Bumping the generation tag drops existing control groups.** Incrementing [Uniqueness Identifier](ref:cunit-a5) saves the rider from co-death, but invalidates any prior Ctrl-group bindings pointing to it.
- **No DAT tables are modified, yet per-unit writes must stay in synced code.** The demo's `[L]` replay reads local keys from [Virtual Key Array](ref:eud-596a18) for single-player viewing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
