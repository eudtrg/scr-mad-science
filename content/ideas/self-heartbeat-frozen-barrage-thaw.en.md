# Two-Channel Thaw Volley for 88 Midair Homing Orbs

> Suspends 88 homing energy orbs across two channels in midair while waiting for a launch signal. Swapping one invisible heartbeat image's script per channel wakes the right 48 orbs first, then reloads a 48-orb arch to unleash all 88 at once.

![Demo video](result/video.mp4)

## What the video shows
Two snow lanes each hold 8 invincible friendly Dragoons facing a marching enemy squad (3 Ultralisks and 5 Hydralisks per lane). The bottom HUD displays both suspended orb counts and the release state.

- **Initial load (88 orbs suspended)**: hangs 40 real homing orbs on the left (`5×8` wall, Channel B) and 48 on the right (`6×8` wall, Channel A). Until signaled, all 88 stay in midair without losing lifetime.
- `[J]` **Wake the right side**: opens only Channel A. While the left 40-orb wall stays frozen, the right 48 orbs track and clear the moving right squad.
- `[K]` **Reload right 48-orb arch**: respawns the right squad and stacks 48 fresh orbs in a 6-row semicircular arch on Channel A, restoring 88 simultaneous orbs (40 left + 48 right).
- `[L]` **Wake all 88 and restart**: opens Channel A and B together. Both the left wall and right arch unleash onto both squads until active bullets hit `0`, then restores all DAT tables and restarts.

## Concepts
```
 ① Midair hang       ── orb image (547) uses script 68, which never sends a launch signal
        │               waiting in state 0: movement and lifetime countdown both pause
        ▼
 ② 2-channel beat    ── body script spawns an invisible seed overlay (224)
        │               ├─ Channel A (right): script 2  → self-spawns image 59 every 2 ticks
        │               └─ Channel B (left) : script 17 → self-spawns image 58 every 2 ticks
        ▼
 ③ Channel release   ── swap image 59 or 58's Iscript ID to missile script (257) for 6 ticks
        │               the next child born on each orb in that channel signals its own orb
        ▼
 ④ Homing & return   ── orb enters homing flight → 150 splash impact → bullet count returns to 0
```

### ① Midair suspension and height layout — lifetime pauses until signaled
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

Dragoon weapon `66` uses [Weapons.dat - Behavior](ref:eud-656670) `1` (fly to target), [Weapons.dat - Effect](ref:eud-6566f8) `3` (splash sparing allies), [Weapons.dat - Remove After](ref:eud-657040) `255` and [Weapons.dat - Damage Amount](ref:eud-656eb0) `150`, linking [Weapons.dat - Graphics](ref:eud-656ca8) to an energy-orb flingy (`173`), sprite (`510`) and image (`547`).
- Setting orb image `547`'s [Images.dat - Iscript ID](ref:eud-66ec48) to script `68` (no launch signal) keeps shots waiting in [state](ref:cbullet-4d) `0`, pausing both flight physics ([Flingy.dat - Top Speed](ref:eud-6c9ef8), [Flingy.dat - Acceleration](ref:eud-6c9c78), [Flingy.dat - Turn Radius](ref:eud-6c9e20), [Flingy.dat - Movement Control](ref:eud-6c9858)) and lifetime countdown.
- Firing Dragoons in mirrored pairs on reserved ticks ([Movement Flags](ref:cunit-20) `0x08`, [Ground Weapon Cooldown](ref:cunit-55), [Order Queue Timer](ref:cunit-85)) lets each row write a distinct [Weapons.dat - Graphics Y Offset](ref:eud-656c20) to form exact walls and arches.

### ② Two-channel self-heartbeat — invisible child overlays chain every 2 ticks
→ Concept card: [Images and iscript](../../concepts/iscript.md)

Body script `68` attaches shadow overlay `224` on birth. Images `224`, `59` and `58` all use [Images.dat - Drawing Function](ref:eud-669e28) `3` (zero-distortion cloak) so they stay invisible.
- Before firing, `arm(CH_A)` writes script `2` (`wait 2`, spawn `59`, `end`) into `224`'s [Images.dat - Iscript ID](ref:eud-66ec48), and `arm(CH_B)` writes script `17` (`wait 2`, spawn `58`, `end`).
- Image `59` runs script `2` and `58` runs script `17`, so every waiting orb keeps spawning a fresh invisible child of its own channel every 2 ticks.

```eps
// Arm the channel before firing (overlay 224 branches into Channel A=59 or Channel B=58)
function arm(channel) {
    if (channel == CH_A) dwwrite(I_SCRIPT + IMAGE_SEED * 4, CHAIN_A);
    else                 dwwrite(I_SCRIPT + IMAGE_SEED * 4, CHAIN_B);
}
// Wake channels: swap beat image 59 and/or 58's Iscript ID to missile script (257) for 6 ticks
function wake(channels) {
    if ((channels & CH_A) != 0) { dwwrite(I_SCRIPT + BEAT_A * 4, SCRIPT_MISSILE); leftA = 6; }
    if ((channels & CH_B) != 0) { dwwrite(I_SCRIPT + BEAT_B * 4, SCRIPT_MISSILE); leftB = 6; }
}
// Call every frame: auto-close back to the chain script after 6 ticks so future orbs hang again
function step() {
    if (leftA > 0) { leftA -= 1; if (leftA == 0) dwwrite(I_SCRIPT + BEAT_A * 4, CHAIN_A); }
    if (leftB > 0) { leftB -= 1; if (leftB == 0) dwwrite(I_SCRIPT + BEAT_B * 4, CHAIN_B); }
}
```

### ③ Per-channel release and clean bullet return
Calling `wake(CH_A)` flips image `59`'s [Images.dat - Iscript ID](ref:eud-66ec48) to `257`, so within 2 ticks each right-lane orb's next child runs `257` and signals its own orb to launch.
- Channel B (`58`) stays on script `17`, leaving the 40 left orbs suspended. Calling `wake(CH_A + CH_B)` switches both cells (`59` and `58`) to `257`, releasing all 88 until [Bullet Pool In-Use Count](ref:eud-64debc) returns to `0`.

```eps
// Restore all 27 backed-up DAT entries only while zero orbs remain in the air
function restoreAll() {
    if (savedCount == 0) return;
    visitAll(M_RESTORE);
    leftA = 0; leftB = 0;
}
```

## Caveats
- **Restore global tables only when zero orbs are airborne.** Because 27 weapon, flingy ([Flingy.dat - Sprite](ref:eud-6ca318)), sprite ([Sprites.dat - Image](ref:eud-666160), [Sprites.dat - Visible](ref:eud-665c48)) and image entries are edited, wait until [Bullet Pool In-Use Count](ref:eud-64debc) reaches `0`.
- **Stay below the 100-bullet global cap.** Keeping simultaneous orbs at 88 (136 cumulative per full cycle) leaves headroom for other projectiles.
- **Opening a channel wakes every orb on that beat image.** Rather than a single-cell global broadcast, each orb's next child reads its channel's [Images.dat - Iscript ID](ref:eud-66ec48), so opening both lanes updates both cells.
- **Every Dragoon shares weapon 66's table row.** Changes to [Weapons.dat - Cooldown](ref:eud-656fb8) and [Weapons.dat - Graphics Y Offset](ref:eud-656c20) apply globally while active.
- **The `[J]`, `[K]` and `[L]` hotkeys poll local keys.** They read [Virtual Key Array](ref:eud-596a18) for single-player viewing; in multiplayer, run loading and `wake` through synced commands on the same frame for all players. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
