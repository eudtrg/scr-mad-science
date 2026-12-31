# A Reversing Fleet Launched Forward by Ensnare

> Gives Wraiths a negative top speed (-512) so move orders to the right make them slide backward. Ensnare halves top speed with an unsigned shift, flipping the sign into a huge positive speed that rockets 24 Wraiths onto the base until Restoration flips them back.

![Demo video](result/video.mp4)

## What the video shows
Two fleets of 24 blue Wraiths line up top and bottom, both ordered to fly east toward a red base (1 Command Center and 6 Siege Tanks). Two red allied Queens (P3) and later 12 red allied Medics (P3) operate along the top lane, while only the top base (P2) is hostile. The bottom HUD shows how many of each 24-Wraith fleet are ensnared and the active speed state.

- **Reversing under negative top speed**: both fleets face east under an east move order, yet top speed `-512` makes both slide backward to the west. The bottom control fleet slides away untouched and never reaches its target (340 px left by tick 180).
- **Sign-flip charge on Ensnare**: the two Queens cast Ensnare across both 12-ship wings of the top fleet, hitting all 24 Wraiths and flipping their top speed to a massive positive value (`0x7FFFFF00`). Within 6–8 ticks of first impact, all 24 surge over the top base (mean X `1252`) and destroy all 7 enemy units.
- **Re-reversing after Restoration**: twelve red Medics cleanse the slime with Restoration, returning top speed to `-512`; as the stage re-issues an east move order to each cleansed Wraith, all 24 immediately slide backward again.
- `[L]` **Restart**: clears both lanes and restarts from the opening formation.

## Concepts
```
 Flingy.dat Wraith (80) ── Top Speed -512 (0xFFFFFE00) · Acceleration 65535 · Move Control 1
        │
 ① Negative slide ── signed speed math keeps nose east while sliding west (backward)
        │
        ▼ Queen Ensnare lands (Ensnare Timer > 0) → top-speed recalculation
 ② Unsigned halve ── 0xFFFFFE00 >>> 1 = 0x7FFFFF00 (huge positive speed!)
        │            └─ accel 65535 + Move Control 1 (no braking) → arrives in 6–8 ticks
        ▼ Medic Restoration cleanses (Ensnare Timer = 0)
 ③ Back to minus  ── Top Speed restores to -512 → renewed east move order reverses fleet again
```

### ① Negative top speed and movement control 1
→ Concept card: [Flingy](../../concepts/flingy.md)

On the [Terran Wraith](ref:dat-units-8) flight row (`80`), `enable()` writes `-512` (`0xFFFFFE00`, two pixels per frame in reverse) to [Flingy.dat - Top Speed](ref:eud-6c9ef8), maxes [Flingy.dat - Acceleration](ref:eud-6c9c78) at `65535`, and sets [Flingy.dat - Movement Control](ref:eud-6c9858) to `1`.
- Because flight movement compares and applies speed as a signed integer, a Wraith ordered east keeps its nose ([Current Direction 1](ref:cunit-21)) pointed east (`64`) while gliding backward to the west.
- This setup uses movement control `1` so ships snap cleanly onto their destination once the remaining distance is shorter than one step, without braking-distance math.

```eps
const WRAITH_FLIGHT = 80;
const TOP_SPEED    = 0x6C9EF8 + WRAITH_FLIGHT * 4;  // Flingy.dat - Top Speed (4B)
const ACCELERATION = 0x6C9C78 + WRAITH_FLIGHT * 2;  // Flingy.dat - Acceleration (2B)
const MOVE_TYPE    = 0x6C9858 + WRAITH_FLIGHT;      // Flingy.dat - Movement Control (1B)

function enable(backwards) {
    dwwrite(TOP_SPEED, 0 - backwards);              // -512 (0xFFFFFE00)
    wwrite(ACCELERATION, 65535);                    // maximum acceleration
    bwrite(MOVE_TYPE, 1);                           // no-brake movement control 1
}
```

### ② How Ensnare's unsigned right shift flips the sign
→ Concept card: [Status timers and disable checks](../../concepts/status-timers.md)

When a [Zerg Queen](ref:dat-units-45) casts [Use Ability (Ensnare)](ref:dat-orders-146) and sets [Ensnare Timer](ref:cunit-116), the engine recalculates [Flingy Top Speed](ref:cunit-34) and halves it.
- Instead of a sign-preserving arithmetic shift, the engine shifts right by 1 bit as an unsigned 32-bit integer (`>>> 1`).
- Shifting `-512` (`0xFFFFFE00`) right by 1 clears the top sign bit and yields `0x7FFFFF00`, turning slow reverse drift into huge forward speed.
- Combined with acceleration `65535`, all 24 Wraiths cross onto the base in a few ticks and switch to [Attack Move](ref:dat-orders-14) (the stage tunes Wraith ground damage to `40` and Command Center HP to `1,000` so the raid finishes inside 15 seconds).

### ③ Restoration cleanse and re-reversing
When a [Terran Medic](ref:dat-units-34) casts [Use Ability (Restoration)](ref:dat-orders-180) and clears [Ensnare Timer](ref:cunit-116), speed recalculation restores [Flingy Top Speed](ref:cunit-34) back to `-512`.
- Because Wraiths already engaged in combat or halted need a fresh move order to glide backward again, the stage re-issues [Ignore (Normal)](ref:dat-orders-6) toward `x = 1900` for every cleansed ship so all 24 reverse off-base. The stage also zeros [Repulse Unknown](ref:cunit-14c) to keep the tight wings from pushing apart.

## Caveats
- **Call `enable()` before spawning Wraiths; the change applies to every Wraith on the map.** Editing global `Flingy.dat` row `80` affects all [Terran Wraith](ref:dat-units-8) units.
- **The red Queens and Medics in the demo are allied casters (P3), not enemies.** P2 (top base), P3 (Queens and Medics) and P4 (bottom base) share the red color, while only P2 is hostile to P1 so the Wraiths focus strictly on the top base.
- **Re-reversing after Restoration requires a fresh move order.** Cleansing restores the negative top speed value, and issuing a move order puts the fleet back in reverse.
- **Run `enable()` and stage orders on the same frame for every player in multiplayer.** Only `[L]` polls local [Virtual Key Array](ref:eud-596a18) input for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
