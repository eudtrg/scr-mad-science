# Enemy Ground Army Woken by Opening an Isolated Door

> Computer ground units ignore a hero stamped with the unreachable-target flag even when it walks right between them. Opening a single Installation Door in a separate sealed room via a standard trigger arms a global flag reset that wakes the plaza army.

![Demo video](result/video.mp4)

## What the video shows
Inside one screen split by a 2-tile chasm, the left isolated chamber holds a closed Installation Door, a Terran Beacon and an invulnerable P1 Marine, while the right plaza holds 30 P2 computer ground units (12 Zealots, 14 Zerglings, 4 Ultralisks), 1 P2 Mutalisk air control and the P1 hero [Fenix (Zealot)](ref:dat-units-77). The door sits 352 px horizontally from the plaza hero.

- **Act 1 (door closed — ground ignores, air attacks)**: the hero strolls through all 30 ground enemies with 0 ground attack orders and 0 movement, while the lone Mutalisk keeps attacking normally.
- **Act 2 (door opens → global wakeup)**: walking the left Marine onto the Beacon fires stock `SetDoodadState(Disable)` on the door. Fifty ticks after the door opens, the hero's unreachable flag clears, up to 29 of the 30 ground units enter attack state, and up to 27 move 24 px or more to rush the hero.
- `[L]` **Reset**: closes the door and restores both chambers to their starting setup.
- HUD labels (`Ground Ignore Hero`, `Ground Enemies Rush Hero!`) count ground units holding an attack-family order or targeting the hero.

## Concepts
```
 ① Stamp flag ── off-screen sealed P3 Ultralisk fails to cross chasm to reach hero
                 → sets Status Flags bit 0x80 (unreachable) on hero, then Ultralisk is removed
     │
     ▼
 ② Door closed ── P2 computer ground units skip 0x80 targets outside weapon range (0 attacks, 0 move)
                  P2 air Mutalisk bypasses the ground filter and attacks normally
     │
     ▼ (left Marine steps on Beacon → SetDoodadState(Disable) opens Door 205)
 ③ Global reset armed ── stock door-open signal sets the engine's global unreachable-reset flag
     │
     ▼ (next periodic path-reset pass, 50 ticks after door open)
 ④ Plaza wakes up ── 0x80 clears across the active list → plaza ground units lock on and rush
```

### ① The unreachable-target bit (`0x80`) — a filter for computer ground units
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

In a sealed 3×3 room off the right edge of the screen, a lone P3 Ultralisk attempts to reach P1 [Fenix (Zealot)](ref:dat-units-77) across an impassable chasm, hits the blocked edge, and causes the engine to stamp bit `0x80` into the hero's [Status Flags](ref:cunit-dc). As soon as the bit appears, the stage removes the P3 Ultralisk and turns P2 hostile.
- Computer ground attackers skip targets carrying `0x80` whenever those targets lie outside weapon range, so all 30 melee ground units stay still as the hero walks past.
- Air units ignore ground reachability, letting the P2 Mutalisk attack the hero throughout Act 1.

```eps
// tech.eps is strictly read-only, observing bit 0x80 on the hero and 0x400 on the door
const FLAG_UNREACHABLE = 0x80;
const FLAG_DOODAD_OPEN = 0x400;

function hasUnreachableFlag(u) {
    if (!isAliveUnit(u)) return 0;
    if ((dwread(u + 0xDC) & FLAG_UNREACHABLE) != 0) return 1;
    return 0;
}
function isDoorOpened(u) {
    if (!isUnitSlotPresent(u)) return 0;
    if ((dwread(u + 0xDC) & FLAG_DOODAD_OPEN) != 0) return 1;
    return 0;
}
```

### ② Why opening an indoor door clears the flag everywhere
→ Concept card: [Current order](../../concepts/current-order.md)

Opening an Installation Door ([Left Upper Level Door](ref:dat-units-205)) can unblock previously unreachable corridors, so when stock `SetDoodadState(Disable)` finishes its door-open signal, the engine raises a global path-reset request.
- On the next periodic path-reset pass, the engine walks the active unit list and clears bit `0x80` in [Status Flags](ref:cunit-dc) map-wide rather than only near the door.
- Even though a 2-tile chasm separates the door from the plaza, the hero's flag clears and P2 ground units immediately take [Attack Unit (Normal)](ref:dat-orders-10), [Attack Ground (Unused)](ref:dat-orders-12) or [Attack Move](ref:dat-orders-14) onto the hero ([Order Target Unit](ref:cunit-5c) or [Auto-Target Unit](ref:cunit-7c)).

```eps
// Stepping onto the left Beacon fires stock SetDoodadState(Disable) on Neutral Door 205
boxLoc(LOC_BEACON, BEACON_X, BEACON_Y, 44);
if (Bring(P1, AtLeast, 1, T.UID_MARINE, LOC_BEACON)) {
    if (doorTriggerSent == 0 && phase >= 1) {
        boxLoc(LOC_DOOR, DOOR_X, DOOR_Y, 64);
        SetDoodadState(Disable, T.UID_DOOR, P12, LOC_DOOR);
        doorTriggerSent = 1;
    }
}
```

## Caveats
- **The unreachable bit (`0x80`) filters only out-of-range computer ground units.** Air units, human-controlled units and enemies already within melee weapon range still engage.
- **Clearing waits for the next periodic path-reset pass rather than firing on the door's opening tick.** In the demo, the hero's `0x80` bit clears 50 ticks after the door opens.
- **Not every unit in a dense crowd moves simultaneously.** Out of 30 plaza units, up to 29 enter attack state and 27 displace by 24 px or more around collisions.
- **Stamping, ignoring, door opening and global reset all run on stock triggers and AI.** The demo uses EUD only for [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0), the local `[L]` reset key ([Virtual Key Array](ref:eud-596a18)) and HUD telemetry. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
