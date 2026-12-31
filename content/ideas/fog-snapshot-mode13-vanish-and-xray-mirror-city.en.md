# Buildings That Vanish or Morph Color in Fog

> When a building leaves vision, the fog-snapshot cloner skips any image whose current drawing mode is 11 or 13, and re-reads the live drawing-function table for every image it does clone. Splitting table writes between spawn time and fog entry lets bases vanish, leave shadows only or morph into holograms.

![Demo video](result/video.mp4)

## What the video shows
On explored Desert fog, a sweeping P1 Observer flashlight reveals three scenes. The bottom text reports the active scene, each zone's fog behavior and the controls.

- **`[H]` Mirror Sweep (Scene 1)**: the left base spawns with body and shadow in mode `13`, leaving no cloned building images when the Observer leaves. The right stock red base leaves vision while the table holds mode `13` and flips into a neon-green ghost city, followed by a back-and-forth Observer sweep.
- **`[J]` 3-Zone City (Scene 2)**: three identical columns (Nexus, Photon Cannon and Pylon) contrast full vanish (`13`/`13`) on the left, black shadows only (`13`/`10`) in the center and stock red morphing into blue holograms (`16`) on the right under a narrow Observer scan.
- **`[K]` Fog Ambush (Scene 3)**: seven pre-placed enemy structures (1 Pylon, 4 Photon Cannons and 2 Bunkers garrisoned with 8 Marines) spawn in vanish mode (`13`/`13`) and restore stock tables. Once Observers leave, the ground looks bare until 14 P1 Zealots and Marines walk into vision, revealing the fortress as the Cannons and Bunker Marines open fire.
- **`[L]` Reset**: restores all 13 image drawing modes and Observer stats back to stock.

## Concepts
```
 When a building leaves active vision into explored fog (fog-snapshot cloner)
   ① Source filter ── skips cloning any image whose current draw_mode is 11 or 13
        │
        ├─ body/overlay 13 + shadow 13 ── 0 images cloned -> vanishes cleanly in fog
        ├─ body/overlay 13 + shadow 10 ── shadow only     -> black shadows remain in fog
        └─ body/overlay  0 + shadow 10 ── all images pass the filter
                                               │
   ② Snapshot-time table read ◀────────────────┘
        every cloned image reads Images.dat Drawing Function live at snapshot creation
        ├─ table = 13 ── normal red buildings flip neon green in fog (Scene 1)
        └─ table = 16 ── normal red buildings flip blue hologram in fog (Scene 2)
```

### ① Separating the source filter (`11`/`13`) from snapshot-time table reads
→ Concept card: [Shared vision, fog and detection](../../concepts/vision-fog.md) · [Images and iscript](../../concepts/iscript.md)

When an enemy building drops out of vision, the engine checks its placement footprint and builds a fog snapshot in **two separate steps**.
- **Step 1 (clone filter)**: any source image whose current [draw_mode](ref:cimage-0a) at that moment is `11` or `13` (selection-circle modes) is skipped and never cloned.
- **Step 2 (cloned draw mode)**: every image that passes the filter ignores its original mode and reads the 1-byte entry in [Images.dat - Drawing Function](ref:eud-669e28) **at the moment the fog snapshot is created**.
- By writing separate 1-byte image entries at spawn time versus fog-entry time, identical building types can vanish, drop shadows only or morph into green or blue ghosts side by side.

### ② Three fog configurations across 13 managed building images
The stage manages seven main/overlay images ([Gateway](ref:dat-images-171), [Nexus](ref:dat-images-179), [Nexus Overlay](ref:dat-images-181), [Photon Cannon](ref:dat-images-183), [Pylon](ref:dat-images-189), [Bunker](ref:dat-images-304) and [Mineral Field Type1](ref:dat-images-347)) and six shadows ([Gateway Shadow](ref:dat-images-173), [Nexus Shadow](ref:dat-images-182), [Photon Cannon Shadow](ref:dat-images-184), [Pylon Shadow](ref:dat-images-191), [Bunker Shadow](ref:dat-images-305) and [Mineral Field Type1 Shadow](ref:dat-images-348)).
- **Vanish (`setVanishSpawnMode`)**: spawning all 7 main/overlay and 6 shadow images at mode `13` stamps `draw_mode = 13` onto each instance; even after the table is restored, zero images clone when entering fog.
- **Shadows only (`setShadowOnlySpawnMode`)**: spawning main/overlay at `13` and shadows at stock `10` skips the building body while cloning its black shadow.
- **Fog color morph (`setFogMorphMode`)**: spawning stock (`0`/`9`/`10`) and setting the main/overlay table to `13` (Scene 1) or `16` (Scene 2) before leaving vision flips the snapshot color whenever the [Protoss Observer](ref:dat-units-84) sweeps past.

```eps
// Body+shadow 13 -> vanish / body 13 + shadow 10 -> black shadows only in fog
function setShadowOnlySpawnMode() {
    saveStock();
    for (var i = 0; i < MAIN_COUNT; i++) {
        bwrite(IMAGES_DRAW_FUNC + MAIN_IMGS[i], DRAW_VANISH);     // 7 main/overlay = 13
    }
    for (var j = 0; j < SHADOW_COUNT; j++) {
        bwrite(IMAGES_DRAW_FUNC + SHADOW_IMGS[j], savedShadow[j]); // 6 shadows stay 10
    }
    return 1;
}
```

## Caveats
- **Fog color morphs apply when a new snapshot is created.** Changing the table does not recolor an existing fog snapshot in place; it styles snapshots built as buildings leave vision.
- **The Scene 3 ambush fortress already exists on the map before fog.** Mode `13` only omits fog snapshots; [Protoss Pylon](ref:dat-units-156), [Protoss Photon Cannon](ref:dat-units-162) and [Terran Bunker](ref:dat-units-125) are already standing there, and the Cannons plus garrisoned Marines open fire once revealed.
- **Pick buildings whose `Init` scripts have no `waitrand`.** All six building types used here ([Protoss Nexus](ref:dat-units-154), [Protoss Gateway](ref:dat-units-160), Photon Cannon, Pylon, Bunker and [Mineral Field (Type 1)](ref:dat-units-176)) have zero `waitrand` in their body and shadow `Init` scripts, avoiding RNG drift when players snapshot fog on different frames.
- **The stage also tunes Observer stats and fog refresh cadence for crisp sweeps.** It modifies [Units.dat - Sight Range](ref:eud-663238), [Flingy.dat - Top Speed](ref:eud-6c9ef8) and [Fog of War Update Counter](ref:eud-51ce98), restores them on `[L]`, and syncs controls via an alliance command packet. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
