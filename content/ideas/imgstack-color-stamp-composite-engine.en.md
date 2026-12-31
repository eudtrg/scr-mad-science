# A Nine-Ship Fleet Built on a Single Unit

> Expands the free image list to 600 map cells and combines a color stamp with twelve self-casts to build a nine-ship fleet and glowing pads on one Battlecruiser. One `MoveUnit` flies the whole formation, and one palette byte recolors its team trim together.

![Demo video](result/video.mp4)

## What the video shows
In open space, a single unit turns into a nine-ship fleet, followed by two racial fleets gliding past each other. The bottom HUD shows the unit count, planned image count (`Images on it`), and the active palette color bytes.

- **`[J]` One unit**: a plain Battlecruiser swaps into a nine-ship fleet (145 planned images), spins in place, detaches from the active list, and glides in a smooth figure-8 via `MoveUnit` while cycling 12 rainbow hues.
- **`[K]` Two units**: pre-assembled Protoss (Scout host, 158 planned images) and Zerg (Mutalisk host, 134 planned images) fleets glide across each other with independent color bytes.
- **`[L]` Remove + rebuild**: clears the current fleet with one `RemoveUnit` and reassembles the next race's fleet at center screen.

## Concepts
```
 ① Expand image pool ── point the free image list to a 600-node array inside map memory
     │
 ② Color stamp       ── unlink finished map sprites (owners 18, 19, 24, 25) from the free list
     │                  when a vanishing body (250) clears the sprite pointer, wear the stamp and morph (Order 42)
     ▼
 ③ 12-cast tree      ── hide bridge images with the cloaked hide flag; 12 self-casts (Order 119) place 9 ships + 9 pads
     │
 ④ One-line control  ── 1 palette byte shifts visible team trim · MoveUnit moves all · RemoveUnit clears all
```

### ① Expanding the image pool and stamping a dedicated color slot
→ Concept card: [Unit linked lists and free pool](../../concepts/unit-lists.md) · [Images and iscript](../../concepts/iscript.md)

Keeping three fleets on screen takes hundreds of image nodes. At startup, linking `600` 64-byte nodes into a doubly linked list and writing its ends into [First Image Pointer](ref:eud-57eb68) and [Last Image Pointer](ref:eud-57eb70) asks the engine to replace the free image list with a 600-node pool.
- Four pre-placed map sprites (`367`) carry out-of-range sprite [Player ID](ref:csprite-0a) bytes `18, 19, 24, 25`. Once each finishes playing and enters the free sprite list, unlinking it from its neighbors reserves it as a permanent color stamp.
- Each host (`12`, `70`, `43`) spawns with script `250` (`wait 2`, `end`). On the frame [Sprite](ref:cunit-0c) turns `0`, it equips its stamp with [Units.dat - Construction Animation](ref:eud-6610b0) `0`, its own type in [Build Queue 1](ref:cunit-98), [Build Queue Slot](ref:cunit-a4) `0`, and Order 42 ([Unit Morph](ref:dat-orders-42), [Main Order State](ref:cunit-4e) `2`, [Order Signal](ref:cunit-4f) `4`).
- The reborn sprite inherits the stamp's owner byte (`18..25`), and subtracting `1` balances [Completed Unit Counts Table](ref:game-5cf4).

```eps
function wearStamp(f) {
    var u = host[f];
    hideAll();
    script(HOST_BODY[f], BODY);                    // body script 156 (anim 21 -> imgol 139)
    bwrite(IMG_FULL + HOST_BODY[f], 1);
    keepBirth = dwread(BIRTH_IMG + HOST_TYPE[f] * 4);
    dwwrite(BIRTH_IMG + HOST_TYPE[f] * 4, 0);      // skip construction animation
    dwwrite(u + 0x0C, stampPtr[f]);                // equip color stamp (owner 18..25)
    wwrite(u + 0x98, HOST_TYPE[f]); bwrite(u + 0xA4, 0);
    bwrite(u + 0x4E, 2); bwrite(u + 0x4F, bread(u + 0x4F) | 4);
    bwrite(u + 0x4D, 42);                          // Order 42: reborn as its own type
}
```

