#!/usr/bin/env python3
"""Draw the front page of 'The World in One Page' for Friday 27 November 2026.

Pure Python 3.13, standard library only. Renders a 1024x1024 newspaper-style
image with a hand-built 5x7 bitmap font and vector-drawn illustrations, then
encodes it as a PNG with zlib + struct. No network, no external libraries.
"""

import struct
import zlib
from pathlib import Path

W, H = 1024, 1024

# ---------------------------------------------------------------- palette ---
PAPER = (247, 243, 232)
INK = (20, 20, 20)
NAVY = (27, 42, 74)
RED = (176, 32, 32)
BLUE = (31, 78, 121)
TEAL = (14, 107, 107)
GOLD = (150, 110, 20)
GREY = (110, 108, 100)
LIGHT = (232, 226, 210)
WHITE = (255, 255, 255)
DARKBAND = (24, 24, 24)

# ------------------------------------------------------------- bitmap font --
# Each glyph is 7 rows of 5 pixels; '#' is ink, '.' is clear.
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
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#..#", ".#...", "###..", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "###..", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", ".####", ".....", ".....", "....."),
    "\u2014": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...#.", "..#..", "..#..", "..#..", "..#..", "..#..", "...#."),
    ")": (".#...", "..#..", "..#..", "..#..", "..#..", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "\u2019": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "\u2022": (".....", ".....", ".##..", ".##..", ".....", ".....", "....."),
    "\u00d7": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
}

