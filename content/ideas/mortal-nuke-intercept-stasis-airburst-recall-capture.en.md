# Nuclear Missiles You Can Shoot Down, Freeze and Steal

> Clearing one invincibility trait bit before a Nuclear Missile is trained makes it a 100-HP air target for weapons and spells. Air defense shoots down incoming warheads, Stasis freezes them mid-drop, Recall snatches your own rising nuke for cloning and shielding, and Mind Control steals enemy warheads mid-descent.

![Demo video](result/video.mp4)

## What the video shows
The showcase runs through four acts in order, and `[H]`, `[J]`, `[K]` and `[L]` replay each act individually. The bottom HUD reports the live intercept, freeze, capture and hijack state for each act.

- **`[H]` Act 1 — Air-defense intercept (`Patriot`)**: An enemy Ghost paints the center of a friendly base. Six Missile Turrets, four Goliaths and six Marines fire together and destroy the descending enemy Nuclear Missile before detonation, leaving the Command Center and defenders intact.
- **`[J]` Act 2 — Stasis freeze (`Stasis`)**: An Arbiter casts Stasis Field on a descending enemy Nuclear Missile and freezes it in mid-air. The auto-showcase holds the frozen scene for 44 ticks before advancing; when allowed to thaw naturally, detonation triggers at the frozen altitude short of the ground target after a brief delay.
- **`[K]` Act 3 — Recall capture, clones and shield (`Recall+Clone`)**: An Arbiter casts Recall on a friendly (P1) Nuclear Missile rising straight out of its own Silo. Recall breaks the launch order and leaves the live warhead idle, allowing a High Templar to clone two blue Hallucination warheads and a Science Vessel to shield the original with Defensive Matrix.
- **`[L]` Act 4 — Mind Control hijack (`Mind Control`)**: A Dark Archon casts Mind Control on a descending enemy (P2) Nuclear Missile above a friendly squad. Ownership flips to P1 and the launch order ends, sparing the troops beneath.

## Concepts
```
 ① Units.dat - Advanced Flags (Nuclear Missile 14, top byte 0x6640BB)
      clear the Invincible trait bit 0x20000000 (0x38 → 0x18) before training any nuke
        │
        ▼ silo trains & launches
 ② Live Nuclear Missile ── runtime Status Flags Invincible (0x04000000) off · 100-HP air target
        │
        ├─ Act 1 Patriot      ── 6 Turrets + 4 Goliaths + 6 Marines shoot it down in descent (state 5)
        ├─ Act 2 Stasis       ── sets Stasis Timer → frozen mid-air · delayed airburst after thaw
        ├─ Act 3 Recall       ── snatches your own rising nuke → launch order (125) ends · 2 clones + shield
        └─ Act 4 Mind Control ── flips descending enemy nuke to P1 → launch order (125) ends
```

### ① One byte — clear the missile's invincibility trait before creation
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

A stock [Nuclear Missile](ref:dat-units-14) (unit `14`) has `0x38` in the top byte (`0x6640BB`) of [Units.dat - Advanced Flags](ref:eud-664080), which carries the Invincible trait bit (`0x20000000`). Clearing that single bit to `0x18` before a Silo trains a warhead spawns every missile with runtime invincibility (`0x04000000`) off in [Status Flags](ref:cunit-dc), leaving a normal 100-[HP](ref:cunit-08) air target.
- Making warheads mortal is a single one-byte startup write. The stage separately manages Silo arming ([Idle (Nuclear Silo)](ref:dat-orders-124), [Silo - Ready](ref:cunit-d4)), compressed off-screen orbit wait, spell timing and tech unlocks.

```eps
const NUKE_TRAIT_TOP   = 0x6640BB; // Top byte of Units.dat - Advanced Flags [14]
const MORTAL_MASK_BYTE = 0xDF;     // 0x38 -> 0x18 (clear Invincible bit 0x20)

function enableMortalNuke() {
    if (patched == 0) savedTopByte = bread(NUKE_TRAIT_TOP);
    bwrite(NUKE_TRAIT_TOP, savedTopByte & MORTAL_MASK_BYTE);
    patched = 1;
}
```

