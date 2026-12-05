#!/usr/bin/env python3
"""Draw the front page of THE WORLD TODAY for Saturday 5 December 2026.

Pure standard library. The program paints a 1024x1024 newspaper front
page with a small bitmap font defined below, then writes it as a PNG.
It reads nothing from the network and no files except its own code, and
it always writes the same bytes: no clock, no randomness, no dict-order
dependence in the drawing.
"""

import binascii
import hashlib
import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024
PAPER = (251, 247, 236)
INK = (20, 20, 20)
RED = (176, 30, 36)
BLUE = (31, 78, 121)
GREY = (120, 116, 104)

# A 5x7 bitmap font, one row string per line, '1' is ink. Only the
# characters the front page needs: capitals, digits and punctuation.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}


def text_width(text, scale):
    """Width in pixels of text drawn at the given scale."""
    if not text:
        return 0
    return len(text) * 6 * scale - scale


class Page:
    """A flat RGB canvas with simple vector drawing helpers."""

    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.buf = bytearray(width * height * 3)
        self.fill(0, 0, width, height, colour)

    def _off(self, x, y):
        return (y * self.width + x) * 3

    def px(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            o = self._off(x, y)
            self.buf[o:o + 3] = bytes(colour)

    def fill(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            o = self._off(x0, yy)
            self.buf[o:o + len(row)] = row

    def hline(self, x, y, w, colour, thick=1):
        self.fill(x, y, w, thick, colour)

    def vline(self, x, y, h, colour, thick=1):
        self.fill(x, y, thick, h, colour)

    def box(self, x, y, w, h, colour, thick=2):
        self.hline(x, y, w, colour, thick)
        self.hline(x, y + h - thick, w, colour, thick)
        self.vline(x, y, h, colour, thick)
        self.vline(x + w - thick, y, h, colour, thick)

    def disc(self, cx, cy, r, colour):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            self.fill(cx - half, cy + dy, half * 2 + 1, 1, colour)

    def ring(self, cx, cy, r, colour, thick=3):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            inner = int(max(0, (r - thick) * (r - thick) - dy * dy) ** 0.5) \
                if abs(dy) < r - thick else 0
            if half > inner:
                self.fill(cx - half, cy + dy, half - inner, 1, colour)
                self.fill(cx + inner + 1, cy + dy, half - inner, 1, colour)

    def draw_char(self, ch, x, y, scale, colour):
        glyph = FONT.get(ch, FONT["?"])
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    self.fill(x + col_i * scale, y + row_i * scale,
                              scale, scale, colour)

    def text(self, text, x, y, scale, colour=INK):
        text = text.upper()
        cx = x
        for ch in text:
            self.draw_char(ch, cx, y, scale, colour)
            cx += 6 * scale
        return cx

    def text_centre(self, text, cx, y, scale, colour=INK):
        w = text_width(text, scale)
        return self.text(text, cx - w // 2, y, scale, colour)

    def wrap(self, text, x, y, max_w, scale, colour=INK, gap=6):
        """Draw word-wrapped lines; returns the y just below the last line."""
        words = text.upper().split(" ")
        line = ""
        for word in words:
            trial = (line + " " + word).strip()
            if text_width(trial, scale) <= max_w or not line:
                line = trial
            else:
                self.text(line, x, y, scale, colour)
                y += 7 * scale + gap
                line = word
        if line:
            self.text(line, x, y, scale, colour)
            y += 7 * scale + gap
        return y


def png_bytes(page):
    """Encode the canvas as a deterministic PNG (filter 0, zlib level 9)."""
    raw = bytearray()
    stride = page.width * 3
    for y in range(page.height):
        raw.append(0)
        raw += page.buf[y * stride:(y + 1) * stride]
    data = zlib.compress(bytes(raw), 9)

    def chunk(kind, payload):
        out = struct.pack(">I", len(payload)) + kind + payload
        out += struct.pack(">I", binascii.crc32(kind + payload) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", page.width, page.height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", data) + chunk(b"IEND", b""))


def draw_masthead(p):
    p.text_centre("THE WORLD TODAY", WIDTH // 2, 34, 10, INK)
    p.hline(28, 118, WIDTH - 56, RED, 5)
    p.text_centre("SATURDAY 5 DECEMBER 2026", WIDTH // 2, 130, 4, RED)
    p.hline(28, 162, WIDTH - 56, INK, 2)


def draw_lead(p, x, y, w, h):
    p.box(x, y, w, h, INK, 3)
    p.text("LEAD  -  AFRICA", x + 18, y + 16, 2, RED)
    p.text("GAMBIA VOTES", x + 18, y + 44, 9, INK)
    p.text("BARROW SEEKS A THIRD TERM", x + 18, y + 122, 3, BLUE)
    body_x = x + 18
    body_w = 600
    yy = p.wrap("1.15 MILLION VOTERS GO TO THE POLLS TODAY IN "
                "THE GAMBIA'S PRESIDENTIAL ELECTION.",
                body_x, y + 156, body_w, 2, INK)
    p.wrap("SEVEN CANDIDATES CONTEST THE PRESIDENCY. "
           "POLLS 8AM-5PM GMT AT 1,773 STATIONS.",
           body_x, yy + 4, body_w, 2, INK)
    # Ballot drum drawing on the right of the lead story: a small
    # marble drops into a red drum with a black rim.
    dx = x + w - 280
    dy = y + 44
    p.disc(dx + 75, dy + 12, 12, BLUE)
    p.fill(dx + 73, dy + 26, 4, 16, BLUE)
    p.fill(dx, dy + 44, 150, 92, RED)
    p.fill(dx, dy + 44, 150, 12, INK)
    p.text_centre("MARBLE", dx + 75, dy + 76, 3, PAPER)
    p.text_centre("BALLOT", dx + 75, dy + 100, 3, PAPER)
    p.text_centre("ONE VOTER, ONE MARBLE", dx + 75, dy + 152, 2, INK)


def draw_fort_hood(p, x, y, w, h):
    p.box(x, y, w, h, INK, 2)
    p.text("UNITED STATES", x + 16, y + 12, 2, RED)
    p.text("FIRING SQUAD", x + 16, y + 36, 4, INK)
    p.text("EXECUTION TODAY", x + 16, y + 68, 4, INK)
    body_w = w - 32 - 104
    yy = p.wrap("SUPREME COURT CLEARS THE WAY.",
                x + 16, y + 108, body_w, 2, INK)
    yy = p.wrap("EXECUTION OF NIDAL HASAN AT FORT HOOD, "
                "SET FOR 1PM CT.",
                x + 16, yy + 2, body_w, 2, INK)
    p.wrap("FIRST US MILITARY EXECUTION SINCE 1961.",
           x + 16, yy + 2, body_w, 2, INK)
    # Small courthouse in the reserved corner, clear of the text.
    cx = x + w - 96
    cy = y + h - 22
    p.fill(cx, cy, 76, 6, INK)
    for i in range(3):
        p.fill(cx + 6 + i * 26, cy - 34, 8, 34, INK)
    p.fill(cx - 6, cy - 42, 88, 6, INK)
    p.fill(cx + 34, cy - 54, 8, 12, INK)


def draw_bitcoin(p, x, y, w, h):
    p.box(x, y, w, h, INK, 2)
    p.text("MARKETS", x + 16, y + 12, 2, RED)
    p.text("BITCOIN BELOW", x + 16, y + 36, 4, INK)
    p.text("$50,000", x + 16, y + 68, 4, RED)
    body_w = w - 32 - 104
    yy = p.wrap("FIRST TIME UNDER $50,000 IN OVER TWO YEARS.",
                x + 16, y + 108, body_w, 2, INK)
    p.wrap("WORST WEEK SINCE 2022 AS AI AND ENCRYPTION "
           "FEARS HIT CRYPTO.",
           x + 16, yy + 2, body_w, 2, INK)
    # Coin with a B, in the reserved corner, clear of the text.
    cx = x + w - 88
    cy = y + h - 56
    p.disc(cx, cy, 26, BLUE)
    p.ring(cx, cy, 26, INK, 3)
    p.text_centre("B", cx, cy - 18, 5, PAPER)


def draw_rbi(p, x, y, w, h):
    p.box(x, y, w, h, INK, 2)
    p.text("INDIA  -  ECONOMY", x + 14, y + 10, 2, RED)
    p.text("RBI LIFTS", x + 14, y + 34, 4, INK)
    p.text("RATE TO 6%", x + 14, y + 66, 4, INK)
    yy = p.wrap("REPO RATE UP HALF A POINT FROM 5.50%.",
                x + 14, y + 102, w - 28, 2, INK)
    p.wrap("INFLATION ABOVE 6% IN OCTOBER.",
           x + 14, yy + 2, w - 28, 2, INK)


def draw_chess(p, x, y, w, h):
    p.box(x, y, w, h, INK, 2)
    p.text("CHESS  -  GENEVA", x + 14, y + 10, 2, RED)
    p.text("REST DAY", x + 14, y + 34, 4, INK)
    p.text("IN GENEVA", x + 14, y + 66, 4, INK)
    yy = p.wrap("GAME 9 ENDS IN A DRAW AFTER 41 MOVES.",
                x + 14, y + 102, w - 28, 2, INK)
    yy = p.wrap("SINDAROV LEADS GUKESH 5.5-3.5.",
                x + 14, yy + 2, w - 28, 2, INK)
    p.wrap("GAME 10 ON SUNDAY.",
           x + 14, yy + 2, w - 28, 2, INK)


def draw_bolton(p, x, y, w, h):
    p.box(x, y, w, h, INK, 2)
    p.text("USA  -  JUSTICE", x + 14, y + 10, 2, RED)
    p.text("BOLTON GETS", x + 14, y + 34, 4, INK)
    p.text("SIX MONTHS", x + 14, y + 66, 4, INK)
    yy = p.wrap("EX-TRUMP ADVISER JAILED OVER CLASSIFIED NOTES.",
                x + 14, y + 102, w - 28, 2, INK)
    p.wrap("$2.25M FINE. REPORT TO PRISON BY FEB 8.",
           x + 14, yy + 2, w - 28, 2, INK)


def build_page():
    p = Page(WIDTH, HEIGHT, PAPER)
    draw_masthead(p)
    draw_lead(p, 28, 172, WIDTH - 56, 244)
    draw_fort_hood(p, 28, 428, 474, 252)
    draw_bitcoin(p, 522, 428, 474, 252)
    draw_rbi(p, 28, 692, 312, 228)
    draw_chess(p, 356, 692, 312, 228)
    draw_bolton(p, 684, 692, 312, 228)
    p.hline(28, 934, WIDTH - 56, INK, 2)
    p.text_centre("SIX STORIES REPORTED ON THE MORNING OF "
                  "SATURDAY 5 DECEMBER 2026",
                  WIDTH // 2, 948, 2, INK)
    p.text_centre("ALSO TODAY: WORLD SOIL DAY",
                  WIDTH // 2, 972, 2, GREY)
    return p


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build_page())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print("wrote", path, len(data), "bytes",
          hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
