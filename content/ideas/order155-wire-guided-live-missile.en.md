# Wire-Guided Missiles Steered Live with Right-Clicks

> Attaching the Yamato fireball and homing splash settings to a Battlecruiser's air weapon and relocating its target beacon with a lock-preserving order lets right-clicks steer a live missile in flight. Pressing Stop cuts guidance so the warhead detonates at the locked point.

![Demo video](result/video.mp4)

## What the video shows
A Battlecruiser sits on the left pad, two overlapping Pylon walls form an S-maze in the middle, and two Sieged Tanks plus six Marines wait on the right. The bottom HUD shows missile state, steering requests (`Turns`), wire cuts (`Cut`) and enemy kills (`Kills`).

- **Round 1 (S-maze strike)**: pressing `[J]` launches the missile, and four right-clicks bend it around both Pylon walls in 90-degree turns. Pressing `[S]` over the enemy squad cuts guidance and detonates a 300-damage splash blast that wipes out all 8 enemies.
- **Round 2 (hairpin U-turn)**: `[L]` resets the arena; after weaving through the maze, the missile feints west above the first wall, pulls a 180-degree mid-air reversal back east into the squad, and clears all 8 enemies on `[S]`.

## Concepts
```
 [J] Launch ── Battlecruiser air weapon (Yamato orb, Behavior 1, Effect 3) fires at airborne beacon
     │
     ▼
 ① Right-click steer ── read Battlecruiser Move/Attack target coords -> run Order 155 on beacon
     │                  Order 155 moves the beacon without clearing the bullet's target pointer
     │                  keeping subunit bit (0x10) on keeps the beacon out of spatial lookup
     ▼
 ② [S] Wire cut ── Tick 1: in-place Order 155 with 0x10 cleared re-indexes the beacon
                   Tick 2: re-set 0x10 and call MoveUnit -> evacuates beacon + clears bullet target pointer
                   -> missile flies to the locked coordinates and detonates on arrival or timeout
```

### ① Isolating the guidance beacon and configuring the homing orb
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md) · [Unit status and advanced flags](../../concepts/unit-flags.md)

[Terran Beacon](ref:dat-units-195) is turned into an airborne non-building unit with [Units.dat - Building Dimensions](ref:eud-662860) `0x0`, [Units.dat - Unit Dimensions](ref:eud-6617c8) `1x1`, [Units.dat - Elevation Level](ref:eud-663150) `18` and [Units.dat - Sight Range](ref:eud-663238) `0`. Its [Sprites.dat - Image](ref:eud-666160) is swapped to the non-clickable blinking red [Nuke Target Dot](ref:dat-images-233).
- Right after spawning, setting flyer (`0x04`) and subunit (`0x10`) in [Units.dat - Advanced Flags](ref:eud-664080) and calling `MoveUnit` strips the beacon from spatial lookup so it never blocks units, accepts clicks or draws auto-fire.
- The Battlecruiser's [Units.dat - Ground Weapon](ref:eud-6636b8) is cleared (`130`) so right-clicking ground enemies issues Move orders. Its air weapon [ATA Laser Battery (Normal)](ref:dat-weapons-20) takes Yamato graphics (`158`) in [Weapons.dat - Graphics](ref:eud-656ca8), [Weapons.dat - Behavior](ref:eud-656670) `1` (homing), [Weapons.dat - Effect](ref:eud-6566f8) `3` (enemy splash), [Weapons.dat - Damage Amount](ref:eud-656eb0) `300` and [Weapons.dat - Remove After](ref:eud-657040) `255`, paired with [Flingy.dat - Top Speed](ref:eud-6c9ef8) `1280` and [Flingy.dat - Turn Radius](ref:eud-6c9e20) `20`.

