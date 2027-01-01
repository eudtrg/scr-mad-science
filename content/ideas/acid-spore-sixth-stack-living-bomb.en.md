# Six-Spore Self-Destruct and Corpse-Spread Ensnare

> Rewrites status overlay scripts so the afflicted unit casts the weapon tied to its current order on the spot. In Act 1 a Battlecruiser at six Acid Spores self-destructs 62 frames later and wipes out nearby Mutalisks, and in Act 2 every ensnared Ultralisk bursts Ensnare from its corpse to chain through four neighbors.

![Demo video](result/video.mp4)

## What the video shows
Act 1 compares the six-spore delayed self-destruct side by side, and Act 2 shows Ensnare jumping from each corpse to its neighbor in a chain.

- **Act 1 (`[J]` 6 spores · `[K]` 5 spores)**: Both sides hold a Battlecruiser with Defensive Matrix, six Mutalisks and three Devourers (HUD: spores, HP, Mutalisks). On `[J]`, both Battlecruisers hit six spores; the left sits on an unlinked order and lives, while the right self-destructs 62 frames later despite 497 HP and 85 Matrix, wiping its six zero-spore Mutalisks. On `[K]`, firing stops at five spores and all live.
- **Act 2 (`[J]` corpse spell OFF · `[K]` ON)**: Six Ultralisks line up on sand (the first five 80 px apart, the last gap 130 px). A Queen has already ensnared the first Ultralisk off-screen. A Battlecruiser shoots each infected host in turn. On `[J]`, the empty Die weapon slot stops the spread. On `[K]`, each corpse releases Ensnare 49 frames after death. The spell spreads four times, then falls short of the sixth Ultralisk.

## Concepts
```
 Status overlay (6-spore / Ensnare) ── swap Images.dat - Iscript ID into a fuse
        │
        ├─ ① Act 1 (living unit self-destructs)
        │    Reaches 6 spores → top-tier overlay attaches → spawns secondary overlay after 18 frames
        │    → charges 44 frames (62 total) → casts weapon 55 on the victim's current order
        │    → suicide weapon kills caster regardless of HP/Matrix + deals area splash
        │
        └─ ② Act 2 (dying unit spreads contagion)
             Ensnare overlay attaches → receives host death notice → spawns overlay over corpse
             → charges and casts weapon 101 (effect 10, Ensnare) on the Die order (0)
             → coats neighbors whose boxes overlap the 128 × 128 px square → repeats on next death
```

### ① Shared principle — turning a status overlay into a fuse
→ Concept card: [Images and iscript](../../concepts/iscript.md) · [Status timers and disable checks](../../concepts/status-timers.md)

Status overlays follow [Images.dat - Iscript ID](ref:eud-66ec48) like normal unit graphics. Routing an overlay into script `314` (`castspell`) makes the host cast the weapon in [Orders.dat - Targeting](ref:eud-665880) for its own [Main Order ID](ref:cunit-4d) on the spot.
- Act 1 fires a self-destruct weapon while the host lives under a normal order; Act 2 fires an Ensnare-effect weapon while the host dies under [Die](ref:dat-orders-0).
- Act 1 writes 19 global table cells once and Act 2 writes 6 cells once; stage triggers handle comparison shots, Battlecruiser follow-up shots and resets.

### ② Act 1 — sixth-spore overlay threshold and delayed self-destruct
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

Devourer hits stack [Acid Spore Count](ref:cunit-126) up to 9 on eligible air units of another player, and the largest spore picture first attaches at six spores.
- Pointing the small, medium and large six-spore overlays to delay script `365` waits 18 frames, spawns fuse overlay `314`, charges 44 frames and casts 62 frames after the sixth hit.
- Seven flyer orders—[Guard (Normal)](ref:dat-orders-2), [Guard (Player)](ref:dat-orders-3), [Ignore (Normal)](ref:dat-orders-6), [Attack Unit (Normal)](ref:dat-orders-10), [Attack Move](ref:dat-orders-14), [Hold Position (Normal)](ref:dat-orders-107) and [Patrol (Normal)](ref:dat-orders-152)—link to [Suicide (Scourge)](ref:dat-weapons-55); the left Battlecruiser holds [Nothing 2 (Normal)](ref:dat-orders-23) and lives.
- The suicide weapon kills its caster regardless of HP or [Matrix Damage Absorption](ref:cunit-112). Setting [Weapons.dat - Effect](ref:eud-6566f8) `2`, [Weapons.dat - Target Flags](ref:eud-657998) `0x43`, [Weapons.dat - Graphics](ref:eud-656ca8) `158`, `112`-px radii ([Weapons.dat - Splash Inner Radius](ref:eud-656888), [Weapons.dat - Splash Middle Radius](ref:eud-6570c8), [Weapons.dat - Splash Outer Radius](ref:eud-657780)) and `150` damage ([Weapons.dat - Damage Amount](ref:eud-656eb0)) also destroys the six allied Mutalisks.

