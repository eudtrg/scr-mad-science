# Battle Rewind: Fallen Squads Reassemble and Walk Back

> Hides fallen units on the spot and plays their death pools and collapse frames in reverse. Twelve Dragoons and enemy Hydralisks walk backward with matching shadows and gait frames, then the original Control Group 1 counterattacks alongside four arriving High Templar.

![Demo video](result/video.mp4)

## What the video shows
Two lanes stage the same 12 Dragoons vs. 16 Hydralisks clash side by side. The bottom HUD tracks surviving Dragoons per lane, units rewound (`<< Dragoons`), Control Group 1 (`Group 1`) and remaining enemy Hydralisks during the counterattack.

- **First clash**: In both lanes, twelve Dragoons march east, open fire and fall rank by rank. The top lane stays wiped out as the surviving Hydralisks advance across the corpses.
- **`[J]` Rewind the lower battle**: Only the lower lane runs backward. Blue Dragoon pools and red Hydralisk blood pools shrink back into bodies rising in reverse death order. The twelve Dragoons then walk 84 pixels backward while facing east with matching stock gait frames and shadows, and the Hydralisks retrace their own paths back to start.
- **Reinforcements and counterattack**: Near the end of the rewind, four High Templar walk in from the left. Once the squads settle back at start, Control Group 1 still selects all twelve original Dragoons, and four Psionic Storms plus a Dragoon volley wipe out all sixteen lower-lane Hydralisks before the Dragoons march east.

## Concepts
```
 During combat (per-tick log) ── stores position, HP, shields, facing and walk frame in arrays
        │
        ▼ death caught (Main Order ID == 0, HP == 0)
 ① Hide in place ── holds original at death spot with 1 HP · burrow bit skips cloak sound
        │           draws 1-tick collapse and pool frames on the exact same spot
        ▼ [J] start rewind
 ② Reverse death ── replays pool → 5 collapse steps (14 ticks Dragoon / 16 ticks Hydra) in reverse order
        │
        ▼ walk back
 ③ Shadow gait   ── 1×1 building box + order 155 steps hidden unit back · pairs body + shadow each tick
        │
        ▼ back at start
 ④ Restore live  ── clears collision/path/invinc/lock bits + restores idle & card → Group 1 fights again
```

### ① Hide in place — keep originals alive without cloak sounds
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

Rather than reviving deleted units, the lower lane intercepts each unit on the tick its [Main Order ID](ref:cunit-4d) drops to [Die](ref:dat-orders-0) with [HP](ref:cunit-08) at `0`.
- The unit is set back to `1` HP (`256`), given invincibility, path-exclude and burrow bits (`0x04200010`) in [Status Flags](ref:cunit-dc) with [Movement State](ref:cunit-97) frozen (`6`), and hidden in place by setting [Secondary Order ID](ref:cunit-a6) to [Cloak](ref:dat-orders-109). The burrow bit skips the cloak sound. The script checks [Is Cloaked](ref:cunit-96) and, each tick while the unit is hidden, clears [Visibility Status](ref:cunit-e4) to `0` and resets the [Cloak Detection Timer](ref:cunit-91) to `10` to prevent a detection update.
- Because the original unit never leaves its death spot for an off-map pen, its [Sprite](ref:cunit-0c), control group and [Kill Count](ref:cunit-8f) stay intact. After the rewind, recalling Group 1 puts all twelve original Dragoons in [Player 1 Selection Group](ref:eud-6284e8).

```eps
function hide(i) {
    const u = uP[i];
    maskwrite_epd(uE[i] + 55, 16, 16); // Status Flags: burrow bit (0x10) skips cloak sound
    bwrite(u + 0xA6, 109);             // Secondary Order ID: Cloak
    dwwrite(u + 0xE4, 0);              // Visibility Status: hidden from all players
    bwrite(u + 0x91, 10);              // Set Cloak Detection Timer to 10
}
```