```eps
function steerBeaconOrder155(beacon, tx, ty) {
    dwwrite(U_FLAGS + 195 * 4, 0x14);   // keep flyer + subunit bits (unindexed)
    dwwrite(U_PLACE_BOX + 195 * 4, 0);  // 0x0 placement box
    wwrite(beacon + 0x58, tx);          // Order Target X/Y
    wwrite(beacon + 0x5A, ty);
    dwwrite(beacon + 0x5C, 0);
    bwrite(beacon + 0x4E, 0);
    bwrite(beacon + 0x4D, 155);         // Unknown CTF COP 2
}
```

### ② Real-time right-click steering — moving the target without dropping lock
→ Concept card: [Current order](../../concepts/current-order.md)

On the launch tick only, the beacon's invincibility bit in [Status Flags](ref:cunit-dc) is cleared and the Battlecruiser receives [Attack Unit (Normal)](ref:dat-orders-10). Once [Bullet Pool In-Use Count](ref:eud-64debc) registers the shot, the beacon turns invincible again and the Battlecruiser stays pinned with [Air Weapon Cooldown](ref:cunit-56) `120` and [Hold Position (Normal)](ref:dat-orders-107).
- Whenever a right-click switches the Battlecruiser's [Main Order ID](ref:cunit-4d) to [Ignore (Normal)](ref:dat-orders-6) or [Attack Unit (Normal)](ref:dat-orders-10) on another unit, the script reads [Order Target X](ref:cunit-58) and [Order Target Y](ref:cunit-5a) (or [Order Target Unit](ref:cunit-5c)'s position), clamps them to the arena (`X 744–1304, Y 812–1012`), and runs Order 155 ([Unknown CTF COP 2](ref:dat-orders-155)) on the beacon.
- Order 155 relocates the beacon without calling bullet-target cleanup, so the live projectile turns toward the new spot on the next tick. On that next tick, follow-up [CTF COP (Initialize)](ref:dat-orders-153) is overwritten with [Nothing 2 (Normal)](ref:dat-orders-23) and [Button Set](ref:cunit-94) is reset to `228` so no CTF flag spawns.

### ③ Two-tick wire cut — locking the impact point with `MoveUnit`
Pressing `[S]` puts the Battlecruiser into [Stop](ref:dat-orders-1) or [Guard (Normal)](ref:dat-orders-2) and starts a two-frame cut sequence.
- **Tick 1**: an in-place Order 155 with bit `0x10` cleared re-inserts the beacon into spatial lookup while keeping the missile locked on.
- **Tick 2**: after clearing [Main Order State](ref:cunit-4e) and re-enabling `0x10`, `MoveUnit` finds the beacon, moves it off-screen, and clears the missile's target pointer. The projectile flies on to that locked destination and detonates on arrival or timeout.

```eps
function executeMoveUnitWireCut(beacon, owner, locAll, locCorner) {
    finishBeaconOrder155(beacon);        // clear Order 153 -> Order 23
    dwwrite(U_FLAGS + 195 * 4, 0x14);    // skip spatial re-index after move
    MoveUnit(1, 195, owner, locAll, locCorner);
}
```

## Caveats
- **This fires an air weapon, not the stock Yamato Gun spell.** The Battlecruiser's air weapon carries the Yamato orb graphics and homing splash data, which is why its ground weapon is cleared so right-clicks on ground enemies still register as move targets.
- **Cutting the wire does not explode the bullet instantly where it floats.** Clearing the target pointer locks the missile onto the beacon's last coordinates; detonation happens when the missile reaches that point or its lifetime expires.
- **The guidance beacon is unindexed, not invisible.** It reports `Bring == 0` and cannot be clicked, yet its blinking red laser dot remains visible on screen as an aiming marker.
- **Global tables affect all Battlecruisers, beacons and Yamato graphics.** Call `restoreStockTables()` afterwards if other units on the map rely on stock rows.
- **All controls stay synchronized in multiplayer.** `[J]` and `[L]` travel through spare [Player Alliances](ref:game-e544) command bits, while steering and stopping use standard Battlecruiser orders. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
