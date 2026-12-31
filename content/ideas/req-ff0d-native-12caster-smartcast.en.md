# Smart Cast That Fires One Selected Caster at a Time

> Inserts an empty-link requirement check into spell requirement lists and switches spell buttons to allow any ready caster in the selection. Rapid clicks with 12 casters selected peel off one unit per type near the cursor and pass the baton right away.

![Demo video](result/video.mp4)

## What the video shows
On a snow arena, rapid spell casts compare stock group casting against smart cast. The first HUD line tracks cast counts, marching units, shields, plagues and stasis hits.

- `[H]` **Nearest Storm**: in solo mode, 12 stock High Templars on the left face 12 smart-cast Templars on the right. The highest-energy unit starts on the far right, yet each click peels off a caster near the cursor while the rest keep marching.
- `[J]` **3-type, 12-unit mixed squad**: 4 High Templars, 4 Science Vessels and 4 Battlecruisers share mixed card `244` to cast Defensive Matrix, Psionic Storm, Irradiate and Yamato Gun in turn. Two friendly Dragoons outside the drag box take the shields.
- `[K]` **2-type, 12-unit mixed squad**: 6 Defilers and 6 Arbiters share one selection and alternate Plague and Stasis Field one caster at a time.
- `[L]` **Reset**: restores all modified requirement words, button condition pointers and mixed card `244` back to stock and rebuilds the arena.

## Concepts
```
 Selected squad (up to 12) ── filter owned units and pick one candidate per caster type (7 types)
     │
     ├─ ① Cursor sync ── lowest Manhattan distance to synced 16 px grid center (energy breaks ties)
     │
     ▼
 ② Per-unit lock ── link field 0 for the winner · off-screen anchor pointer for every other caster of that type
     │
     ▼
 ③ Requirement + button check ── 0xFF0D in 13 spell req lists + button enabled if any selected unit passes
     │
     ▼
 ④ Baton handoff ── registered spell order start or 25+ energy drop in 1 tick → 6-tick cooldown out of pool
```

### ① Requirement lists and button conditions — open casting for just one unit in the group
→ Concept card: [Requirement table](../../concepts/unit-reqs.md) · [Command card](../../concepts/button-set.md)

[Tech Use Req Data](ref:eud-514a48) contains the stock opcode `0xFF0D`, which checks that a unit's link field ([Resource - Resource Count](ref:cunit-d0)) is empty. The setup writes three `0xFF0D` words into each of 13 spell requirement records (Storm, Hallucination, Yamato, Irradiate, EMP, Defensive Matrix, Plague, Dark Swarm, Parasite, Broodling, Stasis, Recall, Disruption Web) and swaps the unit ID on 6 hero-first records (45 words total).
- Stock spell buttons use a condition function that checks only the lead unit in the selection. All 13 button entries in [s_button Offset](ref:eud-5187e8) are switched to the stock condition function that enables the button whenever any selected unit passes.
- For the mixed-squad scenes (`[J]` and `[K]`), the trailing slots of mixed card `244` borrow 4 or 2 spell button records from those casters, and each caster's [Button Set](ref:cunit-94) is set to `244`.

```eps
// Write 0xFF0D into 13 spell requirement records and switch button checks to any-unit
for (var i = 0; i < SPELLS; i++) {
    var at = SP_AT[i];
    if (HERO_FIRST[i] != 0) {
        wwrite(at + 2, SP_UID[i]);
        at += 4;
    }
    for (var k = 0; k < 3; k++) wwrite(at + k * 2, 0xFF0D);
}
setButtons(ASK_ANY);
```

### ② Per-unit locking and owner filtering — briefly swap to Probe to write the link
→ Concept card: [Temporary unit type swap](../../concepts/type-swap.md)

