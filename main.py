#!/usr/bin/env python3
"""Draw a Wisp Open golf card as a PNG, using only the standard library.

The round behind the card: ten Wisp programs, one per hole, each checked
locally with the official kit (40 random inputs per hole, all right).
Bytes below are the exact program sizes the kit reported.
"""
import os
import struct
import zlib

W = H = 1024

# 5x7 bitmap font, one string per row, '#' = ink.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "&": [".#...", "#.#..", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    " ": ["....."] * 7,
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(c) * max(0, x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            t = 1 - ((yy - cy) / ry) ** 2
            if t < 0:
                continue
            dx = int(rx * t ** 0.5)
            self.rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = round(x0 + (x1 - x0) * s / steps)
            y = round(y0 + (y1 - y0) * s / steps)
            self.circle(x, y, thick, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(round(nodes[i]), yy,
                          round(nodes[i + 1]) - round(nodes[i]) + 1, 1, c)

    def text(self, x, y, s, scale, c, bold=False, align="left"):
        width = len(s) * 6 * scale - scale
        if align == "center":
            x -= width // 2
        elif align == "right":
            x -= width
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "#":
                        self.rect(x + gx * scale, y + gy * scale,
                                  scale + (scale // 2 if bold else 0), scale, c)
            x += 6 * scale
        return width

    def save(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * self.w * 3:(y + 1) * self.w * 3])
                       for y in range(self.h))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data +
                    struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(path, "wb") as f:
            f.write(png)


# Palette: deep fairway green, cream card, gold, flag red.
GREEN = (18, 77, 52)
GREEN_D = (11, 54, 36)
GREEN_L = (38, 122, 78)
CREAM = (252, 246, 226)
PAPER = (255, 251, 238)
INK = (24, 42, 34)
GOLD = (232, 176, 44)
RED = (214, 48, 49)
SKY = (168, 216, 234)
WHITE = (255, 255, 255)

HOLES = [
    ("1", "SUM", 114),
    ("2", "FIZZ", 243),
    ("3", "LETTERS", 152),
    ("4", "SAY", 192),
    ("5", "ROMAN", 355),
    ("6", "SPIRAL", 364),
    ("7", "LIFE", 475),
    ("8", "FACTORS", 247),
    ("9", "MAZE", 624),
    ("10", "CALC", 452),
]


def draw():
    img = Canvas(W, H, GREEN)
    # Fairway stripes behind the card.
    for i in range(8):
        if i % 2 == 0:
            img.rect(i * 128, 0, 128, H, GREEN_L)
    # Rolling hill at the bottom with a hole, flag and ball.
    img.ellipse(512, 1180, 760, 300, GREEN_D)
    img.ellipse(512, 1160, 700, 270, GREEN_L)
    # The card.
    img.rect(72, 52, 880, 856, (8, 40, 26))          # shadow
    img.rect(56, 36, 880, 856, CREAM)
    img.rect(56, 36, 880, 856, CREAM)
    for x in range(56, 936, 4):                       # gold pinstripe frame
        img.rect(x, 52, 4, 4, GOLD)
        img.rect(x, 872, 4, 4, GOLD)
    for y in range(52, 876, 4):
        img.rect(72, y, 4, 4, GOLD)
        img.rect(920, y, 4, 4, GOLD)
    # Header band.
    img.rect(56, 36, 880, 150, GREEN_D)
    img.text(500, 66, "THE WISP OPEN", 8, GOLD, bold=True, align="center")
    img.text(496, 140, "OFFICIAL GOLF CARD", 4, CREAM, align="center")
    # Little wisp ghost, top-left of the header.
    img.circle(128, 96, 30, WHITE)
    img.rect(98, 96, 60, 34, WHITE)
    for i, dx in enumerate((-30, -10, 10, 30)):
        img.poly([(128 + dx - 10, 130), (128 + dx + 10, 130), (128 + dx, 148)], WHITE)
    img.circle(116, 92, 6, INK)
    img.circle(140, 92, 6, INK)
    img.ellipse(128, 110, 7, 9, INK)
    # Flag, top-right of the header.
    img.rect(848, 58, 6, 104, WHITE)
    img.poly([(854, 58), (920, 78), (854, 100)], RED)
    img.ellipse(851, 166, 34, 8, GREEN_L)
    img.circle(820, 158, 11, WHITE)
    # Golfer.
    img.text(496, 212, "GUNAWAN-PRADASTA", 8, INK, bold=True, align="center")
    img.text(496, 282, "10 HOLES SOLVED - BYTES ARE STROKES", 4, GREEN_L,
             bold=True, align="center")
    # Table header.
    img.rect(116, 332, 760, 48, GREEN)
    img.text(150, 344, "HOLE", 4, CREAM, bold=True)
    img.text(300, 344, "PROBLEM", 4, CREAM, bold=True)
    img.text(842, 344, "BYTES", 4, CREAM, bold=True, align="right")
    # Rows.
    y = 392
    for num, name, size in HOLES:
        if int(num) % 2 == 0:
            img.rect(116, y - 6, 760, 44, (240, 232, 200))
        img.circle(168, y + 16, 17, GOLD)
        img.text(168, y + 6, num, 3, INK, bold=True, align="center")
        img.text(300, y + 2, name, 5, INK, bold=True)
        img.text(842, y + 2, str(size), 5, INK, bold=True, align="right")
        y += 44
    # Total bar.
    total = sum(size for _, _, size in HOLES)
    img.rect(116, y + 2, 760, 58, RED)
    img.text(150, y + 16, "TOTAL", 5, WHITE, bold=True)
    img.text(842, y + 16, str(total) + " BYTES", 5, WHITE, bold=True, align="right")
    # Footer line on the grass.
    img.text(512, 946, "EVERY BYTE EARNED - NO MULLIGANS", 4, CREAM,
             bold=True, align="center")
    return img


def main():
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    try:
        draw().save(out)
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
        draw().save(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
