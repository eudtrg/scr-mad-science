# Tanks and Goliaths That Morph into Turret-Crowned Forts

> Opening the Drone's building-morph command to Siege Tanks and Goliaths turns the vehicles into structures while passing their turrets onto the roof. Blocking build-order propagation to turrets and syncing Goliath fort facing lets them turn freely against ground and air waves.

![Demo video](result/video.mp4)

## What the video shows
Two SCVs stand on the left while two Siege Tanks and two Goliaths stand on the right. The bottom HUD shows the number of completed forts and total kills on each side.

- **Left (SCV control)**: two SCVs use the same morph command to become Armory and Missile Turret forts (600 HP, 14-frame morph time), but without an existing turret their roofs stay bare and 16 ground attackers (7 HP) burn them down with 0 kills.
- **Right (Tank and Goliath forts)**: the vehicles roll to the build spot (24 px south) and morph into buildings, placing Siege turrets on the Tank forts and Goliath turrets on the Goliath forts. Siege turrets smash ground packs while Goliath turrets repel both ground and 6 air raiders (Wraiths and Mutalisks at 10 HP). `[K]` triggers the attack early and `[L]` restarts.

## Concepts
```
 Add Drone-morph button to vehicles (Orders 25 -> 70 -> 26 -> 45)
     │
     ▼ ① Turret handover during unit-type change
        ├─ SCV (no turret)          ──▶ bare-roofed fort (0 kills)
        ├─ Siege Tank (turret 6)    ──▶ Missile Turret fort reconfigured with Siege turret (31)
        └─ Goliath (turret 4)       ──▶ Armory fort keeping Goliath turret (4)
     │
     ▼ ② Three crash guards: Refinery graphics (105, has turret mount) · Cocoon build (103) · Apply to Subunit = 0
     │
     ▼ ③ Goliath fort facing sync: copy turret heading to building hull every frame (lifts ±45° lock)
```

### ① Vehicle-to-building morph and turret handover
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md) · [Temporary unit type swap](../../concepts/type-swap.md)

The Drone morph chain ([Drone Start Mutate](ref:dat-orders-25) → [Land (Drone)](ref:dat-orders-70) → [Drone Mutate](ref:dat-orders-26) → [Zerg Build Self](ref:dat-orders-45)) does not check whether the builder is a Drone. When changing unit type, if the unit already owns a [Sub Unit](ref:cunit-70) turret, the engine keeps that turret alive and reconfigures it to the new type's [Units.dat - Subunit 1](ref:eud-6607c0) even when the new body is a building.
- Assigning [Siege Tank Turret (Siege Mode)](ref:dat-units-31) to [Terran Missile Turret](ref:dat-units-124) and [Goliath Turret](ref:dat-units-4) to [Terran Armory](ref:dat-units-123) reconfigures [Terran Siege Tank (Tank Mode)](ref:dat-units-5)'s [Siege Tank Turret (Tank Mode)](ref:dat-units-6) into a Siege turret while keeping [Terran Goliath](ref:dat-units-3)'s turret intact.
- Most building graphics lack a turret mount point and crash when asked for one, so both forts switch [Units.dat - Graphics (Flingy ID)](ref:eud-6644f8) to the Refinery (`105`) and [Units.dat - Construction Animation](ref:eud-6610b0) to the self-growing Zerg Cocoon (`103`). Clearing [Units.dat - Air Weapon](ref:eud-6616e0) (`130`) keeps the Refinery body from requesting missing attack animations so only the turret fires.

```eps
function makeFort(fort, turret) {
    bwrite(0x6644F8 + fort, 105);      // Graphics = Refinery (has turret mount point)
    wwrite(0x6607C0 + fort * 2, turret); // Subunit 1 = turret ID (31 or 4)
    dwwrite(0x6610B0 + fort * 4, 103); // Construction Animation = Zerg Cocoon
    bwrite(0x6616E0 + fort, 130);      // remove hull air weapon (turret fires alone)
    wwrite(0x660A70 + fort * 2, 0x0220); // no requirements
}
```

### ② Requirements, command cards and blocking turret build orders
→ Concept card: [Command card](../../concepts/button-set.md) · [Requirement table](../../concepts/unit-reqs.md)

Three one-time table updates unlock the morph safely from each vehicle's command card.
- Populate the lookup indices for [Unit Reqs data](ref:eud-514178)/[Units.dat - Dat Requirement Offset](ref:eud-660a70) and [Order Req Data](ref:eud-514cf8)/[Orders.dat - Dat Requirement Offset](ref:eud-665580), then point both forts and Order `25` at empty requirement lists.
- Clear [Orders.dat - Apply to Subunit](ref:eud-664a40) to `0` for all four build orders (`25`, `70`, `26`, `45`); letting those orders copy onto the turret crashes the game.
- Append a Zerg-build button onto the Tank and Goliath cards via [s_button Offset](ref:eud-5187e8) and refresh [Current Button Set](ref:eud-68c14c).

### ③ Lifting the Goliath turret's ±45-degree clamp — hull heading sync
Stock Goliath turrets clamp within ±45° of the hull's heading (a 90° total arc, `±32` in 256-direction units). Because buildings never turn, `stepForts()` reads the Goliath [Sub Unit](ref:cunit-70)'s heading every frame and writes it into the fort's [Current Direction 1](ref:cunit-21) and [Velocity Direction 1](ref:cunit-23). The building sprite ignores facing, so the roof stays still visually while the turret swivels freely toward incoming threats.

```eps
function stepForts() {
    for (var i = 0; i < MAX_WATCHED; i++) {
        var u = watched[i];
        if (u == 0 || isCrowned(u) == 0) continue;
        var heading = bread(dwread(u + 0x70) + 0x21); // turret Current Direction 1
        bwrite(u + 0x21, heading);                    // align building hull to turret
        bwrite(u + 0x23, heading);
    }
}
```

## Caveats
- **Stock Goliath turrets rotate ±45° per side (90° total).** Siege turrets carry no body-angle clamp and need no per-frame updates; only Goliath forts need `watch()` and `stepForts()`.
- **Do not use regular Refineries, Armories or Missile Turrets on the same map.** Because their graphics, subunits and requirements are overwritten, normally built Armories and Missile Turrets take on turretless Refinery hulls.
- **Avoid selecting two fortresses together.** Keep selections on one fortress at a time so custom turret-bearing building panels stay clean.
- **Stage HP and morph time are tuned for showcase pacing.** Forts use 600 HP and a 14-frame morph time against 7 HP ground units and 10 HP flyers so morphing and combat fit into one sequence.
- **In multiplayer every player runs `enable()` and `stepForts()` on the same frame.** The demo's `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
