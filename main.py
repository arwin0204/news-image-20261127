#!/usr/bin/env python3
"""news-image-20261127: draw a one-page newspaper front page summing up
the world news of Friday 27 November 2026 as a 1024x1024 PNG.

Pure Python 3 stdlib (zlib, struct, os). No network. Deterministic:
the same bytes are written on every run.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (248, 244, 236)
INK = (26, 26, 26)
RED = (178, 34, 34)
NAVY = (30, 58, 95)
GREY = (110, 105, 95)
LIGHT = (232, 226, 214)
CARD = (255, 253, 247)
TEAL = (14, 116, 110)
GOLD = (146, 96, 10)

# ---------------------------------------------------------------- font -----
# 5x7 bitmap font, written by hand for this entry.
# Each glyph: 7 rows of 5 bits, "1" = pixel on.
def _g(*rows):
    return rows

FONT = {
    "A": _g("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": _g("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": _g("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": _g("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": _g("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": _g("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": _g("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": _g("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": _g("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": _g("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": _g("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": _g("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": _g("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": _g("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": _g("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": _g("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": _g("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": _g("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": _g("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": _g("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": _g("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": _g("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": _g("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": _g("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": _g("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": _g("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": _g("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": _g("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    "c": _g("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": _g("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    "e": _g("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": _g("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": _g("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": _g("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    "i": _g("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": _g("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    "k": _g("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": _g("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": _g("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": _g("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    "o": _g("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": _g("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": _g("00000", "00000", "01101", "10011", "01111", "00001", "00001"),
    "r": _g("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": _g("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": _g("01000", "01000", "11110", "01000", "01000", "01001", "00110"),
    "u": _g("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": _g("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": _g("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": _g("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": _g("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": _g("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": _g("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": _g("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": _g("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": _g("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": _g("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": _g("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": _g("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": _g("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": _g("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": _g("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": _g("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": _g("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": _g("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": _g("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": _g("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": _g("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": _g("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": _g("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": _g("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "(": _g("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": _g("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": _g("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": _g("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "/": _g("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "+": _g("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": _g("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': _g("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "$": _g("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "*": _g("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(px, x, y, s, scale, color):
    """Draw text at (x, y) top-left. Returns width in pixels."""
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT["?"])
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == "1":
                    for dy in range(scale):
                        for dx in range(scale):
                            set_px(px, cx + c * scale + dx, y + r * scale + dy, color)
        cx += 6 * scale
    return cx - x - scale


def draw_text_centered(px, cx, y, s, scale, color):
    w = text_width(s, scale)
    draw_text(px, cx - w // 2, y, s, scale, color)


def wrap_text(s, scale, max_w):
    """Greedy word wrap. Returns list of lines."""
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# -------------------------------------------------------------- canvas -----
def new_canvas():
    px = bytearray(W * H * 3)
    for i in range(0, len(px), 3):
        px[i], px[i + 1], px[i + 2] = PAPER
    return px


def set_px(px, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = color


def fill_rect(px, x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i + 1], px[i + 2] = color


def hline(px, x, y, w, color, t=1):
    fill_rect(px, x, y, w, t, color)


def vline(px, x, y, h, color, t=1):
    fill_rect(px, x, y, t, h, color)


def draw_rect_outline(px, x, y, w, h, color, t=1):
    hline(px, x, y, w, color, t)
    hline(px, x, y + h - t, w, color, t)
    vline(px, x, y, h, color, t)
    vline(px, x + w - t, y, h, color, t)


def draw_circle(px, cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                set_px(px, xx, yy, color)


def draw_circle_outline(px, cx, cy, r, color, t=2):
    for yy in range(cy - r - t, cy + r + t + 1):
        for xx in range(cx - r - t, cx + r + t + 1):
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            if (r - t) ** 2 <= d2 <= (r + t) ** 2:
                set_px(px, xx, yy, color)


def draw_globe(px, cx, cy, r):
    """Simple wireframe globe: circle, meridians, parallels, land blobs."""
    draw_circle(px, cx, cy, r, (214, 232, 240))
    draw_circle_outline(px, cx, cy, r, NAVY, 3)
    # meridians (vertical ellipses approximated by columns)
    for k in (-2, -1, 0, 1, 2):
        rx = abs(r * k) // 3
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            if dy * dy > r * r:
                continue
            half = int((r * r - dy * dy) ** 0.5)
            if rx == 0:
                set_px(px, cx, yy, NAVY)
            else:
                xx = cx + int(half * rx / r)
                set_px(px, xx, yy, NAVY)
                set_px(px, cx - int(half * rx / r), yy, NAVY)
    # parallels
    for k in (-1, 0, 1):
        yy = cy + k * r // 2
        half = int((r * r - (yy - cy) ** 2) ** 0.5)
        for xx in range(cx - half, cx + half + 1):
            set_px(px, xx, yy, NAVY)
    # land blobs
    draw_circle(px, cx - r // 3, cy - r // 4, r // 4, (46, 125, 90))
    draw_circle(px, cx + r // 3, cy + r // 5, r // 5, (46, 125, 90))
    draw_circle(px, cx + r // 5, cy - r // 2, r // 6, (46, 125, 90))


# -------------------------------------------------------------- stories -----
# Six stories, all first reported on Friday 27 November 2026.
LEAD = {
    "tag": "MIDDLE EAST  -  LEAD STORY",
    "color": RED,
    "headline": "DRONE STRIKE KILLS TWO ITALIANS IN KUWAIT; IRAN DENIES ROLE",
    "body": "Kuwait says an Iranian drone strike killed two Italian "
            "workers. Tehran denies responsibility as tensions rise "
            "across the Gulf and capitals demand answers.",
    "source": "The New York Times / BBC",
}

CARDS = [
    {
        "tag": "GAZA",
        "color": RED,
        "headline": "ISRAEL KILLS 10 IN GAZA; HAMAS WEIGHS RESPONSE",
        "body": "Israeli strikes killed 10 people in Gaza. Hamas said it "
                "was weighing its response as the fragile ceasefire came "
                "under fresh strain.",
        "source": "Reuters",
    },
    {
        "tag": "UNITED STATES",
        "color": NAVY,
        "headline": "STORMS WRECK THANKSGIVING TRAVEL; MACY'S PARADE POSTPONED",
        "body": "Powerful storms cut power to more than 500,000 homes and "
                "forced New York to postpone the 100th Macy's "
                "Thanksgiving Day Parade.",
        "source": "NPR / BBC",
    },
    {
        "tag": "BRITAIN",
        "color": TEAL,
        "headline": "UK MIGRATION LOWEST SINCE 1997",
        "body": "Net migration fell to 77,000 in the year to June - the "
                "lowest this century outside the pandemic.",
        "source": "BBC / The New York Times",
    },
    {
        "tag": "SPAIN",
        "color": GOLD,
        "headline": "TANKER CAPSIZES OFF IBIZA",
        "body": "A diesel tanker carrying up to 7,000 tonnes capsized near "
                "Ibiza, killing one person. Spain is assessing the spill "
                "risk.",
        "source": "BBC",
    },
    {
        "tag": "SPORT",
        "color": NAVY,
        "headline": "GUKESH, SINDAROV DRAW MARATHON GAME 3",
        "body": "Champion Gukesh and challenger Javokhir Sindarov played "
                "out a marathon draw in Game 3 of the World Chess "
                "Championship.",
        "source": "India Today / The Hindu",
    },
]


def draw_card(px, x, y, w, h, story, head_scale, body_scale):
    fill_rect(px, x, y, w, h, CARD)
    draw_rect_outline(px, x, y, w, h, INK, 2)
    fill_rect(px, x, y, w, 6, story["color"])
    # tag chip
    pad = 16
    tag = story["tag"]
    tw = text_width(tag, 2) + 16
    fill_rect(px, x + pad, y + 18, tw, 24, story["color"])
    draw_text(px, x + pad + 8, y + 22, tag, 2, (255, 255, 255))
    # headline
    lines = wrap_text(story["headline"], head_scale, w - 2 * pad)
    hy = y + 56
    for ln in lines:
        draw_text(px, x + pad, hy, ln, head_scale, INK)
        hy += 7 * head_scale + 6
    # rule
    hline(px, x + pad, hy + 2, w - 2 * pad, LIGHT, 3)
    # body (clipped to the space above the source line)
    by = hy + 14
    body_lines = wrap_text(story["body"], body_scale, w - 2 * pad)
    line_h = 7 * body_scale + 5
    max_lines = max(0, (y + h - 34 - by) // line_h)
    for ln in body_lines[:max_lines]:
        draw_text(px, x + pad, by, ln, body_scale, (58, 54, 48))
        by += line_h
    # source line at bottom
    draw_text(px, x + pad, y + h - 26, "Source: " + story["source"], 1, GREY)


def draw():
    px = new_canvas()
    M = 32  # outer margin

    # top red rule
    fill_rect(px, 0, 0, W, 10, RED)
    hline(px, M, 14, W - 2 * M, INK, 2)

    # masthead: globe left, title right
    draw_globe(px, 92, 96, 52)
    draw_text(px, 168, 46, "THE WORLD TODAY", 6, INK)
    draw_text(px, 168, 96, "FRIDAY  27  NOVEMBER  2026", 3, RED)
    hline(px, M, 138, W - 2 * M, INK, 4)
    hline(px, M, 146, W - 2 * M, INK, 2)

    # lead story
    draw_card(px, M, 162, W - 2 * M, 200, LEAD, 4, 2)

    # row of two cards
    y2 = 376
    cw2 = (W - 2 * M - 16) // 2
    draw_card(px, M, y2, cw2, 258, CARDS[0], 3, 2)
    draw_card(px, M + cw2 + 16, y2, cw2, 258, CARDS[1], 3, 2)

    # row of three cards
    y3 = 648
    cw3 = (W - 2 * M - 32) // 3
    for i in range(3):
        draw_card(px, M + i * (cw3 + 16), y3, cw3, 312, CARDS[2 + i], 3, 2)

    # footer
    hline(px, M, 968, W - 2 * M, INK, 2)
    draw_text_centered(
        px, W // 2, 980,
        "Six stories from Friday 27 November 2026 - as reported that day",
        2, INK)
    draw_text_centered(
        px, W // 2, 1002,
        "Sources: The New York Times - BBC - Reuters - NPR - India Today - The Hindu",
        1, GREY)
    return px


# -------------------------------------------------------------- png --------
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def encode_png(px):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(draw())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
