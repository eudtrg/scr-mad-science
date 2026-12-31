# A Tank Emerging from a Destroyed Factory's Ruins

> Hands a burning front Factory's half-built Tank pointer over to an idle rear Factory before collapse. The front building explodes without killing the Tank, progress keeps ticking, and the finished Tank spawns right on the rubble to clear the Hydralisks.

![Demo video](result/video.mp4)

## What the video shows
Left and right panels mirror the exact same setup: a front Factory building a Siege Tank, an idle rear Factory behind it, and four enemy Hydralisks firing on the front building. The bottom HUD prints each Tank's completion percentage and handover status.

- **Left stock Factory**: enemy Hydralisks bring down the front Factory, destroying the half-built Tank with it and refunding only its cost.
- **Right handover Factory**: once the front Factory drops to 33% of max HP (at 60% progress), the rear Factory takes over its Tank pointer. Even when the front Factory explodes at 82% progress, the Tank keeps counting down without interruption.
- **Birth in the ruins**: after the Hydralisks move toward the rear Factory, the Tank finishes and spawns dead center on the front Factory's rubble with its turret intact, then kills all four Hydralisks.
- `[L]` **Restart**: clears both panels and restarts from the opening layout.

## Concepts
```
 Front Factory (HP ≤ 33% max) ── Unit beingBuilt ──▶ [hidden Tank: original XY + remaining time]
        │
 ① Rear starts   ── queue same type (Tank) + Secondary Order 38 to start regular training
        │            └─ rear Factory spawns a fresh hidden Tank (waits up to 4 frames)
        ▼
 ② Pointer swap  ── rear ← old Tank / front ← fresh Tank
        │            └─ advance front queue slot + kill unpaid fresh Tank (Order 0)
        ▼
 ③ Finish on site ── front collapses, rear finishes countdown → Tank emerges at original spot
```

### ① A unit in production is a hidden real unit from frame one
→ Concept card: [Build queue](../../concepts/build-queue.md) · [Current order](../../concepts/current-order.md)

The moment a [Terran Factory](ref:dat-units-113) begins training, the engine allocates the real unit slot, hides it at the Factory's coordinates, and stores [Remaining Build Time](ref:cunit-ac) on the hidden unit itself. The Factory runs [Secondary Order ID](ref:cunit-a6) `38` ([Train (Normal)](ref:dat-orders-38)) and simply points [Unit beingBuilt](ref:cunit-ec) at that hidden unit while decrementing its timer.
- When a Factory is destroyed, death cleanup removes whichever unit its `Unit beingBuilt` points at on that frame.
- Moving that pointer to a rear Factory before the front one collapses lets the original Tank survive the explosion and keep counting down under the rear Factory's training tick.

### ② Starting regular training in back, then swapping pointers
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

Overwriting the rear pointer alone would leave the rear Factory out of its active training state. `stepGuards()` therefore performs a two-step handover.
- When the front Factory's [HP](ref:cunit-08) drops to 33% or less of [Units.dat - Max HP](ref:eud-662350) and the rear Factory is completed, landed and idle, `stepGuards()` writes the hidden unit's [Unit Type](ref:cunit-64) into the rear Factory's active [Build Queue 1](ref:cunit-98) slot (indexed by [Build Queue Slot](ref:cunit-a4)) and sets its secondary order to `38`.
- On the next frame, once the engine spawns a normal fresh hidden unit (`fresh`) in the rear Factory's `Unit beingBuilt`, both pointers trade places. If supply blocks startup for 4 frames, the rear queue slot resets to empty (`228`) and watching resumes.
- Right after the swap, the front Factory's current queue slot is cleared and `Build Queue Slot` advances by one so any later queued entries refund normally, while the unpaid `fresh` unit is removed by writing `0` to [Main Order State](ref:cunit-4e) and [Main Order ID](ref:cunit-4d) ([Die](ref:dat-orders-0)).

```eps
// Once the rear Factory spawns a fresh hidden unit, swap both Unit beingBuilt pointers
var fresh = dwread(b + 0xEC);               // rear Factory's Unit beingBuilt
if (fresh == 0) {
    age[i] += 1;
    if (age[i] >= START_LIMIT) {            // e.g. out of supply: revert after 4 frames
        wwrite(queueHead(b), NO_UNIT);
        phase[i] = WATCH;
    }
    continue;
}
dwwrite(b + 0xEC, old);                     // rear Factory inherits the original Tank
dwwrite(a + 0xEC, fresh);                   // front Factory receives the fresh shell
advanceQueue(a);                            // step front queue forward by one
removeUnpaid(fresh);                        // clear unpaid fresh unit via Order 0 (Die)
```

### ③ Spawning on the rubble and stage pacing adjustments
When build time reaches zero, the engine looks for open ground around the hidden Tank's own coordinates (where the front Factory originally stood). In the demo the Hydralisks advance toward the rear Factory before completion, so the Tank emerges at 0 px offset with its [Sub Unit](ref:cunit-70) turret attached.
- The handover module (`tech.eps`) changes no data tables. To fit the comparison cleanly into the clip, `stage.eps` tunes Tank [Units.dat - Build Time](ref:eud-660428) to `380` (starting at `246` remaining), front Factory HP to `780`, Hydralisk HP to `16` and spine damage to `20`, and Tank turret cooldown to `24`, queueing the Tank by code without a Machine Shop.

## Caveats
- **The engine's burn start differs slightly from a raw 33% check.** The engine starts burning Terran buildings when the rounded-up HP integer percentage is 33 or less (424 HP on a 1,250 HP Factory), whereas `isBurning()` checks raw `maxHP / 100 * 33` (412.5 HP). Raise the threshold slightly if handover must match the exact first flame frame.
- **Units blocking the rubble push the finished Tank aside.** If enemies or structures cover the front Factory's footprint at completion, the engine nudges the Tank onto nearby open tiles—and if no space exists around it, placement can fail.
- **An idle landed rear building and free supply are required.** The rear building must be finished, on the ground and idle, with enough supply for the engine to open the temporary `fresh` unit for one frame. This targets Terran and Protoss production buildings.
- **Run `stepGuards()` on the same frame for every player in multiplayer.** Production pointers and queues are synced state; only `[L]` reads local [Virtual Key Array](ref:eud-596a18) input for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
