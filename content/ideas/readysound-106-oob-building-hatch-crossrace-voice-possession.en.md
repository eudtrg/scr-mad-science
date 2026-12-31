# Buildings Hatched From Zerg Eggs With Cross-Race Voices

> Morphing a Zerg Larva into a building with zero construction animation lets the hatch completion overshoot the 106-entry ready-sound table into the selection-sound table—with zero sound-table edits—so hatched buildings speak with cross-race unit voices under their own portraits.

![Demo video](result/video.mp4)

## What the video shows
On a Desert stage, stock Larvae from off-screen Hatcheries move into the arena and morph into Zerg Eggs. Not a single byte of any sound or portrait table is modified. The bottom HUD shows each newly hatched building, its default portrait, the cross-race voice it played, and downed enemy counts in combat mode.

- `[H]` **Aldaris 3× possession**: three Zerg Eggs hatch in turn into a Protoss Forge (`166`), Pylon (`156`) and Observatory (`159`). All three request Aldaris's portrait while speaking with Valkyrie, Ultralisk and Infested Kerrigan voices.
- `[J]` **Cross-race special structures**: Eggs hatch into a Zerg Beacon (`194`), Psi Disrupter (`190`) and Overmind Cocoon (`201`). The Overmind portrait speaks as an Arbiter and a Scantid, while the Terran Adjutant portrait speaks as the Gantrithor.
- `[K]` **Photon Cannon combat**: beside a live Pylon, two Eggs hatch into Photon Cannons (`162`) speaking with a Zergling voice under Aldaris's portrait; in the ensuing battle against five raiders (3 Zerglings and 2 Marines), all five enemies go down.
- `[L]` **Replay**: restarts the active hatching showcase from the beginning.

## Concepts
```
 Internal engine layout (106 × 2B ready sounds = 212B, 4-byte gap, then selection sounds)
   [ Units.dat - "Ready" Sound (0..105) ][ 4B gap (106..107) ][ Units.dat - "What" Sound Start (0..227) ]
                                                                ▲
 ① Queue building ID bid (108..227, construction image 0) on Larva
    Start Order 42 (Unit Morph) ─▶ Egg hatches ─▶ construction image 0 skips follow-up Order 41
 ② Completion plays ready_sound[bid] (no < 106 bounds check) ───┘
    ─▶ plays what_sound_start[bid - 108] + requests the building's talking portrait & minimap ping
```

### ① Ready-sound overshoot — reading selection sound `bid - 108`
→ Concept card: [Build queue](../../concepts/build-queue.md) · [Current order](../../concepts/current-order.md)

When a unit hatches from an Egg, the engine reads its completion voice from [Units.dat - "Ready" Sound](ref:eud-661fc0). That array holds only 106 entries (`0..105`, 212 bytes), followed in the engine's internal memory by a **4-byte gap (`106..107`) and then [Units.dat - "What" Sound Start](ref:eud-65ffb0)** (total stride 216 bytes = 108 entries).
- Because the completion routine lacks a `< 106` upper check, hatching any qualifying building in `108..227` (owned by the local player with unit speech enabled) plays `what_sound_start[bid - 108]` straight from the selection-sound table.
- At the same time, the engine requests the building's own stock [Units.dat - Portrait](ref:eud-662f88) (`60` `PAdvisor`, `38` `ZAdvisor`, `17` `TAdvisor`) and updates [Last Event Position](ref:game-c44) with a minimap ping.
- The seven showcased buildings resolve `bid - 108` as follows: Forge (`166` → Valkyrie `58`, [Terran\FRIGATE\TVkWht00.WAV](ref:dat-sfxdata-1031)), Pylon (`156` → Torrasque/Ultralisk `48`, [Zerg\Ultra\ZUlWht03.WAV](ref:dat-sfxdata-886)), Observatory (`159` → Infested Kerrigan `51`, [Zerg\ZERGKERRI\UKiWht00.wav](ref:dat-sfxdata-959)), Zerg Beacon (`194` → Danimoth/Arbiter `86`, [Protoss\ARBITER\PAbWht00.WAV](ref:dat-sfxdata-559)), Psi Disrupter (`190` → Gantrithor `82`, [Protoss\GANTRITHOR\UTCWht00.WAV](ref:dat-sfxdata-707)), Overmind Cocoon (`201` → Scantid `93`, [Misc\CRITTERS\ScWht01.wav](ref:dat-sfxdata-972)), and Photon Cannon (`162` → Devouring One/Zergling `54`, [Zerg\Zergling\ZZeWht00.WAV](ref:dat-sfxdata-901)).

```eps
const UID_LARVA        = 35;
const ORDER_UNIT_MORPH = 42;
const U_CONSTR_IMAGE   = 0x6610B0; // Units.dat - Construction Animation

function morphLarvaToBuilding(u, bid) {
    if (!isAlive(u) || wread(u + 0x64) != UID_LARVA) return 0;
    if (bid < 108 || bid >= 228) return 0;
    if (dwread(U_CONSTR_IMAGE + bid * 4) != 0) return 0; // require construction image 0
    wwrite(u + 0x98, bid);         // Build Queue 1
    bwrite(u + 0xA4, 0);           // Build Queue Slot = 0
    bwrite(u + 0x4E, 0);           // Main Order State = 0
    bwrite(u + 0x4D, ORDER_UNIT_MORPH); // enter Order 42 (Unit Morph)
    return 1;
}
```

### ② Zero construction image and Order 42 — skipping follow-up Order 41
Queue the target building ID into [Build Queue 1](ref:cunit-98), set [Build Queue Slot](ref:cunit-a4) to `0`, and start [Unit Morph](ref:dat-orders-42) (Order `42`). Once the Larva becomes an Egg, [Remaining Build Time](ref:cunit-ac) controls the hatch cadence.
- When the Egg finishes, the engine checks [Units.dat - Construction Animation](ref:eud-6610b0) and routes non-zero entries into a separate [Zerg Birth](ref:dat-orders-41) (Order `41`) follow-up path.
- All seven chosen buildings have both construction animation and supply cost equal to `0`, so they skip Order `41`, complete as live structures, and fire the out-of-bounds ready-sound lookup cleanly.

## Caveats
- **Stick to building IDs `108..227` with construction animation `0`.** IDs `106` and `107` land in the 4-byte gap between the two arrays, and buildings with a non-zero construction image enter the Order `41` build-overlay path; always filter with `isSafeBuildingTarget()`.
- **Completion audio plays only for the local owner with unit speech enabled.** Eggs hatched by other players or with speech muted skip the sound lookup.
- **Zero bytes of any DAT table are modified.** Only live Larva queue and order fields change; even though [Units.dat - "Ready" Sound](ref:eud-661fc0) (`0x661FC0`) and [Units.dat - "What" Sound Start](ref:eud-65ffb0) (`0x65FFB0`) sit at distinct EUD logical addresses, the engine's internal table layout drives the overshoot automatically.
- **Trigger Larva morphs in synced code for multiplayer.** The demo's `[H]`, `[J]`, `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) locally and relay via unused [Player Alliances](ref:game-e544) bits. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
