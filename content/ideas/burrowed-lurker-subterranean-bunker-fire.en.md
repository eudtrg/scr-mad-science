# A Burrowed Lurker Firing Bunker Flames and AA

> Gives Lurkers 4 transport slots and Load/Unload buttons, then holds riding Terran infantry in Bunker Guard tracking the Lurker's coordinates. One burrowed mound fires Lurker spines alongside Firebat flames and Marine/Ghost anti-air, then unburrows, relocates, re-burrows and unloads cleanly.

![Demo video](result/video.mp4)

## What the video shows
On bright desert ground, three switchable scenes show the subterranean Lurker bunker's firepower and mobility. The bottom HUD shows the live passenger count (`{0..4}/4 inside`) and active mode.

- **`[H]` 1:1 Contrast**: left is an empty burrowed Lurker; right is a burrowed Lurker carrying 2 Firebats and 2 Marines (transport capacity and UI rows apply globally to Lurker `103`, so the left mound is the unloaded control). Symmetric squads of 2 Dragoons, 2 Zealots and 3 Mutalisks receive Move orders every 12 ticks; the empty mound cannot touch air, whereas the loaded mound unleashes Lurker spines, Firebat flames and Marine anti-air to clear both ground and air.
- **`[J]` Mobile Bunker**: 2 Firebats, 1 Marine and 1 Ghost board a burrowed Lurker, unburrow and walk east, dig a fresh mound, defeat approaching Dragoons, Marines and Wraiths with combined fire, and run `Unload All` to disembark all 4 troops onto the mound.
- **`[K]` Sniper Mound**: 4 Ghosts inside a burrowed Lurker use the `+64`-pixel bunker range bonus to snipe distant Dragoons and Wraiths. `[L]` resets the scene and `[O]` restores defaults.

## Concepts
```
 ① Transport patch ── Lurker (103): Transport Space Provided = 4 · transport panel · 9-button card (Load/Unload/Burrow)
     │
 ② Bunker riders   ── riding Terran infantry: Order 5 (Guard Bunker) + InBuilding (0x20, +64 px range) + snap tracking
     │                while targeting, Connected Unit -> off-screen Bunker (8-dir muzzle/flame table, drawn on mound)
     ▼
 ③ Spines & unload ── Guard (3) scan timer stays unblocked so Lurker fires its own spines (weapon 109) freely
                      Order 111 re-links riders to Lurker and zeroes the 15-tick non-building delay each frame
```

### ① Giving Lurkers transport capacity and a 9-button command card
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md) · [Command card](../../concepts/button-set.md)

The stock Lurker (`103`) has `0` transport space. `enableSubterraneanBunker()` patches three tables for loading and UI.
- Setting Lurker `103`'s [Units.dat - Transport Space Provided](ref:eud-660988) to `4` lets four 1-slot Terran infantry board.
- Wiring [Unit Information](ref:eud-5193a0) for `103` to the stock transport wireframe callbacks displays live rider slots, while [s_button Offset](ref:eud-5187e8) points to a 9-entry buffer (`0x516D08`: `Move`, `Stop`, `Attack`, `Patrol`, `Hold`, `Load`, `Unload All`, `Burrow`, `Unburrow`) refreshed via [Current Button Set](ref:eud-68c14c) and [Selection Status Refresh Flag](ref:eud-59723c).

### ② Bunker firing from the hidden list and the off-screen Bunker overlay anchor
→ Concept card: [Current order](../../concepts/current-order.md)

