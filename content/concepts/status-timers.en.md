# Status timers and disable checks

> One-byte fields that count down how long a spell effect lasts on each unit. While any of Lockdown, Stasis or Maelstrom remains, the unit does not process orders.

```
Cycle Counter  0 → 1 → … → 7 → 0 ──▶ once every 8 frames
                                     every status timer −1
                                     a timer going 1 → 0 gets end cleanup (overlay removed · last damage)

disabled = Lockdown Timer ≠ 0  or  Stasis Timer ≠ 0  or  Maelstrom Timer ≠ 0
           (Status Flags 0x400, such as an unpowered building, counts too)
               │
               ▼
          main order processing skipped → a written order does not run
```

### Timer fields
- Disabling: [Lockdown Timer](ref:cunit-117), [Stasis Timer](ref:cunit-119), [Maelstrom Timer](ref:cunit-124).
- Speed: [Stim Timer](ref:cunit-115) speeds up movement and attacks, [Ensnare Timer](ref:cunit-116) slows them. Together they cancel out.
- Damage: [Irradiate Timer](ref:cunit-118), [Plague Timer](ref:cunit-11a). The final pass, from 1 to 0, still deals one more hit.
- Defensive Matrix uses two fields. [Matrix Timer](ref:cunit-114) is the time left (168 on a normal cast), and [Matrix Damage Absorption](ref:cunit-112) is the absorption left (×256, 64000 on a normal cast). Absorption alone blocks damage with no overlay.

### The 8-frame cycle
[Cycle Counter](ref:cunit-122) goes up by 1 each frame, and when it wraps from 8 to 0, every status timer drops by 1 together. A timer of 1 is about 8 frames.
- The phase differs per unit, so the first drop comes 1–8 frames after the effect lands.
- The engine runs end cleanup only when a timer goes from 1 to 0. It removes the overlay, clears Matrix absorption, and turns off Stasis invincibility.
- Blindness ([Blind State](ref:cunit-123)) and Parasite ([Parasite Flags](ref:cunit-121)) are not timers and do not count down.

### Disable check
If any of the three timers is nonzero, the engine skips that unit's main order processing. `0x400` in [Status Flags](ref:cunit-dc) does the same.
- An order written to [Main Order ID](ref:cunit-4d) meanwhile does not run and stays in the field. A trigger skill spends its cost and cooldown with nothing happening, or runs late once the unit is freed. So check the three timers and `0x400` before writing an order.
- At the moment the effect lands, if the current order's [Orders.dat - Keep Target When Disabled](ref:eud-6651c0) is `0`, [Order Target Unit](ref:cunit-5c) is cleared.
- Movement already under way runs apart from order processing and continues. Despite its name, `0x08` (Disabled) in Status Flags is not the disable marker.

## Caveats
- **Writing `0` directly to a timer skips end cleanup.** The overlay and Matrix absorption remain. To end an effect, write `1` and let it expire on the next pass.
- **Writing a timer alone does not add an overlay.** Stasis set by its timer alone leaves no ice and no invincibility: the unit takes hits but cannot take orders, fire or be drag-selected.
- **When Stasis ends, the invincibility bit turns off.** Invincibility set by a trigger goes off with it, so turn it back on afterward for units that need it.
- **Timers sit four to a 4-byte word.** Matrix, Stim, Ensnare and Lockdown share one word; Irradiate, Stasis, Plague and [Storm Timer](ref:cunit-11b) share the next. Mask the neighbors when writing 4 bytes.
