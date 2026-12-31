# A Battlecruiser Firing Flame From Seven Hull Gunports

> Linking seven Firebats hidden inside a Dropship to a Battlecruiser under the Bunker Guard order makes the engine read the stock 17-direction × 7-gunport attack overlay table (`battlecr.lox`) and fire flame from seven hull ports in every direction.

![Demo video](result/video.mp4)

## What the video shows
In open dark space, a vanilla Battlecruiser is contrasted against a 7-battery Battlecruiser. The bottom text shows the active act, newly detected flame sprite count (`Plumes`) and controls.

- **`[J]` 7-Battery Spin (Act 1)**: the left vanilla Battlecruiser fires its regular nose laser at one enemy Mutalisk. The right Battlecruiser glides in a tight circle turning past 360 degrees while blazing flame outward from seven hull ports toward seven surrounding Mutalisks (slots `0`–`6`, northwest open).
- **`[K]` Mobile Sweep (Act 2)**: the Battlecruiser flies an S-curve from left to right while seven flanking Mutalisks fly alongside it, trailing multi-gunport flame streams on the move.
- **`[L]` Reset**: disarms all seven hidden shooters, restores the `InAir` flag on the grounded targets and all six modified DAT entries back to stock, then clears the arena.

## Concepts
```
 ① Hide & link      ── load 7 Firebats into a Dropship, set InBuilding (0x20),
        │              point Connected Unit at the Battlecruiser + Order 5 (Guard Bunker)
        ▼
 ② Hull tracking    ── base flame coordinates come from the shooter itself, so each
        │              hidden Firebat tracks the Battlecruiser within 14 pixels per axis
        ▼
 ③ 17×7 overlay     ── on fire, the engine reads battlecr.lox on Battlecruiser image 218
        │              using hull facing × shooter slot (0–6) and spawns FlameThrower (378)
        ▼
 ④ NW slot-7 guard  ── battlecr.lox has only slots 0–6, so firing in the NW wedge is held
```

### ① Hide in a transport and link — borrow the Battlecruiser's attack overlay
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md) · [Images and iscript](../../concepts/iscript.md)

The stock [Terran Battlecruiser](ref:dat-units-12) weapon [ATS Laser Battery (Normal)](ref:dat-weapons-19) shares a single 75-pixel forward offset. Yet the Battlecruiser main image ([Battlecruiser](ref:dat-images-218)) still links `battlecr.lox` in [Images.dat - Attack Overlay](ref:eud-66b1b0), containing 17 directions × 7 gunport offsets.
- Load seven [Terran Firebat](ref:dat-units-32) shooters into an offscreen Dropship (`0x40` in-transport bit on), then set `InBuilding` (`0x20`) and clear the movable bit (`0x20000`) in [Status Flags](ref:cunit-dc).
- Point [Connected Unit](ref:cunit-80) at the Battlecruiser and assign Order 5 ([Guard (Bunker)](ref:dat-orders-5)) in [Main Order ID](ref:cunit-4d).
- When a bunker Firebat fires, the engine computes slot `((dir + 0x10) >> 5) & 7` from the shooter's [Current Direction 1](ref:cunit-21), reads the connected Battlecruiser's current frame and horizontal flip flag, looks up the gunport offset in `battlecr.lox` and spawns sprite [FlameThrower](ref:dat-sprites-378).
- Before spawning the Firebats, set their [Units.dat - Elevation Level](ref:eud-663150) to `16` so the flame draws above the Battlecruiser hull, and tune [Weapons.dat - Maximum Range](ref:eud-657470), [Weapons.dat - Damage Amount](ref:eud-656eb0), [Weapons.dat - Upgrade Bonus](ref:eud-657678), [Weapons.dat - Cooldown](ref:eud-656fb8) and [Weapons.dat - Attack Angle](ref:eud-656990) for the broadside volley.

