# Locking Down an Arbiter Unveils a Hidden Army

> Extends an Arbiter's air weapon range to 4,096 pixels so its cloaking field hides its entire force across a 64×64 map. Locking down the distant Arbiter cuts the field and exposes 48 enemies over roughly 1.5–1.6 seconds, and Restoration hides both survivors and reinforcements again.

![Demo video](result/video.mp4)

## What the video shows
On the right of the snowfield sits a blue defense line without detectors (6 Siege Tanks, 6 Goliaths, 10 Marines, plus 12 reserve Siege Tanks digging in later), while a red Protoss force of 48 (Zealots, Dragoons and Archons) marches in from center-left. Far off to the left stand a red Arbiter, a red Medic and a blue Ghost. The bottom HUD prints the Arbiter's field state, visible red count (`seen of alive`) and hotkeys (`[J]`, `[K]`, `[L]`).

- **Normal field → map-wide cloak**: at first the stock cloaking radius leaves all 48 attackers in plain sight as they march. Once the wide field switches on, the entire force vanishes from the snowfield and the blue line stops firing.
- `[J]` **Lockdown**: the blue Ghost locks down the distant Arbiter. With the cloaking supply cut, all 48 enemies right in front of the line emerge over roughly 1.5–1.6 seconds and battle breaks out.
- `[K]` **Restoration**: the red Medic cleanses the Arbiter, so the survivors and 24 northern reinforcements vanish again and advance. Casting `[J]` a second time reveals the reinforced army all over again.
- `[L]` **Restart**: resets the entire battle back to the opening formation.

## Concepts
```
 Arbiter air weapon ── linked to weapon 125 (targets 0 · max range 4,096 px)
        │
        ▼ per-frame cloaking field update (secondary order 131)
 ① Map-wide cloak  ── hides every cloakable unit of the same player on a 64×64 map
        │
        ▼ Ghost Lockdown hits (Lockdown Timer > 0)
 ② Field cut       ── immobilized Arbiter stops supplying cloak · 48 enemies appear over ~1.5–1.6 s
        │
        ▼ Medic Restoration (Lockdown Timer = 0)
 ③ Re-cloak        ── field resumes and hides both survivors and reinforcements
```

### ① Stretching the cloaking radius through the air weapon range
→ Concept card: [Shared vision, fog and detection](../../concepts/vision-fog.md)

A [Protoss Arbiter](ref:dat-units-71) uses its air weapon's maximum range as its cloaking radius. Both weapon slots normally point to weapon 77, the [Phase Disruptor Cannon (Normal)](ref:dat-weapons-77). Extending its range to 4,096 pixels would let the Arbiter fire at ground and air targets across the map. Instead, the demo assigns weapon 125 ([Unknown125](ref:dat-weapons-125)) to the air slot alone and clears its target flags. No stock unit uses weapon 125, and the ground attack keeps its normal range.
- Weapon 125 carries stock target flags, damage and range, so [Weapons.dat - Target Flags](ref:eud-657998) is set to `0` first to keep the Arbiter from firing across the map.
- [Weapons.dat - Maximum Range](ref:eud-657470) is set to `4096` (covering a 64×64 map), and the Arbiter's [Units.dat - Air Weapon](ref:eud-6616e0) byte is pointed to `125`.
- The core patch writes 7 bytes total (2B target flags, 4B range, 1B air weapon) once at startup. On a 128×128 map, raise the range to `6144`.

```eps
const ARBITER = 71;
const SPARE   = 125;                        // weapon slot unused by stock units
const AIR_WEAPON = 0x6616E0 + ARBITER;      // Units.dat - Air Weapon (1B)
const TARGETS    = 0x657998 + SPARE * 2;    // Weapons.dat - Target Flags (2B)
const RANGE      = 0x657470 + SPARE * 4;    // Weapons.dat - Maximum Range (4B)
const PHASE_DISRUPTOR = 77;
const WHOLE_MAP = 4096;

function enable() {
    wwrite(TARGETS, 0);                     // disable air attacks
    dwwrite(RANGE, WHOLE_MAP);              // 4,096 px cloaking field radius
    bwrite(AIR_WEAPON, SPARE);              // assign to Arbiter air weapon
}
```

### ② Opening and closing the field with Lockdown and Restoration
→ Concept card: [Status timers and disable checks](../../concepts/status-timers.md)

An Arbiter refreshes nearby cloaking through secondary order [Cloak Nearby Units (Freezes the casting unit)](ref:dat-orders-131).
- When a Ghost lands [Use Ability  (Lockdown)](ref:dat-orders-115) and raises the Arbiter's [Lockdown Timer](ref:cunit-117), the Arbiter freezes and stops refreshing its field.
- Without the field, the cloaked bits (`0x300`) in each unit's [Status Flags](ref:cunit-dc) expire and all 48 enemies in front of the defense line come into view over roughly 1.5–1.6 seconds.
- When the Medic casts [Use Ability (Restoration)](ref:dat-orders-180), the timer clears and the Arbiter's cloaking field resumes, hiding survivors and incoming reinforcements alike.
- In the stage, the Arbiter receives [Hold Position (Normal)](ref:dat-orders-107) four frames after spawning so it holds station with its field active, and the HUD counts visible attackers from [Status Flags](ref:cunit-dc) and [Visibility Status](ref:cunit-e4).

## Caveats
- **Only cloakable units of the same owner are hidden.** The field checks [Player ID](ref:cunit-4c) equality. Allied players' units, buildings, hallucinations and other Arbiters stay outside the field, and enemy detectors still spot cloaked units.
- **Global weapon and unit tables affect every Arbiter on the map.** If two Arbiters of the same player are alive, both must be locked down or destroyed to turn off the field. Restore `AIR_WEAPON` to `77` to return to stock behavior.
- **The Arbiter loses its air attack.** Zeroing weapon 125's target flags stops the Arbiter from attacking air targets while leaving its ground weapon intact.
- **The demo hotkeys read local keys.** `[J]`, `[K]` and `[L]` poll [Virtual Key Array](ref:eud-596a18) for single-player testing. In multiplayer, run the 7-byte patch and spell triggers on the same frame for every player. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
