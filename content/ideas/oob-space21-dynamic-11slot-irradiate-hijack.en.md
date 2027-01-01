# A Relay Unit That Irradiates and Seizes 11 Units at Once

> Giving one non-transport relay unit a transport space of 21 makes 11 ordinary integer fields inside it read as a passenger list. Swapping any 11 units on the map into it each tick drives simultaneous remote Irradiate through fog and bunkers, a one-tick seizure of 11 units, and a tool that zeroes 2 bytes.

![Demo video](result/video.mp4)

## What the video shows
- Eight Hydralisks on screen, a Marine inside an enemy Bunker and two Marines more than 2,400 pixels away in unexplored black fog, 11 units in all, are irradiated at once. Clearing slot 0 alone stops the damage on just that Hydralisk.
- Clicking the relay unit is fine, and one `GiveUnits` on it brings over 11 units to P1 in one tick: 3 enemy buildings, an Ultralisk, Archon and Battlecruiser made invincible, and 5 combat units. Destroying the relay leaves all 11 alive.
- After the Bunker's first passenger slot is zeroed, destroying the Bunker leaves the Marine inside alive. The matrix timer of a Marine under Defensive Matrix is zeroed too.

## Concepts
```
 Relay unit T (transport space 21)
   Loaded Unit Index 1-10  (+0xB0-+0xC3)  always 0 → skipped
   11 shared fields        (+0xC4-+0xD9)  → read as 11 passenger handles   ← ② write any unit each tick
        │
        │ stock code that walks the passenger list walks all 11
        ├─▶ ③ Remote Irradiate  S (loaded bit + Connected Unit = T) → 11 units damaged, no distance check
        ├─▶ ④ GiveUnits(T)      → ownership of 11 moves with no building or invincibility filter
        │      (status panel picture and transport death only look at 8 slots → safe to click and destroy)
        │
 ⑤ 2-byte zero writer ── the passenger release loop writes 0 where its search ends
```

### ① Transport space 21 — 11 ordinary fields become a passenger list
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md)

Code that walks the passenger list reads 2-byte handles from [Loaded Unit Index 1](ref:cunit-b0) for as many slots as [Units.dat - Transport Space Provided](ref:eud-660988), quietly skipping slots that are `0`.
- A non-transport unit always has `0` in passenger slots 0-9 (`+0xB0`-`+0xC3`). Give it a transport space of `21` and the walk goes on to slots 10-20.
- Those 11 slots are the 22 bytes from [Building - Addon Building Type](ref:cunit-c4) through [Carrier/Reaver - In Hangar Count](ref:cunit-c8), [Scarab/Interceptor - Outside Hangar](ref:cunit-cc), [Resource - Resource Count](ref:cunit-d0), [Silo - Ready](ref:cunit-d4) and [Resource - Resource Group](ref:cunit-d8). A Carrier or Reaver counts the units in its hangar. Each Scarab or Interceptor has a separate flag that reads `1` outside the hangar and `0` inside. The relay (Civilian `15`) normally leaves these shared fields unused.
- Nothing is actually loaded and no unit is recreated. Only the field values change, binding different units each tick.

### ② Writing handles — briefly swap the type in the same tick
→ Concept card: [Temporary unit type swap](../../concepts/type-swap.md)

At the 1,700-unit limit, each slot holds the handle `(slotIndex + 1) | ((uniq & 0x1F) << 11)`. Here `slotIndex` is the unit's zero-based slot index and `uniq` is its [Uniqueness Identifier](ref:cunit-a5). Writing `0` frees that slot immediately. These shared fields accept raw integers without a pointer check if, within the same tick, [Unit Type](ref:cunit-64) is briefly switched to a type that uses that field as an integer (building `109`, worker `7`, Hatchery `131`, resource `176`).

```eps
var gateUid = UID_DEPOT;
if (slotIdx <= 3)      gateUid = UID_DEPOT;    // +0xC4..+0xCB  Supply Depot (109)
else if (slotIdx <= 5) gateUid = UID_SCV;      // +0xCC..+0xCF  SCV (7)
else if (slotIdx <= 9) gateUid = UID_HATCHERY; // +0xD0..+0xD7  Hatchery (131)
else                   gateUid = UID_MINERAL;  // +0xD8..+0xD9  Mineral Field (176)
const origUid = wread(relayT + 0x64);
wwrite(relayT + 0x64, gateUid);                // briefly swap Unit Type
wwrite(relayT + 0xC4 + slotIdx * 2, handle);   // write the handle
wwrite(relayT + 0x64, origUid);                // restore in the same tick
```

