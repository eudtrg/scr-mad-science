# Combat Units That Research Their Own Tech

> The tech research order omits the building check. Wiring research buttons, the building status panel and requirement entries onto a High Templar, Siege Tank and Hydralisk lets them research Storm, Siege Mode and Lurker Aspect themselves with zero buildings owned.

![Demo video](result/video.mp4)

## What the video shows
On a golden desert stage, Player 1 owns zero buildings on the entire map (vision comes from Map Revealers, Zerg supply from an off-screen Overlord). Left to right stand a High Templar, a Siege Tank and a Hydralisk with Psionic Storm, Tank Siege Mode and Lurker Aspect all locked.

- **High Templar**: clicking Research raises a live research progress bar in its own status panel, unlocks Psionic Storm and fries the three enemy Marines above it.
- **Siege Tank**: researches Tank Siege Mode on its own, deploys into Siege Mode and wipes out the three enemy Marines above it in one shell.
- **Hydralisk**: finishes Lurker Aspect itself, morphs into a Lurker Egg, hatches and burrows using pre-unlocked Burrowing. `[L]` resets the stage and `[O]` toggles the patch off and on.

## Concepts
```
 ① Card & reqs     ── add Research buttons to 3 units · redirect tech reqs to not-busy tail (offset 98)
        │
        ▼
 ② Research (75)   ── unlike Upgrade (76), skips building checks · living unit counts down and unlocks tech
        │
        ▼
 ③ Status panel    ── point [Unit Information] to the building dispatcher · zero union slots (0x3D2C) on spawn
        │
        ▼
 ④ Work anim guard ── clear Full Iscript on Tank/Hydra; on Templar hide rock + 1-tick WalkingToIdle (12)
```

### ① Why order 75 works on living units and bypassing tech requirements
→ Concept card: [Command card](../../concepts/button-set.md) · [Requirement table](../../concepts/unit-reqs.md)

Order 76 ([Is Performing Upgrade](ref:dat-orders-76)) checks the grounded-building flag and immediately cancels on mobile units, whereas order 75 ([Is Researching Technology](ref:dat-orders-75)) has no building check at all.
- The command acceptance step still enforces stock researcher-building requirements. `preInitTechReqTable()` first populates [Techdata.dat - Unknown](ref:eud-656198) (the 44-entry requirement offset cache) from [Research Req Data](ref:eud-514908), then redirects Storm (`19`), Siege Mode (`5`) and Lurker Aspect (`32`) to offset `98` (`0xFF07, 0xFFFF` — not-busy check only, no building-type test) and keeps those entries active.
- In [s_button Offset](ref:eud-5187e8), all three units point to unused hero button buffers (`0x516630`, `0x5166F8`, `0x517B70`) carrying a Research button in slot 6 and Cancel Research in slot 9.
- Once started, the living unit ticks down [Building - Upgrade/Research Time](ref:cunit-c6) itself, writes the unlocked tech into [SC Technologies Researched (0-23)](ref:game-de54) or [BW Technologies Researched (24-43)](ref:game-10050), and returns to idle.

```eps
// Shorten research times and bypass building prerequisites ([0xFF07, 0xFFFF] tail = offset 98)
for (var j = 0; j < TECH_COUNT; j++) {
    var tid = TECH_IDS[j];
    wwrite(TECH_TIME_BASE + tid * 2, TECH_TIMES[j]);
    wwrite(TECH_REQ_BASE + tid * 2, REQ_OFF_NOT_BUSY);
}
```

### ② Building status panel hookup and spawn-time union init
Pointing the three units' entries in [Unit Information](ref:eud-5193a0) to the building master status callbacks keeps the normal combat-unit screen while idle and switches seamlessly to the 0%–100% research gauge during order 75.
- Because a combat unit starts with zeroes in the building union bytes, connecting the building panel directly makes it look busy. Right after spawn, `initLivingResearcher()` sets [Build Queue Slot](ref:cunit-a4) to `0` and [Build Queue 1](ref:cunit-98) to `0xE4`, then flips the Building bit (`0x01`) in [Units.dat - Advanced Flags](ref:eud-664080) for zero ticks while zeroing [Building - Addon Building Type](ref:cunit-c4) and writing `0x3D2C` (tech `44` None, upgrade `61` None) into the research/upgrade union.

```eps
function initLivingResearcher(u) {
    var uid = wread(u + OFF_UNIT_ID);
    bwrite(u + OFF_BUILD_SLOT, 0);
    wwrite(u + OFF_BUILD_Q0, 0xE4);
    var flagsAddr = UNITS_FLAGS + uid * 4;
    var origFlags = dwread(flagsAddr);
    dwwrite(flagsAddr, origFlags | 1);
    dwwrite(u + 0xC4, 0);
    dwwrite(u + OFF_RES_TECH, TECH_NONE + UPG_NONE * 256); // 0x3D2C
    dwwrite(flagsAddr, origFlags);
    return 1;
}
```

### ③ Handling missing work animations `19` and `20` — two separate guards
→ Concept card: [Images and iscript](../../concepts/iscript.md)

Order 75 triggers building work animations (`19` IsWorking and `20` WorkingToIdle) on entry and exit. Combat units lack those headers, so the setup protects them in two different ways depending on what animations they still need.
- **Siege Tank (`250`, `251`) and Hydralisk (`29`)**: clearing [Images.dat - Use Full Iscript](ref:eud-66d4d8) to `0` skips animation switches outside `0` and `1`. Siege Mode (`253`, `254`) and Lurker Egg/Lurker (`914`, `921`) use separate image IDs, so deployment, firing and burrowing play normally.
- **High Templar (`126`)**: keeps [Images.dat - Use Full Iscript](ref:eud-66d4d8) at `1` so order 142 ([Use Ability (Psionic Storm)](ref:dat-orders-142)) runs its spellcast animation. Instead, the rock image (`589`) points [Images.dat - Iscript ID](ref:eud-66ec48) to blank auto-ending script `248`, and on entering or leaving order 75 `triggerWalkingToIdle()` sets `0x02` in [Movement Flags](ref:cunit-20) and `0x0F` in [Movement State](ref:cunit-97) for one tick to invoke WalkingToIdle (`12`) and redraw the body.

```eps
function triggerWalkingToIdle(u) {
    if (u == 0 || bread(u + OFF_ORDER) == 0 || dwread(u + OFF_SPRITE) == 0) return 0;
    bwrite(u + OFF_MOVE_FLAGS, bread(u + OFF_MOVE_FLAGS) | 2);
    bwrite(u + OFF_MOVE_STATE, 0x0F);
    return 1;
}
```

## Caveats
- **Clearing Full Iscript also suppresses other animation transitions on the Tank and Hydralisk.** For combat units that still need full attack or spell animations, keep Full Iscript enabled and recover the sprite via WalkingToIdle like the High Templar.
- **Restoring with `[O]` reverts table pointers for the three showcase units, not the hero buffers.** The original contents of the three unused hero buffers (`0x516630`, `0x5166F8`, `0x517B70`) are not backed up, so heroes sharing those buffers keep the rewritten buttons if present.
- **Research and morph timers are shortened for the demo.** [Techdata.dat - Time](ref:eud-6563d8) is set from stock `1800`/`1200`/`1800` down to `34` frames, Lurker [Units.dat - Build Time](ref:eud-660428) to `36` frames, and Burrowing (`11`) starts already researched.
- **Apply button-set, requirement and tech patches in synced code.** Every player must run `enableSelfResearch()` and `initLivingResearcher()` on the same frame; `[L]` and `[O]` read local keys from [Virtual Key Array](ref:eud-596a18) for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
