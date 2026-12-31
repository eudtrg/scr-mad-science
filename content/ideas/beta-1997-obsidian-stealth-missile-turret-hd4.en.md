# The Black Missile Turret Hidden in Later Frames

> The back 17 frames of the Missile Turret head graphic hold a complete black turret set that stock animations never play. Locking the head to base frame 17 and moving the turn-and-fire script onto its shadow lets silver and black turrets stand side by side.

![Demo video](result/video.mp4)

## What the video shows
On a bright snowfield, two stock silver Missile Turrets stand on the left and two black Missile Turrets using the back frames stand on the right. The bottom text shows both sides, Overlords downed or turrets destroyed, and the hotkeys.

- **Sweep (start)**: all four turrets start facing north and sweep through every direction in step across all 17 mirrored frames (32 headings).
- **`[J]` Air Raid**: three P2 Overlords (60% HP, speed upgraded) fly down the center while both the silver and black pairs track and fire anti-air missiles to shoot them down.
- **`[K]` Tanks**: two P2 Siege Tanks roll in from left and right and destroy all four turrets (the stage raises tank cannon damage to 250 to keep the demolition brisk).
- **`[L]` Reset**: clears the arena, restores stock DAT entries and rebuilds both pairs.

## Concepts
```
 Missile Turret head graphic (image 297, 34 frames total)
   frames  0..16 ── silver head, 17 directions (used by stock script 120)
   frames 17..33 ── black head, 17 directions (never played in stock)
        │
 ① Lock head   ── set image 297 to script 224 (holds playfram 17), Full=0
        │         base frame 17 + heading (0..16) stays strictly in 17..33
 ② Move logic  ── give shadow (298) the stock head script 120, Full=1
        │         the shadow drives turn1cwise and anti-air attack instead
 ③ Trim extra  ── set the extra shadow (407) spawned by 224 to script 250 (vanish)
        ▼
 Restore right after spawn ── images latch their script at creation, so silver & black coexist
```

### ① The 34-frame head artwork and locking base frame 17
→ Concept card: [Images and iscript](../../concepts/iscript.md)

A stock [Terran Missile Turret](ref:dat-units-124) begins on [Missile Turret (Base)](ref:dat-sprites-259) with base image `296` (script `119`). Its `Init` attaches [Missile Turret (Base) Shadow](ref:dat-images-298), and its `Built` animation attaches [Missile Turret (Turret)](ref:dat-images-297).
- Head image `297` holds 34 frames. The engine converts [Current Direction 1](ref:cunit-21) via `q = (dir + 4) >> 3`, flipping horizontally and using `32 - q` above `16` to get a `0`–`16` direction offset.
- Adding that offset to the image's base frame picks the drawn frame. Stock script `120` uses base frame `0` (`0`–`16`, silver), whereas script `224` executes `playfram 17` followed by a `wait 125` loop, locking every facing to frames `17`–`33` (black).
- Setting [Images.dat - Iscript ID](ref:eud-66ec48) to `224` and [Images.dat - Use Full Iscript](ref:eud-66d4d8) to `0` on image `297` keeps the head from ever jumping back into the front `0`–`16` frame set while turning.

### ② Handing turn-and-fire to the shadow and cleaning the extra overlay
Script `224` holds frame `17` but neither rotates nor attacks. Moving stock script `120` onto shadow image `298` on the same sprite restores both behaviors.
- Shadow `298` normally runs script `275` (`followmaingraphic` only). Switching it to script `120` with `Use Full Iscript = 1` runs `turn1cwise` and `attack` on the turret so radar sweeping and missile firing work normally.
- Script `224` also spawns an extra ground shadow ([Zerg Gas Sac Shadow](ref:dat-images-407)). Setting that image's script to `250` (`wait 2; end`) clears it two frames after creation.
- Each image latches its script ID when created. Calling `applyBlackTurret()`, spawning the black turrets and immediately calling `restoreStock()` keeps existing black turrets intact while any later turrets spawn silver.

```eps
function applyBlackTurret() {
    init();
    dwwrite(IMAGE_ISCRIPT_TBL + IMG_TURRET_HEAD   * 4, ISC_HOLD_FRAME_17); // 297 -> 224
    bwrite(IMAGE_FULLISC_TBL  + IMG_TURRET_HEAD,       0);
    dwwrite(IMAGE_ISCRIPT_TBL + IMG_TURRET_SHADOW * 4, ISC_TURN_AND_FIRE); // 298 -> 120
    bwrite(IMAGE_FULLISC_TBL  + IMG_TURRET_SHADOW,     1);
    dwwrite(IMAGE_ISCRIPT_TBL + IMG_EXTRA_SHADOW  * 4, ISC_VANISH);        // 407 -> 250
}
```

## Caveats
- **Restore the global image table right after spawning.** Keep the patch window limited to black-turret creation so later silver turrets and anything using image `407` stay normal.
- **SCV-constructed turrets attach their head at completion.** Trigger-created turrets run `Built` immediately, whereas SCV construction attaches image `297` when the building finishes, so the patch must cover completion.
- **The black head uses a different death script than silver.** Unlike stock `120`, script `224` spawns explosion overlay `332` before ending in its `Death` header, cleaning up alongside the base and shadow.
- **Run the patch and spawn window in synced code for multiplayer.** The demo's `[J]`, `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
