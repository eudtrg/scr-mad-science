# Drag-Box Priority Magnet Picking 12 Core Units From 60

> Raising core units' elevation to 5–11 removes Y-position bias in 12-unit drag selection, and zero-locking their sprite index creates a tie across the tier. Peers stop evicting each other while pushing out all 48 grunts so one box drag grabs all 12 Archons and High Templars.

![Demo video](result/video.mp4)

## What the video shows
A 60-unit crowd stands on an Ashworld stage: four dense bands of 48 grunts (24 Marines and 24 Zerglings) surrounding two inner lanes of 12 core units (6 Archons and 6 High Templars). No trigger injects orders—every drag box and right-click is real player input. The bottom HUD shows the active mode and selected total, core and grunt counts.

- `[J]` **Vanilla Drag**: all 60 units spawn at stock ground elevation `4`. Box-dragging the whole crowd grabs 12 grunts and 0 core units, marching only grunts out to the right plaza.
- `[K]` **Priority Magnet**: the 6 Archons and 6 High Templars spawn at elevation `8` with their sprite index locked to `0`. Drawing the exact same drag box pushes out all 48 grunts, selects all 12/12 core units, and extracts them cleanly with one right-click.
- `[L]` **Reset**: sets the elevation table for the active mode and respawns all 60 units cleanly.

## Concepts
```
 Box drag > 12 units ── computes each sprite's sortKey and evicts from slot 0 with strict >
   sortKey = (((elev < 5 ? posY : 0) | (elev << 13)) << 5 | (Draw Flags & 0x10)) << 9 | Index
                                       │
   ① Elevation 5–11 (e.g. 8)           ▼
      Drops posY bias · keeps ground movement and collision intact (spawn check < 12)
      (elevation alone still lets higher-index peers overwrite slot 0 and cannibalize each other)
                                       │
   ② Index 0 tie-lock (matching elevation & Draw Flags 0x10)
      All 12 core units share one exact sortKey ─▶ strict > never evicts a peer
      ─▶ evicts only the 48 elevation-4 grunts and captures all 12 core units
```

### ① Elevation 5–11 — drops Y bias while keeping ground physics
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

When a drag box covers more than 12 units, the engine builds a sort key for each candidate sprite and compares it against the 12-slot [Player 1 Selection Group](ref:eud-6284e8) buffer from slot 0 using a strict greater-than (`>`) check.
- The sort key folds in screen Y only when the sprite's [Elevation Level](ref:csprite-0d) is below `5`, which is why stock ground units at elevation `4` favor lower rows.
- Raising [Units.dat - Elevation Level](ref:eud-663150) into `5..11` (elevation `8` for Archon and High Templar) right before spawning removes Y bias while staying below `12` so normal ground collision and pathing remain unchanged.

```eps
const U_ELEVATION     = 0x663150; // Units.dat - Elevation Level (1B per type)
const SPRITE_POOL_MIN = 0x629D98; // base sprite pool slot 0
const SPRITE_POOL_MAX = 0x63FD04; // base sprite pool slot 2499

function applyMagnetElevations() {
    saveStockElevations();
    bwrite(U_ELEVATION + UID_ARCHON, 8); // 5..11: ground physics, no posY bias
    bwrite(U_ELEVATION + UID_HT,     8);
}

function lockSpriteIndexZero(u) {
    var st = dwread(u + 0xDC);
    if ((st & 1) == 0 || (st & 4) != 0) return 0; // completed ground units only
    var sp = dwread(u + 0x0C);
    if (sp < SPRITE_POOL_MIN || sp > SPRITE_POOL_MAX) return 0;
    dwwrite(sp + 0x10, 0); // zeroes Index (+0x10) along with Width/Height (+0x12..13)
    return 1;
}
```

### ② Sprite index zero-lock — tying peers so they stop evicting each other
Raising elevation to `8` alone still fails to grab all 12 core units. Because the sprite's [Index](ref:csprite-10) (`0`–`8191`) occupies the lowest 13 bits of the sort key, core units with higher indices overwrite earlier core units sitting in slot 0.
- Writing `0` at `+0x10` on each core unit's [Sprite](ref:cunit-0c)—provided they also share the same [Elevation Level](ref:csprite-0d) (`>= 5`) and the same `0x10` bit in [Draw Flags](ref:csprite-0e)—gives all 12 core units the exact same sort key.
- Under strict greater-than comparison (`>`), equal keys never replace one another, so the 12 core units fill all 12 slots and cleanly displace the 48 elevation-4 grunts.

## Caveats
- **Peers must also match bit `0x10` in Draw Flags to tie.** If two elevation-`>= 5` units differ on [Draw Flags](ref:csprite-0e) bit `0x10`, their sort keys still differ by `0x2000` even with index `0`.
- **Writing a 4-byte `0` at `+0x10` clears width and height too.** It zeroes [Index](ref:csprite-10) alongside [Width](ref:csprite-12) and [Height](ref:csprite-13); `[L]` Reset restores the elevation table and respawns the formation rather than restoring old indices on living sprites.
- **Set the elevation table before unit creation.** Existing sprites keep their spawn-time elevation, and [Status Flags](ref:cunit-dc) filtering limits locking to completed ground units.
- **Treat sprite index as write-only in multiplayer.** Never branch simulation logic on sprite pool indices. The demo's `[J]`, `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) locally and relay via unused [Player Alliances](ref:game-e544) bits. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
