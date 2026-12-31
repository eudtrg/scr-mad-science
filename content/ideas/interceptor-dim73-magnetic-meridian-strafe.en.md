# Locking Interceptors onto a Line and a Single Point

> Stretches the Interceptor's four collision-box dimensions so map-boundary clamping collapses its legal flight range to a 1-pixel vertical line or a single point. Launched Interceptors stay pinned there while reduced box-edge gaps let their Pulse Cannons reach distant enemies.

![Demo video](result/video.mp4)

## What the video shows
On flat Jungle grass, 4 P1 Carriers (8 Interceptors each, up to 32 airborne, +3 air weapons) engage 12 red P2 ground targets. The bottom HUD shows the active mode, live Interceptor spread (`Spread: WxHpx`), and kills (`Kills`).

- **`[J]` Standard Swarm (Act 1, stock)**: stock collision box `[8, 8, 7, 7]`. All 32 Interceptors scatter widely over both enemy flanks.
- **`[K]` 1px Vertical Meridian (Act 2, 4-byte line)**: writes `L = 1024, R = 1023`. Once settled (24+ airborne), Interceptors lock onto center line `X = 1024` (`0`-pixel X spread), streaking vertically while firing across `196–272` pixels into both flanks for 5 kills.
- **`[L]` 1px Golden Singularity (Act 3, 8-byte point)**: writes `L = 1024, U = 902, R = 1023, D = 1113`. Interceptors from all four corner Carriers collapse onto the single aerial point `(1024, 902)` (`0×0`-pixel spread), firing outward at a 12-Tank ring for 8 kills.

## Concepts
```
 ① Map-boundary clamp (64x64 = 2048x2048 px)
     X range = [L, mapW - 1 - R]   ->  L = 1024, R = 1023  =>  X in [1024, 1024] (1px vertical line)
     Y range = [U, mapH - 33 - D]  ->  U = 902,  D = 1113  =>  Y in [902, 902]   (1px point)
     │
     ▼
 ② Strafe waypoints clamped ── Interceptor (73) movement bounds and strafe targets clip to that range
     │
     ▼
 ③ Box-edge weapon range    ── stock Pulse Cannon (79) range 128 px measures box-edge-to-box-edge gap
                               expanded dimensions collapse horizontal (or X+Y) gap so distant foes sit in range
```

### ① Collapsing Interceptor movement to 1 pixel with 4 or 8 bytes
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md)

[Units.dat - Unit Dimensions](ref:eud-6617c8) stores four signed 16-bit offsets (`left, up, right, down`) per unit type. Stock Interceptor (`73`) uses `[8, 8, 7, 7]` (`0x661A10..0x661A16`).
- When clamping unit coordinates and strafe waypoints inside the map, the engine enforces `[L, mapW - 1 - R]` on X and `[U, mapH - 33 - D]` on Y (`mapW = mapH = 2048` on a `64×64` map).
- **Meridian mode (4 bytes)**: setting `L = x0` (`1024`) and `R = 2048 - 1024 - 1 = 1023` while keeping stock `U = 8, D = 7` pinches X into `[1024, 1024]`, locking flight to one vertical line while Y moves freely.
- **Singularity mode (8 bytes)**: adding `U = y0` (`902`) and `D = 2048 - 902 - 33 = 1113` pinches Y into `[902, 902]` as well, collapsing every Interceptor onto `(1024, 902)`.

```eps
const MAP_W = 2048; const MAP_H = 2048;        // 64 x 64 tile map
const DIM73_L = 0x661A10;                      // Interceptor (73) L, U, R, D (2B each)

function applyMeridian(x0) {                   // 4 bytes: clamp X to vertical line x0
    saveStock();
    wwrite(DIM73_L,     x0);
    wwrite(DIM73_L + 2, savedU);
    wwrite(DIM73_L + 4, MAP_W - x0 - 1);
    wwrite(DIM73_L + 6, savedD);
}
function applySingularity(x0, y0) {            // 8 bytes: clamp (X, Y) to single point (x0, y0)
    saveStock();
    wwrite(DIM73_L,     x0);
    wwrite(DIM73_L + 2, y0);
    wwrite(DIM73_L + 4, MAP_W - x0 - 1);
    wwrite(DIM73_L + 6, MAP_H - y0 - 33);      // -33 vertical clamp margin (D = 1113)
}
```

### ② Why a `128`-pixel Pulse Cannon reaches distant targets
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md)

Interceptor's Pulse Cannon (weapon `79`) has a stock [Weapons.dat - Maximum Range](ref:eud-657470) of only `128` pixels, yet weapon range checks measure the **gap between the attacker's and target's collision-box edges**, not center-to-center distance.
- In Meridian mode (`L = 1024, R = 1023`), stretching the horizontal box across the map collapses horizontal box gap to `0`, letting line-locked Interceptors shoot flanks `196–272` pixels away while vertical separation still applies.
- In Singularity mode, stretching both axes collapses horizontal and vertical gaps around the ring. Range is not infinite, however: parent Carriers still enforce their own Order 53 ([Attack (Carrier)](ref:dat-orders-53)) leash distance.

### ③ Loading hangars under stock dimensions before clamping
- Creating Interceptors inside hangars (`ModifyUnitHangarCount`, with Carrier Capacity upgrade `43` in [SC Upgrades Researched (0-45)](ref:game-e1c0) for 8 per Carrier) while dimensions are expanded can break creation.
- The stage therefore runs `restoreStock()` (`[8, 8, 7, 7]`) before spawning Carriers and filling all 32 hangar slots, then applies `applyMeridian()` or `applySingularity()` right before launching.

## Caveats
- **Always restore stock `[8, 8, 7, 7]` before spawning or restocking Interceptors.** Expanded collision boxes interfere with clean Interceptor creation inside Carrier hangars.
- **Compute `R` and `D` against the actual map size.** Include the `-33` vertical margin (`D = MAP_H - y0 - 33`) so Y locks cleanly onto `y0` (`D = 1113` for `y0 = 902` on a `2048`-pixel map).
- **Carrier leash checks and Meridian Y-axis distance still apply.** Shrinking the Interceptor box gap does not remove the Carrier's own engagement range, and Meridian Interceptors still cruise vertically near targets to fire.
- **Keep dimension edits and mode switches synced.** The demo relays local [Virtual Key Array](ref:eud-596a18) `[J]`/`[K]`/`[L]` presses via alliance packets so every multiplayer client switches on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
