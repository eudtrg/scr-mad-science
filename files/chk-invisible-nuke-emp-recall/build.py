#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build map/built.scx: three identical battlefields on open snow and a map full of off-screen ornaments.

Mechanism (nothing else touches it):
  A  ORNAMENTS map sprites sit in a corner and keep that many of the 1,000 effect slots for good
  B  a stock Kill Unit trigger ends one pack of Zerglings off screen: their corpses take the rest for 250 frames
  C  while no slot is free the nuke dot, nuke cloud, EMP wave and recall swirl are simply not drawn
All casts are ordinary clicks of the player. The other triggers move the camera, show captions and count.
"""
import sys

from chkkit import *

DST = HERE / "map" / "built.scx"
SIZE, ERA = 128, 6
FLOOR = (0x0020, 0x0021, 0x0030, 0x0031)
GHOST, VESSEL, ZERGLING, DRAGOON, ARCHON, ZEALOT, TEMPLAR, ARBITER = 1, 9, 37, 66, 68, 65, 67, 71
REVEALER, SILO, DEPOT, START = 101, 108, 109, 214
EMP, RECALL = 2, 21
CLOCK, ARMY_1 = 180, 181                      # ARMY_1..3 enemies left, DRAGOONS_1..3 arrived
DRAGOONS_1, ARCHONS_1, FIELD_1 = 184, 187, 190

ORNAMENTS, ORNAMENT = 930, 1
PACK_1, PACK_2, REFILL_1, REFILL_2 = 80, 80, 100, 300
STAGE_X, STAGE_Y = (200, 1500, 2800), 500     # world position of the screen's top left corner per field
LAUNCH_SHIFT = 160                            # camera offset while the nukes are called in
PARK_Y, CAGE_Y = 2600, 3400

ARCHONS = [(100 + 46 * i, 113 + 44 * j) for j in (-1, 0, 1) for i in (-1, 0, 1) if i or j]     # a ring as well
ARMY = [(x, y) for y in range(40, 231, 34) for x in range(420, 625, 34)
        if not (480 < x < 566 and 100 < y < 150)]             # a ring: the middle stays open snow
VESSELS = [(196, 48), (236, 48)]
ARBITER_AT = (270, 140)
GHOSTS = [(705, 60), (705, 130), (705, 200)]
NUKES = [(522, 125), (590, 66), (560, 200)]
EMP_AT = (100, 113)
SILOS = [(1888 + 160 * i, 1488 + 80 * j) for j in range(3) for i in range(3)]   # on the screen of view 6

# Clock values: one step is one pass of the trigger list, two game frames. A nuke needs about 218 steps.
CALL_1, KILL_1, CALL_2, CALL_3 = 52, 80, 150, 222      # before the show: nukes for field 1, 2 and 3 are called in
SHOW_1, KILL_2, SHOW_2, SHOW_3, END = 248, 296, 300, 426, 480
CAMERA = [(0, 6), (CALL_1 - 2, 3), (CALL_2 - 2, 4), (CALL_3 - 2, 5), (SHOW_1, 0), (SHOW_2, 1), (SHOW_3, 2)]
LAST_HIT = 398
# a slow trickle of Zerglings takes every slot that comes free while the pictures must stay away: (from, to, per step)
TRICKLE = [("Refill 1", KILL_1 + 2, CALL_2 + 28, 1), ("Refill 2", KILL_2 + 2, 361, 2), ("Refill 2", 362, LAST_HIT, 4)]
FIGHT_FROM = SHOW_2 + 36


def caption(*lines):
    """Eleven lines, so that older captions leave the screen. The last two sit just above the console."""
    for line in lines:
        assert len(line) <= 85, (len(line), line)
    return ("\n".join([" "] * (10 - len(lines)) + list(lines) + [" "])).encode("ascii")


TEXTS = [caption(*t) for t in (
    ("\x04Effect slots: \x07OPEN", "\x04Three nukes and a recall, drawn as usual"),
    ("\x04Effect slots: \x03FULL \x04(Zergling corpses lie off screen)",
     "\x04Same EMP, recall and nukes: \x07full effect, \x03no recall swirl, no nuke cloud"),
    ("\x04Effect slots: \x07OPEN \x04(the corpses faded after 10.5 seconds)", "\x07The pictures are back on their own"))]
CAPTIONS = [(SHOW_1, 0), (SHOW_2, 1), (SHOW_2 + 45, 1), (SHOW_2 + 90, 1), (SHOW_3, 2), (SHOW_3 + 40, 2)]        # (from, text)


def build():
    units = [(200, 3900, START, P1, 0), (400, 3900, START, P2, 0), (600, 3900, START, P3, 0)]
    locs, watch = [], []
    for i, x0 in enumerate(STAGE_X):
        locs.append((f"View {i + 1}", x0 + 304, STAGE_Y + 176, x0 + 336, STAGE_Y + 208))
    for i, x0 in enumerate(STAGE_X):
        locs.append((f"Launch {i + 1}", x0 + LAUNCH_SHIFT + 304, STAGE_Y + 176, x0 + LAUNCH_SHIFT + 336, STAGE_Y + 208))
    locs.append(("Silos", 2032, 1584, 2064, 1616))
    units += [(x, y, SILO, P1, 0) for x, y in SILOS] + [(1000 + 128 * k, 1200, DEPOT, P1, 0) for k in range(12)]
    units += [(2048, 1650, REVEALER, P1, 0)]
    for i, x0 in enumerate(STAGE_X):
        units += [(x0 + x, STAGE_Y + y, ARCHON, P3 if i == 1 else P2, 0) for x, y in ARCHONS]
        units += [(x0 + x, STAGE_Y + y, (ZEALOT, DRAGOON)[k % 2], P2, 0) for k, (x, y) in enumerate(ARMY)]
        units += [(x0 + x, STAGE_Y + y, VESSEL, P1, 0) for x, y in VESSELS]
        units += [(x0 + ARBITER_AT[0], STAGE_Y + ARBITER_AT[1], ARBITER, P1, 0)]
        units += [(x0 + x, STAGE_Y + y, GHOST, P1, 0) for x, y in GHOSTS]
        units += [(x0 + x, STAGE_Y + y, REVEALER, P1, 0) for x in (100, 540) for y in (-60, 330)]
        px, py = park(i)
        units += [(px - 50 + 33 * a, py - 33 + 33 * b, DRAGOON, P1, 0) for b in range(3) for a in range(4)]
        locs.append((f"Field {i + 1}", x0 - 100, STAGE_Y - 200, x0 + 760, STAGE_Y + 420))
        field = len(locs)
        watch += [(ZEALOT, DRAGOON, field, i)]
    cage = {}
    for name, count, wide, cx in (("Pack 1", PACK_1, 10, 200), ("Pack 2", PACK_2, 10, 600),
                                  ("Refill 1", REFILL_1, 10, 1000), ("Refill 2", REFILL_2, 25, 1400)):
        units += [(cx + 24 * (k % wide), CAGE_Y + 24 * (k // wide), ZERGLING, P2, 0) for k in range(count)]
        locs.append((name, cx - 20, CAGE_Y - 20, cx + 24 * wide + 4, CAGE_Y + 24 * (count // wide) + 20))
        cage[name] = len(locs)
    sprites = [(ORNAMENT, 3000 + 16 * (k % 40), 3560 + 16 * (k // 40)) for k in range(ORNAMENTS)]

    trig = [trigger(P1, [always()], [alliance(P2, ALLIED), alliance(P3, ALLIED)], False),
            trigger(P2, [always()], [alliance(P1, ALLIED), alliance(P3, ALLIED)], False),
            trigger(P3, [always()], [alliance(P1, ALLIED), alliance(P2, ALLIED)], False),
            trigger(P1, [always()], [set_deaths(CLOCK, ADD, 1)])]
    for (start, view), end in zip(CAMERA, [c[0] for c in CAMERA[1:]] + [99999]):
        trig.append(trigger(P1, [deaths(CLOCK, AT_LEAST, start), deaths(CLOCK, AT_MOST, end - 1)], [center_view(view + 1)]))
    for name, when in (("Pack 1", KILL_1), ("Pack 2", KILL_2)):
        trig.append(trigger(P1, [deaths(CLOCK, AT_LEAST, when)], [kill_at(P2, ZERGLING, cage[name])], False))
    for name, start, end, n in TRICKLE:
        trig.append(trigger(P1, [deaths(CLOCK, AT_LEAST, start), deaths(CLOCK, AT_MOST, end)],
                            [kill_at(P2, ZERGLING, cage[name], n)]))
    for start, text in CAPTIONS:
        trig.append(trigger(P1, [deaths(CLOCK, AT_LEAST, start)], [message(8 + text)], False))
    trig.append(trigger(P1, [deaths(CLOCK, AT_LEAST, FIGHT_FROM)], [alliance(P3, ENEMY)], False))
    # Counters for the automated check only. Half of the archons gone means their shields were gone: from FIGHT_FROM to
    # the end of field 2 twelve Dragoons deal at most 12 x 20 x 5.6 volleys = 1344, four full archons take 1440.
    for z, d, field, i in watch:
        trig += [trigger(P1, [bring(P2, z, field, EXACTLY, 0), bring(P2, d, field, EXACTLY, 0)], [set_deaths(ARMY_1 + i, ADD, 1)]),
                 trigger(P1, [bring(P1, d, field, AT_LEAST, 10)], [set_deaths(DRAGOONS_1 + i, ADD, 1)]),
                 trigger(P1, [bring(P3 if i == 1 else P2, ARCHON, field, AT_MOST, 4)], [set_deaths(ARCHONS_1 + i, ADD, 1)])]
    trig += fast_cycle(P2)
    write(DST, SIZE, lambda x, y: FLOOR[(y & 1) * 2 + (x & 1)], units, sprites, locs, trig, TEXTS,
          "Invisible Nuke", ERA, (EMP, RECALL))


def park(i):
    return 656 + 1280 * i, PARK_Y - 40        # centre of the dragoons waiting for the recall


def mini(x, y):
    """World position -> point on the minimap of a 128 x 128 map."""
    return 6 + x // 32, 348 + y // 32


if __name__ == "__main__":
    build()
