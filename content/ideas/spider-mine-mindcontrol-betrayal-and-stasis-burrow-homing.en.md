# Spider Mines That Chase Friendly, Frozen and Cloaked Prey

> Once a Spider Mine pops up and latches onto a target, its chase loop never re-checks ownership, Stasis invincibility, burrow or cloak detection. Under pure stock rules it chases down Mind-Controlled teammates, Stasis-frozen tanks, burrowed Zerglings and cloaked Ghosts alike.

![Demo video](result/video.mp4)

## What the video shows
Three arenas showcase stock Spider Mine homing rules without modifying a single byte of game data or unit memory. The bottom HUD shows popup/detonation estimates and casualty counts for each act.

- `[J]` **Act 1 — Friendly fire via Mind Control**: eight Blue mines pop on a Red Ultralisk, and a Blue Dark Archon immediately Mind Controls it into Blue and sprints into a Blue base (10 Marines and 2 Tank-Mode Siege Tanks). All eight friendly mines follow their new teammate straight in and detonate, killing 1 Tank and 9 Marines (10 of 12 friendlies).
- `[K]` **Act 2 — Stasis ice smash**: four Blue mines pop on a Red Siege Tank, and an Arbiter freezes only the Tank with Stasis Field. All four mines slam into the invincible ice block; the Tank keeps all 150 HP while the blast wipes out all 6 nearby Red Marines.
- `[L]` **Act 3 — Zero-detector burrow and cloak**: with zero of the 7 detector unit types on the map, two Red mines on the top lane track and kill two burrowed Zerglings, while on the bottom lane two Blue mines pop on two Red Ghosts that are then Mind Controlled into Blue, cloak and sprint east—yet the mines still track and kill both. `[H]` resets the active act.

## Concepts
```
 Two distinct checks inside Order 20 (Script (Spider Mine))
   ├─ ① Initial acquisition (state 3, armed underground)
   │     checks hostility, non-invincible/ground/non-building, cloak detection and 96 px (3 tiles)
   │     on match, latches target pointer into Order Target Unit -> state 4 (popup) -> state 5 (chase)
   │
   └─ ② Post-popup chase (state 5)
         checked: (1) target pointer non-null  (2) box distance <= 576 px  (3) movement succeeds past 30 px
         not re-checked: owner/alliance / Stasis/invincibility / burrow/cloak/detection
         -> within 30 px box distance, clears pointer, stores own position -> state 6 detonation
```

### ① Split between target acquisition (state 3) and chase (state 5)
→ Concept card: [Current order](../../concepts/current-order.md) · [Shared vision, fog and detection](../../concepts/vision-fog.md)

[Script (Spider Mine)](ref:dat-orders-20) on a [Spider Mine](ref:dat-units-13) runs its full target filter only in [Main Order State](ref:cunit-4e) `3` while burrowed. Once a unit passes hostility, non-invincibility, ground non-building, detection and 96-pixel range checks, the mine latches its pointer into [Order Target Unit](ref:cunit-5c) and pops up.
- After transitioning through state `4` into chase state `5`, the engine never re-checks [Player ID](ref:cunit-4c), alliance changes, [Status Flags](ref:cunit-dc) for burrow (`0x10`), cloak (`0x100`/`0x200`) or invincibility (`0x04000000`), or [Stasis Timer](ref:cunit-119).
- Because Mind Control, [Use Ability (Stasis Field)](ref:dat-orders-147), Burrow and Personnel Cloaking none of them wipe incoming [Order Target Unit](ref:cunit-5c) pointers, popped mines stay locked on.

```eps
// The stage touches no game rules or unit fields; it only reads stock mine and target state
var st     = bread(mine + 0x4E);   // Main Order State: 3=armed, 4=popup, 5=chase, 6=detonate
var tgt    = dwread(mine + 0x5C);  // Order Target Unit: owner/cloak not re-checked in state 5
var stasis = bread(tank + 0x119);  // mines still charge even while Stasis Timer > 0
```

### ② 30-pixel detonation and 576-pixel leash
→ Concept card: [Status timers and disable checks](../../concepts/status-timers.md)

The state-5 chase loop checks three conditions: the target pointer is still non-null, box distance stays at or within `576` pixels (18 tiles), and movement does not fail (`2`) while more than `30` pixels away. Failing any of the three returns the mine to state `1` to re-burrow.
- Once box distance drops to `30` pixels or less, the mine clears [Order Target Unit](ref:cunit-5c), writes its own coordinates into [Order Target X](ref:cunit-58) and [Order Target Y](ref:cunit-5a), and enters state `6`, triggering [Order Signal](ref:cunit-4f) and detonating [Spider Mines](ref:dat-weapons-6) (base damage `125`, splash radii `50 / 75 / 100` px, Effect `2`).
- Because Effect `2` splashes everyone regardless of alliance, Act 1 kills friendly Tanks and Marines and Act 2 wipes out Red Marines clustered next to the frozen Tank.

```eps
// Count post-popup state-6 entry or disappearance after popup as detonation estimates
if (isAliveOfType(mine, 13)) {
    if (bread(mine + 0x4E) >= 4) popped[i] = 1;
    if (bread(mine + 0x4E) >= 6) detonated[i] = 1;
} else if (popped[i] != 0) {
    detonated[i] = 1;
}
```

## Caveats
- **Popped mines do not chase indefinitely.** If the target dies, moves beyond `576` pixels box distance, or movement fails outside `30` pixels, the mine drops back to state `1` and re-burrows.
- **Act 3's Ghosts cloak after being Mind Controlled to Blue.** The Blue mines pop on Red Ghosts, Dark Archons seize them into Blue, and the now-friendly Ghosts cloak and sprint east while the same mines stay locked on.
- **HUD counters are tracking estimates.** `Still Chasing` counts cumulative popups (state 4+), `Detonated` counts state-6 entries or post-popup losses, and `Zero Detectors (0)` tallies the seven detector unit types.
- **The homing rules themselves work unchanged in multiplayer.** Only the demo's `[H]`, `[J]`, `[K]` and `[L]` act hotkeys read [Virtual Key Array](ref:eud-596a18) locally. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
- **Clearing [Main Order ID](ref:cunit-4d) or breaking target references stops the chase.** Effects such as `MoveUnit` that clear incoming target pointers drop the mine's lock.
