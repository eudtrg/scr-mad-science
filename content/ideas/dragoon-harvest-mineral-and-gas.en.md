# Battle-Ready Dragoons That Harvest Minerals and Gas

> Pairs a hidden mining base on the Dragoon with a subunit carrying its four-legged sprite and Phase Disruptors. With zero Probes on the map, six Dragoons harvest minerals and gas, haul glowing chunks back to the Nexus and engage raiders along the way.

![Demo video](result/video.mp4)

## What the video shows
On a desert arena sit a central Nexus, 4 Mineral Fields to the west and an Assimilator to the east, with 6 Dragoons (3 west, 3 east) and 0 Probes. The bottom HUD shows live mineral and gas totals, `Probes: 0` and hotkeys (`[J]`, `[K]`, `[L]`).

- **Direct selection and gathering**: selecting Dragoons and right-clicking Minerals or the Assimilator issues normal gather orders. Dragoons haul glowing blue mineral chunks on their backs and step inside the Assimilator to emerge carrying green Protoss gas orbs.
- `[K]` **Auto-Harvest**: dispatches the 3 west Dragoons to minerals and the 3 east Dragoons to the Assimilator so both resources climb simultaneously.
- `[J]` **Enemy Raiders**: spawns 3 enemy Marines into the harvest lanes; the Dragoons' subunits acquire them and fire Phase Disruptors to take down the raiders.
- `[L]` **Reset**: clears the field and resets resources and all 6 Dragoons.

## Concepts
```
 1 Dragoon (uid 66) = hidden harvester base (uid 66) + 4-legged combat subunit (uid 4)
        │
 ① Base (uid 66) ── Worker + Permanent Cloak · Harvest right-click · first 5 Probe buttons · elev 5
        │            └─ Probe flingy (42) → Dragoon sprite (191) → image 260 (overlay table 267 + iscript 156)
        ▼
 ② Subunit (uid 4) ── original Dragoon image (122) & iscript (153) · elev 4 · Phase Disruptor (wpn 66)
        │            └─ clear cloak bits (0x300) on subunit right after spawn to keep auto-acquire
        ▼
 ③ Visual split  ── base (260) & shadow (138) hidden when cloaked · Dragoon (122) & chunks use draw func 1
```

### ① Why the base unit and visible body are split
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md) · [Images and iscript](../../concepts/iscript.md)

The stock [Dragoon](ref:dat-images-122) image on [Protoss Dragoon](ref:dat-units-66) has no special overlay table (`0`) for attaching carried mineral or gas chunks, and its iscript `153` has an empty `Working` slot (`15`). Replacing its script directly with Probe iscript `156` would freeze its four legs, so harvesting and visual locomotion are split across two paired units.
- Base unit `66` switches [Units.dat - Graphics (Flingy ID)](ref:eud-6644f8) to Probe (`42`), [Units.dat - Subunit 1](ref:eud-6607c0) to [Goliath Turret](ref:dat-units-4) (`4`), and [Units.dat - Elevation Level](ref:eud-663150) to `5`. Through [Flingy.dat - Sprite](ref:eud-6ca318) and [Sprites.dat - Image](ref:eud-666160), sprite `191` keeps the Dragoon selection circle while pointing to [Science Vessel (Base)](ref:dat-images-260) (which carries centered overlay table `267`) and Probe [Images.dat - Iscript ID](ref:eud-66ec48) (`156`).
- [Units.dat - Advanced Flags](ref:eud-664080) adds Worker (`0x08`) and Permanent Cloak (`0x00400000`), and [Units.dat - Right-click Action](ref:eud-662098) is set to Harvest (`4`). In [s_button Offset](ref:eud-5187e8), Dragoon borrows the first 5 buttons of [Protoss Probe](ref:dat-units-64) (Move, Stop, Attack, Gather, Return Cargo) and refreshes [Current Button Set](ref:eud-68c14c).

