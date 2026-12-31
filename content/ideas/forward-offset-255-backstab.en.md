# Missiles Spawning Past the Target to Hit From Behind

> Changes one byte — the forward spawn offset of Artanis's air weapon from 5 to 255. Firing at close range spawns both homing missiles far beyond the target along the shooter's heading, where stock launch spin whips them back into its rear.

![Demo video](result/video.mp4)

## What the video shows
Over black space, blue P1 fighters fire air missiles at red P2 Dropships (`25` HP for showcase pacing) placed `128` pixels away. The bottom HUD shows the active mode, round and kill count.

- **`[J]` Compare (Act 1, 2 rounds)**: top Mojo (weapon `76`, stock offset `5`) and bottom Artanis (weapon `115`, offset `255`) start facing west, snap-turn 180° east, and fire together. Mojo's missiles launch from his nose straight into the Dropship's front, while Artanis's pair materialize `127` pixels past the Dropship and carve white U-turn arcs straight into its rear.
- **`[K]` 3-Angle (Act 2, 3-angle pursuit)**: one Artanis flies to three positions around a central Dropship — West (aiming East), Northwest (aiming Southeast), and East (aiming West). Each Dropship spawns facing Artanis, and from all three headings the missiles materialize on the far side and whip back in.
- **`[L]` Reset**: restores weapon `115`'s forward offset to `5` and fires a stock verification round.

## Concepts
```
 ① Single-byte forward offset ── Weapon 115 (Artanis air) Graphics X Offset: 5 -> 255
     │                           all other 23 columns and Mojo's Weapon 76 stay stock
     ▼
 ② Heading-vector projection  ── spawn point = shooter pos + (dir_vec[Current Direction 1] * 255) >> 8
     │                           with ~128 px spacing, missiles materialize ~127 px past the target
     ▼
 ③ Stock twin-homing U-turn   ── stock Anti-Matter launch spread (±90°) + homing behavior (1) take over
                                 both missiles arc wide behind the target and slam into its back
```

### ① Pushing the missile spawn point past the target with one byte
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md) · [Flingy](../../concepts/flingy.md)

[Weapons.dat - Graphics X Offset](ref:eud-657910) (column 20 of weapons data, 1 byte) sets how far forward from the shooter's center a newly created projectile appears.
- Artanis's (`88`) air weapon `115` (Anti-Matter Missiles) uses a stock value of `5` pixels. Setting that single byte to `255` shifts missile creation `255` pixels ahead along the shooter's heading.
- Mojo (`80`) fires an identical twin homing missile through a separate row (weapon `76`), so leaving weapon `76` at `5` creates a clean side-by-side comparison.

```eps
const W_FWD_OFFSET = 0x657910;  // Weapons.dat - Graphics X Offset (1B x 130)
const WEP_MOJO_AIR = 76;        // Mojo air weapon (kept at stock 5)
const WEP_ART_AIR  = 115;       // Artanis air weapon (5 -> 255)

function apply() {
    init();
    bwrite(W_FWD_OFFSET + WEP_ART_AIR, 255); // single-byte patch
}
```

### ② Shooter heading projection — beyond the aim line, not the target's back
The bullet spawn routine never reads which way the target is facing; it uses only the **shooter's position ([Position X](ref:cunit-28)/Y) and facing ([Current Direction 1](ref:cunit-21))**.
- The engine looks up the 256-direction unit vector for the shooter's facing, multiplies both X and Y components by `255`, shifts right by `8` (`>> 8`), and adds them to the shooter's position.
- That projection works identically on cardinal shots (East `64`, West `192`) and diagonal shots (Southeast `84`), placing the spawn point directly along the shooter-to-target line past the target.
- At ~`128` pixels separation (matching weapon `115`'s stock `128`-pixel range), `255` pixels forward places the missiles ~`127` pixels past the Dropship.

### ③ Stock twin homing and stage target tuning
- Stock Anti-Matter Missiles fire two homing (`Behavior = 1`) projectiles with wide initial spread. Appearing beyond the target makes both split outward, whip 180° through white smoke arches, and strike from behind.
- The demo sets target Dropships to `25` HP (weapon `115` deals `28` base damage vs `1` Dropship armor) for clean single-salvo pacing, and spawns Act 2's Dropships facing Artanis via [Units.dat - Start Direction](ref:eud-6605f0) so each far-side launch hits its tail cleanly.

## Caveats
- **Spawn location follows the shooter's heading, not the target's back.** If the target faces away, missiles still appear `255` pixels ahead of the shooter; the shooter must stand closer than `255` pixels for shots to spawn past the target.
- **Keep combat away from map borders.** A `255`-pixel (~8-tile) forward projection near the edge of the map can place spawn points against the boundary.
- **Weapon `115` is a global row shared by all Artanis units.** Mojo (`76`) and regular Scouts (`74`) use separate weapon rows and stay unaffected; call `reset()` to restore offset `5`.
- **Keep table writes and scene controls synced.** The demo relays local [Virtual Key Array](ref:eud-596a18) `[J]`/`[K]`/`[L]` input through alliance packets so every multiplayer client toggles on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
