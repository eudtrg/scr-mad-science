# Terrain Contour LiDAR Sized by the Marine Hitbox

> The ground-only iscript opcode grdsprol always checks terrain fit against Marine (ID 0)'s collision box. Stepping that box through three sizes with zero Marines on the map stamps a three-color eroded contour that fades away on its own via finite scripts.

![Demo video](result/video.mp4)

## What the video shows
A Space Platform archipelago links a left peninsula, a 32-pixel narrow bridge and a wide right island, with `0` Marines anywhere on the map. Seven horizontal beams fire from off-screen in three passes to stamp a three-color contour. The bottom HUD shows Marine count (`0`), active pass and half-box size, and live stamp count.

- `[J]` **3-pass auto scan (default)**: Pass 1 Green (half-box `1px`, box `3px` wide) stamps `95` dots across the whole deck and bridge; Pass 2 Cyan (half-box `20px`, box `41px` wide) erodes away the bridge and edges (`48` dots); Pass 3 Gold (half-box `44px`, box `89px` wide) leaves only the deep right-island core (`18` dots, `161` total). Once finished, the finite radar afterglows dissolve back down to `0` live stamps.
- `[K]` **Single pass**: triggers Pass 1, Pass 2 and Pass 3 one step at a time.
- `[L]` **Clear now**: uses an off-screen dummy Pylon sweep to reclaim remaining live stamps in batches of up to 4 without waiting for natural fade-out.

## Concepts
```
 ① 7 horizontal scan beams (Subterranean Spines 109 · 0 damage · sprite 510 → grdsprol 511 every 2f)
        │
        ▼ grdsprol always reads Marine (ID 0)'s Units.dat - Unit Dimensions for terrain-contour checks
 ② Step Marine half-extents (LTRB) across 3 passes (0 Marines on map)
    Pass 1 half  1px (box  3× 3px) → image 523 (Green, finite iscript  5: 250f) → full deck + bridge 95 dots
    Pass 2 half 20px (box 41×41px) → image 524 (Cyan,  finite iscript 19: 200f) → bridge eroded      48 dots
    Pass 3 half 44px (box 89×89px) → image 531 (Gold,  finite iscript 71: 150f) → deep island core   18 dots
        │
        ▼ each finite script reaches end → frees image → engine auto-reclaims empty effect (0 live stamps)
```

### ① `grdsprol` and Marine (ID 0)'s hitbox — eroding terrain with zero Marines
→ Concept card: [Images and iscript](../../concepts/iscript.md) · [Unit collision boxes and building footprints](../../concepts/collision-box.md)

[Subterranean Spines](ref:dat-weapons-109)'s traveling sprite (`510`, iscript `395`) runs `grdsprol` every 2 frames to spawn ground-only stamp sprite `511`.
- When checking whether a coordinate fits on walkable ground, `grdsprol` always passes **unit ID `0` (Marine)'s [Units.dat - Unit Dimensions](ref:eud-6617c8)** into the terrain-contour check, even with zero Marines alive.
- Stepping Marine's four LTRB half-extents through `1px`, `20px` and `44px` (full box widths `3px`, `41px` and `89px`) filters out narrow bridges and edges first, painting three nested terrain contours.

```eps
// Set Marine (ID 0) LTRB half-extents and ground stamp image (sprite 511) per pass (tech.eps)
function configurePass(boxHalf, stampImgId) {
    wwrite(UNITS_BOX_BASE + 0, boxHalf);          // 0x6617C8 (Left)
    wwrite(UNITS_BOX_BASE + 2, boxHalf);          // Top
    wwrite(UNITS_BOX_BASE + 4, boxHalf);          // Right
    wwrite(UNITS_BOX_BASE + 6, boxHalf);          // Bottom
    wwrite(SPRITES_IMAGE + SPRITE_STAMP * 2, stampImgId); // 0x666160 + 511*2
}
```

### ② Disarmed scan beams and finite afterglows — auto-reclaimed at `end`
While the Marine box controls erosion width, building the beam and three fading dot layers also sets weapon, flingy, sprite and image entries.
- Setting [Weapons.dat - Effect](ref:eud-6566f8) to `0` on [Subterranean Spines](ref:dat-weapons-109) removes damage and aggro, while [Weapons.dat - Maximum Range](ref:eud-657470) and [Flingy.dat - Top Speed](ref:eud-6c9ef8) (`12px/f`) produce a clean 24-pixel stamp grid.
- Each pass swaps sprite `511`'s [Sprites.dat - Image](ref:eud-666160) among `523` (5 frames), `524` (11 frames) and `531` (10 frames), pairing [Images.dat - Drawing Function](ref:eud-669e28) with stock finite scripts `5` (`250`f), `19` (`200`f) and `71` (`150`f) in [Images.dat - Iscript ID](ref:eud-66ec48).
- When each script hits `end` and frees its image, the engine automatically reclaims the empty effect object, returning live stamps to `0`.

### ③ Manual `[L]` clear — batch reclamation via dummy Pylon aura slots
Separate from automatic fade-out, pressing `[L]` gathers live `511` sprites from tile rows, writes each into an off-screen dummy Pylon (`156`)'s aura sprite slot, and calls `RemoveUnitAt` in the same tick to schedule cleanup.
- Each batch schedules up to 4 sprites and waits for the next tick's cleanup before sweeping the next batch.

```eps
// Manual [L] only: attach a live stamp sprite to a dummy Pylon (+0xD0) and schedule removal (tech.eps)
CreateUnit(1, UNIT_PYLON, tmpLoc, owner);
if (dwread(NEXT_UNIT) == pyPtr || wread(pyPtr + 0x64) != UNIT_PYLON) return 0;
if (dwread(pyPtr + 0x0C) == 0 || dwread(pyPtr + 0xD0) != 0) return 0;
dwwrite(pyPtr + 0xD0, stampSp);
setloc(tmpLoc, rx1, ry1, rx2, ry2);
RemoveUnitAt(1, UNIT_PYLON, tmpLoc, owner);
```

## Caveats
- **Marine dimensions, weapon, sprite and image edits live in global tables.** Live Marines on the map share the resized hitbox during scans, so call `restoreLidarTech()` once scanning finishes.
- **The `1px`, `20px` and `44px` values are LTRB half-extents.** Full box widths are `3px`, `41px` and `89px`; size half-extents against the corridor width you want to erode.
- **Manual `[L]` cleanup reclaims up to 4 stamps per batch across ticks.** Leave a 1–2 tick pause between batches so previously scheduled sprites finish unlinking before the next scan.
- **Keep table edits and key triggers in synced code.** The demo relays `[J]`, `[K]` and `[L]` through command packets on unused bits of [Player Alliances](ref:game-e544) so all clients stay in sync. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
