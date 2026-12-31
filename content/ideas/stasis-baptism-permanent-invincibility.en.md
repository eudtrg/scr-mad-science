# Units That Keep Invincibility After Stasis Field Thaws

> Turning on a unit type's invincible trait flag after units spawn leaves them mortal, yet causes Stasis Field's natural thaw to skip clearing their runtime invincibility bit. Restoring the trait flag right after thaw leaves the thawed squad invincible against incoming blasts.

![Demo video](result/video.mp4)

## What the video shows
Six stock Marines (4 front, 2 back) stand on the left, mirrored on the right by six Jim Raynor Marines whose HP (`40`) and armor (`0`) match a Marine. The bottom HUD tracks each phase, surviving front squads and how many of the three right-lane enemies (Siege Tank, High Templar, Ghost) fall.

- **Stage 1 (mortal check before Stasis)**: right after both squads spawn, the invincible trait bit is enabled only on Raynor's unit type. Enemy Siege Tanks blow up both 2-unit back rows, proving already-spawned units stay mortal.
- **Stage 2 (Stasis baptism, Storm and Nuke)**: twin Arbiters freeze both 4-unit front squads, and both squads' Stasis timers are trimmed equally to `12` so natural thaw completes briskly. Enemy Ghosts paint twin Nuclear Strikes; right after simultaneous thaw, the trait bit is restored to `0`, and twin Psionic Storms and Nuclear Missiles land together.
- **Stage 3 (survival and counterattack)**: the left squad is wiped out (`0/4`), while all four right-side units walk out at full 40 HP, push through a second Storm and clear all three right-lane enemies. `[J]` reruns and `[L]` resets to standby.

## Concepts
```
 ① Spawn mortal ── Units.dat invincible trait (0x20000000) = 0 -> runtime invincibility (0x04000000) = 0
     │
     ▼ Flip trait bit once after spawn (armStasisBaptism)
 ② Trait bit on ── Units.dat[type] |= 0x20000000 (already-spawned units remain mortal)
     │
     ▼ Arbiter casts Stasis Field
 ③ Frozen       ── engine sets Status Flags |= 0x04000000 (temporary invincibility) & Stasis Timer
     │
     ▼ Stasis Timer expires naturally to 0
 ④ Thaw branch  ── engine checks Units.dat[type] & 0x20000000
                   0 (Left): clears runtime invincibility bit -> wakes mortal
                   1 (Right): skips clearing the bit -> wakes still invincible
     │
     ▼ Restore trait bit once right after thaw (disarmStasisBaptism)
 ⑤ Trait off    ── Units.dat[type] &= ~0x20000000 -> future spawns and HP bars return to stock
```

### ① Spawn vs thaw — when the engine checks the unit-type trait bit
→ Concept card: [Status timers and disable checks](../../concepts/status-timers.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

Actual combat invincibility is stored per unit in bit `0x04000000` of [Status Flags](ref:cunit-dc). The unit-type invincible bit (`0x20000000`) in [Units.dat - Advanced Flags](ref:eud-664080) is consulted in two places: when copying initial flags at unit creation, and when [Use Ability (Stasis Field)](ref:dat-orders-147) expires.
- Enabling `0x20000000` on a unit type after units already exist leaves their runtime flags untouched, so they keep taking full damage.
- When Stasis freezes them, the engine sets runtime bit `0x04000000`. When [Stasis Timer](ref:cunit-119) counts down to `0`, the thaw routine clears `0x04000000` only if `0x20000000` is clear in the type table.
- Leaving the type bit set across thaw therefore keeps invincibility active on thawed units without ever writing directly to individual unit status flags.

```eps
const UNIT_TRAIT_FLAGS = 0x664080;   // Units.dat - Advanced Flags (4B per unit type)
const TRAIT_INVINCIBLE = 0x20000000; // unit-type invincible trait bit

function armStasisBaptism(uid) {     // call once after mortal units spawn
    var addr = UNIT_TRAIT_FLAGS + uid * 4;
    dwwrite(addr, dwread(addr) | TRAIT_INVINCIBLE);
}

function disarmStasisBaptism(uid) {  // call once right after thaw to restore stock
    var addr = UNIT_TRAIT_FLAGS + uid * 4;
    dwwrite(addr, dwread(addr) & 0xDFFFFFFF);
}
```

### ② Separating the control group and restoring stock flags
Left uses [Terran Marine](ref:dat-units-0) and right uses [Jim Raynor (Marine)](ref:dat-units-20) so the trait bit affects only the right lane. At boot, [Units.dat - Max HP](ref:eud-662350) (`40`) and [Units.dat - Armor](ref:eud-65fec8) (`0`) are matched to a stock Marine for identical pre-thaw durability.
- Calling `disarmStasisBaptism(20)` right after thaw returns the type table to stock while leaving the runtime `0x04000000` bit intact on the thawed units.
- When [Use Ability (Psionic Storm)](ref:dat-orders-142) ([Psi Storm](ref:dat-weapons-84)) and [Nuclear Missile](ref:dat-weapons-31) overlap on both squads immediately afterwards, all four left units die while all four right units stay at full `40` HP.

```eps
// Check whether runtime invincibility (0x04000000) survived natural thaw (Stasis Timer == 0)
function hasPermanentInvincibility(u) {
    if (!isAliveUnit(u) || bread(u + 0x119) != 0) return 0;
    if ((dwread(u + 0xDC) & 0x04000000) != 0) return 1;
    return 0;
}
```

## Caveats
- **The retained invincibility can still be removed later.** It persists after thaw until cleared, and once the type trait bit is restored to `0`, a standard `SetInvincibility(Disable)` trigger or flag clear removes it normally.
- **Units spawned while the trait bit is on start invincible immediately.** Always enable `armStasisBaptism()` only after the target units exist, and call `disarmStasisBaptism()` right after thaw.
- **Every unit sharing the same type ID shares the trait table row.** Use a separate unit ID for the control group as this stage does with Marine (`0`) and Raynor (`20`), noting that Raynor keeps his own counterattack weapon.
- **Timers are shortened for demo pacing.** Stock Stasis (`131`) is applied and trimmed to `12` on both lanes so engine expiry runs quickly; the HUD's survivor count is separate from the full-HP and post-thaw invincibility counters.
- **Multiplayer-safe with synced input.** The demo relays `[J]` and `[L]` through spare [Player Alliances](ref:game-e544) command packets so all clients run identically. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
