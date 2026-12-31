# Terran Buildings That Finish Alone After Groundbreak

> An SCV only breaks ground and walks away while Barracks, Supply Depot, Academy and Bunker finish on their own. Handing a Terran site to Zerg self-morph and switching to Zerg birth on the exact finish frame completes it with full supply and training.

![Demo video](result/video.mp4)

## What the video shows
The left side runs normal Terran construction and the right runs self-building construction. Both SCVs break ground on a Barracks in the same frame, while the bottom HUD compares the left Barracks percentage against finished buildings on the right (`/ 4`).

- **Early build**: the left SCV stays to weld its Barracks. The right SCV breaks ground on the Barracks, lets go right away, starts a Supply Depot, Academy and Bunker in sequence, then steps aside.
- **SCV snipe contrast**: once the left Barracks passes 44%, Ghosts on both sides snipe the two SCVs simultaneously. The left Barracks stalls at 47% and never progresses, while all four right buildings finish at full health after their SCV dies.
- `[L]` **Restart**: restores any growing sites and restarts both panels from scratch.

## Concepts
```
 ① Takeover (Order 44, state 0–4)
    SCV breaks ground via Order 33 → site Connected Unit = 0, switch order to 45 (Zerg Build Self)
    SCV Order Target Unit = 0 → SCV exits weld cleanly and walks to the next site
         │
         ▼ Order 45 counts down timer + heals HP + advances scaffold with matching state numbers
 ② Finish handover (the single frame where Order 45 reaches state 5)
    stepSites() catches state 5 → state = 0, signal |= 4, switch order to 41 (Zerg Birth)
         │
         ▼
 ③ Stock completion ── strips scaffold · sets completed bit · updates counts, supply and training
```

### ① Order 44 to Order 45 — Zerg self-growth shares the scaffold steps
→ Concept card: [Current order](../../concepts/current-order.md) · [Build queue](../../concepts/build-queue.md)

A normal Terran construction site sits in [Building Is Constructed (Terran)](ref:dat-orders-44) and only advances [Remaining Build Time](ref:cunit-ac) and [HP](ref:cunit-08) while a builder stays on [Is Building (SCV)](ref:dat-orders-33). Once the welder leaves or dies, the site stalls.
- [Zerg Build Self](ref:dat-orders-45) never checks race; it counts down its own timer and heals itself every frame.
- Its scaffold swap steps (`0–4`) in [Main Order State](ref:cunit-4e) match Order 44, so handing over a site in states `0–4` continues the scaffold smoothly.
- `growAlone()` zeroes the building's [Connected Unit](ref:cunit-80) and writes Order 45 into [Main Order ID](ref:cunit-4d); `letGo()` zeroes the SCV's [Order Target Unit](ref:cunit-5c) so the engine ends its weld order cleanly, restores collision and frees it for the next command.

```eps
// Take over an Order 44 site (states 0–4) into Order 45 and release the SCV (tech.eps)
function growAlone(b) {
    if (isAlive(b) == 0) return 0;
    if (bread(b + 0x4D) != ORD_SITE) return 0;          // only Order 44
    if (bread(b + 0x4E) >= STEP_PICTURE_SWAP) return 0; // only states 0–4
    for (var i = 0; i < MAX_SITES; i++) {
        if (site[i] != 0) continue;
        site[i] = b;
        dwwrite(b + 0x80, 0);                           // detach SCV
        bwrite(b + 0x4D, ORD_MORPH);                    // 45 (Zerg Build Self)
        return 1;
    }
    return 0;
}
```

### ② The single frame at state 5 — hand over to Zerg Birth (Order 41)
→ Concept card: [Images and iscript](../../concepts/iscript.md)

The frame [Remaining Build Time](ref:cunit-ac) hits `0`, Order 45 raises [Main Order State](ref:cunit-4e) to `5`. Letting it run one more frame makes Order 45 ask for a Zerg hatching animation that Terran scaffolds do not have.
- `stepSites()` checks every frame and, on the exact frame state hits `5`, writes `0` to [Main Order State](ref:cunit-4e), sets bit `4` in [Order Signal](ref:cunit-4f), and switches [Main Order ID](ref:cunit-4d) to [Zerg Birth](ref:dat-orders-41).
- Order 41 removes the scaffold, sets the completed bit (`0x01`) in [Status Flags](ref:cunit-dc), and runs regular completion for [Completed Unit Counts Table](ref:game-5cf4), [Terran Supply Available](ref:game-30e4), full health and the idle order.

```eps
// Run every frame: catch Order 45 state 5 and switch to Order 41 (tech.eps)
function stepSites() {
    for (var i = 0; i < MAX_SITES; i++) {
        var b = site[i];
        if (b == 0) continue;
        if (isAlive(b) == 0 || bread(b + 0x4D) != ORD_MORPH) { site[i] = 0; continue; }
        if (bread(b + 0x4E) != STEP_TIME_UP) continue;  // state 5 reached
        bwrite(b + 0x4E, 0);
        bwrite(b + 0x4F, bread(b + 0x4F) | SIGNAL_HATCHED); // signal 4
        bwrite(b + 0x4D, ORD_HATCH);                    // 41 (Zerg Birth)
        site[i] = 0;
        finished += 1;
    }
}
```

### ③ Stock completion and scope — per-unit writes with no DAT edits
Finished Supply Depots add supply, Barracks train Marines immediately, and cancelling mid-build refunds minerals normally.
- The core library (`tech.eps`) edits zero DAT tables and touches only the building and SCV slots; `stage.eps` adjusts [Units.dat - Build Time](ref:eud-660428) and SCV pace strictly to fit the demo clip.
- Calling `restoreAll()` puts any growing site back on Order 44 at the same state so an SCV can resume welding.

## Caveats
- **Only take over sites in Order 44 states `0–4`.** `growAlone()` rejects sites already in scaffold-swap states (`5`–`6`) or finished in [Nothing 2 (Normal)](ref:dat-orders-23).
- **Run `stepSites()` on every single frame without skipping.** Missing state `5` lets Order 45 request a missing Zerg hatching animation and spawn a rock.
- **Shortened build times belong only to the demo stage.** The technique itself touches no DAT tables and runs at stock build times in regular maps.
- **Keep order handovers in synced code.** Order transitions and SCV release must run on the same frame for every player; only the demo's `[L]` reset key polls [Virtual Key Array](ref:eud-596a18) locally. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
