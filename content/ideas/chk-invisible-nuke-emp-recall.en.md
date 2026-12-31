# Stock Nukes, Recall and EMP With Vanished Visuals

> In a stock Extended Limits lobby, pre-placed corner ornaments and off-screen Zergling corpses fill the shared 1,000-slot standalone effect pool. Nukes, Recall and EMP still wipe armies, warp Dragoons and drain shields, while mushroom clouds and Recall swirls vanish — then return on their own after the corpses fade.

![Demo video](result/video.mp4)

## What the video shows
The camera tours three identical snow battlefields. Each holds an enemy Zealot/Dragoon ring, eight enemy Archons, three P1 Ghosts backed by nine Nuclear Silos, two Science Vessels and an Arbiter, with 12 P1 Dragoons waiting off-screen for Recall. Captions at the bottom report the effect-slot state.

- **Act 1 (`Effect slots: OPEN`)**: stock baseline. Three nukes wipe the enemy ring with full mushroom clouds and Arbiter Recall pulls 12 Dragoons in a full blue vortex.
- **Act 2 (`Effect slots: FULL`)**: off-screen Zergling corpses occupy the remaining slots. Casting the same [EMP Shockwave](ref:dat-techdata-2), [Recall](ref:dat-techdata-21) and three nukes still wipes the army, warps all 12 Dragoons and drops the selected Archon's shield from `350` to `0`, yet neither the Recall swirl nor the mushroom clouds draw.
- **Act 3 (`Effect slots: OPEN`)**: once refill kills stop and the corpses expire after ~10.5 seconds (250 frames), fresh nukes and Recall on Battlefield 3 draw their mushroom clouds and vortex again automatically.

## Concepts
```
 Shared standalone effect pool in an Extended Limits lobby (1,000 slots)
   ├─ 931 slots ── 930 CHK THG2 corner ornaments + 1 engine baseline slot (held permanently)
   └─  69 slots ── remaining free headroom
        │
 ① Act 1 (open)       ── mushroom clouds and Recall swirls allocate and draw normally
        ▼
 ② Act 2 (saturated)  ── stock Kill Unit triggers kill off-screen Zergling packs + steady trickle
        │                Zergling corpses (~250-frame life) occupy the remaining slots
        │                new effect allocations fail silently -> no clouds or Recall swirls
        │                nuke damage, Recall warp and EMP 350 -> 0 shield strip still execute
        ▼
 ③ Act 3 (recovered)  ── trickle stops -> corpses fade after ~10.5 s -> slots return
                         fresh nukes and Recall draw normally again on their own
```

### ① The 1,000-slot shared effect pool and 930 `THG2` corner ornaments
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md) · [Unit linked lists and free pool](../../concepts/unit-lists.md)

Nuclear mushroom clouds, Recall swirls, Zergling corpses and standalone map ornaments all draw from the same **standalone effect object pool**. In a stock Extended Limits lobby, that pool holds **1,000 slots**.
- The map builder (`build.py`, `chkkit.py`) uses zero EUD and places `930` standalone sprites (`THG2` flag `0x1000`) in an off-screen corner.
- At map load, those ornaments plus the engine's initial slot hold `931` slots permanently, leaving roughly `69` free slots for the arena.
- During Act 1 those `69` slots are free, so [Nuclear Missile](ref:dat-units-14) blasts launched by [Terran Ghost](ref:dat-units-1)s from [Terran Nuclear Silo](ref:dat-units-108)s and [Recall](ref:dat-techdata-21) cast by [Protoss Arbiter](ref:dat-units-71) render normally.

### ② Corpse saturation and automatic recovery — pure stock CHK
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

Each dead [Zerg Zergling](ref:dat-units-37) spawns a corpse in the same standalone effect pool that lasts roughly **250 frames (~10.5 seconds at Fastest)** before freeing its slot.
- Right before Act 2, stock `Kill Unit At Location` triggers wipe off-screen `Pack 1` (80 Zerglings) and `Pack 2` (80), then trickle-kill 1–4 Zerglings per pass from `Refill 1` (100) and `Refill 2` (300) to hold the pool saturated across Act 2.
- While the pool is full, game logic for nukes, Recall and EMP executes untouched — wiping the enemy ring, warping in the Dragoons and stripping the selected [Protoss Archon](ref:dat-units-68)'s shield from `350` to `0` — while the new visual effect allocations are skipped.
- Once trickle kills stop after `LAST_HIT`, the corpses expire on their own, freeing slots so newly cast nukes and Recall in Act 3 render normally again.

```python
# build.py: 930 pure CHK THG2 ornaments + stock Kill Unit triggers (zero EUD)
ORNAMENTS, ORNAMENT = 930, 1
sprites = [(ORNAMENT, 3000 + 16 * (k % 40), 3560 + 16 * (k // 40)) for k in range(ORNAMENTS)]

# After Pack 1/2 bursts, trickle-kill 1-4 Zerglings per trigger pass to hold saturation
TRICKLE = [
    ("Refill 1", KILL_1 + 2, CALL_2 + 28, 1),
    ("Refill 2", KILL_2 + 2, 361, 2),
    ("Refill 2", 362, LAST_HIT, 4),
]
for name, start, end, n in TRICKLE:
    trig.append(trigger(P1, [deaths(CLOCK, AT_LEAST, start), deaths(CLOCK, AT_MOST, end)],
                        [kill_at(P2, ZERGLING, cage[name], n)]))
```

## Caveats
- **Requires an Extended Limits lobby (1,000 slots).** Under the default 500-slot limit, the `930` ornaments saturate the pool from frame 0, leaving no room for Act 1 or Act 3; lower the ornament count to match 500 if targeting default limits.
- **Every new effect sharing the pool is skipped while full.** This affects explosions, corpses and spell graphics requesting new slots on saturated ticks, not only nukes and Recall. The falling nuclear missile unit itself still draws.
- **Skipped visuals do not appear retroactively once slots reopen.** Act 3 restores visuals only for effects cast after the corpses finish expiring.
- **Uses only pure CHK data and stock triggers, so multiplayer stays in sync.** Every cast and kill runs through standard map triggers and player commands.
