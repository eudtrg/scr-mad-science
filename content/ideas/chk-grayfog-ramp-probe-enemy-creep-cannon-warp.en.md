# Warping Photon Cannons Into Fog-Hidden Enemy Creep

> Where a Shuttle reveals enemy creep on the left, placement shows a red grid and blocks; under gray fog on the right, a green grid appears and a low-ground Probe warps a Photon Cannon over the cliff straight onto the hidden enemy creep.

![Demo video](result/video.mp4)

## What the video shows
Two identical Jungle rooms—low ground, north cliff, dirt ramp and high ground—sit mirrored across a black divider (`tx = 32`). Both low grounds hold a Blue Pylon and Probe, while only the left high ground has a hovering Shuttle revealing the Red Hatchery and purple creep. The bottom HUD shows cannon counts on both sides plus shots fired, Zergling kills and Hatchery damage.

- **Stage 1 (left live-vision control)**: hovering a Photon Cannon grid over the visible enemy creep on the left shows red and rejects placement.
- **Stage 2 (right gray-fog warp)**: once the first fog recalculation puts the right high ground under gray fog, an identical Red Hatchery spreads hidden creep there. Moving a Cannon grid over the cliff shows green, and the low-ground Probe hugs the cliff rim to warp a Photon Cannon straight onto the hidden creep.
- **Stage 3 (fog lifts and ambush)**: starting the warp opens vision to reveal the Cannon sitting in purple enemy creep. Once finished, it kills two defending Zerglings and shells the Hatchery. Press `[L]` to reset.

## Concepts
```
 ① Left (live vision)
    Enemy Hatchery creep → both display creep (0x40000000) and real creep (0x00400000) updated
    → preview blocked (red grid) · actual build blocked by 0x20C00000 mask

 ② Right (explored + currently unobserved = gray fog)
    Enemy Hatchery spawns under gray fog → display creep stays 0 (green preview grid)
    → Probe build (Order 31): skips the terrain/creep mask test on explored-but-unseen tiles!
    → Low-ground cliff rim (wy=860) to high-ground Cannon (wy=928) = 68px ≤ 70px → warps over cliff!
```

### ① The gap between preview and build — gray fog skips the creep mask
→ Concept card: [Shared vision, fog and detection](../../concepts/vision-fog.md) · [CHK chunks and map load order](../../concepts/chk-chunks.md)

When a human player builds with a Probe, the engine separates unexplored (black fog) rejection, UI placement preview, and execution-time checking inside [Build (Probe)](ref:dat-orders-31).
- Unexplored black-fog tiles are rejected outright for human builders.
- On the live-vision left side, enemy creep updates both display creep (`0x40000000`) and real creep (`0x00400000`) in [Active Tile Buffer](ref:legacy-6d0e84) ([Tile Flags Pointer](ref:eud-6d1260)), so preview (`0x60800000`) and execution (`0x20C00000`) both block.
- On the right side, `MASK` marks the map explored at load, and after the first fog wrap ([Fog of War Update Counter](ref:eud-51ce98)) the right high ground enters **gray fog** before the enemy Hatchery spawns. Display creep stays clear for a green preview, and execution skips the `0x20C00000` terrain-and-creep mask check whenever a tile is explored yet currently unseen.

### ② A 68-pixel over-cliff warp — hiding sight while keeping a ground route
To warp without revealing the creep first, the Probe must reach build distance without gaining high-ground sight.
- The north dirt cliff tiles (`0x0392`/`0x03E2`) carry mid-elevation flags that block low-ground vision onto the high-ground Hatchery and creep.
- An adjacent Jungle dirt ramp (groups `1594–1598`, columns `2–5`) preserves ground reachability between low and high ground.
- Standing on the low-ground cliff edge (`wy = 860`) places the Probe `68px` from the high-ground Cannon center (`wy = 928`)—inside the stock `70px` build range—so it warps straight over the cliff.

```eps
// Detect the first vanilla FOW wrap, then spawn the Right Hatchery inside gray fog (stage.eps)
const fowNow = dwread(0x51CE98);                      // Fog of War Update Counter
if (fowWrapped == 0 && tick >= 2 && (fowNow > fowPrev || tick >= 106)) {
    fowWrapped = 1;
    fowWrapTick = tick;
}
fowPrev = fowNow;
if (fowWrapped != 0 && rightHatchSpawned == 0 && tick >= fowWrapTick + 2) {
    spawnRightHatchery();
}
```

### ③ Stock rules and before-after creep contrast
Both fog and buildability checks run on stock CHK terrain and engine logic with no rule edits.
- Before and after each Hatchery spawns, the stage tests the same 2×2 coordinates with a non-human P6 Turret `MoveUnit` check, contrasting the clear pre-Hatchery tile against the blocked post-Hatchery tile under gray fog.
- For clip pacing, CHK `UNIx` shortens only Photon Cannon (`162`) build time from `750` to `48` ticks, alongside [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0) and read-only telemetry.

## Caveats
- **Explored gray fog, Pylon power, ground reachability and `70px` distance are all required.** Unexplored black fog or an unreachable island without a ramp is rejected.
- **Any vision over the target tile before warp-in breaks the bypass.** Walking up the ramp or flying a spotter overhead refreshes display creep and live-vision checks immediately.
- **Once warp-in starts, the Cannon's own vision reveals the creep.** You cannot keep stacking extra buildings onto the newly visible creep afterwards.
- **Fog and build checks are stock synced logic and work the same in multiplayer.** Only the demo's `[L]` reset key polls [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
