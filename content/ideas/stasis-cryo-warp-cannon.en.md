# Photon Cannons That Finish Warping In Inside Stasis

> Clearing the Photon Cannon's building trait bit just as Stasis Field lands freezes warping cannons inside invincible ice. Because the Protoss warp-in order runs ahead of the disable check, the cannons survive a nuclear blast and finish construction while frozen.

![Demo video](result/video.mp4)

## What the video shows
Probes warp in four Photon Cannons on the left and four on the right (8 total) on a snow arena. The bottom HUD shows frozen and surviving counts on both sides, plus HP+shield (max 200) and build progress (%) for the first right-side cannon alongside remaining enemies.

- **Freeze contrast**: both Arbiters cast Stasis Field over the warping cannons. On the left, stock rules skip buildings (`0/4` frozen); on the right, clearing the building bit for 5 ticks freezes all four inside invincible ice before restoring stock flags immediately.
- **Nuke and completion inside ice**: enemy Nuclear Missiles strike both sides together. The left four vanish (`4→0`), while the right four take zero HP or shield loss and keep warping inside the ice, completing at tick 279 and staying untouched across three Psionic Storms.
- **Thaw and counterfire**: two ticks after completion, trimming the Stasis timer to `1` lets the engine thaw all four at tick 289. Eleven ticks later (tick 300) they open fire and wipe out nine charging Marines.

## Concepts
```
 Warp-in begins (Order 48: Building Is Constructed (Protoss))
     │
     ▼ Right Arbiter Stasis Field landing window (5 ticks)
 ① Temporary bit clear ── clear building bit (0x01) in Units.dat - Advanced Flags -> 4 frozen + invincible (0x04000000)
     │                    restore building bit as soon as all 4 cannons freeze
     ▼
 ② Build keeps running ── main-order switch dispatches Orders 0, 48, 129, 174 before the Stasis disable check
     │                    Order 48 keeps decrementing Remaining Build Time & raising HP/shields until complete
     ▼
 ③ Engine thaw & fire  ── set Stasis Timer = 1 after completion -> engine expiry clears invincibility -> opens fire
```

### ① Five-tick building bit clear — freezes warping cannons
→ Concept card: [Unit status and advanced flags](../../concepts/unit-flags.md) · [Status timers and disable checks](../../concepts/status-timers.md)

[Use Ability (Stasis Field)](ref:dat-orders-147) skips targets based on the building bit (`0x01`) in [Units.dat - Advanced Flags](ref:eud-664080), not the completed status bit. Under stock rules, an unfinished [Protoss Photon Cannon](ref:dat-units-162) therefore never freezes.
- After all cannons are placed, `openForStasis()` clears bit `0x01` right as the right Arbiter casts Stasis Field.
- Once all four right cannons receive [Stasis Timer](ref:cunit-119) and runtime invincibility (`0x04000000` in [Status Flags](ref:cunit-dc))—5 ticks later in this demo, capped at 30—`closeForStasis()` immediately restores the stock building bit.

```eps
const UID_CANNON     = 162;
const TRAITS         = 0x664080; // Units.dat - Advanced Flags (4B)
const TRAIT_BUILDING = 0x01;

function openForStasis() {       // clear building bit while Stasis lands
    dwwrite(TRAITS + UID_CANNON * 4, savedTraits & 0xFFFFFFFE);
}

function closeForStasis() {      // restore stock bit once all 4 freeze
    dwwrite(TRAITS + UID_CANNON * 4, savedTraits);
}
```

### ② Protoss warp-in ahead of the disable check — completes inside ice
→ Concept card: [Current order](../../concepts/current-order.md)

The main-order dispatcher handles four orders before checking whether a unit is disabled by Stasis, Lockdown or Maelstrom: [Die](ref:dat-orders-0), [Building Is Constructed (Protoss)](ref:dat-orders-48), [Nuke Track (Ghost)](ref:dat-orders-129) and [Warp In (Unused)](ref:dat-orders-174).
- Because warping cannons run Order 48 ([Building Is Constructed (Protoss)](ref:dat-orders-48)), they keep reducing [Remaining Build Time](ref:cunit-ac) and gaining HP and [Shield Points](ref:cunit-60) inside Stasis until the completed bit (`0x01`) turns on.
- Completed cannons still hold fire while frozen. Two ticks after completion, `thaw()` sets [Stasis Timer](ref:cunit-119) to `1` so the engine's own expiry handler thaws them cleanly, after which [Ground Weapon Cooldown](ref:cunit-55) begins cycling as they open fire.

```eps
function thaw(u) {
    // Once completed (bit 0x01) and still frozen, set timer to 1 so engine expiry thaws it
    if ((dwread(u + 0xDC) & 1) != 0 && bread(u + 0x119) != 0) {
        bwrite(u + 0x119, 1);
    }
}
```

### ③ Why Nuke and Storm behave differently
[Nuclear Missile](ref:dat-weapons-31) uses [Weapons.dat - Target Flags](ref:eud-657998) `0x03`, which hits structures; the left cannons vanish while the frozen right cannons take zero damage strictly because of Stasis invincibility.
- By contrast, [Psi Storm](ref:dat-weapons-84) includes the non-building bit (`0x10` inside `0x53`). Frozen cannons bypass it through invincibility too, yet once the building bit is restored, cannons are already excluded from Storm even without Stasis.

## Caveats
- **Protoss warp-in is one of four orders ahead of the disable check.** Orders `0`, `48`, `129` and `174` bypass the Stasis gate, with Order `48` driving Protoss building construction.
- **Do not leave the building bit cleared longer than needed.** While bit `0x01` is off, every Photon Cannon on the map loses building checks for spells and placement, so restore it right after freezing.
- **Timings and combat stats are tuned for pacing.** [Units.dat - Build Time](ref:eud-660428) is shortened from `750` to `186`, cannon ground cooldown from `22` to `8`, and Marine HP from `40` to `20`, with `thaw()` shortening the post-completion freeze to `1`.
- **HUD toughness and build percentage track one representative cannon.** "8 Photon Cannons" is the total planned across both lanes, while `HP+shield` and `built %` read the first right-side cannon.
- **In multiplayer every player flips the flag and thaws on the same frame.** Both the global trait table and per-unit Stasis timers are synced state. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
