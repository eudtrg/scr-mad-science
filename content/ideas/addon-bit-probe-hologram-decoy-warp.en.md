# Pylons That Warp Six Tiles Left Into a Probe Hologram

> Setting the Addon flag and a 192-pixel X offset on the Pylon makes a translucent Probe hologram trail six tiles left during placement. Clicking the right-hand green grid checks that tile, then sends the Probe six tiles left to warp an off-grid Pylon.

![Demo video](result/video.mp4)

## What the video shows
A Space Platform arena is split down the middle by three Khaydarin Crystals. The right half is the player's click zone and the left half is where the Pylons actually warp in. The bottom HUD shows the active mode, left and right Pylon counts, and how many Pylons sit off-grid.

- `[J]` **Decoy Warp mode**: opening Build Pylon on the Probe displays the green 2×2 grid under the cursor along with a translucent Probe hologram trailing six tiles to the left. Repeating the build button and right-side grid click three times sends the Probe across the center line to warp three off-grid Pylons on the left while leaving 0 Pylons in the clicked right zone.
- `[K]` **Vanilla mode**: restores both DAT entries to stock values. Clicking the right green grid warps Pylons directly at the clicked right spots.
- `[L]` **Reset**: clears the arena and restores starting units and minerals in the active mode.

## Concepts
```
 ① Patch two Units.dat entries (Protoss Pylon #156)
    Advanced Flags  |= 0x02 (Addon bit)
    Addon Placement  = (X: 192 px = 6 tiles, Y: 0)
        │
        ▼ Probe opens Build Pylon preview
 ② Two-slot placement preview
    Right cursor (slot 1): Pylon 2×2 green grid
    6 tiles left (slot 0): active Probe hologram (23×23 box → 0×0 tiles, no grid drawn)
        │
        ▼ Left-click the right green grid
 ③ Two-stage check then left-shifted build target
    Validates clicked right tile first ─▶ on pass, checks tile shifted -192 px left
    ─▶ adds half Probe size (+11 px, +11 px) and passes to Build (Probe)
```

### ① Addon flag and horizontal offset — pairing the Probe as a host preview
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md)

The patch sets the Addon bit (`0x02`) in [Units.dat - Advanced Flags](ref:eud-664080) for [Protoss Pylon](ref:dat-units-156) and writes `(192, 0)` (6 tiles horizontally) to its [Units.dat - Addon Placement](ref:eud-6626e0) slot. Both entries are written as two DWORDs and saved beforehand so stock behavior can be restored cleanly.
- When building a structure with the Addon flag set, the placement UI pairs the active builder ([Protoss Probe](ref:dat-units-64)) as the host partner in a two-slot preview.
- Slot 1 under the cursor draws the Pylon's 2×2 placement grid, while slot 0 six tiles to the left renders a translucent hologram of the Probe moving in lockstep.
- Because a Probe's [Units.dat - Building Dimensions](ref:eud-662860) are `23×23` pixels (`0×0` tiles), no colored tile grid is painted beneath the left Probe preview.

```eps
const UID_PYLON           = 156;
const ADDON_BASE_UID      = 106;
const ADDR_PYLON_FLAGS    = 0x664080 + UID_PYLON * 4;                   // Advanced Flags
const ADDR_PYLON_ADDONPOS = 0x6626E0 + (UID_PYLON - ADDON_BASE_UID) * 4; // Addon Placement XY
const FLAG_ADDON          = 0x00000002;
const DECOY_OFFSET_X      = 192;                                        // 6 tiles left

function enablePylonDecoyWarp() {
    initOriginals();
    dwwrite(ADDR_PYLON_FLAGS, origFlags | FLAG_ADDON);
    dwwrite(ADDR_PYLON_ADDONPOS, DECOY_OFFSET_X);
    active = 1;
}
```

### ② Right-side validation and shifted warp — check right, build left
→ Concept card: [Current order](../../concepts/current-order.md)

When the player clicks the right-hand green 2×2 grid, the engine does not ignore the click spot: it **validates buildability on the clicked right tile first**. If that check fails, the left-side check is skipped and no build order is issued.
- Once the right tile passes, the engine subtracts the addon offset (`X - 192`), checks the left tile, and forwards the shifted coordinates to [Build (Probe)](ref:dat-orders-31) via [Order Target X](ref:cunit-58) and [Order Target Y](ref:cunit-5a).
- Adding half the paired Probe's dimensions (`+11` px on both axes) places the warped Pylon center at `((tx - 6) * 32 + 11, ty * 32 + 11)`. Both coordinates have remainder `11` modulo 32, shifting 213 px horizontally and 21 px vertically from a stock Pylon center on the clicked tile.

## Caveats
- **The clicked right tile must still be buildable.** Placement checks the right 2×2 footprint first, so clicking blocked terrain never warps on the left even when the left spot is open.
- **The reference tile shifts six tiles left and the center shifts 11 pixels further.** Half the Probe's size is added to both X and Y, yielding off-grid Pylons.
- **Both DAT entries are shared by every player's Pylons.** Restore the saved flags and addon offset whenever you want normal placement back.
- **Apply DAT edits on the same frame for all players in multiplayer.** The demo's `[J]`, `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
