# An SCV That Steals Gas from an Enemy Assimilator

> Redirects an SCV's order target to an enemy Assimilator while the worker is hidden inside its own Refinery. The SCV steps out at the enemy Assimilator carrying a Protoss gas orb, drains the enemy geyser and deposits the gas at its own base.

![Demo video](result/video.mp4)

## What the video shows
The desert arena is split into mirrored left and right panels, each holding a blue Command Center, a blue Refinery, a red enemy Assimilator (starting at 240 gas) and one blue SCV. The bottom HUD prints `Refused` on the left, `Stolen` on the right, and enemy geyser reserves plus player gas on both sides.

- **Left control panel**: ordering the SCV directly onto the red Assimilator is refused at the door every time, sending it back empty-handed while enemy gas stays at 240 and player gas stays at 0.
- **Right gas heist**: the blue SCV enters its own Refinery, then steps out at the red Assimilator holding a glowing green Protoss gas orb. Returning it to the Command Center drops the enemy Assimilator by 8 per trip (`240 → 200`) and raises player gas (`0 → 40`).
- **Continuous loop**: after each deposit, the SCV automatically walks back to its own Refinery, and each time it hides inside, its exit target switches to the enemy Assimilator again.
- `[L]` **Restart**: respawns both SCVs and resets gas reserves.

## Concepts
```
 Gas-entry phases (Orders 81, 82 and unhidden Order 83) ── owner match required at every gate
        │
        ▼ SCV enters own Refinery normally → hidden wait state (Order 83 · Main Order State 5)
 ① Swap target once    ── write enemy Assimilator into SCV's Order Target Unit
        │
        ▼ after ~37 frames, exit handler runs (entry owner check skipped!)
 ② Exit at enemy site  ── spawns beside enemy Assimilator · deducts 8 gas · carries Protoss orb
        │
        ▼ stock Return Gas (Order 84) → returns automatically to remembered own Refinery
 ③ Repeat per trip     ── once back in state 5, stepHeist() swaps Order Target Unit again
```

### ① Entry ownership checks versus the hidden exit handler
→ Concept card: [Current order](../../concepts/current-order.md)

Gas gathering checks matching [Player ID](ref:cunit-4c) across every pre-entry step—arrival on [Move to Harvest Gas](ref:dat-orders-81), waiting in [Can Enter Gas Mine](ref:dat-orders-82) and the unhidden entry of [Enter/Exit Gas Mine](ref:dat-orders-83). Direct gather orders onto an enemy [Protoss Assimilator](ref:dat-units-157) therefore fail before the worker can enter.
- Once a [Terran SCV](ref:dat-units-7) passes the door of its own [Terran Refinery](ref:dat-units-110) and enters the hidden wait state ([Main Order ID](ref:cunit-4d) `83`, [Main Order State](ref:cunit-4e) `5`), the exit path that fires ~37 frames later skips that entry ownership check.
- At exit, the engine reads [Order Target Unit](ref:cunit-5c) for three things: where to place the exiting worker, which building loses 8 from [Resource - Resource Count](ref:cunit-d0), and which race's gas graphic to attach alongside [Resource Type](ref:cunit-e0).

```eps
// Call every frame: redirect Order Target Unit while the SCV waits hidden inside its own Refinery
function stepHeist() {
    for (var i = 0; i < MAX_THIEVES; i++) {
        var w = thief[i];
        if (w == 0) continue;
        if (isAlive(w) == 0) { thief[i] = 0; continue; }
        if (bread(w + 0x4D) != ORD_INSIDE_GAS) continue;    // Order 83: Enter/Exit Gas Mine
        if (bread(w + 0x4E) != STEP_WAITING) continue;      // State 5: hidden inside
        if (dwread(w + 0x5C) != door[i]) continue;          // already redirected this trip
        if (isAlive(mark[i]) == 0) continue;                // stop if enemy gas building dies
        dwwrite(w + 0x5C, mark[i]);                         // Order Target Unit -> enemy Assimilator
        swaps += 1;
    }
}
```

### ② One write per round trip and automatic return home
Stepping out beside the enemy Assimilator, the SCV runs stock [Return Gas](ref:dat-orders-84) to its nearest Command Center and banks [Worker - Resource Carry Count](ref:cunit-cf) `8` into its owner's [Player Gas](ref:game-30).
- After depositing, the SCV still remembers the original Refinery it harvested from and walks back there automatically with no extra order.
- Because the target resets on the return trip, `stepHeist()` writes `Order Target Unit` once per trip whenever the worker hides in state `5` again. No `.dat` table is touched and the Refinery's queue continues working normally.

## Caveats
- **It drains the enemy building's remaining gas, not the enemy's banked gas total.** Eight gas comes out of the enemy [Protoss Assimilator](ref:dat-units-157)'s [Resource - Resource Count](ref:cunit-d0) and goes into the SCV owner's [Player Gas](ref:game-30).
- **The enemy gas building and your base need a walkable path between them.** The SCV must walk home from the enemy building to finish the deposit and start the next trip; blocking the exit tiles or destroying the enemy building halts the loop.
- **Note how the demo HUD splits left and right counters.** Both SCVs belong to P1, so the HUD computes right-side `My gas` as completed deliveries (`+0xCF` dropping from non-zero to 0) `× 8`, subtracts that from total gas for the left side, and counts exits from Order 81 as `Refused`.
- **Run `stepHeist()` on the same frame for every player in multiplayer.** Redirecting `Order Target Unit` is synced state; only `[L]` reads local [Virtual Key Array](ref:eud-596a18) input for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
