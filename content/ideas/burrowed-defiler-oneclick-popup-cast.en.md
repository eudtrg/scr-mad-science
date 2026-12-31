# Burrowed Defilers That Pop Up, Cast and Re-Burrow

> Disguises a human player's above-ground Defiler as a Dark Templar for 1 frame to attach a military AI record. Once burrowed, all three spell buttons stay lit: a single underground click makes it unburrow, cast above ground, and burrow back down.

![Demo video](result/video.mp4)

## What the video shows
Two mirrored halves each hold 1 burrowed blue Defiler, 6 Zerglings, and two red Marine squads (6 near, 4 far). Both Defilers belong to human player P1 with `250` energy. The bottom HUD explains the split and invites the player to select a Defiler and click once.

- **Left (ordinary burrowed Defiler)**: burrowed under stock rules. Selecting it shows only Unburrow on the command card, with no spell buttons available underground.
- **Right (military-AI bound Defiler)**: keeps Dark Swarm, Plague and Consume lit while underground. Clicking Dark Swarm once on the near Marines makes it unburrow, cast above ground, and burrow again `21–29` frames after cast detection. Both Zergling packs then charge; only the right pack wipes its 6 Marines under Dark Swarm, and one more underground click casts Plague on the far 4 Marines before re-burrowing.
- **`[L]` Reset**: clears clouds and squads and rebuilds both halves from scratch.

## Concepts
```
 ① Setup          ── unlock 4 techs (Burrow/Swarm/Plague/Consume) + 1 off-screen cast to disable autocast
     │
 ② 1-frame bind   ── Frame T  : above-ground Defiler Unit Type -> 61 (Dark Templar) + RunAIScriptAt("PB3F", home)
     │               Frame T+1: Unit Type -> 46 (Defiler) · keeps military AI record -> burrows on its own
     ▼
 ③ One-click pop  ── while burrowed (Order 117), spell buttons stay lit -> click inserts Order 118 (Unburrow) first
                     casts spell above ground -> idle, home and tech checks run Order 116 (Burrow) back to 117
```

### ① Giving a human Defiler a military AI record — one-frame Dark Templar disguise
→ Concept card: [AI script buffer and live execution](../../concepts/aiscript-buf.md) · [Temporary unit type swap](../../concepts/type-swap.md)

The engine already lets a Defiler (`46`) with a military AI record keep spell buttons enabled underground, queue Unburrow ahead of a spell click, and burrow automatically when idle at its home region. Giving a human player's Defiler that record once requires no ongoing triggers afterwards.
- `prepare()` writes a 2-byte script (`0x26` bind Dark Templar, `0x24` stop) into free space at the end of the table pointed to by [AIScript pointer](ref:eud-68c104).
- **Frame `T`**: while the Defiler stands **above ground** inside its `home` location, `beginBind()` sets invincibility and `15`-tick timers, then swaps [Unit Type](ref:cunit-64) to Dark Templar (`61`). `runBind()` briefly points `"PB3F"` to the 2-byte script, calls `RunAIScriptAt("PB3F", home)`, and immediately restores `"PB3F"`.
- **Frame `T+1`**: once the script attaches the military AI record, `finishBind()` restores [Unit Type](ref:cunit-64) to Defiler (`46`), aligns [Order Target X](ref:cunit-58) to its current spot so it does not walk to region center, clears invincibility, and zeroes any [Shield Points](ref:cunit-60) gained during the 1-frame disguise.

```eps
function beginBind(u) {
    if (isAlive(u) == 0 || getUid(u) != UID_DEFILER || isBurrowed(u)) return 0;
    dwwrite(u + 0xDC, dwread(u + 0xDC) | INVINCIBLE); // block hits & attacks during 1f disguise
    bwrite(u + 0x54, 15); bwrite(u + 0x55, 15); bwrite(u + 0x56, 15);
    wwrite(u + 0x64, UID_DARK_TEMPLAR);               // 1-frame Dark Templar (61) disguise
    return 1;
}

function finishBind(u) {
    if (isAlive(u) == 0 || getUid(u) != UID_DARK_TEMPLAR) return 0;
    wwrite(u + 0x64, UID_DEFILER);                    // restore Defiler (46), keeping AI record
    dwwrite(u + 0x58, dwread(u + 0x28));              // stay put instead of walking to region center
    dwwrite(u + 0xDC, dwread(u + 0xDC) & NOT_INVINCIBLE);
    dwwrite(u + 0x60, 0);                             // strip Protoss shield gained on frame T
    bwrite(u + 0x54, 0); bwrite(u + 0x55, 0); bwrite(u + 0x56, 0);
    return 1;
}
```

### ② Opening tech and silencing initial autocast
Although the disguise lasts a single frame, clean manual control needs two setup steps.
- **Unlock all four techs**: `openDefilerTech()` enables Burrow (`11`), Dark Swarm (`14`), Plague (`15`) and Consume (`16`) in [SC Technologies Available (0-23)](ref:game-dd34) and [SC Technologies Researched (0-23)](ref:game-de54). The stage also sets Defiler energy upgrade (`32`) in [SC Upgrades Researched (0-45)](ref:game-e1c0) for `250` energy.
- **Off-screen primer cast (`quietAutocast`)**: an AI-bound Defiler autocasts until its player has cast one spell. Binding an off-screen Defiler (`silencer`) once per match and issuing one [Use Ability (Dark Swarm)](ref:dat-orders-119) satisfies that flag so all later bound Defilers wait strictly for player clicks.

### ③ Underground click → surface cast → idle re-burrow
→ Concept card: [Current order](../../concepts/current-order.md)

Once the bound Defiler burrows into Order 117 ([Idle (Burrowed)](ref:dat-orders-117)), its three spell buttons stay enabled.
- Clicking a target in range with Dark Swarm or Plague makes the command handler insert Order 118 ([Unburrow](ref:dat-orders-118)) ahead of the spell. The Defiler accepts the order underground, then **surfaces to cast above ground**.
- After casting, it passes idle, home-arrival and tech checks before running Order 116 ([Burrow](ref:dat-orders-116)) back to Order `117`. Returning to burrowed idle takes `21–29` frames after cast energy drop, leaving a brief above-ground exposure window.

## Caveats
- **Any real Dark Templar of the same player on frame `T` gets bound too.** Opcode `0x26` binds every Dark Templar (`61` or hero `74`) owned by that player, so check `hasDarkTemplar()` beforehand.
- **Bind the Defiler above ground inside its home location.** `beginBind()` rejects already-burrowed Defilers, and enemies should stay clear until it finishes burrowing on its own.
- **The Defiler stays exposed briefly after casting.** Re-burrowing waits for idle checks and the burrow animation (`21–29` frames), so nearby enemies can hit it during that gap.
- **Keep AI script buffer edits and binding in synced code.** The demo's `[L]` reset key reads local [Virtual Key Array](ref:eud-596a18) for single-player use; in multiplayer, every client must run binding and resets on the same frame. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