Each tick, the loop scans each player's 12-slot selection starting from [Player 1 Selection Group](ref:eud-6284e8) and accepts only alive ([HP](ref:cunit-08), [Sprite](ref:cunit-0c), [Main Order ID](ref:cunit-4d)) casters whose [Player ID](ref:cunit-4c) matches that player. An enemy clicking your casters cannot unlock them.
- For each caster type, only the selected winner gets `0` in its link field; every other caster of that type receives the pointer to an off-screen invulnerable Supply Depot anchor.
- Standard casters do not use the worker link directly, so `setLock` briefly swaps [Unit Type](ref:cunit-64) to Probe (`64`) for the write and restores the original type right away. Ghosts use the same field for nuclear missile links and are excluded from the 7 supported caster types.
- Whenever the winner changes, writing `0xFFFF` to [Current Button Set](ref:eud-68c14c) forces a local command-card refresh.

```eps
// Lock/unlock link field: swap to Probe (64) only for the write, then restore type
function setLock(u, idx, on) {
    const mark = 256 + bread(u + 0xA5);
    var link = 0;
    if (on != 0) { if (locked[idx] == mark) return; link = anchor; locked[idx] = mark; }
    else { if (locked[idx] != mark) return; locked[idx] = 0; }
    const uid = wread(u + 0x64);
    wwrite(u + 0x64, 64);
    dwwrite(u + 0xD0, link);
    wwrite(u + 0x64, uid);
}
```

### ③ Cursor sync and 6-tick baton handoff — closest candidate fires first
→ Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)

`sync.eps` adds the local screen position ([Screen Coordinate X](ref:eud-628448), [Screen Coordinate Y](ref:eud-628470)) and mouse offset ([Mouse Coordinate X](ref:eud-6cddc4), [Mouse Coordinate Y](ref:eud-6cddc8)), quantizes to 16-pixel cells, and sends the coordinates across all clients via command packet `0x0E` in unused slots of [Player Alliances](ref:game-e544).
- Each caster type picks the candidate with the smallest Manhattan distance from [Position X](ref:cunit-28) and [Position Y](ref:cunit-2a) to the received cell center (`* 16 + 8`). Before the first cursor packet arrives, or on a distance tie, higher [Energy](ref:cunit-a2) wins.
- Eligibility checks minimum energy for that type and requires [Lockdown Timer](ref:cunit-117), [Stasis Timer](ref:cunit-119) and [Maelstrom Timer](ref:cunit-124) to be `0`.
- Entering any of the 13 registered spell orders ([Use Ability (Psionic Storm)](ref:dat-orders-142), [Use Ability (Defensive Matrix)](ref:dat-orders-141), [Use Ability (Irradiate)](ref:dat-orders-143), [Use Ability (Yamato Gun)](ref:dat-orders-113), [Use Ability (Plague)](ref:dat-orders-144), [Use Ability (Stasis Field)](ref:dat-orders-147), etc.) or losing 25+ energy in one tick removes that unit from selection for 6 ticks so the baton moves on immediately. Marching status ([Ignore (Normal)](ref:dat-orders-6)) and [Uniqueness Identifier](ref:cunit-a5) track movement and slot reuse.

## Caveats
- **Cursor distance uses a 16-pixel grid center.** Network echo latency and 16 px quantization mean two closely spaced casters can swap nearest order relative to the raw click pixel.
- **Minimum energy is checked once per caster type.** Science Vessels enter the pool at 75 energy (Irradiate/EMP), so a selected Vessel with 75–99 energy will still be blocked by the engine's own cost check for 100-energy Defensive Matrix.
- **Keep Ghosts out of the caster table.** Ghosts store their nuclear link in the same `+0xD0` slot, so locking a Ghost breaks nuke targeting.
- **Requirement lists and button sets are global tables.** Six hero-first exceptions and mixed card `244` are altered while active; maps that also field those heroes must account for the edited records and restore them on disable.
- **Only local cursor capture and hotkeys read local memory.** [Virtual Key Array](ref:eud-596a18) and mouse coordinates stay inside `sendLocal()`, while `step()` reads only the echoed alliance rows so every client stays in sync.
