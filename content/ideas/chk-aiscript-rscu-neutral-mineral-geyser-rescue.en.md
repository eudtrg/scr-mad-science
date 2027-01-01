# Rescuing Neutral Minerals, Geysers and Hallucinations

> Stock GiveUnits blocks ownership transfer for Mineral Fields, Vespene Geysers and hallucinations. Running the Rscu AI script on a Neutral (OWNR=7) slot bypasses that block so friendly units walking past rescue those resources and hallucinations straight to your side.

![Demo video](result/video.mp4)

## What the video shows
Two mirrored desert arenas sit across a black divider. Each side holds a Neutral (`OWNR=7`) quartet — one Mineral Field, one Vespene Geyser, one hallucinated Dragoon and one regular Marine — approached by a P1 Marine from below.

- **Act 1 (left `GiveUnits` control)**: stock `GiveUnits` on P3 transfers only the regular Marine to P1. The Mineral Field, Vespene Geyser and hallucinated Dragoon are rejected and stay neutral.
- **Act 2 (right `Rscu` experiment)**: P2 executes stock `RunAIScript("Rscu")`, and as the P1 Marine walks past, all four objects — Marine, hallucinated Dragoon, Mineral Field and Vespene Geyser — transfer to P1.
- **Act 3 (vision, selection and control)**: all P1 Marines retreat south off-screen; after fog recalculation, the left arena falls into gray fog while the right arena stays lit with sight range `9` as long as the rescued resources remain. Both resources register in P1 synced selection, and the hallucinated Dragoon keeps its hallucination flag while obeying P1 move commands.

## Concepts
```
 CHK OWNR = 7 (Neutral slot) ── runs its own TRIG · keeps unit ownership
     │
     ├─ Left (GiveUnits) ── blocks Mineral (176), Geyser (188), Hallucination (0x40000000) → Marine only
     │
     └─ Right (RunAIScript "Rscu")
           │
           ▼
 ① Neutral exception ── outside the 21 type-independent IDs, 'Rscu' is the extra exception allowed for OWNR=7
           │
           ▼
 ② Rescuable switch  ── Player Type 7 → 3 · living units with a Sprite receive Order 161
           │
           ▼
 ③ Per-unit proximity rescue ── a P1 unit stepping within ±64 px transfers ownership past GiveUnits
```

### ① `OWNR=7` neutral slots and the `Rscu` exception
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md) · [AI script buffer and live execution](../../concepts/aiscript-buf.md)

Setting a player slot to `7` (Neutral) in the CHK `OWNR` chunk keeps it out of lobby seats while preserving `UNIT` ownership and running its own `TRIG` triggers.
- The engine's AI script permission check first scans 21 player-type-independent script IDs (`EnBk`, `EnTr`, `ExTr`, `DWHe`, `PB3F`, `+Vi0`–`+Vi7`, `-Vi0`–`-Vi7`); outside that shared list, `Rscu` is the additional script allowed for slot type `7`.
- Executing `RunAIScript("Rscu")` switches that slot's [Player Type](ref:player-08) from `7` to `3` (RescuePassive) and assigns [Idle (Rescuable)](ref:dat-orders-161) to every owned unit that has a [Sprite](ref:cunit-0c) and whose [Main Order ID](ref:cunit-4d) is not [Die](ref:dat-orders-0).

```eps
// Ownership transfer itself lives in two raw CHK TRIG entries in base.scx
function armGiveUnitsTrigger() { SetSwitch(0, Set); }  // P3 (OWNR=7) GiveUnits
function armRscuTrigger()      { SetSwitch(1, Set); }  // P2 (OWNR=7) RunAIScript("Rscu")
```

### ② Per-unit proximity rescue bypassing `GiveUnits` filters
The stock `GiveUnits` action rejects [Mineral Field (Type 1)](ref:dat-units-176), [Vespene Geyser](ref:dat-units-188) and units with the hallucination flag ([Status Flags](ref:cunit-dc) `0x40000000`). By contrast, [Idle (Rescuable)](ref:dat-orders-161) calls the direct ownership transfer routine whenever a friendly unit enters ±64 pixels of that object, skipping `GiveUnits` checks.
- [Mineral Field (Type 1)](ref:dat-units-176), [Vespene Geyser](ref:dat-units-188) and the hallucinated Dragoon all switch [Player ID](ref:cunit-4c) to P1 (`0`). Rescue order `161` leaves the sprite's [Player ID](ref:csprite-0a) unchanged, so the original team color remains.
- Because each unit undergoes its own proximity check, only the units and resources actually approached transfer, unlike whole-faction defection triggered by a single unit.

### ③ Rescued resource sight range 9, selection and control
→ Concept card: [Shared vision, fog and detection](../../concepts/vision-fog.md)

In stock data, both [Mineral Field (Type 1)](ref:dat-units-176) and [Vespene Geyser](ref:dat-units-188) have [Units.dat - Sight Range](ref:eud-663238) `9`. Once transferred to P1, they provide radius-9 allied vision for as long as they remain on the map.
- After all P1 Marines walk off-screen south and [Fog of War Update Counter](ref:eud-51ce98) wraps, the left arena drops into gray fog while the rescued right resources hold daylight vision.
- Rescued resources and the hallucinated Dragoon appear in both [Current Player Selection](ref:eud-6284b8) and P1's synced selection table ([Player 1 Selection Group](ref:eud-6284e8)). Resources cannot take move orders, whereas the hallucinated Dragoon marches normally under P1 control.

```eps
// tech.eps is strictly read-only, checking slot type, hallucination flag and synced selection
function getSlotType(player) { return bread(PLAYER_TABLE + player * 36 + 8); }
function isSelectedByP1Sync(u) {
    if (!isAlive(u)) return 0;
    for (var s = 0; s < 12; s++) if (dwread(P1_SEL_GROUP + s * 4) == u) return 1;
    return 0;
}
```

## Caveats
- **The transfer itself needs no DAT, unit or slot-type memory writes.** The demo preserves raw CHK triggers with `PRT_SetInliningRate(0)` and uses EUD only for switch timing, [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0) and HUD counters.
- **Place the target group in a slot with `OWNR=7` in CHK.** Standard Neutral P12 does not run player triggers the same way, so assign `OWNR=7` to one of slots `P2`–`P8`.
- **Running `Rscu` changes [Player Type](ref:player-08) from `7` to `3`.** If you create new units in the same slot, check the slot type before running `Rscu` again. The exception for neutral slots (`7`) no longer applies at type `3`. The demo runs `Rscu` once, and each of the four objects must pass its own ±64 px proximity check to change hands.
- **Fog clears only on the next fog update wrap.** Wait for [Fog of War Update Counter](ref:eud-51ce98) to roll over before checking that Marine vision has faded and only rescued resource vision remains.
- **Minerals and Geysers are building-class IDs (`uid >= 106`).** Select them individually rather than combining multiple resources into one multi-selection box.
