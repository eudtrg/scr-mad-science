# Hallucinations That Multiply From Their Own Command Card

> Adding the Hallucination button to the shared hallucination command card and switching its order check to a hallucination-friendly list lets illusions cast the spell themselves. Newborn copies inherit the same card, turning 2 Zealots into 42 in three casts.

![Demo video](result/video.mp4)

## What the video shows
Two identical halves each hold one white allied original Zealot beside two blue P1 Zealot illusions. Every illusion beyond the starting pair comes purely from player drags and command-card clicks. The bottom HUD shows the illusion count on each side and whether the order check is open.

- **Left control half (check locked)**: selecting the two Zealot illusions shows the Hallucination button, but the stock technology validator refuses illusions so clicking the button and original leaves the count at 2.
- `[K]` **Allow check (right test half)**: switches the order validator to a hallucination-friendly list, then casts three times onto the white original Zealot. Each selected illusion spawns two copies that inherit the same card: cast 1 selects 2 (+4 → 6), cast 2 selects 6 (+12 → 18), and cast 3 selects the 12-unit cap out of 18 (+24 → 42).
- `[L]` **Reset**: clears all illusions and restores the starting pairs with the check locked.

## Concepts
```
 ① Append the Hallucination button to shared card 244 (condition: Always · action: Cast Spell)
    Every newly spawned Zealot hallucination inherits Button Set 244
        │
 ② Bypass the illusion refusal on Use Ability (Hallucination) (Order 148)
    Orders.dat Energy Technology: 20 (Hallucination) ─▶ 44 (None)
      └─ skips the tech validator that blocks illusions ─▶ uses the order requirement list
    Orders.dat Dat Requirement Offset[148] = 2 (stock list with 0xFF1E hallucination-allowed)
    Techdata.dat Energy Cost[20]           = 0 (illusions always have 0 energy)
        │
        ▼ Select illusions + click button + target outside original
 ③ Each selected illusion creates +2 copies ── 2 ─▶ 6 ─▶ 18 ─▶ 42 (3rd cast capped at 12 selected)
```

### ① Shared command card 244 — every newborn illusion inherits the button
→ Concept card: [Command card](../../concepts/button-set.md)

The demo's Zealot hallucinations receive shared [Button Set](ref:cunit-94) `244` upon creation. Copying row `244` from [s_button Offset](ref:eud-5187e8) into unused hero button space (`0x5166F8`), appending a sixth Hallucination button, and writing `0xFFFF` to [Current Button Set](ref:eud-68c14c) activates the new button immediately.
- Because the stock Hallucination visibility check hides the button from illusions, the button uses the stock Show Always function (`0x4282D0`) paired with the stock Cast Spell action (`0x423F70`).
- No per-frame trigger is needed: once card `244` is patched, every later generation of illusions inherits the button on birth and can cast right away.

```eps
const CARD_ROW    = 0x5187E8 + 244 * 12;          // shared command card 244 row
const ORDER_TECH  = 0x664E00 + 148;               // Orders.dat - Energy Technology[148]
const ORDER_NEEDS = 0x665580 + 148 * 2;           // Orders.dat - Dat Requirement Offset[148]
const TECH_ENERGY = 0x656380 + 20 * 2;            // Techdata.dat - Energy Cost[20]

function openCheck(on) {
    if (on != 0) bwrite(ORDER_TECH, 44);          // None (44): skip tech check -> use order list
    else         bwrite(ORDER_TECH, 20);          // restore stock Hallucination (20) tech check
}

function enable() {
    for (var i = 0; i < 25; i++) dwwrite(0x5166F8 + i * 4, dwread(0x515D68 + i * 4));
    const b = 0x5166F8 + 100;                     // 6th button: Hallucination (Show Always)
    dwwrite(b,        7 + 277 * 65536);
    dwwrite(b + 0x04, 0x4282D0);                  // Show Always
    dwwrite(b + 0x08, 0x423F70);                  // Cast Spell
    dwwrite(b + 0x0C, 20 * 65536);
    dwwrite(b + 0x10, 401 + 406 * 65536);
    dwwrite(CARD_ROW + 4, 0x5166F8);
    dwwrite(CARD_ROW, 6);
    wwrite(ORDER_NEEDS, 2);                       // hallucination-allowed requirement list
    wwrite(TECH_ENERGY, 0);                       // 0 energy cost
    SetMemoryX(0x68C14C, SetTo, 0xFFFF, 0xFFFF);
}
```

### ② Requirement redirect and zero energy — opening spell casts to illusions
→ Concept card: [Requirement table](../../concepts/unit-reqs.md)

Even with the button visible and [SC Technologies Researched (0-23)](ref:game-de54) researched, [Use Ability (Hallucination)](ref:dat-orders-148) points its [Orders.dat - Energy Technology](ref:eud-664e00) to [Hallucination](ref:dat-techdata-20), whose technology check rejects units with the hallucination bit (`0x40000000`) set in [Status Flags](ref:cunit-dc).
- Changing that byte to `44` ([None](ref:dat-techdata-44)) makes order validation skip the technology check and evaluate [Orders.dat - Dat Requirement Offset](ref:eud-665580) instead.
- Pointing that offset to `2` (a stock requirement list carrying the `0xFF1E` hallucination-allowed opcode) and setting [Techdata.dat - Energy Cost](ref:eud-656380) to `0` lets zero-energy illusions clone any targeted unit into two fresh copies apiece.

## Caveats
- **The 12-unit selection cap limits the third cast.** Each cast adds twice the number of selected casters, so `2 → 6 → 18 → 42` rather than tripling all 18 on the third wave.
- **Target a valid unit outside the selection with open landing space.** A caster ordered to copy itself is skipped, and full unit slots or cramped terrain can block spawns.
- **Card 244 and zero energy cost have map-wide side effects.** Mixed unit selections also display card `244` (so the Hallucination button appears there too), and real High Templars also cast Hallucination for `0` energy.
- **Apply DAT changes in synced code for multiplayer.** Order and cost tables are shared across all clients; the demo's `[K]` and `[L]` hotkeys read [Virtual Key Array](ref:eud-596a18) locally for single-player testing. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
