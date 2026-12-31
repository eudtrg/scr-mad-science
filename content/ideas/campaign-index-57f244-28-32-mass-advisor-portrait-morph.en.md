# Swapping Base Advisor Portraits via Campaign Index

> Raising the campaign index to 28 and 32 redirects Protoss and Zerg building advisor portraits to the Fenix and Daggoth slots. Without editing the on-stage buildings' own portrait entries, changing those two proxy slots swaps them to Kerrigan and a Marine too.

![Demo video](result/video.mp4)

## What the video shows
A snowfield arena lines up nine representative buildings across all three races: four Protoss on the left (Nexus, Photon Cannon, Forge, Pylon), three Zerg in the center (Hatchery, Evolution Chamber, Sunken Colony), and two Terran control buildings on the right (Command Center, Engineering Bay). The bottom HUD shows the active campaign index and race portrait mapping.

- `[H]` **Stock (Index 0)**: Protoss buildings show Aldaris (`60`), Zerg buildings show the Overmind (`38`), and Terran buildings show the Adjutant (`17`).
- `[J]` **Index 28**: clicking the four Protoss buildings now displays Fenix (`51`). Because 28 is still below the Zerg threshold (`32`), Zerg buildings keep the Overmind (`38`).
- `[K]` **Index 32**: Protoss buildings display Fenix (`51`) and the three Zerg buildings switch to Daggoth (`35`). Both Terran buildings stay on the Adjutant (`17`).
- `[U]` **Proxy Morph**: keeps index `32` and edits only two off-map hero portrait slots (`78` → Infested Kerrigan `36`, `152` → Marine `0`). None of the nine on-stage buildings' own portrait entries are edited, yet Protoss buildings show Kerrigan and Zerg buildings show a Marine.
- `[L]` **Reset**: restores the stock campaign index, both proxy portrait slots and upgrade levels.

## Concepts
```
 Portrait lookup reads Units.dat - Portrait for the selected structure
   ├─ 60 (Aldaris · 24 stock Protoss building types)
   │    Campaign Index >= 28 ──▶ reads units.dat[Portrait][78]  (stock 51 Fenix)
   ├─ 38 (Overmind · 23 stock Zerg building types)
   │    Campaign Index >= 32 ──▶ reads units.dat[Portrait][152] (stock 35 Daggoth)
   └─ 17 (Terran Adjutant) ────▶ no redirect, returns 17 directly
```

### ① Campaign index redirect — advisor lookups split at 28 and 32
→ Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)

The portrait lookup helper reads the unit's [Units.dat - Portrait](ref:eud-662f88) value, then checks [Campaign Index](ref:game-154) whenever the base portrait is the Protoss advisor (`60`) or Zerg advisor (`38`) and redirects to another unit's portrait entry.
- Across stock unit data, 24 Protoss building types share portrait `60` and 23 Zerg building types share portrait `38` (47 building types in total).
- At index `28` or higher, portrait `60` redirects to [Fenix (Dragoon)](ref:dat-units-78)'s portrait slot (stock `51`); at index `32` or higher, portrait `38` redirects to [Zerg Cerebrate Daggoth](ref:dat-units-152)'s portrait slot (stock `35`).
- Terran's Adjutant portrait (`17`) has no redirect branch and stays unchanged at every index.

```eps
const CAMPAIGN_INDEX     = 0x57F244; // Campaign Index (2B)
const UNIT_PORTRAIT_BASE = 0x662F88; // Units.dat - Portrait (2B per unit)
const UID_FENIX_PROXY    = 78;       // stock 51 (Fenix)
const UID_DAGGOTH_PROXY  = 152;      // stock 35 (Daggoth)

function setThreshold32Mode() {
    saveStock();
    wwrite(UNIT_PORTRAIT_BASE + UID_FENIX_PROXY * 2, savedFenixPortrait);
    wwrite(UNIT_PORTRAIT_BASE + UID_DAGGOTH_PROXY * 2, savedDaggothPortrait);
    wwrite(CAMPAIGN_INDEX, 32);
}

function setRemoteProxyMode(protossProxyPortrait, zergProxyPortrait) {
    saveStock();
    wwrite(UNIT_PORTRAIT_BASE + UID_FENIX_PROXY * 2, protossProxyPortrait); // e.g. 36 Kerrigan
    wwrite(UNIT_PORTRAIT_BASE + UID_DAGGOTH_PROXY * 2, zergProxyPortrait);  // e.g. 0 Marine
    wwrite(CAMPAIGN_INDEX, 32);
}
```

### ② Remote proxy remapping — the engine re-reads both slots live
Instead of hardcoding portrait IDs `51` and `35`, the redirect re-reads slots `78` and `152` from [Units.dat - Portrait](ref:eud-662f88) on each lookup.
- With the campaign index at `32` or higher, editing just those two WORDs swaps the portrait of all 24 Protoss and 23 Zerg advisor-portrait building types without touching the portrait entries of the nine buildings standing on stage.
- Note that slot `152` ([Zerg Cerebrate Daggoth](ref:dat-units-152)) itself carries the Building bit in [Units.dat - Advanced Flags](ref:eud-664080), so Proxy Morph leaves all foreground buildings untouched while editing those two proxy entries.

## Caveats
- **Only types whose stock portrait is 60 or 38 redirect.** Special structures with unique portraits such as Overmind (`150`, `151`), Daggoth (`152`) and Stasis Cell (`168`) bypass the redirect.
- **Updates appear on the next portrait lookup.** Switching modes while a building stays selected refreshes once you reselect via [Current Player Selection](ref:eud-6284b8) or trigger a new portrait event such as an upgrade finishing.
- **Both the campaign index and portrait table are global.** Restore the saved campaign index and both proxy slots when leaving the mode.
- **Demo hotkeys stay synced through command packets.** `[H]`, `[J]`, `[K]`, `[U]` and `[L]` read local keys from [Virtual Key Array](ref:eud-596a18) and relay them via unused [Player Alliances](ref:game-e544) bits.
