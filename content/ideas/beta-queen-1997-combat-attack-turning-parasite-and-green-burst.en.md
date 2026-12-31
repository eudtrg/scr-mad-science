# Armed Queens Firing 32-Direction Parasites

> Combines the retail Queen's dormant attack animations and fire sound, the Parasite projectile's locked turning flag, and the unused 10-frame ring explosion. Normally spell-only Queens fire 32-direction Parasite volleys at ground and air targets alongside Ensnare and Spawn Broodlings.

![Demo video](result/video.mp4)

## What the video shows
On bright snow, teal P1 Queens face orange P2 mechanical and Protoss forces across three scenes. Enemy weapon cooldowns are pinned to `100` so the Queen's fire sound (`ZQuFir00.wav`) and projectile arcs stand out cleanly. The bottom HUD shows the active mode and kill count (`Kills`).

- **`[H]` Stock vs Beta**: 5 Queens face 4 Siege Tanks and 1 Nexus for 1.4 seconds (`34` ticks) under unarmed stock rules, dealing `0` damage. Once patched, they fire `ZQuFir00.wav` volleys of 32-direction Parasites with ring bursts across 7 tiles to clear all 5 targets.
- **`[J]` Turns 0 vs 32-Dir**: 6 central Queens engage a 10-unit compass ring (5 ground, 5 air). For the first 2.5 seconds (`60` ticks), `Graphics Turns` stays `0` (fixed North) so every Parasite glides sideways facing 12 o'clock; flipping it to `1` mid-fight unlocks full 32-direction turning.
- **`[K]` Spells & Siege**: 8 outer-ring Queens hold 6–7 tiles out, casting Spawn Broodlings on 2 central Siege Tanks and Ensnare over the garrison while firing converging 32-direction Parasite volleys.

## Concepts
```
 ① Arm Queen + Order 64 state 3 ── wire unused Weapon 45 (Acid Spray) to ground and air slots
     │                             bypass the hardcoded infestation-only gate on Order 10/107 via Order 64 state 3
     ▼
 ② Unlock 32-dir turning (1 B)  ── Image 516 (parasite.grp) Graphics Turns 0 -> 1
     │                             17 source frames + horizontal mirroring produce 32 directions
     ▼
 ③ Ring impact & native spells  ── point impact sprite 365 to stock image 425 (explo2.grp)
                                   Ensnare and Spawn Broodlings share flingy 167 and inherit the new speed and art
```