Boarded Marines, Firebats and Ghosts sit in the hidden list. Each frame, `syncSubterraneanPassenger()` keeps them armed.
- Setting `InBuilding` (`0x20`) in [Status Flags](ref:cunit-dc) grants the `+64`-pixel bunker range bonus, and [Main Order ID](ref:cunit-4d) is set to Order 5 ([Guard (Bunker)](ref:dat-orders-5)).
- Setting [Flingy Movement Type](ref:cunit-27) to `1`, [Flingy Top Speed](ref:cunit-34) to `0x10000`, [Flingy Acceleration](ref:cunit-48) to `0x7FFF` and [Flingy Turn Radius](ref:cunit-22) to `127` snaps each hidden passenger onto the Lurker's live coordinates even while relocating above ground.
- Bunker muzzle flashes and Firebat flame plumes read directional offsets from [Connected Unit](ref:cunit-80). Because burrowed Lurker frame numbers exceed the Lurker's own offset table, [Connected Unit](ref:cunit-80) switches to an off-screen invincible Bunker (`125`) only while [Order Target Unit](ref:cunit-5c) is non-zero — supplying valid 8-direction offsets while drawing effects at the passenger's mound coordinates — and returns to the Lurker when idle.

```eps
// Borrow the off-screen Bunker's 8-way offset table only while targeting; link real Lurker when idle
var tgt = dwread(u + CU_TARGET);
if (tgt != 0) {
    if (dwread(u + CU_CONNECTED) != loAnchor) dwwrite(u + CU_CONNECTED, loAnchor);
} else {
    if (dwread(u + CU_CONNECTED) != carrier) dwwrite(u + CU_CONNECTED, carrier);
}
```

### ③ Keeping Lurker spines firing and speeding up non-building unloads
- **Unblocked Lurker spines**: burrowed Lurkers fire ground weapon `109`. Guard's (`3`) scan timer ([Main Order Timer](ref:cunit-54)) is separate from [Ground Weapon Cooldown](ref:cunit-55). `gateCarrierUnload()` leaves [Main Order Timer](ref:cunit-54) untouched during Guard so the Lurker acquires targets and fires spines freely, holding it `>= 2` only during Order 11 ([Attack In Range](ref:dat-orders-11)) to reserve 1 tick for link restore if unload begins mid-combat.
- **Fast sequential unloading**: because a Lurker is not a building, each Order 111 ([Unload Unit (Transport)](ref:dat-orders-111)) step drops **one** passenger onto an open tile and sets the carrier's [Main Order Timer](ref:cunit-54) to `15`. Zeroing [Main Order Timer](ref:cunit-54) and [Order Queue Timer](ref:cunit-85) every tick of Order `111` skips the 15-frame wait so all 4 troops exit back-to-back onto the mound. `disarmPassenger()` clears `0x20` and re-links the Lurker before exit, and `restorePassengerMovement()` restores vanilla walking stats once outside.

```eps
function gateCarrierUnload(carrier, anyArmed) {
    if (isAlive(carrier) == 0) return 0;
    var ord = bread(carrier + CU_ORDER);
    if (ord == ORD_UNLOAD_ALL) {             // non-building unload: clear 15-tick delay each frame
        bwrite(carrier + CU_ORDER_TIMER, 0);
        bwrite(carrier + CU_SUB_TIMER, 0);
        return 2;
    }
    if (ord == ORD_ATTACK_FIXED && anyArmed != 0 && bread(carrier + CU_ORDER_TIMER) < 2) {
        bwrite(carrier + CU_ORDER_TIMER, 2); // reserve 1 tick for mid-combat link restore
        return 1;
    }
    return 0;
}
```

## Caveats
- **Capacity, status panel and command-card rows apply to all Lurkers (`103`).** In `[H]`, the left Lurker shares the same modified tables and serves as an unloaded control. On restore, `restoreDefaults()` writes back the display callback before the check callback.
- **Always disarm and re-link passengers before unloading or low carrier HP.** If a passenger exits or the Lurker dies while linked to `loAnchor`, it can eject toward the off-screen Bunker; `syncSubterraneanPassenger()` disarms immediately on Order `111` or when [HP](ref:cunit-08) drops to `10` (`2560`) or below.
- **Keep one invincible Bunker off-screen as the overlay anchor.** Removing that Bunker breaks directional muzzle and flame offset lookups for riding infantry.
- **Run table edits and passenger tracking in synced code.** The demo relays local [Virtual Key Array](ref:eud-596a18) `[H]`/`[J]`/`[K]`/`[L]`/`[O]` presses via alliance packets so every multiplayer client runs on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
