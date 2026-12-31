# Changing Transmission Portraits via Ghost Mineral Cost

> Editing only the Terran Ghost's 2-byte mineral cost changes both its Barracks cost and tooltip while making the Any-Unit TalkingPortrait trigger read that exact number out of bounds as a portrait ID—switching the face among Overlord, Overmind, Aldaris, Corsair and Marine.

![Demo video](result/video.mp4)

## What the video shows
A Twilight stage holds a relay Marine and a Barracks with Ghost training unlocked by an Academy and a Science Facility with an attached Covert Ops. The bottom HUD shows the live Ghost mineral cost, the active Any-Unit portrait name, and the untouched-portrait indicator.

- `[J]` **Cycle Ghost cost**: writes only the 2-byte [Terran Ghost](ref:dat-units-1) mineral cost (`0x66388A`) through `25 → 38 → 60 → 100 → 0`. Both the Barracks Train Ghost tooltip and the actual minerals spent on training follow that exact value (queuing one Ghost at each preset spends 223 minerals total).
- `[K]` **Send transmission**: runs the exact same `TalkingPortrait(229, 2200)` trigger alongside a preset-matched `PlayWAV` voice line and minimap ping. Depending solely on the Ghost's mineral cost, the talking face switches among `25` Overlord, `38` Overmind, `60` Aldaris, `100` Corsair and `0` Marine.
- `[L]` **Reset & Restore**: restores the Ghost mineral cost to stock `25` and resets resources and the stage.

## Concepts
```
 Internal engine array layout (adjacent in memory even though EUD logical bases differ by 0x900)
   [ Units.dat - Portrait (228 × 2B: indices 0..227) ][ Units.dat - Mineral Cost (228 × 2B) ]
                                                       ├─ [0] Marine cost (index 228)
                                                       └─ [1] Ghost cost  (index 229) ◀── read here!
                                                                     ▲
 ① Trigger calls TalkingPortrait(229, 2200) ("Any Unit" = 229)       │
    No upper-bound (< 228) check ──▶ reads portrait[229] ────────────┘
 ② Ghost mineral cost WORD (0x66388A) is interpreted directly as a portrait ID
    25 ─▶ Overlord · 38 ─▶ Overmind · 60 ─▶ Aldaris · 100 ─▶ Corsair · 0 ─▶ Marine
```

### ① Out-of-bounds portrait lookup — Any Unit (229) lands on Ghost mineral cost
→ Concept card: [Build queue](../../concepts/build-queue.md)

The trigger action `TalkingPortrait` indexes [Units.dat - Portrait](ref:eud-662f88) by its unit-ID argument without checking `unit_id < 228`. Inside the engine's binary table layout, the 228-entry portrait array sits immediately before the 228-entry [Units.dat - Mineral Cost](ref:eud-663888) array with zero padding.
- Passing `229` (`(any unit)`) steps two entries past index `227` and lands directly on mineral-cost entry `1` — the 2-byte mineral cost of [Terran Ghost](ref:dat-units-1).
- Changing that single WORD updates the Barracks tooltip and actual [Player Minerals](ref:game-00) deduction while making the same `TalkingPortrait(229, 2200)` call display [ZOver\ZOvFid0](ref:dat-portdata-25) (`25`), [ZAdvisor\ZAdFid0](ref:dat-portdata-38) (`38`), [PAdvisor\PAdFid0](ref:dat-portdata-60) (`60`), [PCorsair\PCsFid0](ref:dat-portdata-100) (`100`) and [tmarine\TMaFid0](ref:dat-portdata-0) (`0`).

```eps
const PORTRAIT_TBL = 0x662F88; // Units.dat - Portrait (read-only check)
const MINERAL_TBL  = 0x663888; // Units.dat - Mineral Cost (2B x 228)
const UID_GHOST    = 1;        // 0x66388A: WORD read by TalkingPortrait(229)
const PORTRAIT_MAX = 109;      // valid portrait ID upper bound (0..109)

function setGhostMineralCost(cost) {
    saveOriginal();
    if (cost > PORTRAIT_MAX) return 0;
    wwrite(MINERAL_TBL + UID_GHOST * 2, cost);
    return 1;
}

function fireAnyUnitTalkingPortrait(durationMs) {
    const cp = getcurpl();
    setcurpl(getuserplayerid());
    TalkingPortrait(229, durationMs); // "(any unit)" -> reads Ghost mineral cost
    setcurpl(cp);
}
```

### ② EUD logical spacing and separate voice playback
- **Internal adjacency vs EUD logical gap**: the two tables touch inside the engine's internal memory, whereas their EUD logical addresses (`0x662F88` and `0x663888`) are `0x900` bytes apart. Always write to the Ghost slot of the mineral-cost table (`0x66388A`), not `0x662F88 + 229 * 2`.
- **Separate audio trigger**: `TalkingPortrait(229, durationMs)` sets only the talking portrait and duration; it does not choose audio files automatically. The stage calls `PlayWAV` separately for each preset so the voice matches the displayed face.

## Caveats
- **Clamp the Ghost mineral cost to `0..109`.** Only portrait IDs `0..109` exist; calling `TalkingPortrait(229, ...)` while the cost is `110` or higher reads past the portrait data table.
- **Ghost training cost changes globally at the same time.** [Units.dat - Mineral Cost](ref:eud-663888) is shared across every player's Barracks tooltip and mineral deduction; restore `25` right after triggering the portrait if normal economy matters.
- **The portrait-table sum check is an integrity indicator.** The module never writes to `0x662F88`; the HUD's `Portrait Table: Untouched` status compares the table's running sum against its startup value.
- **Synchronize cost changes across all clients in multiplayer.** Unit mineral cost is synced gameplay state. The demo's `[J]`, `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) locally and relay via unused [Player Alliances](ref:game-e544) bits. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
