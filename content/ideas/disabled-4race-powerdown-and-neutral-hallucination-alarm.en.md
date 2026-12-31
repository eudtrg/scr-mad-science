# Disabled Minerals Showing Hallucination and Advisor Audio

> Setting the single Disabled status bit on completed structures plays each faction's power-down sound on Zerg, Terran and Protoss buildings, while Neutral Minerals and Geysers (race index 4) overshoot both 3-race tables into the Hallucination label and an advisor sound.

![Demo video](result/video.mp4)

## What the video shows
A peaceful Space Platform stage with no hostile units places five full-HP structures: Zerg Hatchery, Terran Barracks and Protoss Gateway for P1 on the top row, and a neutral P12 Mineral Field (1,500) and Vespene Geyser (5,000) below. The bottom HUD shows the Disabled mode and the status and audio branch of each clicked target.

- `[J]` **Disabled ON**: sets only bit `0x400` (Disabled) on all five structures and clicks them in order. Hatchery and Barracks show `Disabled` and Gateway shows `Unpowered`, each playing its own race's power-down sound. Clicking the Mineral Field and Vespene Geyser shows `Hallucination` in the status panel even though their hallucination flag is `0`, and triggers an advisor voice line (labeled `Base Under Attack!` on the HUD).
- `[K]` **Normal**: clears bit `0x400` on all five structures. Clicking them again shows normal status with no disabled sound or advisor audio.
- `[L]` **Reset**: respawns all five structures cleanly in Disabled ON mode.

## Concepts
```
 Click a completed building/resource (selection voice on · no higher-priority state · 0x400 Disabled set)
        │
        ▼ Compute race index from low 3 bits of Units.dat - Group Flags
   ┌────┼───────────────┬───────────────┬───────────────────────────────┐
   ▼ 0 (Zerg)           ▼ 1 (Terran)    ▼ 2 (Protoss)                   ▼ 4 (Neutral: all 3 bits 0)
  Hatchery             Barracks        Gateway                        Mineral Field · Vespene Geyser
  Disabled             Disabled        Unpowered                      Overshoots ─▶ string 832 (Hallucination)
  Zerg power-down      Terran power-dn Protoss power-down             +4 slots   ─▶ advisor sound 117
```

### ① One-bit Disabled flag and four-way race index — Neutral maps to 4
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

A structure's disabled state is stored as bit `0x00000400` in [Status Flags](ref:cunit-dc). Flipping that single bit directly avoids `Set Doodad State`, which can trigger missing disable animations on Zerg buildings and neutral resources.
- When picking a disabled building's status text and selection sound, the engine derives its race index from the low 3 bits of [Units.dat - Group Flags](ref:eud-6637a0): bit `0` yields `0` (Zerg), bit `1` yields `1` (Terran), bit `2` yields `2` (Protoss), and all three clear yields `4` (Neutral).
- Hatchery (`0`), Barracks (`1`) and Gateway (`2`) land inside the 3-race tables, whereas [Mineral Field (Type 1)](ref:dat-units-176) and [Vespene Geyser](ref:dat-units-188) carry the Building flag in [Units.dat - Advanced Flags](ref:eud-664080) while resolving to race index `4`.

```eps
const STATUS_COMPLETED      = 0x00000001;
const STATUS_DISABLED       = 0x00000400;
const UNITS_DAT_GROUP_FLAGS = 0x6637A0;   // Units.dat - Group Flags

function setBuildingDisabled(uPtr) {
    if (isCompletedBuilding(uPtr) == 0) return 0;
    dwwrite(uPtr + 0xDC, dwread(uPtr + 0xDC) | STATUS_DISABLED);
    return 1;
}

function getUnitRaceIndex(uid) {
    var gf = bread(UNITS_DAT_GROUP_FLAGS + uid);
    if ((gf & 1) != 0) return 0;          // Zerg
    if ((gf & 4) != 0) return 2;          // Protoss
    if ((gf & 2) != 0) return 1;          // Terran
    return 4;                             // Neutral (Mineral / Geyser)
}
```

### ② Overshooting the 3-race tables — string 832 (Hallucination) and advisor sound +4
Both the disabled status string and disabled click sound compute `base + raceIndex`. Feeding Neutral's `4` into tables sized for `0, 1, 2` steps past both tables at once.
- **Status text**: adding `4` past the `Disabled` / `Disabled` / `Unpowered` entries selects stock string `832` (`Hallucination`). All five structures keep the real hallucination bit (`0x40000000`) at `0`.
- **Click sound**: adding `4` to the Zerg power-down sound base requests advisor sound `117` ([Zerg\Advisor\ZAdUpd00.WAV](ref:dat-sfxdata-117)). The stage populates `1500` and `5000` in [Resource - Resource Count](ref:cunit-d0), checks full health against [Units.dat - Max HP](ref:eud-662350), and tracks clicks via [Current Player Selection](ref:eud-6284b8).

## Caveats
- **Selection sound requires voice enabled and respects repeat suppression.** Muted unit voices or re-clicking the same structure inside the 10-tick cooldown suppresses playback.
- **Targets must be completed structures with no higher-priority state.** Under-construction buildings or structures busy with research or upgrades take different status and audio branches.
- **Write the status bit directly instead of using `Set Doodad State`.** Setting `0x400` in [Status Flags](ref:cunit-dc) skips animation calls that Zerg and neutral structures lack.
- **Toggle the flag on the same frame for all players in multiplayer.** Disabled state is synced gameplay state; the demo's `[J]`, `[K]` and `[L]` keys read [Virtual Key Array](ref:eud-596a18) locally and relay through unused [Player Alliances](ref:game-e544) bits. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
