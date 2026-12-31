# Units Bound to Creep That Die Even While Invincible

> Pointing seven unit types' init and return-idle orders to Idle (Larva) binds ground and air units alike to creep. Whenever Idle (Larva) runs its tile check over bare ground, even invincible units are killed directly without taking damage.

![Demo video](result/video.mp4)

## What the video shows
Every unit on the clean snow stage is invincible. The bottom HUD shows surviving unit counts and scene hotkeys.

- `[J]` **Scene 1 (leaving the creep)**: the top lane uses matching-body heroes (Hyperion, Gantrithor, Torrasque) that keep their stock idle orders, while the bottom lane uses patched Battlecruiser, Carrier and Ultralisk. Given the exact same forward march orders across the creep border, all three top units survive on bare snow while the bottom three die one by one after finishing their moves (`3/3` vs `0/3`).
- `[K]` **Scene 2 (shrinking creep island)**: seven invincible units (Tank, Dragoon, Carrier, Ultralisk, Zealot, Archon, Battlecruiser) stand across a 17×5 creep island. As creep recedes from the outer tips through the ring to the center, each unit dies as bare snow opens underneath (`7/7 → 0/7`).
- `[L]` **Reset**: checks full table restoration and restarts the current scene.

## Concepts
```
 Units.dat - Human Init Action (7B) + Units.dat - Idle Order (7B) = 14B across 7 types → Order 77
        │
        ▼ Order 77 does not run during a Move order, so units can cross bare ground while moving
 Move ends → returns to Order 77 ([Idle (Larva)]) (ticks on its usual 9-frame slow cadence)
        │
        ▼ Tile creep check (never checks unit type, airborne flag, or invincibility)
 Creep present ── survives (twitches around its spot)
 Bare tile     ── direct kill without damage calculation (kills invincible units too)
```

### ① A 14-byte init and idle-return patch binding air and ground to creep
→ Concept card: [Current order](../../concepts/current-order.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

Every unit type has two separate 1-byte idle entries: [Units.dat - Human Init Action](ref:eud-662268) on spawn and [Units.dat - Idle Order](ref:eud-664898) after completing a command. By default, Carriers hold [Idle (Carrier)](ref:dat-orders-50) (`50`) while the other six target types hold regular guard orders.
- Writing order 77 ([Idle (Larva)](ref:dat-orders-77)) into both bytes for seven unit types — Siege Tank (`5`), Battlecruiser (`12`), Ultralisk (`39`), Zealot (`65`), Dragoon (`66`), Archon (`68`) and Carrier (`72`), 14 bytes total — hands them the Larva's creep check.
- Order 77 checks the tile beneath the unit without asking its unit type or whether it flies, and kills it directly rather than applying weapon damage. Even invincible Battlecruisers and Carriers (`0x04000000` in [Status Flags](ref:cunit-dc)) die on the spot.

```eps
const HUMAN_IDLE  = 0x662268; // Units.dat - Human Init Action (1B x 228)
const RETURN_IDLE = 0x664898; // Units.dat - Idle Order (1B x 228)
const TARGETS = [5, 12, 39, 65, 66, 68, 72];

function enableLarvaIdle() {
    backupOriginals();
    for (var i = 0; i < TARGET_COUNT; i++) {
        var uid = TARGETS[i];
        bwrite(HUMAN_IDLE + uid,  ORD_IDLE_LARVA); // 77
        bwrite(RETURN_IDLE + uid, ORD_IDLE_LARVA); // 77
    }
}
```

### ② When the check fires and when units can cross bare ground
The engine does not watch for the exact frame speed hits `0`; the check executes only when order 77 ([Idle (Larva)](ref:dat-orders-77)) actually runs.
- While [Main Order ID](ref:cunit-4d) holds a Move order, order 77 is inactive, so units can travel over bare ground. Once the move completes and falls back to order 77, the creep check runs on the normal 9-frame [Order Queue Timer](ref:cunit-85) cadence and kills any unit standing off creep.
- Inside order 77 there is also a separate creep check when movement targets diverge, and chasing a live parent ([Connected Unit](ref:cunit-80)) stored in [Target Unit](ref:cunit-14) skips the current-tile creep check.

### ③ Staged creep recession in Scene 2
Scene 2 shrinks a 17×5 creep island zone by zone. When a Zerg building disappears, the engine queues creep recession over its footprint, and recedes faster while many tiles sit in the queue.
- Each step borrows the Zerg bit (`0x01` in [Units.dat - Group Flags](ref:eud-6637a0)) and a custom footprint in [Units.dat - Building Dimensions](ref:eud-662860) on a hidden Engineering Bay (`122`) to start recession on that slice, alongside an off-screen `47×20` creep queue that speeds up shrinkage. Placing creep borrows `0x20000` in [Units.dat - Advanced Flags](ref:eud-664080) on a Kakaru (`94`) for one tick.

```eps
// Start creep recession on slice n by borrowing Zerg group flag and footprint for 1 tick
function recedePart(n) {
    putHelper(K_PART_X[n] + (K_PART_W[n] >> 1), 21);
    dropHelpers(K_PART_W[n], K_PART_H[n]);
}
```

## Caveats
- **Modifying the idle-order columns affects every player's units of those seven types.** Separate hero IDs with the same model stay untouched (as in Scene 1's top lane), and `restoreAll()` restores all 14 saved bytes cleanly.
- **Order 77 makes units twitch slightly even on creep.** If units must stay centered on exact tiles, leash them back when they drift past a threshold (`LEASH = 6px` in the demo's `callBack()`).
- **Never apply Larva idle to invincible keep-alive anchors.** Because the kill bypasses invincibility, an anchor standing off creep will disappear and can trigger defeat.
- **Modify the global order tables in synced code.** The demo's `[J]`, `[K]` and `[L]` scene keys read local [Virtual Key Array](ref:eud-596a18) input for single-player viewing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
