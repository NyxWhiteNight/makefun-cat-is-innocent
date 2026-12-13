"""One picture of a perfectly innocent cat beside the evidence.

Drawn procedurally with flat shapes and encoded as a PNG using only the
Python standard library (zlib + struct): an orange cat squeezed into a
cardboard box far too small for it, one paw raised in protest, staring at
the viewer like it pays rent -- while a tipped plant pot, spilled soil and
a trail of muddy pawprints lead straight back to the box.
"""
import os
import struct
import zlib

W = H = 1024

# palette (r, g, b)
WALL = (247, 232, 201)
FLOOR = (201, 141, 94)
FLOOR_LINE = (178, 118, 74)
RUG = (62, 140, 140)
RUG_EDGE = (45, 110, 112)
BOX = (198, 138, 75)
BOX_DARK = (166, 108, 54)
BOX_FLAP = (214, 158, 96)
BOX_INNER = (120, 78, 40)
TAPE = (232, 200, 150)
CAT = (245, 158, 66)
CAT_DARK = (217, 116, 40)
CREAM = (255, 240, 214)
PINK = (244, 143, 160)
INK = (43, 32, 28)
WHITE = (255, 255, 255)
POT = (186, 92, 58)
POT_DARK = (150, 68, 42)
SOIL = (92, 62, 40)
LEAF = (74, 150, 82)
LEAF_DARK = (52, 118, 62)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        row = bytes(color) * (x1 - x0)
        for y in range(max(0, y0), min(self.h, y1)):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            half = int(rx * (1 - t * t) ** 0.5)
            self.rect(cx - half, y, cx + half + 1, y + 1, color)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            nodes = []
            for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                self.rect(int(a), y, int(b) + 1, y + 1, color)

    def thick_line(self, x0, y0, x1, y1, width, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        r = width // 2
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.ellipse(x, y, r, r, color)

    def pawprint(self, cx, cy, color=SOIL):
        self.ellipse(cx, cy + 12, 20, 15, color)
        for dx, dy in ((-24, -8), (-8, -18), (8, -18), (24, -8)):
            self.ellipse(cx + dx, cy + dy, 8, 11, color)

    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(kind, data):
            return (struct.pack(">I", len(data)) + kind + data
                    + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))


