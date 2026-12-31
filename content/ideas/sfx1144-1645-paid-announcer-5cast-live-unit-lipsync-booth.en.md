# Five Built-In Announcers Relaying Live Unit Production

> Remaps five units' ready sounds to built-in announcer sound IDs with no added WAV files or `PlayWAV` calls. Five staggered facilities train units in sequence so five different announcers call each completion alongside talking portraits.

![Demo video](result/video.mp4)

## What the video shows
On a Space Platform deck, five production facilities (Starport with Control Tower, Barracks, Stargate, Gateway, Hatchery) face a 9-unit enemy defense line on the right. The bottom HUD shows the announcer assigned to the latest unit and the 5-type relay progress (`5-Cast Relay: N/5`).

- `[H]` **5-Cast Booth**: during a ceasefire, the facilities start training Battlecruiser (UmJeonKim `1412`), Marine (Yongjun `1238`), Carrier (HeyJini `1638`), Zealot (Jaekyung `1167`) and Ultralisk (Jungmin `1347`) in turn so all five announcer lines fire in sequence.
- `[J]` **Vanilla**: restores the Ready, What, Pissed and Yes sound entries of all 6 tracked unit types back to stock values.
- `[K]` **Finals Attack & GG**: opens hostilities and swaps to the Grand Finals GG voice pack. The five trained units charge the defense line with a Yamato shot while the Starport trains a second Battlecruiser for UmJeonKim's GG line (`1415`).
- `[L]` **Reset**: restores stock sound tables, clears the deck and respawns the arena from scratch.

## Concepts
```
 ① Remap sound tables ── write built-in announcer IDs (1145–1645) into Ready / What / Pissed / Yes slots
     │
     ▼
 ② Startup 16-ID prewarm ── trigger Order 106 (Completing Archon Summon) 16 times on an off-screen Scourge
     │
     ▼
 ③ Staggered 5-facility training ── 4 buildings via Secondary Order Train (38) + 1 Larva via Unit Morph (42)
     │
     ▼
 ④ Completion handler ── plays the unit's Ready Sound and requests its talking portrait when conditions pass
```

### ① Unit sound table remapping — point directly at extended announcer IDs
→ Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)

The Remastered numbered sound table places built-in announcer entries (`1145–1645`) right after the original sound entries (`0–1143`). Because [Units.dat - "Ready" Sound](ref:eud-661fc0), [Units.dat - "What" Sound Start](ref:eud-65ffb0), [Units.dat - "What" Sound End](ref:eud-662bf0), [Units.dat - "Pissed" Sound Start](ref:eud-663b38), [Units.dat - "Pissed" Sound End](ref:eud-661ee8), [Units.dat - "Yes" Sound Start](ref:eud-663c10) and [Units.dat - "Yes" Sound End](ref:eud-661440) store 2-byte sound IDs, those announcer IDs write straight into the table.
- In Booth mode, the ready-sound assignments are Battlecruiser `1412` (UmJeonKim), Marine `1238` (Yongjun), Carrier `1638` (HeyJini), Zealot `1167` (Jaekyung) and Ultralisk `1347` (Jungmin).
- In Finals mode (`[K]`), the table swaps to Battlecruiser `1415` (then `1416`), Marine `1299`, Carrier `1645`, Zealot `1167` and Ultralisk `1355`.
- Only 6 combat unit types below index `106` are touched, and all 7 sound columns are backed up at startup so `[J]` and `[L]` restore stock cleanly.

```eps
function setUnitSounds(uid, readyId, whatId, pissId, yesId) {
    if (uid >= 106) return 0;
    var off = uid * 2;
    wwrite(READY_SND  + off, readyId);   // 0x661FC0
    wwrite(WHAT_START + off, whatId);    wwrite(WHAT_END + off, whatId);
    wwrite(PISS_START + off, pissId);    wwrite(PISS_END + off, pissId);
    wwrite(YES_START  + off, yesId);     wwrite(YES_END  + off, yesId);
    return 1;
}
```

### ② Staggered 5-facility training and Larva morph — one shared completion path
→ Concept card: [Build queue](../../concepts/build-queue.md) · [Current order](../../concepts/current-order.md)

The four Terran and Protoss buildings queue a unit ID into [Build Queue 1](ref:cunit-98), set [Build Queue Slot](ref:cunit-a4) to `0`, and start native production by setting [Secondary Order ID](ref:cunit-a6) to [Train (Normal)](ref:dat-orders-38). The Zerg Ultralisk loads ID `39` into slot 0 of a Hatchery Larva and switches [Main Order ID](ref:cunit-4d) to [Unit Morph](ref:dat-orders-42).
- Starts are spaced at booth counters 1 (Battlecruiser), 98 (Marine), 194 (Carrier), 293 (Zealot) and 384–400 (Ultralisk morph) so each completion plays in sequence.
- Both building training and Larva morphing ([Zerg Birth](ref:dat-orders-41)) reach the same ready-sound handler. The Larva morph switches [Unit Type](ref:cunit-64) to Ultralisk first, plays that type's Ready Sound, and requests the unit's talking portrait when portrait conditions pass.

```eps
// Call 16 announcer IDs at startup through Order 106 on an off-screen Scourge
function triggerReadyPrewarm(relayUnit, sfxId) {
    if (isAlive(relayUnit) == 0) return 0;
    wwrite(READY_SND + UID_SCOURGE * 2, sfxId);
    bwrite(relayUnit + 0x4D, 106);                 // Completing Archon Summon
    bwrite(relayUnit + 0x4E, 1);
    bwrite(relayUnit + 0x4F, bread(relayUnit + 0x4F) | 0x04);
    return 1;
}
```

### ③ Startup relay prewarm and respawning buildings over creep
- Over the first 16 ticks, an off-screen Scourge cycles its Ready Sound across the 16 announcer IDs and fires [Completing Archon Summon](ref:dat-orders-106) ([Main Order State](ref:cunit-4e) `1`, [Order Signal](ref:cunit-4f) `0x04`), then is removed and its original Ready Sound is restored.
- Because resetting (`[L]`) leaves Hatchery creep behind, the stage briefly sets the Zerg bit (`0x01`) in [Units.dat - Group Flags](ref:eud-6637a0) for the 6 Terran and Protoss buildings only during placement and restores it immediately. The Control Tower add-on is removed before its Starport so it does not transfer to Neutral.

## Caveats
- **Ready, Pissed and Yes sound arrays cover only unit IDs `0–105`.** Writing to indices `106` or higher with the same stride overflows into adjacent data.
- **Unit sound tables are shared across all players.** Any player training or clicking those five unit types hears the remapped announcer IDs until the backup values are restored.
- **Wait until birth finishes before issuing rally orders to a morphed Ultralisk.** Overwriting [Unit Morph](ref:dat-orders-42) or [Zerg Birth](ref:dat-orders-41) with a move order interrupts completion handling.
- **Mode hotkeys (`[H]`, `[J]`, `[K]`, `[L]`) travel through synced alliance packets.** Only local input reads [Virtual Key Array](ref:eud-596a18), then relays the request through unused slots in [Player Alliances](ref:game-e544) with `QueueGameCommand` so every client switches modes on the same frame.
