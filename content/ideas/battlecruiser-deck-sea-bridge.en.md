# Marines Crossing the Sea on Battlecruiser Decks

> Shifts a sea picture onto flat ground and ties hidden neutral Pylon gates to five Battlecruisers drawn below ground units. A 24-Marine squad runs across their decks to storm the enemy island; losing the middle ship cuts the road until a spare fills the gap.

![Demo video](result/video.mp4)

## What the video shows
Two identical straits sit side by side, top and bottom. Both lanes have 24 Marines on the west island, 5 disarmed Battlecruisers over the water, and 5 Hydralisks plus a Bunker on the east island. The bottom HUD counts Marines that crossed in each lane and prints the current stage.

- **Top control lane**: five Battlecruisers hover in line across the water, but they do not open gates. Under the same attack orders, the Marines stay trapped on the west shore with 0 crossed.
- **Bottom deck bridge**: five Battlecruisers drop to draw layer 2 and bridge the strait. The 24-Marine squad runs across their hulls into combat, with up to 20 Marines standing on the decks at once.
- **Break and repair**: five enemy Scourge blow up the middle ship, shutting that block immediately and dropping the soldiers standing on it as open blocks fall from 5 to 4. Moments later a spare Battlecruiser flies up from the south, plugs the gap, reopens the road and lets the surviving troops finish taking the island.
- `[L]` **Restart**: clears both lanes and replays from the five-ship approach.

## Concepts
```
 Left map half (playable flat grass)  ◄── Screen Tile X + 64 ──  Right map half (sea terrain)
        │
        ▼ 54 invisible invincible neutral Pylons blocking the strait (64×64 each)
 ① Gate toggle  ── registered ship within ±28 px sets color slot 9 (hostile=pass), else 8 (ally=block)
        │
        ▼ lower ship draw layer (Order 169) + keep no-body-collision bit set
 ② Deck visuals ── ship draws on layer 2 (below Marines on layer 4) and never snags ground movement
        │
        ▼ ship destroyed → gate shuts
 ③ Break/repair ── troops on the shut block fall · spare ship centers on the gap to reopen it
```

### ① Sea backdrop over flat grass and hidden neutral gates
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

The map never converts water terrain into land. The left half of the 128×64 map is walkable flat grass from the start, while the right half holds the matching sea art. Each frame `showPicture()` reads [glScrollPixelX](ref:eud-62848c) and [glScrollPixelY](ref:eud-6284a8), adds `64` tiles to X, and writes [Screen Tile Position](ref:game-e0) so pathing uses the left grass while the screen draws the right sea.
- Fifty-four invisible, invincible neutral [Protoss Pylon](ref:dat-units-156) buildings seal the sea strip. [Units.dat - Unit Dimensions](ref:eud-6617c8) is set to `32×32×31×31` so each Pylon covers a full 64×64 block, [Images.dat - Draw If Cloaked](ref:eud-667718) is zeroed, and secondary order [Cloak](ref:dat-orders-109) hides every sprite completely.
- Each Pylon gets the gate bit (`0x00400000`) and invincibility (`0x04000000`) in [Status Flags](ref:cunit-dc). A neutral building with the gate bit lets units hostile to its sprite's [Player ID](ref:csprite-0a) pass through while blocking allies.
- [Player Alliances](ref:game-e544) sets every active player allied (`1`) to slot `8` and hostile (`0`) to slot `9`, so flipping one byte in the sprite's `Player ID` between `8` and `9` opens or closes any block immediately.

```eps
// Open or shut neutral Pylon gates each frame based on registered ship positions
function updateWalls(loc, uidA, ownerA, uidB, ownerB) {
    for (var s = 0; s < MAX_SHIPS; s++) {
        var ship = shipU[s];
        if (isAlive(ship) == 0) { shipU[s] = 0; continue; }
        dwwrite(ship + 0xDC, dwread(ship + 0xDC) | FLAG_NO_BODY);  // 0x00200000 ignore collision
    }
    for (var i = 0; i < wallCount; i++) {
        var open = hasShipOver(wallX[i], wallY[i]);                // ship center within ±28 px
        if (open == wallOpen[i]) continue;
        wallOpen[i] = open;
        var sprite = dwread(wallU[i] + 0x0C);
        if (open != 0) { bwrite(sprite + 0x0A, SLOT_GATE); continue; }
        bwrite(sprite + 0x0A, SLOT_WALL);
        setloc(loc, wallX[i] - 29, wallY[i] - 29, wallX[i] + 29, wallY[i] + 29);
        KillUnitAt(All, uidA, loc, ownerA);
        KillUnitAt(All, uidB, loc, ownerB);
    }
}
```

### ② Dropping ships under ground feet and clearing hull collision
So the ships draw under the Marines' boots, `lowerShip()` briefly writes `2` to the Battlecruiser entry of [Units.dat - Elevation Level](ref:eud-663150), sets bit `1` in [Order Signal](ref:cunit-4f), zeros [Order Queue Timer](ref:cunit-85) and issues [Close Door](ref:dat-orders-169) to move the sprite to layer 2 (below Marines at layer 4), then restores the global elevation byte once pending ships finish.
- Changing draw layer via Order 169 turns solid collision back on, so separately from layer lowering, `updateWalls()` re-applies `0x00200000` (`FLAG_NO_BODY`) to [Status Flags](ref:cunit-dc) every frame so infantry never catch on a ship's hull.
- Parked ships also receive `0x00001000` so passing flyers cannot nudge them off center, and both [Units.dat - Ground Weapon](ref:eud-6636b8) and [Units.dat - Air Weapon](ref:eud-6616e0) on Battlecruisers are set to `130` (none) so the infantry fight stays clear.

### ③ Losing the middle ship and plugging the gap
When the middle ship dies and leaves the `±28` px window around its gate center, that Pylon's color slot flips back to `8` and seals the crossing. Ground units inside the inner `±29` px square are removed right away so nobody gets stuck inside a shut wall. Once the spare Battlecruiser settles over the empty center, the same check flips the slot back to `9` and reopens the bridge.

## Caveats
- **The neutral Pylon's box size and cloak-draw flag change globally.** Every [Protoss Pylon](ref:dat-units-156) on the map shares the 64×64 box and cloak-hide setting, so reserve that unit type for hidden walls or keep regular Pylons out of the map.
- **Clear ground units inside a closing gate.** Leaving troops inside a neutral Pylon after it flips back to `SLOT_WALL` traps them against its footprint, so remove or eject them on the closing frame.
- **Screen tile shifting is local, while gate toggling is synced.** Writing [Screen Tile Position](ref:game-e0) in `showPicture()` affects only the local viewport, whereas writes to [Player ID](ref:csprite-0a), [Status Flags](ref:cunit-dc), [Sprite](ref:cunit-0c) and [Main Order ID](ref:cunit-4d) must run on the same frame for all players. `[L]` polls [Virtual Key Array](ref:eud-596a18) for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
- **Wait until ships settle before opening the crossing.** Lingering drift can cross the ±28 px threshold and flicker a gate shut, so confirm the ship is parked within ±8 px and lock it with `0x00001000`.
