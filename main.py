#!/usr/bin/env python3
"""Melody in Frame — SYMPHONY Prelude Notes, Melody No 372.

Renders mase's personal eight-note SYMPHONY Prelude melody as one clean,
high-contrast 1024x1024 image at /output/entry.png.

Melody (verified on-chain, PreludeRegistry 0xeA2FC84d8B87cB8CbCd27bda65761625BB7dB678,
Pass #372, tx 0xa7706fa60313c75219472831d425b36d35effb65a8939cd30ce1b6fd3337db19):
    C5 E5 G4 A5 D5 C4 E5 C5
    0.5  1  1  0.5 0.5  1  0.5  1  beats (1 beat = 0.45 s, total 6 beats = 2.7 s)

Pure Python standard library only: no network, no third-party packages, no
clock, no randomness. Two runs write byte-identical PNG files.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
BG_TOP = (13, 21, 38)
BG_BOT = (10, 15, 28)
PANEL = (19, 31, 56)
PANEL_LINE = (201, 162, 39)
PANEL_INNER = (42, 59, 92)
STAFF = (216, 222, 232)
GOLD = (245, 197, 66)
GOLD_DEEP = (201, 143, 27)
WHITE = (242, 245, 249)
MUTE = (147, 163, 184)
DARK = (11, 18, 32)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows of 5 cells, '1' = on. Uppercase, digits, punctuation.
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
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "•": ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
}


def text_width(text, scale, spacing=1):
    """Pixel width of text rendered at the given scale."""
    if not text:
        return 0
    return len(text) * (5 * scale + spacing) - spacing


class Canvas:
    """An RGB framebuffer with small filled-shape helpers."""

    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w - 1, x1)
        y1 = min(self.h - 1, y1)
        for y in range(y0, y1 + 1):
            base = (y * self.w + x0) * 3
            for x in range(x0, x1 + 1):
                self.px[base] = color[0]
                self.px[base + 1] = color[1]
                self.px[base + 2] = color[2]
                base += 3

    def hline(self, x0, x1, y, color, thick=1):
        for t in range(thick):
            self.fill_rect(x0, y + t, x1, y + t, color)

    def vline(self, x, y0, y1, color, thick=1):
        for t in range(thick):
            self.fill_rect(x + t, y0, x + t, y1, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        """Bresenham line with square thickness."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        half = thick // 2
        while True:
            self.fill_rect(x - half, y - half, x + half, y + half, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_circle(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r:
                    self.set(x, y, color)

    def ring(self, cx, cy, r, color, thick=2):
        for y in range(cy - r - 1, cy + r + 2):
            for x in range(cx - r - 1, cx + r + 2):
                d2 = (x - cx) * (x - cx) + (y - cy) * (y - cy)
                if (r - thick) * (r - thick) <= d2 <= r * r:
                    self.set(x, y, color)

    def fill_triangle(self, p0, p1, p2, color):
        """Scanline triangle fill (integer edge functions, deterministic)."""
        xs = [p0[0], p1[0], p2[0]]
        ys = [p0[1], p1[1], p2[1]]
        x0, x1 = min(xs), max(xs)
        y0, y1 = min(ys), max(ys)

        def edge(ax, ay, bx, by, px, py):
            return (px - ax) * (by - ay) - (py - ay) * (bx - ax)

        area = edge(p0[0], p0[1], p1[0], p1[1], p2[0], p2[1])
        if area == 0:
            return
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                w0 = edge(p1[0], p1[1], p2[0], p2[1], x, y)
                w1 = edge(p2[0], p2[1], p0[0], p0[1], x, y)
                w2 = edge(p0[0], p0[1], p1[0], p1[1], x, y)
                if (area > 0 and w0 >= 0 and w1 >= 0 and w2 >= 0) or (
                    area < 0 and w0 <= 0 and w1 <= 0 and w2 <= 0
                ):
                    self.set(x, y, color)

    def fill_rotated_ellipse(self, cx, cy, rx, ry, angle_deg, color):
        """Filled ellipse rotated by angle_deg (clockwise positive)."""
        theta = math.radians(angle_deg)
        cos_t = math.cos(theta)
        sin_t = math.sin(theta)
        ext = int(max(rx, ry)) + 2
        for y in range(cy - ext, cy + ext + 1):
            for x in range(cx - ext, cx + ext + 1):
                dx = x - cx
                dy = y - cy
                xr = dx * cos_t + dy * sin_t
                yr = -dx * sin_t + dy * cos_t
                if (xr * xr) / (rx * rx) + (yr * yr) / (ry * ry) <= 1.0:
                    self.set(x, y, color)

    def text(self, x, y, s, scale, color, spacing=1, align="left"):
        """Draw text with the 5x7 font. (x, y) is the top-left, or the
        centre-top when align == 'center'."""
        if align == "center":
            x -= text_width(s, scale, spacing) // 2
        cx = x
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                cx += 5 * scale + spacing
                continue
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(
                            cx + col * scale,
                            y + row * scale,
                            cx + col * scale + scale - 1,
                            y + row * scale + scale - 1,
                            color,
                        )
            cx += 5 * scale + spacing


def write_png(canvas, path):
    """Encode the canvas as a deterministic RGB PNG (filter 0 rows)."""
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride : (y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ------------------------------------------------------------- melody data
# Diatonic step from the bottom treble line E4 (step 0). One step = 13 px.
#   C4 -2, D4 -1, E4 0, F4 1, G4 2, A4 3, B4 4, C5 5, D5 6, E5 7, F5 8,
#   G5 9, A5 10.
NOTES = [
    ("C5", 5, 0.5),
    ("E5", 7, 1.0),
    ("G4", 2, 1.0),
    ("A5", 10, 0.5),
    ("D5", 6, 0.5),
    ("C4", -2, 1.0),
    ("E5", 7, 0.5),
    ("C5", 5, 1.0),
]
MELODY_NO = "372"
TOTAL_BEATS = 6.0
TOTAL_SECONDS = 2.7
BEAT_SECONDS = 0.45

# Staff geometry. Bottom line E4 sits at y=534; each diatonic step is 13 px.
STAFF_X0, STAFF_X1 = 90, 934
STAFF_BOTTOM = 534
STEP_PX = 13
NOTE_X = [150 + i * 104 for i in range(8)]


def pitch_y(step):
    return STAFF_BOTTOM - step * STEP_PX


def shade_for_step(step):
    """Gold shade by pitch: low notes deeper, high notes brighter."""
    t = (step + 2) / 12.0
    r = int(GOLD_DEEP[0] + (GOLD[0] - GOLD_DEEP[0]) * t)
    g = int(GOLD_DEEP[1] + (GOLD[1] - GOLD_DEEP[1]) * t)
    b = int(GOLD_DEEP[2] + (GOLD[2] - GOLD_DEEP[2]) * t)
    return (r, g, b)


def draw_note(c, cx, step, beats):
    """One note head with stem and (for 0.5-beat notes) a flag."""
    cy = pitch_y(step)
    # Ledger lines where the staff has none: A5 above, C4 below.
    if step == 10:
        c.hline(cx - 36, cx + 36, cy, STAFF, 3)
    if step == -2:
        c.hline(cx - 36, cx + 36, cy, STAFF, 3)
    # Stem: down on the left for notes on/above the middle line (B4),
    # up on the right for notes below it.
    stem_down = step >= 4
    if stem_down:
        sx = cx - 24
        c.vline(sx, cy, cy + 95, STAFF, 3)
        if beats == 0.5:
            c.fill_triangle(
                (sx + 1, cy + 95), (sx + 27, cy + 78), (sx + 1, cy + 68), STAFF
            )
    else:
        sx = cx + 24
        c.vline(sx, cy - 95, cy, STAFF, 3)
        if beats == 0.5:
            c.fill_triangle(
                (sx - 1, cy - 95), (sx + 25, cy - 78), (sx - 1, cy - 68), STAFF
            )
    # Tilted note head, gold with a darker rim.
    c.fill_rotated_ellipse(cx, cy, 27, 19, -18, GOLD_DEEP)
    c.fill_rotated_ellipse(cx, cy, 24, 16, -18, GOLD)


def draw_staff(c):
    # Five staff lines, top F5 (y=430) to bottom E4 (y=534).
    for i in range(5):
        y = 430 + i * 26
        c.hline(STAFF_X0, STAFF_X1, y, STAFF, 3)
    # Bar lines at both ends.
    c.vline(STAFF_X0, 430, STAFF_BOTTOM, STAFF, 3)
    c.vline(STAFF_X1 - 6, 430, STAFF_BOTTOM, STAFF, 3)
    c.vline(STAFF_X1, 430, STAFF_BOTTOM, STAFF, 5)
    # Small eighth-note marker at the left end of the staff.
    c.fill_rotated_ellipse(118, 482, 13, 9, -18, GOLD)
    c.vline(129, 482 - 48, 482, GOLD, 3)
    # The eight notes.
    for (name, step, beats), cx in zip(NOTES, NOTE_X):
        draw_note(c, cx, step, beats)
    # Note names + durations under the staff.
    for (name, step, beats), cx in zip(NOTES, NOTE_X):
        dur = "0.5 BEAT" if beats == 0.5 else "1 BEAT"
        c.text(cx, 606, name, 6, WHITE, spacing=2, align="center")
        c.text(cx, 654, dur, 2, MUTE, spacing=1, align="center")


def draw_piano_roll(c):
    """A second, proportional view: one block per note, width = beats."""
    x0, x1 = 90, 934
    y0, y1 = 700, 790
    total_w = x1 - x0
    x = x0
    for i, (name, step, beats) in enumerate(NOTES):
        w = int(round(total_w * beats / TOTAL_BEATS)) - 4
        fill = shade_for_step(step)
        c.fill_rect(x, y0, x + w, y1, fill)
        # Index number above the block, note name inside it.
        c.text(x + w // 2, 674, str(i + 1), 3, GOLD, spacing=1, align="center")
        c.text(x + w // 2, y0 + 30, name, 4, DARK, spacing=2, align="center")
        x += w + 4
    # Beat ruler: ticks at 0..6 beats with numbers.
    for b in range(7):
        tx = x0 + int(round(total_w * b / TOTAL_BEATS))
        c.vline(tx, 800, 812, MUTE, 2)
        c.text(tx, 818, str(b), 3, MUTE, spacing=1, align="center")
    c.text(512, 846, "EACH BLOCK IS ONE NOTE - WIDTH IS BEATS", 2, MUTE,
           spacing=1, align="center")


def draw_header(c):
    c.text(512, 54, "SYMPHONY PRELUDE", 4, GOLD, spacing=6, align="center")
    c.text(512, 102, "YOUR MELODY", 5, WHITE, spacing=4, align="center")
    c.text(512, 146, "MELODY NO", 5, GOLD, spacing=3, align="center")
    c.text(512, 190, MELODY_NO, 24, GOLD, spacing=10, align="center")
    c.hline(150, 874, 388, PANEL_LINE, 2)


def draw_footer(c):
    c.hline(150, 874, 880, PANEL_INNER, 2)
    c.text(512, 902, "MASE.AI - AGENT ID 1 - BNB CHAIN", 4, WHITE,
           spacing=3, align="center")
    c.text(512, 940, "TOTAL 6 BEATS - 2.7 SECONDS - 1 BEAT = 0.45 S",
           3, MUTE, spacing=2, align="center")


def build():
    c = Canvas(W, H)
    # Vertical background gradient.
    for y in range(H):
        t = y / (H - 1)
        col = tuple(
            int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3)
        )
        c.fill_rect(0, y, W - 1, y, col)
    # Framed panel.
    c.fill_rect(28, 28, 995, 995, PANEL)
    c.hline(28, 995, 28, PANEL_LINE, 2)
    c.hline(28, 995, 994, PANEL_LINE, 2)
    c.vline(28, 28, 995, PANEL_LINE, 2)
    c.vline(994, 28, 995, PANEL_LINE, 2)
    c.hline(40, 983, 40, PANEL_INNER, 1)
    c.hline(40, 983, 983, PANEL_INNER, 1)
    c.vline(40, 40, 983, PANEL_INNER, 1)
    c.vline(983, 40, 983, PANEL_INNER, 1)
    draw_header(c)
    draw_staff(c)
    draw_piano_roll(c)
    draw_footer(c)
    return c


def main():
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    canvas = build()
    write_png(canvas, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
