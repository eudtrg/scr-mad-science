# Recall Frozen by Lockdown and Triggered on Demand

> Locking down an Arbiter right after it casts Recall on empty ground preserves the Recall order and saved coordinates. When a squad later walks onto that empty pad and a Medic clears Lockdown with Restoration, the squad warps in without a second origin vortex warning.

![Demo video](result/video.mp4)

## What the video shows
Two space-platform islands sit across an impassable chasm. On the west island wait four Dragoons, four Zealots and an empty Recall pad; on the east island stand an Arbiter, a Ghost and a Medic. The bottom HUD shows the freeze/primed state alongside unit counts on the west pad and east island.

- **Priming and freezing**: the Arbiter casts Recall on the empty west pad, raising a blue vortex, and the Ghost immediately hits the Arbiter with Lockdown. While frozen, the countdown finishes and the initial vortex fades away completely, leaving bare ground.
- **Staging on the bare pad**: while the Arbiter remains locked down, all four Dragoons and four Zealots walk onto the empty west pad and wait safely there because the frozen Arbiter skips main-order execution.
- **Restoration trigger**: the east Medic casts Restoration on the locked-down Arbiter. Recall resumes without spawning a second warning vortex at the west pad, and 16 ticks after unfreezing all 8 units arrive on the east island with arrival effects. `[L]` resets the stage.

## Concepts
```
 ① Cast Recall on empty pad ── Order 137 (Recall) enters state 1, saves target coords, spawns origin vortex, timer = 22
     │
     ▼ Lockdown hits before the 22-tick countdown ends
 ② Frozen under Lockdown    ── main order paused; Order 137 / state 1 / saved coords remain intact
     │                         timer drains to 0 and initial vortex disappears -> squad walks onto bare pad
     ▼ Medic casts Restoration to clear Lockdown
 ③ Recall resumes           ── picks up directly at state 1 (no second origin vortex)
                               scans saved coordinates at execution time -> 16 ticks later all 8 arrive on east island
```

### ① Recall state 1 and Lockdown preservation — pure stock spell rules
→ Concept card: [Current order](../../concepts/current-order.md) · [Status timers and disable checks](../../concepts/status-timers.md)

When a [Protoss Arbiter](ref:dat-units-71) casts [Use Ability (Recall)](ref:dat-orders-137), the order enters [Main Order State](ref:cunit-4e) `1`, stores the target spot in [Order Target X](ref:cunit-58) and [Order Target Y](ref:cunit-5a), spawns the origin vortex, and initializes [Main Order Timer](ref:cunit-54) to `22`.
- Hitting the Arbiter with [Use Ability  (Lockdown)](ref:dat-orders-115) before those 22 ticks expire sets [Lockdown Timer](ref:cunit-117) and suspends main-order execution.
- Being disabled does not wipe the Arbiter's [Main Order ID](ref:cunit-4d) (`137`), state (`1`) or saved target coordinates. Meanwhile the countdown drains to `0`, rolls into the disabled 15-frame idle cycle, and the first vortex finishes and vanishes.

```eps
// The demo modifies no game rules or unit fields; it only inspects the Arbiter's state
var ord   = bread(arbiter + 0x4D);   // Main Order ID == 137 (Recall)
var state = bread(arbiter + 0x4E);   // Main Order State == 1 (preserved)
var timer = bread(arbiter + 0x54);   // Main Order Timer (22 -> 0)
var lock  = bread(arbiter + 0x117);  // Lockdown Timer (> 0 while frozen)
```

### ② Execution-time search — why units walking in later still warp
Recall does not snapshot targets at cast time; it searches around the saved coordinates only when state `1` actually executes the warp. Even though the pad was empty at cast time, all 8 units standing there when Lockdown ends get picked up.
- Once the Medic clears [Lockdown Timer](ref:cunit-117) with [Use Ability (Restoration)](ref:dat-orders-180), the Arbiter resumes state `1` directly instead of repeating state `0` (which creates the origin vortex).
- As a result, no second warning vortex appears on the west pad, while each teleported unit still generates the standard [Recall Field](ref:dat-sprites-379) effect on arrival at the east island.
- Unfreezing resets [Order Queue Timer](ref:cunit-85) to `15` before the order runs again, so all 8 units land on the east island 16 ticks after Lockdown clears.

```eps
// Primed check: Recall(137) stays in state 1 under Lockdown after its timer drains to 0
if (ord == 137 && state == 1 && lock > 0) {
    if (timer == 0 || (prevLock > 0 && prevTimer > 0 && timer > prevTimer)) {
        primedFlag = 1;
    }
}
```

## Caveats
- **The three-spell combo itself uses stock rules with no rule edits.** The script makes no edits to spell data or unit states; the demo map writes only the standard hyper-trigger timer and read-only telemetry/HUD.
- **Units do not warp on the very next frame after Restoration.** Recovery resets the order queue timer before Recall runs, giving a 16-tick delay from unfreezing to full arrival in this demo.
- **Arrival effects still appear at the destination.** Only the second origin-pad warning vortex is skipped; the east island still displays standard Recall graphics where units land.
- **Clear Lockdown before it expires naturally to control the trigger moment.** If Lockdown runs out on its own, Recall resumes automatically; casting Restoration fires the trap on cue.
- **The `[L]` reset hotkey is local.** The three-spell combo works identically in multiplayer with normal commands, while only the demo's `[L]` reset reads [Virtual Key Array](ref:eud-596a18). → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