### ② Twelve-cast image tree — hidden bridge images reach all nine berths
Right after rebirth, the host sets the cloaked bit (`0x100`) in [Status Flags](ref:cunit-dc) while keeping draw mode `0` on its main image. Every newly attached image with [Images.dat - Draw If Cloaked](ref:eud-667718) set to `0` receives the shared SD/HD image hidden flag (`0x40`) and stays invisible, while goal images with `1` render in full opaque color.
- Animation `21` of body script `156` attaches image `139` at `(0, 0)`. Borrowing Order 119 ([Use Ability (Dark Swarm)](ref:dat-orders-119)) with [Orders.dat - Use Weapon Targeting](ref:eud-664b00) `0`, [Orders.dat - Animation](ref:eud-664d40) `21`, and [Orders.dat - Energy Technology](ref:eud-664e00) `44` lets the host cast at its own feet `12` times.
- Before each cast, [Images.dat - Iscript ID](ref:eud-66ec48) on `139` and subsequent IDs is mapped to stock branch scripts: `333` reaches three corners (`(-126,-77)`, `(126,77)`, `(-126,77)`), `151` steps `+42` Y, `84` steps `+7` Y, and `337` attaches the next ID at `0` offset. Because image offsets are signed 8-bit bytes, stepping down wraps at `256` to reach positions above the body.
- By cast plan, the Terran fleet totals `145` images (`218`/`939` ships, `356`/`357` pads, hidden bridges), Protoss `158`, and Zerg `134` (`437` total), restoring all borrowed rows afterward.

```eps
function attach(f) {
    var u = host[f];
    plan(f, done[f]);                              // configure branch scripts & visible goal
    var here = dwread(u + 0x28);                   // match move/target coords in one dword
    dwwrite(u + 0x10, here); dwwrite(u + 0x18, here);
    dwwrite(u + 0x1C, here); dwwrite(u + 0x58, here);
    bwrite(u + 0x20, bread(u + 0x20) & 0xF5);      // clear busy bit from previous cast
    dwwrite(u + 0x5C, 0); bwrite(u + 0x4E, 0);
    bwrite(u + 0x54, 0); bwrite(u + 0x57, 0); bwrite(u + 0x85, 0);
    bwrite(u + 0x4D, CAST);                        // Order 119: replay anim 21
}
```

### ③ Unified team-color shifting and one-line move and removal
- **Shared team trim**: visible goal images read the parent sprite's [Player ID](ref:csprite-0a), so writing 1 palette byte at `8 * owner` in [Unit Color Table](ref:game-2c86) shifts all visible team-color areas together while bridges stay hidden and non-team pixels stay unchanged.
- **Single-call move and removal**: `MoveUnit` moves host and sprite together (Scene 1 unlinks [Previous Unit](ref:cunit-00) and [Next Unit](ref:cunit-04) to glide smoothly off the active list), and `RemoveUnit` triggers the sprite's image reclamation loop in one step.

## Caveats
- **Keep one host per unit type when using `RemoveUnit`.** `RemoveUnit(HOST_TYPE[f], P1)` removes every P1 unit of that type, so assign distinct host types (`12`, `70`, `43`) per fleet or narrow removal with `RemoveUnitAt`.
- **Seal the color stamps before spawning any unit.** If units or effects spawn before the four stamp sprites are unlinked from the free list, the engine reuses those slots and wipes their custom owner bytes.
- **Never call `MoveUnit` during a cast tick.** `MoveUnit` resets the current order, so wait until the Order `119` cast finishes and [Main Order ID](ref:cunit-4d) returns to [Guard (Normal)](ref:dat-orders-2) before moving the host.
- **Keep table edits and pool swaps in synced code.** The demo's `[J]`/`[K]`/`[L]` keys read local [Virtual Key Array](ref:eud-596a18) for single-player testing; in multiplayer, run assembly, movement and removal on the same frame for every player. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
