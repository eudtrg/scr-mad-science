# Turning Click Rings and Rally Markers Into Blasts

> Empty-ground right-click rings and ground rally markers share the same dedicated cursor-marker sprite. Changing its iscript ID to Yamato Flame or Cyan Plasma and rebuilding it in one tick makes right-clicks, Shift chains and Barracks selection erupt in blasts.

![Demo video](result/video.mp4)

## What the video shows
A friendly Vulture waits on the left and a Barracks with a preset ground rally point sits above. The bottom HUD shows the active cursor-marker mode (Stock Green, Yamato Flame or Cyan Plasma).

- **Stock baseline**: selecting the Vulture and right-clicking open ground flashes the normal five-frame green click ring.
- `[J]` **Yamato Flame (247)**: rebuilds the cursor-marker image with the Yamato Flame script. Right-clicking open ground or Shift-chaining four waypoints erupts a blazing Yamato pillar at every click spot.
- `[K]` **Cyan Plasma (232)**: switches the cursor marker to a glowing cyan plasma orb script. Right-clicking empty ground or selecting the Barracks flashes a cyan orb right at the preset rally spot.
- `[L]` **Stock Reset (288)**: rebuilds the cursor marker back to the stock green ring and resets the Vulture to its starting spot.

## Concepts
```
 ① Empty-ground right-click / ground rally ── share the dedicated cursor marker (sprite 318 · image 445)
        │
 ② Edit 4 bytes at Images.dat - Iscript ID[445] (0x66F33C)
    stock 288 ─▶ 247 (Yamato Flame) or 232 (Cyan Plasma)
        │ (sprite slot 0 already exists and caches the old iscript header)
        ▼
 ③ One-tick rebuild via off-screen helper unit
    Temporarily point helper Overlord's Sprite ─▶ slot 0 (0x629D98)
    Set Order Signal |= 4 + Zerg Birth (Order 41) for 1 tick ─▶ rebuilds image 445
    Next tick restore helper's original Sprite ─▶ every click & rally plays the new blast
```

### ① Shared cursor marker and 4-byte script swap
→ Concept card: [Images and iscript](../../concepts/iscript.md)

Ground click confirmation and ground rally markers both reuse the dedicated [Cursor Marker](ref:dat-sprites-318) object (image [Cursor Marker](ref:dat-images-445)). Stock image 445 renders `blackx.grp` with iscript `288`, flashing five frames before hiding.
- Writing any valid script ID (`0..410`) such as `247` (Yamato Gun flame) or `232` (Scarab cyan plasma orb) to entry 445 of [Images.dat - Iscript ID](ref:eud-66ec48) (`0x66F33C`, 4 bytes) updates the template.
- Because the cursor-marker sprite is already created in pool slot `0` (`0x629D98`) at match start and caches its old iscript header, changing those 4 DAT bytes alone does not alter the live ring.

### ② One-tick helper rebuild — reconstructing image 445 on slot 0
→ Concept card: [Current order](../../concepts/current-order.md)

After confirming slot `0` holds [Sprite ID](ref:csprite-08) `318`, the script temporarily rebinds an invincible off-screen helper (P6 Overlord)'s [Sprite](ref:cunit-0c) pointer to slot `0` for one tick.
- Setting bit `4` in [Order Signal](ref:cunit-4f), zeroing [Main Order State](ref:cunit-4e), and setting [Main Order ID](ref:cunit-4d) to [Zerg Birth](ref:dat-orders-41) makes the engine rebuild image `445` on slot `0` using the newly written iscript entry.
- On the very next tick, `finishClickRingRebuild()` restores the helper's original [Sprite](ref:cunit-0c) pointer and puts it back on [Hold Position (Normal)](ref:dat-orders-107), preventing double updates or leaked slots.
- Whenever the player right-clicks empty ground or selects a Barracks with [Rally - Rally Coordinates](ref:cunit-f8) set, the engine moves and wakes slot `0`, playing the new blast script.

```eps
const IMG_ISCRIPT_CURSOR = 0x66F33C; // Images.dat - Iscript ID[445]
const CURSOR_SPRITE      = 0x629D98; // cursor marker sprite slot 0
const ORD_ZERG_BIRTH     = 41;

function setClickRingScript(helperUnit, helperUid, helperOwner, parkLoc, scriptId) {
    if (scriptId >= 411 || wread(CURSOR_SPRITE + 0x08) != 318) return 0;
    dwwrite(IMG_ISCRIPT_CURSOR, scriptId);          // 4-byte script swap
    savedSprite   = dwread(helperUnit + 0x0C);
    pendingHelper = helperUnit;
    dwwrite(helperUnit + 0x0C, CURSOR_SPRITE);      // temporarily bind slot 0
    MoveUnit(1, helperUid, helperOwner, $L("Anywhere"), parkLoc);
    bwrite(helperUnit + 0x4E, 0);
    bwrite(helperUnit + 0x4F, bread(helperUnit + 0x4F) | 4);
    bwrite(helperUnit + 0x4D, ORD_ZERG_BIRTH);      // 1-tick image rebuild
    return 1;
}
```

## Caveats
- **Triggers on empty-ground clicks and configured ground rallies.** Right-clicking a unit can route through a separate unit-indicator path, and buildings whose rally coordinate is `0` or equal to the building's own position skip drawing the marker.
- **Editing the 4 DAT bytes alone does nothing.** You must pair the table write with the helper pointer swap, 1-tick rebuild order and next-tick restoration.
- **Guard the script ID range and slot 0.** Keep script IDs within `0..410` and verify slot `0` still has [Sprite ID](ref:csprite-08) `318` before rebuilding.
- **Run the rebuild on the same frame for every player in multiplayer.** The demo's `[J]`, `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) locally and relay them through unused [Player Alliances](ref:game-e544) bits. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
