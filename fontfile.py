"""Reads letter widths straight from the font file, so captions and cards are measured, never guessed. Needs nothing installed."""
import struct
from functools import lru_cache
from pathlib import Path

FONTS = Path(__file__).resolve().parent / "fonts"


@lru_cache(maxsize=None)
def font(name):
    b = (FONTS / f"{name}.ttf").read_bytes()
    tables = {}
    for i in range(struct.unpack(">H", b[4:6])[0]):
        tag, _, off, size = struct.unpack(">4sIII", b[12 + 16 * i:28 + 16 * i])
        tables[tag.decode()] = off
    upm = struct.unpack(">H", b[tables["head"] + 18:tables["head"] + 20])[0]
    count = struct.unpack(">H", b[tables["hhea"] + 34:tables["hhea"] + 36])[0]
    h = tables["hmtx"]
    adv = [struct.unpack(">H", b[h + 4 * i:h + 4 * i + 2])[0] for i in range(count)]
    win_up, win_down = struct.unpack(">HH", b[tables["OS/2"] + 74:tables["OS/2"] + 78])
    cap = struct.unpack(">h", b[tables["OS/2"] + 88:tables["OS/2"] + 90])[0]
    c, glyph = tables["cmap"], {}
    subs = [struct.unpack(">HHI", b[c + 4 + 8 * i:c + 12 + 8 * i]) for i in range(struct.unpack(">H", b[c + 2:c + 4])[0])]
    at = c + next(o for p, e, o in subs if (p, e) in ((3, 1), (0, 3)))
    n = struct.unpack(">H", b[at + 6:at + 8])[0] // 2
    row = lambda k: struct.unpack(f">{n}H", b[at + 14 + k:at + 14 + k + 2 * n])
    ends, starts, deltas, ranges = row(0), row(2 * n + 2), row(4 * n + 2), row(6 * n + 2)
    for i in range(n):
        for ch in range(starts[i], min(ends[i], 0xFFFE) + 1):
            if ranges[i]:
                p = at + 14 + 6 * n + 2 + 2 * i + ranges[i] + 2 * (ch - starts[i])
                g = struct.unpack(">H", b[p:p + 2])[0]
                g = (g + deltas[i]) & 0xFFFF if g else 0
            else:
                g = (ch + deltas[i]) & 0xFFFF
            if g:
                glyph[ch] = adv[min(g, count - 1)] / upm
    return {"w": glyph, "win": (win_up + win_down) / upm, "cap": cap / upm}


def width(text, size, name="Montserrat-Bold"):
    w = font(name)["w"]
    return sum(w.get(ord(ch), 0.65) for ch in text) * size


def fit(text, room, size, least=20, name="Montserrat-Bold"):
    """The biggest size up to `size` at which this text fits on one line. It only ever shrinks."""
    w = width(text, 1, name)
    return max(least, min(size, room / w if w else size))


def wrap(text, room, size, name="Montserrat-Bold"):
    lines, line = [], ""
    for word in text.split():
        t = f"{line} {word}".strip()
        if line and width(t, size, name) > room:
            lines.append(line)
            line = word
        else:
            line = t
    return lines + [line] if line else lines


def ass_size(px, name="Montserrat-Bold"):
    """Subtitles measure a font by its full line height, not by its em. This is the number that gives the same letters."""
    return px * font(name)["win"]
