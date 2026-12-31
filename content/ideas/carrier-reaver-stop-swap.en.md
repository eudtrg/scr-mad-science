# Carriers and Reavers With Swapped Stop Commands

> Swaps the Stop button callbacks and order requirements between Carriers and Reavers alongside two safety tweaks. Stopping a Carrier detonates all 8 or 24 launched Interceptors in mid-air, while stopping a Reaver recalls mid-flight Scarabs back into its bay.

![Demo video](result/video.mp4)

## What the video shows
Three showcase modes run on a Space Platform arena. Carriers engage an enemy structure on the top lane while Reavers face enemy Siege Tanks below, and the bottom HUD tracks Interceptor self-destructs, Scarab recalls and bay counts.

- `[H]` **Standard Duo**: 1 Carrier (8 Interceptors) and 1 Reaver (5 Scarabs loaded) engage. Pressing Stop (`S`) on the Carrier blows up all 8 launched Interceptors in mid-air; pressing Stop (`S`) on the Reaver turns a mid-flight Scarab back toward its host so it docks inside and restores the bay count.
- `[J]` **Hero Duo**: 1 Gantrithor (8 Interceptors) and 1 Warbringer share the same command cards and reproduce both the 8-Interceptor detonation and Scarab recall.
- `[K]` **Armada Finale**: 3 Carriers (8 each, 24 total) and 3 Reavers (5 each, 15 total) engage together. One Stop command detonates all 24 Interceptors, and a Stop command on the 3 Reavers recalls all 3 mid-flight Scarabs back to 15 total in the bays.
- `[L]` **Reset**: restarts the active mode from scratch.

## Concepts
```
 Carriers and Reavers share the exact same out-hangar child list (+0xC4)
        │
 ① Swap Stop buttons & order requirements (6 fields, 15 bytes written)
   Carrier/Gantrithor Stop ──▶ Order 7  (Stop Reaver)  ──▶ Order 165 (Fatal) to launched children
   Reaver/Warbringer Stop  ──▶ Order 52 (Stop Carrier) ──▶ Order 69  (Return) to launched children
        │
 ② Two tuning adjustments
   Interceptor max shields 40→41 (safe Order 64→69 transition)
   Scarab elevation level  4→12  (clears Reaver collision so Order 69 reaches ≤10 px to dock)
```

### ① Swapping two Stop orders that walk the same hangar list
→ Concept card: [Command card](../../concepts/button-set.md) · [Transport slots and subunits](../../concepts/transport-and-subunits.md) · [Requirement table](../../concepts/unit-reqs.md)

[Stop (Carrier)](ref:dat-orders-52) on [Protoss Carrier](ref:dat-units-72) / [Gantrithor (Carrier)](ref:dat-units-82) and [Stop (Reaver)](ref:dat-orders-7) on [Protoss Reaver](ref:dat-units-83) / [Warbringer (Reaver)](ref:dat-units-81) both walk the host's identical out-hangar linked list; they differ only in the order issued to each child.
- `Stop (Reaver)` sends [Fatal (Scarab)](ref:dat-orders-165) to destroy launched children, whereas `Stop (Carrier)` sends [Return To Parent (Interceptor)](ref:dat-orders-69) to call them home.
- `applySwap()` swaps the two 4-byte Stop action callbacks in [Button Set Records (98 sets)](ref:buttons-sets-summary) and swaps the two 2-byte entries in [Orders.dat - Dat Requirement Offset](ref:eud-665580) for Order 7 (`79 → 71`) and Order 52 (`71 → 79`).
- `maintainSwap()` checks those two requirement offsets each frame so lazy table initialization never reverts them.

```eps
function applySwap() {
    saveStock();
    dwwrite(BTN_CARRIER_STOP_ACT, ACT_REAVER_STOP);             // 4B: Carrier Stop -> Reaver Stop
    dwwrite(BTN_REAVER_STOP_ACT,  ACT_CARRIER_STOP);            // 4B: Reaver Stop -> Carrier Stop
    wwrite(ORD_REQ_BASE + ORD_REAVER_STOP * 2,  REQ_CARRIER_GROUP); // 2B: Order 7 -> 71
    wwrite(ORD_REQ_BASE + ORD_CARRIER_STOP * 2, REQ_REAVER_GROUP);  // 2B: Order 52 -> 79
    wwrite(UNITS_MAX_SHIELDS + UID_INTERCEPTOR * 2, GUARD_INT_SHIELD); // 2B: 40 -> 41
    bwrite(UNITS_ELEVATION + UID_SCARAB, AIR_SCARAB_ELEV);      // 1B: 4 -> 12 (15B total)
    swapActive = 1;
    return 1;
}
```

### ② Shield and elevation tweaks that make Scarab docking succeed
→ Concept card: [Current order](../../concepts/current-order.md)

Alongside the callback and requirement swaps, `applySwap()` updates two unit table fields (6 fields, `4+4+2+2+2+1 = 15` bytes written in total).
- Raising [Protoss Scarab](ref:dat-units-85) [Units.dat - Elevation Level](ref:eud-663150) from ground `4` to air `12` lets returning Scarabs clear ground collision against the Reaver's hull and reach the close docking radius required by Order 69.
- Adjusting [Protoss Interceptor](ref:dat-units-73) [Units.dat - Shield Amount](ref:eud-660e00) from `40` to `41` (2-byte word write) keeps Interceptor return transitions safe.
- When a mid-flight Scarab ([Move&Attack (Scarab)](ref:dat-orders-65)) receives [Return To Parent (Interceptor)](ref:dat-orders-69), it turns back toward its Reaver and docks, incrementing [Carrier/Reaver - In Hangar Count](ref:cunit-c8). Conversely, stopping Carriers drives [Carrier/Reaver - Out Hangar Count](ref:cunit-c9) down to zero as the launched Interceptors detonate.

## Caveats
- **Swapping only the button callbacks gets rejected by order requirements.** Both entries in [Orders.dat - Dat Requirement Offset](ref:eud-665580) (Order 7 and Order 52) must also be swapped and maintained by `maintainSwap()` so Carriers, Gantrithor, Reavers and Warbringer pass validation.
- **The 24-Interceptor burst comes from three Carriers combined.** Each upgraded Carrier holds 8 Interceptors; the Finale mode selects 3 Carriers together so one Stop command triggers all 24 explosions through each child's [Order Queue Timer](ref:cunit-85) and [Main Order ID](ref:cunit-4d) processing.
- **Global button sets and DAT rows affect every player and both hero variants.** All Carriers, Gantrithor, Reavers and Warbringer share the swap until `restoreSwap()` writes back all six saved values.
- **Apply the swap on the same frame for every player in multiplayer.** The demo reads `[H]`, `[J]`, `[K]` and `[L]` from [Virtual Key Array](ref:eud-596a18) and broadcasts requests via synced alliance packets. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
