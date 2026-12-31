# Four-Color Selection Circles Including Black in One Squad

> A selection circle snapshots its color when the circle image is created. Temporarily routing earlier columns' sprites to hidden proxy units during Shift+drag preserves old circles, letting green, gold, crimson and black coexist inside one 12-unit friendly squad.

![Demo video](result/video.mp4)

## What the video shows
Twelve friendly P1 blue Dragoons stand in four columns of three on snow terrain, facing one enemy P2 Pylon on the right. The bottom HUD shows the selected Dragoon count (`/12`) and the next step.

- **Building four circle colors**: drag-selecting the first column gives three green circles, then `Shift + drag` adds the second, third and fourth columns in turn. Ownership and alliances never change and all 12 green wireframes stay on the bottom console, yet green, gold, crimson and black circles coexist three by three under the same squad.
- **Formation march and green target flash**: right-clicking to march keeps all four circle colors intact. Right-clicking the enemy Pylon flashes a friendly green target ring before all 12 Dragoons open fire, destroy the Pylon and still keep all 12 four-color circles.

## Concepts
```
 Selection circle colors (Player Selection Circle Colors)
   0 = green · 1 = gold · 2 = crimson · 3 = past table end (black on this snow stage)
        │
 ① Color snapshot ── each selection circle copies the color byte at image creation
        │            changing the byte later does not repaint circles already on screen
        ▼
 ② Shift preserve ── Shift+drag rebuilds circles on already-selected columns too
        │            on button release, route earlier columns' Sprite to hidden Map Revealers for 2 ticks
        ▼
 ③ Enemy ring flip── once all 12 are selected, set P2's color byte to 0 (green)
                     right-clicking the Pylon flashes green · restored on first hit (or tick 600)
```

### ① Selection-circle snapshot and the fourth color (black)
→ Concept card: [Images and iscript](../../concepts/iscript.md)

Selection circle color is not fixed when a unit spawns; each time a selection circle image is created, it snapshots the owner's 1-byte entry from [Player Selection Circle Colors](ref:game-2c7a).
- The stock circle color table has three entries: `0` (green), `1` (gold) and `2` (crimson). Changing the player's color byte afterwards leaves existing circles in their original color.
- Selecting the fourth column with value `3` draws black rings on this snow arena (pure `(0,0,0)` in HD and `(9,9,9)` in SD).
- World HP bars directly beneath the units do not appear on the crimson (`2`) and black (`3`) columns, while the 12 green wireframes on the bottom console and squad controls keep working normally.

### ② Preserving earlier colors across Shift+drag with a 2-tick proxy sprite
The hurdle in mixing four colors inside one squad is `Shift + drag`: adding a new column makes the engine rebuild the selection circles of already-selected columns using the current color byte.
- At setup, the stage spawns nine invisible P1 Map Revealers (`101`) at the exact coordinates of the first nine Dragoons and saves each Dragoon's original [Sprite](ref:cunit-0c) (`original`) alongside its Map Revealer's [Sprite](ref:cunit-0c) (`proxy`).
- Right as the left mouse button releases during `Shift + drag` ([Mouse Button State](ref:eud-6cddc0) and [Mouse Coordinate Y](ref:eud-6cddc8)), only the earlier columns' [Sprite](ref:cunit-0c) fields are redirected to `proxy` for 2 ticks.
- The engine's refresh writes onto the invisible proxy sprites, leaving each Dragoon's old circle untouched on its visible sprite. Two ticks later `assign(0)` restores [Sprite](ref:cunit-0c), keeping all 12 Dragoons in one P1 squad with four circle colors at once.

```eps
// On Shift+drag release, point earlier columns (0..n*3-1) to hidden Map Revealer sprites briefly
function assign(n) {
    if (held == n) return;
    for (var j = 0; j < 9; j++) {
        const u = unitAt[j];
        const body = original[j];
        const helper = proxy[j];
        if (body == 0 || helper == 0 || body == helper ||
            bread(u + 0x4C) != 0 || wread(u + 0x64) != 66 ||
            dwread(spare[j] + 0x0C) != helper) { faults++; continue; }
        var expected = body;
        if (j < n * 3) expected = helper;
        dwwrite(u + 0x0C, expected);        // redirect or restore Sprite
    }
    held = n;
}
```

### ③ Green target flash on the enemy Pylon and formation march
Once [Player 1 Selection Group](ref:eud-6284e8) holds all 12 Dragoons (`selected == 12`), the stage resets P1's color byte to `0` and also sets enemy P2's [Player Selection Circle Colors](ref:game-2c7a) byte (`0x581D6B`) to `0`.
- Right-clicking the enemy Pylon issues a normal attack order, while the newly created target reticle snapshots P2's byte `0` and flashes friendly green.
- As soon as the Pylon's [Shield Points](ref:cunit-60) drop or tick 600 arrives, both P1 and P2 color bytes return to their saved values. The temporary Dragoon [Units.dat - Seek Range](ref:eud-662db8) and [Weapons.dat - Maximum Range](ref:eud-657470) adjustments used to keep the formation aligned during the march are restored on Pylon destruction or tick 600 as well.

```eps
// Step P1 color byte (0->1->2->3) by selection count; at 12, flip P2 color byte to 0 (green)
if (selected == 3) nextColor = 1;
if (selected == 6) nextColor = 2;
if (selected == 9) nextColor = 3;
if (selected == 12) { complete = 1; bwrite(T.P2_COLOR, 0); }
if (complete) nextColor = 0;
if (nextColor > 0 && (bread(LEFT_BUTTON) & 2) != 0 && dwread(CURSOR_Y) > 155) {
    T.assign(nextColor);
    heldUntil = tick + 2;
}
bwrite(T.P1_COLOR, nextColor);
```

## Caveats
- **Crimson and black columns hide world HP bars beneath the units.** All 12 green wireframes on the bottom console and full squad commands stay intact, so stick to green (`0`) and gold (`1`) when in-world HP bars are needed.
- **Value `3` is past the end of the three-entry circle table.** Stock entries are `0`, `1` and `2`; value `3` appears black on this snow stage (`(0,0,0)` in HD and `(9,9,9)` in SD).
- **Restore modified color bytes and combat tables when done.** Save and restore [Player Selection Circle Colors](ref:game-2c7a) along with the staging adjustments to [Units.dat - Seek Range](ref:eud-662db8) and [Weapons.dat - Maximum Range](ref:eud-657470) once the sequence finishes.
- **This demo reads local mouse state and is for single-player viewing.** It uses [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0) to poll local [Mouse Button State](ref:eud-6cddc0) and [Mouse Coordinate Y](ref:eud-6cddc8) and briefly swaps [Sprite](ref:cunit-0c). Because [Sprite](ref:cunit-0c) is synced unit state, never modify it inside a local branch in multiplayer. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
