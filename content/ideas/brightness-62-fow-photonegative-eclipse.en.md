# Fog-of-War Eclipse Inverted by Brightness 62

> Raising the 1-byte Game Brightness from its default 31 to double that value (62) pushes explored fog right to index 31 (full bright) while pushing active unit vision past the 32-entry fog ramp into darkness. Scouts flying across unexplored black leave bright explored trails behind their dark eclipse holes.

![Demo video](result/video.mp4)

## What the video shows
A snowfield arena is split into a pre-explored gray fog Left Half (6 Bunker/Pylon/Mineral landmarks) and an unexplored black Right Half (7 hidden landmarks). Two P1 Wraiths and two P1 Vultures start on the left while the bottom text shows the active brightness mode (`31` / `62`) and hotkeys.

- **`[J]` Normal Lighting (`31`)**: unit vision is bright, left explored fog is dark gray and right unexplored ground is pitch black.
- **`[K]` Eclipse (`62`)**: the left gray fog flips bright like open snow while the four scouts' own active vision centers invert into dark eclipse holes. Flying right into unexplored black leaves bright explored trails behind the moving dark holes.
- **`[L]` Reset**: restores brightness to `31` and repositions the four scouts at the left starting area.

## Concepts
```
 Game Brightness (0x657A9C, 1 byte · default 31)
   Stock 31   ── Unexplored: 0 (black) · Explored fog: 31 >> 1 = 15 (gray) · Active vision: 31 (bright)
        │
        ▼ Write 62 (0x3E) to the single brightness byte
   Eclipse 62 ── Unexplored: 0 (black)
                 Explored fog: 62 >> 1 = 31 ──▶ top index (31) of the 32×32 fog ramp -> bright
                 Active vision: 62          ──▶ outside normal ramp bounds (0..31)   -> dark
        │
        ▼ As units move
   Passed tiles ── active vision clears while explored state persists -> turns into bright fog (31)
```

### ① How brightness `62` splits explored fog and active vision
→ Concept card: [Shared vision, fog and detection](../../concepts/vision-fog.md)

Every fog pass reads the 1-byte [Game Brightness](ref:eud-657a9c) (default `31`) to populate tile brightness values.
- Unexplored tiles receive `0`, explored fog tiles receive `brightness >> 1` and active vision tiles receive `brightness`.
- At stock `31`, explored fog lands at `15` (dark gray) and active vision lands at `31` (full bright).
- Setting this byte to `62` (`0x3E`) puts explored fog at `62 >> 1 = 31` — the bright top entry of the 32×32 horizontal fog interpolation ramp — while uniform active vision receives `62`, reading past the normal `0`–`31` ramp table and rendering dark.
- Along the boundary, the engine blends neighboring tile values before indexing the ramp, so the center of active vision turns dark and steps smoothly into bright explored fog at the rim.

```eps
const GAME_BRIGHTNESS    = 0x657A9C;
const BRIGHTNESS_NORMAL  = 31;
const BRIGHTNESS_ECLIPSE = 62;

function setBrightness(val) {
    if (hasSaved == 0) {
        savedBrightness = bread(GAME_BRIGHTNESS);
        hasSaved = 1;
    }
    bwrite(GAME_BRIGHTNESS, val);   // 31 -> 62 (1 byte)
    return 1;
}
```

### ② Why moving scouts paint bright trails and how the stage is framed
Active-vision updates write the low byte while leaving the explored bits intact on tiles already visited. When scouts move across unexplored black, the dark `62` hole moves with them and every tile they leave behind settles into `31` (bright explored fog), forming bright trails.
- The inversion itself requires only the 1-byte [Game Brightness](ref:eud-657a9c) write.
- To frame compact eclipse holes cleanly on screen, the stage sets [Units.dat - Sight Range](ref:eud-663238) to `0` (3×3 tiles) on [Terran Wraith](ref:dat-units-8), [Terran Vulture](ref:dat-units-2) and Supply Depots, and writes `1` to [Fog of War Update Counter](ref:eud-51ce98) every 2 ticks (12 Hz) for smooth edge tracking.
- At boot, six temporary Sight-2 revealers explore the Left Half for 2 frames before removal to cache fog ghosts, and [Shared Vision (target-index / trigger-owner bits)](ref:game-fc) is turned off so P2 landmarks never leak vision to P1.

## Caveats
- **Use `62`, not `32`, for full bright explored fog.** Because explored fog computes `brightness >> 1`, `31 × 2 = 62` places explored fog squarely at index `31`.
- **Actual vision and fog-of-war gameplay rules do not change.** Only the rendered brightness inverts; units inside the dark active-vision center are still seen normally, and enemies in bright explored fog remain hidden.
- **Narrowing `Sight Range` to `0` modifies a global DAT row.** When porting the visual trick to another map, write only [Game Brightness](ref:eud-657a9c) unless you also want smaller sight rings.
- **Game Brightness only affects local rendering and can differ per client.** The demo synchronizes `[J]`, `[K]` and `[L]` through an alliance command packet. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