### ② Anti-air intercept and Stasis freeze — intervening during descent
→ Concept card: [Status timers and disable checks](../../concepts/status-timers.md)

When a Ghost runs [Attack Ground (Nuke)](ref:dat-orders-128) → [Nuke Track (Ghost)](ref:dat-orders-129), the missile enters [Attack (Nuke)](ref:dat-orders-125), climbs and orbits off-screen, then drops in [Main Order State](ref:cunit-4e) `5`.
- **Act 1 air-defense intercept**: Without invincibility, the descending warhead registers as a valid air target. Combined fire from six Missile Turrets, four Goliaths and six Marines burns through its 100 HP before it can enter detonation state `6`.
- **Act 2 Stasis freeze**: Casting [Use Ability (Stasis Field)](ref:dat-orders-147) on the descending warhead sets [Stasis Timer](ref:cunit-119) and freezes it mid-air. The auto-showcase holds the freeze for 44 ticks before moving on; when left to thaw naturally, detonation fires at the frozen altitude after a short delay (15 ticks elapsed, 16 inclusive from the first thawed tick).

### ③ Recall capture and Mind Control — ending the launch order
→ Concept card: [Current order](../../concepts/current-order.md)

Removing invincibility still respects every spell's own owner and targeting rules.
- **Act 3 Recall capture**: Because [Use Ability (Recall)](ref:dat-orders-137) pulls only allied units, the Arbiter casts it on P1's own warhead rising above the Silo. Recall breaks [Attack (Nuke)](ref:dat-orders-125) and leaves the missile on idle order `188` ([Fatal](ref:dat-orders-188)). As a live air unit, it accepts [Use Ability (Hallucination)](ref:dat-orders-148) for two blue clone warheads and [Use Ability (Defensive Matrix)](ref:dat-orders-141) on the original ([Matrix Damage Absorption](ref:cunit-112)).
- **Act 4 Mind Control hijack**: Because [Use Ability (Mind Control)](ref:dat-orders-182) targets enemy units, P1's Dark Archon casts it on the descending P2 warhead. [Player ID](ref:cunit-4c) flips to `P1` and the launch order (`125`) ends, dropping the missile to order `188` ([Fatal](ref:dat-orders-188)).

```eps
// Act 4 readout: track ownership flip (P1) and launch order end (125 -> 188) separately
var nOwn = bread(activeNuke + 0x4C); // Player ID (0 = P1)
var nOrd = bread(activeNuke + 0x4D); // Main Order ID (125 -> 188)
if (mcHijacked == 0 && nOwn == 0) {
    mcHijacked = 1;
    mcHijackY  = wread(activeNuke + 0x2A);
}
```

## Caveats
- **Clear the bit before the Silo trains the warhead.** [Units.dat - Advanced Flags](ref:eud-664080) is copied into [Status Flags](ref:cunit-dc) at unit creation, so warheads already sitting inside a Silo stay invincible unless patched beforehand.
- **Every spell keeps its own targeting restrictions.** Recall grabs friendly warheads, Mind Control targets enemy warheads, and every cast still requires tech, energy and range.
- **The two Hallucination clones are not live warheads.** In Act 3 the High Templar's two copies are illusions ([Status Flags](ref:cunit-dc) `0x40000000`), and only the original missile receives Defensive Matrix.
- **Clear linked pointers before forcibly removing an active nuke or Ghost.** Zero [Connected Unit](ref:cunit-80) first when clearing a climbing or tracking launch so the Silo and Ghost do not desynchronize ([Order Signal](ref:cunit-4f) bit `2` is used only by the stage to shorten off-screen orbit wait).
- **Keep both the trait write and scene triggers synced in multiplayer.** Write the trait byte on the same frame for every player; the demo routes `[H]`, `[J]`, `[K]` and `[L]` through a synced game command queue. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
