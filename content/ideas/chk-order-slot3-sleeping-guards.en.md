# Sleeping Guards That Wake Only When Hit

> Putting the out-of-editor value `3` into a stock `Order` trigger action puts computer guards to sleep with no enemy scanning. Enemies can walk right past them, yet hitting one guard wakes only that nearby pack to fight and then walk back near its posts.

![Demo video](result/video.mp4)

## What the video shows
Red computer (P2) Zealot guards stand across two snow lanes. The bottom HUD shows how many guards in the right front pack (6) and rear pack (4) are still asleep.

- **Left lane (control)**: 6 normal guard Zealots immediately attack and kill the blue SCV as soon as it walks in.
- **Right front and rear packs (experiment)**: 6 front Zealots and 4 rear Zealots received one stock `Order` trigger with value `3`. The blue SCV strolls back and forth right between the 6 front Zealots without taking a scratch.
- **Wake-up and return**: after the SCV leaves, a blue Marine enters and shoots one front Zealot. Only the 6 front Zealots wake up, kill the Marine, and return within 2 px of their original posts while the 4 rear Zealots stay asleep with 0 px of movement.

## Concepts
```
 Stock CHK TRIG Order action (46) ── source + destination set · order value = 3 (editor: 0 Move, 1 Patrol, 2 Attack)
     │
     ▼
 ① Default-case fallback ── value outside 0/1/2 → issues Main Order 23 [Nothing 2 (Normal)]
     │
     ▼
 ② Sleeping idle ── empty order queue never scans for enemies · original guard post stays saved
     │
     ▼ (an attackable enemy hits one front guard)
 ③ Hit retaliation + 1-hop assist ── hit computer Zealot fights back · nearby allies of same owner join (no cascade)
     │
     ▼ (enemy eliminated)
 ④ Return to post ── only the woken pack walks back near its posts · distant rear pack stays asleep
```

### ① `Order` trigger value `3` — issuing `Nothing` with pure CHK
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md) · [Current order](../../concepts/current-order.md)

The stock `Order` trigger action (action `46`) only exposes `0` (Move), `1` (Patrol) and `2` (Attack) in the map editor. Writing **`3`** into that byte in CHK sends the engine's switch statement to its default branch, issuing [Nothing 2 (Normal)](ref:dat-orders-23).
- Both the source location (`Sleeping Guards`) and a valid destination location (`Order Target`) must be filled in, or the action exits early.
- Once an eligible unit (here P2 computer Zealots) receives [Nothing 2 (Normal)](ref:dat-orders-23) in [Main Order ID](ref:cunit-4d) with an empty queue, it stops acquiring enemies on its own.

```eps
// The sleeping mechanic lives in a single Order trigger inside base.scx. tech.eps is read-only.
const SLEEP_ORDER = 23; // Nothing 2 (Normal)

function isAsleep(u) {
    if (isAlive(u) == 0) return 0;
    if (bread(u + U_ORDER) == SLEEP_ORDER) return 1; // Main Order ID == 23
    return 0;
}
```

### ② Hit retaliation and local assist — waking one pack without cascading
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md)

Even on [Nothing 2 (Normal)](ref:dat-orders-23), a computer unit carrying Guard AI enters combat through its damage-reaction path when struck by an enemy it can attack.
- That reaction calls nearby allies of the same [Player ID](ref:cunit-4c) to assist. In the standard campaign branch, the non-building assist search checks a **±96-pixel** square (288 px in another campaign branch) using spatial indexing and unit collision boxes ([Units.dat - Unit Dimensions](ref:eud-6617c8)) alongside owner, attackability and guard-post checks.
- Allies woken by an assist call do not emit a second assist call. Placing the rear pack of 4 outside the assist search box and collision overlap keeps them asleep on [Nothing 2 (Normal)](ref:dat-orders-23) throughout the fight.

```eps
// Detect the first hit from combined HP + shields and measure distance from each guard post
function lifeOf(u) {
    if (isAlive(u) == 0) return 0;
    return hpOf(u) + (dwread(u + U_SHIELD) & 0xFFFFFF) / 256;
}
function distTo(u, x, y) {
    var dx = absDiff(wread(u + U_X), x);
    var dy = absDiff(wread(u + U_Y), y);
    if (dx >= dy) return dx;
    return dy;
}
```

### ③ Returning to posts and putting guards back to sleep
Sleeping guards keep their original guard coordinates. Once the Marine dies, the 6 woken front Zealots walk back near their starting posts.
- If a returning guard gets blocked by teammates and stops early, that stopped spot replaces its guard post. Spacing the 23 px-wide Zealots 48 px apart lets all 6 weave past one another and settle within 2 px of home.
- After returning, they stand in normal guard state; run the same value-`3` `Order` trigger again to put them back to sleep, or issue Patrol/Attack to wake a pack on demand.

## Caveats
- **Always provide both source and destination locations.** Action `46` (`Order`) skips execution if the destination location is empty.
- **Target non-building, single-hull computer units with Guard AI.** Human or neutral units do not wake when hit, and buildings or turreted units like Tanks and Goliaths behave differently.
- **Leave extra margin between separate packs rather than relying on 96 px center distance alone.** Assist recruitment checks a ±96 px (or 288 px) box against unit collision bounds, so give distinct packs generous separation.
- **Keep passing workers moving so they do not auto-retaliate.** An idle SCV can strike a nearby sleeping guard and wake the pack, so the demo chains [Ignore (Normal)](ref:dat-orders-6) move orders continuously.
- **Sleeping itself is a single stock CHK trigger.** The demo preserves the raw `TRIG` via `PRT_SetInliningRate(0)` and uses EUD only to send visitors, run [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0) and count HUD stats.
