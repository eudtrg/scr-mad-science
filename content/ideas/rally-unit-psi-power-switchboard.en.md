# A Gateway That Moves Base Power to Its Rally Unit

> A Pylon's next-provider link and a Gateway's rally-unit pointer share the exact same 4 bytes. Registering a Gateway into the provider list on a Pylon-free map turns any right-clicked friendly unit into the next power provider so cannons light up around it as it moves.

![Demo video](result/video.mp4)

## What the video shows
On a split battlefield with zero Pylons, dark Photon Cannons, a Gateway and clickable units (a Dragoon on the left, a Dragoon and Zealot on the right) stand on each side. Because dark and idle lit cannons look identical in stock graphics, sprite team color paints each cannon's live power state.

- **Left (unregistered Gateway, `[1]`)**: right-clicking the Dragoon sets only a normal rally link and all 3 left cannons stay dark (labeled `Normal gateway` on HUD; both Gateways share the same no-power-needed, click-through and invulnerable setup so only provider-list registration differs).
- **Right (power Gateway, `[2]`)**: right-clicking the Dragoon powers the 3 cannons above it to wipe out incoming Zerglings. Right-clicking the Zealot moves power to the right 3 cannons, and walking the Zealot slides the lit 3-cannon window along the row. Right-clicking empty ground cuts power off.
- `[L]` **Reset**: clears rally links and rebuilds the cannons and attackers.

## Concepts
```
 Pylon next-provider pointer (+0xFC)  ==  Production building Rally Unit pointer (+0xFC)
     │
 ① List registration ── zero Gateway +0xF8 and +0xFC, issue Order 164 (Script PSI Provider)
     │                   → Gateway becomes head of the global provider list with zero Pylons
     ▼ (select [2], right-click friendly Dragoon/Zealot)
 ② Rally = provider link ── Gateway+0xFC stores the clicked unit → walked as next psi provider
     │                      (whitelist checked · ground click or unit death clears back to 0)
     ▼ (carrier change or >= 8 px movement)
 ③ Force recount ── create and immediately remove 1 off-screen Kakaru (94) → triggers next-frame power pass
```

### ① Shared 4-byte union — a Gateway's rally unit becomes the next Pylon
→ Concept card: [Unit linked lists and free pool](../../concepts/unit-lists.md) · [Current order](../../concepts/current-order.md)

[Protoss Gateway](ref:dat-units-160)'s rally-unit pointer ([Rally - Rally Unit](ref:cunit-fc), `+0xFC`) occupies the exact same 4 bytes as a Pylon's next-provider link.
- Clearing [Rally - Rally Coordinates](ref:cunit-f8) and [Rally - Rally Unit](ref:cunit-fc) to `0` and writing [Script (PSI Provider)](ref:dat-orders-164) to [Main Order ID](ref:cunit-4d) places the Gateway at the head of the global psi provider list even though it is not a Pylon.
- Power calculation never checks the provider's unit type; it reads only [Player ID](ref:cunit-4c) and live coordinates ([Position X](ref:cunit-28), [Position Y](ref:cunit-2a)). Right-clicking a friendly unit therefore turns that unit's position into a live power field.

```eps
// Register the Gateway once as the sole head of the psi provider list
function registerSwitch(gate) {
    if (isAlive(gate) == 0) return 0;
    dwwrite(gate + 0xF8, 0);
    dwwrite(gate + 0xFC, 0);
    bwrite(gate + 0x4D, ORD_PSI_FIELD); // Script (PSI Provider, 164)
    bwrite(gate + 0x85, 0);
    return 1;
}
```

### ② Loop prevention and movement-driven power recounts
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md)

If a registered Gateway rallies onto itself, the provider list forms an infinite loop. Two safeguards prevent that completely.
- Setting the subunit bit (`0x10`) in [Units.dat - Advanced Flags](ref:eud-664080) only during creation makes both Gateways click-through so the mouse can never target them, while [Hotkeyed Unit](ref:game-d70) groups `[1]` and `[2]` select them. Clearing bit `0x80000` (RequiresPsi) on [Protoss Gateway](ref:dat-units-160) lets both accept right-clicks without power.
- Every frame, `stepSwitch()` verifies [Rally - Rally Unit](ref:cunit-fc) and immediately zeroes out self-links or anything other than same-owner Zealots (`65`) and Dragoons (`66`).
- Because Protoss power recalculates only when the engine's refresh flag is raised, `stepSwitch()` spawns and immediately removes one off-screen [Kakaru (Twilight Critter)](ref:dat-units-94) at `(1984, 1984)` whenever the carrier changes or moves at least `8 pixels` along either axis.

```eps
// Every frame: validate the link and trigger a Kakaru(94) create/remove recount on change or 8 px move
function stepSwitch(gate, helperLoc, owner) {
    if (isAlive(gate) == 0) return;
    var dirty = 0;
    var carrier = dwread(gate + 0xFC);
    if (carrier != 0 && isAllowedCarrier(gate, carrier) == 0) {
        dwwrite(gate + 0xFC, 0); carrier = 0; rejected += 1; dirty = 1;
    }
    if (carrier != lastCarrier) dirty = 1;
    if (carrier != 0) {
        var x = wread(carrier + 0x28); var y = wread(carrier + 0x2A);
        if (absDiff(x, lastX) >= MOVE_STEP || absDiff(y, lastY) >= MOVE_STEP) dirty = 1;
        if (dirty != 0) { lastX = x; lastY = y; }
    }
    lastCarrier = carrier;
    if (dirty != 0) requestRecount(helperLoc, owner); // create & remove Kakaru(94)
}
```

## Caveats
- **Do not mix regular Pylons onto the same map.** The first right-click overwrites the Gateway's `+0xFC` link and detaches any Pylons behind it.
- **Keep the registered Gateway invulnerable and never remove it.** Automatic provider unlinking on death runs only for Pylons, so destroying a registered Gateway leaves a broken list head.
- **Keep both click-through creation and the per-frame carrier whitelist.** Any cycle in the provider list hangs power recalculation.
- **Moving carriers need explicit recount triggers.** Right-click rallying alone does not re-evaluate power each step, so the map spawns and removes a hidden helper unit on carrier change or movement.
- **The `[L]` reset reads the local [Virtual Key Array](ref:eud-596a18) for single-player use.** Changing each cannon sprite's [Player ID](ref:csprite-0a) colors its trim to show power without changing ownership. To keep the rally units out of combat, the demo sets [Units.dat - Ground Weapon](ref:eud-6636b8) for Dragoons and Zealots and [Units.dat - Air Weapon](ref:eud-6616e0) for Dragoons to `130` (no weapon). → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
