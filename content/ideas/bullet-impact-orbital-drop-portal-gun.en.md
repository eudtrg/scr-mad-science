# A Portal Gun Dropping Siege Tanks Where Shots Hit

> Switches a Dragoon's weapon effect to spawn Disruption Webs and transfers neutral webs to the player every frame. Each claimed web runs Recall as its idle order, repeatedly dropping Siege Tanks and infantry from the map corner straight onto every bullet impact.

![Demo video](result/video.mp4)

## What the video shows
The camera opens on the map corner `(0, 0)` where 39 P1 units (15 Siege Tanks, 12 Goliaths, 12 Marines) stand ready, then moves to the front line. Two parallel lanes fire Dragoon-class shots with `20` base damage and `736` range at separate Pylons. The bottom HUD counts open portals, units dropped and remaining enemies.

- **Top lane (`normal shot (Fenix)`)**: Fenix fires standard weapon `67` at a P3 Pylon. Shots land steadily, yet the Pylon survives to the end.
- **Bottom lane (`each shot opens a Recall portal`)**: the Dragoon's (`66`) first hit spawns a blue Disruption Web portal on the P2 Pylon, dropping 9 Siege Tanks at once that automatically start sieging. As they deploy and open fire (66 ticks after landing), two more shots open portals deeper inside the base; across 3 portals, 38 units drop in and wipe all 18 P2 enemies.

## Concepts
```
 ① Impact -> Web     ── Dragoon Weapon 66 Effect = 17 -> spawns P12 Disruption Web (360-tick lifetime)
     │
 ② Claim (1 line)    ── GiveUnits(P12 -> P1) every frame -> leaves P12 list so allied fire stays unblocked
     │                  ownership transfer assigns Human Init Action = Order 137 (Recall) to the web
     ▼
 ③ Web casts Recall  ── idle order carries no coords, so Recall targets (0, 0) at 0 energy in a loop
     │                  eligible P1 units within 64 px of (0, 0) move to open spots near the portal
     ▼
 ④ Auto-Siege drop   ── moved Tanks (5) receive Idle Order = Order 98 (Siege Mode), deploy and fire
```

### ① Bullet-born portals — the Disruption Web unit casts Recall itself
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md) · [Current order](../../concepts/current-order.md)

Neither an Arbiter nor a transport exists on the map; each Disruption Web (`105`) spawned on impact is the Recall caster.
- Setting Dragoon weapon `66`'s [Weapons.dat - Effect](ref:eud-6566f8) to `17` spawns a P12 Disruption Web at the target coordinates with its stock `360`-tick (~15-second) lifetime.
- Pointing web `105`'s [Units.dat - Human Init Action](ref:eud-662268) and [Units.dat - Idle Order](ref:eud-664898) to Order 137 ([Use Ability (Recall)](ref:dat-orders-137)) and setting Recall's [Techdata.dat - Energy Cost](ref:eud-656380) to `0` turns every claimed web into a free caster.
- Running one line every frame — `GiveUnits(All, UID_WEB, P12, $L("Anywhere"), P1)` — hands each new web to P1. Ownership transfer assigns its idle order (`137`) with empty coordinates (`(0, 0)` in [Order Target X](ref:cunit-58)/Y). After each 22-tick Recall cycle, the web returns to idle order `137` and repeats until its 360 ticks expire.
- Because `GiveUnits` removes the web from P12's unit list cleanly, the Disruption Web disarm pass skips it and allied units under the portal fire freely. Shrinking web `105`'s [Units.dat - Unit Dimensions](ref:eud-6617c8) to `1×1` (`0, 0`) keeps placement unobstructed.

```eps
function arm() {
    bwrite(WPN_EXPLOSION + WPN_PORTAL, 17);        // Dragoon weapon 66: spawn Web (105) on hit
    bwrite(HUMAN_IDLE + UID_WEB, ORD_RECALL);      // claimed web init order -> Recall (137)
    bwrite(RETURN_IDLE + UID_WEB, ORD_RECALL);     // post-cast return order -> Recall (137)
    wwrite(RECALL_COST, 0);                        // zero Recall energy cost
    bwrite(RETURN_IDLE + UID_TANK, ORD_SIEGE);     // dropped Tank (5) return order -> Siege Mode (98)
    dwwrite(WEB_BOX, 0); dwwrite(WEB_BOX + 4, 0);  // shrink Web box to 1x1
}
function claimPortals() {
    GiveUnits(All, UID_WEB, P12, $L("Anywhere"), P1); // claim newly spawned webs every frame
}
```

### ② Nine-tank first wave and follow-up staging — the `(0, 0)` box and unit dimensions
→ Concept card: [Unit collision boxes and building footprints](../../concepts/collision-box.md)

When Recall targets `(0, 0)`, the engine scans `64` pixels in each direction from `(0, 0)`, filters for same-owner eligible units (skipping buildings, burrowed, invincible, excluded types and the caster itself), and relocates each unit only if a free spot exists near the web.
- **First 9 tanks**: shrinking Siege Tank (`5`)'s [Units.dat - Unit Dimensions](ref:eud-6617c8) from `32` to `31` pixels (`15` left/up) lets a `3×3` grid spaced `31` pixels apart fit inside the search box so all 9 drop in the opening wave.
- **Follow-up reinforcements**: after wave 1 lands, the stage issues [Ignore (Normal)](ref:dat-orders-6) move orders (`march` and `urge`) to feed waiting Goliaths, Tanks and Marines into the `(0, 0)` corner box.

### ③ Automatic Siege Mode transition and table restore
- After Recall moves a unit, the engine gives it its type's [Units.dat - Idle Order](ref:eud-664898). Setting Siege Tank (`5`)'s idle order to Order 98 ([Siege Mode](ref:dat-orders-98)) starts deployment automatically on arrival.
- Siege transformation steps through [Main Order State](ref:cunit-4e) `1 → 2 → 3` and animation signals before cannons unlock. In the demo, the first wave lands at tick `89` and the first siege turret fire cooldown begins `66` ticks later at tick `155`.
- Once all 3 portals finish their `360`-tick lifetime and close, `restoreAll()` writes back every modified DAT row.

## Caveats
- **Weapon effect 17 replaces direct damage.** While both Fenix (`67`) and Dragoon (`66`) share `20` base damage and `736` range in the table, effect `17` spawns a web instead of dealing hit damage, so the dropped army delivers the kills.
- **Transfer webs via `GiveUnits`, not a raw player-byte edit.** Leaving a web inside P12's unit list still suppresses firing underneath it; normal transfer removes it from P12's scan cleanly.
- **Recall requires eligible corner units and open landing space.** Buildings, burrowed and invincible units are skipped, and any unit whose destination placement fails stays at `(0, 0)`.
- **Keep DAT edits and `GiveUnits` in synced code.** Weapon effects, idle orders, unit dimensions and ownership transfers alter shared simulation state and must execute on the same frame for every player. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
