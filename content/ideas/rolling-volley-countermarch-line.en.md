# Countermarch Infantry That Walk Through Front Ranks to Fire

> Three ranks of Marines synchronize their attack-start tick one line at a time while the rear rank walks straight through the front ranks to take the lead. On the left, disabling pass-through on the same beat causes the marching rank to jam and the line to collapse.

![Demo video](result/video.mp4)

## What the video shows
Two lanes each hold 54 Marines (three ranks of 18 at 35% HP) facing 12 waves of 3 HP Zerglings and Zealots on the same beat. The only difference is whether the marching rank gets the unit pass-through flag. The bottom HUD shows surviving Marines and remaining enemies in each lane.

- **Right lane (pass-through on)**: on every 30-tick beat, all 18 Marines in the active rank start their attack on the exact same tick, while the rear rank walks straight through both standing ranks to its new front row. Across 12 volleys and 11 advances (198 arrivals), standing ranks hold their spots and wipe out every wave.
- **Left lane (pass-through off)**: running the exact same beat, the marching rank jams behind the front ranks and fails to reach its stations in time, breaking the formation under the enemy charge.

## Concepts
```
 Three-rank rotation (30-tick beat · target split 6 ticks prior · march starts 48 ticks prior)
   ├─ ① Standing ranks (ST_AIM) ── hold Pathing Flags bit 1 (0x02) locked; split targets + Order Queue Timer=0 at -6t
   ├─ ② Marching rank (ST_WALK) ── Move order (6) + Ground Weapon Cooldown=40; (right only) Status Flags 0x00800000
   │                               clear pass-through on arrival -> return to Attack Move (14)
   └─ ③ Volley tick (ST_FIRE)   ── unlock Pathing Flags + zero Order Queue Timer & Ground Weapon Cooldown
                                   -> all 18 Marines begin attacking on the same tick (relocked within 3 ticks)
```

### ① Trigger lock and synchronized start — zero spread in attack start
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md) · [Current order](../../concepts/current-order.md)

To keep standing Marines from firing early, `step()` locks bit 1 (`0x02`, `0x0200` in the `+0x104` DWORD) of [Pathing Flags](ref:cunit-105) every frame, since engine order transitions can clear it.
- Six ticks before each volley (`AIM = 6`), `shareTargets()` assigns targets left-to-right across the firing rank's standing (`ST_AIM`) Marines using [Attack Unit (Normal)](ref:dat-orders-10), [Order Target Unit](ref:cunit-5c) and [Order Target X](ref:cunit-58), while `ready()` holds [Order Queue Timer](ref:cunit-85) at `0` so they turn into line.
- On the volley tick, `volley()` unlocks bit 1 and zeroes both [Order Queue Timer](ref:cunit-85) and [Ground Weapon Cooldown](ref:cunit-55) on that rank's `ST_AIM` Marines. Because `giveOrder()` also clears [Main Order Timer](ref:cunit-54), all 18 Marines begin attacking on the exact same tick.
- As soon as cooldown rises—or after the 3-tick window (`WINDOW = 3`)—bit 1 relocks so no stray shots leak out.

```eps
function volley(rank) {
    steady = 99;
    for (var i = 0; i < count; i++) {
        if (uRank[i] != rank || state[i] != ST_AIM) continue;
        const e = uE[i];
        if (maskread_epd(e + 0x4C / 4, 0xFF00) != 10 << 8) continue; // Attack Unit
        maskwrite_epd(e + 0x104 / 4, 0, 0x0600);  // unlock Pathing Flags disarm bit
        maskwrite_epd(e + 0x84 / 4, 0, 0xFF00);   // Order Queue Timer = 0
        maskwrite_epd(e + 0x54 / 4, 0, 0xFF00);   // Ground Weapon Cooldown = 0
        cool[i] = 0; openFor[i] = 0; state[i] = ST_FIRE;
    }
}
```

### ② Pass-through countermarch — advancing without pushing standing ranks
48 ticks before a rank's turn, `march()` moves the rear rank's goal Y forward by `34` pixels while keeping each Marine's [Position X](ref:cunit-28) column and issues [Ignore (Normal)](ref:dat-orders-6).
- On the right lane, `march()` sets the unit pass-through bit (`0x00800000`) in [Status Flags](ref:cunit-dc), letting marching Marines walk straight through the two standing ranks without colliding.
- While walking, [Ground Weapon Cooldown](ref:cunit-55) stays pinned at `40` so no extra shot slips out on the arrival tick.
- Reaching `goal[i]` clears the pass-through bit and returns the Marine to [Attack Move](ref:dat-orders-14). Any unit whose [Main Order ID](ref:cunit-4d) becomes [Die](ref:dat-orders-0) or whose HP hits `0` leaves tracking.

```eps
function march(rank, y) {
    for (var i = 0; i < count; i++) {
        if (uRank[i] != rank || state[i] == ST_GONE) continue;
        goal[i] = (goal[i] & 0xFFFF) + y * 65536;
        if (uPass[i] != 0) maskwrite_epd(uE[i] + 0xDC / 4, 0x00800000, 0x00800000);
        giveOrder(i, 6, goal[i]);  // Move order
        state[i] = ST_WALK;
    }
}
```

## Caveats
- **Synchronized volleys require clearing all three timers.** Leaving [Main Order Timer](ref:cunit-54) (target search), [Order Queue Timer](ref:cunit-85) (order tick) or [Ground Weapon Cooldown](ref:cunit-55) misaligned spreads the rank across multiple frames.
- **Zero spread measures attack-start ticks.** Every Marine in the rank starts its attack cycle on the same tick; actual impact times can still vary with distance to each target.
- **Standing and marching ranks run different states.** Only standing ranks stay locked in aim state and receive target splits; marching ranks stay on Move with cooldown held at `40`.
- **The left lane is a blocked countermarch, not plain attack-move.** The comparison isolates the pass-through flag within the countermarch beat rather than arguing that countermarch beats standard attack-move.
- **In multiplayer every player runs `step()` on the same frame.** No global tables are modified, yet per-unit flags and orders are synced state that must never be written locally. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
