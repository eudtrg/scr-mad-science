# Terran Add-Ons Docked on Nexus, Gateway and Hatchery

> Adds Terran add-on build buttons to Nexus, Gateway and Hatchery command cards and redirects the add-ons' requirement offsets. A Nexus docks a Comsat Station to scan Dark Templars, a Gateway arms a Nuclear Silo, and a Hatchery docks a Machine Shop on creep.

![Demo video](result/video.mp4)

## What the video shows
On a bright desert studio sit three 4×3 host buildings from all three races—a Nexus (lower-left), a Gateway (lower-center) and a Hatchery (upper-right)—plus a Pylon. Above the Nexus, two allied Dragoons face two cloaked enemy Dark Templars. The bottom HUD tracks docking, scans, nuke arming, Zealot training and hotkeys (`[L]`, `[O]`).

- **Nexus + Comsat Station**: clicking the Nexus's Comsat button snaps a green 2×2 grid onto its right flank and constructs a docked Comsat Station. Charged with energy, it casts Scanner Sweep so the Dragoons wipe out both cloaked Dark Templars.
- **Gateway + Nuclear Silo**: the Gateway builds a Nuclear Silo on its right flank, arms a Nuclear Missile inside the Silo and simultaneously warps in a Zealot from the Gateway.
- **Hatchery + Machine Shop**: once initial creep placement finishes, the Hatchery constructs and docks a Machine Shop directly onto its creep.
- `[L]` **Reset / `[O]` Restore**: `[L]` resets the studio, and `[O]` toggles the saved command-card headers, requirement offsets, build times and group flags back and forth.

## Concepts
```
 Three 4×3 hosts across all races (Nexus 154 · Gateway 160 · Hatchery 131)
        │
 ① Swap command cards (s_button) ── assemble Terran add-on buttons in 3 unused hero buffers
        │
 ② Adjust requirements & group flags
   • Comsat (107), Silo (108), Machine Shop (120) req offset → word 331 (HasNoAddon, NotBusy)
   • Add Zerg group bit 0x01 to Machine Shop (120) only (creep build · keep Silo stock)
        │
        ▼ stock Order 36 (Place Add-On) → SecOrder 37 → Order 44 completion
 ③ Two-way dock ── host (+0xC0) ↔ add-on (+0x80) linked · scan, nuke arming and Zealot train live
```

### ① Wiring Terran add-on build buttons onto cross-race command cards
→ Concept card: [Command card](../../concepts/button-set.md) · [Unit collision boxes and building footprints](../../concepts/collision-box.md)

[Protoss Nexus](ref:dat-units-154), [Protoss Gateway](ref:dat-units-160) and [Zerg Hatchery](ref:dat-units-131) all share the same 4×3 (`128×96` px) footprint as a Terran Command Center or Factory. Whenever both the host and the 2×2 ground at `(+128, +32)` px are buildable, the engine's dual 4×3 + 2×2 placement snap lines up automatically.
- `buildHostCommandCards()` writes custom command cards with stock Build Add-On callbacks into three unused hero button buffers (`0x516630`, `0x5166F8`, `0x516D08`), points the three hosts in [s_button Offset](ref:eud-5187e8) to those buffers and refreshes [Current Button Set](ref:eud-68c14c) with `0xFFFF`.
- For the Hatchery, it copies the original button entries verbatim and inserts the Machine Shop button in slot 8 plus add-on cancel in slot 9 so larva selection and morphing stay intact.

### ② Requirement index 331, creep rules and training order 38
→ Concept card: [Requirement table](../../concepts/unit-reqs.md) · [Transport slots and subunits](../../concepts/transport-and-subunits.md)

