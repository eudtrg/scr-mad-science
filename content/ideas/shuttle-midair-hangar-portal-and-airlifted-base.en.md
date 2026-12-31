# Transports Carrying Carriers, Capital Ships and Mines

> Patching four transport-space bytes and one Spider Mine interruptible byte lets a Shuttle carry three Carriers and a Dropship carry eight capital ships or eight live Spider Mines. Boarding Carriers makes returning Interceptors enter the hangar in midair and launch again where the Shuttle unloads.

![Demo video](result/video.mp4)

## What the video shows
A twin-island Jungle arena split by a two-tile strait. The bottom HUD tracks loaded cargo, hangar counts and enemy kills while hotkeys switch between the three acts.

- `[H]` **Carrier hangar portal**: on the west island, three Carriers holding 24 Interceptors launch up to 17 against a bait Ultralisk, then all three board one Shuttle. While the Shuttle crosses east, 16 Interceptors return to bring the hangar total back to 24, and once unloaded on the east island the three Carriers launch 16 or more Interceptors onto the enemy base.
- `[J]` **Capital armada pocket drop**: a single Dropship loads all four Battlecruisers and four Guardians on the west island (up to 8 ships inside) and drops the fleet over the east base.
- `[K]` **Spider Mine carpet drop**: a Dropship scoops eight live Spider Mines from the west island, drops all eight along the east shore, and the enemy squad marches straight into the minefield.
- `[L]` **Reset** / `[O]` **Restore toggle**: rebuilds the active scene or restores the five patched bytes back to stock values.

## Concepts
```
 ① Patch 5 DAT bytes
    Units.dat - Transport Space Required: Carrier=2, Battlecruiser=1, Guardian=1, Mine=1
    Orders.dat - Can Be Interrupted:      Order 20 (Spider Mine idle)=1
         │
         ▼ stock load orders (92/94) work directly
 ② Shuttle + 3 Carriers ── launched Interceptors still return to the boarded host → hangar refills → deploy east
 ③ Dropship + 8 ships   ── 4 Battlecruisers + 4 Guardians fill 8/8 slots in one airlift
 ④ Dropship + 8 mines   ── interruptible Order 20 lets live mines board and carpet-drop
```

### ① Four transport-space bytes — unlock air capital ships and mines
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md)

In the stock game, [Units.dat - Transport Space Required](ref:eud-664410) is set to `255` for Carrier (`72`), Battlecruiser (`12`), Guardian (`44`) and Spider Mine (`13`), locking them out of 8-slot transports. Writing `2`, `1`, `1` and `1` to those four bytes opens stock [Move/Enter Transport](ref:dat-orders-92) and [Load Unit (Mobile Transport)](ref:dat-orders-94) immediately.
- Three Carriers use `2 × 3 = 6` slots inside one Shuttle, while four Battlecruisers and four Guardians fill `1 × 8 = 8` slots inside one Dropship.
- The engine tracks loaded cargo through bit `0x40` of [Status Flags](ref:cunit-dc) and [Connected Unit](ref:cunit-80), so no per-frame cargo script is needed in flight.

```eps
// 4 transport-space bytes + 1 Spider Mine Order 20 interruptible byte (tech.eps)
const PATCH_UIDS   = [72, 12, 44, 13];  // Carrier, Battlecruiser, Guardian, Spider Mine
const PATCH_VALUES = [2,  1,  1,  1];

function enableTransportSpacePatch() {
    for (var j = 0; j < 4; j++) {
        bwrite(SPACE_REQ_BASE + PATCH_UIDS[j], PATCH_VALUES[j]); // 0x664410
    }
    bwrite(ORDER_INTERR_BASE + ORDER_VULTURE_MINE, 1);           // 0x665040 + 20
}
```

### ② Interceptors returning to a boarded Carrier — refilling in transit
When a Carrier boards a transport it is hidden from the map, yet Interceptors already outside keep their link to the host. Each returning Interceptor decrements [Carrier/Reaver - Out Hangar Count](ref:cunit-c9) and increments [Carrier/Reaver - In Hangar Count](ref:cunit-c8).
- In the demo, up to 17 Interceptors deploy before boarding; 16 return after all three Carriers are inside to bring the hangar total to 24.
- Once the Shuttle unloads the three Carriers on the east island, those refilled Interceptors launch from the new drop zone to hit the enemy base.

### ③ The fifth byte for Spider Mines — interruptible Order 20
→ Concept card: [Current order](../../concepts/current-order.md)

An idle Spider Mine sits in [Script (Spider Mine)](ref:dat-orders-20) inside [Main Order ID](ref:cunit-4d), where [Orders.dat - Can Be Interrupted](ref:eud-665040) is `0` in stock data, so load orders are rejected. Flipping that one byte to `1` lets live Spider Mines switch into a boarding order.
- In Scene 3, once the player starts loading the first mine, the stage script issues [Move/Enter Transport](ref:dat-orders-92) to the other seven mines with periodic retries, tops up Dropship HP during the drop, and moves the east enemy squad across the drop zone.

```eps
// Issue stock Order 92 (Enter Transport) to a live Spider Mine (tech.eps)
function orderBoard(passenger, transport) {
    if (!isAlive(passenger) || !isAlive(transport)) return 0;
    if ((dwread(passenger + 0xDC) & STATUS_BURROWED) != 0) return 0;
    dwwrite(passenger + 0x5C, transport);           // Order Target Unit
    wwrite(passenger + 0x58, wread(transport + 0x28));
    wwrite(passenger + 0x5A, wread(transport + 0x2A));
    bwrite(passenger + 0x4E, 0);
    bwrite(passenger + 0x4D, ORDER_ENTER_TRANS);    // 92
    bwrite(passenger + 0x85, 0);
    return 1;
}
```

## Caveats
- **The five global DAT bytes apply to every player.** Space requirements for those four units and Order 20's interrupt flag affect everyone in the match, so call `restoreTransportSpacePatch()` to put `255` and `0` back when done.
- **Do not board burrowed Spider Mines.** Check that the burrow bit (`0x10`) in [Status Flags](ref:cunit-dc) is clear before giving the enter-transport order, as `orderBoard()` does.
- **Stick to unit IDs 105 and below for transport slots.** Carrier (`72`), Battlecruiser (`12`), Guardian (`44`) and Spider Mine (`13`) all load, display and unload cleanly in this demo.
- **The demo's scene hotkeys read local keys.** `[H]`, `[J]`, `[K]`, `[L]` and `[O]` read [Virtual Key Array](ref:eud-596a18) directly for single-player testing. In multiplayer, apply the five-byte patch and load orders in synced code on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