### ① Waking the Queen's attack animations — bypassing the infestation gate with Order 64 state 3
→ Concept card: [Current order](../../concepts/current-order.md) · [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

The retail Queen (`45`) sets both [Units.dat - Ground Weapon](ref:eud-6636b8) and [Units.dat - Air Weapon](ref:eud-6616e0) to `130` (none), yet all four ground/air attack animations and its `ZQuFir00.wav` sound call remain intact in her iscript.
- Configure unused weapon `45` (Acid Spray) with Parasite flingy `167` ([Weapons.dat - Graphics](ref:eud-656ca8)), air-and-ground flags `3` ([Weapons.dat - Target Flags](ref:eud-657998)), range `256` ([Weapons.dat - Maximum Range](ref:eud-657470)), homing behavior `1` ([Weapons.dat - Behavior](ref:eud-656670)), normal hit effect `1` ([Weapons.dat - Effect](ref:eud-6566f8)), damage `30` ([Weapons.dat - Damage Amount](ref:eud-656eb0)), and cooldown `14` ([Weapons.dat - Cooldown](ref:eud-656fb8)), then wire it to Queen's ground and air weapons ([Units.dat - Max Hits (Ground)](ref:eud-6645e0) and [Units.dat - Max Hits (Air)](ref:eud-65fc18) `1`).
- Standard [Attack Unit (Normal)](ref:dat-orders-10) and [Hold Position (Normal)](ref:dat-orders-107) contain a hardcoded Queen check that rejects every target except damaged Command Centers, even after updating [Units.dat - Attack Unit Order](ref:eud-663320) and [Units.dat - Right-click Action](ref:eud-662098).
- Issuing Order 64 ([Move&Attack (Interceptor)](ref:dat-orders-64)) pinned at [Main Order State](ref:cunit-4e) `3` bypasses that branch on genuine Queens. When a target dies and flips the Queen to [Return To Parent (Interceptor)](ref:dat-orders-69), `guardCarrierlessQueen()` catches it back to [Hold Position (Normal)](ref:dat-orders-107), while capping [Flingy Top Speed](ref:cunit-34) to `16` keeps her turning in place at 6–8 tiles.

```eps
function orderQueenAttack(u, target) {
    if (!isAlive(u) || !isAlive(target)) return;
    dwwrite(u + 0x34, QUEEN_HOVER_SPEED);          // hover speed 16: standoff turning in place
    dwwrite(u + 0x38, 0);
    wwrite(u + 0x58, wread(target + 0x28));        // set target coords & unit pointer
    wwrite(u + 0x5A, wread(target + 0x2A));
    dwwrite(u + 0x5C, target);
    bwrite(u + 0x4E, 3);                           // pin state 3 (firing state)
    bwrite(u + 0x54, 0); bwrite(u + 0x85, 0);
    bwrite(u + 0x4D, ORD_INTERCEPT);               // Order 64: bypasses Queen-only gate
}
```

### ② One-byte 32-direction turning and the `explo2.grp` impact ring
→ Concept card: [Images and iscript](../../concepts/iscript.md)

The retail Parasite projectile (`516`, `bullet\parasite.grp`) ships with `17` directional source frames, but [Images.dat - Graphics Turns](ref:eud-66e860) is `0`, locking every shot to frame `0` (North).
- Setting that single byte to `1` lets the engine combine the `17` frames with horizontal mirroring for 32-direction rotation. Flipping `0 → 1` live in scene `[J]` turns every Parasite in mid-flight nose-first along its heading.
- Pointing impact sprite `365`'s [Sprites.dat - Image](ref:eud-666160) from stock `512` to `425` (`explo2.grp`, a 10-frame ring burst) replaces the stock hit flash with a green hollow ring on impact.

```eps
function setParasiteTurns(enable) {
    if (saved == 0) init();
    var v = (enable != 0) ? 1 : 0;
    bwrite(IMG_TURNS + IMG_PARASITE, v);           // 0 = fixed North, 1 = 32-dir turning
    turnsEnabled = v;
}
```

### ③ Coexisting with stock spells on the shared projectile row
- In scene `[K]`, Queens receive `200` [Energy](ref:cunit-a2) and cast stock Order 121 ([Use Ability (Spawn Broodling)](ref:dat-orders-121)) and Order 146 ([Use Ability (Ensnare)](ref:dat-orders-146)) while other Queens fire weapon `45`.
- For clear arcs, [Flingy.dat - Top Speed](ref:eud-6c9ef8) on flingy `167` drops from `8533` to `1400` (~`5.5` px/tick); because Ensnare and Spawn Broodlings share flingy `167` and impact `365`, both spells inherit the slower turning art and ring burst.
- `restoreStock()` writes back every saved Queen, weapon `45`, flingy, sprite and image cell.

## Caveats
- **Standard Attack and Hold orders still hit the Queen's infestation check.** Manual right-click or Attack-Move orders will not fire weapon `45`; route attacks into Order `64` state `3` and guard against Order `69` whenever a target dies.
- **Flingy `167` and image `516` are shared with Queen spells.** Changing speed, turning or impact sprite `365` changes Parasite, Ensnare and Spawn Broodlings projectiles together.
- **Cap Queen hover speed to prevent Interceptor-style swooping.** Order `64` uses Interceptor flight logic, so lowering [Flingy.dat - Top Speed](ref:eud-6c9ef8) on flingy `13` and unit top speed keeps Queens holding formation at range.
- **Run DAT swaps and order overrides in synced code.** The demo relays local [Virtual Key Array](ref:eud-596a18) `[H]`/`[J]`/`[K]` presses via alliance packets so every multiplayer client switches on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
