# Flipping Spider Mine Detection Between Ground and Hover

> Spider Mines skip targets whose movement-flag byte equals the exact hover value `0xC1`. Swapping that single byte per unit type between ground and hover units lets Ultralisks and Tanks cross a minefield untouched while Vultures, Archons and Probes trigger every mine.

![Demo video](result/video.mp4)

## What the video shows
Two desert lanes split by a black divider each hold 12 Red Spider Mines revealed by two Blue Observers. The top lane marches 2 Tank-Mode Siege Tanks and 2 Ultralisks; the bottom lane marches 2 Vultures, 2 Archons and 2 Probes. The bottom HUD shows live survivors and blast estimates (`blasts`) per lane.

- `[J]` **Stock detection (`Vanilla`)**: with stock values (`0x41` vs `0xC1`), the top heavy-ground squad triggers all 12 mines and dies (`0/4`), while all 6 bottom hover units cross untouched (`6/6`, 0 blasts).
- `[K]` **Flipped detection (`Flipped Polarity`)**: swapping the movement-flag byte across those five unit types reverses the South arena completely—all 4 heavy-ground units cross with zero damage (`4/4`, 12 mines stay buried), while all 6 hover units set off the field and blow up (`0/6`). `[L]` resets the active scene.

## Concepts
```
 Armed Spider Mine scan (Order 20, state 3)
     │
     ▼ ① Earlier filters ── mine not under Web (0x8000) · hostile · non-invincible (0x04000000) · non-air (0x04) · non-building (0x02)
     │
     ▼ ② Exact hover check ── Units.dat - Movement Flags [candidate type] == 0xC1 (193) ?
        ├─ equal (0xC1)     : skipped (mine stays burrowed)
        └─ not equal (0x41) : valid target -> mine pops up and chases
     │
     ▼ ③ Swap 1 byte per type across 5 types (5 bytes total)
        Ultralisk & Tank Mode : 0x41 -> 0xC1 (skipped by mines)
        Vulture, Archon, Probe: 0xC1 -> 0x41 (triggers mines)
```

### ① Exact `0xC1` comparison — matches the whole byte, not one bit
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md) · [Current order](../../concepts/current-order.md)

While an armed [Spider Mine](ref:dat-units-13) scans for targets in [Main Order State](ref:cunit-4e) `3` of [Script (Spider Mine)](ref:dat-orders-20), the engine tests whether the candidate's [Units.dat - Movement Flags](ref:eud-660fc8) byte equals `0xC1` (`193`) exactly rather than testing a single bit.
- In stock data, 9 hover unit types—including [Terran Vulture](ref:dat-units-2), [Protoss Archon](ref:dat-units-68) and [Protoss Probe](ref:dat-units-64)—hold `0xC1`, while 48 ground types—including [Zerg Ultralisk](ref:dat-units-39) and [Terran Siege Tank (Tank Mode)](ref:dat-units-5)—hold `0x41` (`65`).
- Because the scan reads the table live every tick, swapping 1 byte per type flips mine response immediately for units already on the map without altering movement physics.

```eps
const UNITS_DAT_10 = 0x660FC8; // Units.dat - Movement Flags (1B per unit type)
const VAL_GROUND   = 0x41;     // 65: regular ground (triggers mines)
const VAL_HOVER    = 0xC1;     // 193: hover (skipped by mines)

function enableFlippedPolarity() {
    bwrite(UNITS_DAT_10 + 39, VAL_HOVER);  // Ultralisk  (0x41 -> 0xC1)
    bwrite(UNITS_DAT_10 +  5, VAL_HOVER);  // Tank Mode  (0x41 -> 0xC1)
    bwrite(UNITS_DAT_10 +  2, VAL_GROUND); // Vulture    (0xC1 -> 0x41)
    bwrite(UNITS_DAT_10 + 68, VAL_GROUND); // Archon     (0xC1 -> 0x41)
    bwrite(UNITS_DAT_10 + 64, VAL_GROUND); // Probe      (0xC1 -> 0x41)
}
```

### ② Prior filters and what hover immunity actually covers
Before reaching the `0xC1` check, the mine skips scanning if it sits under Disruption Web (`0x8000` in [Status Flags](ref:cunit-dc)), and filters out non-hostile, invincible (`0x04000000`), airborne (`0x04`) and grounded-building (`0x02`) units.
- The demo flips five types—5 bytes total—leaving other ground types such as [Terran Siege Tank (Siege Mode)](ref:dat-units-30) (`30`) at stock `0x41`.
- Because this check applies only to initial detection while [Main Order ID](ref:cunit-4d) waits underground, `0xC1` does not grant immunity to splash damage if a nearby unit triggers a mine.

```eps
function restoreVanilla() {
    bwrite(UNITS_DAT_10 + 39, origUltra);
    bwrite(UNITS_DAT_10 +  5, origTank);
    bwrite(UNITS_DAT_10 +  2, origVulture);
    bwrite(UNITS_DAT_10 + 68, origArchon);
    bwrite(UNITS_DAT_10 + 64, origProbe);
}
```

## Caveats
- **Flipping all five demo types writes 5 bytes (1 byte per type).** Each unit type owns one byte in the movement-flags table, so reversing five types updates five entries.
- **Siege Mode (`30`) uses a separate row from Tank Mode (`5`).** Patching only Tank Mode leaves Siege Mode at `0x41`, so transforming into Siege Mode makes the tank trigger mines again.
- **Skipping detection does not block nearby splash.** A unit with `0xC1` still takes full splash damage if another unit pops a mine next to it.
- **Arming delay and weapon fire are adjusted for clear comparison.** Even the stock-detection scene trims mine burrow delay ([Ground Weapon Cooldown](ref:cunit-55)) from `60` to `8` and suppresses friendly fire during the march; HUD `blasts` counts state-6 entries or post-popup disappearances as detonation estimates.
- **Global table writes must stay synced in multiplayer.** The demo's `[J]`, `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