```eps
// Base (66) handles gathering; subunit (4) handles the 4-legged Dragoon body and weapon
bwrite(UNITS_FLINGY + UID_DRAGOON, FLINGY_PROBE);
wwrite(UNITS_SUBUNIT1 + UID_DRAGOON * 2, UID_SUBUNIT_BODY);
bwrite(UNITS_ELEVATION + UID_DRAGOON, 5);                     // draw carried chunks above body
dwwrite(UNITS_FLAGS + UID_DRAGOON * 4, bakDrgFlags | FLAG_WORKER | FLAG_PERM_CLOAK);
bwrite(UNITS_RCLICK + UID_DRAGOON, RCLICK_HARVEST);
bwrite(UNITS_GND_WPN + UID_SUBUNIT_BODY, WPN_PHASE_DISR);     // move Phase Disruptor to subunit
bwrite(UNITS_AIR_WPN + UID_SUBUNIT_BODY, WPN_PHASE_DISR);
```

### ② Four-legged walking, cloak separation and gas building entry
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md) · [Command card](../../concepts/button-set.md)

Wiring subunit `4`'s sprite `233` to the real [Dragoon](ref:dat-images-122) image at elevation `4` with [Flingy.dat - Turn Radius](ref:eud-6c9e20) `40` lets the engine drive the four-legged walking animation whenever the base moves.
- Base image `260` and Probe shadow `138` disable [Images.dat - Draw If Cloaked](ref:eud-667718) (`0`) so the permanently cloaked carrier disappears, while Dragoon body `122`, mineral chunks ([Mineral Chunk Type1](ref:dat-images-397), `398`) and gas orbs ([Protoss Gas Orb Type1](ref:dat-images-399), `400`) use [Images.dat - Drawing Function](ref:eud-669e28) `1` so they stay solid.
- Gas entry and exit ([Enter/Exit Gas Mine](ref:dat-orders-83)) in a [Protoss Assimilator](ref:dat-units-157) natively hides and restores any valid [Sub Unit](ref:cunit-70) along with the base, so the Dragoon walks inside and back out cleanly. Mineral mining ([Harvesting Minerals](ref:dat-orders-87)), return ([Return Minerals](ref:dat-orders-90)) and [Worker - Resource Carry Count](ref:cunit-cf) run through stock worker logic.

### ③ Moving Phase Disruptors onto the subunit
Clearing base [Units.dat - Ground Weapon](ref:eud-6636b8) and [Units.dat - Air Weapon](ref:eud-6616e0) to `130` (none), setting [Units.dat - Attack Unit Order](ref:eud-663320) to [Stay In Range](ref:dat-orders-21), and assigning Phase Disruptor (`66`) plus [Units.dat - Seek Range](ref:eud-662db8) `6` to subunit `4` hands combat to the subunit. Right after spawn, `armSubunitCombat()` clears only the cloak bits (`0x300`) from the subunit's [Status Flags](ref:cunit-dc), letting it acquire raiders under [Attack (Subunit)](ref:dat-orders-22) while the base continues hauling.

## Caveats
- **Borrowed global rows overlap with Probes, Goliath Turrets and Science Vessels.** Because Probe flingy `42`, subunit `4` and image `260` are repurposed, keep those stock units out of the same map or move the setup to unused slots. `restoreStockTables()` puts every edited table back.
- **Clear the subunit's cloak bits on every newly spawned Dragoon.** Permanent Cloak (`0x00400000`) on the base copies cloak bits onto the subunit at spawn, so call `armSubunitCombat()` to clear `0x300` on the subunit for full target acquisition.
- **Building menus are omitted.** Borrowing only the first 5 Probe command-card buttons enables gathering and return cargo without exposing Protoss build menus.
- **Keep table initialization and subunit setup synced in multiplayer.** `[J]`, `[K]` and `[L]` poll [Virtual Key Array](ref:eud-596a18) locally and send synced alliance packets. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
