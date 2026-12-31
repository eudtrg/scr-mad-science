# Directional Shield Petals Blooming Around a Unit

> Enabling rotation on the Protoss shield overlay (image 424), assigning pulsing script 73 and cycling its drawing mode between hits turns each valid shield impact into a colored crescent petal locked at one of 32 tangent angles around the unit.

![Demo video](result/video.mp4)

## What the video shows
On dark Twilight ground, two acts show Dark Archons taking Marine shots from surrounding angles to sculpt multicolored shield armor. The bottom text shows hit-derived petal counts, diagonal glide distance and controls.

- **`[J]` Stock vs Petal Crown (Act 1)**: the left Dark Archon takes hits under stock image `424` (`turns=0`, script `276`), flashing a brief north-only blue flicker. The right Dark Archon takes bracketed hits across 4 cardinals → 16 angles → all 32 angles in 6 cycling draw modes to build a full lotus crown, then glides `139` pixels diagonally after the Marines are cleared with every directional petal intact.
- **`[K]` 3-Shape Gallery (Act 2)**: three Dark Archons take shots only from distinct angle bands — a north 180-degree Umbrella (`15` hits), east/west Twin Wings (`14` hits) and a full 360-degree Crown (`32` hits) side by side.
- **`[L]` Reset**: clears all stage units and restores image `424`'s three DAT entries back to stock (`0`, `9`, `276`).

## Concepts
```
 Stock shield hit overlay (image 424, 68 frames = 17 angles × 4 sets)
   Stock: Graphics Turns = 0 · script 276 (4-frame flash then end) -> ignores angle, vanishes fast
        │
 ① Enable rotation  ── Graphics Turns = 1 (1B)
        │              quantizes hit heading into 32 sectors using frames 0..33 (2 sets + flip)
 ② Sustain pulse    ── Iscript ID = 73 (4B)
        │              Init loops playfram 0 <-> playfram 17 with no self-ending opcode
        │              Death runs wait 1 -> end when the parent dies or is removed
 ③ Stamp per-hit    ── cycle Drawing Function (0, 16, 13, 12, 10, 6) between impacts
                       each overlay latches its draw mode at creation so earlier petals keep theirs
```

### ① 32-direction shield crescents and `mshield.los` offsets
→ Concept card: [Images and iscript](../../concepts/iscript.md) · [Damage multipliers, armor and upgrades](../../concepts/damage-armor.md)

Stock [Shield Overlay](ref:dat-images-424) (`pshield.grp`) already ships with 68 frames (17 angles × 4 sets), but [Images.dat - Graphics Turns](ref:eud-66e860) is `0`, so stock play ignores incoming heading and flashes only the north crescent for four frames.
- A shield overlay spawns only on a **valid shield hit**: shield damage is dealt, the weapon's [Weapons.dat - Damage Type](ref:eud-657258) is non-zero and shield points remain above `0` afterwards. The stage refills [Shield Points](ref:cunit-60) after hits to keep this condition active.
- The engine quantizes the incoming heading into 32 discrete sectors (`(dir - 0x7C) >> 3 & 0x1F`) and reads the tangent offset from the parent unit's ([Protoss Dark Archon](ref:dat-units-63), image [Dark Archon Energy](ref:dat-images-925)) shield overlay table ([Images Shield Overlay Array](ref:eud-52e5c8), `mshield.los`: 17 frames × 32 slots).
- Setting `Graphics Turns` to `1` and [Images.dat - Iscript ID](ref:eud-66ec48) to `73` (`playfram 0 → playfram 17 → goto`) cycles across 34 frames (`0`–`33`, two 17-direction sets with horizontal flip) so each petal wraps around the hit side.

### ② Per-impact color stamping and keeping petals while moving
Each newly created shield overlay copies [Images.dat - Drawing Function](ref:eud-669e28) and its parent-relative offset onto its own image instance.
- Cycling image `424`'s drawing function across six modes (`0` deep blue, `16` cyan, `13` neon green, `12` silver-blue warp, `10` dark shadow, `6` translucent) between impacts stamps new colors without repainting older petals.
- Impacts landing on the exact same tick share that tick's global mode, so the stage staggers Marine shots by 1–2 ticks to separate colors cleanly.
- Because script `73`'s `Init` never terminates on its own, every petal keeps pulsing and tracks all 32 tangent angles across `MoveUnit` movement until the parent dies (`Death`: `wait 1 → end`) or is removed.

```eps
const PALETTE = [0, 16, 13, 12, 10, 6]; // 6 drawing modes cycled per impact

function applyPetal(drawMode) {
    if (!saved) init();
    bwrite(IMG_TURNS + IMG_SHIELD, PETAL_TURNS);        // Graphics Turns = 1 (32 angles)
    if (drawMode < 18) bwrite(IMG_DRAW + IMG_SHIELD, drawMode);
    dwwrite(IMG_ISCRIPT + IMG_SHIELD * 4, PETAL_ISCRIPT); // Iscript ID = 73 (0 <-> 17 loop)
}
```

## Caveats
- **Image `424` is global for every Protoss shield impact.** To contrast stock flashes beside persistent petals as in Act 1, bracket the shots and switch between `applyStock()` and `applyPetal()`.
- **Impact headings quantize into 32 sectors.** Shots from closely adjacent angles stack petals onto the same sector offset.
- **Persistent petals stay in the image pool until their parent is removed.** In long fights with hundreds of hits, cap or clean up units so shield overlays do not exhaust the shared image pool.
- **Maintain non-zero shields and keep table switches synced.** Zeroed shields stop generating petals, and both DAT writes and the demo's `[J]`/`[K]`/`[L]` controls run synced. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
