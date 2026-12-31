# -*- coding: utf-8 -*-
"""Writes a plain .scx from Python: map settings, preplaced units, map sprites, locations and stock triggers only."""
import pathlib
import shutil
import struct

from eudplib.bindings._rust import mpqapi
from eudplib.core.mapdata.chktok import CHK

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "base.scx"  # template .scx container
P1, P2, P3, P8 = 0, 1, 2, 7
AT_LEAST, AT_MOST, EXACTLY = 0, 1, 10
SET_TO, ADD = 7, 8
MOVE, PATROL, ATTACK = 0, 1, 2
ENEMY, ALLIED = 0, 1
ANYWHERE = 64
NUKE = 14


def cond(loc=0, player=0, number=0, unit=0, cmp=0, kind=0):
    return struct.pack("<IIIHBBBBH", loc, player, number, unit, cmp, kind, 0, 0, 0)


def act(loc=0, player=0, target=0, unit=0, kind=0, value=0, flags=4, text=0):
    return struct.pack("<IIIIIIHBBBBH", loc, text, 0, 0, player, target, unit, kind, value, flags, 0, 0)


def always():
    return cond(kind=22)


def bring(player, unit, loc, cmp, n):
    return cond(loc, player, n, unit, cmp, 3)


def deaths(slot, cmp, n):
    return cond(0, P8, n, slot, cmp, 15)


def set_deaths(slot, mod, n):
    return act(0, P8, n, slot, 45, mod, 20)


def center_view(loc):
    return act(loc, kind=10)


def message(string_id):
    return act(kind=9, text=string_id)


def kill_at(player, unit, loc, n=0):
    """Kill Unit At Location, n of them (0 = all)."""
    return act(loc, player, 0, unit, 23, n, 20)


def alliance(player, status):
    return act(player=player, unit=status, kind=57, flags=20)


PRESERVE = act(kind=3)


def trigger(owner, conds, acts, preserve=True):
    acts = acts + ([PRESERVE] if preserve else [])
    assert len(conds) <= 16 and len(acts) <= 64
    owners = bytearray(28)
    owners[owner] = 1
    t = b"".join(conds) + bytes(20 * (16 - len(conds))) + b"".join(acts) + bytes(32 * (64 - len(acts)))
    t += struct.pack("<I", 0) + bytes(owners)
    assert len(t) == 2400
    return t


def fast_cycle(owner):
    """Zero waits: the trigger list runs about every other frame instead of every 31 frames."""
    return [trigger(owner, [always()], [act(kind=4)] * 62) for _ in range(3)]


def strx(texts):
    head, body, offs = 4 + 4 * len(texts), b"\0", []
    for t in texts:
        offs.append(head + len(body))
        body += t + b"\0"
    return struct.pack(f"<I{len(offs)}I", len(offs), *offs) + body


def write(dst, size, tile, units, sprites, locs, triggers, texts, title, era, techs):
    """units: (x, y, id, owner, hangar)  sprites: (id, x, y)  locs: (name, l, t, r, b), numbers start at 1."""
    dst = pathlib.Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC, dst)
    m = mpqapi.MPQ.open(str(dst))
    c = CHK()
    c.loadchk(m.extract_file(r"staredit\scenario.chk"))
    assert len(locs) < ANYWHERE
    c.setsection("DIM ", struct.pack("<HH", size, size))
    c.setsection("ERA ", struct.pack("<H", era))
    cells = struct.pack(f"<{size * size}H", *[tile(x, y) for y in range(size) for x in range(size)])
    c.setsection("MTXM", cells)
    c.setsection("TILE", cells)
    c.setsection("MASK", bytes(size * size))
    c.setsection("THG2", b"".join(struct.pack("<HHHBBH", i, x, y, 11, 0, 0x1000) for i, x, y in sprites))
    owner = [0] * 12
    owner[P1], owner[P2], owner[P3] = 6, 5, 5
    c.setsection("OWNR", bytes(owner))
    side = bytearray(c.getsection("SIDE"))
    side[P1], side[P2], side[P3] = 1, 2, 2
    c.setsection("SIDE", bytes(side))
    colors = [1, 0, 0, 3, 4, 5, 6, 7]
    c.setsection("COLR", bytes(colors))
    crgb = bytearray(32)
    for p, col in enumerate(colors):
        crgb[p * 3 + 2], crgb[24 + p] = col, 3
    c.setsection("CRGB", bytes(crgb))
    tech = bytearray(c.getsection("PTEx"))
    assert len(tech) == 1672
    for t in techs:                                      # Player 1: allowed and researched
        tech[t] = tech[528 + t] = 1
        tech[1144 + t] = 0
    c.setsection("PTEx", bytes(tech))
    unix = bytearray(c.getsection("UNIx"))               # Nuclear Missile: free and ready at once, the rest is stock
    assert len(unix) == 4168
    unix[NUKE] = 0
    struct.pack_into("<I", unix, 228 + 4 * NUKE, 100 * 256)
    struct.pack_into("<H", unix, 228 * 5 + 2 * NUKE, 0)
    unix[228 * 7 + NUKE] = 0
    for column, value in ((8, 1), (10, 0), (12, 0), (14, 0)):          # build time, minerals, gas, name
        struct.pack_into("<H", unix, 228 * column + 2 * NUKE, value)
    c.setsection("UNIx", bytes(unix))
    base = [t.encode() for t in (title, "Map settings only", "Anywhere", "You", "Enemy", "-", "-")]
    c.setsection("STRx", strx(base + texts + [l[0].encode() for l in locs]))
    c.setsection("SPRP", struct.pack("<HH", 1, 2))
    forc = bytearray(c.getsection("FORC"))
    forc[0:8] = bytes([0, 1, 1, 2, 2, 2, 2, 2])
    forc[8:16] = struct.pack("<4H", 4, 5, 6, 7)
    forc[16:20] = bytes(4)
    c.setsection("FORC", bytes(forc))
    mrgn = bytearray(255 * 20)
    for i, (_, l, t, r, b) in enumerate(locs):
        struct.pack_into("<IIIIHH", mrgn, i * 20, l, t, r, b, 8 + len(texts) + i, 0)
    struct.pack_into("<IIIIHH", mrgn, (ANYWHERE - 1) * 20, 0, 0, size * 32, size * 32, 3, 0)
    c.setsection("MRGN", bytes(mrgn))
    c.setsection("UNIT", b"".join(
        struct.pack("<IHHHHHHBBBBIHHII", i + 1, x, y, uid, 0, 0, 0x3F, own, 100, 100, 100, 0, hang, 0, 0, 0)
        for i, (x, y, uid, own, hang) in enumerate(units)))
    c.setsection("TRIG", b"".join(triggers))
    chk = HERE / "probe" / f"{dst.stem}.chk"
    chk.parent.mkdir(exist_ok=True)
    chk.write_bytes(c.savechk())
    m.add_file(r"staredit\scenario.chk", str(chk))
    m.compact()
    del m
    print("OK", dst, dst.stat().st_size, "units", len(units), "sprites", len(sprites),
          "triggers", len(triggers), "locations", len(locs))
