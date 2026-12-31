# Computer Defense AI That Refuses to Deploy Below Half HP

> When a computer base comes under attack, its defense recruiter sends out only units at or above half health. Six basic ground infantry types skip this check, so red-HP Zerglings charge immediately while 48% HP Ultralisks sit idle until Medics heal them past 50%.

![Demo video](result/video.mp4)

## What the video shows
Across a tar canal and central bridge, three red computer (P2) Zerg lanes wait on the left while a blue Terran raiding force (8 Tanks and 6 Marines) besieges a red Hatchery on the right. From top to bottom, the left lanes hold 6 Zerglings at 10% HP (4/35), 4 Ultralisks at 51% HP (204/400) and 4 Ultralisks at 48% HP (192/400).

- **Act 1 (raid begins)**: as the blue raiders shell the Hatchery, all 6/6 Zerglings (10%) and 4/4 middle Ultralisks (51%) rush across the bridge at once. The bottom 48% Ultralisks stay completely parked at `0/4`.
- `[K]` **Send Medics**: 4 P2 Medics spawn right below the parked bottom Ultralisks and heal them. As each Ultralisk crosses `200/400` displayed HP, it breaks out of the strike in turn until all 4/4 charge across the bridge.
- `[L]` **Reset**: restores all three lanes and the raiding convoy to their starting HP and positions.
- The bottom HP number in the HUD tracks the fourth bottom Ultralisk's displayed HP, and `50% Cleared!` appears once all four bottom Ultralisks cross the movement threshold.

## Concepts
```
 Right Hatchery takes fire ── computer defense recruiter walks left Guard-AI squads
     │
     ▼
 ① 6-expendables bypass ── Marine, Firebat, Zergling, Hydralisk, Zealot, Dragoon → skip HP check and deploy
     │
     ▼ (all other units: Ultralisks, etc.)
 ② Half-health gate ── ceil(curHP) + floor(curShield) < (maxHP + maxShield) / 2 → rejected
     │
     ├─ 51% Ultralisks (204 >= 200) ── pass → rush across the bridge
     ├─ 48% Ultralisks (192 <  200) ── fail → hold position on strike
     └─ Healed to 200 by Medics     ── pass on next recruitment wave → deploy in turn
```

### ① The 50% threshold and 6-expendables exemption — rounded HP plus truncated shields
→ Concept card: [AI script buffer and live execution](../../concepts/aiscript-buf.md) · [Current order](../../concepts/current-order.md)

When a computer town is attacked, its defense recruitment function inspects candidate guard units and compares current total health against half of maximum total health.
- The check adds ceiling-rounded [HP](ref:cunit-08) (`(HP + 255) >> 8`) and floor-truncated [Shield Points](ref:cunit-60) (`Shield >> 8`), then compares the sum against half of [Units.dat - Max HP](ref:eud-662350) plus [Units.dat - Shield Amount](ref:eud-660e00).
- An Ultralisk has 400 max HP and 0 shields, so any raw HP from `199 + 1/256` upward rounds up to `200` and passes the `200` threshold. At 48% (`192`), it fails; at 51% (`204`), it passes immediately.
- Six basic infantry types — **Marine, Firebat, Zergling, Hydralisk, Zealot and Dragoon** — bypass this check altogether. That is why all 6 Zerglings at 10% HP (`4/35`) immediately take [Attack Move (Computer)](ref:dat-orders-157) and charge.

```eps
// Two stock AI scripts register the defense types and attach Guard AI
function activateDefenseProfile(player, townLoc) {
    const cp = getcurpl();
    setcurpl(player);
    RunAIScriptAt("Brood Wars Protoss 8 - Town E", townLoc); // register Zergling & Ultralisk defense
    RunAIScriptAt("Brood Wars Terran 8 - Town B", townLoc);  // attach Guard AI to preplaced units
    setcurpl(cp);
}
```

### ② Three-lane setup with stock triggers and Medic recovery
The recruitment rule itself requires zero DAT or unit-memory edits and runs entirely through stock triggers and built-in AI scripts.
- Running `Brood Wars Protoss 8 - Town E` (registers Zergling and Ultralisk ground defense) and `Brood Wars Terran 8 - Town B` (attaches Guard AI to preplaced units) at the P2 Hatchery puts all three left lanes into [Script (Computer)](ref:dat-orders-156).
- Starting HP is set with stock `ModifyUnitHitPoints` (10%, 51%, 48%), and the Hatchery is topped back to 100% whenever it drops below 900 HP so the raid stays active.
- Pressing `[K]` spawns 4 P2 Medics below the bottom Ultralisks, which heal via [Use Ability (Heal)](ref:dat-orders-176) and [Move (Medic)](ref:dat-orders-177). As each Ultralisk crosses 200 displayed HP, subsequent defense pulses recruit them one by one (first move at 45 ticks, all 4 moving by 152 ticks), tracked through deployment orders ([Attack Move (Normal)](ref:dat-orders-14), [Attack Unit (Normal)](ref:dat-orders-10), [Ignore (Normal)](ref:dat-orders-6)) and bridge entry X.

```eps
// tech.eps is read-only, sampling ceiling-rounded HP and deployment orders
function getHpDisplay(u) {
    if (!isAliveUnit(u)) return 0;
    return (dwread(u + 0x08) + 255) / 256; // matches engine ceiling HP
}
function isDeployOrder(ord) {
    if (ord == ORDER_AI_ATTACK_MOVE || ord == ORDER_ATTACK_MOVE
        || ord == ORDER_ATTACK_UNIT || ord == ORDER_MOVE) return 1;
    return 0;
}
```

## Caveats
- **Applies only to computer units registered for defense with Guard AI.** Direct attack-move orders or in-range auto-acquisition skip the 50% check, which is why the demo keeps the raiders outside the left lanes' acquire range across the canal.
- **Healed units deploy in sequence rather than on one identical tick.** Each Ultralisk joins once it crosses 200 HP and the next defense recruitment pass picks it up, leaving tens of ticks between the first and fourth unit.
- **Protoss units combine ceiling HP and truncated shields.** Half health is computed against max HP plus max shields together.
- **Demo hotkeys read local keyboard state for single-player testing.** While the recruitment rule uses stock AI and standard triggers, the demo uses EUD for [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0), [Virtual Key Array](ref:eud-596a18) input and HUD telemetry. Sync `[K]` and `[L]` or trigger healing normally in multiplayer maps. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
