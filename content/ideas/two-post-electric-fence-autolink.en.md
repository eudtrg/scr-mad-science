# Two-Post Electric Fence That Shuts Off Automatically

> Linking two Photon Cannons to fire Lurker spines at each other creates a lightning barrier that damages crossing enemies while sparing same-player units. When one post is destroyed, the engine clears its partner's target pointer and the fence shuts off on its own.

![Demo video](result/video.mp4)

## What the video shows
Two blue Photon Cannons stand diagonally across a sand road and are linked once on tick 4. The bottom HUD shows fence status alongside kill and pass-through counts.

- `[J]` **Stock shot contrast**: the posts keep their original cannon shot, hitting only each other while all 8 red Zerglings run straight across untouched.
- `[K]` **Electric fence**: switching to Lurker spines with lightning bolts runs a crackling beam between the posts. All 8 red Zerglings die on the line, while 4 same-player (P1) blue Marines walk through with zero damage. Once 4 enemy Siege Tanks destroy the lower post, the partner stops firing on its own and the second wave of 8 Zerglings crosses safely. `[L]` resets the active scene.

## Concepts
```
 setup() once ── Cannon Ground Weapon = Lurker Spines (109) · Target Flags = Non-Building (0x0013) · Spine -> Storm bolt (551)
     │
     ▼ linkPosts(a, b) once ── compute heading + match range + assign Order 11 (Attack In Range) to each other
 ① Fire without self-harm ── normal attack checks valid target, ground domain and weapon; Non-Building applies in splash
     │                       -> posts fire continuously at each other yet deal 0 damage to either building
     ▼
 ② Line damage filter     ── spine splash skips same-owner non-target units (P1 Marines); crossing enemies (P2) take hits
     │
     ▼ One post falls
 ③ Automatic shutoff      ── engine zeroes surviving post's Order Target Unit -> 0 further shots, Order 23 in 5-8 ticks
                             existing ground lightning bolts finish their 11-frame script (380) and disappear
```

### ① Splitting attack start from splash checks — posts fire without hurting each other
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md) · [Current order](../../concepts/current-order.md)

[Protoss Photon Cannon](ref:dat-units-162)'s [Units.dat - Ground Weapon](ref:eud-6636b8) is switched to [Subterranean Spines](ref:dat-weapons-109) with [Weapons.dat - Target Flags](ref:eud-657998) set to Non-Building (`0x0013`), [Weapons.dat - Cooldown](ref:eud-656fb8) `9` and [Weapons.dat - Attack Angle](ref:eud-656990) `4`. All three cannon idle entries—[Units.dat - Computer Init Action](ref:eud-662ea0), [Units.dat - Human Init Action](ref:eud-662268) and [Units.dat - Idle Order](ref:eud-664898)—are set to [Nothing 2 (Normal)](ref:dat-orders-23).
- Order 11 ([Attack In Range](ref:dat-orders-11)) validates target status, ground/air domain and weapon presence, while the Non-Building flag (`0x10`) is enforced later in the splash-damage pass. Both cannons therefore stay locked on each other's [Order Target Unit](ref:cunit-5c) while taking zero damage.
- Because a cannon's turn speed is `0`, `linkPosts()` computes the exact `atan2` heading into [Current Direction 1](ref:cunit-21) on both posts and sets [Weapons.dat - Maximum Range](ref:eud-657470) to their distance minus the 20-pixel overshoot.

```eps
function aimPost(u, partner, heading) {
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xF7FFFFFF); // disable auto-retarget
    bwrite(u + 0x21, heading);                         // set post heading directly
    dwwrite(u + 0x5C, partner);                        // lock onto partner post
    bwrite(u + 0x4E, 0);
    bwrite(u + 0x4D, 11);                              // Attack In Range
}
```

### ② Lightning trail swap and automatic shutoff — zero upkeep after linking
→ Concept card: [Images and iscript](../../concepts/iscript.md)

The ground spine sprite [Subterranean Spines](ref:dat-sprites-511) replaces its [Sprites.dat - Image](ref:eud-666160) with the six-frame lightning graphic [Psionic Storm Part2](ref:dat-images-551), and assigns stock spine script `380` (11 frames total) to [Images.dat - Iscript ID](ref:eud-66ec48) so every bolt vanishes cleanly on its own.
- The Lurker spine splash callback skips units that share the shooter's owner (aside from the direct target). The 4 P1 Marines walk through unharmed, while the 8 P2 Zerglings take repeated 20-damage hits and die.
- Once one post is destroyed, the engine zeroes the partner's [Order Target Unit](ref:cunit-5c): no further shots fire, [Main Order ID](ref:cunit-4d) settles back to [Nothing 2 (Normal)](ref:dat-orders-23) 5–8 frames later, and remaining bolts fade out automatically.

```eps
function setup() {
    bwrite(0x6636B8 + 162, 109);          // Photon Cannon Ground Weapon = Subterranean Spines
    wwrite(0x657998 + 109 * 2, 0x0013);   // Target Flags = Non-Building (spares posts)
    wwrite(0x666160 + 511 * 2, 551);      // Spine Sprite Image -> Psionic Storm Part2
    dwwrite(0x66EC48 + 551 * 4, 380);     // bind 11-frame auto-ending script to bolt image
}
```

## Caveats
- **Allies owned by other players are not spared automatically.** The spine splash filter checks only exact owner match, so only units owned by the posts' own player cross safely; enemy kills also depend on spine damage (`20`), HP and crossing speed.
- **Range, weapon and graphic settings are global.** Modifying [Weapons.dat - Maximum Range](ref:eud-657470), cooldown and spine art affects every Photon Cannon and Lurker on the map and ties every fence pair to one fixed span.
- **Posts must belong to a human player with auto-target cleared in [Status Flags](ref:cunit-dc).** Heading and range are matched for this diagonal layout at link time; shutoff needs no upkeep triggers, though the demo stage runs its own wave and HUD loop.
- **In multiplayer every player calls `setup()` and `linkPosts()` on the same frame.** The demo's `[J]`, `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
