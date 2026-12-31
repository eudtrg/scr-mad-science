# Artillery Fire That Frames a Third Party

> Sets the bunker-occupant flag and connected unit on a Siege Tank's chassis while leaving its turret clean. Enemy squads hit by the shells mistake the linked third-party unit for the attacker and charge in the opposite direction.

![Demo video](result/video.mp4)

## What the video shows
Two identical horizontal lanes stand side by side: a red Siege Tank on the left, 6 blue Zealots in the center, and 2 yellow Ultralisks on the right, spaced past the `96`-pixel auto-acquisition range. Isolated player triples (P1/P2/P3 top, P4/P5/P6 bottom) prevent cross-lane interference. The bottom HUD shows both tanks' HP and the combined HP lost by the two bottom Ultralisks (`Scapegoat Dmg`).

- **Standby (1.5s)**: both tanks hold fire for `36` ticks while Zealots and Ultralisks remain idle out of range.
- **Combat and result**: both tanks fire at once. On the top stock lane, all 6 blue Zealots rush left and destroy the red Siege Tank (`0` HP). On the bottom framed lane, all 6 blue Zealots charge right into the yellow Ultralisks instead, leaving the bottom red Siege Tank untouched at `150` HP as it shells the brawl.
- **`[J]` Run / `[L]` Reset**: `[J]` replays the standoff and duel; `[L]` disarms the link and resets to standby.

## Concepts
```
 ① One-time chassis setup ── Siege Tank (30) body: Status Flags |= 0x20 (InBuilding) · Connected Unit = Ultralisk
     │                       turret subunit (31) flags stay clean -> fires safely with no bunker overlay lookup
     ▼
 ② Bullet owner recorded  ── turret (31) fires weapon 27; engine stores parent chassis (30) as bullet source
     │
     ▼
 ③ Hit-reaction redirect  ── on hit, attacker's 0x20 bit swaps apparent attacker to Connected Unit (third party)
                             sets victim's Auto-Target + broadcasts to eligible same-owner teammates within +/-96 px
```

### ① Setting the bunker flag on the chassis alone — safe turret fire with redirected blame
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

When infantry fire from inside a Bunker, victims retaliate against the Bunker ([Connected Unit](ref:cunit-80)) instead of the hidden passenger. Putting `0x20` on an ordinary unit makes the attack path read bunker muzzle-offset tables on the linked unit, which breaks if that unit is not a Bunker.
- A Siege Mode Tank (`30`) separates its hull from its firing turret ([Sub Unit](ref:cunit-70) `31`, ground weapon `27`, range `64..384`, damage `70`).
- `armScapegoat()` writes the third-party Ultralisk into the hull's [Connected Unit](ref:cunit-80) and sets `0x20` (in building) in the hull's [Status Flags](ref:cunit-dc), leaving turret `31`'s flags completely untouched.
- Firing and hit reaction inspect different objects: the turret has `0x20` off so it fires normally without touching bunker overlays, while projectile creation records the parent chassis (`30`) as the bullet's attacker.

```eps
const FLAG_IN_BUILDING       = 0x00000020;
const CLEAR_IN_BUILDING_MASK = 0xFFFFFFDF;

function armScapegoat(tankBody, scapegoat) {
    if (!isAliveUnit(tankBody) || !isAliveUnit(scapegoat)) return 0;
    var turret = dwread(tankBody + 0x70);          // confirm turret exists; leave turret flags clean
    if (turret == 0) return 0;
    dwwrite(tankBody + 0x80, scapegoat);           // Connected Unit = framed third party
    dwwrite(tankBody + 0xDC, dwread(tankBody + 0xDC) | FLAG_IN_BUILDING); // 0x20 on hull only
    return 1;
}
```

### ② Retaliation swap and same-owner broadcast rules
When a shell hits a center Zealot, the hit-reaction routine checks bit `0x20` on the recorded attacker (the tank hull) and replaces the attacker with [Connected Unit](ref:cunit-80) — the yellow Ultralisk on the right.
- Provided the scapegoat is hostile to the victim and satisfies target-acquisition rules, it is written to the victim's [Auto-Target Unit](ref:cunit-7c).
- When the victim carries no Computer AI ([AI Data](ref:cunit-134) `== 0`), the engine scans `±96` pixels around the victim and propagates the retaliation candidate to **same-owner teammates** that pass eligibility checks (armed, non-worker, unburrowed, valid target-replacement rules). The demo sets P2–P6 [Player Type](ref:player-08) to Human (`2`) and packs all 6 Zealots into a `52×24` block so the first hit sends the entire squad east.

### ③ One-time redirection vs live pointer protection
The retaliation redirect itself needs no per-frame loop once `armScapegoat()` runs. In sustained combat, however, the linked target can die, so the stage's `guardScapegoatPointer()` watches the primary Ultralisk's [HP](ref:cunit-08) each frame.
- Once the primary Ultralisk drops below `40` HP (`10240`), the stage swaps [Connected Unit](ref:cunit-80) to the backup Ultralisk, and when the backup also drops below `40` HP or the round ends, `disarmScapegoat()` clears both `0x20` and the pointer to `0`.

```eps
function disarmScapegoat(tankBody) {
    if (tankBody == 0) return 0;
    if (dwread(tankBody + 0x0C) != 0) {
        dwwrite(tankBody + 0xDC, dwread(tankBody + 0xDC) & CLEAR_IN_BUILDING_MASK);
        dwwrite(tankBody + 0x80, 0);               // clear link before death or reset
    }
    return 1;
}
```

## Caveats
- **Always swap or disarm the link before the scapegoat dies.** Call `disarmScapegoat()` below a safe HP threshold or before removing units so [Connected Unit](ref:cunit-80) never points at a reclaimed slot.
- **The scapegoat must be an eligible enemy of the victim.** Allied or untargetable units are rejected, and the `±96`-pixel broadcast notifies only eligible teammates belonging to the victim's own player.
- **Computer Guard AI changes acquisition range.** To rely on human hit-reaction and the `±96`-pixel broadcast, set the defending player's [Player Type](ref:player-08) to Human (`2`) before spawning.
- **Write status flags and links in synced code.** The demo relays local [Virtual Key Array](ref:eud-596a18) `[J]`/`[L]` input over alliance packets so every multiplayer client runs on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
