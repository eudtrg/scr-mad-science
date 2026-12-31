# Phantom Power Grid Cloned From an Enemy Pylon

> Clearing a single Building flag byte on the Pylon lets a High Templar cast Hallucination on an enemy Pylon. The two blue hallucinated Pylons power your own dark Protoss base until a single EMP wipes them out and plunges the base back into blackout.

![Demo video](result/video.mp4)

## What the video shows
On the left control side, 3 blue Photon Cannons and 1 Gateway sit unpowered beside a red enemy Pylon. On the right experiment side, 4 blue Photon Cannons, 1 Gateway and 1 blue High Templar sit beside another red enemy Pylon. The bottom HUD shows hallucinated Pylon count, powered buildings on the right (`/5`) and enemy kills.

- **Act 1 (unpowered contrast)**: both bases start dark because the Pylons belong to Red, and the right Cannons stay silent as red Zergling scouts walk up.
- **Act 2 (phantom power and defense)**: the High Templar casts Hallucination on the red Pylon, spawning 2 blue hallucinated Pylons that power all 5 right buildings (`5/5`). The awakened Cannons wipe out an incoming red wave (4 Zealots and 1 Dragoon) while the Gateway warps in a live Zealot. The left base stays dark.
- `[K]` **EMP blackout**: a red Science Vessel fires one EMP Shockwave at the midpoint of the two hallucinated Pylons. Both vanish and power recalculation plunges all 5 right buildings back into blackout, while the original red Pylon survives.
- `[J]` / `[L]` **Run / Reset**: restores the stock Building bit, rebuilds the desert arena and restarts the sequence.

## Concepts
```
 ① 1-byte patch ── clear Building bit (0x01 → 0x00) in Pylon's (156) Advanced Flags low byte
     │
     ▼ (High Templar casts Hallucination before invincibility is added to the red Pylon)
 ② 2 hallucinated Pylons spawn ── owned by caster (P1) · Hallucination (0x40000000) + Completed set
     │
     ▼
 ③ Psi provider registration ── Order 164 (Script PSI Provider) links them with no hallucination check
     │                          → powers all 5 buildings owned by the same player (P1)
     ▼ ([K] EMP Shockwave hits)
 ④ Hallucinations vanish ── EMP removes both clones → power recalculation sets Unpowered (0x400) again
```

### ① Clearing the 1-byte Building bit and casting order
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md) · [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

[Protoss Pylon](ref:dat-units-156) has stock value `0x44000001` in [Units.dat - Advanced Flags](ref:eud-664080). Clearing only bit `0x01` in the lowest byte removes the Building check while leaving every other attribute intact.
- [Hallucination](ref:dat-techdata-20) (cost 100) checks more than the Building bit: it also rejects Interceptors (`73`), invulnerable or stasised targets, insufficient energy and out-of-range targets.
- Therefore, real Pylons are placed first under stock `0x01`, then bit `0x01` is cleared and [Use Ability (Hallucination)](ref:dat-orders-148) is cast before making the enemy Pylon invulnerable. Invincibility is added only afterward so friendly Cannons focus on the assault wave.

```eps
const PYLON_ADV_LOW = 0x6642F0; // Units.dat Advanced Flags [156] lowest byte
const BIT_BUILDING  = 0x01;

function enablePhantomPylon() {
    if (saved == 0) init();
    bwrite(PYLON_ADV_LOW, origLowByte & (0xFF - BIT_BUILDING)); // 0x01 -> 0x00
}
function restoreStock() {
    if (saved == 0) init();
    bwrite(PYLON_ADV_LOW, origLowByte);
}
```

### ② The Protoss psi list never filters out hallucinations
When Hallucination succeeds, the engine spawns up to two caster-owned copies of [Protoss Pylon](ref:dat-units-156) with the hallucination bit ([Status Flags](ref:cunit-dc) `0x40000000`) and completed bit (`0x01`) set, then starts their default order.
- [Script (PSI Provider)](ref:dat-orders-164) registers the new Pylons into the global psi provider list without testing whether they are hallucinations.
- On the next power pass, those two hallucinated Pylons power every Protoss structure in range that shares the caster's [Player ID](ref:cunit-4c). The unpowered bit ([Status Flags](ref:cunit-dc) `0x00000400`) clears on all 4 Photon Cannons and the Gateway, restoring firing and Zealot training.

### ③ EMP removal and power-grid blackout
When the enemy Science Vessel fires [Use Ability (EMP Shockwave)](ref:dat-orders-122) at the midpoint between the two hallucinated Pylons, EMP immediately kills both hallucinations and unlinks them from the provider list.
- Power recalculation then finds zero P1 providers, sets the unpowered bit again across all 5 right buildings, and freezes both the Cannons and the Gateway's second Zealot.
- The original enemy Pylon sits inside the EMP radius and loses its shields, yet survives because invincibility was applied after cloning.

```eps
function isUnpowered(u) {
    if (!isAlive(u)) return 0;
    if ((dwread(u + 0xDC) & FLAG_UNPOWERED) != 0) return 1; // 0x00000400
    return 0;
}
function isHallucination(u) {
    if (!isAlive(u)) return 0;
    if ((dwread(u + 0xDC) & FLAG_HALLUC) != 0) return 1;    // 0x40000000
    return 0;
}
```

## Caveats
- **Restore the Building bit (`0x01`) whenever spawning or removing real Pylons.** [Units.dat - Advanced Flags](ref:eud-664080) is shared by all players, and placing real Pylons with bit `0x01` cleared breaks normal building placement.
- **Power flows only to structures with the same owner as the caster.** Cloning a Pylon does not power an allied player's Protoss buildings.
- **Hallucination timer expiration triggers the same blackout.** Even without EMP, losing the hallucinations to timeout or damage unlinks them and turns off the base on the next power pass.
- **Invincibility prevents death, not EMP shield drain.** The surviving original Pylon still loses shields if caught inside the EMP blast radius.
- **The grid patch itself is 1 byte, while demo pacing uses helper writes.** The stage configures tech availability ([SC Technologies Available (0-23)](ref:game-dd34), [SC Technologies Researched (0-23)](ref:game-de54)), trims the first Zealot's [Unit beingBuilt](ref:cunit-ec) [Remaining Build Time](ref:cunit-ac) to `64`, tunes enemy wave HP and syncs `[J]`/`[K]`/`[L]`/`[O]` over [Player Alliances](ref:game-e544). → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
