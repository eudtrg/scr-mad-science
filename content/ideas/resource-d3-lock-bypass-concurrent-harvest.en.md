# Many Workers Harvesting One Resource Together

> Several workers mine one mineral patch at once with no waiting, and several enter one gas building at the same time. It can also work the other way: lock a resource, gather workers in line, and release them all at a moment of your choosing.

![Demo video](result/video.mp4)

## What the video shows
- `[J]` mineral contrast: on the left, 10 SCVs mine a stock mineral patch one at a time; on the right, 10 SCVs mine one patch at the same time.
- `[K]` gas contrast: SCVs enter the left Refinery one at a time, while 8 enter the right Refinery at once and haul gas. Even when the Refinery is destroyed while they are inside, all 8 come out alive.
- `[L]` seal and release: SCVs line up and wait in front of a locked mineral patch, and when the lock is lifted they all start mining again. When a nearly empty patch runs out, the workers move on to the next patch.

## Concepts
```
 Resource (minerals 176–178 · completed Refinery, Extractor, Assimilator)
   Resource - Is Being Harvested ── 0 allows entry · set to 1 on entry · subtract 1 on completion
   queue: resource → worker → worker …   (workers blocked and waiting)
        │
 ① Lock clearing       ── clear 1–0xFF to 0 every frame → many workers go in at once
        │                  also clears values that wrapped 0 → 0xFF from simultaneous finishes
        ▼
 ② Overlay-free wake   ── give a waiting worker Cycle Counter 7 + Maelstrom Timer 1
        │                  next frame's status-expiry step unlinks it and sends it straight to harvesting
        ▼
 ③ Seal gate           ── block with 0x7F to collect a queue, then clear to 0 and wake them in turn
```

### ① Lock clearing — lets many workers into one resource
→ Concept card: [Current order](../../concepts/current-order.md)

[Resource - Is Being Harvested](ref:cunit-d3) marks a resource as occupied. A worker can start harvesting only when this flag is `0`. The engine sets it to `1` on entry and subtracts `1` on completion. Waiting workers form a separate linked list.
- To allow overlapping harvests, clear any nonzero value each frame. If two workers finish in succession after the flag has been cleared, the byte wraps from `0` to `0xFF` and then drops to `0xFE`. Clear these values too so the next worker can enter.
- Gas harvesting ([Enter/Exit Gas Mine](ref:dat-orders-83)) has no separate single-occupant slot on the building. Clearing the lock each frame lets several workers stay inside at once. Each worker hides for 37 frames and waits another 18 frames per retry if the exit is blocked. In the demo all eight SCVs survive when the Refinery is destroyed during harvesting.
- On a frame where simultaneous finishes push the value to `2` or more, the finish step can unlink one waiter and fail to bring it in, leaving a worker that is in no queue at all. That worker is stuck at state `2` of the [Can Harvest Minerals](ref:dat-orders-86) or [Can Enter Gas Mine](ref:dat-orders-82) order, so reset its [Main Order State](ref:cunit-4e) to `0` on that frame to make it try again.

```eps
// Simultaneous-harvest resource resPtr: every frame
const d3 = bread(resPtr + 0xD3);            // Resource - Is Being Harvested
if (d3 != 0) {
    if (d3 >= 2) recoverOrphanWorkers(resPtr); // workers dropped from the line: back to state 0
    bwrite(resPtr + 0xD3, 0);               // clear 1–0xFF (including wrapped values)
}
if (dwread(resPtr + 0xD4) != 0) wakeQueuedWorkers(resPtr); // wake if the queue has a head
```

### ② Overlay-free wake — sends queued workers straight to harvesting
→ Concept card: [Status timers and disable checks](../../concepts/status-timers.md)

Workers already in the queue do not wake up by themselves when the lock goes to `0`.
- Writing [Cycle Counter](ref:cunit-122) `7` and [Maelstrom Timer](ref:cunit-124) `1` to a waiting worker makes the status-expiry step run before its main order on the next frame. Even with no Maelstrom overlay at all, for a worker it unlinks it from the queue, deletes the queued [Harvest 4 (Unknown)](ref:dat-orders-89) and enters harvesting right away, all in one go.
- Look for a queued worker at state `2` of [Can Harvest Minerals](ref:dat-orders-86) or [Can Enter Gas Mine](ref:dat-orders-82) whose harvest target is this resource. A [Worker - Is Harvesting](ref:cunit-ce) value of `0` means the worker is not actively harvesting. The worker’s cargo is tracked separately.
- The first worker to wake takes the lock (`1`) immediately, so wake only the first waiter that passes the guard, one per resource per frame. The rest wake in turn on later frames.
- Before waking, check that the worker's Maelstrom Timer, [Lockdown Timer](ref:cunit-117) and [Stasis Timer](ref:cunit-119) are all `0` and `0x400` (disabled) is off in [Status Flags](ref:cunit-dc). Touching a worker caught in a real Maelstrom would wipe out that effect.

```eps
// Wake only the first waiter w that passes the guard
if (bread(w + 0x124) != 0 || bread(w + 0x117) != 0 || bread(w + 0x119) != 0 ||
    (dwread(w + 0xDC) & 0x400) != 0) {
    // Maelstrom · Lockdown · Stasis · disabled: skip
} else {
    bwrite(w + 0x122, 7);   // Cycle Counter: status timers run next frame
    bwrite(w + 0x124, 1);   // Maelstrom Timer 1: only the expiry step runs, no overlay
    return 1;
}
```

### ③ Seal gate — collect them, then release them all
- Register a resource you want to seal in sealed mode, not simultaneous-harvest mode. Simultaneous-harvest mode clears the lock field every frame and would wipe out the seal value too.
- Write `0x7F` only when the lock is `0` and no registered worker is harvesting this resource. Check both conditions because the lock can read `0` during an active harvest. New arrivals then join the queue.
- To release, write `0` to the lock field, switch that resource to simultaneous-harvest mode, and wake the first waiter. From then on, ① and ② continue every frame until every queued worker is harvesting again.
- When a mineral patch runs out, workers move to the next patch as in stock behavior.

## Caveats
- **Do not pack too many workers into one area.** No DAT is changed, but shrinking worker collision size ([Units.dat - Unit Dimensions](ref:eud-6617c8)) or putting more than 100 workers into one 128×128-pixel area can overflow the pathfinding buffer and crash the game. Keep it to 32 or fewer per area.
- **Check the guard before waking.** If any of the Maelstrom, Lockdown or Stasis timers or the disabled bit is set, skip that worker.
- **Put dropped workers back on the same frame.** If you do not recover them on the frame the lock value reaches `2` or more, those workers stay stuck at state `2`.
- **Seal only when no worker is harvesting.** When a harvesting worker finishes, the lock drops only from `0x7F` to `0x7E`, and one waiter is unlinked from the queue and left stuck at state `2` unable to enter. Waking only the queue on release leaves that worker behind for good, so reset its state to `0` to free it.
- **Woken workers get a brief side effect.** For the first tick of the frame after a wake is armed, a manual command given to that worker can be dropped, and Cycle Counter `7` brings that worker's other 8-frame status timers forward by up to 7 frames.