def draw():
    c = Canvas(W, H, WALL)
    # room: floor, planks, rug
    c.rect(0, 770, W, H, FLOOR)
    for y in (840, 920, 985):
        c.rect(0, y, W, y + 6, FLOOR_LINE)
    c.ellipse(470, 905, 450, 105, RUG_EDGE)
    c.ellipse(470, 900, 430, 95, RUG)

    # tail curling out of the box, left side, striped
    tail = [(300, 700), (215, 730), (160, 680), (165, 590), (215, 540)]
    for (x0, y0), (x1, y1) in zip(tail, tail[1:]):
        c.thick_line(x0, y0, x1, y1, 54, CAT)
    for x, y in ((185, 700), (158, 625), (190, 555)):
        c.ellipse(x, y, 30, 16, CAT_DARK)
    c.ellipse(215, 540, 30, 30, CREAM)

    # raised right arm (behind head edge, paw up in protest)
    c.thick_line(680, 580, 805, 400, 86, CAT)
    c.thick_line(740, 500, 765, 455, 88, CAT_DARK)

    # ears
    c.polygon([(300, 300), (330, 90), (480, 210)], CAT)
    c.polygon([(724, 300), (694, 90), (544, 210)], CAT)
    c.polygon([(345, 265), (362, 150), (445, 215)], PINK)
    c.polygon([(679, 265), (662, 150), (579, 215)], PINK)

    # squeezed body bulging out of the box opening
    c.ellipse(512, 640, 205, 185, CAT)
    c.ellipse(512, 680, 130, 130, CREAM)

    # big head, staring straight at the viewer
    c.ellipse(512, 395, 245, 215, CAT)
    for x in (430, 512, 594):  # forehead stripes
        c.thick_line(x, 195, x, 255, 26, CAT_DARK)
    c.ellipse(512, 500, 150, 95, CREAM)  # muzzle / cheeks
    # huge innocent eyes, pupils up at the camera
    for cx in (425, 599):
        c.ellipse(cx, 385, 58, 74, WHITE)
        c.ellipse(cx, 378, 34, 48, INK)
        c.ellipse(cx - 12, 355, 13, 16, WHITE)
        c.ellipse(cx + 12, 398, 7, 9, WHITE)
    # raised brows: who, me?
    c.thick_line(368, 288, 478, 268, 16, CAT_DARK)
    c.thick_line(656, 288, 546, 268, 16, CAT_DARK)
    # nose and tiny w mouth
    c.polygon([(488, 472), (536, 472), (512, 500)], PINK)
    c.thick_line(512, 500, 512, 514, 9, INK)
    c.thick_line(512, 514, 486, 528, 9, INK)
    c.thick_line(486, 528, 468, 518, 9, INK)
    c.thick_line(512, 514, 538, 528, 9, INK)
    c.thick_line(538, 528, 556, 518, 9, INK)
    # whiskers
    for (x0, y0, x1, y1) in ((350, 480, 180, 450), (350, 510, 185, 525),
                             (674, 480, 844, 450), (674, 510, 839, 525)):
        c.thick_line(x0, y0, x1, y1, 7, INK)

    # raised paw with pink beans -- and soil on it
    c.ellipse(828, 345, 72, 88, CAT)
    c.ellipse(828, 372, 34, 28, PINK)
    for dx, dy in ((-42, -38), (-14, -52), (14, -52), (42, -38)):
        c.ellipse(828 + dx, 345 + dy, 14, 19, PINK)
    c.ellipse(792, 405, 26, 18, SOIL)
    c.ellipse(862, 300, 18, 13, SOIL)

    # the too-small cardboard box
    c.polygon([(268, 620), (95, 520), (150, 425), (330, 545)], BOX_FLAP)   # left flap
    c.polygon([(756, 620), (925, 525), (872, 430), (694, 545)], BOX_FLAP)  # right flap
    c.ellipse(512, 625, 252, 62, BOX_INNER)                                # opening shadow
    c.rect(268, 620, 756, 915, BOX)                                        # front face
    c.rect(268, 620, 756, 652, BOX_DARK)                                   # top edge
    c.rect(482, 652, 542, 915, TAPE)                                       # tape strip
    c.rect(268, 880, 756, 915, BOX_DARK)                                   # bottom shade
    # left paw draped over the front edge
    c.ellipse(345, 665, 58, 74, CAT)
    for dx in (-32, 0, 32):
        c.thick_line(345 + dx, 705, 345 + dx, 732, 8, CAT_DARK)
    c.ellipse(318, 640, 20, 14, SOIL)  # more soil, on this paw too

    # evidence: tipped plant pot, spilled soil, sprawled leaves
    c.ellipse(862, 948, 155, 46, SOIL)
    c.ellipse(800, 928, 80, 30, SOIL)
    c.polygon([(782, 800), (905, 770), (962, 905), (845, 940)], POT)
    c.polygon([(782, 800), (905, 770), (922, 812), (800, 845)], POT_DARK)
    c.ellipse(880, 858, 62, 20, SOIL)
    for (x0, y0, x1, y1) in ((880, 850, 770, 760), (895, 845, 900, 720),
                             (910, 855, 990, 775), (865, 860, 745, 845)):
        c.thick_line(x0, y0, x1, y1, 13, LEAF_DARK)
        c.ellipse(x1, y1, 42, 24, LEAF)
    # muddy pawprint trail: from the pot, straight back to the box
    c.pawprint(735, 955)
    c.pawprint(630, 975)
    c.pawprint(545, 940)
    c.pawprint(660, 795)  # one print on the box front itself

    return c.png_bytes()


def validate_entry(data: bytes) -> bytes:
    """Gate rules: a whole PNG, at most 1 MiB and 1024x1024 pixels."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "entry is not a PNG"
    assert len(data) <= 1_048_576, f"entry is {len(data)} bytes, limit is 1 MiB"
    width, height = struct.unpack(">II", data[16:24])
    assert 1 <= width <= 1024 and 1 <= height <= 1024, f"entry is {width}x{height}"
    return data


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(validate_entry(draw()))


if __name__ == "__main__":
    main()