```eps
// Act 1: 3 top-tier spore overlays + secondary fuse + suicide weapon + 7 orders
dwwrite(0x66FBBC, 365); dwwrite(0x66FBCC, 365); dwwrite(0x66FBDC, 365); // 6-spore overlays -> 18-tick delay
dwwrite(0x66FAC4, 314); dwwrite(0x66FAC0, 277);                         // fuse (44-tick charge) + glow
dwwrite(0x656D84, 158); wwrite(0x657A06, 0x43); bwrite(0x65672F, 2);    // weapon 55 graphic, targets, splash
wwrite(0x6568F6, 112);  wwrite(0x657136, 112);  wwrite(0x6577EE, 112);  // inner/mid/outer splash 112 px
wwrite(0x656F1E, 150);                                                  // base damage 150
for (var i = 0; i < 7; i++) bwrite(0x665880 + ORDER_ID[i], 55);         // 7 orders -> weapon 55
```

### ③ Act 2 — death notice and corpse-spread Ensnare
A unit hit by [Use Ability (Ensnare)](ref:dat-orders-146) gains [Ensnare Timer](ref:cunit-116) and a small, medium or large slime overlay. When that host dies, the engine forwards the death animation to every overlay on its body, and script `160` spawns the charging overlay (`314`) over the corpse.
- A dying unit sits on [Die](ref:dat-orders-0). Linking [Disruption Web](ref:dat-weapons-101) to the Die order slot (`0x665880 + 0`) and changing its [Weapons.dat - Effect](ref:eud-6566f8) to `10` (Ensnare) fires an on-the-spot Ensnare burst from the corpse.
- Ensnare checks each unit's bounding box against a 128 × 128 pixel square extending 64 pixels (2 tiles) in each direction from the corpse's center. An Ultralisk's box extends 19 pixels to the left of its center. With the first five spaced 80 pixels apart, the next box starts just 61 pixels from the corpse. Across the final 130-pixel gap, the sixth box starts 111 pixels away, out of reach.

```eps
// Act 2: 3 slime overlays + corpse fuse + Die order weapon + Ensnare effect (6 cells)
dwwrite(0x66F248, 160); dwwrite(0x66F24C, 160); dwwrite(0x66F250, 160); // slime overlays -> spawn on death
dwwrite(0x66F338, 314);                                                 // corpse fuse -> charge & cast
bwrite(0x665880, 101);                                                  // Die order (0) -> on-spot weapon 101
bwrite(0x65675D, 10);                                                   // weapon 101 effect -> Ensnare (10)
```

## Caveats
- **Global tables are shared, so avoid conflicting units.** Act 1 shares cells with Scourges and Dark Archons (and Medics can cleanse spores mid-fuse), while Act 2 shares cells with Scarabs and Disruption Web. Restore all backed-up cells when disabling.
- **Friendly fire and exclusions differ between acts.** Act 1's splash hits friends and foes passing invincibility, target-flag and box-distance checks; Act 2's Ensnare likewise hits friends, allies and foes, skipping only the caster, buildings, invincible and burrowed units.
- **Act 1 depends on the current order, and Act 2 needs combat to kill.** Unpatched orders cast nothing at six spores in Act 1, and Ensnare only slows targets in Act 2, so another attack must finish each infected unit to keep the chain going.
- **In multiplayer, write the tables on the same frame for every player.** Image scripts, orders and weapons are synced state; the demo's `[J]`, `[K]` and `[L]` hotkeys read local keys for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
