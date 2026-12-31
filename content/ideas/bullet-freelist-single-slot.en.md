# A Map Where Every Shot Shares One Bullet Slot

> Writing 0 to both the free bullet list head and tail at startup before any projectile exists makes the engine rebuild the bullet pool with a single slot. Until one projectile finishes exploding and returns that slot, every other shot that needs a bullet fires blanks.

![Demo video](result/video.mp4)

## What the video shows
On flat Jungle grass, 5 red Photon Cannons (P1) and 5 blue Photon Cannons (P2) face off across a 6–8 tile lane. Above them, an orange Battlecruiser (P3) and a white Battlecruiser (P4) wait `512` pixels apart, allied to the lower pair so there is no cross-fire. The bottom HUD shows the active mode, live bullet count (`Active Bullets: 0/1` or `1/1`), and lower cannon hits.

- **`[J]` 5v5 Photon Ping-Pong (Act 1)**: all 10 Photon Cannons fire non-stop, yet only a single blue photon orb ever crosses the lane at a time. Cannons refill HP and shields on hit (without invincibility) so every impact burst stays visible.
- **`[K]` Upper Yamato Lock (Act 2 → Act 3)**: the upper-left Battlecruiser charges and fires one slow (`5.33 px/tick`) red Yamato blast across `512` pixels. For roughly 4 seconds until it detonates, all 10 lower cannons cycle animations and cooldowns while landing `0` shots (`Arena Hits: +0`). The instant Yamato finishes exploding and frees the slot, Act 3 opens and blue orbs immediately resume below.
- **`[L]` Reset**: rebuilds Act 1 without touching the free bullet list head and tail again.

## Concepts
```
 ① Zero free list at start ── while 0 bullets exist, write Free Bullet List Head = 0 & Tail = 0 (once)
     │                        free-list rebuild walks N = 0 links and allocates N + 1 = 1 slot
     ▼
 ② Exclusive 1-slot lock   ── the first live projectile holds the lone slot through its death animation
     │                        other attacks needing a bullet fail silently (animation & cooldown still run)
     ▼
 ③ Return on death end     ── once the projectile's sprite vanishes, the slot returns to the free list
                              the next firing unit claims it immediately
```

### ① Collapsing the free bullet list — allocating `N + 1 = 1` slot
→ Concept card: [Unit linked lists and free pool](../../concepts/unit-lists.md)

Normally the game supports up to 100 concurrent projectiles. Writing `0` to both [Free Bullet List Head](ref:eud-64eed8) and [Free Bullet List Tail](ref:eud-64eedc) once at match start (`onPluginStart`), before any bullet has been created, causes the engine's free-list rebuild to walk `N = 0` links.
- Because the rebuild always allocates `N + 1` entries in its separate array, the entire match receives exactly `1` shared 112-byte bullet slot.
- This write must happen only once per match while `0` bullets exist. `initSingleBulletSlot()` guards it with `committed` so `[L]` Reset never runs it a second time.

```eps
const FREE_BULLET_HEAD = 0x64EED8;   // Free Bullet List Head
const FREE_BULLET_TAIL = 0x64EEDC;   // Free Bullet List Tail
const BULLET_COUNT     = 0x64DEBC;   // Bullet Pool In-Use Count

var committed;

function initSingleBulletSlot() {
    if (committed != 0) return 0;    // strictly once at startup
    committed = 1;
    dwwrite(FREE_BULLET_HEAD, 0);    // zero both head and tail so the engine
    dwwrite(FREE_BULLET_TAIL, 0);    // rebuilds a 0 + 1 = 1-slot bullet array
    return 1;
}
```

### ② Slot contention and silent blanks
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

Once the single slot is occupied, [Bullet Pool In-Use Count](ref:eud-64debc) reads `1`. Any other attack or ability that tries to allocate a new projectile from the bullet pool gets `0` back and fails silently.
- Blocked Photon Cannons still play their firing animation and enter [Ground Weapon Cooldown](ref:cunit-55), but spawn no orb and deal no damage.
- Occupancy covers launch, flight, arrival and the projectile's death animation. Only after its image finishes and vanishes does the slot return to the free list for the next shooter.

### ③ Staging the slow Yamato lock
- On the upper lane, Yamato Gun (weapon `30`, flingy `158`, Order 113 [Use Ability (Yamato Gun)](ref:dat-orders-113)) has [Weapons.dat - Maximum Range](ref:eud-657470) set to `560` and [Flingy.dat - Top Speed](ref:eud-6c9ef8) lowered to `1365` (`1365/256 ≈ 5.33` px/tick), so the `512`-pixel flight plus detonation locks the lone slot for ~4 seconds (~`96` frames).
- Yamato charges for 44 frames before spawning its blast. From `chargeAge >= 18`, `tickUpper()` nudges the lower cannons' cooldown to `4` so any active orb clears by tick `38`. Once [Bullet Pool In-Use Count](ref:eud-64debc) drops to `0` and climbs back to `1` at launch, the stage treats that `0 → 1` transition as Yamato taking the slot, releases the lower cannons, and retries if the lock ends before 60 frames (using the in-use count transition rather than reading a projectile type field).

```eps
// From charge tick 18, hold lower cannons so the lone slot empties by tick 38 before Yamato fires
if (chargeAge >= 18) nudgeCannonsCooldown();
if (chargeAge >= 38) {
    if (curBullets == 0) sawFreeSlot = 1;
    else if (sawFreeSlot != 0) {     // 0 -> 1 transition: Yamato claimed the slot
        upperState = 3; yamatoLocked = 1;
        act2LockFrames = 0; act2LowerHits = 0;
        return;
    }
}
```

## Caveats
- **Write the free-list head and tail strictly once at startup with 0 active bullets.** Rewriting `0` while projectiles exist corrupts active bullet tracking, so guard it across every scene reset.
- **Only attacks and spells that allocate from the bullet pool contend for the slot.** Melee strikes and non-projectile effects are unaffected; projectile weapons like Photon Cannons and Yamato Gun compete directly for the single slot.
- **The slot stays locked through the projectile's death animation.** Even after impact, the slot is not freed until the explosion sprite finishes and is reclaimed.
- **Keep initialization and hotkey switching synced.** The demo routes local [Virtual Key Array](ref:eud-596a18) `[J]`/`[K]`/`[L]` input through alliance packets so every multiplayer client runs on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