```eps
function armBatteryShooter(u, host, target, initCooldown) {
    if (!isAlive(u) || !isAlive(host)) return 0;
    if ((dwread(u + 0xDC) & FLAG_IN_TRANS) == 0) return 0;
    dwwrite(u + 0x80, host);                                    // Connected Unit = Battlecruiser
    dwwrite(u + 0xDC, (dwread(u + 0xDC) | FLAG_IN_BLDG) & MASK_NO_MOVE);
    bwrite(u + 0x4D, ORD_BUNKER_GRD);                           // Guard (Bunker)
    bwrite(u + 0x27, 1);                                        // high-speed snap movement
    bwrite(u + 0x22, SNAP_TURN);                                // instant turn
    dwwrite(u + 0x34, SNAP_SPEED);                              // top speed 0x10000
    wwrite(u + 0x48, SNAP_ACCEL);
    bwrite(u + 0x55, initCooldown);                             // 1-tick stagger per gunport
    return 1;
}
```

### ② Hull tracking — base coordinates come from the shooter
The engine adds the `battlecr.lox` offset to **the Firebat shooter's own coordinates**, not directly to the Battlecruiser's center. If the hidden Firebats lag behind, flames appear detached from the hull.
- Set each shooter's [Flingy Movement Type](ref:cunit-27) to `1` and maximize [Flingy Top Speed](ref:cunit-34), [Current Speed 1](ref:cunit-38), [Move Speed](ref:cunit-3c), [Flingy Acceleration](ref:cunit-48) and [Flingy Turn Radius](ref:cunit-22) so every shooter pulls onto the Battlecruiser's [Position X](ref:cunit-28) and [Position Y](ref:cunit-2a) each tick.
- Whenever a shooter is farther than 14 pixels on either axis, hold [Ground Weapon Cooldown](ref:cunit-55) at `3` or higher so it does not fire in transit.
- Once locked within 14 pixels and ready to fire (`cooldown <= 1`), pin its coordinates for 1–2 ticks so it finishes turning straight toward its sector target before firing.
- Because [Flame Thrower (Normal)](ref:dat-weapons-25) is a ground-only weapon, clear the `InAir` bit (`0x04`) in [Status Flags](ref:cunit-dc) on the seven Mutalisk targets while they are engaged, and restore `0x04` before removing them.

### ③ Northwest slot-7 guard — stay inside the 7-slot table
`battlecr.lox` stores only slots `0`–`6`, while the 3-bit slot index derived from shooter direction spans `0`–`7`. Slot `7` covers the northwest wedge (`dir 208..239`) and lies past the end of the table.
- Place the seven targets only in the N, NE, E, SE, S, SW and W sectors (slots `0`–`6`), leaving northwest empty.
- Each tick, if a target drifts into the northwest wedge or a shooter's facing enters `204..242`, clear [Order Target Unit](ref:cunit-5c) or keep [Ground Weapon Cooldown](ref:cunit-55) at `1` or higher to hold fire until it turns out of slot `7`.

```eps
const dir = bread(u + 0x21);              // Current Direction 1
if (dir >= 204 && dir <= 242) {           // safety margin around slot 7 (NW 208..239)
    if (bread(u + 0x55) < 1) bwrite(u + 0x55, 1);
}
```

## Caveats
- **Disarm every shooter before removing the host or carrier.** Clear `InBuilding` (`0x20`), restore [Connected Unit](ref:cunit-80) to the original Dropship and switch to Order 23 ([Nothing 2 (Normal)](ref:dat-orders-23)) before deleting the Battlecruiser or Dropship so no dangling pointer remains.
- **Restore `InAir` (`0x04`) on grounded flyers before death or removal.** Removing an air unit with `0x04` cleared can leave stale entries in the air repulsion grid.
- **Keep slot 7 (northwest) guarded at all times.** Pair sector target placement with the per-tick direction cooldown clamp so the engine never reads past slot `6` of `battlecr.lox`.
- **The modified DAT entries are global and the demo syncs its controls.** Reset restores all six DAT rows to stock, and `[J]`/`[K]`/`[L]` requests travel through a synced alliance command packet. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