### ② Two-stage corpse reassembly — stamping one static frame per tick
→ Concept card: [Images and iscript](../../concepts/iscript.md)

Dragoon and Hydralisk pools and collapse frames are stamped one tick at a time by temporarily patching [Sprites.dat - Image](ref:eud-666160), [Images.dat - Graphics Turns](ref:eud-66e860), [Images.dat - Use Full Iscript](ref:eud-66d4d8), [Images.dat - Iscript ID](ref:eud-66ec48) (static script `203`) and [Tileset](ref:game-ec) with the desired frame index, spawning a temporary dummy, and restoring every table immediately.
- Pools advance every 50 ticks, while the collapse window runs 14 ticks for Dragoons (visible leg frames `410–414`) and 16 ticks for Hydralisks (`204–211`) on the exact same schedule forward and backward.
- Pressing `[J]` steps the battle clock backward one tick at a time, shrinking the pools and raising each body in reverse death order.

### ③ Shadow-paired reverse walk and Group 1 recovery
→ Concept card: [Current order](../../concepts/current-order.md)

Once reassembled, each unit replays its logged position, [HP](ref:cunit-08), [Shield Points](ref:cunit-60) and heading ([Current Direction 1](ref:cunit-21)) in reverse.
- Shrinking [Units.dat - Building Dimensions](ref:eud-662860) to `1×1` (`0x00010001`) and issuing [Unknown CTF COP 2](ref:dat-orders-155) with [Order Target X](ref:cunit-58) moves the hidden original to the exact prior [Position X](ref:cunit-28) without collision pushback.
- While walking back, the original stays hidden as a matched body and shadow pair (`img + 1`) stamps each tick. All twelve Dragoons step backward 84 pixels facing east through the 8-step stock walk cycle (`136–255`, step 17), while Hydralisks retrace their own paths through a 7-step cycle (`85–187`). A brief stop animation sent via [Use Ability (Dark Swarm)](ref:dat-orders-119) and [Orders.dat - Animation](ref:eud-664d40) while hidden lets each Dragoon settle cleanly into its idle pose on arrival.
- Four High Templar walk in from the left near the end of the rewind. At the starting line, [Decloak](ref:dat-orders-110) reveals the originals, [Movement Flags](ref:cunit-20) and the collision, path-exclude, invincibility and order-lock bits are cleaned up, and idle orders plus [Button Set](ref:cunit-94) and [Current Button Set](ref:eud-68c14c) are restored. The twelve Dragoons in Control Group 1 fire a volley. The four newly arrived High Templar then take turns casting [Use Ability (Psionic Storm)](ref:dat-orders-142) once each.

```eps
// One rewind step: with 1×1 building dimensions, order 155 places the unit at exact prior pos
function place(i, pos) {
    const e = uE[i];
    dwwrite_epd(e + 0x58 / 4, pos);                 // Order Target X/Y
    maskwrite_epd(e + 0x84 / 4, 0, 0xFF00);         // Order Queue Timer = 0
    maskwrite_epd(e + 0x4C / 4, 155 << 8, 0xFFFFFF00); // Main Order ID = 155
}
```

## Caveats
- **Rewind depth is bounded by the recording buffers.** The demo allocates arrays for up to 56 units over 300 ticks of position, HP, shield, facing and walk-frame data; longer battles need proportionally sized buffers or coarser sampling.
- **Restore tables and tileset IDs inside the same tick.** Leaving [Tileset](ref:game-ec) or the patched image and unit rows modified across ticks disrupts graphics or placement for other units.
- **Both clashes include stage-tuned combat pacing.** After confirming live fire and first hits in both lanes, the stage aligns rank fall timing and adjusts counterattack weapon stats, restoring every weapon row afterward.
- **In multiplayer, route the rewind trigger through a synced channel.** Unit hiding, placement and table swaps are synced state, while the demo's `[J]` key reads [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
