# Orbital Terran Bases That Crush Armies on Touchdown

> Entering the Land order mid-state skips ground checks and slow descent, while a single-frame truce and immobile right-click flag right before touchdown make the engine crush enemies underneath. Eight Terran buildings slam down and start training troops.

![Demo video](result/video.mp4)

## What the video shows
Identical red Zerg armies of Ultralisks and Hydralisks march into twin left and right arenas as Command Centers drop 640 pixels in 40 frames onto both. The bottom HUD shows the right-side landing count (`{}/8`) and total enemy drop count recorded on touchdown frames.

- **Left arena (no-truce control)**: the immobile right-click flag runs for one tick while enemies stay hostile. The Command Center touches ground for one tick, bounces straight back into the sky, and all 40 left-side Zerg survive.
- **Right arena (1-frame truce)**: the first Command Center crushes five Ultralisks and locks down, followed every 8 frames by seven more Barracks, Factories and Starports (`60` lost across touchdowns, `8/8` landed). Six frames after each touchdown the seven follow-up buildings queue troops via real train commands, and the Command Center queues SCVs last to sweep the arena. `[L]` restarts.

## Concepts
```
 ① Forced slam (Order 71, state 2) ── skips state 1 (ground check & slow speed), falls 640px at 16px/tick
        │
        ▼ state 3 + legs signal (0x10) + within 16px of target (next frame = touchdown)
 ② Open 1-frame window             ── target Right-click Action → 3 (immobile) · 1-tick foe→me truce
        │
        ▼ Engine touchdown sequence
 ③ Set grounded bit (0x02) → crush immobile allies underneath → check blockers (stay or lift via Order 72)
        │
        ▼ Restore on the very next frame + issue stock QueueGameCommand train packets on landed bases
```

### ① Entering Land order at state 2 — skipping ground checks and braking
→ Concept card: [Current order](../../concepts/current-order.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

In stock Terran landings, order 71 ([Land (Building)](ref:dat-orders-71)) runs its free-ground check and descent speed cap inside [Main Order State](ref:cunit-4e) `1`.
- After spawning a flying building and moving it `640px` above the drop spot, `slam()` writes the landing coordinates to [Target Pos X](ref:cunit-10), [Next Movement Waypoint X](ref:cunit-18), [Next Target Waypoint X](ref:cunit-1c) and [Order Target X](ref:cunit-58), sets [Flingy Top Speed](ref:cunit-34) and [Flingy Acceleration](ref:cunit-48) to `4096` (`16px/tick`), and starts order `71` directly in [Main Order State](ref:cunit-4e) `2`.
- Skipping state `1` accepts an occupied landing pad and holds full meteor speed for the 40-frame fall while bit `0x1000` in [Status Flags](ref:cunit-dc) keeps the order uninterruptible.

```eps
function slam(u, owner, x, y, foe) {
    const goal = x + y * 65536;
    dwwrite(u + 0x10, goal); dwwrite(u + 0x18, goal);
    dwwrite(u + 0x1C, goal); dwwrite(u + 0x58, goal);
    bwrite(u + 0x23, FACE_SOUTH);
    dwwrite(u + 0x34, FALL_SPEED); wwrite(u + 0x48, FALL_SPEED);
    dwwrite(u + 0x4C, owner + ORDER_LAND * 256 + STEP_DESCEND * 65536); // state 2
    dwwrite(u + 0xDC, dwread(u + 0xDC) | FLAG_BUSY);
}
```

### ② The 1-frame touchdown window — engine order of operations
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md)

Once a descending building enters [Main Order State](ref:cunit-4e) `3`, raises the legs-deployed signal (`0x10` in [Order Signal](ref:cunit-4f)), and reaches within `16px` of the target [Position Y](ref:cunit-2a), the very next frame executes touchdown.
- Touchdown runs in a fixed order: **set grounded bit (`0x02`) and footprint position → process crushable units underneath → scan remaining blockers → issue order 72 ([Lift Off (Building)](ref:dat-orders-72)) if any blocker remains**.
- Movability checks both the grounded-building flag and effective [Units.dat - Right-click Action](ref:eud-662098). Stock Hydralisks and Ultralisks (`Right-click Action = 1`) are mobile and bypass both crushing and lift-off blocking if left untouched.
- For that single frame only, `stepWindow()` sets [Units.dat - Right-click Action](ref:eud-662098) to `3` (attack-only, immobile) on registered enemy types and sets [Player Alliances](ref:game-e544) `[foe * 12 + me]` to `1` so the foe views the builder as an ally. The crush pass then kills units underneath regardless of HP or invincibility, leaving no blocker behind; on the left arena without the truce, hostile immobile blockers remain and bounce the building back up on the next step.

```eps
function stepWindow(me) {
    closeWindow(me); // immediately restore previous frame's truce and right-click rows
    for (var i = 0; i < dropCount; i++) {
        if (isTouchingDown(dropUnit[i], dropY[i]) == 0) continue;
        windowOn = 1;
        var foe = dropFoe[i];
        if (foe < 8) { bwrite(ALLIANCE + foe * 12 + me, 1); truceOn[foe] = 1; }
    }
    if (windowOn != 0) {
        for (var t = 0; t < typeCount; t++) bwrite(RIGHT_CLICK + armyType[t], CANNOT_MOVE);
    }
}
```

### ③ Stock production packets right after landing
Because touchdown runs the normal footprint placement, every landed structure works as a full production base. In the stage, the seven follow-up structures send real `QueueGameCommand` select-and-train packets (`5` slots) `6` frames after touchdown (`TRAIN_LAG = 6`), and the first Command Center queues SCVs last once all eight buildings have landed and queued.

## Caveats
- **Crush eligibility depends on right-click action, armament and burrow state.** Stock Hydralisks and Ultralisks need [Units.dat - Right-click Action](ref:eud-662098) temporarily set to `3` to enter the crush/bounce checks, whereas non-hostile burrowed units use a separate crush path.
- **Restore the alliance row and right-click table on the very next frame.** Calling `closeWindow()` at the start of `stepWindow()` limits the override strictly to touchdown frames so normal combat is untouched.
- **Demo pacing compresses build times and survivor HP.** The showcase sets [Units.dat - Build Time](ref:eud-660428) to `10–24` frames for the four trained units, sets building [Units.dat - Armor](ref:eud-65fec8) to `40`, and caps surviving right-side enemies at `20` HP once all eight buildings stand.
- **Keep touchdown windows and alliance flips in synced code.** Every client must execute `stepWindow()` on the same frame so crushes and lift-offs stay identical; `[L]` restart reads local [Virtual Key Array](ref:eud-596a18) input. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
