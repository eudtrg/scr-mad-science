# Optical Flare That Blinds Defense Towers and Bunkers

> Tweaks two targeting bytes so Medics can cast Optical Flare on buildings. Blinded Photon Cannons, Missile Turrets and Spore Colonies lose detection against cloaked attackers, and a Bunker without outside vision drops to 2-tile sight and fires only at point-blank targets.

![Demo video](result/video.mp4)

## What the video shows
A split desert arena pits a stock defense line on the left (P3) against a blinded test line on the right (P2). Shared vision between P2 and P3 is off so left buildings never leak sight to the right. The bottom HUD tracks surviving towers, right-side shots and Bunker kills.

- `[J]` **Act 1 — Detector lobotomy**: three Medics cast Optical Flare onto the right Photon Cannon, Missile Turret and Spore Colony, then exit. Identical cloaked squads (2 Cloaked Wraiths and 2 Dark Templars) strike both sides at once: the stock left towers detect and destroy all 4 attackers with 3/3 towers intact, while the blinded right towers log 0 shots and all 3 are destroyed.
- `[K]` **Act 2 — Bunker myopia**: both Bunkers load 4 Marines and only the right Bunker is hit with Optical Flare. First, two 52 HP Hydralisks patrol in front of each Bunker (180 px horizontal center gap on the right, outside 2-tile sight): the stock left Bunker kills both, while the blinded right Bunker fires 0 shots. The HUD labels `>2-Tile Sight` and `2-Tile Sight` mark the target's phase outside versus entering that fixed 2-tile sight, not a changing sight stat. Once the right Hydralisks step up to 72 px horizontal center distance, all 4 Marines inside erupt and kill both.
- `[L]` **Reset**: rebuilds the active act from its starting layout.

## Concepts
```
 Stock Order 185 (Cast Optical Flare)
   Use Weapon Targeting = 0 ── spell target validator ── rejects buildings
                                       │
 ① 2-byte DAT edit                     ▼
   orders.dat Use Weapon Targeting: 0 ─▶ 1  (switches to weapon target flags)
   weapons.dat Target Flags low:  0x02 ─▶ 0x03 (Ground + Air, no Non-Building bit)
                                       │
 ② Stock engine blind effect on hit    ▼
   Sets Blind State bit on the target building
     ├─ Detector check fails ── Photon Cannon, Turret & Spore miss cloaked foes
     └─ Own sight returns 2 tiles ── Bunker without outside sight fires only up close
```

### ① Switching target checks — let weapon flags replace the spell check
→ Concept card: [Weapon behaviors and spell-order attacks](../../concepts/spell-weapons.md)

In stock data, [Use Ability (Optical Flare)](ref:dat-orders-185) has [Orders.dat - Use Weapon Targeting](ref:eud-664b00) set to `0`, which sends casts through the spell validator that rejects structures. Meanwhile, [Optical Flare](ref:dat-weapons-107) already has [Weapons.dat - Target Flags](ref:eud-657998) set to `0x0002` (Ground) with the Non-Building bit (`0x10`) unset.
- Changing Order 185's Use Weapon Targeting byte to `1` switches targeting to the weapon-flag path. Any normal ground building that passes the remaining weapon checks (such as not being invulnerable in [Status Flags](ref:cunit-dc)) becomes a valid Optical Flare target.
- Adding the Air bit (`0x01`) to weapon 107's Target Flags low byte (`0x03`) keeps air units and lifted Terran buildings targetable as well.
- No per-frame hook is required; only those two bytes change, and saving the originals lets you restore stock targeting at any time.

```eps
const ORD_USE_WPN_TGT = 0x664B00; // Orders.dat - Use Weapon Targeting
const WPN_TGT_FLAGS   = 0x657998; // Weapons.dat - Target Flags

function applyBuildingFlare() {
    if (saved == 0) init();
    bwrite(ORD_USE_WPN_TGT + 185, 1);                  // switch to weapon target flags
    bwrite(WPN_TGT_FLAGS + 107 * 2, origTgtFlagsLo | 1); // 0x02 -> 0x03 (Ground + Air)
}

function restoreStock() {
    if (saved == 0) init();
    bwrite(ORD_USE_WPN_TGT + 185, origUseWpnTgt);
    bwrite(WPN_TGT_FLAGS + 107 * 2, origTgtFlagsLo);
}
```

### ② Building detector failure and 2-tile sight — stock blind logic stays intact
→ Concept card: [Shared vision, fog and detection](../../concepts/vision-fog.md)

When Optical Flare hits a building, the engine sets the caster's player bit in [Blind State](ref:cunit-123) just as it does on mobile units. Because neither vision nor detection exempts structures, both effects run immediately.
- **Lost detection**: the detector check fails whenever Blind State is non-zero. While the blind state remains set, completed Photon Cannons, Missile Turrets and Spore Colonies cannot reveal cloaked units.
- **2-tile Bunker sight**: the sight helper returns `2` tiles instead of [Units.dat - Sight Range](ref:eud-663238) whenever Blind State is non-zero. The embarked Marines keep their full weapon range, so the Bunker fires only at point-blank targets when no other unit or ally shares vision over the area.

## Caveats
- **Self sight drops to 2 tiles, not weapon range.** Any nearby friendly unit, building or shared vision lets a blinded Bunker fire out to full Marine range as usual.
- **Detection fails only while Blind State stays set.** The building's Detector trait is not erased; clearing the blind state restores detection.
- **Both DAT bytes are global across all players.** Calling `restoreStock()` restores future targeting rules without clearing Blind State on already blinded buildings.
- **Invulnerable buildings remain immune.** The weapon-flag target path still rejects invulnerable targets.
- **Apply the patch on the same frame for every player in multiplayer.** The demo reads local hotkeys from [Virtual Key Array](ref:eud-596a18) and relays them through unused [Player Alliances](ref:game-e544) bits. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
