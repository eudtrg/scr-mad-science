# Remote Mid-Air Neutralization of Flying Add-On Buildings

> Gives a Science Facility, Factory and Infested Command Center the Add-On flag so they dock onto a host building. Even after lifting off and flying 8–9 tiles east, lifting the host base on the left remotely turns each distant airborne building neutral and halts it.

![Demo video](result/video.mp4)

## What the video shows
Four showcase modes run on a snowfield arena. Each pairs a blue host building on the left (Starport, Barracks or Command Center) with a crimson-colored neutral flying building on its right (Science Facility, Factory or Infested Command Center). The bottom HUD tracks docking, eastward travel (`Dist`/`Range`), neutralization state and mode hotkeys (`[H]`, `[J]`, `[K]`, `[L]`).

- `[H]` **Starport + Science Facility**: landing the airborne blue Starport left of the neutral Science Facility docks both and turns the Science Facility blue. After lifting the Science Facility off and flying it 8.5+ tiles east (more than 10 tiles from the Starport), lifting off the Starport on the left immediately neutralizes the distant airborne Science Facility (repainted red) and brings it to a halt in mid-air.
- `[J]` **Barracks + Factory / `[K]` Command Center + Infested CC**: attaches a Factory to a Barracks (which has no stock add-on) and an Infested Command Center to a Command Center, repeating both landing dock and remote mid-air cut.
- `[L]` **3-Pair Remote Domino**: links all three pairs and flies all three giant add-ons more than 12 tiles away from their bases; lifting the three left bases one by one neutralizes each airborne partner across the snowfield in turn.

## Concepts
```
 Three flying structures (Science Facility 116 · Factory 113 · Infested Command Center 130)
        │
 ① Configure 3 fields per building (10 bytes logical write width: 4 + 4 + 2)
   • Advanced Flags (4B): set Add-On bit (0x02)
   • Addon Placement (4B): (+128, 0) px = (+4, 0) tiles
   • Dat Requirement Offset (2B): bind host (Starport 305 · Barracks 2 · Command Center 257)
        │
        ▼ host lands beside neutral child (single modes) or spawns beside it (finale)
 ② Dock & fly  ── host↔child linked · ownership transfers to P1 · child lifts off 8–9 tiles east
        │
        ▼ host on the left lifts off (Order 72) ── no range check on stored add-on pointer
 ③ Remote cut  ── child flips to P12 (owner 11) · link cleared · halts in mid-air (stage repaints red)
```

### ① Giving flying buildings the Add-On flag and matching parents
→ Concept card: [Transport slots and subunits](../../concepts/transport-and-subunits.md) · [Unit status and advanced flags](../../concepts/unit-flags.md) · [Requirement table](../../concepts/unit-reqs.md)

[Terran Science Facility](ref:dat-units-116), [Terran Factory](ref:dat-units-113) and [Infested Command Center](ref:dat-units-130) already carry the flying-building flag (`0x20`), though Infested Command Center belongs to the Zerg group (`0x31`). Writing three table fields per type (`4+4+2 = 10` bytes logical write width, 30 bytes across all three) lets each act as a stock add-on.
- Set bit `0x02` (Add-On) in [Units.dat - Advanced Flags](ref:eud-664080) and write `(+128, 0)` px (`+4, 0` tiles) into [Units.dat - Addon Placement](ref:eud-6626e0).
- Point [Units.dat - Dat Requirement Offset](ref:eud-660a70) to [Terran Starport](ref:dat-units-114) (`305`), [Terran Barracks](ref:dat-units-111) (`2`) and [Terran Command Center](ref:dat-units-106) (`257`), and call `syncReqTable()` so lazy initialization does not overwrite them.

```eps
function enableAddonTether() {
    saveStaticOriginals();
    dwwrite(ADDR_FLAGS_BASE + UID_INFESTED_CC * 4, origFlags130 | FLAG_ADDON); // 4B: 0x02
    dwwrite(ADDR_FLAGS_BASE + UID_FACTORY * 4,     origFlags113 | FLAG_ADDON);
    dwwrite(ADDR_FLAGS_BASE + UID_SCI_FAC * 4,     origFlags116 | FLAG_ADDON);
    dwwrite(ADDR_ADDON_POS_BASE + (UID_INFESTED_CC - 106) * 4, ADDON_POS_4X0); // 4B: (+128, 0)
    dwwrite(ADDR_ADDON_POS_BASE + (UID_FACTORY - 106) * 4,     ADDON_POS_4X0);
    dwwrite(ADDR_ADDON_POS_BASE + (UID_SCI_FAC - 106) * 4,     ADDON_POS_4X0);
    active = 1;
    syncReqTable();
    writeReqOverrides();                                                       // 2B: parent req offset
}
```

### ② Landing or spawn docking and rangeless lift-off cut
Single modes (`[H]`, `[J]`, `[K]`) trigger the engine's add-on scan when the airborne blue host lands left of the neutral child, while the 3-pair finale (`[L]`) triggers the same link pass by spawning the neutral child first and the host beside it. Docking transfers ownership to P1 and binds both pointers.
- Because the docked building keeps its flying-building flag, it can execute [Lift Off (Building)](ref:dat-orders-72) and [Is Lifting Off](ref:dat-orders-74) and fly east across the snowfield (`+272` px or more from its start in single modes; `390–408` px from its parent in the finale).
- When the left host later lifts off, the lift-off handler never checks distance: it follows its add-on pointer straight to the distant airborne child, hands its [Player ID](ref:cunit-4c) to neutral P12 (`11`) and clears the link. Having lost player control, the airborne building settles to a halt.

### ③ Why the stage repaints neutralized buildings crimson red
When the engine transfers a unit to P12 (`11`), it skips automatic sprite team-color updates because the new owner index is 8 or higher. The ownership neutralization itself comes purely from the engine, and `syncNeutralSpriteColor()` writes color slot `1` (red) to the [Sprite](ref:cunit-0c)'s [Player ID](ref:csprite-0a) strictly after observing `owner == 11` so the blue-to-red flip is unmistakable.

## Caveats
- **Infested Command Center is Zerg in race checks even though it flies.** All three buildings lift off and toggle ground/air [Status Flags](ref:cunit-dc), while Infested Command Center keeps Zerg group flags (`0x31`) rather than Terran.
- **Remove hosts before docked children when resetting.** Removing a docked child first can leave stale add-on links, so `clearArena()` restores the tether tables and removes host buildings first.
- **The HUD distance counter tracks eastward travel from the child's start.** `addonDx` (`Dist`/`Range`) measures maximum rightward offset from the child's starting X (`928`), while horizontal separation from the host adds the `128` px docking offset on top.
- **Keep table patches and `syncReqTable()` synced across every player.** Hotkeys `[H]`, `[J]`, `[K]` and `[L]` poll [Virtual Key Array](ref:eud-596a18) and relay requests via synced alliance packets; [Main Order ID](ref:cunit-4d) lift-off and remote neutralization are synced state. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
