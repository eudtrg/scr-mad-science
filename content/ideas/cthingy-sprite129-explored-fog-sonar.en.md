# A Ghost March Piercing Gray Fog by One Sprite ID

> An independent effect sprite's visibility under gray fog flips right at Sprite ID 129 versus 130. When two identical High Templar squads march unseen in gray fog, re-tagging the right lane's circular trail sprites to 129 broadcasts live sonar across the fog.

![Demo video](result/video.mp4)

## What the video shows
Two opening Scanner Sweeps explore the left and right Ashworld lanes and drop them into gray fog. Inside the fog, five Red High Templars on each side march in identical rectangular loops. The bottom HUD tracks the contrast between the left (ID `130`) and right (ID `129`) lanes.

- **Gray-fog sonar contrast**: both squads stay completely unseen in gray fog. On the left, circular pings tagged `130` vanish under the fog, while on the right, identical pings tagged `129` broadcast live across the gray fog.
- **Wraith reveal**: about 8 seconds in, two Blue Wraiths sweep over both lanes and lift the fog, exposing the twin left High Templar squad and its hidden trails marching in lockstep.
- `[J]` **Replay** / `[L]` **Reset**: restarts from the opening Scanner Sweep or clears and resets the stage.

## Concepts
```
 High Templars march (emit independent effect sprite 320 every 3 frames, image swapped to 546 ping)
        │
        ▼ tick % 3 phase lock writes only Sprite ID differently per lane
   ┌───────────────────────────────────────────────────────────────┐
   │ Per-tick independent-effect visibility check boundary         │
   ├──────────────────────────────┬────────────────────────────────┤
   │ Left: ID 130 (130–385)       │ Right: ID 129 (0–129)          │
   │ Checks active-vision bit     │ Checks explored-fog bit        │
   │ → hidden under gray fog      │ → drawn live over gray fog!    │
   └──────────────────────────────┴────────────────────────────────┘
```

### ① The 129 vs 130 boundary — explored fog versus active vision
→ Concept card: [Shared vision, fog and detection](../../concepts/vision-fog.md) · [Images and iscript](../../concepts/iscript.md)

Every tick, independent effect objects recompute their sprite's [Visibility Flags](ref:csprite-0c) based on its [Sprite ID](ref:csprite-08).
- IDs **`0–129`** (the doodad range) test the tile's **explored-fog bit**, staying visible over gray fog even without live sight.
- IDs **`130–385`** test the tile's **active-vision bit**, hiding completely whenever live sight is absent.
- Both `129` and `130` are below the write limit of `228`. Changing only the [Sprite ID](ref:csprite-08) leaves the attached images intact. The effect uses the new visibility mask on the next tick.

### ② Swapping the ping graphic and `tick % 3` phase separation
Walking High Templars (`67`) emit independent effect sprite `320` every 3 frames.
- The demo replaces sprite `320`'s stock image (`449`) in [Sprites.dat - Image](ref:eud-666160) with the 17-frame circular ping image (`546`) so both lanes drop identical radar rings.
- Starting the two squads 1 frame apart and locking onto `tick % 3` lets the script re-tag newly spawned `320` slots to `130` on the left phase and `129` on the right phase.

```eps
// Scan the sprite pool and re-tag newly spawned 320 effects to 129 (explored fog) (tech.eps)
function retagNewToExploredFog() {
    var count = 0;
    var epd = SPRITE_POOL_ID_EPD;                     // 0x629D98 + 8 (stride 9 dwords)
    for (var i = 0; i < SPRITE_POOL_COUNT; i++) {
        if (MemoryXEPD(epd, Exactly, SRC_AFTERIMAGE_ID, 0xFFFF)) {
            SetMemoryXEPD(epd, SetTo, ID_EXPLORED_FOG, 0xFFFF); // 320 -> 129
            lastTaggedIdEpd = epd;
            count += 1;
        }
        epd += SPRITE_STRIDE_EPD;
    }
    return count;
}
```

### ③ Sonar display versus actual unit scouting
Effects tagged `129` appear on screen over gray fog without opening tile vision.
- The five enemy High Templars on the right remain invisible and untargetable inside the fog.
- Only when the two Blue Wraiths arrive overhead does active vision reveal both squads and the left lane's `130` trails.

## Caveats
- **The area must already be explored gray fog.** Unexplored black fog hides ID `129` as well; the demo opens with two [Use Ability (Scanner Sweep)](ref:dat-orders-139) casts and snaps [Fog of War Update Counter](ref:eud-51ce98) to `1` to set up gray fog.
- **The pool scan matches every slot whose low 16 bits equal `320`.** Keep unrelated `320` effects out of the scene or isolate them by spawn phase so they are not re-tagged together.
- **The image swap is global.** Setting the [Sprites.dat - Image](ref:eud-666160) entry for sprite `320` to image `546` changes every new High Templar trail on the map. Call `restoreSourceEffectImage()` after the scene to restore the original image (`449`).
- **Run key handling and sprite re-tagging in synced code.** The demo relays `[J]` and `[L]` through a command packet on unused bits of [Player Alliances](ref:game-e544) so all clients stay aligned. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
