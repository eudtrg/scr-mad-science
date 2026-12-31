# A Computer Convoy That Dismounts, Fights and Remounts

> Pairs a computer Dropship's built-in hit-to-unload reaction with seven stock CHK triggers. When raided mid-flight, it drops its Marines to fight off the ambush, waits until the escort zone clears, reloads the survivors and delivers them to the destination beacon.

![Demo video](result/video.mp4)

## What the video shows
A black divider splits the snowfield into mirrored left and right lanes. Both sides place 1 red Dropship, 6 Marines and 4 raiding blue Hydralisks, while the bottom HUD reports each ship's `HP`, loaded `riders` and Marines `on foot`.

- **Left control lane (no computer AI)**: the Dropship sits in an empty player slot (P3), boards 6 Marines and flies out. When the 4 Hydralisks open fire, it never unloads and is shot down with every passenger still inside.
- **Right convoy (Computer P2 + 7 stock triggers)**: after boarding 6 Marines and departing, the Dropship takes fire at tick 140 and immediately starts unloading. As soon as the first Marine touches the ground, a trigger holds the ship near the ambush spot (drifting at most 24 px) and orders the Marines to fight in place.
- **Clear, remount and deliver**: all 4 Hydralisks fall by tick 298, the 4 surviving Marines re-board by tick 319, the Dropship departs again at tick 330 and finishes unloading at the destination beacon by tick 475.

## Concepts
```
 Computer P2 Dropship (no buildings, no AI script) + 2 tracking locations ("Convoy" / "Convoy Ground")
        │
        ▼ directly attacked in flight (guard AI + mobile + valid cargo)
 ① Auto-unload  ── engine issues Order 111 (Unload) automatically (no unload trigger needed)
        │
        ▼ first Marine appears inside "Convoy Ground" (air levels disabled)
 ② Halt & fight ── Trigger 3 (Dropship Move to "Convoy") + Trigger 2 (Marines Attack-Move)
        │
        ▼ 0 P1 Hydralisks in "Convoy" + Marines still on foot
 ③ Remount/hold ── Trigger 4 (Clock≥24: EnTr script) → Trigger 5 (Clock==12: Patrol in place)
        │
        ▼ 0 ground Marines in "Convoy Ground" (Clock≥12)
 ④ Depart/land  ── Trigger 6 (Move to Destination) → idle auto-unload + Trigger 7 (post Marines)
```

### ① Built-in hit-to-unload and idle unload on computer transports
→ Concept card: [Current order](../../concepts/current-order.md) · [Transport slots and subunits](../../concepts/transport-and-subunits.md)

A [Terran Dropship](ref:dat-units-11) owned by a computer player (P2) with no buildings and no running AI script retains two stock guard-AI reactions.
- When a mobile computer Dropship carrying valid passengers takes a direct attack and is not already running [Unload Unit (Transport)](ref:dat-orders-111), the engine automatically switches it into Order 111.
- Once it reaches the destination beacon with nothing left to do and no friendly building to fly home to, it unloads its cargo by itself. None of the seven triggers needs an unload action.

### ② Seven stock CHK triggers and an air-excluded location
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md) · [AI script buffer and live execution](../../concepts/aiscript-buf.md)

The right-side convoy runs on 7 stock triggers in `TRIG` and 2 tracking squares in `MRGN`. `"Convoy"` and `"Convoy Ground"` share the same 176 px radius centered on the Dropship, except `"Convoy Ground"` disables air elevation flags so loaded Marines ([Status Flags](ref:cunit-dc) `0x40`) are ignored and only dismounted troops are counted.
- **1. Follow**: centers `"Convoy"` and `"Convoy Ground"` on the Dropship and adds 1 to P2's death counter `Clock`.
- **2. Fight / 3. Halt**: once a P1 Hydralisk is in `"Convoy"` and a Marine is detected in `"Convoy Ground"`, Trigger 3 fires once per ambush (guarded by Switch 1) to issue [Ignore (Normal)](ref:dat-orders-6) onto `"Convoy"` so the ship stops scattering troops along the flight path, while Trigger 2 re-issues attack-move in place every `Clock >= 12`.
- **4. Board / 5. Hold**: when 0 P1 Hydralisks remain in `"Convoy"`, the ship is not at `"Destination"` and Marines stand on foot, Trigger 4 runs `Enter Transport` (`EnTr`) every `Clock >= 24`. Because each passenger starting [Move/Enter Transport](ref:dat-orders-92) at [Main Order State](ref:cunit-4e) `0` can override the transport's order, Trigger 5 fires 12 ticks later (`Clock == 12`) to order [Patrol (Normal)](ref:dat-orders-152) on `"Convoy"`, preventing idle auto-unload while boarding finishes.
- **6. Depart / 7. Arrive**: once `"Convoy Ground"` sees 0 Marines (`Clock >= 12`), Trigger 6 sends the Dropship to `"Destination"` and clears Switch 1; upon arrival and idle unload, Trigger 7 orders the Marines to attack-move onto `"Destination"` so their guard post moves there.

```eps
// tech.eps writes nothing to memory; it only inspects live units for the HUD.
// All right-lane convoy behavior lives in base.scx's seven stock CHK triggers.
function isRiding(u) {
    if (isAlive(u) == 0) return 0;
    if (dwread(u + 0xDC) & 0x40) return 1;  // Status Flags 0x40: riding inside transport
    return 0;
}
```

## Caveats
- **The convoy logic is 7 stock CHK triggers, while the demo map uses EUD for pacing and telemetry.** `main.eps` writes `0` to [Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0) for per-frame trigger execution and drives the left control lane and HUD. In a pure stock map, include hyper triggers or scale the `Clock` thresholds (`12`, `24`) to match your trigger interval.
- **Combat stats come from the stock `UNIx` chunk.** The demo sets Dropship HP to 600, Marine HP to 200 and Hydralisk HP/damage to 12/40 so the transport survives unloading and the escort wins. Match enemy firepower when using stock HP values.
- **Size the tracking square and enemy checks to fit your map.** `"Convoy"` must be wider than attacker weapon range so raiders cannot trigger early departure from outside the box. `Board` and `Depart` check specifically for 0 P1 Hydralisks in `"Convoy"` and 0 Marines in `"Convoy Ground"`, so expand the conditions if other enemy types appear or stragglers leave the zone.
- **Keep the computer slot free of buildings and AI scripts.** Own buildings or active AI scripts pull idle transports home or overwrite [Main Order ID](ref:cunit-4d).
