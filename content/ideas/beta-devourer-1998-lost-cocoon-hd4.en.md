# Devourer Hatching From Its Unused Spiked Cocoon

> Devourer birth image 917 contains not only its shell-burst animation but a complete pulsing spiked cocoon idle loop. Binding the shared cocoon sprite to image 917 ahead of time brings back the spiked cocoon from morph start through staggered hatching.

![Demo video](result/video.mp4)

## What the video shows
On bright Desert sand, three left Mutalisks and six right Mutalisks morph side by side. The bottom text shows the active act, cocoon counts on both sides, bursts reaching completion, hatched Devourers and controls.

- **Acts 1–2 (morph and pulsing contrast)**: the left three Mutalisks morph first into stock shared cocoons (image `11`). Once the patch activates, the right six morph every 12 ticks (0.5 s) into large pulsing spiked cocoons (image `917`), and clicking the center hero cocoon displays its selection ring and wireframe.
- **Act 3 (6-step chain hatch)**: after the left three hatch, the right six burst open in a 12-tick staircase to hatch nine Devourers in total.
- **Act 4 (encore)**: all nine hatched Devourers glide outward into an escort ring while three fresh Mutalisks fly to the center and morph into three more spiked cocoons.
- **`[J]`/`[K]`/`[L]`**: `[J]` replays the auto show, `[K]` opens manual mode to morph Mutalisks yourself with the patch live, and `[L]` restores all four modified DAT entries back to stock.

## Concepts
```
 Stock Devourer morph
   Waits in shared cocoon (sprite 137 -> image 11) ──▶ creates image 917 only at hatch
                                                       and immediately jumps to anim 13 (0..6 burst)
                                                       (Init's 8..10 pulsing loop never runs)
        │
 ① Swap cocoon art  ── bind sprite 137 to image 917 (2B) -> plays 8..10 pulsing loop while morphing
 ② Enable clicking  ── flip Clickable 0 -> 1 on image 917 (1B) -> cocoon becomes selectable
 ③ Skip 2nd hatch   ── zero Devourer (62) Construction Animation 917 -> 0 (4B) -> single burst
 ④ Demo pacing      ── shorten morph time 600 -> 144 ticks (2B) + stagger Order 42 by 12 ticks
```

### ① Waking the cocoon idle loop inside birth image 917
→ Concept card: [Images and iscript](../../concepts/iscript.md)

In stock play, [Zerg Mutalisk](ref:dat-units-43) morphing into a Guardian or [Zerg Devourer](ref:dat-units-62) always goes through the shared [Mutalisk Cocoon](ref:dat-units-59) ([Guardian Cocoon](ref:dat-sprites-137) → [Guardian Cocoon](ref:dat-images-11)). Only at hatch completion does the engine create [Devourer Birth](ref:dat-images-917) (script `358`) from [Units.dat - Construction Animation](ref:eud-6610b0).
- When image `917` spawns, `Init` touches intro frame `7`, and the hatch routine immediately switches to animation `13` (frames `0`–`6` burst → `sigorder 4`). As a result, `Init`'s `waitrand 10..15` and looping frames `8`–`10` never get to play during morph waiting.
- Writing `917` to sprite `137` in [Sprites.dat - Image](ref:eud-666160) (2 bytes) makes every new cocoon spawn directly on image `917` and script `358`, pulsing through frames `8`–`10` for the entire morph duration.
- Neighbor sprite `136` holds `10`, so both 16-bit IDs (`10` and `917`) in the same 32-bit word pass the `< 999` check.

### ② Remaining fields for clickability, single burst and staggered hatching
→ Concept card: [Build queue](../../concepts/build-queue.md)

Swapping only the 2-byte image link leaves the cocoon unclickable and risks a double hatch sequence, so `applyLostCocoon()` writes four fields (9 bytes total).
- **Clickability (1B)**: stock image `917` has [Images.dat - Clickable](ref:eud-66c150) set to `0`. Setting `1` enables normal mouse selection, selection circles and status panels.
- **Skip extra hatch animation (4B)**: because the cocoon already runs image `917` and plays animation `13` once on completion, clearing [Units.dat - Construction Animation](ref:eud-6610b0) on unit `62` (`917 → 0`) skips the redundant birth overlay.
- **Morph pacing and 12-tick stagger (2B)**: the demo sets [Units.dat - Build Time](ref:eud-660428) to `144` (6.0 s) on both sides, starts Order 42 ([Unit Morph](ref:dat-orders-42)) on the left three first so they keep stock image `11`, then enables the patch and orders the right six 12 ticks apart for the rolling staircase.

```eps
function applyLostCocoon() {
    if (saved == 0) init();
    writeSpriteImageSafe(SPR_COCOON, IMG_LOST_COCOON); // sprites.dat 137 -> 917 (2B)
    bwrite(IMAGE_CLICK_TBL    + IMG_LOST_COCOON, 1);   // Clickable 0 -> 1 (1B)
    dwwrite(UNIT_CONSTR_TBL   + UID_DEVOURER * 4, 0);  // skip extra hatch pass (4B)
    wwrite(UNIT_BUILDTIME_TBL + UID_DEVOURER * 2, DEMO_MORPH_TIME); // demo 144 ticks (2B)
}
```

## Caveats
- **Never cancel a morphing spiked cocoon.** Script `358` has no cancel (`SpecialState2`) animation, so disable morph cancellation while using this setup.
- **Sprite `137` is shared with Guardian morphs.** Any Mutalisk starting a Guardian morph while the patch is active also spawns on image `917`; start stock cocoons before patching if both appearances must coexist.
- **All four global DAT fields must be changed and restored in synced code.** Reset (`[L]`) restores `11`, `0`, `917` and `600`. The demo relays `[J]`, `[K]` and `[L]` via a synced alliance command packet. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
