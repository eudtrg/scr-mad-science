# Self-Cloak and Instant Uncloak via Draw Modes

> Setting an image's drawing function to Cloaking (2) makes newly spawned unit images turn on real cloak status flags on their 29th update. Setting Decloaking (4) on Wraith engine glow strips cloak on the very first update the thrusters ignite, with no detector required.

![Demo video](result/video.mp4)

## What the video shows
Three scenes contrast drawing mode `2` (self-cloak), mode `4` (anti-cloak strip) and stock restoration. The bottom text shows cloaked, detected, stripped and shot-down counts along with hotkeys.

- **`[J]` Self-Cloak (Scene 1, mode `2`)**: 13 P1 units (1 Command Center, 4 Battlecruisers, 4 Siege Tanks and 4 Ultralisks) spawn under fire from 10 Marines and 10 Goliaths. With zero Arbiters and zero cloak energy upkeep, all 13 cloak on their 29th update (~1.2 s), halting enemy fire.
- **`[H]` Enemy Detector**: pressing `[H]` during Scene 1 sends a P2 Science Vessel to reveal the cloaked army so P2 resumes fire until the Battlecruisers shoot it down and fire stops again.
- **`[K]` Anti-Cloak Thruster (Scene 2, mode `4`)**: six cloaked P1 Wraiths hover safely above 12 P2 Goliaths (zero detectors). The moment they move and spawn engine glow (image `245`), its first update strips cloak and the Goliaths shoot them down.
- **`[L]` Stock Restore (Scene 3)**: restores all 10 patched images to stock for a normal opaque fight.

## Concepts
```
 Per-frame image update routine (runs inside game simulation, before iscript)
   ├─ Draw mode 2 (Cloaking)
   │    new image spawns -> advances steps 0..8 (29th update, ~1.2 s at Fastest)
   │    ──▶ switches to mode 3 (Cloaked) + sets owning unit Status Flags |= 0x300 (0 upkeep)
   │
   └─ Draw mode 4 (Decloaking)
        new image spawns at step 0 -> finishes on its very first update (1 tick)
        ──▶ switches to mode 0 (Normal) + clears owning unit Status Flags &= ~0x300 (instant strip)
```

### ① Cloak status writes inside the per-frame image update
→ Concept card: [Images and iscript](../../concepts/iscript.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

Modes `2` (`Cloaking`) and `4` (`Decloaking`) in [Images.dat - Drawing Function](ref:eud-669e28) (1 byte per image) are not purely visual shaders. Each game frame, before `iscript` runs, the image update routine advances their step timer and directly sets or clears cloak bits (`0x300`) in the owning unit's [Status Flags](ref:cunit-dc) when the transition finishes.
- **Self-cloak (mode `2`)**: a newly created unit image walks steps `0`–`8` and on its **29th update** (~1.2 s at Fastest 42 ms/frame, scaling with game speed) switches to mode `3` and writes `Status Flags |= 0x300`.
- Because it sets the standard cloak flags with no cloaking order or Arbiter field, cloak persists with zero energy upkeep while still obeying enemy detection through [Visibility Status](ref:cunit-e4) and standard decloak paths.
- Scene 1 patches nine images to mode `2`: [Ultralisk](ref:dat-images-50), [Battlecruiser](ref:dat-images-218), [Battlecruiser Engines](ref:dat-images-220), [Siege Tank (Tank) Base](ref:dat-images-250), [Siege Tank (Tank) Turret](ref:dat-images-251), [Siege Tank (Siege) Base](ref:dat-images-253), [Siege Tank (Siege) Turret](ref:dat-images-254), [Command Center](ref:dat-images-275) and [Command Center Overlay](ref:dat-images-276).

### ② Stripping cloak on the first thruster tick with mode `4`
→ Concept card: [Shared vision, fog and detection](../../concepts/vision-fog.md)

Mode `4` steps downward and clears cloak (`Status Flags &= ~0x300`) upon hitting `0`. Because every newly created image begins with its step counter already at `0`, the decloak fires immediately.
- Patching [Wraith Engines](ref:dat-images-245) from mode `9` to mode `4` leaves stationary cloaked Wraiths (Order 107, [Hold Position (Normal)](ref:dat-orders-107)) safely hidden; the instant they move and create engine glow `245`, its **first image update** clears their cloak flags.
- Because this runs inside the game-frame simulation tick rather than GPU rendering, every client toggles cloak on the exact same frame regardless of frame rate.

```eps
function enableSelfCloakMode2() {
    saveStock();
    bwrite(IMAGES_DRAW_FUNC + IMG_WRAITH_GLOW, savedWraithGlow);
    for (var i = 0; i < SELF_CLOAK_COUNT; i++) {
        bwrite(IMAGES_DRAW_FUNC + SELF_CLOAK_IMGS[i], DRAW_CLOAKING);   // 9 images -> mode 2
    }
    return 1;
}

function enableAntiCloakMode4() {
    saveStock();
    for (var i = 0; i < SELF_CLOAK_COUNT; i++) {
        bwrite(IMAGES_DRAW_FUNC + SELF_CLOAK_IMGS[i], savedSelfCloak[i]);
    }
    bwrite(IMAGES_DRAW_FUNC + IMG_WRAITH_GLOW, DRAW_DECLOAKING);        // Wraith glow 245 -> mode 4
    return 1;
}
```

## Caveats
- **Restrict modes `2` and `4` to controlled unit body/overlay spawn paths.** Never apply them to standalone effects or shared projectiles, and manage building images such as `275` away from fog-snapshot cloning paths.
- **Mode `2` sets standard cloak bits (`0x300`).** Cloak lasts without energy upkeep, yet detectors still reveal the unit and mode `4` or any uncloak routine clears it normally.
- **The drawing-function table is global.** Restore patched rows when no longer needed; `[L]` restores all 10 entries to stock (`0` or `9`).
- **Because cloak flags are gameplay state, switch modes in synced code.** The demo relays `[J]`, `[H]`, `[K]` and `[L]` through a synced alliance command packet. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