Although [Place Add-On](ref:dat-orders-36) has an empty order-requirement body, each add-on's unit requirement bytecode checks for its original Terran host plus tech prerequisites (Academy for Comsat, Covert Ops for Nuclear Silo).
- After pre-initializing [Units.dat - Dat Requirement Offset](ref:eud-660a70) so lazy init will not overwrite edits, `enableCrossRaceAddons()` points [Terran Comsat Station](ref:dat-units-107), [Terran Nuclear Silo](ref:dat-units-108) and [Terran Machine Shop](ref:dat-units-120) to stock index `331` in [Unit Reqs data](ref:eud-514178) (`HasNoAddon, NotBusy`), dropping both parent checks and the Academy / Covert Ops checks at once.
- To build on creep beside the Hatchery, [Units.dat - Group Flags](ref:eud-6637a0) adds the Zerg bit (`0x01`) to [Terran Machine Shop](ref:dat-units-120) only. The Nuclear Silo keeps its stock flags because [Train (Normal)](ref:dat-orders-38) skips Zerg-flagged producers (with [Infested Command Center](ref:dat-units-130) as the lone exception), which would stop the Silo from arming a nuke.
- When construction starts, the host receives the secondary order [Build Add-On](ref:dat-orders-37) and the add-on receives [Building Is Constructed (Terran)](ref:dat-orders-44). The add-on's [Connected Unit](ref:cunit-80) points to the host. On completion, the host's [Building - Addon](ref:cunit-c0) points to the add-on.

```eps
function enableCrossRaceAddons() {
    saveDefaults();
    var hatchCount = buildHostCommandCards();
    dwwrite(S_BUTTON_BASE + UID_NEXUS * 12 + 0,    7);
    dwwrite(S_BUTTON_BASE + UID_NEXUS * 12 + 4,    BTN_BUF_NEXUS);
    dwwrite(S_BUTTON_BASE + UID_GATEWAY * 12 + 0,  9);
    dwwrite(S_BUTTON_BASE + UID_GATEWAY * 12 + 4,  BTN_BUF_GATEWAY);
    dwwrite(S_BUTTON_BASE + UID_HATCHERY * 12 + 0, hatchCount);
    dwwrite(S_BUTTON_BASE + UID_HATCHERY * 12 + 4, BTN_BUF_HATCHERY);
    bwrite(UNITS_GROUP + UID_MSHOP, bakMshopGroup | 1);        // Zerg bit on Machine Shop only
    for (var j = 0; j < ADDON_COUNT; j++) {
        wwrite(UNIT_REQ_BASE + ADDON_UIDS[j] * 2, REQ_ADDON_ANY_PARENT); // word 331
    }
    SetMemoryX(CUR_BTNSET, SetTo, 0xFFFF, 0xFFFF);
}
```

### ③ Scanner Sweep, nuke arming and protecting the Silo pad from creep
When the Comsat completes, the stage tops up its [Energy](ref:cunit-a2) to `200×256` so it can immediately cast [Scanner Sweep](ref:dat-units-33); when the Silo finishes arming, [Silo - Ready](ref:cunit-d4) flips to `1` (launching the nuke is outside this clip).
- After initial [Script (Starting Creep Growth)](ref:dat-orders-101) covers the Machine Shop pad, `stage.eps` holds back further creep spread in [Script (Spread Creep&Spawn Larva)](ref:dat-orders-102) until the Gateway's Silo docks so creep does not block the Silo's 2×2 site.
- For brisk demonstration pacing, [Units.dat - Build Time](ref:eud-660428) drops to 28 frames for add-ons/Zealots and 24 frames for the Nuclear Missile, with [Player Units available](ref:game-18c) maintained at `1`.

## Caveats
- **Matching a 4×3 footprint alone is not enough on every tile.** Check the terrain and creep requirements for both the 4×3 host and the 2×2 add-on site to its right. If the host is a Gateway, it also needs power from a Pylon. Keep creep away from non-Zerg add-on sites like the Nuclear Silo until docking finishes.
- **Redirecting to word 331 removes prerequisite building checks too.** Comsat no longer requires an Academy and Nuclear Silo no longer requires a Covert Ops; write custom requirement bytecode if a map still needs tech gates.
- **Do not add the Zerg bit to the Nuclear Silo.** Because [Secondary Order ID](ref:cunit-a6) `38` skips Zerg-flagged producers (except Infested Command Center), arming a Silo on creep requires separating the placement flag from the training phase.
- **Know what restore covers and keep table patches synced.** Pressing `[O]` restores the saved button-set headers, requirement offsets, build times, availability bytes and Machine Shop group flags, without rewinding the unused button buffers or stage unit states. `[L]` and `[O]` poll local [Virtual Key Array](ref:eud-596a18) keys; in multiplayer run the patch and maintain calls on the same frame for every player. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
