# Human Medics That Dispatch One-to-One Across Your Army

> Briefly flips a human player's type to Computer during Medic creation to attach a guard record, paired with an off-screen triage marker duo at the head of the player's unit list. Three Medics split 1-to-1 to heal distant own infantry, return to post and respond again.

![Demo video](result/video.mp4)

## What the video shows
A black wall splits two mirrored grass lanes, each placing 3 Medics at the top, 3 Marines at 5/40 HP roughly 182 px south (beyond a stock Medic's 160 px scan circle), and 3 burrowed enemy Zerglings between them. The bottom HUD reports surviving Marines (`out of 3`) on each side and the reset hotkey (`[L]`).

- **Left ordinary Medics**: because the wounded Marines sit past 160 px, the three Medics stay completely idle. When the 3 Zerglings unburrow, all three 5-HP Marines die quickly.
- **Right on-call Medics — first dispatch**: with no clicks or manual heal orders, the three Medics split 1-to-1 with zero overlap, walk down to heal every Marine to full HP and return to their starting posts.
- **Second dispatch**: when the 3 Zerglings unburrow and injure the Marines again, the three Medics immediately deploy a second time, keep all three Marines alive through the fight, finish topping them off and walk back to their posts.
- `[L]` **Reset**: clears both lanes and restarts the comparison.

## Concepts
```
 ① Attach guard record (createOnCall)
    Flip human P1's Player Type 2→1 (Computer) only across CreateUnit, then restore to 2
    └─ Owner stays human P1, yet Medic gets an AI Data guard record → scans own player unit list
        │
 ② Off-screen 1-to-1 marker pair (openTriage + raiseTriage)
    Keep [wounded Medic (30 HP)] + [disabled Medic (0x400 · target=wounded)] at head of unit list
    └─ Meeting an assigned wounded Medic first activates the branch that skips taken patients
        │
 ③ Return-to-lookout hook (keepOnCall, 1 byte per frame)
    When a returned Medic settles into Order 3 (Guard Player), flip back to Order 175 (Idle Medic)
```

### ① Flipping Player Type during creation to attach a guard record
→ Concept card: [Unit linked lists and free pool](../../concepts/unit-lists.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

Creating a [Terran Medic](ref:dat-units-34) for a separate computer slot and transferring it to a human strips its AI link during ownership change. Instead, `createOnCall()` temporarily writes `1` (Computer) into the human player's own [Player Type](ref:player-08) byte (`0x57EEE8 + 36 * player`) strictly around `CreateUnit`, then writes `2` back immediately.
- The Medic belongs to the human player from birth while creation treats the slot as a computer and attaches an [AI Data](ref:cunit-134) guard record.
- With that record, the Medic scans the owner's [Next Player Unit](ref:cunit-6c) list instead of a 160 px circle, walks out to heal wounded infantry, and returns to its creation post via [Script (Computer)](ref:dat-orders-156), [Guard (Computer)](ref:dat-orders-160) and [Return To Base (Computer)](ref:dat-orders-163).

```eps
function createOnCall(player, loc) {
    const kind = PLAYER_KIND + 36 * player;            // Player Type (1=Computer, 2=Human)
    var u = dwread(NEXT_UNIT);
    var before = bread(kind);
    bwrite(kind, 1);                                   // Computer only during CreateUnit
    CreateUnit(1, UID_MEDIC, loc, player);             // human owner kept + AI Data attached
    bwrite(kind, before);                              // restore Human immediately
    return u;
}

function keepOnCall(u) {
    if (isAlive(u) == 0 || getUid(u) != UID_MEDIC) return 0;
    if (getOrder(u) != ORDER_STAND) return 0;          // returned Medic dropped to Order 3
    bwrite(u + 0x4D, ORDER_LOOKOUT);                   // restore Order 175 (Idle Medic)
    return 1;
}
```

### ② Keeping an off-screen marker pair for 1-to-1 triage
→ Concept card: [Current order](../../concepts/current-order.md)

To keep multiple long-range Medics from swarming the same wounded soldier, the engine needs to enter its taken-patient skip branch, which triggers when it encounters an eligible wounded Medic first in the player's unit list.
- `openTriage()` parks two invincible Medics off-screen: `hurt` with [HP](ref:cunit-08) lowered to `30×256`, and `clerk` with the disabled bit (`0x00000400`) set in [Status Flags](ref:cunit-dc), [Order Target Unit](ref:cunit-5c) pointed at `hurt` and [Main Order ID](ref:cunit-4d) set to [Use Ability (Heal)](ref:dat-orders-176).
- Because newly created units insert at the front of the list, `raiseTriage()` hands `hurt` to P12 and right back so `hurt` stays at the head. Active Medics skip `hurt` (already claimed by `clerk`) and split 1-to-1 across the wounded Marines.

### ③ Restoring lookout order after returning home
Once a human-owned guard-record Medic finishes healing and returns to its creation post, it settles into [Guard (Player)](ref:dat-orders-3) and stops scanning. Calling `keepOnCall()` each frame writes a single byte to return [Main Order ID](ref:cunit-4d) from `3` to [Idle (Medic)](ref:dat-orders-175), keeping the Medics ready for the next ambush.

## Caveats
- **Long-range scanning walks only the Medic owner's own unit list.** Because the AI scan follows [Next Player Unit](ref:cunit-6c) for the Medic's player, distant infantry owned by allied players are not picked up automatically.
- **Park a marker pair, not a lone wounded Medic.** Without `clerk` permanently claiming `hurt`, active Medics either walk off-screen to heal `hurt` or lose duplicate-target filtering; also re-call `raiseTriage()` after spawning new units so `hurt` stays at the head of the list.
- **Per-frame `keepOnCall()` is required for repeat dispatches.** Although the player gives zero clicks or heal orders, skipping the `3 → 175` restore leaves returned Medics idle after their first trip.
- **Watch spell research and multiplayer sync.** Guard-record Medics auto-cast [Use Ability (Restoration)](ref:dat-orders-180) and Optical Flare if researched, so leave both unresearched when not wanted. In multiplayer run `openTriage`, `createOnCall`, `raiseTriage` and `keepOnCall` on the same frame for every player; only `[L]` reads local [Virtual Key Array](ref:eud-596a18) input. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
