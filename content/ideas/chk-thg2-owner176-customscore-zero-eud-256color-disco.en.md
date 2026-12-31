# 256-Color Sprite Fleets Painted by Score Triggers

> Setting raw owner IDs 51, 52 and 176–179 on standalone CHK `THG2` sprites makes the renderer read player Custom and Kills score bytes past the color table as 256-color palette indices. Standard `SetScore` triggers alone repaint six sprite fleets in real time.

![Demo video](result/video.mp4)

## What the video shows
The official `Custom Score` leaderboard sits top-left, while a stock red (`0`) Carrier and blue (`1`) Battlecruiser remain fixed bottom-left as controls. Six standalone sprite fleets (Carrier, Battlecruiser, Science Vessel, Hatchery, Gateway and Science Facility) stand in a 3×2 grid on the right, with the bottom text reporting the mode and live palette indices.

- **`[H]` Rainbow Wave**: seven vivid non-standard Space Platform palette indices (`8` hot pink, `128` cyan, `117` lime, `61` yellow, `255` white, `0` pitch black, `113` coral) roll across all six fleets every 10 frames while the two control sprites stay fixed.
- **`[J]` Strobe Contrast**: even and odd fleets flip between high-contrast color pairs every 12 frames.
- **`[K]` Beacon Step**: all six fleets go pitch black (`0`), then a Siege Tank rolls over six bottom switch pads; each stock `Bring` + `SetScore` trigger lights up the next fleet in sequence.
- **`[L]` Reset**: restarts Rainbow Wave from phase `0`.

## Concepts
```
 CHK THG2 standalone sprite (flag 0x1000 set)
   passes raw owner byte (0..255) straight into sprite Player ID with no upper-bound check
        │
        ▼ every render pass (owner >= 8)
 Unit Color Table (0x581D76) + 8 × owner ──▶ reads 1-byte 256-color palette index
        │
        ├─ owners 176..179 ── third byte (+2) of P1, P3, P5, P7 Custom Score
        └─ owners  51.. 52 ── third byte (+2) of P3, P5 Kills Score
        │
        ▼ stock trigger SetScore(SetTo, palette << 16)
   repaints team-color pixels on all six fleets on the next frame with zero EUD writes
```

### ① The `THG2` `0x1000` sprite branch and address overlap past the color table
→ Concept card: [CHK chunks and map load order](../../concepts/chk-chunks.md) · [Images and iscript](../../concepts/iscript.md)

In CHK `THG2`, records with flag `0x1000` take the standalone sprite branch and copy their raw owner byte (`0`–`255`) straight into the sprite's [Player ID](ref:csprite-0a) (whereas the non-`0x1000` unit branch applies owner checks for doors `205`–`208` and owner `11`).
- Whenever an image with a team-color mask renders with owner `p >= 8`, the engine skips the extended color table and reads one byte at `8 × p` past [Unit Color Table](ref:game-2c86) (`0x581D76`) as the tileset 256-color palette index.
- Past the 96-byte base color table (slots `0`–`11`), that 8-byte stride lands directly on player score dwords. Six owners align cleanly with byte `+2` of a 4-byte score slot controlled by stock `SetScore` triggers:

| `THG2` owner | Color byte address | Score field | Standalone sprite |
|---:|---|---|---|
| `176` | `0x5822F6` | P1 [Score Custom](ref:game-3204) `+2` | [Carrier](ref:dat-sprites-190) |
| `177` | `0x5822FE` | P3 [Score Custom](ref:game-3204) `+2` | [Battlecruiser](ref:dat-sprites-225) |
| `178` | `0x582306` | P5 [Score Custom](ref:game-3204) `+2` | [Science Vessel (Base)](ref:dat-sprites-246) |
| `179` | `0x58230E` | P7 [Score Custom](ref:game-3204) `+2` | [Hatchery](ref:dat-sprites-167) |
| `51` | `0x581F0E` | P3 [Score Kill Total](ref:game-2e14) `+2` | [Gateway](ref:dat-sprites-208) |
| `52` | `0x581F16` | P5 [Score Kill Total](ref:game-2e14) `+2` | [Science Facility](ref:dat-sprites-264) |

### ② Driving all six fleets with stock `SetScore` actions
Byte `+2` of a 4-byte score corresponds to `palette << 16` (`palette × 65,536`). Running `SetScore(player, SetTo, palette * 65536, Custom)` for the first four fleets and `Kills` for the last two updates their team-color bytes on the next rendered frame without EUD writes.
- The demo picks seven distinct Space Platform palette indices (`8`, `128`, `117`, `61`, `255`, `113`, `0`) to drive the wave, strobe and beacon-step sequences.
- Color input changes immediately when `SetScore` runs, while the top-left `Custom Score` leaderboard shows the four Custom slots on its own periodic UI refresh.

```eps
// tech.eps: all six fleet color changes use only stock SetScore actions (4 Custom, 2 Kills)
function setScoreCustomConst(player, slot) {
    if      (slot == 0) SetScore(player, SetTo,   524288, Custom); //   8 << 16 (hot pink)
    else if (slot == 1) SetScore(player, SetTo,  8388608, Custom); // 128 << 16 (cyan)
    else if (slot == 2) SetScore(player, SetTo,  7667712, Custom); // 117 << 16 (lime)
    else if (slot == 3) SetScore(player, SetTo,  3997696, Custom); //  61 << 16 (yellow)
    else if (slot == 4) SetScore(player, SetTo, 16711680, Custom); // 255 << 16 (white)
    else if (slot == 5) SetScore(player, SetTo,  7405568, Custom); // 113 << 16 (coral)
    else                SetScore(player, SetTo,        0, Custom); //   0 << 16 (black)
}
```

## Caveats
- **Applies to `0x1000` standalone sprites, not regular placed units.** The non-`0x1000` unit branch runs owner fixups, so place score-tinted visuals as standalone `THG2` sprites.
- **`SetScore(SetTo)` overwrites the entire 4-byte score dword.** Avoid assigning Custom or Kills color slots to players whose scores are already needed for game rules; prefer unused slots such as P3, P5 and P7.
- **Color switching itself uses stock `SetScore`, while the demo harness adds helper EUD.** The color module performs zero EUD writes; the stage uses EUD only for fast trigger pacing ([Trigger Execution Timer (Hyper triggers)](ref:eud-6509a0)), local `[H]`/`[J]`/`[K]`/`[L]` key checks ([Virtual Key Array](ref:eud-596a18)) and HUD telemetry reads. → Concept card: [Local branches and multiplayer sync](../../concepts/local-vs-sync.md)
- **Only team-color mask pixels change color.** Non-masked artwork pixels stay unchanged, and `Shift+Tab` ally/enemy coloring overrides palette tints with standard alliance colors.