- Never put the relay itself, or any unit with a transport space above 0 (transports, other relays), into a slot. `KillUnitAt`, `RemoveUnitAt`, `SetInvincibility` and `MoveLocation` keep following passengers in an endless loop and overflow the stack.

### ③ Remote Irradiate — 11 units at once, no distance or vision check
→ Concept card: [Status timers and disable checks](../../concepts/status-timers.md)

When an irradiated unit is loaded in a transport ([Status Flags](ref:cunit-dc) `0x40`), Irradiate processing skips its 32-pixel proximity check entirely and goes straight to the passenger list of the transport its [Connected Unit](ref:cunit-80) points to, damaging biological units there.
- So turn on `0x40` on a firing relay S, set its [Connected Unit](ref:cunit-80) to T and its [Irradiate Timer](ref:cunit-118) to `250`, and every unit bound to T's 11 slots is hit every 8 frames, whether beyond unexplored black fog or inside an enemy Bunker.
- [Irradiated By](ref:cunit-11c) and [Irradiate Player ID](ref:cunit-120) set the attacking unit and player credited with kills.

```eps
dwwrite(emitterS + 0xDC, dwread(emitterS + 0xDC) | FLAG_IN_TRANSPORT); // Status Flags |= 0x40
dwwrite(emitterS + 0x80, relayT);          // Connected Unit = T
dwwrite(emitterS + 0x11C, attackerU);      // Irradiated By
bwrite(emitterS + 0x120, attackerPlayer);  // Irradiate Player ID
bwrite(emitterS + 0x118, duration);        // Irradiate Timer (250)
```

### ④ One-tick seizure — hand over one relay and 11 units follow
`GiveUnits` uses the same passenger list walk. Transferring just T moves every target bound to its 11 slots in one tick, with no building or invincibility filter.
- The status panel's loaded-unit pictures and transport death handling, however, only look at 8 slots. T's first 8 slots are always 0, so clicking or destroying a T with transport space 21 causes no crash and no chain death of the 11.

### ⑤ 2-byte zero writer — uses where the release loop ends
When a sacrificial dummy with loaded bit `0x40` dies and reaches the unit removal step next tick, the engine searches the unit its [Connected Unit](ref:cunit-80) points to, from `+0xB0` for as many slots as the transport space, for the dummy's handle. If the loop ends without finding it, it writes a 2-byte `0` at the index where it stopped (the transport space value).
- So briefly set the target type's [Units.dat - Transport Space Provided](ref:eud-660988) to `(byte offset − 0xB0) / 2` and kill the dummy: exactly 2 bytes at an even offset between `+0xB0` and `+0x14E` of the target are zeroed.
- It can clear fields EUD cannot write directly, such as [Loaded Unit Index 1](ref:cunit-b0). The demo clears a Bunker's first passenger slot (transport space `0`) so the passenger survives when the Bunker is destroyed, and also clears 2 bytes from [Matrix Timer](ref:cunit-114) (transport space `50`). The matrix timer is a field you can write directly anyway; the matrix's 250 absorption HP is separate, in [Matrix Damage Absorption](ref:cunit-112).
- Turn off the dummy's invincibility before killing it. Restore the transport space value after the unit removal step has passed (the demo does it 2 ticks later).

## Caveats
- **Block circular links.** Filter out the relay itself and any unit with transport space above 0 before writing a slot. When the relay falls inside a location, `KillUnitAt`, `RemoveUnitAt`, `SetInvincibility` and `MoveLocation` also act on distant units in the 11 slots if their unit type and player match.
- **Disarm the firing relay S before removing it.** Before removing S, zero its [Irradiate Timer](ref:cunit-118) and [Connected Unit](ref:cunit-80) and turn off the `0x40` bit. Left on, the transport release path misbehaves. S must be a living unit that is not a building and not burrowed.
- **Never set the Irradiate weapon's cooldown to 0.** Keep [Weapons.dat - Cooldown](ref:eud-656fb8) of the Irradiate weapon (`34`) at 1 or more.
- **Transport space is shared by the whole map.** [Units.dat - Transport Space Provided](ref:eud-660988) applies to the whole type, so set aside one non-transport type your map does not use (such as Civilian `15`) for relays. Always restore the target type's value changed by the 2-byte zero writer.
