# Zerg Buildings Placed on Bare Indoor Steel Floors

> Pairing Installation steel tiles that carry display creep with the map's creep bit keeps the floor free of purple creep graphics while giving human Zerg Drones a green build grid. Terran SCVs and Protoss Probes stay blocked by red grids on the same steel.

![Demo video](result/video.mp4)

## What the video shows
An Installation indoor steel hallway is split down the middle (`tx = 32`). One SCV, one Probe and four Drones line the north wall, with no purple creep graphics and no Hatchery visible in the corridor (one invulnerable Hatchery sits off-screen over 20 tiles away to unlock Spawning Pool tech). The bottom HUD tracks completed Zerg structures, Terran and Protoss builds, and hallway kills.

- **Left-right grid contrast and Zerg build**: sweeping a Spawning Pool grid over the left steel floor shows red, while the identical-looking right steel floor turns green and lets the Drone build right away. Three more Drones build three Creep Colonies and morph them into three Sunken Colonies directly on bare steel.
- **SCV and Probe rejection**: the SCV and Probe move over the exact same right steel floor and flash red Command Center and Nexus grids, unable to build.
- **Hallway ambush**: once all three Sunken Colonies finish, six Marines and three Firebats (9 Terrans) charge down the left hallway and are wiped out 9/9 by the bare-steel Sunkens. Pressing `[L]` resets the stage.

## Concepts
```
 Installation steel floor (megatiles 1209 / 1210 — identical left and right graphics)
   ├─ Left  0x4912 / 0x4913 : CV5 0x2080 (unbuildable)
   │    → display creep 0 · gameplay creep 0 → red grid for all three races
   │
   └─ Right 0xC962 / 0xC963 : CV5 0x6080 (has display creep) | MTXM bit 15 (0x8000)
        → map load injects both creep bits into Active Tile (zero purple creep graphics)
        ├─ Human Drone (creep-required Zerg) : preview (display creep) passes → build (gameplay creep) passes!
        └─ SCV / Probe (non-Zerg buildings)  : blocked by unbuildable + creep mask (red grid)
```

### ① Display creep and gameplay creep — human Drones need both bits lit
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md)

When loading `MTXM` and `TILE` from the map file, the engine writes two separate creep bits into [Active Tile Buffer](ref:legacy-6d0e84) ([Tile Flags Pointer](ref:eud-6d1260)) from the tileset (`CV5`) flags and the tile ID's top bit.
- **Display creep (`0x40000000`)**: comes from `CV5` flag `0x4000` and is what human placement preview checks.
- **Gameplay creep (`0x00400000`)**: comes from bit 15 (`0x8000`) of the `MTXM` tile ID and is what the Drone's actual build order ([Drone Mutate](ref:dat-orders-26)) checks.
- In Installation (`ERA = 2`), left floor `0x4912`/`0x4913` and right floor `0xC962`/`0xC963` point to the same megatiles `1209`/`1210` for the same steel grating graphics, while the right tiles light `CV5 0x4000` plus `MTXM 0x8000`. Both creep bits turn on with no purple creep drawn, opening both preview and build for human Drones.

```python
# Installation corridor floor MTXM: same megatiles, right half lights both creep bits (make_map.py)
for y in range(28, 35):
    for x in range(18, 44):
        if x < 32:
            tiles[y * w + x] = 0x4912 + (x % 2)   # standard unbuildable steel floor
        else:
            tiles[y * w + x] = 0xC962 + (x % 2)   # CV5 0x4000 + MTXM 0x8000 combined
```

### ② Asymmetric race masks — only creep-required Zerg buildings clear unbuildable steel
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md)

The unbuildable bit (`0x00800000`) is still set on `0xC962`/`0xC963`, yet the engine applies different masks depending on the building.
- Creep-requiring Zerg structures such as Spawning Pool (`142`) and Creep Colony (`143`) take the creep-requirement check path and clear the unbuildable steel floor.
- Non-Zerg structures such as Command Center (`106`) and Nexus (`154`) check a mask that blocks both unbuildable tiles and creep, so SCVs and Probes remain locked out with red grids on the same right floor.

### ③ CHK layout and stage tuning — terrain flags plus `UNIx` build time
The terrain filter runs purely on `MTXM` and `TILE` entries in the CHK with zero memory writes to terrain or unit rules.
- For clip pacing, the map shortens build times in CHK `UNIx` for Spawning Pool (`44` ticks), Creep Colony (`32` ticks) and Sunken Colony (`32` ticks), while the script uses [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0) and read-only telemetry.
- One invulnerable Hatchery sits off-screen over 20 tiles away, boxed in by unbuildable tiles so no creep spreads while Spawning Pool tech stays unlocked.

## Caveats
- **A Hatchery must exist somewhere on the map to unlock Spawning Pool.** Isolating it off-screen behind unbuildable tiles keeps its creep out of the arena.
- **Sunken Colonies are morphed from Creep Colonies built first.** Drones build three Creep Colonies on the steel floor, then morph them into Sunken Colonies in a second step.
- **Only creep-requiring Zerg structures pass this floor.** Non-Zerg buildings and structures that do not take the creep-building check still hit the unbuildable mask.
- **The terrain rules stay synced because every client loads the same CHK.** Only the demo's `[L]` reset key polls [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
