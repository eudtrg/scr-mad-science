# Unused Green Plasma Flamethrower Suite in Bunkers

> Rebinds two bunker-fire sprites and one hero Marine weapon graphic (8 bytes total) to three unused plasma graphics still in stock data. A Bunker holding three Firebats and Jim Raynor shoots green plasma flames, liquid drips and impact bursts, while unloading reverts the Firebats to orange fire on their next shot.

![Demo video](result/video.mp4)

## What the video shows
On a dark Installation floor, an outdoor vanilla squad on the left (3 Firebats and 2 Marines) fires stock orange flames and sparks east, while a Bunker on the right holds 3 Firebats and 1 Jim Raynor Marine. The bottom text shows the active act, total kills and controls.

- **Act 1 (left-right contrast)**: the outdoor squad fires orange fire on the left while the Bunker fires green plasma flames, liquid drips and green impact bursts into West and East Vulture crescents on the right.
- **Act 2 (360-degree sweep)**: passive Vulture targets spawn two at a time clockwise around all eight compass octants (N/NE → E/SE → S/SW → W/NW), sweeping 16-direction plasma streams around the Bunker.
- **Act 3 (`[K]` unload revert)**: after firing green plasma south, unloading the Bunker puts the exact same three Firebats outside, where their next ground attacks immediately burn the same targets with stock orange flames.
- **`[J]`/`[L]`**: `[J]` replays the auto show and `[L]` restores all three DAT entries back to stock.

## Concepts
```
 One-time 8-byte DAT patch (no per-frame triggers)
   ① sprites.dat 378 (2B) ── 421 (orange flame)  -> 419 (green plasma flame, 136 frames)
   ② sprites.dat 377 (2B) ── 306 (bunker flash)  -> 420 (liquid plasma drip, 68 frames)
   ③ weapons.dat   1 (4B) ── flingy 142          -> 164 (sprite 354 -> image 505 green impact)
        │
        ▼ Inside Bunker: 3 Firebats + 1 Jim Raynor (Marine)
   Bunker Firebat shot ── sprite 378 -> image 419 green plasma flame
   Bunker Raynor shot  ── sprite 377 -> image 420 liquid drip + weapon 1 -> image 505 impact
        │
        ▼ Unloaded outside
   Outdoor Firebat     ── own iscript calls imgol 421 directly, reverting to orange on the next shot
```

### ① Unlocking all three plasma graphics in 8 bytes
→ Concept card: [Images and iscript](../../concepts/iscript.md)

Three plasma-themed graphics already sit in stock data without being linked to default bunker shots or Raynor's rifle. Changing two entries in [Sprites.dat - Image](ref:eud-666160) and one entry in [Weapons.dat - Graphics](ref:eud-656ca8) wires all three together.
- **Plasma flame (2B)**: bind bunker Firebat sprite [FlameThrower](ref:dat-sprites-378) (stock [FlameThrower](ref:dat-images-421)) to [Acid Spray (Unused)](ref:dat-images-419), a 136-frame (8 sets × 17 directions, drawing mode `9`, remapping `2`) neon green plasma jet.
- **Liquid plasma drip (2B)**: bind bunker Marine flash sprite [Bunker Overlay](ref:dat-sprites-377) (stock [Bunker Overlay](ref:dat-images-306)) to [Plasma Drip (Unused)](ref:dat-images-420), a 68-frame (4 sets × 17 directions) directional drip spray.
- **Green impact burst (4B)**: switch [Gauss Rifle (Jim Raynor-Marine)](ref:dat-weapons-1) on [Jim Raynor (Marine)](ref:dat-units-20) from [Gauss Rifle Hit](ref:dat-flingy-142) to [Plasma Drip Hit (Unused)](ref:dat-flingy-164), which chains through [Plasma Drip Hit (Unused)](ref:dat-sprites-354) to [Plasma Drip Hit (Unused)](ref:dat-images-505).

```eps
function applyPlasmaSuite() {
    if (!saved) init();
    if (IMG_PLASMA_DRIP < 999) {
        wwrite(SPRITE_IMAGE_TBL + SPR_BUNKER_MARINE * 2, IMG_PLASMA_DRIP);   // 377 -> 420
    }
    if (IMG_PLASMA_FLAME < 999) {
        wwrite(SPRITE_IMAGE_TBL + SPR_BUNKER_FIREBAT * 2, IMG_PLASMA_FLAME); // 378 -> 419
    }
    dwwrite(WEAPON_FLINGY_TBL + WPN_PLASMA_MARINE * 4, FLINGY_PLASMA_HIT);   // weapon 1 -> flingy 164
}
```

### ② Garrison composition and why unloading restores orange flames
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md)

To produce all three effects at once, **garrison both Firebats and Jim Raynor (Marine)** rather than Firebats alone.
- Inside a Bunker, [Terran Firebat](ref:dat-units-32) firing [Flame Thrower (Normal)](ref:dat-weapons-25) spawns sprite `378` (green plasma flame).
- Inside the same Bunker, [Jim Raynor (Marine)](ref:dat-units-20) spawns sprite `377` (liquid drips) and fires weapon `1` with flingy `164` (green impact `505`).
- When Order 111 ([Unload Unit (Transport)](ref:dat-orders-111)) puts those Firebats outside, outdoor Firebats bypass sprite `378` and call `imgol 421` directly inside their own attack iscript. Without reverting any DAT entry, their very next outdoor attack shoots stock orange fire (`421`).

## Caveats
- **Garrisoning only Firebats produces only the plasma flame.** Liquid drips (`377`) and green impact bursts (weapon `1`) come from the accompanying Jim Raynor Marine.
- **All three DAT entries are global.** Every garrisoned Firebat/Marine and every Jim Raynor Marine shares the patched effects; reset (`[L]`) restores stock values (`306`, `421`, `142`).
- **Keep `Sprites.dat - Image` writes below `999`.** Verify that `419`, `420` and their word-pair neighbors stay under `999`.
- **Run patching and restoration in synced code for multiplayer.** The demo relays `[J]`, `[K]` and `[L]` through a synced alliance command packet. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
