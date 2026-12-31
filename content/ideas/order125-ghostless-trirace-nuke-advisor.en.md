# Tri-Race Nuclear Launch Alerts From a Lone SCV

> On an indoor stage with zero Ghosts or Nuclear Silos, a lone SCV runs only the alert stage of the nuclear launch order before returning to Guard. Switching the 1-byte console race index cycles through Zerg, Terran and Protoss nuke warning voices alongside the official banner.

![Demo video](result/video.mp4)

## What the video shows
An indoor Installation arena with zero Ghosts, Nuclear Silos or Nuclear Missiles arranges three race shrines in an arch: Zerg on the left (red), Terran in the center (blue) and Protoss on the right (yellow). The player commands a lone teal P1 SCV. The bottom HUD shows the `Ghost: 0 Silo: 0` label, active advisor race and completed alert count.

- **Zerg beacon (left)**: walking the SCV onto the Zerg beacon sets the console index to `0` (Zerg) and triggers the alert stage on the SCV. The Zerg nuke warning audio plays alongside the official centered white `Nuclear launch detected.` banner, a scanner pulse and a minimap ping.
- **Terran beacon (center)**: stepping onto the Terran beacon sets the index to `1` (Terran) and triggers the Terran nuke warning path and official banner.
- **Protoss beacon (right)**: stepping onto the Protoss beacon sets the index to `2` (Protoss) and triggers the Protoss warning path and banner. Across all three triggers, no missile drops and the SCV stays unharmed.
- `[L]` **Reset**: restores the console index to Terran (`1`), clears the alert text and scanner, and respawns the SCV at the starting spot.

## Concepts
```
 ① SCV enters a race beacon ── writes 0 (Zerg) / 1 (Terran) / 2 (Protoss) to Console Index (0x57F1E2)
        │
 ② Arm Attack (Nuke) (Order 125) alert stage on the SCV
    Connected Unit = SCV self-pointer (passes non-NULL guard)
    Main Order Timer = 10 (passes <= 45 check) · Order Queue Timer = 0 (runs next tick)
    Main Order State = 1 · Main Order ID = 125
        │
        ▼ Next order tick (stage 1 runs)
 ③ Plays race nuke warning path + prints official string 1047 in Display Text slot 12
    Engine advances Main Order State from 1 ─▶ 2
        │
        ▼ Next frame detects state >= 2
 ④ Immediately restores Guard (Player) (Order 3) and clears Connected Unit = 0 (no missile step)
```

### ① Isolating the alert stage on an SCV — Order 125 state 1 and instant cleanup
→ Concept card: [Current order](../../concepts/current-order.md)

The nuclear launch order [Attack (Nuke)](ref:dat-orders-125) is not restricted to Ghosts and executes normally on a [Terran SCV](ref:dat-units-7).
- While state is below `5`, a `0` [Connected Unit](ref:cunit-80) aborts the order immediately, so temporarily writing the SCV's own pointer (`u`) passes the guard.
- Setting [Main Order Timer](ref:cunit-54) to `10` (`<= 45`), [Order Queue Timer](ref:cunit-85) to `0`, [Main Order State](ref:cunit-4e) to `1` and [Main Order ID](ref:cunit-4d) to `125` lets the next order tick execute stage `1`: it broadcasts the official warning string `1047` ("Nuclear launch detected.") into slot 12 (`0x641598`) of [Display Text](ref:eud-640b60), plays the active race's warning sound, and advances state to `2`.
- On the next frame, `consumeAlertAndRestore()` sees state `>= 2` and immediately restores [Main Order ID](ref:cunit-4d) to [Guard (Player)](ref:dat-orders-3) while zeroing [Main Order State](ref:cunit-4e), [Main Order Timer](ref:cunit-54) and [Connected Unit](ref:cunit-80) so stage `2` never runs missile-link logic.

```eps
const ADDR_ADVISOR_RACE = 0x57F1E2; // Console Index (0=Zerg, 1=Terran, 2=Protoss)
const ORD_GUARD         = 3;
const ORD_NUKE_LAUNCH   = 125;

function fireGhostlessNukeAlert(u, race) {
    if (!isAliveUnit(u) || race > 2) return 0; // block values outside 0/1/2
    bwrite(ADDR_ADVISOR_RACE, race);
    dwwrite(u + 0x80, u);                      // Connected Unit != 0 (pass abort guard)
    bwrite(u + 0x54, 10);                      // Main Order Timer <= 45
    bwrite(u + 0x85, 0);                       // Order Queue Timer = 0
    bwrite(u + 0x4E, 1);                       // state 1: broadcast alert
    bwrite(u + 0x4D, ORD_NUKE_LAUNCH);
    return 1;
}

function consumeAlertAndRestore(u) {
    if (bread(u + 0x4D) == ORD_NUKE_LAUNCH && bread(u + 0x4E) >= 2) {
        bwrite(u + 0x4D, ORD_GUARD);           // restore immediately on state 2
        bwrite(u + 0x4E, 0);
        bwrite(u + 0x54, 0);
        dwwrite(u + 0x80, 0);
        return 1;
    }
    return 0;
}
```

### ② One-byte console race index — cycling Zerg, Terran and Protoss alert voices
Stage `1` passes [Console Index](ref:game-f2) (`0x57F1E2`, 1 byte) to choose the alert sound. Switching that byte among `0` (Zerg), `1` (Terran) and `2` (Protoss) before firing Order `125` state `1` triggers all three stock race warning voice paths from a single SCV.

## Caveats
- **Always restore before state 2 can run again.** Even with a positive timer (`10`), state `2` can proceed into missile-linking depending on position checks; never rely on the timer alone—clear the order and [Connected Unit](ref:cunit-80) as soon as state reaches `2`.
- **Write strictly `0`, `1` or `2` to `0x57F1E2`.** Values of `3` or higher can crash clients using announcer packs out of bounds, so always guard writes with `race <= 2`.
- **Leave Display Text slot 12 (`0x641598`) free.** The official centered nuclear alert banner prints in slot 12, so keep HUD text on normal chat lines (lines 9–10) and avoid `eprintf`.
- **Run order injection in synced code for multiplayer.** [Attack (Nuke)](ref:dat-orders-125) is synced unit state while [Console Index](ref:game-f2) selects local alert audio. The demo's `[L]` reset reads [Virtual Key Array](ref:eud-596a18) locally and relays via unused [Player Alliances](ref:game-e544) bits. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
