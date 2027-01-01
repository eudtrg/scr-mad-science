# Infested Command Center That Prints Defense Towers

> An Infested Command Center trains Sunken and Spore Colonies through its five-slot queue and spawns each finished tower on open ground around it. After lifting off and landing outside an enemy base, it prints more towers on the new front.

![Demo video](result/video.mp4)

## What the video shows
On a desert stage, a Hatchery sits on the left, an Infested Command Center sits on the right, and an enemy Hydralisk Den stands further east with no Drones anywhere. The bottom HUD displays the active queue count, finished towers and remaining attackers.

- **Hatchery contrast**: given the same morph buttons and anti-morph parking, the Hatchery fills all five queue slots yet spawns no training unit through tick 642.
- **First front production and defense**: the Infested Command Center queues five towers and ejects three Sunken and two Spore Colonies around itself. Once three towers finish (or early via `[J]`), 16 Zerglings and 6 Mutalisks attack and the fresh towers clear them out.
- **Relocation and second print**: the Infested Command Center lifts off, flies east to land in front of the enemy Hydralisk Den, prints three more towers and destroys the Den. `[L]` resets the stage.

## Concepts
```
 ① Morph buttons    ── wire Sunken/Spore morph entries in [s_button Offset] to fill the 5-slot queue
        │
        ▼
 ② Anti-morph park  ── park idle main order at 43 with timer 8 (release for 1 tick every 150-frame deal)
        │
        ▼
 ③ Train job        ── start secondary order 38 (Train) · only Infested CC (130) passes the Zerg check
        │
        ▼
 ④ Eject & console  ── clear building/creep flags on both towers, swap front slot to Cocoon (59) for HUD
```

### ① Queuing via morph buttons while blocking self-morph
→ Concept card: [Command card](../../concepts/button-set.md) · [Requirement table](../../concepts/unit-reqs.md)

The Zerg building-morph button action pushes the chosen target into the five-slot [Build Queue 1](ref:cunit-98) and spends its resources. It then assigns order 43 ([Building Morph](ref:dat-orders-43)) to the building, skipping that step if [Main Order ID](ref:cunit-4d) is already `43`.
- Parking a grounded idle factory on [Main Order ID](ref:cunit-4d) `43` while holding [Order Queue Timer](ref:cunit-85) at `8` every frame prevents the self-morph tick from ever running, so each click simply appends to the five-slot queue.
- Every 150 frames on [Game Frame Counter](ref:game-14c), the engine redistributes order timers across all units and assigns `0` to one in eight. On the frame before redistribution (`frame % 150 == 7`), `beginFrame()` sets `dealing = 1` and writes `0` (always refused) to [Units.dat - Dat Requirement Offset](ref:eud-660a70) for both towers. Then `feed()` replaces the parked order `43` with [Nothing 2 (Normal)](ref:dat-orders-23). On the next frame, `beginFrame()` clears the flag and restores the requirements, and `feed()` restores order `43` on idle, grounded buildings.
- Outside that frame, both towers point to the grounded-only entry (`0xFF05, 0xFFFF`) inside [Unit Reqs data](ref:eud-514178) so a flying factory cannot queue orders in midair.

```eps
function beginFrame() {
    if (dwread(GAME_FRAME) % DEAL_EVERY == DEAL_NEXT) {
        dealing = 1;
        wwrite(REQ_START + UID_SUNKEN * 2, REQ_NEVER);
        wwrite(REQ_START + UID_SPORE * 2, REQ_NEVER);
    } else if (dealing != 0) {
        dealing = 0;
        wwrite(REQ_START + UID_SUNKEN * 2, towerList);
        wwrite(REQ_START + UID_SPORE * 2, towerList);
        SetMemoryX(CARD_SHOWN, SetTo, 0xFFFF, 0xFFFF);
    }
}
```

### ② Why only the Infested Command Center runs the queue
→ Concept card: [Build queue](../../concepts/build-queue.md)

