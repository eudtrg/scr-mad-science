# Tri-Race Bases on a Pylon Grid and the Bunker Paradox

## What the video shows
Three scenes run in separate desert arenas switched with `[H]`, `[J]` and `[K]`. Around one central Pylon sit a Terran Barracks, a Terran Bunker (with 4 Marines loaded), a Zerg Hatchery and 2 Protoss Photon Cannons.

- `[H]` **Blackout paradox**: destroying the central Pylon sets Unpowered across all 5 buildings. Cannons go silent, Barracks training freezes and Bunker commands lock, yet the 4 Marines inside the dark Bunker keep firing to wipe out the 8-unit enemy wave (HUD `Bunker Kills` counts tracked enemy deaths while the Bunker is unpowered).
- `[J]` **Tri-race repower**: a Probe warps a new Pylon into the dark base and repowers all 5 buildings together. The frozen Barracks finishes its Marine (remaining time is capped at 24–44 frames for pacing), Photon Cannons open fire again and the unlocked Bunker unloads all 4 Marines.
- `[K]` **Electric landing pad**: a flying Starport shows a solid red grid over open desert outside Pylon range, then snaps green and lands cleanly inside the blue Pylon field.

## Concepts
```
 ① Race + Psi-requirement patch (Barracks 111, Starport 114, Bunker 125, Hatchery 131)
    Group Flags low 3 bits → Protoss (0x04)  +  Advanced Flags → RequiresPsi (0x00080000)
 ② Stray-rock guard ── Use Full Iscript = 0 on Barracks (266), Bunker (304), Hatchery (70) (Starport 319 stays 1)
     │
     ├─ Pylon destroyed ── grounded + Protoss race + RequiresPsi → all 5 buildings set Unpowered (0x400)
     ├─ Bunker paradox  ── loaded Marines run Guard (Bunker) (5) in the hidden list → keep firing while unpowered
     └─ Starport landing ── Land (Building) (71) checks psi requirement → red outside field, green inside
```

### ① Protoss race bit plus `RequiresPsi` — both are needed for blackout
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md) · [Images and iscript](concepts/iscript.md)

The engine's power refresh loop requires a building to be grounded ([Status Flags](reference.md#cunit-dc) `0x02`) and have **Protoss race** before checking `RequiresPsi`. Setting `RequiresPsi` alone leaves Terran and Zerg structures outside the power loop.
- On [Terran Barracks](reference.md#dat-units-111), [Terran Starport](reference.md#dat-units-114), [Terran Bunker](reference.md#dat-units-125) and [Zerg Hatchery](reference.md#dat-units-131), the patch replaces the low 3 race bits (`0x07`) of [Units.dat - Group Flags](reference.md#eud-6637a0) with Protoss (`0x04`) while keeping Building (`0x10`) and Factory (`0x20`) bits, and sets `0x00080000` (RequiresPsi) in [Units.dat - Advanced Flags](reference.md#eud-664080).
- The Barracks and Bunker lack the `Enable` animation, and the Hatchery lacks both `Disable` and `Enable`. To prevent stray rocks when power fails or returns, the demo sets [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) to `0` for the [Hatchery](reference.md#dat-images-70), [Barracks](reference.md#dat-images-266) and [Bunker](reference.md#dat-images-304) before spawning them. [Starport](reference.md#dat-images-319) keeps `1` so its landing animation plays normally.

```eps
function applyPowerGrid() {
    bwrite(UNIT_GROUP_FLAGS + UID_BARRACKS, (origGrpBrr & ~RACE_MASK) | RACE_PROTOSS);
    bwrite(UNIT_GROUP_FLAGS + UID_STARPORT, (origGrpStp & ~RACE_MASK) | RACE_PROTOSS);
    bwrite(UNIT_GROUP_FLAGS + UID_BUNKER,   (origGrpBnk & ~RACE_MASK) | RACE_PROTOSS);
    bwrite(UNIT_GROUP_FLAGS + UID_HATCHERY, (origGrpHat & ~RACE_MASK) | RACE_PROTOSS);

    dwwrite(UNIT_ADV_FLAGS + UID_BARRACKS * 4, origAdvBrr | FLAG_REQ_PSI);
    dwwrite(UNIT_ADV_FLAGS + UID_STARPORT * 4, origAdvStp | FLAG_REQ_PSI);
    dwwrite(UNIT_ADV_FLAGS + UID_BUNKER * 4,   origAdvBnk | FLAG_REQ_PSI);
    dwwrite(UNIT_ADV_FLAGS + UID_HATCHERY * 4, origAdvHat | FLAG_REQ_PSI);

    bwrite(IMG_FULL_ISCRIPT + IMG_HATCHERY, 0);
    bwrite(IMG_FULL_ISCRIPT + IMG_BARRACKS, 0);
    bwrite(IMG_FULL_ISCRIPT + IMG_BUNKER,   0);
}
```

### ② The unpowered Bunker paradox and electric landing pad
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)

When the Pylon falls, all 5 buildings receive bit `0x00000400` (Unpowered) in [Status Flags](reference.md#cunit-dc), halting [Protoss Photon Cannon](reference.md#dat-units-162) firing, freezing [Terran Barracks](reference.md#dat-units-111) [Unit beingBuilt](reference.md#cunit-ec) progress ([Remaining Build Time](reference.md#cunit-ac)) and locking the Bunker's unload button.
- Marines loaded via [Move/Enter Transport](reference.md#dat-orders-92), however, execute [Guard (Bunker)](reference.md#dat-orders-5) independently inside [Hidden Unit List Head](reference.md#eud-628428). Because that order never checks the Bunker's unpowered flag, their [Ground Weapon Cooldown](reference.md#cunit-55) keeps cycling as they shoot enemies outside.
- Meanwhile, [Terran Starport](reference.md#dat-units-114)'s [Land (Building)](reference.md#dat-orders-71) placement check enforces `RequiresPsi`, turning the landing grid red outside Pylon coverage and green inside.

## Caveats
- **Set `Use Full Iscript = 0` before spawning the buildings.** Each image copies that flag at creation time; clearing it only after placement still leaves existing buildings exposed to missing-animation rocks on blackout or repower.
- **Reassigning race bits to Protoss affects every race check on those 4 building types.** Even though their graphics and IDs stay tri-race, race-based UI or trigger rules treat them as Protoss until `restoreStock()` runs.
- **An unpowered Bunker locks building commands while keeping passenger fire active.** Restore Pylon power to unload the garrisoned infantry again.
- **Scene hotkeys (`[H]`, `[J]`, `[K]`) sync through alliance packets.** Local [Virtual Key Array](reference.md#eud-596a18) input travels over unused [Player Alliances](reference.md#game-e544) slots (`0x0E`) so every client applies DAT patches and scene transitions on the same frame. → Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
