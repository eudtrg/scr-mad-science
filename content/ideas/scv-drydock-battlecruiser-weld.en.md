# SCVs Welding a Battlecruiser in an Open-Ground Drydock

> Temporarily giving the Battlecruiser liftable-building flags, a 3×2 footprint and Terran scaffolding lets an SCV weld it on open ground. Lifting the site right before completion and finishing with Zerg Birth rebuilds the hull so it flies, fires and casts Yamato.

![Demo video](result/video.mp4)

## What the video shows
Two side-by-side panels with zero Starports each hold one SCV and a distant enemy Missile Turret out of laser range from the pad. Both SCVs pay the stock 400 minerals and use the same scaffold and step-5 guard; the bottom HUD compares weld progress (`%`) and post-completion movement (`px`).

- **Left panel (no lift or birth control)**: uses the same scaffolding and state-5 skip, omitting only the final lift-off and birth steps. The SCV finishes welding in 183–186 frames, leaving a grounded broken hull that stays at `0px` movement when commanded.
- **Right panel (lift + birth finish)**: lifts off right before finishing and runs Zerg Birth in midair to rebuild the hull, completing in 198–200 frames. Once both finish, all DAT tables revert to stock; with Yamato researched and 200 energy granted, the right Battlecruiser flies `105px+`, deals `50` laser damage and destroys the turret with Yamato Gun. `[L]` restarts.

## Concepts
```
 ① Open drydock ── give Battlecruiser (12) liftable-building flags (0x21), 3×2 box, scaffold (327) & SCV slot 9
        │
        ▼ SCV welds (Order 33) · site skips Order 44 state 5 (missing graphic swap) → state 6
 ② Lift detach  ── Remaining Build Time ≤ 2: top up HP · unlink SCV · enter Order 72 at state 3 + signal 0x10
        │          (frees 3×2 ground footprint + switches unit to airborne)
        ▼ Ascent (Order 72 → 74) ends
 ③ Birth finish ── zero build time + signal 0x04 + Order 41 ([Zerg Birth]) → rebuilds hull sprite & completes
        │
        ▼ closeYard() restores all global DAT rows and SCV command card
```

### ① Opening the Battlecruiser as a Terran build site
→ Concept card: [Command card](../../concepts/button-set.md) · [Requirement table](../../concepts/unit-reqs.md)

While `openYard()` is active, Battlecruiser (`12`) borrows Terran building properties and slot 9 of the SCV (`7`) card in [s_button Offset](ref:eud-5187e8) receives a stock Terran build button.
- Setting `0x21` (Building + Flying Building) in [Units.dat - Advanced Flags](ref:eud-664080), `96×64` (3×2) in [Units.dat - Building Dimensions](ref:eud-662860), and `327` (medium Terran scaffold) in [Units.dat - Construction Animation](ref:eud-6610b0) prepares the site.
- After pre-initializing [Unit Reqs data](ref:eud-514178), pointing [Units.dat - Dat Requirement Offset](ref:eud-660a70) to `0x0220` (unconditional) and setting [Player Units available](ref:game-18c) to `1` lets the SCV place the grid and weld via order 33 ([Is Building (SCV)](ref:dat-orders-33)) with no Starport.
- When the site's order 44 ([Building Is Constructed (Terran)](ref:dat-orders-44)) reaches [Main Order State](ref:cunit-4e) `5`, it requests a swap animation missing from the scaffold; `stepYard()` skips state `5` straight to `6` on both sides.

```eps
function openYard() {
    saveTables();
    dwwrite(FLAGS + UID_BC * 4, oldFlags | BUILDING_THAT_FLIES); // 0x21
    dwwrite(BOX + UID_BC * 4, BOX_3X2);                          // 96x64
    dwwrite(SCAFFOLD + UID_BC * 4, MEDIUM_SCAFFOLD);             // 327
    wwrite(REQ + UID_BC * 2, REQ_NOTHING);                       // 0x0220
    bwrite(AVAILABLE + UID_BC, 1);
    addButton();
}
```

### ② Pre-completion lift-off and Zerg Birth hull rebuild
→ Concept card: [Current order](../../concepts/current-order.md) · [Images and iscript](../../concepts/iscript.md)

The left control simply lets welding finish, leaving the ship stuck on the ground. On the right, once [Remaining Build Time](ref:cunit-ac) reaches `2` or below, `stepYard()` executes `liftSite()` followed by `hatchSite()`.
- **Lift (`liftSite`)**: adds the proportional remaining [HP](ref:cunit-08) up to [Units.dat - Max HP](ref:eud-662350), breaks the welding SCV's [Order Target Unit](ref:cunit-5c) and the site's [Connected Unit](ref:cunit-80), extends [Remaining Build Time](ref:cunit-ac) to `200`, and starts order 72 ([Lift Off (Building)](ref:dat-orders-72)) with [Main Order State](ref:cunit-4e) `3`, [Order Signal](ref:cunit-4f) `0x10` and [Order Queue Timer](ref:cunit-85) `0`. Pre-filling the signal frees the 3×2 footprint and lifts the hull even without a lift-off animation.
- **Birth (`hatchSite`)**: once order 72 → order 74 ([Is Lifting Off](ref:dat-orders-74)) finishes, setting [Remaining Build Time](ref:cunit-ac) to `0` and [Order Signal](ref:cunit-4f) `0x04` with order 41 ([Zerg Birth](ref:dat-orders-41)) rebuilds the Battlecruiser hull sprite from scratch and raises the completed bit (`0x01` in [Status Flags](ref:cunit-dc)), enabling flight, lasers and order 113 ([Use Ability (Yamato Gun)](ref:dat-orders-113)).

```eps
function liftSite(b) {
    var left = wread(b + 0xAC);
    var full = dwread(MAX_HEALTH + UID_BC * 4);
    var hp   = dwread(b + 0x08) + left * (full / 10 * 9 / wread(BUILD_TIME + UID_BC * 2));
    if (hp > full) hp = full;
    dwwrite(b + 0x08, hp);
    var scv = dwread(b + 0x80);
    if (isAlive(scv) != 0 && dwread(scv + 0x5C) == b) dwwrite(scv + 0x5C, 0);
    dwwrite(b + 0x80, 0); wwrite(b + 0xAC, HOLD_TIME);
    bwrite(b + 0x4E, 3); bwrite(b + 0x4F, bread(b + 0x4F) | SIGNAL_LIFTED);
    bwrite(b + 0x85, 0); bwrite(b + 0x4D, ORD_LIFT);
}
```

## Caveats
- **Keep other Battlecruisers off the map while the drydock is open.** [Units.dat - Advanced Flags](ref:eud-664080) applies globally to every Battlecruiser, so call `closeYard()` as soon as construction finishes.
- **Call `closeForRemoval()` before deleting built Battlecruisers.** Removing a Battlecruiser while the building flag is set leaves stray air-repulsion counts behind; `closeForRemoval()` clears the building flag while keeping the 3×2 box long enough to release grounded tiles cleanly.
- **Demo build time and Yamato readiness are pre-configured.** [Units.dat - Build Time](ref:eud-660428) is shortened from `2000` to `125` frames, Yamato Gun is enabled in [SC Technologies Available (0-23)](ref:game-dd34) and [SC Technologies Researched (0-23)](ref:game-de54), and [Energy](ref:cunit-a2) is topped to `200` on completion.
- **Keep drydock toggles and lift/birth steps in synced code.** `[L]` restart reads local [Virtual Key Array](ref:eud-596a18) input for single-player viewing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
