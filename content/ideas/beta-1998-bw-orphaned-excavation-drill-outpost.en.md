# Snow Outpost Built From Unused Drill and Tower Sprites

> Spawns eight unused structures still left in the stock sprite table — rotating drills, twin-spire watchtowers, angled radar dishes and snow pines — and wires safe death scripts onto real Terran buildings so they harvest gas, fire missiles and explode cleanly.

![Demo video](result/video.mp4)

## What the video shows
The camera switches between two snowfield zones: Zone A (decorative outpost) and Zone B (operational Terran base). The bottom text reports the active zone, gas harvested, enemies defeated, buildings destroyed and hotkeys.

- **`[H]` Pure Outpost (Zone A)**: 21 standalone sprites across eight unused species — 3 rotating screw drills, 2 twin-spire watchtowers, 2 angled radar dishes, 8 snow pines (4 types) and 2 giant plants — placed via CHK `THG2` while 6 Marines and 2 Firebats patrol around them.
- **`[J]` Live Drill Base (Zone B)**: three SCVs mine real Vespene Gas from a rotating drill Refinery into a Command Center as the HUD gas counter climbs. Two watchtower Turrets fire anti-air missiles and a 10-unit squad in front of two radar Bunkers repels two Zerg waves (12 Zerglings and 7 Mutalisks, 19 total).
- **`[K]` Base Demolition (Zone B)**: two enemy Battlecruisers fire double Yamato Guns at the drill Refinery while four Siege Tanks (two per lane) shell the two watchtower Turrets and two radar Bunkers until all five buildings are destroyed.
- **`[L]` Reset**: clears Zone B, restores all 12 modified DAT entries to stock, returns the camera to Zone A and stages Zone B again.

## Concepts
```
 ① CHK THG2 spawn ── set flag 0x1000 on THG2 records to spawn 21 standalone sprites
        │            across 8 unused species at map load with no EUD writes
        ▼
 ② Live buildings ── swap Refinery (263), Turret (259) and Bunker (262) images to
        │            756, 795 and 779, and set Clickable=1 for normal selection
        ▼
 ③ Safe scripts   ── original doodad scripts (401, 337) omit Death headers, so swap
        │            to 112 (spin), 120 (anti-air) and 116 (explode) for clean destruction
```

### ① CHK `THG2` doodad placement — summon eight unused sprites
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md)

Setting bit `0x1000` in a 10-byte CHK `THG2` record routes map load straight into standalone sprite creation instead of unit creation. Eight structures omitted from editor palettes still live in the stock sprite table and load directly this way.
- Rotating screw drill: [Unknown Twilight](ref:dat-sprites-393) → [Unknown Twilight](ref:dat-images-756) (3-frame rotation).
- Twin-spire watchtower: [Unknown416](ref:dat-sprites-416) → [Unknown795](ref:dat-images-795) (1 frame + shadow `796`).
- Angled radar dish: [12/33 Ice](ref:dat-sprites-406) → [12/33 Ice1](ref:dat-images-779) (1 frame + shadow `780`).
- Four giant snow pines (sprites `410`–`413`, images `787`–`790`) and a giant plant ([Unknown Desert](ref:dat-sprites-452), image `862`).
- All 21 Zone A sprites load straight from the map file with no EUD memory writes.

### ② Operational Terran buildings and crash-safe death scripts
→ Concept card: [Images and iscript](../../concepts/iscript.md)

Zone B swaps [Sprites.dat - Image](ref:eud-666160) on real [Terran Refinery](ref:dat-units-110), [Terran Missile Turret](ref:dat-units-124) and [Terran Bunker](ref:dat-units-125) units so genuine building mechanics drive the outpost.
- Stock doodad images `756` (script `401`) and `779`/`795` (script `337`) declare only `Init` and have no `Death` header. Attaching them unchanged to destructible buildings fails on destruction, so [Images.dat - Iscript ID](ref:eud-66ec48), [Images.dat - Use Full Iscript](ref:eud-66d4d8) and [Images.dat - Clickable](ref:eud-66c150) are updated together to match each image's frame count and role.
- **Drill Refinery** ([Refinery](ref:dat-sprites-263) → image `756`): script `112` (3-frame spin loop + `wait 1; end` `Death`), `Full = 0`, `Clickable = 1`. Writing `5000` to [Resource - Resource Count](ref:cunit-d0) lets SCVs harvest real gas, and destroying it reverts cleanly to a Vespene Geyser.
- **Watchtower Turret** ([Missile Turret (Base)](ref:dat-sprites-259) → image `795`): script `120` (1-frame hold + anti-air missile fire + `Death`), `Full = 1`, `Clickable = 1`.
- **Radar Bunker** ([Bunker](ref:dat-sprites-262) → image `779`): script `116` (1-frame hold + Terran large explosion and rubble `Death`), `Full = 0`, `Clickable = 1`.

```eps
function applyOutpostPatch() {
    if (saved == 0) init();
    // Drill Refinery: 3-frame rotation + safe Death (112)
    dwwrite(IMAGE_ISCRIPT_TBL + IMG_DRILL * 4, ISC_DRILL_ROTATE_SAFE);
    bwrite(IMAGE_FULLISC_TBL  + IMG_DRILL,     0);
    bwrite(IMAGE_CLICK_TBL    + IMG_DRILL,     1);
    writeSpriteImageSafe(SPR_REFINERY, IMG_DRILL);
    // Watchtower Turret (795 -> 120, Full=1) and Radar Bunker (779 -> 116, Full=0) follow the same pattern
    dwwrite(IMAGE_ISCRIPT_TBL + IMG_TOWER * 4, ISC_TOWER_AA_FIRE_SAFE);
    bwrite(IMAGE_FULLISC_TBL  + IMG_TOWER,     1);
    bwrite(IMAGE_CLICK_TBL    + IMG_TOWER,     1);
    writeSpriteImageSafe(SPR_TURRET, IMG_TOWER);
}
```

### ③ Demolition split — Yamato Guns and Siege Tanks
In `[K]`, two enemy Battlecruisers issue Order 113 ([Use Ability (Yamato Gun)](ref:dat-orders-113)) directly against the drill Refinery, while four Siege Tanks split into pairs to shell the two watchtower Turrets and two radar Bunkers. Because all three images have valid `Death` animations, the game continues cleanly after all five buildings fall.

## Caveats
- **Always replace doodad scripts that lack a `Death` header.** Leaving stock scripts `401` or `337` on destructible buildings jumps to a missing `Death` header on destruction; pick scripts (`112`, `120`, `116`) whose frame references stay within each image's frame count.
- **Keep `Sprites.dat - Image` writes below 999.** The engine's bounds check requires both 16-bit image IDs in the same 32-bit word to remain under `999`.
- **The live base modifies 12 global DAT entries.** Zone A's 21 `THG2` sprites need no EUD writes, while Zone B shares the Refinery, Turret and Bunker sprite/image rows globally and restores all 12 entries on reset.
- **Run base patching and restoration in synced code for multiplayer.** The demo's `[H]`, `[J]`, `[K]` and `[L]` keys read [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
