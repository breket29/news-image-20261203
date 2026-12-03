#!/usr/bin/env python3
"""The World in One Day - 3 December 2026.

A dense one-image front page summing up Thursday 3 December 2026:
46 stories verified against live sources, 9 regions, 8 vector scenes.
Pure Python 3.13 standard library only. Renders deterministically
(no clock, no randomness, no network) to entry.png, 1024x1024.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 232)
INK = (20, 20, 20)
RED = (179, 32, 44)
BLUE = (29, 78, 137)
GREEN = (46, 107, 52)
GREY = (110, 108, 100)
LIGHT = (232, 227, 214)
GOLD = (138, 90, 0)
PURPLE = (107, 45, 143)
TEAL = (15, 118, 110)
RUST = (154, 52, 18)
CYAN = (14, 116, 144)
LIME = (77, 124, 15)
WHITE = (255, 255, 255)
CHART_RED = (200, 30, 40)
CHART_GREEN = (30, 130, 60)

# 5x7 bitmap font: each glyph is 7 rows of 5 bits (bit 4 = leftmost pixel).
FONT = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ';': (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    '-': (0, 0, 0, 0x1F, 0, 0, 0),
    '/': (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '%': (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '+': (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    '=': (0, 0, 0x1F, 0, 0x1F, 0, 0),
    '#': (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    '@': (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    '_': (0, 0, 0, 0, 0, 0, 0x1F),
    '[': (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    ']': (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    '*': (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
    '<': (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    '>': (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    '|': (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    '~': (0, 0, 0x0E, 0x15, 0x0E, 0, 0),
    '·': (0, 0, 0, 0x0C, 0x0C, 0, 0),
    '•': (0, 0x0E, 0x1F, 0x1F, 0x1F, 0x0E, 0),
    '—': (0, 0, 0, 0x1F, 0, 0, 0),
    '–': (0, 0, 0, 0x1F, 0, 0, 0),
    '’': (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '“': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    '”': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    '¥': (0x11, 0x11, 0x0A, 0x1F, 0x04, 0x04, 0x04),
    '£': (0x07, 0x08, 0x10, 0x1E, 0x10, 0x11, 0x0E),
    '€': (0x0E, 0x11, 0x1E, 0x10, 0x1E, 0x11, 0x0E),
}


def text_width(s, scale):
    """Pixel width of s at the given scale (5 px glyph + 1 px gap)."""
    return len(s) * 6 * scale - scale


def wrap_text(s, max_chars):
    """Greedy word wrap to lines of at most max_chars characters."""
    words = s.split()
    lines, cur = [], ""
    for w in words:
        nxt = w if not cur else cur + " " + w
        if len(nxt) <= max_chars:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    """An RGB canvas backed by one bytearray; slice writes keep it fast."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def _clip(self, x0, y0, x1, y1):
        x0 = max(0, min(self.w, x0))
        y0 = max(0, min(self.h, y0))
        x1 = max(0, min(self.w, x1))
        y1 = max(0, min(self.h, y1))
        return x0, y0, x1, y1

    def rect(self, x, y, w, h, color):
        x0, y0, x1, y1 = self._clip(x, y, x + w, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            off = (yy * self.w + x0) * 3
            self.buf[off:off + len(row)] = row

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, color)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color, fill=True):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else -1
            if dx < 0:
                continue
            if fill:
                self.rect(cx - dx, yy, 2 * dx + 1, 1, color)
            else:
                self.rect(cx - dx, yy, 1, 1, color)
                self.rect(cx + dx, yy, 1, 1, color)

    def ring(self, cx, cy, r, color, t=2):
        for k in range(t):
            self.circle(cx, cy, r - k, color, fill=False)

    def poly(self, pts, color):
        """Scanline-filled polygon."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(x0 + (yy - y0) * (x1 - x0) // (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(xs[i], yy, xs[i + 1] - xs[i] + 1, 1, color)

    def text(self, x, y, s, color, scale=1):
        """Draw upper-cased text; unknown glyphs become spaces."""
        cx = x
        for ch in s.upper():
            g = FONT.get(ch)
            if g is None:
                cx += 6 * scale
                continue
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale

    def text_center(self, cx, y, s, color, scale=1):
        self.text(cx - text_width(s, scale) // 2, y, s, color, scale)


def png_bytes(c):
    """Encode the canvas as a deterministic PNG (no ancillary chunks)."""
    raw = bytearray()
    stride = c.w * 3
    for yy in range(c.h):
        raw.append(0)
        raw += c.buf[yy * stride:(yy + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- scenes

def scene_globe(c, x, y, r, sea=BLUE, land=GREEN):
    """A globe: circle, meridians, and three land blobs."""
    c.circle(x, y, r, sea)
    c.ring(x, y, r, INK, 2)
    for k in range(-2, 3):
        rx = max(3, r - abs(k) * r // 3)
        c.circle(x + k * r // 3, y, 2, INK, fill=False)
        c.circle(x, y, rx, INK, fill=False)
    c.poly([(x - r + 4, y - r // 3), (x - r // 2, y - r // 2),
            (x - r // 4, y - r // 6), (x - r + 2, y + r // 4)], land)
    c.poly([(x + r // 4, y - r // 2), (x + r - 6, y - r // 3),
            (x + r // 2, y + r // 6), (x + r // 5, y + r // 3)], land)
    c.poly([(x - r // 3, y + r // 3), (x + r // 4, y + r // 2),
            (x + r // 6, y + r - 4), (x - r // 2, y + r - 6)], land)


def scene_chart(c, x, y, w, h):
    """BTC line chart falling to $56,421, with grid and axes."""
    c.rect(x, y, w, h, WHITE)
    c.rect(x, y, w, h, INK)  # border via outline below
    c.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    for i in range(1, 4):
        gy = y + h * i // 4
        for gx in range(x + 4, x + w - 4, 8):
            c.rect(gx, gy, 4, 1, LIGHT)
    pts = [(0.00, 0.18), (0.10, 0.22), (0.18, 0.15), (0.28, 0.30),
           (0.38, 0.26), (0.46, 0.42), (0.54, 0.38), (0.62, 0.55),
           (0.70, 0.52), (0.78, 0.72), (0.86, 0.68), (0.94, 0.86),
           (1.00, 0.92)]
    px = [x + 8 + p[0] * (w - 20) for p in pts]
    py = [y + 10 + p[1] * (h - 34) for p in pts]
    for i in range(len(px) - 1):
        c.line(int(px[i]), int(py[i]), int(px[i + 1]), int(py[i + 1]),
               CHART_RED, 3)
    for i in range(len(px)):
        c.circle(int(px[i]), int(py[i]), 3, CHART_RED)
    c.circle(int(px[-1]), int(py[-1]), 5, RED)
    c.text(x + 10, y + 6, "$60,000", GREY, 1)
    c.text(x + w - 62, y + h - 18, "$56,421", RED, 1)


def scene_blast(c, x, y, s):
    """Explosion starburst over a skyline (Ukraine strikes)."""
    cx, cy = x + s // 2, y + s // 3
    for k in range(12):
        ang = k * 30
        import math
        r1 = s // 5
        r2 = s // 2 if k % 2 == 0 else s // 3
        x1 = cx + int(r1 * math.cos(math.radians(ang)))
        y1 = cy + int(r1 * math.sin(math.radians(ang)))
        x2 = cx + int(r2 * math.cos(math.radians(ang)))
        y2 = cy + int(r2 * math.sin(math.radians(ang)))
        c.line(x1, y1, x2, y2, GOLD, 3)
    c.circle(cx, cy, s // 6, RED)
    c.circle(cx, cy, s // 10, GOLD)
    base = y + s - 14
    for i, bw in enumerate((14, 20, 12, 24, 16)):
        bx = x + 4 + i * (s - 8) // 5
        bh = 10 + (i % 3) * 8 + 14
        c.rect(bx, base - 10 - (i % 3) * 8, bw, bh, (40, 40, 48))
        c.rect(bx + 3, base - 6 - (i % 3) * 8, 3, 3, GOLD)
        c.rect(bx + bw - 6, base - 2 - (i % 3) * 8, 3, 3, GOLD)


def scene_chip(c, x, y, s):
    """A microchip (Nvidia)."""
    pad = s // 8
    c.rect(x + pad, y + pad, s - 2 * pad, s - 2 * pad, BLUE)
    c.rect(x + pad, y + pad, s - 2 * pad, s - 2 * pad, INK)
    c.rect(x + pad + 1, y + pad + 1, s - 2 * pad - 2, s - 2 * pad - 2, BLUE)
    inner = s // 3
    c.rect(x + s // 2 - inner // 2, y + s // 2 - inner // 2,
           inner, inner, GOLD)
    for i in range(4):
        off = pad + 6 + i * (s - 2 * pad - 12) // 3
        c.rect(x + off, y, 4, pad, INK)
        c.rect(x + off, y + s - pad, 4, pad, INK)
        c.rect(x, y + off, pad, 4, INK)
        c.rect(x + s - pad, y + off, pad, 4, INK)
    c.text(x + s // 2 - 14, y + s // 2 + inner // 2 + 4, "NVDA", WHITE, 1)


def scene_satellite(c, x, y, s):
    """A satellite on an orbit ring (China space-weapon test)."""
    cx, cy = x + s // 2, y + s // 2
    c.circle(cx, cy, s // 2 - 4, INK, fill=False)
    c.circle(cx, cy, s // 2 - 6, INK, fill=False)
    c.circle(cx - s // 4, cy - s // 5, 3, GOLD)
    c.circle(cx + s // 3, cy + s // 4, 3, WHITE)
    bx, by = cx - 8, cy - 6
    c.rect(bx, by, 16, 12, BLUE)
    c.rect(bx - 18, by + 2, 16, 8, GOLD)
    c.rect(bx + 18, by + 2, 16, 8, GOLD)
    c.line(bx - 18, by + 6, bx, by + 6, INK, 1)
    c.line(bx + 16, by + 6, bx + 34, by + 6, INK, 1)


def scene_pump(c, x, y, s):
    """A petrol pump (UK prices down 16p)."""
    c.rect(x + s // 4, y + s // 6, s // 2, s * 2 // 3, RED)
    c.rect(x + s // 4, y + s // 6, s // 2, s * 2 // 3, INK)
    c.rect(x + s // 4 + 2, y + s // 6 + 2, s // 2 - 4, s * 2 // 3 - 4, RED)
    c.rect(x + s // 4 + 6, y + s // 6 + 6, s // 2 - 12, s // 5, WHITE)
    c.text(x + s // 4 + 8, y + s // 6 + 8, "-16P", INK, 1)
    c.rect(x + s * 3 // 4, y + s // 3, 5, s // 3, INK)
    c.line(x + s * 3 // 4 + 2, y + s // 3, x + s * 7 // 8,
           y + s * 2 // 3, INK, 2)


def scene_trophy(c, x, y, s):
    """A trophy cup (Hakimi, African Player of the Year)."""
    cx = x + s // 2
    top = y + s // 6
    c.poly([(cx - s // 4, top), (cx + s // 4, top),
            (cx + s // 5, top + s // 3), (cx - s // 5, top + s // 3)], GOLD)
    c.rect(cx - 3, top + s // 3, 6, s // 6, GOLD)
    c.rect(cx - s // 6, top + s // 3 + s // 6, s // 3, 5, GOLD)
    c.line(cx - s // 4, top + 4, cx - s // 3, top + s // 5, GOLD, 3)
    c.line(cx + s // 4, top + 4, cx + s // 3, top + s // 5, GOLD, 3)
    c.circle(cx, top + s // 6, 3, RED)


def scene_ballot(c, x, y, s):
    """A ballot box with a tick (Taiwan local elections)."""
    bx, by = x + s // 6, y + s // 3
    bw, bh = s * 2 // 3, s // 2
    c.rect(bx, by, bw, bh, WHITE)
    c.rect(bx, by, bw, bh, INK)
    c.rect(bx + 2, by + 2, bw - 4, bh - 4, WHITE)
    c.rect(bx + bw // 2 - 2, by - 8, 4, 8, INK)
    c.line(bx + 6, by + bh // 2, bx + bw // 3, by + bh - 8, GREEN, 4)
    c.line(bx + bw // 3, by + bh - 8, bx + bw - 8, by + 8, GREEN, 4)
    c.text(x + s // 2 - 18, y + s // 8, "VOTE", INK, 1)


# ---------------------------------------------------------------- stories
# Every headline below was verified against a live source on 3 Dec 2026
# (CoinDesk, crypto.news, TradingView, BBC, Al Jazeera, FT, PANA, and
# daily briefs). Regions: 9. Total stories: 45 (1 lead + 6 scene
# captions + 38 in the grid).

LEAD_HEADLINE = ("BITCOIN CRASHES", "BELOW $57,000")
LEAD_DECK = ("US AGENCIES WARN AI WEAKENS ENCRYPTION - $20BN WIPED OUT; "
             "$94M LONGS LIQUIDATED IN AN HOUR")
LEAD_TICKER = "FED 50BP ODDS 9.7% - 10-YEAR YIELD ABOVE 5% - DEATH CROSS LOOMS"

SCENES = [
    ("UKRAINE", "RUSSIAN STRIKES KILL 25 IN KYIV", "blast"),
    ("NVIDIA", "HUANG FACES SENATE ON CHIPS", "chip"),
    ("SPACE", "PENTAGON: CHINA TESTED SPACE WEAPON", "satellite"),
    ("PETROL", "UK PRICES DOWN 16P, RECORD DROP", "pump"),
    ("FOOTBALL", "HAKIMI WINS AFRICAN AWARD AGAIN", "trophy"),
    ("TAIWAN", "KMT, TPP AND DPP ALL CLAIM GAINS", "ballot"),
]

# (region label, region colour, [headlines])
GRID = [
    ("NORTH AMERICA", BLUE, [
        "CRYPTO LOSES $20BN; $94M LONGS LIQUIDATED",
        "FED 50BP HIKE ODDS NEAR 10%; YIELD TOPS 5%",
        "SPOT BTC ETFS TAKE IN $190M, ENDING OUTFLOWS",
        "TRUMP MEDIA HANDS OVER BTC STOCKPILE FOR $450M LOAN",
        "NVIDIA LAWYER CONTRADICTED HUANG, MPS SAY",
        "SENATORS PROBE NVIDIA ACCOUNTING ON CHIP SALES",
        "OPENAI, SPACEX DEAL SAVES CURSOR",
        "AI TOOLS USED TO STEAL 740,000 CARD RECORDS",
    ]),
    ("EUROPE", GREEN, [
        "UK NET MIGRATION FALLS TO 77,000",
        "SCOTLAND BUDGET FACES FINANCIAL 'BLACK HOLE'",
        "OXFORD NAMES 'SLOPAGANDA' WORD OF THE YEAR 2026",
        "GEORGIA FREES FOUR JAILED OVER 2024 PROTESTS",
        "SERBIAN PARLIAMENT SHARES OUT COMMITTEE POSTS",
        "BELGIUM DEBATES SHIFTING TAX FROM LABOUR TO CAPITAL",
    ]),
    ("UKRAINE & RUSSIA", RED, [
        "ZELENSKY: STRIKES 'DELIBERATE, BRAZEN AND VILE TERROR'",
        "RUSSIA CHALLENGE TO OUTLAST TALKS STALL, EXPERTS WARN",
        "RUSSIAN EXPERTS 'HELPING IRAN BUILD ICBM TECHNOLOGY'",
    ]),
    ("MIDDLE EAST", GOLD, [
        "HOUTHI MISSILE DEBRIS HITS RIYADH TOWER; FOUR HURT",
        "TRUMP FINDS SYRIA ELIGIBLE FOR US MILITARY AID",
        "ISRAEL COALITION DEAL BRINGS IN EISENKOT",
        "COALITION CONDEMNS SURGING DRONE STRIKES IN SUDAN",
    ]),
    ("EAST & SE ASIA", PURPLE, [
        "KIM JONG UN VISITS TIANJIN, MEETS XI JINPING",
        "YEN BREAKS 160 PER DOLLAR; TOKYO, US PLAN TALKS",
        "SOUTH KOREA EX-FIRST LADY'S 5-YEAR TERM UPHELD",
        "VIETNAM MAKES ENGLISH COMPULSORY FROM GRADE 1",
    ]),
    ("SOUTH ASIA", TEAL, [
        "INDIA PASSES DELIMITATION, WOMEN'S QUOTA BILLS",
        "INDIA-NZ TEST ENDS 0-0 IN RAIN",
        "EX-PM HASINA SAYS SHE WILL RETURN ON 16 DECEMBER",
        "1M AFGHAN CHILDREN FACE DEADLY MALNUTRITION",
    ]),
    ("AFRICA", RUST, [
        "COP31 ENDS WITHOUT CLIMATE PACT",
        "FAMINE WARNINGS FLASHING RED IN HORN OF AFRICA",
        "100+ FEARED DEAD OFF MAURITANIA",
        "HUNDREDS OF THOUSANDS STILL DISPLACED IN MOZAMBIQUE",
        "GHANA INFLATION EASES TO 5.4% IN NOVEMBER",
        "NAMIBIA BEATS TRACHOMA AS PUBLIC THREAT",
    ]),
    ("OCEANIA", CYAN, [
        "AUSTRALIA CAPS RED MEAT, EGGS IN NEW DIET RULES",
        "MELBOURNE EXTRADITES PAIR IN DEZI FREEMAN CASE",
    ]),
    ("LATIN AMERICA", LIME, [
        "MEXICO SOCIAL PROGRESS INDEX HITS RECORD HIGH",
    ]),
]

COLUMNS = [
    [GRID[0], GRID[1]],
    [GRID[2], GRID[3], GRID[4]],
    [GRID[5], GRID[6], GRID[7], GRID[8]],
]


# ---------------------------------------------------------------- layout

def draw_masthead(c):
    c.rect(0, 0, W, 6, INK)
    c.rect(0, 6, W, 2, RED)
    scene_globe(c, 54, 52, 34)
    c.text(104, 18, "THE WORLD IN ONE DAY", INK, 4)
    c.text(104, 56, "THURSDAY, 3 DECEMBER 2026", RED, 2)
    c.text(104, 74, "THE DAY'S NEWS FROM EVERY REGION, IN ONE IMAGE", GREY, 1)
    stats = "45 STORIES - 9 REGIONS - 8 SCENES"
    c.text(W - 16 - text_width(stats, 2), 22, stats, INK, 2)
    c.text(W - 16 - text_width("PRICE: ONE DAY OF NEWS", 1), 52,
           "PRICE: ONE DAY OF NEWS", GREY, 1)
    c.hline(0, 94, W, INK, 2)


def draw_lead(c):
    y = 106
    c.text(16, y, "MARKETS - LEAD STORY", RED, 2)
    hy = y + 24
    for i, line in enumerate(LEAD_HEADLINE):
        c.text(16, hy + i * 32, line, INK, 4)
    dy = hy + 2 * 32 + 8
    for i, line in enumerate(wrap_text(LEAD_DECK, 46)):
        c.text(16, dy + i * 16, line, INK, 2)
    ty = dy + 2 * 16 + 8
    c.text(16, ty, LEAD_TICKER, GREY, 1)
    c.hline(16, ty + 12, 584, INK, 1)
    c.text(16, ty + 18, "BITCOIN -5.5% IN 24H - ETH -5.1% - XRP, SOL, DOGE DOWN 4%+",
           RED, 1)
    scene_chart(c, 616, y, 392, 190)
    c.text(616, y + 196, "BTC/USD - ASIAN TRADING, THURSDAY", GREY, 1)


def draw_scenes(c):
    y = 312
    c.hline(16, y - 6, 992, INK, 1)
    pw, gap = 158, 9
    x = 16
    fns = {"blast": scene_blast, "chip": scene_chip,
           "satellite": scene_satellite, "pump": scene_pump,
           "trophy": scene_trophy, "ballot": scene_ballot}
    for title, caption, kind in SCENES:
        c.rect(x, y, pw, 116, WHITE)
        c.rect(x, y, pw, 116, INK)
        c.rect(x + 1, y + 1, pw - 2, 114, WHITE)
        fns[kind](c, x + pw // 2 - 28, y + 4, 56)
        c.text(x + 6, y + 64, title, RED, 1)
        cy = y + 76
        for i, line in enumerate(wrap_text(caption, 13)):
            c.text(x + 6, cy + i * 12, line, INK, 1)
        x += pw + gap


def draw_grid(c):
    y0 = 444
    c.hline(16, y0 - 6, 992, INK, 2)
    col_w = 324
    for ci, groups in enumerate(COLUMNS):
        x = 16 + ci * (col_w + 8)
        y = y0
        for label, color, stories in groups:
            c.rect(x, y, col_w, 18, color)
            c.text(x + 6, y + 2, label, WHITE, 2)
            y += 22
            for s in stories:
                c.text(x + 2, y, "-", RED, 2)
                for i, line in enumerate(wrap_text(s, 25)):
                    c.text(x + 14, y + i * 15, line, INK, 2)
                y += 14 * max(1, len(wrap_text(s, 25))) + 2
            y += 4
        if ci < 2:
            c.vline(x + col_w + 4, y0, 528, GREY, 1)


def draw_footer(c):
    c.hline(16, 984, 992, INK, 2)
    c.text(16, 994, "ALL 45 STORIES VERIFIED AGAINST LIVE SOURCES, 3 DECEMBER 2026",
           INK, 1)
    c.text(W - 16 - text_width("THE WORLD IN ONE DAY - MAKE.FUN", 1), 994,
           "THE WORLD IN ONE DAY - MAKE.FUN", GREY, 1)


def render():
    c = Canvas(W, H, PAPER)
    draw_masthead(c)
    draw_lead(c)
    draw_scenes(c)
    draw_grid(c)
    draw_footer(c)
    return png_bytes(c)


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    data = render()
    with open(os.path.join(out, "entry.png"), "wb") as f:
        f.write(data)
    with open(os.path.join(out, "poster.png"), "wb") as f:
        f.write(data)
    print("wrote entry.png + poster.png: %d bytes, 1024x1024" % len(data))


if __name__ == "__main__":
    main()
