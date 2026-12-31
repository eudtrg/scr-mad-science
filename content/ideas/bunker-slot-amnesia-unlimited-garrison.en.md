# A Bunker That Holds 24 Marines

> Bumping a loaded Marine's reuse counter makes a Bunker treat that seat as empty and keep loading more troops. Twenty-four Marines pack into one 4-seat Bunker, all 24 fire from inside, and every Marine escapes alive as the Bunker falls.

![Demo video](result/video.mp4)

## What the video shows
Two arenas sit on bright desert sand. The bottom HUD shows the headcount inside and outside each Bunker, Bunker HP and the scene hotkeys (`[J]`, `[K]`, `[L]`).

- `[J]` **Scene 1 — Zerg rush comparison**: left and right each get one Bunker, 24 Stimmed Marines with +3 attack and a rush of 20 Zerglings followed by 3 Ultralisks and 4 Zerglings. The stock Bunker on the left loads only 4, so the 20 Marines outside are overrun and the Bunker falls. The forgetful Bunker on the right loads all 24, every Marine fires from inside to wipe out the rush, and all 24 step out and form ranks again.
- `[K]` **Scene 2 — Bunker shot down**: twelve enemy Guardians focus-fire a Bunker holding 24 Marines. Once Bunker HP drops to one-third (115) or to/below the previous frame's damage, the 20 forgotten Marines step out first and the 4 listed Marines leave by regular unload or as the Bunker collapses, leaving all 24 alive outside.
- `[L]` **Reset**: rebuilds the active scene from the start.

## Concepts
```
 Bunker's 4 passenger slots ── each holds (unit slot + Marine reuse count) to check capacity
        │
        ▼ Marine finishes boarding (Status Flags 0x40 hidden · Connected Unit = Bunker)
 ① Free seat  ── while more Marines wait, increment boarded Marine's Uniqueness Identifier by 1
        │         └─ Bunker sees an empty seat → next Marine boards (last 4 stay listed)
        ▼
 ② Full salvo ── forgotten Marines still keep Connected Unit and hidden flags, so all 24 fire
        │
        ▼ Bunker HP ≤ 115 or lethal volley ahead / manual unload
 ③ Split exit ── 20 forgotten step out via Order 29 (state 3); 4 listed use regular Unload (111)
```

### ① Bumping the reuse counter so the Bunker forgets a seat
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

A [Terran Bunker](ref:dat-units-125) records passengers in [Loaded Unit Index 1](ref:cunit-b0)–[Loaded Unit Index 4](ref:cunit-b6) as `(unit index + reuse count)` handles. Whenever a new Marine boards, the Bunker counts only slots whose handle still matches the passenger's current reuse count.
- Once a Marine finishes [Move/Enter Transport](ref:dat-orders-92) so [Status Flags](ref:cunit-dc) has the hidden bit (`0x40`) set and [Connected Unit](ref:cunit-80) points at the Bunker, `forget()` increments the Marine's [Uniqueness Identifier](ref:cunit-a5) modulo 32 (`& 0x1F`).
- Because the stored handle no longer matches, the Bunker treats that seat as empty and loads the next Marine. No unit data table byte is modified.
- Once four or fewer Marines remain between listed and waiting troops, forgetting stops. The final four Marines stay on the Bunker's list so the status panel and Unload button keep working for them.

```eps
function forget(m) {                        // bump reuse count -> Bunker treats seat as empty
    bwrite(m + 0xA5, (bread(m + 0xA5) + 1) & 0x1F);
}

function stepOut(m) {                       // place a forgotten Marine on a free tile outside
    dwwrite(m + 0x80, 0);                   // clear Connected Unit
    dwwrite(m + 0xDC, (dwread(m + 0xDC) & ~(FLAG_HIDDEN | FLAG_IN_BUILDING)) | FLAG_NO_BRAKE);
    bwrite(m + 0x97, 0);                    // reset Movement State
    wwrite(m + 0xAC, 0);                    // reset Remaining Build Time
    bwrite(m + 0x4E, 3);                    // Main Order State = 3 (building exit placement)
    bwrite(m + 0x4D, ORD_STEP_OUT);         // Order 29: Infest (Queen)
}
```

### ② Why forgotten Marines keep firing from inside
Firing from inside a Bunker does not scan the Bunker's passenger list. Each Marine tracks its own host through [Connected Unit](ref:cunit-80) and stays in the hidden/in-building state (`0x40`, `0x20`), so the 20 forgotten Marines keep shooting on their own just like normal passengers.
- Each Marine's [Ground Weapon Cooldown](ref:cunit-55) gets a small random `-1..+2` offset per shot, so firing staggers slightly across frames while all 24 Marines fire continuously from inside (up to 22 simultaneously in weapon cooldown).

### ③ Separate exit paths for the 20 forgotten and 4 listed Marines
→ Concept card: [Current order](../../concepts/current-order.md)

The Bunker's [Unload Unit (Transport)](ref:dat-orders-111) order finds only the 4 Marines still on its list. Leaving the other 20 inside would trap them if the Bunker fell, so evacuation uses two paths.
- For the 20 forgotten Marines, `stepOut()` clears `Connected Unit` and the hidden/in-building flags, sets `0x20000`, zeros [Movement State](ref:cunit-97) and [Remaining Build Time](ref:cunit-ac), and sets [Infest (Queen)](ref:dat-orders-29) at [Main Order State](ref:cunit-4e) `3` (the Queen's exit-from-Command-Center placement step) so the engine places each Marine on an open tile.
- For the 4 listed Marines, `evacuate()` issues [Unload Unit (Transport)](ref:dat-orders-111) to the Bunker. In Scene 2, `service()` triggers evacuation as soon as Bunker HP hits `115` or falls at or below the previous frame's damage: the 20 forgotten Marines walk out first, and the 4 listed Marines exit via unload or Bunker destruction so all 24 survive.

## Caveats
- **Always evacuate forgotten Marines before the Bunker dies.** Forgotten passengers are skipped by Bunker death cleanup, so monitor HP every frame and trigger `evacuate()` at one-third HP (115) or ahead of lethal burst damage, and always evacuate before removing the Bunker by trigger.
- **The Unload button alone releases only 4 Marines.** [Unload Unit (Transport)](ref:dat-orders-111) sees only the listed four; pair it with Order 29 state 3 so the forgotten garrison exits as well.
- **Re-issue boarding orders to waiting Marines.** A Marine turned away at the door while seats are briefly full needs `service()` to check [Main Order ID](ref:cunit-4d) and re-write [Order Target X](ref:cunit-58), [Order Target Unit](ref:cunit-5c) and [Move/Enter Transport](ref:dat-orders-92).
- **Respect the crew array cap and keep calls synced.** `tech.eps` allocates a 48-unit array and changes no data tables. `[J]`, `[K]` and `[L]` poll [Virtual Key Array](ref:eud-596a18) locally for single-player viewing; in multiplayer run `service()` and `evacuate()` on the same frame for every player. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
