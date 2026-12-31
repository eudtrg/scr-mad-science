# An Archon That Drains Enemy Mana to Recharge Shields

> With zero Shield Batteries on the map, assigns the shield-recharge order directly to an Archon with enemy casters as the source. It drains an enemy High Templar and Battlecruiser to fill 350 shields, leaving them short on energy before wiping both out.

![Demo video](result/video.mp4)

## What the video shows
Two symmetrical chambers stand side by side. Both Archons start with `0/350` shields, both enemy High Templars start with `95` energy (Psionic Storm costs `75`), and both enemy Battlecruisers start with `25` HP and `175` energy (Yamato Gun costs `150`). There are `0` Shield Batteries anywhere on the map.

- `[J]` **Run**: only the right Archon connects to the enemy High Templar and then the Battlecruiser as recharge sources. As enemy energy drops, the right Archon's shields rise from `0` to `350`, and the drain continues even after the Battlecruiser starts flying away. Right after the siphon finishes, the right High Templar is left at `1` energy and the right Battlecruiser at `102`. When Yamato Gun and Psionic Storm orders fire in both chambers, the left Archon goes down, while the right Archon stands at full shields against low-mana enemies and destroys both.
- `[L]` **Reset**: rebuilds both chambers back to the opening standby state.

## Concepts
```
 ① Pre-guard the donor's secondary order
    Enemy caster's Secondary Order ID = 68 · Secondary Order State = 3
    (skips the init working-animation request to prevent a dolmen)
        │
        ▼
 ② Inject the recharge order directly on the Archon
    Order Target Unit = enemy caster · Main Order State = 0 · Main Order ID = 66
    (bypasses normal friendly Shield Battery command checks)
        │
        ▼
 ③ Active drain (state 3)
    Each update converts up to 2.5 enemy Energy → 5 Archon Shield Points · skips range recheck
        │
        ▼
 ④ Outcome
    Archon shields 0 → 350 · enemy mana HT 1 (<75) / BC 102 (<150) → Archon clears both
```

### ① Injecting the recharge order directly — pulls enemy mana with no Battery
→ Concept card: [Current order](../../concepts/current-order.md)

Normally, issuing a shield-recharge command checks whether the clicked target is an allied Shield Battery. Writing the unit's order fields directly skips that input validation and runs [Recharge Shields (Unit)](ref:dat-orders-66) straight away.
- Write the enemy caster into the Archon's [Order Target Unit](ref:cunit-5c), copy its coordinates into [Order Target X](ref:cunit-58) and [Order Target Y](ref:cunit-5a), zero [Main Order State](ref:cunit-4e) and [Main Order Timer](ref:cunit-54), and set [Main Order ID](ref:cunit-4d) to `66`.
- Once in state `3`, each update drains up to `2.5` [Energy](ref:cunit-a2) from the source and adds up to `5` [Shield Points](ref:cunit-60) to the receiver (2 shields per 1 energy).
- State `3` skips further distance checks. When the Battlecruiser begins flying away during the second drain, the siphon keeps going until the Archon hits `350` shields, then closes through [Harvesting Interrupted - Recharge Shields](ref:dat-orders-91).

### ② Donor secondary-order guard — prevents a dolmen on non-Battery units
→ Concept card: [Images and iscript](../../concepts/iscript.md)

When [Recharge Shields (Unit)](ref:dat-orders-66) enters state `2`, it checks whether the donor's [Secondary Order ID](ref:cunit-a6) is `68` ([Shield Battery Is Recharging](ref:dat-orders-68)). If not, the engine initializes that secondary order from state `0` and requests working animations (`19`/`20`), which High Templars and Battlecruisers lack — spawning a stray rock.
- Pre-setting the donor's [Secondary Order ID](ref:cunit-a6) to `68` and [Secondary Order State](ref:cunit-e2) to `3` skips initialization and those animation requests for these casters.
- `armManaDonorGuard` writes the 4-byte value `0x00030000` at [Resource Type](ref:cunit-e0) so the upper 2 bytes ([Secondary Order State](ref:cunit-e2)) become `3`, while saving and restoring [Visibility Status](ref:cunit-e4) in the same pass.

```eps
// Donor guard before siphoning: preset secondary order 68 state 3 to skip Battery working animations
function armManaDonorGuard(donor) {
    if (!isAliveUnit(donor)) return 0;
    bwrite(donor + 0xA6, 68);               // Secondary Order ID = Shield Battery Is Recharging
    var vis = dwread(donor + 0xE4);         // preserve Visibility Status
    dwwrite(donor + 0xE0, 0x00030000);      // Secondary Order State (+0xE2) = 3
    dwwrite(donor + 0xE4, vis);
    return 1;
}

// Start Recharge Shields (66) on the Archon with the guarded enemy caster as its source
function startEnemyManaSiphon(receiver, donor) {
    if (!isAliveUnit(receiver) || !isAliveUnit(donor)) return 0;
    if (wread(donor + 0xA2) == 0) return 0; // check Energy
    armManaDonorGuard(donor);
    dwwrite(receiver + 0x5C, donor);        // Order Target Unit
    wwrite(receiver + 0x58, wread(donor + 0x28));
    wwrite(receiver + 0x5A, wread(donor + 0x2A));
    bwrite(receiver + 0x4E, 0);             // Main Order State = 0
    bwrite(receiver + 0x54, 0);             // Main Order Timer = 0
    bwrite(receiver + 0x4D, 66);            // Main Order ID = Recharge Shields (Unit)
    return 1;
}
```

### ③ Mana drop and counterattack — pulls casters below spell cost
Filling `350` shields takes `175` energy. Draining the right High Templar (`95`) and then the Battlecruiser (`175`) leaves the High Templar at `1` energy and the Battlecruiser at `102`.
- Both sit below the `75` cost of [Use Ability (Psionic Storm)](ref:dat-orders-142) and the `150` cost of [Use Ability (Yamato Gun)](ref:dat-orders-113), so when both chambers receive cast orders together, only the left enemies unleash Storm and Yamato.
- While the left Archon falls, the right Archon keeps full shields and finishes off the `25`-HP Battlecruiser and the High Templar.

## Caveats
- **Always apply the donor secondary-order guard before siphoning.** Starting [Recharge Shields (Unit)](ref:dat-orders-66) on a caster without Battery working animations triggers a stray rock if the guard is omitted. A later secondary order on the donor can overwrite that state, so guard again before starting another siphon.
- **Enemy energy is not pinned at zero and regenerates normally.** The siphon stops once the receiver's shields fill up or the donor runs out of energy, so spell denial lasts only while enemy energy stays below spell cost.
- **Check unit liveness and non-zero energy first.** Verify [HP](ref:cunit-08), [Sprite](ref:cunit-0c), [Main Order ID](ref:cunit-4d) and [Energy](ref:cunit-a2) before injecting the order. No global DAT table is modified.
- **Hotkey triggers are synced through command packets.** The demo reads `[J]` and `[L]` from local [Virtual Key Array](ref:eud-596a18) and forwards them through unused P7/P8 [Player Alliances](ref:game-e544) bits so every client runs on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