# Fix the 'j' glyph (it was given 8 rows by mistake); keep only 7 rows.
FONT["j"] = ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##..")


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px advance per char)."""
    return len(text) * 6 * scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width px."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if text_width(trial, scale) <= max_width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas --
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        for i in range(w * h):
            self.buf[i * 3] = bg[0]
            self.buf[i * 3 + 1] = bg[1]
            self.buf[i * 3 + 2] = bg[2]

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, length, color, t=1):
        self.fill_rect(x, y, length, t, color)

    def vline(self, x, y, length, color, t=1):
        self.fill_rect(x, y, t, length, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        """Bresenham line with square thickness t."""
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.fill_rect(x0 - t // 2, y0 - t // 2, t, t, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=True):
        if fill:
            for dy in range(-r, r + 1):
                half = int((r * r - dy * dy) ** 0.5)
                self.fill_rect(cx - half, cy + dy, 2 * half + 1, 1, color)
        else:
            x, y, d = 0, r, 3 - 2 * r
            while x <= y:
                for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                               (cx + x, cy - y), (cx - x, cy - y),
                               (cx + y, cy + x), (cx - y, cy + x),
                               (cx + y, cy - x), (cx - y, cy - x)):
                    self.set(px, py, color)
                if d < 0:
                    d += 4 * x + 6
                else:
                    d += 4 * (x - y) + 10
                    y -= 1
                x += 1

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        """Filled triangle via scanlines."""
        pts = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        for y in range(ay, cy + 1):
            if y < by:
                xa = ax + (bx - ax) * (y - ay) / max(1, by - ay)
                xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
            else:
                xa = bx + (cx - bx) * (y - by) / max(1, cy - by)
                xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
            lo, hi = sorted((int(xa), int(xb)))
            self.fill_rect(lo, y, hi - lo + 1, 1, color)

    # ------------------------------------------------------------ text ------
    def draw_char(self, x, y, ch, scale, color, bold=False):
        glyph = FONT.get(ch)
        if glyph is None:
            glyph = FONT["?"]
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "#":
                    self.fill_rect(x + col * scale, y + row * scale,
                                   scale, scale, color)
                    if bold:
                        self.fill_rect(x + col * scale + 1, y + row * scale,
                                       scale, scale, color)

    def draw_text(self, x, y, text, scale, color, bold=False):
        cx = x
        for ch in text:
            self.draw_char(cx, y, ch, scale, color, bold)
            cx += 6 * scale
        return cx

    def draw_text_centered(self, cx, y, text, scale, color, bold=False):
        w = text_width(text, scale)
        self.draw_text(cx - w // 2, y, text, scale, color, bold)

    def draw_block(self, x, y, text, max_width, scale, color,
                   line_gap=4, bold=False):
        """Wrapped paragraph; returns the y just below the last line."""
        for line in wrap_text(text, max_width, scale):
            self.draw_text(x, y, line, scale, color, bold)
            y += 7 * scale + line_gap
        return y


# --------------------------------------------------------------- icons ------
def icon_ballot(cv, x, y, s):
    """Ballot box with a paper slip and a tick."""
    # box
    cv.fill_rect(x + 10 * s, y + 34 * s, 60 * s, 44 * s, NAVY)
    cv.fill_rect(x + 4 * s, y + 28 * s, 72 * s, 8 * s, RED)
    cv.fill_rect(x + 30 * s, y + 30 * s, 20 * s, 3 * s, PAPER)
    # paper slip going in
    cv.fill_rect(x + 26 * s, y + 4 * s, 28 * s, 26 * s, WHITE)
    cv.rect(x + 26 * s, y + 4 * s, 28 * s, 26 * s, INK, 2)
    # tick on the slip
    cv.line(x + 31 * s, y + 17 * s, x + 37 * s, y + 24 * s, RED, 3)
    cv.line(x + 37 * s, y + 24 * s, x + 50 * s, y + 9 * s, RED, 3)
    # "VOTE" label on the box
    cv.draw_text_centered(x + 40 * s, y + 50 * s, "VOTE", 2, WHITE, bold=True)


def icon_laptop(cv, x, y, s):
    """Laptop with a warning triangle on its screen."""
    cv.fill_rect(x + 8 * s, y + 14 * s, 64 * s, 42 * s, INK)
    cv.fill_rect(x + 12 * s, y + 18 * s, 56 * s, 34 * s, (250, 244, 214))
    cv.fill_rect(x + 2 * s, y + 56 * s, 76 * s, 6 * s, GREY)
    # warning triangle
    cv.triangle(x + 40 * s, y + 22 * s, x + 24 * s, y + 48 * s,
                x + 56 * s, y + 48 * s, (214, 164, 32))
    cv.fill_rect(x + 39 * s, y + 30 * s, 3 * s, 10 * s, INK)
    cv.fill_rect(x + 39 * s, y + 43 * s, 3 * s, 3 * s, INK)


def icon_chart(cv, x, y, s):
    """Rising bar / line chart with an arrow."""
    cv.fill_rect(x + 6 * s, y + 60 * s, 68 * s, 4 * s, INK)
    cv.fill_rect(x + 6 * s, y + 8 * s, 4 * s, 56 * s, INK)
    # bars
    cv.fill_rect(x + 14 * s, y + 44 * s, 10 * s, 16 * s, BLUE)
    cv.fill_rect(x + 28 * s, y + 36 * s, 10 * s, 24 * s, BLUE)
    cv.fill_rect(x + 42 * s, y + 28 * s, 10 * s, 32 * s, BLUE)
    cv.fill_rect(x + 56 * s, y + 18 * s, 10 * s, 42 * s, RED)
    # arrow above the last bar
    cv.line(x + 60 * s, y + 14 * s, x + 60 * s, y + 2 * s, RED, 3)
    cv.line(x + 60 * s, y + 2 * s, x + 54 * s, y + 8 * s, RED, 3)
    cv.line(x + 60 * s, y + 2 * s, x + 66 * s, y + 8 * s, RED, 3)


def icon_scales(cv, x, y, s):
    """Scales of justice."""
    cv.fill_rect(x + 38 * s, y + 6 * s, 4 * s, 52 * s, INK)
    cv.fill_rect(x + 14 * s, y + 14 * s, 52 * s, 3 * s, INK)
    cv.circle(x + 40 * s, y + 6 * s, 4 * s, GOLD)
    # left pan
    cv.line(x + 16 * s, y + 17 * s, x + 8 * s, y + 34 * s, INK, 2)
    cv.line(x + 16 * s, y + 17 * s, x + 24 * s, y + 34 * s, INK, 2)
    cv.fill_rect(x + 4 * s, y + 34 * s, 24 * s, 3 * s, GOLD)
    # right pan
    cv.line(x + 64 * s, y + 17 * s, x + 56 * s, y + 34 * s, INK, 2)
    cv.line(x + 64 * s, y + 17 * s, x + 72 * s, y + 34 * s, INK, 2)
    cv.fill_rect(x + 52 * s, y + 34 * s, 24 * s, 3 * s, GOLD)
    # base
    cv.fill_rect(x + 22 * s, y + 58 * s, 36 * s, 4 * s, INK)
    cv.fill_rect(x + 30 * s, y + 54 * s, 20 * s, 4 * s, INK)


def icon_boat(cv, x, y, s):
    """Small fishing boat on waves."""
    # mast and flag
    cv.fill_rect(x + 38 * s, y + 6 * s, 3 * s, 34 * s, INK)
    cv.triangle(x + 41 * s, y + 6 * s, x + 41 * s, y + 16 * s,
                x + 58 * s, y + 11 * s, RED)
    # sail
    cv.triangle(x + 38 * s, y + 10 * s, x + 38 * s, y + 36 * s,
                x + 18 * s, y + 36 * s, WHITE)
    cv.line(x + 38 * s, y + 10 * s, x + 18 * s, y + 36 * s, INK, 1)
    # hull
    cv.triangle(x + 6 * s, y + 40 * s, x + 74 * s, y + 40 * s,
                x + 62 * s, y + 54 * s, NAVY)
    cv.fill_rect(x + 6 * s, y + 40 * s, 68 * s, 4 * s, NAVY)
    # waves
    for wx in (8, 30, 52):
        cv.line(x + wx * s, y + 62 * s, x + (wx + 10) * s, y + 62 * s, BLUE, 2)
        cv.line(x + (wx + 4) * s, y + 66 * s, x + (wx + 14) * s, y + 66 * s,
                BLUE, 2)


def icon_barrel(cv, x, y, s):
    """Oil barrel with a drop."""
    cv.fill_rect(x + 18 * s, y + 10 * s, 44 * s, 54 * s, INK)
    cv.fill_rect(x + 22 * s, y + 14 * s, 36 * s, 46 * s, (58, 58, 58))
    cv.fill_rect(x + 18 * s, y + 22 * s, 44 * s, 4 * s, GOLD)
    cv.fill_rect(x + 18 * s, y + 48 * s, 44 * s, 4 * s, GOLD)
    # oil drop
    cv.circle(x + 40 * s, y + 36 * s, 7 * s, GOLD)
    cv.triangle(x + 33 * s, y + 36 * s, x + 47 * s, y + 36 * s,
                x + 40 * s, y + 22 * s, GOLD)


# -------------------------------------------------------------- PNG encode --
def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        start = y * stride
        raw += cv.buf[start:start + stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    Path(path).write_bytes(png)
    return len(png)


# ------------------------------------------------------------------- page ---
def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead ----
    cv.fill_rect(0, 0, W, 112, NAVY)
    cv.draw_text_centered(W // 2, 14, "THE WORLD IN ONE PAGE", 4, WHITE, bold=True)
    cv.hline(60, 62, W - 120, GOLD, 2)
    cv.draw_text_centered(W // 2, 74, "FRIDAY 27 NOVEMBER 2026", 2, (255, 214, 130),
                          bold=True)
    cv.draw_text_centered(W // 2, 96, "ONE DAY  -  ONE PAGE  -  THE WORLD'S NEWS",
                          1, (200, 205, 220))

    # ---- lead story: New Zealand ----
    y = 128
    cv.draw_text(28, y, "NEW ZEALAND  -  ELECTION", 1, RED, bold=True)
    y += 22
    cv.draw_text(28, y, "NEW ZEALAND'S VOTE ENDS IN", 3, INK, bold=True)
    y += 26
    cv.draw_text(28, y, "A HUNG PARLIAMENT", 3, INK, bold=True)
    y += 40
    body = (
        "The final count of the 7 November election left the ruling "
        "coalition with 65 of 130 seats - one short of a majority. "
        "Prime Minister Christopher Luxon must now win the support of "
        "the centrist Opportunity Party, which won seven seats."
    )
    y = cv.draw_block(28, y, body, 600, 2, INK, line_gap=6)
    y += 6
    cv.draw_text(28, y, "National 40  -  Labour 36  -  Greens 17  -  ACT 13",
                 1, GREY)
    y += 16
    cv.draw_text(28, y, "NZ First 12  -  Opportunity 7  -  Te Pati Maori 5",
                 1, GREY)
    # lead illustration + stat box (right side)
    cv.fill_rect(668, 128, 328, 240, LIGHT)
    cv.rect(668, 128, 328, 240, INK, 2)
    icon_ballot(cv, 700, 140, 2)
    cv.draw_text_centered(832, 300, "65 OF 130 SEATS", 2, RED, bold=True)
    cv.draw_text_centered(832, 326, "ONE SHORT OF A MAJORITY", 1, INK)
    cv.draw_text_centered(832, 348, "FINAL COUNT, 2 PM FRIDAY", 1, GREY)

    # ---- divider ----
    cv.hline(28, 392, W - 56, INK, 3)

    # ---- row of three ----
    cols = [
        (28, "UNITED KINGDOM", "BRITAIN'S BENEFITS",
         "SYSTEM GOES OFFLINE",
         "The Department for Work and Pensions took online services "
         "offline after a cyber incident. Pension and benefit payments "
         "will still be paid as normal.",
         icon_laptop, BLUE),
        (360, "JAPAN", "TOKYO PRICES JUMP",
         "2.9% IN A YEAR",
         "Core inflation in Tokyo hit a 16-month high of 2.9% in "
         "November, bolstering the case for a Bank of Japan rate rise "
         "in December.",
         icon_chart, RED),
        (692, "THE HAGUE", "DUTERTE TO FACE JUDGES",
         "ON MONDAY",
         "Former Philippine president Rodrigo Duterte goes on trial at "
         "the International Criminal Court over alleged crimes against "
         "humanity in his drug war.",
         icon_scales, TEAL),
    ]
    for x, kicker, h1, h2, text, icon, accent in cols:
        cv.draw_text(x, 408, kicker, 1, accent, bold=True)
        cv.draw_text(x, 428, h1, 2, INK, bold=True)
        cv.draw_text(x, 450, h2, 2, INK, bold=True)
        icon(cv, x + 96, 478, 1)
        cv.draw_block(x, 556, text, 300, 1, INK, line_gap=5)

    cv.hline(28, 668, W - 56, INK, 2)

    # ---- row of two ----
    pairs = [
        (28, "KOREA", ["SIX SAIL HOME, ONE STAYS"],
         "South Korea repatriated six North Korean fishermen rescued "
         "from a drifting boat on 3 November. A seventh crew member "
         "chose to remain in the South.",
         icon_boat, TEAL),
        (528, "ENERGY", ["OPEC+ SET TO HOLD OIL", "OUTPUT STEADY"],
         "Producers are expected to keep first-quarter 2027 targets "
         "unchanged at Sunday's meeting, with the war in Iran and "
         "disputed capacity figures clouding talks.",
         icon_barrel, GOLD),
    ]
    for x, kicker, head_lines, text, icon, accent in pairs:
        cv.draw_text(x, 684, kicker, 1, accent, bold=True)
        hy = 704
        for hl in head_lines:
            cv.draw_text(x, hy, hl, 2, INK, bold=True)
            hy += 22
        icon(cv, x + 360, 700, 1)
        cv.draw_block(x, hy + 8, text, 340, 1, INK, line_gap=5)

    cv.hline(28, 830, W - 56, INK, 2)

    # ---- ticker ----
    cv.fill_rect(0, 846, W, 64, DARKBAND)
    cv.draw_text(28, 862, "LATEST  -  FRIDAY 27 NOVEMBER 2026", 1, (255, 214, 130),
                 bold=True)
    ticker = (
        "NZ hung parliament  -  UK benefits offline after cyber incident  -  "
        "Tokyo CPI up 2.9%  -  Duterte trial opens Monday  -  "
        "Six fishermen sail home  -  OPEC+ holds oil output"
    )
    cv.draw_block(28, 884, ticker, W - 56, 1, WHITE, line_gap=4)

    # ---- footer ----
    cv.draw_text_centered(W // 2, 932, "THE WORLD IN ONE PAGE", 1, INK, bold=True)
    cv.draw_text_centered(
        W // 2, 952,
        "Sources: Reuters  -  GOV.UK  -  Nikkei Asia  -  The Japan Times",
        1, GREY)
    cv.draw_text_centered(
        W // 2, 972,
        "All events happened or were first reported on 27 November 2026.",
        1, GREY)
    cv.draw_text_centered(W // 2, 994, "FRIDAY 27 NOVEMBER 2026", 1, RED, bold=True)

    return cv


def main():
    here = Path(__file__).resolve().parent
    cv = build()
    size = write_png(here / "entry.png", cv)
    print(f"wrote entry.png: {size} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
