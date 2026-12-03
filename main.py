"""Draw a newspaper front page summing up the world news of
Thursday 3 December 2026, and write it to /output/entry.png.

Pure Python standard library only (math, os, struct, zlib).
Fully deterministic: no clock, no randomness, no network, no
file reads besides this program itself. Running it twice writes
byte-identical PNGs.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 232)
CARD = (253, 251, 245)
INK = (20, 20, 20)
GREY = (96, 92, 82)
RED = (179, 39, 30)
BLUE = (29, 78, 137)
NAVY = (30, 58, 95)
TEAL = (15, 118, 110)
GOLD = (166, 124, 0)
GREEN = (46, 125, 50)
PURPLE = (106, 27, 154)
ORANGE = (180, 83, 9)
WHITE = (255, 255, 255)
YELLOW = (232, 180, 32)
LIGHTGREY = (210, 205, 192)

# ---------------------------------------------------------------- font
# A hand-drawn 5x7 bitmap font: capitals, digits and basic punctuation.
# Each glyph is 7 rows of 5 characters; '#' is a filled pixel.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "&": (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
}


# ------------------------------------------------------------- screen
class Screen:
    """A plain RGB pixel buffer with tiny vector drawing helpers."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def fill(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + (x1 - x0) * 3] = row

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def thick_line(self, x0, y0, x1, y1, c, t):
        # A thick line drawn as a stack of parallel thin lines.
        for k in range(-(t // 2), t - t // 2):
            if abs(x1 - x0) >= abs(y1 - y0):
                self.line(x0, y0 + k, x1, y1 + k, c)
            else:
                self.line(x0 + k, y0, x1 + k, y1, c)

    def rect(self, x, y, w, h, c, t=1):
        for k in range(t):
            self.fill(x + k, y + k, w - 2 * k, 1, c)
            self.fill(x + k, y + h - 1 - k, w - 2 * k, 1, c)
            self.fill(x + k, y + k, 1, h - 2 * k, c)
            self.fill(x + w - 1 - k, y + k, 1, h - 2 * k, c)

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            half = int(math.sqrt(max(0, r * r - (yy - cy) * (yy - cy))))
            self.fill(cx - half, yy, 2 * half + 1, 1, c)

    def ring(self, cx, cy, r, c, t=3):
        for rr in range(r - t + 1, r + 1):
            for a in range(360):
                rad = math.radians(a)
                self.set(int(cx + rr * math.cos(rad)),
                         int(cy + rr * math.sin(rad)), c)

    def poly(self, pts, c):
        # Scanline fill for a simple polygon.
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    t = (yy - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.fill(int(xs[k]), yy, int(xs[k + 1]) - int(xs[k]) + 1, 1, c)

    def star(self, cx, cy, r, c):
        # An 8-point sparkle: two crossed diamonds.
        self.poly([(cx, cy - r), (cx + r // 3, cy - r // 3),
                   (cx + r, cy), (cx + r // 3, cy + r // 3),
                   (cx, cy + r), (cx - r // 3, cy + r // 3),
                   (cx - r, cy), (cx - r // 3, cy - r // 3)], c)

    # -- text ------------------------------------------------------
    def text_w(self, s, scale):
        if not s:
            return 0
        return len(s) * 6 * scale - scale

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for ry in range(7):
                row = glyph[ry]
                for rx in range(5):
                    if row[rx] == "#":
                        self.fill(cx + rx * scale, y + ry * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, c):
        return self.text(cx - self.text_w(s, scale) // 2, y, s, scale, c)

    def wrap(self, s, maxw, scale):
        lines = []
        cur = ""
        for word in s.split(" "):
            trial = word if not cur else cur + " " + word
            if self.text_w(trial, scale) <= maxw:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- png
def _chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data +
            struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def write_png(path, scr):
    raw = bytearray()
    for y in range(scr.h):
        raw.append(0)  # filter: none
        raw += scr.px[y * scr.w * 3:(y + 1) * scr.w * 3]
    ihdr = struct.pack(">IIBBBBB", scr.w, scr.h, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


# ------------------------------------------------------------- icons
# Each icon is drawn around a centre (cx, cy) inside a ~76x64 box.
# Simple flat vector shapes, one per story, so the picture reads
# even at 300 px wide.

def icon_embassy(s, cx, cy):
    # German embassy: columned building, German flag, blast starburst.
    s.fill(cx - 62, cy + 8, 124, 52, (226, 220, 205))
    s.rect(cx - 62, cy + 8, 124, 52, INK, 2)
    s.poly([(cx - 70, cy + 8), (cx, cy - 26), (cx + 70, cy + 8)], (226, 220, 205))
    s.line(cx - 70, cy + 8, cx, cy - 26, INK)
    s.line(cx, cy - 26, cx + 70, cy + 8, INK)
    s.disc(cx, cy - 10, 7, GOLD)
    for k in range(4):
        x = cx - 48 + k * 32
        s.fill(x, cy + 12, 12, 44, WHITE)
        s.rect(x, cy + 12, 12, 44, INK, 1)
    s.fill(cx - 68, cy + 60, 136, 4, INK)
    s.fill(cx - 74, cy + 66, 148, 4, INK)
    # Flag pole and German flag on the roof.
    s.fill(cx - 1, cy - 52, 3, 28, INK)
    s.fill(cx + 2, cy - 52, 26, 5, INK)
    s.fill(cx + 2, cy - 47, 26, 5, RED)
    s.fill(cx + 2, cy - 42, 26, 5, YELLOW)
    # Blast starburst at the top-right corner.
    s.star(cx + 58, cy - 34, 16, YELLOW)
    s.star(cx + 58, cy - 34, 9, ORANGE)
    s.disc(cx - 58, cy - 30, 6, LIGHTGREY)
    s.disc(cx - 46, cy - 38, 8, LIGHTGREY)


def icon_boat(s, cx, cy):
    # Migrant boat on waves, with a life ring.
    s.thick_line(cx, cy - 26, cx, cy + 4, INK, 2)
    s.poly([(cx + 2, cy - 26), (cx + 2, cy + 2), (cx + 26, cy + 2)], RED)
    s.poly([(cx - 40, cy + 4), (cx + 40, cy + 4),
            (cx + 28, cy + 22), (cx - 28, cy + 22)], NAVY)
    s.fill(cx - 40, cy + 4, 80, 3, INK)
    for k, wy in enumerate((cy + 30, cy + 38)):
        x = cx - 44
        while x < cx + 40:
            s.line(x, wy, x + 8, wy - 4, BLUE)
            s.line(x + 8, wy - 4, x + 16, wy, BLUE)
            x += 18
    s.ring(cx + 34, cy - 16, 10, RED, 4)
    s.disc(cx + 34, cy - 16, 2, RED)


def icon_flags(s, cx, cy):
    # Two state flags: China (red, yellow star) and North Korea.
    s.fill(cx - 26, cy - 30, 3, 58, INK)
    s.fill(cx + 24, cy - 30, 3, 58, INK)
    s.fill(cx - 23, cy - 30, 34, 20, RED)
    s.star(cx - 13, cy - 20, 6, YELLOW)
    s.fill(cx + 27, cy - 30, 34, 20, BLUE)
    s.fill(cx + 27, cy - 20, 34, 4, WHITE)
    s.fill(cx + 27, cy - 16, 34, 6, RED)
    s.disc(cx + 44, cy - 20, 4, WHITE)
    s.fill(cx - 44, cy + 28, 88, 3, INK)
    # A small handshake arc of hands meeting below the flags.
    s.line(cx - 10, cy + 14, cx, cy + 22, INK)
    s.line(cx + 10, cy + 14, cx, cy + 22, INK)


def icon_storm(s, cx, cy):
    # Rain cloud over a flooded tent.
    s.disc(cx - 20, cy - 14, 14, GREY)
    s.disc(cx, cy - 20, 17, GREY)
    s.disc(cx + 20, cy - 14, 14, GREY)
    s.fill(cx - 34, cy - 14, 68, 12, GREY)
    for k in range(3):
        x = cx - 22 + k * 20
        s.thick_line(x, cy + 2, x - 5, cy + 14, BLUE, 2)
    s.poly([(cx - 32, cy + 30), (cx, cy + 6), (cx + 32, cy + 30)], TEAL)
    s.poly([(cx - 7, cy + 30), (cx, cy + 16), (cx + 7, cy + 30)], INK)
    s.fill(cx - 40, cy + 30, 80, 3, BLUE)


def icon_shield(s, cx, cy):
    # A shield carrying a dollar sign: the military budget.
    s.poly([(cx, cy - 30), (cx + 26, cy - 20), (cx + 26, cy + 2),
            (cx, cy + 30), (cx - 26, cy + 2), (cx - 26, cy - 20)], NAVY)
    s.poly([(cx, cy - 24), (cx + 20, cy - 16), (cx + 20, cy + 2),
            (cx, cy + 24), (cx - 20, cy + 2), (cx - 20, cy - 16)], WHITE)
    s.text(cx - 8, cy - 12, "$", 2, NAVY)
    s.star(cx, cy - 34, 6, GOLD)


def icon_parliament(s, cx, cy):
    # Parliament building with a dome and a ballot box.
    s.disc(cx, cy - 2, 16, GOLD)
    s.fill(cx - 16, cy - 2, 32, 4, GOLD)
    for k in range(3):
        x = cx - 26 + k * 22
        s.fill(x, cy - 2, 8, 16, WHITE)
        s.rect(x, cy - 2, 8, 16, INK, 1)
    s.fill(cx - 34, cy + 14, 68, 12, (226, 220, 205))
    s.rect(cx - 34, cy + 14, 68, 12, INK, 2)
    s.fill(cx - 1, cy - 30, 3, 14, INK)
    s.fill(cx + 2, cy - 30, 16, 5, ORANGE)
    s.fill(cx + 2, cy - 25, 16, 5, WHITE)
    s.fill(cx + 2, cy - 20, 16, 5, GREEN)
    # Ballot box with a tick.
    s.fill(cx + 26, cy + 14, 18, 12, BLUE)
    s.line(cx + 28, cy + 20, cx + 33, cy + 25, WHITE)
    s.line(cx + 33, cy + 25, cx + 42, cy + 15, WHITE)


def icon_scales(s, cx, cy):
    # Scales of justice: the ICC trial.
    s.thick_line(cx, cy - 30, cx, cy + 26, INK, 3)
    s.thick_line(cx - 32, cy - 24, cx + 32, cy - 24, INK, 3)
    s.disc(cx, cy - 32, 4, GOLD)
    for side in (-1, 1):
        px = cx + side * 32
        s.line(px, cy - 24, px - 11, cy - 4, INK)
        s.line(px, cy - 24, px + 11, cy - 4, INK)
        s.poly([(px - 13, cy - 4), (px + 13, cy - 4), (px, cy + 6)], GOLD)
    s.fill(cx - 18, cy + 26, 36, 3, INK)


def icon_quake(s, cx, cy):
    # Seismograph zigzag over cracked ground and a leaning tower.
    pts = [(cx - 40, cy - 18), (cx - 28, cy - 18), (cx - 22, cy - 30),
           (cx - 14, cy - 6), (cx - 6, cy - 26), (cx + 2, cy - 10),
           (cx + 10, cy - 30), (cx + 18, cy - 8), (cx + 26, cy - 18),
           (cx + 40, cy - 18)]
    for a, b in zip(pts, pts[1:]):
        s.thick_line(a[0], a[1], b[0], b[1], RED, 2)
    s.poly([(cx - 34, cy + 28), (cx - 22, cy - 2), (cx - 6, cy + 2),
            (cx - 14, cy + 28)], LIGHTGREY)
    s.line(cx - 22, cy - 2, cx - 34, cy + 28, INK)
    s.line(cx - 22, cy - 2, cx - 6, cy + 2, INK)
    s.line(cx - 6, cy + 2, cx - 14, cy + 28, INK)
    s.fill(cx - 28, cy + 4, 6, 6, INK)
    s.fill(cx - 24, cy + 15, 6, 6, INK)
    for k, gy in enumerate((cy + 14, cy + 22)):
        x = cx - 40
        while x < cx + 40:
            s.line(x, gy, x + 7, gy + 5, INK)
            s.line(x + 7, gy + 5, x + 14, gy, INK)
            x += 16


def icon_book(s, cx, cy):
    # An open book with sparkles: the Word of the Year.
    s.poly([(cx - 34, cy - 12), (cx, cy - 4), (cx, cy + 22),
            (cx - 34, cy + 14)], WHITE)
    s.poly([(cx + 34, cy - 12), (cx, cy - 4), (cx, cy + 22),
            (cx + 34, cy + 14)], WHITE)
    s.rect(cx - 34, cy - 12, 68, 2, INK, 1)
    s.line(cx - 34, cy - 12, cx, cy - 4, INK)
    s.line(cx + 34, cy - 12, cx, cy - 4, INK)
    s.line(cx, cy - 4, cx, cy + 22, INK)
    s.line(cx - 34, cy + 14, cx, cy + 22, INK)
    s.line(cx + 34, cy + 14, cx, cy + 22, INK)
    for k in range(3):
        s.line(cx - 28, cy - 2 + k * 6, cx - 8, cy + 2 + k * 6, GREY)
        s.line(cx + 8, cy + 2 + k * 6, cx + 28, cy - 2 + k * 6, GREY)
    s.star(cx - 34, cy - 26, 7, GOLD)
    s.star(cx + 34, cy - 26, 7, GOLD)
    s.star(cx, cy - 32, 8, GOLD)


# ------------------------------------------------------------- layout
LEAD = {
    "tag": "LEAD - UKRAINE",
    "headline": ["GERMAN EMBASSY HIT AS", "24 KILLED IN UKRAINE"],
    "body": ("RUSSIAN ATTACKS ACROSS UKRAINE KILL 24. A DRONE STRIKE "
             "DAMAGES THE GERMAN EMBASSY IN KYIV. GERMANY SAYS IT WILL "
             "KEEP SUPPORTING UKRAINE."),
    "stat": "24 KILLED",
}

# tag, colour, icon, headline, body, stat
STORIES = [
    ("MAURITANIA", BLUE, icon_boat,
     "MIGRANT BOAT SINKS, 224 DEAD",
     "A BOAT CARRYING MIGRANTS SINKS OFF THE COAST. 224 PEOPLE DEAD.",
     "224 DEAD"),
    ("CHINA", RED, icon_flags,
     "KIM TO MAKE STATE VISIT TO CHINA",
     "KIM JONG UN WILL TRAVEL TO BEIJING AT XI'S INVITATION.",
     "FIRST IN 15 YEARS"),
    ("GAZA", TEAL, icon_storm,
     "STORM FLOODS 20,000 GAZA TENTS",
     "HEAVY RAIN FLOODS SHELTERS IN GAZA. SEWAGE OVERFLOWS.",
     "20,000 TENTS FLOODED"),
    ("UNITED STATES", NAVY, icon_shield,
     "TRUMP SEEKS $1.5 TRILLION FOR MILITARY",
     "TRUMP URGES CONGRESS TO BACK A $1.5 TRILLION BUDGET.",
     "$1.5 TRILLION"),
    ("INDIA", GOLD, icon_parliament,
     "INDIA PASSES DELIMITATION BILL",
     "LOK SABHA PASSES THE BILL, 363 VOTES. 33% WOMEN'S QUOTA.",
     "850 SEATS"),
    ("THE HAGUE", PURPLE, icon_scales,
     "DUTERTE PLEADS NOT GUILTY AT ICC",
     "EX-PRESIDENT PLEADS NOT GUILTY AS HIS ICC TRIAL OPENS.",
     "NOT GUILTY PLEA"),
    ("MEXICO", GREEN, icon_quake,
     "MAGNITUDE 6.8 QUAKE SHAKES MEXICO",
     "A MAGNITUDE-6.8 QUAKE SHAKES SOUTHERN MEXICO.",
     "MAGNITUDE 6.8"),
    ("CULTURE", ORANGE, icon_book,
     "OXFORD WORD OF THE YEAR: SLOPAGANDA",
     "OXFORD NAMES SLOPAGANDA ITS WORD OF THE YEAR 2026.",
     "WORD OF THE YEAR"),
]


def draw_masthead(s):
    s.fill(24, 18, 976, 2, INK)
    s.fill(24, 22, 976, 2, INK)
    s.text_center(512, 32, "THE WORLD IN ONE PAGE", 6, INK)
    s.disc(88, 53, 5, RED)
    s.disc(936, 53, 5, RED)
    s.fill(24, 84, 976, 2, INK)
    s.fill(24, 88, 976, 2, INK)
    # Black date bar.
    s.fill(24, 98, 976, 42, INK)
    s.text_center(512, 105, "THURSDAY, 3 DECEMBER 2026", 4, WHITE)
    s.text_center(512, 150,
                  "NINE STORIES FROM AROUND THE WORLD - ONE DAY, ONE PAGE",
                  2, RED)


def draw_lead(s):
    x, y, w, h = 24, 176, 976, 216
    s.fill(x, y, w, h, CARD)
    s.rect(x, y, w, h, INK, 3)
    # Icon on the left, behind a divider.
    icon_embassy(s, 138, 284)
    s.fill(248, y + 10, 2, h - 20, LIGHTGREY)
    # Headline.
    hy = y + 18
    for line in LEAD["headline"]:
        s.text(268, hy, line, 4, INK)
        hy += 32
    s.fill(268, hy + 2, 712, 3, RED)
    # Body, wrapped to the panel width.
    by = hy + 16
    for line in s.wrap(LEAD["body"], 712, 2):
        s.text(268, by, line, 2, INK)
        by += 16
    # Stat line in red.
    s.text(268, by + 10, LEAD["stat"], 3, RED)


def draw_cell(s, x, y, w, h, story):
    tag, colour, icon, headline, body, stat = story
    s.fill(x, y, w, h, CARD)
    s.rect(x, y, w, h, INK, 2)
    # Colour tag bar.
    s.fill(x + 2, y + 2, w - 4, 26, colour)
    s.text_center(x + w // 2, y + 8, tag, 2, WHITE)
    # Pictogram.
    icon(s, x + w // 2, y + 64)
    # Headline, centred, wrapped to the cell width.
    lines = s.wrap(headline, w - 18, 2)
    hy = y + 104
    for line in lines:
        s.text_center(x + w // 2, hy, line, 2, INK)
        hy += 16
    # Body, centred.
    by = hy + 6
    for line in s.wrap(body, w - 18, 2):
        s.text_center(x + w // 2, by, line, 2, GREY)
        by += 16
    # Stat in red, centred, may wrap to two lines.
    sy = by + 8
    for line in s.wrap(stat, w - 18, 2):
        s.text_center(x + w // 2, sy, line, 2, RED)
        sy += 16


def draw_page():
    s = Screen(W, H, PAPER)
    draw_masthead(s)
    draw_lead(s)
    # 4x2 grid of story panels.
    cw, ch, gx, gy = 235, 258, 12, 12
    for i, story in enumerate(STORIES):
        cx = 24 + (i % 4) * (cw + gx)
        cy = 404 + (i // 4) * (ch + gy)
        draw_cell(s, cx, cy, cw, ch, story)
    # Footer.
    s.fill(24, 944, 976, 2, INK)
    s.text_center(512, 958,
                  "SOURCES: AP, REUTERS, BBC, AFP - EVENTS OF 3 DECEMBER 2026",
                  2, GREY)
    s.fill(24, 986, 976, 2, INK)
    return s


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    screen = draw_page()
    write_png(os.path.join(out_dir, "entry.png"), screen)


if __name__ == "__main__":
    main()
