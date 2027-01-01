# An Auto-Mining Refinery That Garrisons Three SCVs

> Gives the Refinery three transport slots and the Bunker UI, then hands SCVs arriving at its resource queue over to a transport boarding order. Mineral mining stays intact while up to three SCVs mine gas inside with portrait and Unload All controls.

![Demo video](result/video.mp4)

## What the video shows
Two Refineries (`#1` and `#2`) holding `2500` gas each sit beside a mineral patch. The bottom HUD shows each Refinery's crew (`/3`), multiplier (`0x`–`3x`) and remaining gas, while gas-tank markers underneath indicate active SCVs.

- **Mineral mining and right-click boarding**: the left SCV mines minerals normally. Of four SCVs sent to `#1`, three board on right-click (`3/3`) while the fourth stops outside. One SCV boards `#2` (`1/3`).
- **3× output and Bunker UI unloading**: every 12 ticks each garrisoned SCV pays 8 gas, so `#1` (3 SCVs, 144 gas over 6 cycles) mines at triple the rate of `#2` (1 SCV, 48 gas over 6 cycles). Clicking a portrait unloads one SCV (`3/3 → 2/3`), and Unload All releases the remaining two (`2/3 → 0/3`).
- **Enemy raid and early evacuation**: when three enemy Dragoons walk in from off-screen right, the alarm stops `#2`'s payout and unloads its crew so all five SCVs retreat to shelter. The Dragoons then destroy `#2`, exposing the Vespene Geyser with gas flow halted.

## Concepts
```
 ① Patch tables  ── 3 Refinery transport slots · copy Bunker panel/buttons (SCV right-click untouched)
        │
        ▼
 ② Queue handoff ── hold Resource - Is Being Harvested at 1 → arriving SCVs join the queue
        │           pop the first arrival and switch it to Move/Enter Transport (92)
        ▼
 ③ Count & pay   ── small center location Bring(Exactly, k) reads crew count
        │           every 12 ticks deduct 8×k from Resource Count and pay via SetResources
        ▼
 ④ Stock unload  ── Bunker portrait single-unload · Unload All (111) full release and evacuation
```

### ① Transport slots and Bunker UI — mineral harvesting stays untouched
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md) · [Command card](../../concepts/button-set.md)

Write `3` to Terran Refinery (`110`)'s [Units.dat - Transport Space Provided](ref:eud-660988), copy Terran Bunker (`125`)'s 12-byte [Unit Information](ref:eud-5193a0) and [s_button Offset](ref:eud-5187e8) entries onto Refinery (`110`), and write `0xFFFF` to [Current Button Set](ref:eud-68c14c) to refresh the command card.
- Because the SCV's [Units.dat - Right-click Action](ref:eud-662098) stays unchanged, mineral right-click mining keeps working normally and right-clicking a Refinery walks the SCV straight to its entrance.

```eps
function copyPanel(base) {
    for (var n = 0; n < 12; n += 4) dwwrite(base + 110 * 12 + n, dwread(base + 125 * 12 + n));
}
function install() {
    bwrite(0x660988 + 110, 3);      // Units.dat - Transport Space Provided
    copyPanel(0x5193A0);            // Unit Information (Bunker status panel)
    copyPanel(0x5187E8);            // s_button Offset (Bunker command card)
    wwrite(0x68C14C, 0xFFFF);       // refresh Current Button Set
}
```

### ② Occupancy lock and queue handoff — converts arriving SCVs into passengers
→ Concept card: [Current order](../../concepts/current-order.md)

Each tick, `arrivals(r)` holds the Refinery’s occupancy flag, [Resource - Is Being Harvested](ref:cunit-d3), at `1`. The engine treats the Refinery as busy, so arriving SCVs join the waiting queue. The function reads the queue head separately and passes the first SCV to the boarding routine.
- `board(r, w)` pops only that first worker, links the next waiting worker (`tail`) as the new head, points [Order Target Unit](ref:cunit-5c) to the Refinery, zeros [Main Order State](ref:cunit-4e) and [Order Queue Timer](ref:cunit-85), and sets [Main Order ID](ref:cunit-4d) to `92` ([Move/Enter Transport](ref:dat-orders-92)).
- Up to three SCVs board cleanly ([Connected Unit](ref:cunit-80) set to the Refinery and [Status Flags](ref:cunit-dc) `0x40` active), while a fourth SCV fails to board and stops outside in [Guard (Player)](ref:dat-orders-3).

```eps
function board(r, w) {
    if (!worker(w) || dwread(w + 0xD0) != r || dwread(w + 0xD4) != 0) return 0;
    var tail = dwread(w + 0xD8);
    if (tail && (!worker(tail) || dwread(tail + 0xD4) != w || dwread(tail + 0xD0) != r)) return 0;
    dwwrite(r + 0xD4, tail);
    if (tail) dwwrite(tail + 0xD4, 0);
    dwwrite(w + 0xD0, 0); dwwrite(w + 0xD4, 0); dwwrite(w + 0xD8, 0);
    dwwrite(w + 0x5C, r);           // Order Target Unit = Refinery
    bwrite(w + 0x4E, 0); bwrite(w + 0x85, 0);
    bwrite(w + 0x4D, 92);           // Main Order ID = Move/Enter Transport
    return 1;
}
```

### ③ Center-box crew count, 12-tick gas payout and stock unloading
Loaded SCVs share the Refinery's center coordinates, so a small location centered on each building reads crew count `k` via `Bring(P1, Exactly, 3/2/1/0, 7, loc)`.
- Every 12 ticks, `collect(r, k)` deducts `8 × k` (clamped to remaining gas) from [Resource - Resource Count](ref:cunit-d0) and adds it to [Player Gas](ref:game-30) via `SetResources`.
- The Bunker UI gives stock portrait and Unload All controls; on the raid alarm, `evacuate(r)` issues [Unload Unit (Transport)](ref:dat-orders-111) to release the crew and stops payouts.

```eps
function collect(r, k) {
    if (!k || k > 3) return 0;
    var rem = wread(r + 0xD0);      // Resource - Resource Count
    var gain = 8 * k;
    if (gain > rem) gain = rem;
    wwrite(r + 0xD0, rem - gain);
    SetResources(P1, Add, gain, Gas);
    return gain;
}
```

## Caveats
- **Global table edits apply to every Terran Refinery.** Writing [Units.dat - Transport Space Provided](ref:eud-660988), [Unit Information](ref:eud-5193a0) and [s_button Offset](ref:eud-5187e8) is shared across the map, so do not mix stock gas gathering on the same unit type.
- **Keep outside SCVs clear of the small center location.** `Bring` counts both loaded passengers and any outside SCVs overlapping that tiny area, so pair `Exactly` checks with a layout that keeps idle workers away from the center.
- **Gas payout comes from the map trigger every 12 ticks, not stock harvesting.** Deduct [Resource - Resource Count](ref:cunit-d0) and pay [Player Gas](ref:game-30) together, and stop payout immediately on evacuation or destruction.
- **Validate the completed Refinery and SCV before unlinking the queue.** Check [Status Flags](ref:cunit-dc) bit 0 (completed) and the friendly worker address first.
- **In multiplayer every client must run this on the same frame.** Transport capacity, boarding and payouts are all synced state, so never call them inside a local branch. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
