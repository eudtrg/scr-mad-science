# D3D11 Cloak Shader That Dissolves Blue First

> Under Direct3D 11 with Real-Time Lighting off, drawing mode 5 (VisionCloaking) compares each pixel's red channel against the dissolve threshold. Low-red blue crystals, Fleet Beacon orbs and Archons turn translucent early while high-red Dark Archons and golden frames linger longer before settling into translucent cloak.

![Demo video](result/video.mp4)

## What the video shows
Two arenas contrast stock opaque rendering against drawing mode `5`'s channel-split dissolve. The bottom text shows the active scene, wave or pulse number and controls.

- **`[J]` 7-Step Prism Wave (Scene 1)**: the far-left column stays permanently in stock mode `0` (Mineral, Pylon, Archon and Dark Archon). Seven columns to its right respawn 4 frames apart on a 32-frame cycle under mode `5`, rippling a staircase where blue minerals, Archons and Pylon crystals fade early while crimson Dark Archons and golden rims hold longer.
- **`[K]` 1:1 Mirror Contrast (Scene 2)**: six stock mode `0` units on the left (Pylon, Mineral, Fleet Beacon, Forge, Archon and Dark Archon) mirror six mode `5` units on the right pulsing every 34 frames so blue cores dissolve into glass beside red and gold shells.
- **`[L]` Stock Reset (Scene 3)**: restores all 10 patched images to `0` and displays all 32 Arena 1 units opaque.

## Concepts
```
 Draw mode 5 (VisionCloaking · steps 1..8 every 4 game frames -> mode 6 on 29th update)
   ├─ Pass 1: renders the full sprite at 50% translucent alpha
   └─ Pass 2: part-solid pass (Direct3D 11 with Real-Time Lighting off)
              compares the pixel's Red (R) channel against the step threshold
        │
        ├─ Low-Red pixels  (blue Mineral, Archon, Pylon crystal, Fleet Beacon orb) -> fade early
        └─ High-Red pixels (crimson Dark Archon, golden Protoss armor/frames)      -> fade last
        │
        ▼ 29th update (step 8 reached)
   Switches to mode 6 (translucent cloak) + sets owning unit Status Flags |= 0x300
```

### ① Two-pass mode `5` dissolve and red-channel separation
→ Concept card: [Images and iscript](../../concepts/iscript.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

Creating a unit with [Images.dat - Drawing Function](ref:eud-669e28) set to `5` (`VisionCloaking`) advances the image through steps `1`–`8` (one step every 4 game frames) and switches it to translucent mode `6` on the 29th update.
- During the intermediate steps, the renderer layers a translucent base pass with a thresholded opaque pass.
- **Under Direct3D 11 with Real-Time Lighting off**, the part-solid shader tests each pixel's red channel against the step threshold.
- Low-red blue artwork — [Mineral Field (Type 1)](ref:dat-units-176) ([Mineral Field Type1](ref:dat-images-347)), [Protoss Archon](ref:dat-units-68) ([Archon Energy](ref:dat-images-134)–[Archon Swirl](ref:dat-images-136)), [Protoss Pylon](ref:dat-units-156) ([Pylon](ref:dat-images-189)) crystal, [Protoss Fleet Beacon](ref:dat-units-169) ([Fleet Beacon](ref:dat-images-208)) orb and [Protoss Forge](ref:dat-units-166) ([Forge](ref:dat-images-167)) vents — turns translucent in the early steps.
- High-red crimson [Protoss Dark Archon](ref:dat-units-63) ([Dark Archon Energy](ref:dat-images-925)–[Dark Archon Swirl](ref:dat-images-927)) and golden Protoss armor frames stay opaque relatively longer, creating an X-ray cross-section contrast.

### ② Bracketed spawning and the 7-column rolling wave
Each image copies its drawing function at spawn time. Wrapping `CreateUnit` with `beginPatchedSpawn()` (mode `5`) and `endPatchedSpawn()` (stock `0`) lets stock mode `0` reference units coexist beside mode `5` wave units of the exact same types.
- In Scene 1, once the reference column's Archon and Dark Archon finish attaching their stock `Init` overlays at tick 20, mode `5` stays active while columns `1`–`7` respawn 4 frames apart (`age 2..26` on a 32-frame cycle).
- Because mode `5` also sets cloak flags (`0x300`) upon finishing step `8`, the stage sets P1's bit (`| 1`) in [Visibility Status](ref:cunit-e4) on neutral minerals so they remain visible as 50% glass instead of disappearing.

```eps
// 10 unit images: Mineral (347), Archon (134..136), Dark Archon (925..927), Pylon (189), Fleet Beacon (208), Forge (167)
function beginPatchedSpawn() {
    saveStock();
    for (var i = 0; i < IMG_COUNT; i++) {
        bwrite(IMAGES_DRAW_FUNC + XRAY_IMGS[i], DRAW_VISION_CLOAKING); // mode 5
    }
}

function endPatchedSpawn() {
    for (var i = 0; i < IMG_COUNT; i++) {
        bwrite(IMAGES_DRAW_FUNC + XRAY_IMGS[i], savedDrawModes[i]);    // restore stock 0
    }
}
```

## Caveats
- **The red-channel color split requires Direct3D 11 with Real-Time Lighting off.** Enabling Real-Time Lighting or running on OpenGL does not produce this same red-channel separation.
- **Red and gold pixels still turn translucent once the transition finishes.** The contrast is a relative fade-order split across the intermediate steps before the 29th update switches the whole sprite to mode `6`.
- **Mode `5` writes real cloak flags (`0x300`) on completion.** Because cloak flags are gameplay state, run mode changes in synced code; the demo relays `[J]`, `[K]` and `[L]` via a synced alliance command packet. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
- **Limit mode `5` to controlled unit-creation paths.** Avoid standalone effects or fog-snapshot paths on these 10 image IDs and restore all 10 to `0` on `[L]` reset.
