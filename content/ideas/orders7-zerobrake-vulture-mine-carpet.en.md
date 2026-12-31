# Vultures That Lay a Spider Mine Carpet at Full Speed

> Opening Shift-queueing and clearing the stop-on-arrival flag for Spider Mines—while zeroing the order timer and enabling unit pass-through—lets a Vulture squad drop three rows of mines at near top speed without slowing down.

![Demo video](result/video.mp4)

## What the video shows
Two lanes on a snow map hold 9 Vultures (30 HP, 3 mines each) chased by 30 Zealots (15 HP, 0 shields) and 6 Goliaths (30 HP). Both lanes receive the exact same relative clicks: a short right-click move followed by Shift-queued clicks for three mines and an exit point. The bottom HUD shows laid mines, surviving Vultures and remaining chasers.

- `[J]` **Upper lane (Shift queue only)**: Stop on Arrival stays enabled. Vultures brake and tangle mid-lay, dropping only 6 mines with 1 of 9 Vultures surviving.
- `[K]` **Lower lane (non-stop mine carpet)**: Stop on Arrival is cleared alongside `keepRolling()`. All 9 Vultures lay all 27 mines with 0 mid-lay stops and clear the lane by tick 118, while the 36 chasers run into the minefield and are wiped out by tick 250.
- `[L]` replays both lanes back to back.

## Concepts
```
 Short right-click move ──▶ Shift + Mine 1 ──▶ Shift + Mine 2 ──▶ Shift + Mine 3 ──▶ Shift + Exit move
     │
     ▼ On setting each move target, engine reads Stop on Arrival of the next queued order
 ① Queue + no brake  ── Orders.dat[Place Spider Mine]: Can Be Queued = 1, Stop on Arrival = 0
     │                  next queued order requests no full stop, so arrival braking is skipped
     ▼
 ② Per-tick check    ── keep Order Queue Timer = 0 (skips stock 9-tick wait; drops within 20 px)
     │
     ▼
 ③ Pass fresh mines  ── set Status Flags 0x00800000 so newly spawned mines never block the squad
```

### ① Opening the queue and clearing arrival braking — skips deceleration
→ Concept card: [Current order](../../concepts/current-order.md) · [Flingy](../../concepts/flingy.md)

Whenever a unit starts a movement leg, the engine inspects the next order in its queue to decide whether to brake before arriving. In stock data, [Place Spider Mine](ref:dat-orders-132) cannot be Shift-queued and requests a full stop on arrival, forcing Vultures to brake at every mine spot.
- Setting [Orders.dat - Can Be Queued](ref:eud-665700) to `1` and [Orders.dat - Highlight Button](ref:eud-664ec0) to `230` admits Spider Mines into the standard 8-order Shift queue.
- Clearing [Orders.dat - Stop on Arrival](ref:eud-665100) to `0` stops the engine from flagging arrival deceleration whenever the next queued order is a mine drop.
- Because the very first move departs before any queue exists, lead with a short right-click move and Shift-queue the three mines and exit behind it so all three mine legs run without braking.

```eps
const ORD_MINE = 132;  // Place Spider Mine

function allowQueue() {
    bwrite(0x665700 + ORD_MINE, 1);        // Can Be Queued = 1
    wwrite(0x664EC0 + ORD_MINE * 2, 230);  // Highlight Button
}

function brakeAtMines(yes) {
    bwrite(0x665100 + ORD_MINE, yes);      // Stop on Arrival (0 = skip braking)
}
```

### ② Clearing the 9-tick wait and enabling pass-through — smooth drops at speed
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

Without braking, a fast [Terran Vulture](ref:dat-units-2) can overshoot its drop coordinate or get wedged behind a freshly dropped [Spider Mine](ref:dat-units-13). Calling `keepRolling()` every frame solves both.
- Stock mine placement only checks the 20-pixel distance threshold every 9 ticks. Keeping [Order Queue Timer](ref:cunit-85) at `0` whenever [Main Order ID](ref:cunit-4d) is [Place Spider Mine](ref:dat-orders-132)—or [Ignore (Normal)](ref:dat-orders-6) with a non-zero [Order Queue Count](ref:cunit-84)—forces a distance check every frame and transitions immediately to the next leg.
- Once within 20 pixels, the mine spawns toward the target point and can block units before burrowing in. Turning on the unit pass-through bit (`0x00800000`) in [Status Flags](ref:cunit-dc) lets Vultures glide straight over it.
- With all four pieces active on the lower lane, minimum [Move Speed](ref:cunit-3c) across the window from 6 ticks before through 5 ticks after each detected drop stays at `1607` (about 94.1% of peak speed) as every Vulture empties all three [Vulture - Spider Mines](ref:cunit-c0).

```eps
function keepRolling(vulture) {
    dwwrite(vulture + 0xDC, dwread(vulture + 0xDC) | 0x00800000); // unit pass-through bit
    var o = bread(vulture + 0x4D);
    if (o == 132) bwrite(vulture + 0x85, 0);                      // mine order: check every tick
    else if (o == 6 && bread(vulture + 0x84) != 0) bwrite(vulture + 0x85, 0);
}
```

## Caveats
- **The stop-on-arrival byte alone is not enough.** Queueing, clearing Stop on Arrival, zeroing the order timer every tick and enabling pass-through all work together to keep the squad moving cleanly.
- **No-brake travel applies only to legs followed by a queued order.** Initial acceleration from rest and arrival at the final unqueued waypoint still follow normal acceleration and stopping.
- **The three `Orders.dat` fields apply to every Vulture on the map.** Leaving `brakeAtMines(0)` set disables arrival braking for all queued Spider Mine orders map-wide.
- **Pass-through lets Vultures overlap other ground units too.** Clear bit `0x00800000` once the squad leaves the mine-laying zone if normal collision should resume.
- **In multiplayer every player runs this on the same frame.** The demo's `[J]`, `[K]` and `[L]` keys read [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
