# A Flying Refinery That Turns Into a Floating Geyser

> Gives a Refinery flying-building flags, lift-off buttons and the Starport script, plus flyer flags on the Vespene Geyser. The Refinery flies across a canyon to supply SCVs in mid-air and transforms into a neutral airborne geyser when shot down.

![Demo video](result/video.mp4)

## What the video shows
An impassable canyon divides the Space Platform stage into left and right islands. On the left island sits a completed blue Refinery holding 5,000 gas (270 HP); on the right island wait a Command Center, 4 SCVs and 6 Marines (+7 attack). The bottom HUD displays Refinery state (`LANDED`, `AIRBORNE`, `AIRBORNE GEYSER!`), eastward offset (`Travel`), delivered gas and hotkeys (`[J]`, `[K]`, `[L]`).

- `[J]` **Flying Refinery ON (default)**: clicking the Refinery exposes a Lift Off button. It lifts off, crosses the canyon to hover beside the Command Center (`+248` px east), and leaves its original left-island pad completely empty.
- **Mid-air gas harvesting**: right-clicking the hovering Refinery with the 4 ground SCVs sends them right under the floating structure to mine green gas and return it to the Command Center.
- **Shootdown → airborne Vespene Geyser**: force-attacking the hovering Refinery with the 6 allied Marines destroys it and leaves behind a neutral airborne Vespene Geyser floating where it fell.
- `[K]` **Stock Refinery / `[L]` Reset**: `[K]` restores the immovable stock Refinery for comparison, and `[L]` resets the stage.

## Concepts
```
 One-time setup on Refinery (110) + Vespene Geyser (188) before spawning
        │
 ① Unlock Refinery flight
   • Advanced Flags (110): add Flying Building bit (0x20) · Right-click Move (2)
   • Flingy.dat (105): Movement Control 1 (stock flingy 105 already holds flight physics)
   • Images.dat (307): Starport iscript (134) · s_button[110]: 5-button Lift/Land card
        │
        ▼ fly across canyon → hover beside home Command Center
 ② Airborne mining ── completed own gas building passes SCV harvest checks even while airborne
        │
        ▼ shot down by Marines → stock death morph (110 → 188)
 ③ Sky geyser      ── Geyser (188) Advanced Flags clear Building (0x01) and set Flyer (0x04)
```

### ① Giving the Refinery flight physics, iscript and Lift Off buttons
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md) · [Flingy](../../concepts/flingy.md) · [Images and iscript](../../concepts/iscript.md) · [Command card](../../concepts/button-set.md)

[Terran Refinery](ref:dat-units-110) is grounded by default, yet its stock flingy `105` already carries Command Center-grade flight values (top speed `427`, acceleration `33`, halt distance `2763`, turn radius `27`). Five one-time writes before spawning let it lift off and fly on player input.
- Add the Flying Building bit (`0x20`) to Refinery (`110`) in [Units.dat - Advanced Flags](ref:eud-664080), set [Units.dat - Right-click Action](ref:eud-662098) to Move (`2`), and set [Flingy.dat - Movement Control](ref:eud-6c9858) on row `105` to `1`.
- Point [Refinery](ref:dat-images-307) in [Images.dat - Iscript ID](ref:eud-66ec48) to Terran Starport iscript `134` (which uses frames `0..4`, matching Refinery's 5-frame GRP for lift-off, landing and death), wire a 5-button flyer command card (Move, Stop, Patrol, Land, Lift Off) into [s_button Offset](ref:eud-5187e8) for unit `110`, and refresh [Current Button Set](ref:eud-68c14c).

```eps
function enableFlyingRefinery() {
    saveDefaults();
    dwwrite(UNITS_FLAGS + UID_REFINERY * 4, bakFlags | FLAG_FLYING_BLD);              // Refinery fly (0x20)
    dwwrite(UNITS_FLAGS + UID_GEYSER * 4, (bakGeyserFlags | FLAG_FLYER) & ~FLAG_BUILDING); // airborne Geyser
    bwrite(UNITS_RCLICK + UID_REFINERY, 2);                                           // right-click Move
    bwrite(FLINGY_CTRL + FLINGY_REFINERY, 1);                                         // Movement Control 1
    dwwrite(IMAGES_ISCRIPT + IMG_REFINERY * 4, ISCRIPT_STARPORT);                     // Starport iscript 134
    // Write 5 Lift/Land buttons to unused hero buffer (BTN_BUF), then link s_button[110]
    dwwrite(S_BUTTON_REF + 0, 5);
    dwwrite(S_BUTTON_REF + 4, BTN_BUF);
    dwwrite(S_BUTTON_REF + 8, 0xFFFF);
    SetMemoryX(CUR_BTNSET, SetTo, 0xFFFF, 0xFFFF);
}
```

### ② Airborne harvesting and morphing into a floating geyser
A completed Refinery owned by the harvesting player passes gas-gathering checks ([Enter/Exit Gas Mine](ref:dat-orders-83)) even with the In-Air bit (`0x04`) set in [Status Flags](ref:cunit-dc), so ground SCVs walk under it, pull gas from [Resource - Resource Count](ref:cunit-d0) and bank it in [Player Gas](ref:game-30).
- When the airborne Refinery dies, stock death conversion turns its [Unit Type](ref:cunit-64) into [Vespene Geyser](ref:dat-units-188) and its [Player ID](ref:cunit-4c) into neutral (`11`). During morph initialization, the engine recomputes the In-Air (`0x04`) and grounded building bits from the new type's `Advanced Flags` and reads its elevation for [Elevation Level](ref:csprite-0d).
- Enabling Refinery flight alone therefore does not keep the resulting geyser airborne; `enableFlyingRefinery()` also clears the Building bit (`0x01`) and sets the Flyer bit (`0x04`) on unit `188` so the morphed geyser stays airborne.

## Caveats
- **Run `enableFlyingRefinery()` before creating the Refinery.** `CreateUnit` reads [Images.dat - Iscript ID](ref:eud-66ec48) and ability flags at spawn time. Call `disableFlyingRefinery()` to restore every modified entry.
- **Modifying Vespene Geyser (`188`) flags affects every geyser globally.** All [Vespene Geyser](ref:dat-units-188) units share the Flyer/non-Building flags while active; if a map also uses regular ground geysers, toggle unit `188` only around the destruction frame.
- **HUD `Travel` reports rightward displacement from the starting X, not total distance flown.** `refDx` measures how far east the Refinery currently sits relative to its starting coordinate.
- **Keep table toggles synced across every player in multiplayer.** Hotkeys `[J]`, `[K]` and `[L]` poll [Virtual Key Array](ref:eud-596a18) and broadcast synced alliance requests. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
