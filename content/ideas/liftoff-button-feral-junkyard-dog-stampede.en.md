# Terran Buildings That Stampede Wildly After Lift-Off

> Changing only the idle return order of four liftable Terran buildings to Junk Yard Dog leaves them calm while grounded. Once lifted off, they scatter on their own, pick a fresh wander path after Stop, and a landed Barracks even slides across the snow.

![Demo video](result/video.mp4)

## What the video shows
Four Terran production buildings — Command Center, Barracks, Factory and Starport — sit in the middle of a snowfield with three neutral mineral patches on the left. No trigger injects orders; every Lift Off, Stop, Land and Train comes from normal command-card clicks.

- `[J]` **Feral Lift-Off (default)**: while grounded, all four buildings stay still. Clicking Lift Off sends all four scattering as soon as ascent finishes. Clicking Stop re-rolls a wander target and resumes flight, and a Barracks landed back on the snow keeps sliding across the ground even while training a Marine. The HUD tracks fleeing buildings, target re-rolls (`Reroutes`) and the landed Barracks slide distance.
- `[K]` **Stock Terran**: restores the original return order on all four types so lifting off simply hovers in place.
- `[L]` **Reset**: clears the arena and spawns all four buildings back at center.

## Concepts
```
 Units.dat - Human Init Action (23) ── newly placed grounded buildings sit idle and calm
 Units.dat - Idle Order        (187) ── pulled only when a completed order returns to idle
        │
        ▼
 ① Lift-off done (72 → 74) ── checks no queued orders and no AI → issues 187 → airborne stampede
        │
        ▼
 ② Stop (1)                ── hits the same return path → re-enters 187 state 0 → rolls fresh target
        │
        ▼
 ③ Landing done (71)       ── sets grounded bit (0x02) then calls the same return path → Barracks slides
```

### ① Splitting init order from idle return order — a 4-byte DAT patch
→ Concept card: [Current order](../../concepts/current-order.md)

The four liftable Terran buildings — Command Center (`106`), Barracks (`111`), Factory (`113`) and Starport (`114`) — store `23` ([Nothing 2 (Normal)](ref:dat-orders-23)) in both [Units.dat - Human Init Action](ref:eud-662268) and [Units.dat - Idle Order](ref:eud-664898), yet the two tables are separate columns.
- Leaving [Units.dat - Human Init Action](ref:eud-662268) intact and writing `187` ([Move (Junk Yard Dog)](ref:dat-orders-187)) to [Units.dat - Idle Order](ref:eud-664898) — one byte per building type, four bytes total — keeps newly spawned buildings completely quiet.
- Only after a player issues an order and that order finishes does the building pick up `187`.

```eps
const UNITS_RETURN_TO_IDLE = 0x664898; // Units.dat - Idle Order (1B x 228)
const TARGET_UIDS = [106, 111, 113, 114];

function enableFeralLiftoff() {
    captureOriginals();
    for (var i = 0; i < 4; i++) {
        bwrite(UNITS_RETURN_TO_IDLE + TARGET_UIDS[i], ORDER_JUNKYARD_DOG);
    }
    enabled = 1;
}
```

### ② One shared return-to-idle path after lift-off, stop and landing
Clicking Lift Off runs order 72 ([Lift Off (Building)](ref:dat-orders-72)) into order 74 ([Is Lifting Off](ref:dat-orders-74)). Once ascent finishes, the engine calls its shared return-to-idle routine.
- When [Order Queue Head](ref:cunit-74) is empty and [AI Data](ref:cunit-134) is zero, that routine reads [Units.dat - Idle Order](ref:eud-664898) and writes it into [Main Order ID](ref:cunit-4d).
- In state `0` ([Main Order State](ref:cunit-4e) == `0`), order 187 ([Move (Junk Yard Dog)](ref:dat-orders-187)) draws a random angle and distance (`0x400..0x800`), writes [Order Target X](ref:cunit-58) and [Order Target Y](ref:cunit-5a), advances to state `1` and starts moving.
- Order 1 ([Stop](ref:dat-orders-1)) uses the same return-to-idle selection, so every Stop click drops back into `187` state `0` and picks a new wander target (the roll does not exclude the previous heading).

### ③ Why the landed Barracks keeps sliding on the ground
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md) · [Unit collision boxes and building footprints](../../concepts/collision-box.md)

When order 71 ([Land (Building)](ref:dat-orders-71)) completes touchdown, the engine clears the airborne bit (`0x04`) and sets the grounded bit (`0x02`) in [Status Flags](ref:cunit-dc), then calls the same return-to-idle routine at the end.
- With no queued order or AI attached, [Main Order ID](ref:cunit-4d) receives `187` again, so the landed Barracks glides across the ground even while [Secondary Order ID](ref:cunit-a6) `38` ([Train (Normal)](ref:dat-orders-38)) is training a Marine.
- Because the building has drifted off its touchdown tiles, deleting it in place can leave stale 4×3 footprint bits behind. On reset, the stage temporarily flips the Barracks back to airborne (`0x04`), moves it to its saved touchdown anchor (`landAnchorX`, `landAnchorY`), restores grounded (`0x02`) and then calls `RemoveUnit` so the engine clears the exact footprint.

```eps
// Restore the landed Barracks onto its touchdown tile before RemoveUnit clears the footprint
if (brkPhase == 2 && T.isAlive(bldgPtr[0]) != 0) {
    var u = bldgPtr[0];
    var fl = dwread(u + 0xDC);
    dwwrite(u + 0xDC, (fl & (~0x00000002)) | 0x00000004);
    setBox(WORK, landAnchorX, landAnchorY, 8);
    MoveUnit(1, UID_BARRACKS, P1, $L("Anywhere"), WORK);
    dwwrite(u + 0xDC, (dwread(u + 0xDC) & (~0x00000004)) | 0x00000002);
}
```

## Caveats
- **Writing the idle-order column affects every player's buildings of those types.** `enableFeralLiftoff()` modifies four global entries, so restore them from `origReturnOrder` whenever you want stock hover behavior back.
- **Buildings with queued orders or AI skip the idle return order.** Pending Shift-queued orders or computer AI control take different branches in the return routine.
- **Return a sliding landed building to its touchdown tile before removing it.** Removing it off-anchor can leave unbuildable footprint tiles behind.
- **Toggle the patch on the same frame for every player in multiplayer.** The demo reads local keys from [Virtual Key Array](ref:eud-596a18) and relays them cleanly through unused P7/P8 [Player Alliances](ref:game-e544) bits. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
