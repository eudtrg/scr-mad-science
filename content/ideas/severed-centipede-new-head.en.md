# A Centipede Boss That Grows New Heads When Cut

> Cut a linked Guardian centipede in the middle and the severed tail grows a new head and hunts on its own. Setting the owner slot and return order lets a one-time linked chain split into two and four heads every time it is cut.

![Demo video](result/video.mp4)

## What the video shows
Act 1 puts identical 10-segment centipedes, 6 Goliaths and 1 decoy Vulture on two parallel lanes. The top lane uses Kukulza (same graphic as Guardian) with its stock idle order, while the bottom lane uses Guardians whose idle order is switched to Junk Yard Dog. Act 2 runs a single 17-segment Guardian around an 8-Goliath base. The bottom HUD shows the number of hunting heads in each lane (`Hunting heads`) and the living centipede count in Act 2 (`Living centipedes`).

- **Act 1 side-by-side**: Goliaths focus-fire the fifth segment on both lanes. With combat call-for-help cleared and seek range at `0`, the top tail drops into Guard and stops dead. The bottom tail turns into a new head 3 ticks later and chases the Goliaths.
- **Act 2 chain splits**: the 17-segment centipede splits into two on the first cut, then both front and back pieces are cut again to make four. Each new head leads its tail segments to fight around the base.

## Concepts
```
 ① Tight follow ── set owner to slot type 4 (RescueActive) and link each segment with Follow
    [head] ◀── [seg 1] ◀── [seg 2] ◀── [seg 3] ◀── …
                              │
 ② Sever                      ▼ middle segment dies → engine zeroes the next segment's target pointer
    [head] ◀── [seg 1]       [X]      [seg 3] ◀── [seg 4] ◀── …
                                         │
 ③ Next Follow tick (3–5 ticks later)    ▼ no target → switches to Idle Order (187, Junk Yard Dog)
    [head 1] ◀── [seg 1]              [new head 2] ◀── [seg 4] ◀── …
```

### ① Tight follow — slot type 4 removes the 96-pixel gap
→ Concept card: [Current order](../../concepts/current-order.md) · [flingy](../../concepts/flingy.md)

When a unit points [Order Target Unit](ref:cunit-5c) at the segment ahead and runs [Follow](ref:dat-orders-49) in [Main Order ID](ref:cunit-4d), a normal player-owned unit stops 96 pixels short. When the target segment's owner has slot type 4 (`RescueActive`, or type 3 `RescuePassive`) in [Player Type](ref:player-08), the engine skips the 96-pixel stop and closes to 1 pixel outside [Units.dat - Unit Dimensions](ref:eud-6617c8). Neutral slot type 7 does not take this branch.
- Write `10` to each segment's [Movement State](ref:cunit-97) to turn off air repulsion, and zero [Main Order State](ref:cunit-4e) so Follow starts cleanly.
- Give the first head a lower [Flingy Top Speed](ref:cunit-34) than the body's [Flingy.dat - Top Speed](ref:eud-6c9ef8) (`420` vs `540` in Act 1, `500` vs `560` in Act 2) so gaps opened on turns close back up automatically.
- Each segment's follow pointer is written once on the tick after spawn and never rewritten by per-frame code.

```eps
// Link a segment behind the one ahead once (tech.eps)
function link(u, ahead) {
    if (u == 0 || ahead == 0) return;
    bwrite(u + 0x97, 10);          // disable air unit repulsion
    dwwrite(u + 0x5C, ahead);      // segment to follow
    bwrite(u + 0x4E, 0);           // reset order state
    bwrite(u + 0x4D, ORD_FOLLOW);  // Follow (49)
}
```

### ② Severing and new heads — death cleanup wakes the idle order
When a middle segment dies, the engine's death cleanup zeroes [Order Target Unit](ref:cunit-5c) on the segment right behind it. Normal main orders re-evaluate on a 9-frame cadence (when [Order Queue Timer](ref:cunit-85) reaches `0`). On its next [Follow](ref:dat-orders-49) tick—3 to 5 ticks after the cut in this demo—the orphaned segment sees no target, ends Follow, and falls back to [Units.dat - Idle Order](ref:eud-664898).
- Setting Guardian (`44`)'s idle order to [Move (Junk Yard Dog)](ref:dat-orders-187) turns that severed segment into an autonomous hunter that roams and picks targets with [Attack Unit (Normal)](ref:dat-orders-10).
- Every segment behind it still points to the segment directly ahead, so the whole tail follows its new head as one creature.
- Kukulza (`56`) on the top lane keeps its stock idle order ([Guard (Normal)](ref:dat-orders-2) → [Guard (Player)](ref:dat-orders-3)). Clearing the nearby-help flag (`0x08000000` in [Units.dat - Advanced Flags](ref:eud-664080)) and setting [Units.dat - Seek Range](ref:eud-662db8) to `0` on both unit types makes the top tail stop completely after the cut.

```eps
// Switch Guardian's idle order to Junk Yard Dog (187) and tune flingy stats (tech.eps)
function setup(speed, accel, turn) {
    bwrite(RETURN_IDLE + UID_BODY, ORD_JUNKYARD);               // 0x664898 + 44 = 187
    dwwrite(TOP_SPEED + FLINGY_BODY * 4, speed);                // 0x6C9EF8
    dwwrite(HALT_DIST + FLINGY_BODY * 4, speed * speed / (accel * 2));
    wwrite(ACCEL + FLINGY_BODY * 2, accel);                     // 0x6C9C78
    bwrite(TURN + FLINGY_BODY, turn);                           // 0x6C9E20
}
```

### ③ Segment spacing and flight physics — the body box sets the gap
During spawn the body half-size starts at `6` so segments do not push apart on placement, then expands to `21` (`42px` wide, Act 1) or `26` (`52px` wide, Act 2) on the link tick to lock in even spacing.
- Matching [Flingy.dat - Acceleration](ref:eud-6c9c78), [Flingy.dat - Turn Radius](ref:eud-6c9e20) and [Flingy.dat - Halt Distance](ref:eud-6c9930) to the body speed keeps the chain curving smoothly without bunching up.
- In Act 2, the second cut raises [Units.dat - Seek Range](ref:eud-662db8) to `9` and weapon range from `8` to `72` so all four heads engage the Goliaths right away.

## Caveats
- **Put the centipede owner in slot type 4 (`RescueActive`).** Standard neutral slot type 7 does not trigger close following, leaving 96-pixel gaps between segments.
- **The top lane's full stop requires both the stock idle order and zero seek range.** Stock Guard alone still responds to nearby enemies or calls for help; clear `0x08000000` and set seek range to `0` when you need a dead-stop contrast.
- **Global table writes affect every unit of that type.** Guardian's idle order, dimensions and flingy values are shared by every player, so call `restoreTables()` once the encounter ends.
- **In multiplayer every player runs this on the same frame.** Segment links and table edits are sync state and must never run inside a local branch. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
