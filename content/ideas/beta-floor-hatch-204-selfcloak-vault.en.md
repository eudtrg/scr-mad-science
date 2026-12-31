# Floor Hatch That Stays Cloaked After Re-Closing

> Opening the unused 8×4 Floor Hatch (unit 204) with the standard Set Doodad State (Disable) trigger bypasses the vertical-door exception and stamps cloak flags onto it immediately. Re-closing it with Enable clears only the disabled flag, leaving the hatch cloaked.

![Demo video](result/video.mp4)

## What the video shows
The camera frames one of four identical vault bays pre-placed in a 2×2 grid on a Space Platform deck: a P1 ally Floor Hatch on the left (above a blue Beacon), a P2 enemy Floor Hatch on the right (above a red Beacon) and a P1 Science Vessel parked top-left. The bottom text shows hatch state, enemy detection and controls.

- **Initial state**: both hatches start closed and uncloaked in plain sight.
- **`[J]` Open Vaults (`SetDoodadState(Disable)`)**: both hatches play their 10-frame iris opening animation and cloak immediately. The ally hatch turns translucent while the enemy hatch vanishes into empty deck until the Science Vessel flies over to reveal it, hiding again when the Vessel leaves.
- **`[K]` Close Vaults (`SetDoodadState(Enable)`)**: both hatches play their 10-frame closing animation, yet cloak remains active — the closed enemy hatch still stays hidden until the Science Vessel scans it again.
- **`[L]` Next bay**: removes the Science Vessel and moves the camera to the next pre-placed vault bay with a fresh Vessel (cycling back to bay 0 after all four bays are used).

## Concepts
```
 Floor Hatch (unit 204, 8×4 tiles) pre-placed in CHK UNIT
        │
        ▼ SetDoodadState(Disable)
 ① Open handler  ── in the same pass that requests open anim (24), checks door IDs 205–208
        │           unit 204 is excluded, so Status Flags gets cloak (0x300) + disabled (0x400)
        ▼
 ② Close handler ── SetDoodadState(Enable)
        │           plays close anim and clears only disabled (0x400)
        │           cloak flags (0x300) stay untouched even after the hatch shuts
```

### ① The unused 8×4 Floor Hatch and immediate cloaking on `Disable`
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

[Floor Hatch (Unused)](ref:dat-units-204) has a `256×128` (8×4 tile) footprint and `StarEdit` availability flags of `0`, so it is absent from editor palettes yet loads normally when pre-placed in the CHK `UNIT` chunk. Its graphic is [Substructure Opening Hole](ref:dat-images-754), whose opening and closing scripts each draw 10 frames and finish with `sigorder 1`.
- When the standard `SetDoodadState(Disable)` trigger runs, the engine requests the opening animation (`24`) and checks the unit ID in the same routine.
- Only the four vertical doors ([Left Upper Level Door](ref:dat-units-205)–[Right Pit Door](ref:dat-units-208)) take the early-out branch that skips cloaking.
- Because unit `204` misses that check, the same routine immediately sets cloak bits `0x300` (`0x100 | 0x200`) and disabled bit `0x400` in [Status Flags](ref:cunit-dc) and updates detection.

### ② Asymmetry in `Enable` — cloak stays locked after closing
→ Concept card: [Shared vision, fog and detection](../../concepts/vision-fog.md)

Calling `SetDoodadState(Enable)` plays the closing animation and clears only bit `0x400` (`& ~0x400`) in [Status Flags](ref:cunit-dc).
- Because nothing clears bits `0x300`, cloak remains active even after the hatch closes completely.
- The ally hatch stays translucent while closed, and the enemy hatch is visible to P1 only while its P1 bit in [Visibility Status](ref:cunit-e4) is set by a detector such as a Science Vessel.
- Opening, self-cloaking and keeping cloak on close all run purely on the standard `SetDoodadState` trigger with no direct memory writes to unit flags.

```eps
// tech.eps: hatch control uses only standard trigger actions
function openHatch(owner, loc) {
    SetDoodadState(Disable, UID_HATCH, owner, loc); // opens + sets cloak (0x300) + disabled (0x400)
}

function closeHatch(owner, loc) {
    SetDoodadState(Enable, UID_HATCH, owner, loc);  // closes + clears only 0x400; cloak remains
}
```

## Caveats
- **Standard doodad triggers never clear the cloak once applied.** Because `SetDoodadState(Enable)` clears only `0x400`, `[L]` in the demo does not uncloak existing hatches; instead it moves the camera to the next of four pre-placed bays.
- **After cycling through all four bays, `[L]` returns to previously opened hatches.** To present fresh uncloaked hatches without EUD flag clearing, pre-place a separate bay per reset.
- **The hatch behavior itself uses only standard triggers while the demo harness uses helper EUD.** No unit status bits are written directly; trigger-cycle pacing, HUD telemetry and single-player `[J]`/`[K]`/`[L]` polling via [Virtual Key Array](ref:eud-596a18) belong to the demo stage. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
