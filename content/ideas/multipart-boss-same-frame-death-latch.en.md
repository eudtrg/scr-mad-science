# A Six-Part Boss Whose Broken Parts Freeze

> Stacks 316 images onto six flying units of one player to assemble a six-color raid boss. Unlinking a part from the active list on the exact frame its HP hits 0 blocks death processing, freezing it in charred trim without rocks while Marines retarget the next live part.

![Demo video](result/video.mp4)

## What the video shows
On bright Desert terrain, a six-part boss (left and right wings, left and right turrets, front shield, central core) hovers on the right above 18 Marines on Hold Position. On the left sits a comparison wing assembled the same way without the death latch, facing 5 Marines. The bottom HUD counts remaining boss parts (`Parts left: N of 6`).

- **Left comparison wing**: dying normally triggers death animations on bridge images that have none, throwing stray rocks. For a clear view, the stage hides 5 blast images for 1 frame and unlinks the dying unit 2 frames later so the rocks stay visible.
- **Right six-part boss**: parts unlock in `0→2→4→3→1→5` order. Each destroyed part explodes and freezes in its final pose, its team-color areas darkening to desert palette index `168`. The Hold-Position Marines abandon the invincible wreck and shift fire to the next live part.
- **Staggered exit**: 22 frames after the core latches, all six boss parts vanish in staggered explosions without spawning rocks. The left comparison wreck remains on screen.

## Concepts
```
 ① 6-part build       ── 600-node image pool + 7 color stamps (owners 18..36) + Order 119 casts (316 images)
     │
 ② Same-frame latch   ── lethal hit sets HP == 0 & Main Order ID == 0; actual death waits for next tick
     │                   triggers unlink from active list + Invincible + HP 1 + Order 23 + charred tint (168)
     ▼
 ③ Retarget & exit    ── Hold Marines (Order 107) drop the invincible wreck and pick the next live part
                         after all 6 latch, RemoveUnitAt clears every part in sequence with no death anim
```

### ① Assembling a six-color boss on one player's six flying units
→ Concept card: [Images and iscript](../../concepts/iscript.md)

All six boss parts belong to P2 (`28`×2, `29`×2, `70`, `88`, plus one extra `28` for the left comparison).
- At startup, `600` linked 64-byte cells replace [First Image Pointer](ref:eud-57eb68) and [Last Image Pointer](ref:eud-57eb70), while seven map sprites (`367`, sprite [Player ID](ref:csprite-0a) `18, 19, 24, 25, 30, 31, 36`) are unlinked from the free list as color stamps.
- Each part spawns with vanishing script `250` (`wait 2`, `end`). On the frame its [Sprite](ref:cunit-0c) hits `0`, it equips its color stamp and runs Order 42 ([Unit Morph](ref:dat-orders-42)) with [Units.dat - Construction Animation](ref:eud-6610b0) zeroed and [Completed Unit Counts Table](ref:game-5cf4) decremented by `1`.
- Setting cloaked (`0x100`) in [Status Flags](ref:cunit-dc) with [Images.dat - Draw If Cloaked](ref:eud-667718) `0`/`1` keeps bridge images hidden while repeated casts of Order 119 ([Use Ability (Dark Swarm)](ref:dat-orders-119), [Orders.dat - Animation](ref:eud-664d40) `21`) build `316` total images across the six boss parts. Once complete, cloaking clears, [Visibility Status](ref:cunit-e4) is set to `0xFFFFFFFF`, and [Flingy Top Speed](ref:cunit-34) is zeroed so every part holds position.

### ② Same-frame death latch — detaching before the death tick runs
→ Concept card: [Unit linked lists and free pool](../../concepts/unit-lists.md)

If an image-stacked unit dies normally, the engine sends the death animation to every child image, and bridge images with no death script throw rocks. The same-frame death latch intercepts that transition before it runs.
- A lethal shot sets [HP](ref:cunit-08) to `0` and [Main Order ID](ref:cunit-4d) to `0` ([Die](ref:dat-orders-0)) immediately, but actual death processing runs on the next tick's active-list walk.
- Running between those two ticks, `stepLatch()` catches `HP == 0 && Main Order ID == 0` and unlinks the unit from [First Unit Pointer](ref:eud-628430), [Previous Unit](ref:cunit-00) and [Next Unit](ref:cunit-04).
- It then sets invincibility (`0x04000000`) in [Status Flags](ref:cunit-dc), restores HP to `1` (`256`), changes the order to [Nothing 2 (Normal)](ref:dat-orders-23), and writes palette `168` to the part's slot in [Unit Color Table](ref:game-2c86). Team-color trim turns near-black (non-team armor details remain), and facing ([Current Direction 1](ref:cunit-21)) and position lock in place.

```eps
function stepLatch(p) {
    if (state[p] != ALIVE) return 0;
    var u = unit[p];
    if (dwread(u + 0x08) != 0 || bread(u + 0x4D) != 0) return 0; // catch lethal hit before death tick
    if (unlink(u) == 0) return 0;                        // detach from active list
    dwwrite(u + 0xDC, dwread(u + 0xDC) | INVINCIBLE);    // invincible: drops out of enemy targeting
    dwwrite(u + 0x08, 256);                              // restore 1 HP
    bwrite(u + 0x4D, NOTHING);                           // Order 23: cancel Die order
    paint(p, BURNT);                                     // darken team-color trim to desert index 168
    state[p] = WRECK; latches += 1;
    return 1;
}
```

### ③ Automatic retargeting and rock-free staggered exit
- **Hold-Position retargeting**: the 18 Marines run Order 107 ([Hold Position (Normal)](ref:dat-orders-107)) to pick targets autonomously. Once a part becomes an invincible wreck, Marines reject [Order Target Unit](ref:cunit-5c) and acquire the next open living part after the hold search timer ticks (all 18 switch off the first wreck after 8 frames). The stage removes invincibility in `0→2→4→3→1→5` order once the previous part drops under 70 HP or latches.
- **Deathless removal**: 22 frames after the sixth part latches, `stepFinale()` fires Battlecruiser blasts every 4–10 frames and calls `RemoveUnitAt` on each boss part. `RemoveUnitAt` reclaims the sprite and all attached images without running death animations, clearing all six parts cleanly.

```eps
function clearPart(p) {
    if (unit[p] == 0) return;
    if (state[p] == ALIVE || state[p] == WRECK) {
        boxAt(LOC_FROM, homeX[p], homeY[p], 2);
        RemoveUnitAt(1, kind[p], LOC_FROM, P2);          // reclaim all images with no death anim
    }
    state[p] = GONE; unit[p] = 0;
}
```

## Caveats
- **The tail unit of the active list cannot be unlinked.** `unlink()` rejects any unit whose [Next Unit](ref:cunit-04) is `0`, so keep an off-screen invulnerable anchor (such as a Supply Depot) holding the tail.
- **Charred tint affects only team-color pixels.** Palette index `168` in [Unit Color Table](ref:game-2c86) is near-black in the Desert tileset, while non-team hull colors remain visible.
- **Hold retargeting follows the hold search timer.** Guns do not snap away on the same frame invincibility is set; they shift to the next attackable part once the search timer fires (8 frames on the first wreck).
- **Run assembly, latching and removal in synced code.** Active-list links and [Images.dat - Iscript ID](ref:eud-66ec48)/[Images.dat - Drawing Function](ref:eud-669e28) writes are shared simulation state and must execute on the same frame on every client. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
