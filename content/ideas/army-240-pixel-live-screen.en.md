# An Archon Legion Fighting in 50 Rotating Ring Colors

> Gives 50 Archons owned by one player 50 extended color slots (14–63) and cycles a 50-color palette wave every 2 ticks. The legion forms a spectrum grid, dances along three nested orbits and charges into combat with every ring glowing in its live color.

![Demo video](result/video.mp4)

## What the video shows
Fifty P2 Archons line up in a 10×5 grid at the center of the arena, each wearing a different rotating team-color ring. The bottom text reports the current scene, surviving rings, fallen enemies and hotkeys.

- **Spectrum grid (start)**: all 50 Archons hold 50 distinct Space Platform palette colors in place for 96 ticks.
- **Three-lane orbit**: 26 Archons on the outer loop (clockwise), 16 on the middle loop (counterclockwise) and 8 on the inner loop (clockwise) follow ordinary move orders while the 50-color wave shifts one slot every 2 ticks.
- **`[K]` Battle**: the 50 P2 Archons attack-move east into P4 Zergling, Hydralisk and Marine waves (up to 176 enemies across two waves), fighting with stock [Psionic Shockwave (Normal)](ref:dat-weapons-70) while the 50-color wave keeps rolling every 2 ticks.
- **`[J]` Replay**: restores the drawing functions, clears units and deaths, and rebuilds the 50-color legion from scratch.

## Concepts
```
 ① Seal color stamps ── at map load, locate 50 THG2 seed sprites (Player ID 14–63)
        │               and detach them permanently from the free sprite list
        ▼
 ② Inherit via morph ── remove the initial Archon sprites, attach the stamps and run
        │               Order 42 into Archon again so each new sprite copies ID 14–63
        ▼
 ③ Tune visuals      ── set outer cloud (134) to mode 3 and inner core (135) to mode 6
        │               while keeping ring (136) on stock mode 0 to highlight the 50 colors
        ▼
 ④ 2-tick color wave ── rotate 50 palette bytes in the score/stat area every 2 ticks
```

### ① Seal color stamps — keep 50 sprites with owners 14–63
→ Concept card: [Unit linked lists and free pool](../../concepts/unit-lists.md)

Writing `12` or higher directly into a sprite's [Player ID](ref:csprite-0a) through EUD is ignored by the engine. Instead, 50 standalone sprites ([Glave Wurm Trail](ref:dat-sprites-367)) placed in the CHK `THG2` chunk spawn with owner bytes `14`–`63` intact.
- Right after map load, scan the sprite pool for entries whose [Sprite ID](ref:csprite-08) is `367` and whose owner is `14`–`63`, storing all 50 pointers in `stamp[]`.
- Once a seed finishes playing and enters the free list, both [Previous Entry](ref:csprite-00) and [Next Entry](ref:csprite-04) are non-zero. Link its two neighbors together and zero both pointers on the stamp to detach it permanently.
- Because these 50 detached stamps are never handed out again, rebuilding the legion can reuse the same stamps indefinitely.

### ② Inherit via morph — copy slots 14–63 onto 50 live Archons
→ Concept card: [Images and iscript](../../concepts/iscript.md)

Temporarily set the Archon main image's [Images.dat - Iscript ID](ref:eud-66ec48) to `250` (`wait 2; end`) during creation so each Archon's initial sprite deletes itself while the unit slot stays alive. Once [Sprite](ref:cunit-0c) is zero, attach a stamp and run Order 42 ([Unit Morph](ref:dat-orders-42)) into [Protoss Archon](ref:dat-units-68).
- Before morphing, clear [Units.dat - Construction Animation](ref:eud-6610b0) for Archon (`68`), write `68` into [Build Queue 1](ref:cunit-98), set [Build Queue Slot](ref:cunit-a4) to `0`, [Main Order State](ref:cunit-4e) to `2` and bit `4` of [Order Signal](ref:cunit-4f).
- Morph completion copies the previous sprite's [Player ID](ref:csprite-0a) onto the new Archon sprite. The unit's own [Player ID](ref:cunit-4c) stays P2 while its display color slot becomes `14`–`63`.
- One frame later, subtract `1` from the double-counted [Completed Unit Counts Table](ref:game-5cf4) entry and move each Archon from its stamp position back to its grid slot.

```eps
function wearStamps() {
    cloakBirth();
    for (var i = 0; i < PIXELS; i++) {
        var u = unitOf[i];
        if (u != 0) {
            var uid = wread(u + 0x64);
            dwwrite(BIRTH_IMAGE + uid * 4, 0);        // clear construction animation
            dwwrite(u + 0x0C, stamp[i]);              // attach color stamp sprite
            wwrite(u + 0x98, uid);                    // Build Queue 1 = Archon
            bwrite(u + 0xA4, 0);                      // Build Queue Slot = 0
            bwrite(u + 0x4E, 2);                      // Main Order State = 2
            bwrite(u + 0x4F, bread(u + 0x4F) | 4);    // Order Signal completion bit
            bwrite(u + 0x4D, ORDER_MORPH);            // Unit Morph (42)
        }
    }
}
```

### ③ Visual tuning and 2-tick color wave — isolate the rings and cycle 50 stat bytes
While the morph runs through the Archon merge frames and attaches child images, adjust [Images.dat - Drawing Function](ref:eud-669e28). Set the outer cloud ([Archon Energy](ref:dat-images-134)) to cloaking refraction mode `3` so its blue color drops out into a faint shimmer, and set the inner core ([Archon Being](ref:dat-images-135)) to translucent mode `6` so attack script `148` stays intact. The rotating ring ([Archon Swirl](ref:dat-images-136)) keeps stock mode `0` and its 15-frame loop `149`, rendering a high-team-color ring whose final RGB combines each palette index with the artwork's shading.
- For slots `8` and above, the renderer skips the extended color table and reads one byte at `8 × slot` past [Unit Color Table](ref:game-2c86) as a tileset palette index.
- Slots `14`–`63` map to logical addresses `0x581DE6`–`0x581F6E` at an 8-byte stride, overlapping the third byte of score and stat dwords across [Unit Count for Score](ref:game-2d54), [Score Unit Total](ref:game-2de4), [Score Kill Total](ref:game-2e14) and [Building Count for Score](ref:game-2ea4).
- Because only P2 and P4 own units in this map, odd players' counters remain untouched. During the orbit and battle scenes, shifting all 50 palette bytes by one step every 2 ticks produces a 100-tick color wave, with a per-tick check watching for overwrites.

```eps
function setPixel(i, palette) {
    shown[i] = palette;
    // Masked write to the third byte at Unit Color Table (0x581D76) + 8 * (14 + i)
    SetMemoryXEPD(EPD(COLOR_CELL - 2) + (FIRST_OWNER + i) * 2, SetTo, palette * 65536, 0xFF0000);
}
```

## Caveats
- **Slots 14–63 borrow bytes from other players' score and stat tables.** If odd players (P1, P3, P5, etc.) train units or construct buildings, their stat updates collide with these color bytes. Restrict unit ownership to even players (P2 and P4) or pick unused counter offsets.
- **Finish sealing all 50 stamps before creating the first unit.** Spawning units while seed sprites are still in the free list can steal stamp slots.
- **Collision box and drawing functions are global tables.** The demo shrinks Archon's [Units.dat - Unit Dimensions](ref:eud-6617c8) to 19×19 to pack 50 rings cleanly, and restores the drawing functions at tick 48 after the merge frames finish.
- **Run stamp attachment and morphing in synced code for multiplayer.** The demo's `[J]` and `[K]` keys read [Virtual Key Array](ref:eud-596a18) directly for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
