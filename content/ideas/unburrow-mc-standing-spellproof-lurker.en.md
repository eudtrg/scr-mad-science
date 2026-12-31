# Standing Lurker That Fires Spines and Evades Five Spells

> Enabling the 1-byte interruptible flag on Unburrow lets a Dark Archon Mind Control a Lurker mid-rise, leaving it visibly upright while keeping its internal burrowed flag set. Standing above ground, it fires spines and avoids Stasis, Maelstrom, Plague, Ensnare, Recall and Siege mid-splash.

![Demo video](result/video.mp4)

## What the video shows
A burrowed enemy Lurker, two normal standing friendly Lurkers and a detector-less Dark Archon face off in a desert arena. The bottom HUD shows the burrowed bit, fallen Marines and post-re-unburrow freeze state.

- **Cut 1 (mid-unburrow Mind Control)**: 5 frames after the red Lurker begins unburrowing (right as cloaking clears), the Dark Archon lands Mind Control. The Lurker switches teams visibly upright while its internal burrowed bit stays `1`.
- **Cut 2 (standing spine barrage)**: as enemy Marines charge, the two normal Lurkers beside it cannot fire, yet the stolen Lurker fires Subterranean Spines straight from underfoot.
- **Cuts 3–4 (five spells and mid-splash contrast)**: Maelstrom, Stasis Field, a Siege Tank shell on a midpoint decoy (medium splash), Plague, Ensnare and Recall hit both sides. Normal standing Lurkers freeze, take 30 splash damage, catch Plague/Ensnare and get Recalled, while the standing MC Lurker records zero effect on all six checks.
- **Cuts 5–6 (second Unburrow reset)**: clicking Unburrow on the standing MC Lurker plays the full cycle to completion, clearing the burrowed bit to `0`, halting spine fire and letting a final Stasis Field freeze it solid. `[J]` enables the patch, `[K]` runs stock control and `[L]` resets.

## Concepts
```
 Orders.dat - Can Be Interrupted [Unburrow (118)] : stock 0 -> 1 (1 byte)
     │
     ▼ Enemy Lurker starts Unburrow (visual uncloak runs first; internal burrowed bit clears only on completion signal)
 ① Mid-rise Mind Control ── interrupts Order 118 in the window between uncloak (0) and completion signal
     │                      result: visibly upright (cloaked 0) + internal Status Flags burrowed bit (0x10) = 1
     ▼
 ② Persistent burrow bit ── fires Subterranean Spines (109) · evades Stasis/Maelstrom/Plague/Ensnare/Recall & Siege mid/outer splash
     │
     ▼
 ③ Second Unburrow       ── runs cleanly to completion signal -> clears 0x10 -> returns to normal standing Lurker
```

### ① One interruptible byte — opens the gap between uncloak and flag clear
→ Concept card: [Current order](../../concepts/current-order.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

When a [Zerg Lurker](ref:dat-units-103) starts [Unburrow](ref:dat-orders-118), the engine clears its secondary order and begins the rise animation, turning off the cloak bits (`0x300`) early so the unit becomes visible. The internal burrowed bit (`0x10`) in [Status Flags](ref:cunit-dc), however, is only cleared when the animation's completion signal arrives.
- Under stock data, [Orders.dat - Can Be Interrupted](ref:eud-665040) for Order `118` is `0`, protecting the rise from interruption. Flipping that single byte (`0x6650B6`) to `1` lets [Use Ability (Mind Control)](ref:dat-orders-182) cut Order `118` short before the completion signal runs.
- Because cloaking has already cleared, a Dark Archon can target it with zero detectors, leaving it visibly upright while keeping `0x10` set so it still fires [Subterranean Spines](ref:dat-weapons-109).

```eps
const ORDERS_INT_UNBURROW = 0x665040 + 118; // Orders.dat - Can Be Interrupted [Unburrow]

function enableTech() {
    bwrite(ORDERS_INT_UNBURROW, 1);         // stock 0 -> 1 (single byte)
}

function disableTech() {
    bwrite(ORDERS_INT_UNBURROW, origIntUnburrow);
}
```

### ② The five evaded spells and the splash-radius boundary
→ Concept card: [Status timers and disable checks](../../concepts/status-timers.md)

Five spells—[Use Ability (Stasis Field)](ref:dat-orders-147) ([Stasis Timer](ref:cunit-119)), [Use Ability (Maelstrom)](ref:dat-orders-186) ([Maelstrom Timer](ref:cunit-124)), [Use Ability (Plague)](ref:dat-orders-144) ([Plague Timer](ref:cunit-11a)), [Use Ability (Ensnare)](ref:dat-orders-146) ([Ensnare Timer](ref:cunit-116)) and [Use Ability (Recall)](ref:dat-orders-137)—all skip targets whose burrowed bit (`0x10`) is set.
- Siege Tank splash ([Arclite Shock Cannon (Normal)](ref:dat-weapons-27), radii `10 / 25 / 40`) checks the burrowed bit in its medium and outer rings, so hitting a decoy between the two Lurkers deals 30 damage to the normal Lurker and 0 to the MC Lurker.
- Running [Unburrow](ref:dat-orders-118) a second time lets the completion signal clear `0x10`, stopping spine fire and letting Stasis (`131`) freeze it immediately.

```eps
// Right after MC, internal burrowed (0x10) stays 1 while cloaked (0x300) is 0
function isBurrowed(u) { return ((dwread(u + 0xDC) & 0x10) != 0) ? 1 : 0; }
function isCloaked(u)  { return ((dwread(u + 0xDC) & 0x300) != 0) ? 1 : 0; }
```

## Caveats
- **It does not evade every spell in the game.** [Psi Storm](ref:dat-weapons-84) evaluates inner-radius (`48` px) damage before the burrowed check, and [Use Ability (Irradiate)](ref:dat-orders-143) skips only the graphic overlay while still applying [Irradiate Timer](ref:cunit-118).
- **Direct inner-radius Siege splash (10 px) still hits.** Only the medium (`25`) and outer (`40`) splash bands check the burrowed bit; the stage places the decoy at the midpoint to hit the medium ring.
- **The `Orders.dat` byte applies to every burrowing unit on the map.** Zerglings and Hydralisks also become interruptible mid-unburrow while it is set, so call `disableTech()` to restore `0` once the capture finishes.
- **HUD lines summarize each phase.** `Spine Kills` counts fallen P3 Marines, and the Cut 3–4 banner labels the test phase while separate telemetry records `0` across all six checks until [Main Order ID](ref:cunit-4d) completes the second Unburrow.
- **In multiplayer every player runs `enableTech()` on the same frame.** The demo's `[J]`, `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
