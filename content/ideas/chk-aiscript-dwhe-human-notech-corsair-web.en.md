# Human Corsairs Casting Forbidden Disruption Web

> Disables Disruption Web via the map's CHK `PTEx` chunk so a human player's Corsairs lose their Web button, then calls stock `RunAIScriptAt` with `DWHe` and `PB3F`. Without patching DAT, tech tables or player slot types, the Corsairs cast real Disruption Webs over enemy Siege Tanks.

![Demo video](result/video.mp4)

## What the video shows
Two vertically separated snowfield arenas hold identical forces: 5 blue P1 Dragoons and 2 P1 Corsairs against 4 red P2 Siege Mode Tanks. Map `PTEx` disables Tech 25 (Disruption Web) with zero Fleet Beacons, so selecting a Corsair shows standard movement/attack/patrol/hold commands with no Disruption Web button in slot 7. The bottom HUD shows live webs, Dragoons (`5`) and Tanks (`4`).

- **`[J]` No-Tech Baseline (Act 1)**: no AI script fires. Both Corsairs sit idle at `200` energy unable to cast, and the 4 red Siege Tanks wipe all 5 charging Dragoons.
- **`[K]` DWHe & PB3F Auto-Web (Act 2)**: on an identical fresh arena, stock CHK triggers fire `"DWHe"` over the north tank pair and `"PB3F"` over the south pair. Both buttonless Corsairs spend `200 → 75` energy to drop Disruption Webs `272` pixels east over all 4 tanks, silencing them while all 5 Dragoons sweep `5 vs 0`.
- **`[L]` Reset**: clears the active arena and rebuilds the current act.

## Concepts
```
 ① PTEx disable     ── CHK PTEx locks Tech 25 (Disruption Web): Available = 0, Researched = 0
     │                 removes only slot 7's Web button (Move/Stop/Attack/Patrol/Hold stay intact)
     ▼
 ② Human allowlist  ── stock TRIG Action 16: RunAIScriptAt("DWHe", North) & RunAIScriptAt("PB3F", South)
     │                 both script IDs sit on the engine's human-player (Player Type == 2) allowlist
     ▼
 ③ Tech-free cast   ── AI web opcode picks an energy >= 125 Corsair in Order 2 (Guard) and issues Order 181
                       spawns a real P12 Disruption Web (105) without meeting the command card's tech check
```

### ① `PTEx` tech ban plus stock `TRIG` Action 16 — no runtime rule patches required
→ Concept card: [AI script buffer and live execution](../../concepts/aiscript-buf.md) · [CHK chunks and map load order](../../concepts/chk-chunks.md)

`RunAIScriptAt` is normally restricted to computer players, but the engine keeps a built-in allowlist of script IDs permitted for human players ([Player Type](ref:player-08) `== 2`). Both `"DWHe"` (from `aiscript.bin`) and `"PB3F"` (Brood War campaign script) appear on that allowlist.
- `base.scx`'s `PTEx` chunk sets both [BW Technologies Available (24-43)](ref:game-ff60) and [BW Technologies Researched (24-43)](ref:game-10050) for Tech `25` (Disruption Web) to `0` for every player, removing slot 7's Web button from the Corsair command card while leaving standard commands intact.
- `base.scx`'s `TRIG` chunk embeds two stock Action 16 triggers for human P1: Switch 1 runs `RunAIScriptAt("DWHe", Location 2)`, and Switch 2 runs `RunAIScriptAt("PB3F", Location 3)`.
- Casting the web itself needs zero runtime patches to DAT tables, tech arrays or player slot types — only stock CHK definitions and switches (the demo's remaining code handles HUD readouts and scene switching).

```eps
// Arm stock CHK TRIG #0 / #1: zero DAT, tech-table, or slot-type patches
function armDwheTrigger() {
    SetSwitch(0, Set);         // CHK TRIG #0 -> RunAIScriptAt("DWHe", Location 2)
}
function armPb3fTrigger() {
    SetSwitch(1, Set);         // CHK TRIG #1 -> RunAIScriptAt("PB3F", Location 3)
}
function clearScriptSwitches() {
    SetSwitch(0, Clear);
    SetSwitch(1, Clear);
}
```

### ② AI Corsair picker rules — transient Order 2 (Guard), energy and distance
→ Concept card: [Current order](../../concepts/current-order.md)

The web-casting AI opcode inside `"DWHe"` and `"PB3F"` does not grab a Corsair in any arbitrary state; it checks explicit picker conditions.
- **Transient Order `2` window**: idle human units normally sit in Order 3 ([Guard (Player)](ref:dat-orders-3)), whereas the picker looks for Order 2 ([Guard (Normal)](ref:dat-orders-2)). The stage issues a self-`Move` order (`primeCorsairToGuard`) so arrival enters Order `2` for 1–8 frames before transitioning to `3`, firing the switch on that exact window (and re-priming if a slow tick flips `2 → 3` first).
- **Energy, range and two-web sequencing**: the picker scans P1's unit list from the head for a Corsair with at least `125` energy and issues Order 181 ([Use Ability (Disruption Web)](ref:dat-orders-181)). Spawning south Corsair `#1` before north Corsair `#0` puts `#0` at the head: `"DWHe"` drops `#0` from `200` to `75` energy (`< 125`), so `"PB3F"` skips `#0` and sends `#1` to web the south battery. At `X = 256` vs battery center `X = 528`, the `272`-pixel span sits inside Disruption Web's `288`-pixel cast range.

```eps
// Self-Move enters transient Order 2 (Guard) on arrival, then fires the stock CHK trigger switch
function primeCorsairToGuard(idx) {
    boxLoc(LOC_WORK, OX + COR_SX[idx], curOy + COR_SY[idx], 24);
    Order(T.UID_CORSAIR, P1, LOC_WORK, Move, LOC_WORK);
}
if (dwheFired == 0 && dwhePrimed != 0 && T.getOrder(corsairs[0]) == T.ORD_PLAYER_GUARD) {
    boxLoc(LOC_WEB_A, OX + WEB_A_SX, curOy + WEB_A_SY, 24);
    T.armDwheTrigger();
    pendingClearSwitches = 1;
    dwheFired = 1;
}
```

### ③ Bypassing the research check to silence Siege Tanks
Because the AI opcode dispatches Order `181` directly to the picked Corsair, it skips the research requirement enforced by the command card's Web button. Even with [BW Technologies Researched (24-43)](ref:game-10050) at `0`, each Corsair spends `125` energy and drops a genuine P12 Disruption Web (`105`), setting the web flag (`0x8000`) in [Status Flags](ref:cunit-dc) across all 4 Siege Tanks.

## Caveats
- **`PTEx` hides only the Disruption Web button (slot 7).** Standard Corsair commands (Move, Stop, Attack, Patrol, Hold) remain on the command card.
- **Corsairs must be in Order `2` with at least `125` energy.** Units moving, fighting or resting in human Order `3` are skipped by the picker, so prime them into Order `2` with a short `Move` and retry if the order flips before the AI tick.
- **Multi-web volleys need separate scripts and energy separation.** Splitting `"DWHe"` and `"PB3F"` and waiting for the first Corsair to drop below `125` energy ensures the second script picks the second Corsair.
- **Keep switches and orders in synced code.** The demo's `[J]`/`[K]`/`[L]` act keys read local [Virtual Key Array](ref:eud-596a18) for single-player viewing; in multiplayer, run switches, `Order` and `RunAIScriptAt` on the same frame for every player. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
