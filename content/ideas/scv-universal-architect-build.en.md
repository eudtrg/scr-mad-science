# SCV Build Menu for Cross-Race and Campaign Buildings

> Unlike Probe warping or Drone morphing, SCV construction completes unconditionally when the build timer hits zero. Wiring Pylon, Photon Cannon, Hatchery, Ion Cannon, Overmind and Xel'Naga Temple onto the SCV card with scaffolding and step guards builds all six cleanly.

![Demo video](result/video.mp4)

## What the video shows
Three SCVs share the same 6-landmark build menu (Pylon, Photon Cannon, Hatchery, Ion Cannon, Overmind and Xel'Naga Temple) on a desert studio, each welding two structures. The bottom HUD displays completed structures (`Completed {}/6`), raiders cleared (`Raiders {}/3`) and spawned Larvae (`Larvae`).

- **Left (SCV #1)**: welds a Pylon and Photon Cannon under Terran scaffolding; the powered Cannon destroys three incoming red Zerglings (35% HP) on its own.
- **Center (SCV #2)**: welds a Hatchery beside a pre-seeded 2×2 creep patch so it spawns Larvae and spreads creep, then welds the Zerg campaign Overmind (`148`) on open sand with its creep requirement cleared.
- **Right (SCV #3)**: welds the campaign Ion Cannon and Xel'Naga Temple under Terran scaffolding for `6/6` landmarks built. `[L]` resets and `[O]` restores the stock SCV card and DAT rows.

## Concepts
```
 Probe warp / Drone morph ── stalls on cross-race or campaign structures lacking completion signals
 SCV (Order 30 → 33 + site Order 44) ── completes unconditionally when Remaining Build Time hits zero
        │
        ▼ 6-structure DAT patch + 9-slot SCV command card
 ① Requirements (0x0220) · availability (1) · build time (26 ticks) · Overmind creep flag cleared
 ② Terran scaffolds (Pylon/Cannon 330 · Ion Cannon 327 · Temple 325; Hatchery/Overmind keep stock)
 ③ Order 44 step guard (Pylon/Cannon/Ion Cannon: skip state 4/5 → 6 to prevent missing anim 15 rocks)
```

### ① Extending the SCV card and preparing six landmark rows
→ Concept card: [Command card](../../concepts/button-set.md) · [Requirement table](../../concepts/unit-reqs.md)

Probe warping and Drone morphing wait on iscript completion signals that cross-race and campaign structures lack. Terran SCV construction — order 30 ([Build (SCV)](ref:dat-orders-30)) into order 33 ([Is Building (SCV)](ref:dat-orders-33)) paired with site order 44 ([Building Is Constructed (Terran)](ref:dat-orders-44)) — completes unconditionally the frame [Remaining Build Time](ref:cunit-ac) reaches zero.
- In [s_button Offset](ref:eud-5187e8), the SCV (`7`) card points to unused 10-slot hero buffer `0x516630`, placing Move, Stop and Patrol followed by stock Terran build buttons for Pylon (`156`), Photon Cannon (`162`), Hatchery (`131`), Ion Cannon (`127`), Overmind (`148`) and Xel'Naga Temple (`175`).
- After pre-initializing [Unit Reqs data](ref:eud-514178), all six rows receive `0x0220` in [Units.dat - Dat Requirement Offset](ref:eud-660a70), `1` in [Player Units available](ref:game-18c), and `26` frames in [Units.dat - Build Time](ref:eud-660428), while Overmind (`148`) clears bit `0x20000` in [Units.dat - Advanced Flags](ref:eud-664080). A 1-tick Observer helper seeds a 2×2 creep patch beside the Hatchery site so secondary order 102 ([Script (Spread Creep&Spawn Larva)](ref:dat-orders-102)) spawns Larvae cleanly.

```eps
// Unify reqs, availability & build time, assign Terran scaffolds, and clear Overmind creep flag
for (var i = 0; i < BLD_COUNT; i++) {
    var buid = BLD_UIDS[i];
    wwrite(UNIT_REQ_BASE + buid * 2, REQ_UNIT_ANY);  // 0x0220
    wwrite(BUILD_TIME_DAT + buid * 2, WELD_FRAMES);  // 26 frames
    bwrite(PLR_AVAIL_BASE + buid, 1);
}
dwwrite(CONSTR_IMG_DAT + UID_PYLON      * 4, IMG_TBLD_SML); // 330
dwwrite(CONSTR_IMG_DAT + UID_CANNON     * 4, IMG_TBLD_SML); // 330
dwwrite(CONSTR_IMG_DAT + UID_ION_CANNON * 4, IMG_TBLD_MED); // 327
dwwrite(CONSTR_IMG_DAT + UID_TEMPLE     * 4, IMG_TBLD_LRG); // 325
dwwrite(UNIT_FLAGS_DAT + UID_OVERMIND * 4, bakOvermindFlag & (~FLAG_REQ_CREEP));
```

### ② Scaffolding swaps and skipping Order 44 states `4` and `5`
→ Concept card: [Images and iscript](../../concepts/iscript.md) · [Current order](../../concepts/current-order.md)

Cross-race and campaign buildings whose base graphics lack intermediate construction headers (`13`, `14`, `15`) can spawn stray rocks during Terran welding.
- **Scaffolding swap**: Hatchery (`131`) and Overmind (`148`) keep their valid stock construction images (`104`, `103`) and animations `15`/`16`, while the other four replace [Units.dat - Construction Animation](ref:eud-6610b0) with matched Terran scaffolds (`330` small, `327` medium, `325` large).
- **Order 44 step guard**: Pylon (`156`), Photon Cannon (`162`) and Ion Cannon (`127`) declare Built (`16`) but omit AlmostBuilt (`15`). Whenever one enters [Main Order State](ref:cunit-4e) `4` or `5` during order 44, `guardOrder44Anim15()` jumps it straight to `6`, holding the scaffold cleanly until animation `16` finishes construction.

```eps
function guardOrder44Anim15() {
    var u = dwread(P1_UNIT_HEAD);
    for (var g = 0; g < 180; g++) {
        if (u == 0) break;
        if (bread(u + OFF_ORDER) == ORD_BUILD_TERRAN) {
            var uid = wread(u + OFF_UNIT_ID);
            if (uid == UID_PYLON || uid == UID_CANNON || uid == UID_ION_CANNON) {
                var st = bread(u + OFF_ORDER_STATE);
                if (st == 4 || st == 5) bwrite(u + OFF_ORDER_STATE, 6);
            }
        }
        u = dwread(u + OFF_PLAYER_NEXT);
    }
}
```

## Caveats
- **Check animations `13`, `14` and `15` before adding other buildings.** Swap to a Terran scaffold if `13`/`14` are missing, and add the unit to `guardOrder44Anim15()` if `15` is missing so no rocks appear.
- **Account for creep requirements on Zerg structures.** The demo clears Requires Creep on the Overmind (`148`) for bare-ground welding and pre-seeds a 2×2 creep patch beside the Hatchery (`131`) for Larva spawning.
- **Completed Pylon, Hatchery and off-screen Supply Depots supply all three races.** Pylon power fields, Photon Cannon power checks ([Status Flags](ref:cunit-dc)) and Hatchery Larva spawns all continue under stock rules.
- **Run command-card, requirement, scaffold and `[O]` restore writes in synced code.** The demo's `[L]` and `[O]` hotkeys read local [Virtual Key Array](ref:eud-596a18) input for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
