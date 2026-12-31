# Four-Player God Hand Arena With Shared Cursors

> Four players pack mouse grid coordinates and right-click state into 16 bits of unused alliance columns so every window renders all four team-colored cursors. Holding right-click lifts ground units into a parabolic fling that bowls over foes on impact or drops them into the central tar pit.

![Demo video](result/video.mp4)

## What the video shows
Four split 2×2 multiplayer windows view the same arena simultaneously. Each corner holds 11 fighters per player (8 Marines, 1 Ultralisk, 1 Zealot and 1 Dragoon — 44 total slots) around a central lethal tar pit. The bottom HUD shows cumulative grabs, throws, pit KOs, total kills and the `4 Cursors Synced` indicator once all four hands have reported in.

- **Shared live 4-player cursors**: all four windows display every player's rotating team-colored cursor ring, plus a floating lift bubble tracking whichever fighter that hand is holding.
- **Grab and bowling shockwaves**: holding right-click grabs the nearest free fighter within 42 px and drags it through the air; releasing launches a 16-tick parabolic arc. On touchdown, an Ultralisk throw blasts enemies within 72 px (120 HP landing damage) while other throws blast within 54 px (60 HP landing damage), sending knocked foes flying.
- **Central tar pit KOs**: landing inside the tar pit—or aiming a direct throw into it—immediately removes the fighter with a blast. Only enemy eliminations award Custom Score and increment kills, and eliminated fighters respawn in their home corner 150 ticks later reusing the same slot.

## Concepts
```
 ① 4-player mouse bridge (8 unused alliance columns × 2 bits = 16 bits per player)
    Local mouse (16 px grid X/Y + right-click bit + valid bit) ──▶ Command 0x0E
    Every client interpolates halfway per tick ──▶ moves team ring (927) & bubble (363)
        │
        ▼ Right-click grab or shockwave knock (44 fighter slots · per-type lift queue)
 ② Lift → Reset Collision → Glide → Land pipeline
    Lift Off (Order 72) ─▶ Reset Collision (Order 150)
      ─▶ Movement State 9 velocity glide (collision cleared, separate parabolic Z)
      ─▶ Touchdown check (tar pit KO / bowling shockwave) ─▶ Land (Order 70 state 2)
```

### ① 16-bit alliance mouse bridge — sharing four cursors across every window
→ Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)

[Player Alliances](ref:game-e544) stores 12 two-bit cells per player. In a 4-player arena using P1–P4, the eight trailing unused columns (`P5–P12`) give each player an independent 16-bit synced channel.
- Locally, each client reads [Screen Coordinate X](ref:eud-628448), [Screen Coordinate Y](ref:eud-628470), [Mouse Coordinate X](ref:eud-6cddc4), [Mouse Coordinate Y](ref:eud-6cddc8) and right-button bit `8` from [Mouse Button State](ref:eud-6cddc0), packs a 16-pixel grid coordinate (`7-bit X + 7-bit Y + right-click + valid bit`), and sends it via alliance packet `0x0E`.
- Every client reads the delivered columns and eases each hand halfway toward its latest grid target each tick (`handX += (target - handX) / 2`), gliding an invincible team-colored ring (`927`) and lift bubble (`363`) spawned through a temporary [Sprites.dat - Image](ref:eud-666160) swap.

```eps
function sendHand(player) {
    if (getuserplayerid() != player) return;
    const mx = bound(dwread(SCREEN_X) + (dwread(MOUSE_X) & 0x3FFF), 720, 1327);
    const my = bound(dwread(SCREEN_Y) + (dwread(MOUSE_Y) & 0x1FFF), 736, 951);
    var v = (mx >> 4) | ((my >> 4) << 7) | 0x8000;
    if ((dwread(MOUSE_B) & RIGHT_BUTTON) != 0) v |= 0x4000;
    var links = v << 8; // pack 16 bits into unused columns P5..P12
    for (var p = 0; p < PLAYERS; p++) {
        links |= (bread(ALLIES + player * 12 + p) & 3) << (p * 2);
    }
    bwrite(packet, 0x0E);
    dwwrite(packet + 1, links);
    QueueGameCommand(packet, 5);
}
```

### ② Lifting ground units and parabolic flings — Orders 72, 150, 70 and state-9 glide
→ Concept card: [Flingy](../../concepts/flingy.md) · [Current order](../../concepts/current-order.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

Lifting ground units cleanly borrows the building lift flag and aerial draw layer per unit type across four synchronized stages.
- **Lift (`ST_LIFT`)**: sets bit `0x20` in [Units.dat - Advanced Flags](ref:eud-664080) and gives [Lift Off (Building)](ref:dat-orders-72). Because that table is shared per type, the implementation tracks one active `liftedKind` backup per tick and buffers mixed-type requests in an 8-entry queue (`Q_SIZE`) plus fighter-slot spill (`ST_SPILL`) for subsequent ticks.
- **Reset collision (`ST_RESET`)**: on the next tick, restores the traits entry, temporarily raises [Units.dat - Elevation Level](ref:eud-663150) to `17`, and runs [Reset Collision (2 Units)](ref:dat-orders-150) to decouple the airborne body from its ground shadow.
- **Hold and fling (`ST_HELD` → `ST_FLY`)**: sets [Movement State](ref:cunit-97) to `9` and writes exact per-tick deltas into [Move Speed On X-Axis](ref:cunit-40) and [Move Speed On Y-Axis](ref:cunit-44), clearing the collision bit (`0x00100000`) in [Status Flags](ref:cunit-dc) so units sail over walls along a 16-tick arc.
- **Touchdown and tar pit (`ST_TOUCH` → `ST_LAND`)**: if the landing spot or direct throw target lies inside the pit, setting [Remove Timer](ref:cunit-110) to `1` removes the unit cleanly. Otherwise, touchdown triggers the impact shockwave, runs [Land (Drone)](ref:dat-orders-70) stage `2` to reattach the shadow, and restores walking physics.

## Caveats
- **The alliance channel fits up to four players.** Packing 16 bits requires eight vacant columns (`P5–P12`) per player row, leaving no room in a full 8-player lobby.
- **Mixed-type lifts queue across consecutive ticks.** Because the single backup handles one unit type per tick, two competing types stagger by 1 tick and four simultaneous types stagger up to 3 ticks.
- **Structures, turret carriers, loaded, burrowed and disabled units are excluded.** `canGrab()` filters out buildings, air, burrowed, embarked, subunit-bearing and locked/stasis/maelstrom units.
- **`4 Cursors Synced` tracks receipt of valid packets from all four hands.** Coordinates travel on a 16-pixel grid and interpolate identically on every client, and total kills count repeated enemy eliminations across 150-tick respawns.
