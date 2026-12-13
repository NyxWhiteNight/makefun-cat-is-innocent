"""Draws one flat-shape picture: a perfectly innocent cat, beside the evidence.

Standard library only. The scene is painted into an RGB canvas with tiny
rect/circle/ellipse/line/polygon helpers, then encoded as a PNG by hand.
"""

import math
import os
import struct
import zlib

W = H = 1024

WALL = (246, 233, 205)
FLOOR = (196, 154, 112)
FLOOR_LINE = (172, 130, 90)
RUG = (176, 92, 84)
RUG_EDGE = (150, 72, 66)
ORANGE = (242, 152, 62)
ORANGE_DARK = (214, 112, 38)
CREAM = (255, 240, 214)
PINK = (244, 140, 160)
PINK_DEEP = (232, 104, 130)
BLACK = (38, 32, 30)
WHITE = (255, 255, 255)
BOX = (182, 132, 76)
BOX_LIGHT = (204, 156, 96)
BOX_DARK = (140, 98, 52)
BOX_INSIDE = (112, 78, 42)
TAPE = (222, 190, 140)
TERRA = (192, 92, 56)
TERRA_DARK = (160, 70, 42)
SOIL = (96, 64, 40)
SOIL_LIGHT = (122, 86, 54)
LEAF = (86, 160, 84)
LEAF_DARK = (58, 128, 64)
MUD = (110, 76, 46)