Once work sits in the queue on a grounded building ([Status Flags](ref:cunit-dc) `0x02`), `feed()` zeroes [Secondary Order State](ref:cunit-e2) and starts [Secondary Order ID](ref:cunit-a6) `38` ([Train (Normal)](ref:dat-orders-38)).
- Secondary order 38 rejects ordinary Zerg buildings in its race check, making the Infested Command Center (`130`) the sole Zerg building allowed to run a training queue. A Hatchery (`131`) with the exact same buttons and parking code fills five slots and never creates [Unit beingBuilt](ref:cunit-ec).
- At map start, `openTower()` clears both the Building bit (`0x00001`) and Requires Creep bit (`0x20000`) in [Units.dat - Advanced Flags](ref:eud-664080) for Sunken (`146`) and Spore (`144`) Colonies. Without the Building bit, the training job hides each growing tower and places it on free ground around the factory on completion like any trained unit.
- Both towers also switch [Units.dat - Computer Init Action](ref:eud-662ea0) and [Units.dat - Human Init Action](ref:eud-662268) to order 18 ([Guard (Building)](ref:dat-orders-18)) so they open fire as soon as they appear.

```eps
function openTower(uid) {
    dwwrite(UNIT_FLAGS + uid * 4, dwread(UNIT_FLAGS + uid * 4) & (0xFFFFFFFF - IS_BUILDING - NEEDS_CREEP));
    bwrite(COMPUTER_ORDER + uid, ORD_GUARD);
    bwrite(HUMAN_ORDER + uid, ORD_GUARD);
    wwrite(REQ_START + uid * 2, towerList);
}
```

### ③ Showing the queue in the console with a Cocoon icon
The status console only draws the five-slot queue, progress bar and cancel button when the front entry ([Build Queue 1](ref:cunit-98) + [Build Queue Slot](ref:cunit-a4)) holds a unit ID of `105` or below.
- Secondary order 38 reads that front ID only once, when it creates [Unit beingBuilt](ref:cunit-ec). Once training has started, `showQueue()` overwrites the front slot with Cocoon (`59`) and refreshes [Current Button Set](ref:eud-68c14c) with `0xFFFF`, showing the full five-slot gauge while the real tower keeps growing.
- On the handoff tick between towers, clearing [Selection Status Refresh Flag](ref:eud-59723c) holds the previous panel so the UI does not flicker.

```eps
function showQueue(u, refused) {
    if (isAlive(u) == 0 || hasWork(u) == 0) return;
    var front = u + 0x98 + bread(u + 0xA4) * 2;
    if (wread(front) <= LAST_MOVABLE) return;
    if (dwread(u + 0xEC) != 0 || refused != 0) {
        wwrite(front, UID_COCOON);
        SetMemoryX(CARD_SHOWN, SetTo, 0xFFFF, 0xFFFF);
    } else dwwrite(PANE_DRAW, 0);
}
```

## Caveats
- **Global flags and init orders on Sunken and Spore apply across the whole map.** Clearing the Building and Requires Creep bits and changing the standing order at map start affects every player and every existing or new tower of those two types.
- **The showcase tunes pacing and combat stats for the clip.** [Units.dat - Build Time](ref:eud-660428) is `16` frames for both towers, Sunken [Weapons.dat - Cooldown](ref:eud-656fb8) is `18` with enemy-only splash radius `40` via [Weapons.dat - Effect](ref:eud-6566f8), Zerglings and Mutalisks spawn with `20` and `15` HP, and flight speed plus [Flingy.dat - Halt Distance](ref:eud-6c9930) are boosted for the move.
- **Do not set a rally point on the Infested Command Center.** Finished Sunken and Spore Colonies cannot walk, so avoid issuing rally moves to them.
- **Run command-card, requirement and queue updates in synced code.** Changes to [s_button Offset](ref:eud-5187e8), requirement offsets and `feed()` must execute on the same frame for every player; the demo's `[J]` and `[L]` hotkeys read local keys from [Virtual Key Array](ref:eud-596a18) for single-player viewing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
