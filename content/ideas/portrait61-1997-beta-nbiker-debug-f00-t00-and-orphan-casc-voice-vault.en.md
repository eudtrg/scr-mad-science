# Unused Biker Portrait and Five Direct Archive Voices

> Assigning unused portrait ID 61 (nbiker) to Jim Raynor (Vulture) displays its idle and talking animations stamped with F 00 and T 00 markers. With Campaign Index at 0, PlayWAV calls five direct game-archive WAV paths alongside TalkingPortrait to play each clip cleanly.

![Demo video](result/video.mp4)

## What the video shows
A quiet snow studio lines up six friendly units with zero combat noise: Jim Raynor (Vulture), Norad II, Overlord, Arbiter and two High Templars. The bottom HUD shows the active portrait mode and which of the five archive tracks is playing.

- `[H]` **Stock portrait (13)**: the selected Jim Raynor (Vulture) shows its stock portrait `13` while gliding along the snow runway.
- `[J]` **Unused portrait 61**: changes Jim Raynor (Vulture)'s portrait ID to `61`, switching the console to the low-resolution cyborg idle portrait (`nbiker\NBiFid0`) stamped with `F 00` in the corner.
- `[K]` **Five-track archive voice vault**: keeps portrait `61` active while playing five direct archive WAV paths in sequence, pairing each track with a duration-matched `TalkingPortrait(19, durationMs)` call, a minimap ping and a snow spotlight glide by the matching unit. During each clip the talking portrait (`nbiker\NBiTlk0`, `T 00`) plays, returning to idle across the 0.35s+ gaps between tracks.
- `[L]` **Reset**: restores portrait `13` and respawns the snow parade cleanly.

## Concepts
```
 ① Units.dat - Portrait[19] (0x662FAE, 2B): 13 (Raynor) ─▶ 61 (nbiker)
    Unused portrait slot unreferenced by any of the 228 stock unit types
    Idle clip: nbiker\NBiFid0 (F 00 stamp) · Talking clip: nbiker\NBiTlk0 (T 00 stamp)
        │
 ② With Campaign Index == 0, PlayWAV calls five exact archive sound\... paths directly
    1) sound\terran\raynorv\urvdth00.wav   (1,960 ms)
    2) sound\terran\frigate\shoot2.wav     (1,190 ms)
    3) sound\zerg\overlord\zovpss01.wav    (1,560 ms)
    4) sound\protoss\arbiter\pabyes03.wav  (2,080 ms)
    5) sound\misc\ptesum00.wav             (2,840 ms)
        │
        ▼ Pair each track with duration-matched TalkingPortrait(19, durationMs) + MinimapPing
 ③ Switches portrait 61 between Talking (T 00) and Idle (F 00) across all five clips
```

### ① Unused portrait 61 — unlocking the `nbiker` slot with two bytes
→ Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)

Changing the 2-byte [Units.dat - Portrait](ref:eud-662f88) entry (`0x662FAE`) for [Jim Raynor (Vulture)](ref:dat-units-19) from stock `13` to `61` ([nbiker\NBiFid0](ref:dat-portdata-61)) surfaces an unused portrait unreferenced by any of the 228 stock units.
- Portrait `61` uses `nbiker\NBiFid0` for idle frames and `nbiker\NBiTlk0` for talking frames, carrying corner debug stamps (`F 00` / `T 00`).
- Writing `1` to [Portrait Refresh Flag](ref:eud-68ac74) (`0x68AC74`) requests a portrait refresh check. Because the refresh routine compares the representative unit in [Player 1 Selection Group](ref:eud-6284e8) and its unit type rather than the DAT portrait ID, keeping the exact same unit selected may wait for a portrait re-evaluation or an explicit `TalkingPortrait` call (`[K]` mode) before redrawing.

```eps
const PORTRAIT_TBL     = 0x662F88; // Units.dat - Portrait (2B per unit)
const PORTRAIT_REFRESH = 0x68AC74; // Portrait Refresh Flag (write-only)
const UID_RAYNOR_V     = 19;       // Jim Raynor (Vulture), stock 13
const PORTRAIT_NBIKER  = 61;       // unused nbiker portrait

function applyNbikerPortrait() {
    saveOriginal();
    wwrite(PORTRAIT_TBL + UID_RAYNOR_V * 2, PORTRAIT_NBIKER);
    bwrite(PORTRAIT_REFRESH, 1);
    return 1;
}

function fireVaultBroadcast(pingLoc, trackId, durationMs) {
    const cp = getcurpl();
    setcurpl(getuserplayerid());
    TalkingPortrait(UID_RAYNOR_V, durationMs); // match talking duration to WAV
    MinimapPing(pingLoc);
    if (trackId == 1)      PlayWAV("sound\\terran\\raynorv\\urvdth00.wav");
    else if (trackId == 2) PlayWAV("sound\\terran\\frigate\\shoot2.wav");
    else if (trackId == 3) PlayWAV("sound\\zerg\\overlord\\zovpss01.wav");
    else if (trackId == 4) PlayWAV("sound\\protoss\\arbiter\\pabyes03.wav");
    else if (trackId == 5) PlayWAV("sound\\misc\\ptesum00.wav");
    setcurpl(cp);
}
```

### ② Five paths outside `sfxdata.tbl` — direct `PlayWAV` playback
None of the five exact archive paths appear among the 1,127 entries in stock `sfxdata.tbl` (`sound\misc\ptesum00.wav` differs in path from `Protoss\TEMPLAR\PTeSum00.WAV`).
- While [Campaign Index](ref:game-154) stays `0`, passing exact `sound\...` paths to `PlayWAV` streams those archive audio files directly.
- Each track sets a matching `TalkingPortrait(19, durationMs)` duration (`1960`, `1190`, `1560`, `2080` and `2840` ms) so the talking animation stays active for the full length of each voice clip.

## Caveats
- **Editing the DAT while keeping the same unit selected may not redraw immediately.** Because `0x68AC74` skips reloading when the representative unit and unit type have not changed, reselect the unit or fire `TalkingPortrait` to force an immediate switch.
- **Direct archive `PlayWAV` paths require Campaign Index `0`.** Changing [Campaign Index](ref:game-154) alters how archive sound paths resolve.
- **The portrait table is global.** Restore `0x662FAE` to stock `13` on reset or mode exit.
- **Perform DAT edits in synced code for multiplayer.** The demo's `[H]`, `[J]`, `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) locally and relay via unused [Player Alliances](ref:game-e544) bits.