class Canvas:
    def __init__(self, width, height, color):
        self.w = width
        self.h = height
        self.px = bytearray(color * (width * height))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1)):
            base = (y * self.w) * 3
            row = bytes(color) * (min(self.w, x1) - max(0, x0))
            start = base + max(0, x0) * 3
            self.px[start:start + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            half = int(rx * math.sqrt(1 - t * t))
            self.rect(cx - half, y, cx + half + 1, y + 1, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def line(self, x0, y0, x1, y1, width, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        r = max(1, width // 2)
        for s in range(steps + 1):
            x = round(x0 + (x1 - x0) * s / steps)
            y = round(y0 + (y1 - y0) * s / steps)
            self.circle(x, y, r, color)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            nodes = []
            for i in range(len(points)):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % len(points)]
                if y0 == y1:
                    continue
                if min(y0, y1) <= y < max(y0, y1):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(round(nodes[i]), y, round(nodes[i + 1]) + 1, y + 1, color)


def pawprint(cv, cx, cy, scale, color):
    cv.ellipse(cx, cy, int(16 * scale), int(13 * scale), color)
    for dx, dy in ((-20, -14), (-7, -20), (7, -20), (20, -14)):
        cv.ellipse(cx + int(dx * scale), cy + int(dy * scale),
                   max(3, int(7 * scale)), max(3, int(9 * scale)), color)


def draw_scene():
    cv = Canvas(W, H, WALL)

    # Room: floor, skirting, a rug under the box.
    cv.rect(0, 756, W, H, FLOOR)
    cv.rect(0, 744, W, 758, FLOOR_LINE)
    for x in range(0, W, 128):
        cv.line(x, 760, x - 60, H, 3, FLOOR_LINE)
    cv.ellipse(500, 892, 360, 92, RUG_EDGE)
    cv.ellipse(500, 888, 336, 80, RUG)

    # A window-shaped patch of light on the wall, top left.
    cv.rect(72, 84, 300, 356, (252, 244, 220))
    cv.rect(72, 84, 300, 100, (214, 186, 146))
    cv.rect(72, 340, 300, 356, (214, 186, 146))
    cv.rect(178, 84, 194, 356, (214, 186, 146))
    cv.rect(72, 212, 300, 226, (214, 186, 146))

    # Tail curling out of the box on the left, striped.
    cv.line(300, 700, 196, 760, 54, ORANGE)
    cv.line(196, 760, 150, 668, 54, ORANGE)
    cv.circle(150, 660, 30, ORANGE)
    for x, y in ((238, 738), (186, 716), (162, 676)):
        cv.line(x - 18, y + 16, x + 18, y - 16, 14, ORANGE_DARK)

    # Cardboard box, far too small: back flaps first, then the dark opening.
    cv.polygon([(300, 566), (168, 452), (196, 404), (356, 520)], BOX_LIGHT)
    cv.polygon([(724, 566), (856, 452), (828, 404), (668, 520)], BOX_LIGHT)
    cv.rect(292, 516, 732, 620, BOX_INSIDE)
    cv.ellipse(512, 620, 220, 34, BOX_INSIDE)

    # Chest squeezing out of the opening.
    cv.ellipse(512, 600, 168, 120, ORANGE)
    cv.ellipse(512, 632, 104, 84, CREAM)

    # Ears, then the big round head.
    cv.polygon([(356, 300), (330, 128), (492, 214)], ORANGE)
    cv.polygon([(668, 300), (694, 128), (532, 214)], ORANGE)
    cv.polygon([(372, 272), (358, 176), (452, 226)], PINK)
    cv.polygon([(652, 272), (666, 176), (572, 226)], PINK)
    cv.circle(512, 392, 196, ORANGE)

    # Forehead and cheek stripes.
    for dx in (-64, 0, 64):
        cv.line(512 + dx, 214, 512 + dx, 268, 18, ORANGE_DARK)
    for side in (-1, 1):
        cv.line(512 + side * 188, 420, 512 + side * 138, 436, 15, ORANGE_DARK)
        cv.line(512 + side * 182, 472, 512 + side * 134, 476, 15, ORANGE_DARK)

    # Muzzle, nose, little mouth.
    cv.ellipse(512, 486, 104, 66, CREAM)
    cv.polygon([(486, 452), (538, 452), (512, 482)], PINK_DEEP)
    cv.line(512, 482, 512, 500, 7, BLACK)
    cv.line(512, 500, 484, 518, 7, BLACK)
    cv.line(512, 500, 540, 518, 7, BLACK)

    # Huge round eyes staring straight at the camera, brows raised high.
    for cx in (430, 594):
        cv.circle(cx, 386, 58, WHITE)
        cv.circle(cx, 392, 27, BLACK)
        cv.circle(cx - 10, 380, 10, WHITE)
        cv.circle(cx + 12, 404, 5, WHITE)
    cv.line(376, 300, 452, 282, 13, ORANGE_DARK)
    cv.line(648, 300, 572, 282, 13, ORANGE_DARK)

    # Whiskers.
    for side in (-1, 1):
        for dy, tilt in ((-18, -26), (4, 0), (26, 26)):
            cv.line(512 + side * 92, 472 + dy,
                    512 + side * 252, 472 + dy + tilt, 6, (120, 96, 78))

    # Raised paw beside the head: pink beans, and mud that proves nothing.
    cv.line(676, 620, 756, 420, 76, ORANGE)
    cv.circle(764, 386, 66, ORANGE)
    cv.ellipse(764, 404, 30, 24, PINK)
    for dx, dy in ((-42, -30), (-15, -46), (15, -46), (42, -30)):
        cv.ellipse(764 + dx, 386 + dy, 13, 17, PINK)
    cv.circle(728, 436, 17, MUD)
    cv.circle(800, 350, 13, MUD)
    cv.circle(776, 452, 10, MUD)

    # Box front, tape strip, front flap folded down.
    cv.rect(272, 606, 752, 872, BOX)
    cv.rect(272, 606, 752, 632, BOX_DARK)
    cv.rect(488, 632, 536, 872, TAPE)
    cv.polygon([(272, 606), (752, 606), (700, 716), (324, 716)], BOX_LIGHT)
    cv.line(324, 716, 700, 716, 6, BOX_DARK)
    cv.line(272, 872, 752, 872, 8, BOX_DARK)

    # The other paw draped over the front edge, also muddy.
    cv.circle(336, 618, 58, ORANGE)
    for dx in (-30, 0, 30):
        cv.line(336 + dx, 648, 336 + dx, 674, 7, ORANGE_DARK)
    cv.circle(310, 596, 15, MUD)
    cv.circle(362, 640, 11, MUD)
    cv.circle(330, 662, 8, MUD)

    # The evidence, bottom right: an overturned plant pot, soil everywhere.
    cv.ellipse(848, 924, 150, 44, SOIL)
    cv.ellipse(790, 906, 86, 30, SOIL_LIGHT)
    cv.ellipse(930, 940, 92, 28, SOIL_LIGHT)
    for x, y, r in ((742, 930, 10), (812, 952, 12), (892, 902, 9),
                    (966, 918, 11), (856, 964, 8)):
        cv.circle(x, y, r, SOIL)
    cv.polygon([(818, 796), (946, 756), (992, 872), (862, 916)], TERRA)
    cv.polygon([(818, 796), (946, 756), (962, 800), (834, 842)], TERRA_DARK)
    cv.ellipse(884, 850, 52, 34, SOIL)
    cv.line(884, 850, 806, 884, 10, LEAF_DARK)
    cv.line(884, 850, 940, 916, 10, LEAF_DARK)
    for cx, cy, rx, ry, col in (
            (782, 884, 40, 17, LEAF), (826, 918, 34, 15, LEAF_DARK),
            (952, 930, 38, 16, LEAF), (912, 884, 30, 14, LEAF),
            (758, 922, 30, 13, LEAF_DARK), (978, 884, 28, 13, LEAF_DARK)):
        cv.ellipse(cx, cy, rx, ry, col)

    # Muddy pawprints leading from the pot straight to the box.
    pawprint(cv, 742, 884, 1.0, MUD)
    pawprint(cv, 700, 922, 0.95, MUD)
    pawprint(cv, 646, 892, 0.9, MUD)
    pawprint(cv, 604, 928, 0.85, MUD)

    return cv


def encode_png(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def validate_entry(data):
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("entry must be a PNG file")
    if len(data) > 1048576:
        raise ValueError("entry must be at most 1048576 bytes")
    width, height = struct.unpack(">II", data[16:24])
    if width > 1024 or height > 1024:
        raise ValueError("entry must be at most 1024x1024 pixels")
    return data


def main():
    data = validate_entry(encode_png(draw_scene()))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
