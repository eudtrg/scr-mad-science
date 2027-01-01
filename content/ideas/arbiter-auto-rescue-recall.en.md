# Two-Byte Auto-Rescue Recall for Human Arbiters

> Setting two default-order bytes on the Arbiter to computer guard lets a human player's Arbiter cast Recall on its own with zero clicks. When a front-line Carrier and Reaver lose their shields in combat, the rear Arbiter spends 150 energy and pulls both safely back.

![Demo video](result/video.mp4)

## What the video shows
A human-owned (P1) Arbiter with 250 energy waits on the rear left while a P1 Carrier and Reaver fight three enemy Missile Turrets and a Photon Cannon on the right front line. The bottom HUD shows the act (`[1/2]`/`[2/2]`), Arbiter energy, both units' shields and the rescue status.

- **`[1/2]` Default idle orders**: The Arbiter runs with stock idle orders. As the Carrier and Reaver take sustained turret fire and lose all shields and health, the Arbiter sits on 250 energy without casting Recall and both front-line units are destroyed.
- **`[2/2]` Two-byte auto-Recall**: Two default-order bytes on the Arbiter are switched to computer guard, the existing Arbiter briefly cycles ownership so it picks up the new idle order, and the same formation fights again. Once the Carrier and Reaver have their shields nearly stripped (display shields `0` and `1` at cast time), the Arbiter casts Recall with zero clicks, spends `150` energy (`250 → 100`), and 28 ticks later both units arrive alive beside the rear Arbiter.

## Concepts
```
 ① Two Arbiter default-order bytes (Units.dat, unit 71)
      Computer Init Action (0x662EE7) ── 130 → 160 (Guard (Computer))
      Idle Order           (0x6648DF) ──   2 → 160 (Guard (Computer))
      Human Init Action               ── kept at 130 (preserves cloaking field)
        │
        ▼ every 9 frames (Order Queue Timer == 0)
 ② Guard (Computer) (160) ── calls built-in AI spell logic regardless of player type
        │                    if no spell fires, cycles 156 (Script (Computer)) → back to 160
        ▼
 ③ All Recall checks pass
      Recall available & researched · Energy ≥ 150 · Stasis disabled
      · engaged allied candidate with depleted shields
        │
        ▼
 ④ Auto-casts Use Ability (Recall) (137) ── pulls allies beside the Arbiter after the normal delay
```

### ① Two bytes on the Arbiter — putting a human Arbiter into the computer guard loop
→ Concept card: [Current order](../../concepts/current-order.md)

The only modified unit data is two bytes on [Protoss Arbiter](ref:dat-units-71) (`71`). Not a single byte on the rescued Carrier or Reaver is touched.
- Write [Guard (Computer)](ref:dat-orders-160) (`160`) to [Units.dat - Computer Init Action](ref:eud-662ea0) (`0x662EA0 + 71 = 0x662EE7`) and [Units.dat - Idle Order](ref:eud-664898) (`0x664898 + 71 = 0x6648DF`).
- Leave [Units.dat - Human Init Action](ref:eud-662268) at stock `130` ([Script (Cloak Nearby Units)](ref:dat-orders-130)). Newly built Arbiters still start in `130` to turn on their cloaking field ([Secondary Order ID](ref:cunit-a6) `131`), then follow Idle Order into `160` so cloaking and auto-casting work together.
- [Guard (Computer)](ref:dat-orders-160) runs the engine's built-in AI spell selector every 9 frames ([Order Queue Timer](ref:cunit-85)) without checking whether the owner is human ([AI Data](ref:cunit-134) `0`). If no spell qualifies, it hands off to [Script (Computer)](ref:dat-orders-156), which loops straight back to Computer Init Action (`160`).

```eps
// Write 160 (Guard (Computer)) to only the Arbiter's Computer Init & Idle Order bytes
var initial;
var idle;
function enable() {
    initial = bread(0x662EE7);          // Units.dat - Computer Init Action [71]
    idle    = bread(0x6648DF);          // Units.dat - Idle Order [71]
    bwrite(0x662EE7, 160);
    bwrite(0x6648DF, 160);
}
function restore() {
    bwrite(0x662EE7, initial);
    bwrite(0x6648DF, idle);
    return (bread(0x662EE7) == initial && bread(0x6648DF) == idle) ? 1 : 0;
}
```

### ② Recall trigger conditions — shields, combat, tech and energy work together
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

Four conditions line up before the AI spell check issues [Use Ability (Recall)](ref:dat-orders-137):
- **Tech and competing spells**: Recall (`21`) must be `1` in both [SC Technologies Available (0-23)](ref:game-dd34) and [SC Technologies Researched (0-23)](ref:game-de54). The demo disables Stasis Field (`22`) so the Arbiter does not pick [Use Ability (Stasis Field)](ref:dat-orders-147) instead.
- **Energy and evaluation cadence**: [Energy](ref:cunit-a2) must be at least `150` (the demo enables energy upgrade `44` for a `250` cap), and candidates are checked on the 9-frame order timer.
- **Only four unit types can trigger auto-Recall.** If the Arbiter's region passes the safety check, it considers only Carriers, Reavers, Gantrithor and Warbringer owned by the same player. A candidate must have an [Order Target Unit](ref:cunit-5c) and `10` or fewer displayed [Shield Points](ref:cunit-60). Recall still goes through its normal cast wait timer (22 counts) before teleporting units beside the Arbiter—28 ticks between order and arrival in the demo.

### ③ Re-entering an Arbiter already on the map
Arbiters trained after the two-byte write enter the `160` loop on their own, while an Arbiter already standing on the map stays on its previous idle order.
- At the start of Act 2, the demo transfers the Arbiter `P1 → P8 → P1` with `GiveUnits` in the same tick so the engine reassigns its idle order (`160`). Writing `160` directly to [Main Order ID](ref:cunit-4d) also enters the loop.

```eps
// Bounce ownership in one tick so the existing Arbiter adopts the new idle order (160)
T.enable();
GiveUnits(All, 71, P1, 64, P8);
GiveUnits(All, 71, P8, 64, P1);
```

## Caveats
- **Those two Arbiter bytes are shared by every player.** While active, every player's Arbiters enter the `160` guard loop. Restore both saved bytes when disabling the feature and return any `160` Arbiters to a normal idle order.
- **Disable Stasis Field if you want Recall-only behavior.** When [Use Ability (Stasis Field)](ref:dat-orders-147) is unlocked, an Arbiter facing an enemy group may choose Stasis instead of rescuing allies.
- **An idling Arbiter will not auto-fire its regular weapon.** Under order `160` without AI data, human Arbiters skip automatic basic-attack targeting; issue an attack or hold order whenever you want normal fire.
- **Both acts use matched setup conditions.** Both rounds apply the same starting HP ratios (65% Carrier, 75% Reaver), Interceptor refill timing and turret HP restoration so only the rescue behavior differs.
- **In multiplayer, apply the bytes and ownership bounce on the same frame for all players.** Unit tables and ownership transfers are synced state and must stay outside local-player branches. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
