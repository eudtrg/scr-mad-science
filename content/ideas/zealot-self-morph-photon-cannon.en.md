# Zealots That Morph Themselves Into Photon Cannons

> Adding a Zerg build button to the Zealot's command card and tuning requirements, construction graphic and power flags lets a Zealot run to a chosen tile, turn into a cocoon, and finish as a Photon Cannon with a Protoss warp flash.

![Demo video](result/video.mp4)

## What the video shows
The left panel uses only the Zerg finish, while the right panel hands off to the Protoss warp-in finish. Each side has three Zealots and nine waiting Zerglings above, and the bottom HUD tracks Zealots, cocoons, completed cannons and remaining Zerglings on both sides.

- **Left (Zerg ending only)**: three Zealots run to the green placement grid and morph into small Zerg cocoons. All three finish, leaving creep on the ground and keeping their cannon bodies hidden until their first shot when the Zerglings rush in.
- **Right (Protoss warp-in)**: under the exact same build command, the three Zealots morph into cocoons and finish with a Protoss warp flash as visible `100`-HP Photon Cannons, wiping out all nine attacking Zerglings.
- `[K]` **Send Zerglings** / `[L]` **Reset**: launches the Zergling attack immediately or rebuilds both panels from scratch.

## Concepts
```
 ① Open command card & requirements
    Add Cannon (162) Zerg-build button to Zealot (65) + clear Cannon & Order 25 requirements
    Set Cannon construction graphic = 105 (small Zerg cocoon), clear Cannon power bit (0x80000)
         │
         ▼ Drone build path (25 → 70 → 26): pays 150 minerals, frees supply, converts Zealot slot into Cannon
 ② Cocoon growth (Order 45, Zerg Build Self)
    ├── Left stock Zerg end → requests missing animation 15 + runs Zerg finish tile branch
    └── Right state 5 catch → hand over to Order 48 (Protoss warp) state 1 + signal 1 → clean warp finish
```

### ① Opening the Drone build path — command card and requirement tables
→ Concept card: [Command card](../../concepts/button-set.md) · [Requirement table](../../concepts/unit-reqs.md)

The Drone's building morph path ([Drone Start Mutate](ref:dat-orders-25) → [Land (Drone)](ref:dat-orders-70) → [Drone Mutate](ref:dat-orders-26)) never checks that the builder is a Drone; only the requirement table restricts it.
- Copy Zealot (`65`)'s [s_button Offset](ref:eud-5187e8) command card into an unused hero slot, append one Zerg-build button for Photon Cannon (`162`), and write `0xFFFF` to [Current Button Set](ref:eud-68c14c) to redraw it.
- Clear the unit requirement for Cannon in [Unit Reqs data](ref:eud-514178) / [Units.dat - Dat Requirement Offset](ref:eud-660a70) and the order requirement for Order 25 in [Order Req Data](ref:eud-514cf8) / [Orders.dat - Dat Requirement Offset](ref:eud-665580).
- Clearing the power-required bit (`0x80000`) in Cannon's [Units.dat - Advanced Flags](ref:eud-664080) lets it place and fire without a Pylon. The Zealot pays 150 minerals, frees its [Protoss Psi Used](ref:game-31a4) supply, and transforms in place inside the same unit slot.

```eps
// Extend Zealot command card, set cocoon picture (105), clear power & reqs (tech.eps)
makeCard();
dwwrite(BUILD_PICTURE + UID_CANNON * 4, PIC_COCOON);                      // 0x6610B0 = 105
dwwrite(UNIT_FLAGS + UID_CANNON * 4, oldFlags & (0xFFFFFFFF - 0x80000)); // 0x664080
wwrite(REQ_START + UID_CANNON * 2, REQ_NONE);                            // 0x660A70
wwrite(ORD_REQ_START + ORD_BUILD * 2, ORD_REQ_NONE);                     // 0x665580 + 25*2
```

### ② Cocoon graphic and warp finish — Order 45 state 5 to Order 48 state 1
→ Concept card: [Current order](../../concepts/current-order.md) · [Images and iscript](../../concepts/iscript.md)

Stock Photon Cannon has `0` in [Units.dat - Construction Animation](ref:eud-6610b0), leaving nothing to draw while morphing. Assigning image `105` (the Creep/Sunken Colony cocoon) gives it a full growing animation.
- Letting [Zerg Build Self](ref:dat-orders-45) finish on its own calls animation 15 (which Cannon lacks) and runs the Zerg finish tile branch.
- On the right side, `stepCannons()` watches every frame and, on the frame [Main Order State](ref:cunit-4e) hits `5`, writes [Building Is Constructed (Protoss)](ref:dat-orders-48) to [Main Order ID](ref:cunit-4d), `1` to [Main Order State](ref:cunit-4e), and sets bit `1` in [Order Signal](ref:cunit-4f). The Protoss warp routine draws a fresh cannon with its warp flash and sets the completed bit in [Status Flags](ref:cunit-dc).

```eps
// Run every frame: catch Order 45 state 5 and switch to Protoss warp-in 48/1 (tech.eps)
function stepCannons() {
    for (var i = 0; i < MAX_WATCHED; i++) {
        var u = watched[i];
        if (u == 0) continue;
        var t = typeOf(u);
        if (t == UID_ZEALOT) continue;
        if (t != UID_CANNON) { watched[i] = 0; continue; }
        if (bread(u + 0x4D) != ORD_MORPH || bread(u + 0x4E) != STEP_TIME_UP) continue;
        bwrite(u + 0x4D, ORD_WARPIN);                   // 48
        bwrite(u + 0x4E, STEP_WARP_FLASH);              // 1
        bwrite(u + 0x4F, bread(u + 0x4F) | SIGNAL_NEXT);// 1
        watched[i] = 0;
        finished += 1;
    }
}
```

### ③ Pre-filling requirement offsets and stage tuning
The engine builds both requirement offset indexes lazily on first lookup. `enable()` runs `fillIndex()` upfront so it can back up stock offsets and keep its overrides from being overwritten later.
- For clip pacing, `stage.eps` shortens Cannon [Units.dat - Build Time](ref:eud-660428) from `750` to `45`, and trims only [Units.dat - Ground Weapon](ref:eud-6636b8) (weapon `80`)'s [Weapons.dat - Maximum Range](ref:eud-657470) from `224px` (7 tiles) to `96px` (3 tiles) so panels never shoot across.

## Caveats
- **Construction picture (`105`) and cleared power requirement (`0x80000`) apply to every Photon Cannon.** Avoid having Probes build regular cannons while this is active, and call `disable()` to restore stock values afterwards.
- **Each Zealot morph still costs 150 minerals.** No Pylon or Probe is needed, yet mineral cost and tile buildability checks remain active, and the Zealot's supply is refunded once morphing begins.
- **Issue the command to one Zealot at a time and run `stepCannons()` every frame.** Missing state `5` by even one frame lets the Zerg ending run instead.
- **Run setup and handover in synced code.** Table writes and warp handovers must execute on the same frame for every player; only the demo's `[K]` and `[L]` hotkeys poll [Virtual Key Array](ref:eud-596a18) locally. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
