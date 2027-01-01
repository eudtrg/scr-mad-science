# Five-Layer Lightning Cage From Unused Archon Art

> Binds unused image 547 — which pairs the stock Archon impact GRP with a separate four-arc lightning overlay and script — to Dark Archon Maelstrom and Feedback hit sprites so every cast erupts in a five-layer electric burst over enemy squads.

![Demo video](result/video.mp4)

## What the video shows
On a dark Installation floor, blue P1 Archons and Dark Archons are contrasted against red P2 enemy squads. The bottom text shows the active scene, the combined count of Maelstrom casts and Feedback kills (`Cages`), and the controls.

- **`[J]` Split Contrast (Scene 1)**: two stock Blue Archons on the left fire ordinary single-layer shockwaves at respawning Red Zealots. Two Blue Dark Archons on the right cast Maelstrom and Feedback into a 9-unit Red squad (including two High Templars), bursting five-layer lightning over the stunned troops right beside them.
- **`[K]` Triple Storm (Scene 2)**: three Blue Dark Archons along the bottom arc unleash Maelstrom and Feedback across three Red squads (each one High Templar plus a 6-unit ring, 21 enemies total).
- **`[L]` Stock Reset**: restores all four modified sprite entries to stock and rebuilds Scene 1.

## Concepts
```
 Two image rows sharing the same GRP file (thingy\emsHit.grp)
   Image 548 (script 268) ── stock Archon attack · runs domissiledmg · single shockwave
   Image 547 (script 316) ── unassigned by any stock sprite · no damage opcode
        │                    attaches special overlay (archon.lob) for 4 corner lightning arcs
        ▼
 ① Swap sprites  ── bind Maelstrom (514, 2B) and Feedback (500–502, 6B), 8B total, to 547
        │           leave stock Archon attack sprite (366 -> 548) untouched
        ▼
 ② 5-layer burst ── parent 547 plays frame 0 and wait 1, then spawns 4 child lightning
        │           images (550–553) back-to-back on the same sprite
```

### ① Image 547 — a five-layer lightning script built on the same impact GRP
→ Concept card: [Images and iscript](../../concepts/iscript.md)

Stock Archon attacks follow [Psionic Shockwave (Normal)](ref:dat-weapons-70) → [Psionic Shockwave Hit](ref:dat-sprites-366) → [Psionic Shockwave Hit](ref:dat-images-548) (script `268`). Right next to it sits [Archon Birth (Unused)](ref:dat-images-547), which points to the same `thingy\emsHit.grp` but is never referenced by any stock sprite.
- Image `547` pairs script `316` with a 4-slot [Images.dat - Special Overlay](ref:eud-667b00) (`protoss\archon.lob`).
- Script `316`'s `Init` shows the center frame (`playfram 0`), executes `wait 1`, and then runs two `imguluselo` instructions followed by two `imgoluselo` instructions with no waits between them.
- Those four child overlays are [Psionic Storm Part1](ref:dat-images-550) and [Psionic Storm Part2](ref:dat-images-551) (script `317`), plus [Psionic Storm Part3](ref:dat-images-552) and [Psionic Storm Part4](ref:dat-images-553) (script `318`, with explicit horizontal flips). Together they layer five images from three GRPs (`emsHit.grp`, `elect02a.grp`, `elect02.grp`) on one sprite and end cleanly.

### ② Why it binds to Dark Archon spells instead of Archon attacks
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

Image `548`'s script `268` runs `sigorder 1` and `domissiledmg` to deliver Archon attack damage. Image `547`'s script `316` has no damage instruction, so binding `547` to sprite `366` would stop Archons from dealing damage.
- Instead, bind `547` to pure visual effect sprites spawned after [Protoss Dark Archon](ref:dat-units-63) spell logic has already resolved its stun or damage.
- Editing [Sprites.dat - Image](ref:eud-666160) for Maelstrom ([Maelstrom Hit](ref:dat-sprites-514), stock [Maelstrom Hit](ref:dat-images-998)) takes 2 bytes; adding the three Feedback kill sizes ([Feedback Hit (Small)](ref:dat-sprites-500), [Feedback Hit (Medium)](ref:dat-sprites-501) and [Feedback Hit (Large)](ref:dat-sprites-502), stock [Feedback (Small)](ref:dat-images-979)–[Feedback Hit (Large)](ref:dat-images-981)) totals 8 bytes.
- Maelstrom's stun ([Maelstrom Timer](ref:cunit-124)) and Feedback's energy damage continue through stock spell logic untouched, while the left stock Archons (`366 → 548`) keep dealing normal attacks.

```eps
function writeSpriteImageSafe(sprId, imgId) {
    if (sprId < 517 && imgId < 999) {
        wwrite(SPRITE_IMAGE_TBL + sprId * 2, imgId);
    }
}

function enableBetaArchonCage() {
    if (!saved) init();
    writeSpriteImageSafe(SPR_MAELSTROM,  IMG_BETA_CAGE); // 514 -> 547 (2B)
    writeSpriteImageSafe(SPR_FEEDBACK_S, IMG_BETA_CAGE); // 500 -> 547
    writeSpriteImageSafe(SPR_FEEDBACK_M, IMG_BETA_CAGE); // 501 -> 547
    writeSpriteImageSafe(SPR_FEEDBACK_L, IMG_BETA_CAGE); // 502 -> 547 (8B total)
}
```

## Caveats
- **Do not bind `547` to weapon sprites that rely on `domissiledmg`.** Because script `316` omits `domissiledmg`, restrict it to post-resolution spell, impact or decorative sprites.
- **Keep `Sprites.dat - Image` values below `999`.** The bounds check requires both 16-bit IDs in the same 32-bit word to remain under `999`.
- **Each burst allocates five images on one sprite.** Parent `547` plus four child overlays draw from the shared image pool, so heavy screen congestion can skip child overlays if the pool runs dry.
- **Global sprite table edits must run in synced code.** The demo relays `[J]`, `[K]` and `[L]` through a synced alliance command packet, and `[L]` restores all four rows (`998`, `979`–`981`) to stock. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
