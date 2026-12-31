# Production Buildings That Auto-Fill on Click

> Placing the stock unit-train action inside a command-card button's visibility check fires a real train order as soon as clicking a Gateway draws its card. All five queue slots fill automatically and refill whenever a unit finishes.

![Demo video](result/video.mp4)

## What the video shows
A split stage places one Gateway and one Pylon on each side. To fit the whole refill cycle into one clip, the demo shortens Zealot build time to 18 frames and provides 1,500 starting minerals plus supply from two off-screen Nexuses. The bottom HUD shows each Gateway's queue (`0/5`–`5/5`), trained count, and whether the auto-fill card is active or paused.

- **Left stock comparison**: before enabling the card, clicking the left Gateway leaves its queue at `0/5` because no train button is pressed.
- `[K]` **Enable auto-fill (click right Gateway)**: after turning the card on, simply clicking the right Gateway fills all five Zealot queue slots in roughly 0.2 seconds without pressing any command button. While it remains selected, each completed Zealot marching into the yard frees a slot that immediately refills. Selecting anything else stops new refills and lets only the remaining queued Zealots finish.
- `[L]` **Restart**: restores the stock Gateway card and resets both yards and minerals.

## Concepts
```
 Select Gateway ── engine walks its command card (s_button array) and calls each visibility check
        │
        ├─ ① Slot-10 lock button (CanTrain(61)): passes when poor ─▶ blocks later buttons
        │
        ▼ (enough resources: slot 10 hidden ─▶ proceeds to next button)
        └─ ② Slot-9 auto button (visibility check slot = stock train action function)
              │
              ▼ Drawing the card immediately sends a real train command (0x1F, Zealot 65)
        ③ One slot queued ── queue change redraws the card ──▶ repeats until all 5 slots fill
              │
              ▼ One Zealot finishes ── open slot redraws card ──▶ refills one slot automatically
```

### ① Putting an action in the condition slot — drawing the card trains units
→ Concept card: [Command card](../../concepts/button-set.md) · [Build queue](../../concepts/build-queue.md)

Each 20-byte entry in the command-card table pointed to by [s_button Offset](ref:eud-5187e8) ([Button Set Records (98 sets)](ref:buttons-sets-summary)) holds a visibility condition pointer (`+0x04`) right next to its click action pointer (`+0x08`). By copying the Gateway (`160`) buttons into unused hero button space (`0x5166F8`), moving Cancel to slot 8, and appending a slot-9 button whose **visibility condition pointer is the stock train action itself**, merely drawing the card issues the order.
- The moment clicking the Gateway draws its card, evaluating that button's condition sends the standard 3-byte unit-train command (`0x1F`) for Zealot (`65`).
- Because it submits a normal train command instead of poking queue bytes directly, mineral cost and supply checks go through the engine's standard production path.
- Every change to [Build Queue 1](ref:cunit-98)–5 triggers a card redraw, chaining until all five slots are full. Once full, the command is refused, redraws stop, and finishing a Zealot re-triggers the cycle to refill the freed slot.

```eps
const CARD_ROW   = 0x5187E8 + 160 * 12; // Gateway command-card record
const CARD_SPACE = 0x5166F8;            // unused button array space
const CAN_TRAIN  = 0x428E60;            // stock "can train?" condition
const DO_TRAIN   = 0x4234B0;            // stock "train unit" action

function writeButton(b, pos, icon, showIf, value, text) {
    dwwrite(b,        pos + icon * 65536);
    dwwrite(b + 0x04, showIf);          // visibility condition slot
    dwwrite(b + 0x08, DO_TRAIN);        // click action slot
    dwwrite(b + 0x0C, value + value * 65536);
    dwwrite(b + 0x10, text);
}
// Place a slot-10 lock button (CanTrain, Dark Templar 61) right before slot-9 auto (DO_TRAIN, Zealot 65)
```

### ② Slot-10 lock button — suppressing error spam when resources run low
A rejected train command also redraws the card, which can repeat "not enough minerals" messages while a player keeps the building selected. Placing a hidden **position `10` lock button** right ahead of the auto button pauses it cleanly.
- Whenever position `10`'s `CanTrain(61)` (Dark Templar, unused on this map) returns non-zero, the card evaluator stops before reaching the slot-9 auto button.
- Once per frame, `pauseWhenPoor()` compares [Player Minerals](ref:game-00) against [Units.dat - Mineral Cost](ref:eud-663888) and [Protoss Psi Used](ref:game-31a4) + [Units.dat - Supply Used](ref:eud-663ce8) against [Protoss Psi Available](ref:game-3174). When short, it sets [Player Units available](ref:game-18c) `[61]` to `1` for that player; once resources return, it clears it to `0` and writes `0xFFFF` to [Current Button Set](ref:eud-68c14c) to force a fresh redraw.

## Caveats
- **The modified card applies to every Gateway on the map.** Every player's Gateways share that button-set row, though each player only fires orders when selecting one of their own Gateways individually.
- **Canceling a queued unit while still selected refills the slot right away.** Deselect the Gateway or call `setPaused(p, 1)` to pause auto-filling before canceling.
- **Shortened build time is only for the demo clip.** The stage lowers [Units.dat - Build Time](ref:eud-660428) to `18` to show refills quickly; the exact same card works at stock build time (`600`).
- **Keep local keys separate from synced production.** The queued train commands travel as normal game commands in multiplayer, whereas the demo's `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
