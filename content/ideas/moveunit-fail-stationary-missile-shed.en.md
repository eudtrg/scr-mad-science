# Shedding Homing Shots and Targets by Failing a Move

> Uses the engine's habit of clearing incoming target and homing-bullet links right before moving a unit. When placement fails, the broken links stay cleared, letting units shed salvos in place or hold out at a blocked Nydus entrance.

![Demo video](result/video.mp4)

## What the video shows
This is a two-act compilation. It chains the same pre-move target-clearing behavior across a failed trigger move (Act 1) and a blocked Nydus Canal entry (Act 2).

- **Act 1 (Failed `MoveUnit`)**: Left and right lanes on a space platform each hold a Siege Tank (150 HP), Marine (40 HP) and Ultralisk (400 HP), facing a salvo from 3 Battlecruisers (3 Yamato Guns), 2 Ghosts (2 Lockdowns), 2 Queens (2 Spawn Broodlings) and 4 Dragoons (4 Phase Disruptors). On the left control lane, the Marine and Ultralisk fall while the Tank takes heavy damage and is locked down. On the right lane, two such salvos (22 shots in total) are launched, and right after each launch a standard `MoveUnit` targets an unplaceable location for ground units. Once the move call finishes, all three units stand in place at `150/40/400` HP while the Siege Tank keeps shelling its Supply Depot.
- **Act 2 (Blocked Nydus exit)**: Two 35-HP Zerglings are ordered into a Nydus Canal whose exit across the river is plugged by a landed Factory, with a control group of 1 Ultralisk and 2 normal Zerglings right in front. Under fire from 5 Dragoons, 4 Guardians and 2 Photon Cannons, the front Ultralisk and two normal Zerglings are wiped out first, while both Zerglings at the entrance keep `35/35` HP. The top Zergling dies after its entry order is canceled, and once the blocking Factory lifts off, the bottom Zergling warps across the river alive.

## Concepts
```
 Move attempt (MoveUnit or Nydus entry)
     │
 ① Pre-move target wipe ── clears other units' target fields and incoming bullets' target links first
     │
     ▼ destination placement check
 ② Placement fails      ── unit returns to its original position, but the links cleared in ① stay gone
     │
     ├── Act 1 (MoveUnit fails): skips the order-reset step too → Siege Tank keeps shelling
     └── Act 2 (Nydus fails):    keeps entry order · retries every frame while ground weapon cooldown is 0
                                 once the blocking Factory lifts off, escapes across the river
```

### ① Pre-move target wipe — broken links stay gone even when placement fails
→ Concept card: [Current order](../../concepts/current-order.md) · [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

Before relocating a unit to a new coordinate, the engine first clears references that other units and incoming projectiles hold on that unit.
- Any nearby unit whose [Target Unit](ref:cunit-14), [Order Target Unit](ref:cunit-5c) or [Auto-Target Unit](ref:cunit-7c) matches the moving unit has that field cleared.
- Incoming projectiles whose [target](ref:cbullet-5c) matches the moving unit also lose their target link.
- This cleanup finishes before checking whether the destination has room to place the unit. When placement fails and the unit returns to its origin, none of those cleared links are restored.
- Target-dependent attacks such as Yamato Gun, Lockdown, Spawn Broodling and Phase Disruptor cannot apply their effect to the unit once the link is cut. Coordinate-based or splash effects that detonate at the last stored coordinate still affect units standing there.

### ② Act 1: Failed `MoveUnit` — returns to its spot and skips order reset
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md) · [Transport slots and subunits](../../concepts/transport-and-subunits.md)

Act 1 runs a single `MoveUnit(All, 229, P4, 3, 4)` per salvo toward a space-platform location where ground units cannot be placed.
- Internally, the move routine applies the destination coordinates and restores the original [Position X](ref:cunit-28) and [Position Y](ref:cunit-2a) when ground placement fails. Once the call returns, all three units stand back in place.
- The final order-reset step runs only after a successful move, so it is skipped too. The Siege Tank's turret ([Sub Unit](ref:cunit-70)) keeps its [Order Target Unit](ref:cunit-5c) locked onto the Supply Depot and keeps firing across both salvos.

```eps
// Act 1: once all 11 right-lane shots are airborne, fire MoveUnit once to unplaceable location 4
const live = dwread(0x64DEBC);          // Bullet Pool In-Use Count
if (!pulse && right == 2047 && live == 11 && !leftDrag) {
    pulse = tick;
    total++;
    MoveUnit(All, 229, P4, 3, 4);       // placement fails -> cuts targets/bullets, returns in place
}
```

### ③ Act 2: Blocked Nydus — retries every frame when ground weapon cooldown is 0
Act 2 uses the same pre-move target-clearing path inside [Enter (Nydus Canal)](ref:dat-orders-47) when a Zergling tries to emerge at the linked exit across the river.
- Plugging the open ground beside the exit with a landed Factory makes placement fail; the Zergling returns to the entrance while keeping [Enter (Nydus Canal)](ref:dat-orders-47) and trying again.
- While a Zergling's [Ground Weapon Cooldown](ref:cunit-55) is `0`, it bypasses the normal order throttle and retries every frame, cutting enemy target links on every tick.
- Canceling the entry stops the retries, leaving the Zergling exposed to incoming fire until it falls ([Die](ref:dat-orders-0)). Keeping the entry order until the Factory lifts off lets the next retry place it safely on the far bank.

```eps
// Act 1 read-only observers: sample coordinates, order and turret target without modifying units
function pos(u)     { return dwread(u + 0x28); }   // Position X / Position Y
function orderId(u) { return bread(u + 0x4D); }    // Main Order ID
function target(u)  { return dwread(u + 0x5C); }   // Order Target Unit
```

## Caveats
- **Coordinate-based and splash attacks still hit.** Clearing target links leaves the projectile's last coordinate intact, so area spells and splash bursts detonating at that spot still deal damage. Separate target-dependent hits from area effects.
- **Per-frame retries at a blocked Nydus require a zero ground weapon cooldown.** If [Ground Weapon Cooldown](ref:cunit-55) is non-zero or the unit leaves [Enter (Nydus Canal)](ref:dat-orders-47), retries slow down or stop and fire lands immediately.
- **Pick a destination where ground units cannot be placed.** To stay at the origin after the call finishes, placement must fail every time. If nearby ground opens up, the unit actually relocates there.
- **Target clearing is built-in engine behavior, while the demo uses EUD for metering.** Both acts use [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0) for per-frame cadence and read [HP](ref:cunit-08), [Lockdown Timer](ref:cunit-117) and [Bullet Pool In-Use Count](ref:eud-64debc) for the HUD. In multiplayer, run both `MoveUnit` and Nydus entry in synced logic. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
