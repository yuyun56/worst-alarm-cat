"""World's Worst Alarm Clock: Wake the Cat.

Draws one caption-free funny image to /output/entry.png using only
the Python standard library: a small raster canvas with filled
shapes, encoded as a PNG by hand. Falls back to ./entry.png locally.

The joke, in one glance: a battered little alarm clock has tried
everything — a megaphone, a feather, cymbals, a cup of coffee, its
own bells — and the huge orange cat is still fast asleep, snoring
bubbles, one paw draped over the clock's fallen bell. No text.
"""

import math
import os
import struct
import zlib

W = H = 1024

# palette (r, g, b)
WALL = (250, 231, 199)
WALL_DARK = (244, 214, 170)
FLOOR = (196, 138, 92)
FLOOR_DARK = (172, 114, 72)
RUG = (122, 178, 196)
RUG_DARK = (96, 152, 172)
CAT = (244, 145, 52)
CAT_DARK = (214, 110, 34)
CAT_LIGHT = (252, 190, 120)
CREAM = (255, 244, 224)
INK = (58, 42, 38)
CLOCK_RED = (216, 72, 64)
CLOCK_DARK = (172, 48, 44)
FACE = (255, 250, 238)
GOLD = (240, 190, 72)
GREY = (150, 150, 158)
BLUE = (84, 130, 196)
PINK = (244, 150, 160)
WHITE = (255, 255, 255)
BUBBLE = (210, 232, 248)


class Canvas:
    def __init__(self, w, h, colour):
        self.w = w
        self.h = h
        self.px = bytearray(colour * (w * h))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def rect(self, x0, y0, x1, y1, colour):
        x0, x1 = max(0, int(x0)), min(self.w - 1, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h - 1, int(y1))
        row = bytes(colour) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, colour):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            half = rx * math.sqrt(1 - t * t)
            self.rect(cx - half, y, cx + half, y, colour)

    def circle(self, cx, cy, r, colour):
        self.ellipse(cx, cy, r, r, colour)

    def ring(self, cx, cy, r, width, colour):
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                d = math.hypot(x - cx, y - cy)
                if r - width <= d <= r:
                    self.set(x, y, colour)

    def polygon(self, points, colour):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(points)):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % len(points)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(nodes[i], y, nodes[i + 1], y, colour)

    def line(self, x0, y0, x1, y1, width, colour):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        r = width / 2
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, colour)

    def arc(self, cx, cy, r, start_deg, end_deg, width, colour):
        steps = 90
        for i in range(steps + 1):
            a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            self.circle(cx + r * math.cos(a), cy + r * math.sin(a),
                        width / 2, colour)


def draw():
    c = Canvas(W, H, WALL)
    # room: wall, floor, skirting, window glow, rug
    c.rect(0, 700, W - 1, H - 1, FLOOR)
    for x in range(0, W, 128):
        c.line(x, 712, x - 60, H, 5, FLOOR_DARK)
    c.rect(0, 688, W - 1, 706, WALL_DARK)
    c.ellipse(512, 880, 470, 118, RUG_DARK)
    c.ellipse(512, 872, 455, 108, RUG)
    c.ellipse(512, 872, 360, 80, (140, 194, 210))
    # sleepy moon window, top right
    c.rect(788, 64, 956, 262, (70, 84, 130))
    c.rect(800, 76, 944, 250, (52, 66, 112))
    c.circle(902, 126, 34, (250, 230, 160))
    c.circle(886, 116, 30, (52, 66, 112))
    for sx, sy in ((826, 104), (856, 196), (922, 214), (834, 238)):
        c.circle(sx, sy, 5, WHITE)
    c.line(872, 64, 872, 262, 10, (70, 84, 130))
    c.line(788, 163, 956, 163, 10, (70, 84, 130))
    # a picture knocked crooked by all the shouting: a fish, unbothered
    c.polygon([(120, 110), (420, 70), (448, 300), (148, 344)], (150, 104, 66))
    c.polygon([(146, 130), (398, 96), (420, 282), (168, 318)], (206, 232, 240))
    c.ellipse(276, 208, 86, 42, BLUE)
    c.polygon([(348, 208), (404, 164), (404, 252)], BLUE)
    c.circle(228, 196, 9, WHITE)
    c.arc(214, 214, 16, 40, 140, 6, INK)

    # ---- the huge sleeping orange cat (right, sprawled on the rug)
    # tail curling around the front, tip thumping in its sleep
    c.arc(720, 820, 230, 20, 150, 46, CAT)
    c.arc(720, 820, 230, 20, 80, 46, CAT_DARK)
    # body loaf with a smaller pale belly, so it reads as a cat, not a tub
    c.ellipse(660, 740, 320, 168, CAT)
    c.ellipse(690, 800, 210, 84, CAT_LIGHT)
    # a hind paw kicked out over the belly
    c.ellipse(830, 812, 96, 40, CAT)
    for px in (876, 908):
        c.ellipse(px, 820, 15, 11, PINK)
    # stripes on the back
    for sx, sy, ln in ((470, 620, 70), (560, 592, 84), (660, 584, 88),
                       (760, 600, 80), (845, 636, 66)):
        c.line(sx, sy, sx + 18, sy + ln, 20, CAT_DARK)
    # head resting on paws, left side of the body
    c.circle(392, 716, 138, CAT)
    # ears (one flopped)
    c.polygon([(292, 640), (306, 520), (392, 596)], CAT)
    c.polygon([(308, 622), (316, 556), (366, 598)], PINK)
    c.polygon([(452, 600), (548, 548), (520, 656)], CAT)
    c.polygon([(466, 606), (524, 576), (508, 636)], PINK)
    # forehead stripes
    for sx in (356, 392, 428):
        c.line(sx, 596, sx, 640, 14, CAT_DARK)
    # muzzle, nose, contented mouth
    c.ellipse(392, 776, 86, 56, CREAM)
    c.polygon([(374, 748), (410, 748), (392, 768)], PINK)
    c.arc(374, 766, 20, 15, 150, 7, INK)
    c.arc(410, 766, 20, 30, 165, 7, INK)
    # closed happy eyes
    c.arc(326, 706, 34, 200, 340, 11, INK)
    c.arc(458, 706, 34, 200, 340, 11, INK)
    # whiskers
    for dy in (-16, 0, 16):
        c.line(300, 762 + dy, 196, 748 + dy * 2, 6, WHITE)
        c.line(484, 762 + dy, 588, 748 + dy * 2, 6, WHITE)
    # front paws stretched out, toe beans
    c.ellipse(300, 852, 118, 44, CAT)
    c.ellipse(512, 856, 118, 44, CAT)
    for px in (232, 272, 312):
        c.ellipse(px, 862, 17, 12, PINK)
    for px in (452, 492, 532):
        c.ellipse(px, 866, 17, 12, PINK)
    # snore bubbles drifting up from the nose, clear of the clock
    for bx, by, br in ((452, 626, 15), (512, 548, 23), (584, 452, 33),
                       (668, 340, 45)):
        c.circle(bx, by, br, BUBBLE)
        c.circle(bx - br // 3, by - br // 3, max(4, br // 4), WHITE)

    # ---- the exhausted little alarm clock (left, facing the cat)
    cx, cy, r = 196, 560, 128
    # legs, one bent from effort
    c.line(cx - 66, cy + 104, cx - 96, cy + 176, 20, CLOCK_DARK)
    c.line(cx + 66, cy + 104, cx + 118, cy + 150, 20, CLOCK_DARK)
    c.ellipse(cx - 104, cy + 182, 30, 13, INK)
    c.ellipse(cx + 128, cy + 154, 30, 13, INK)
    # arms: one holding a megaphone to the cat's ear, one waving a feather
    c.line(cx + 104, cy + 30, 330, 640, 24, CLOCK_DARK)
    c.line(cx - 104, cy + 10, 66, 470, 24, CLOCK_DARK)
    # feather in the raised hand
    c.ellipse(56, 408, 26, 72, BLUE)
    c.line(60, 470, 52, 344, 7, (52, 92, 160))
    for fy in range(372, 456, 18):
        c.line(56, fy, 34, fy - 16, 5, (52, 92, 160))
        c.line(56, fy, 78, fy - 16, 5, (52, 92, 160))
    # megaphone pointed at the cat's ear, clear of its face
    c.polygon([(312, 588), (428, 532), (428, 646), (312, 632)], GOLD)
    c.ellipse(428, 589, 18, 57, (214, 158, 44))
    c.rect(296, 596, 326, 628, CLOCK_DARK)
    # sound arcs from the megaphone, dying out
    c.arc(446, 589, 40, -55, 55, 9, GREY)
    c.arc(446, 589, 72, -45, 45, 7, (190, 190, 198))
    # body and face
    c.circle(cx, cy, r, CLOCK_RED)
    c.circle(cx, cy, r - 18, FACE)
    # hour dots
    for k in range(12):
        a = math.radians(k * 30 - 90)
        c.circle(cx + (r - 42) * math.cos(a), cy + (r - 42) * math.sin(a),
                 8 if k % 3 else 12, INK)
    # hands: both drooping, exhausted
    c.line(cx, cy, cx - 44, cy + 52, 15, INK)
    c.line(cx, cy, cx + 62, cy + 40, 11, INK)
    c.circle(cx, cy, 14, CLOCK_RED)
    # the clock's own tired eyes and open shouting mouth on the face
    c.arc(cx - 46, cy - 44, 20, 200, 340, 9, INK)
    c.arc(cx + 46, cy - 44, 20, 200, 340, 9, INK)
    c.ellipse(cx, cy + 66, 22, 28, INK)
    c.ellipse(cx, cy + 80, 14, 12, PINK)
    # sweat drops flying off
    for sx, sy in ((86, 420), (300, 408), (330, 470)):
        c.polygon([(sx, sy - 30), (sx - 15, sy + 12), (sx + 15, sy + 12)], BLUE)
        c.circle(sx, sy + 12, 15, BLUE)
    # one bell still on top, drooping; hammer bent
    c.line(cx - 30, cy - r + 6, cx - 78, cy - r - 44, 14, GREY)
    c.ellipse(cx - 104, cy - r - 58, 56, 34, GOLD)
    c.line(cx, cy - r - 4, cx + 40, cy - r - 40, 12, GREY)
    c.circle(cx + 48, cy - r - 44, 17, CLOCK_DARK)
    # the other bell has fallen off and the cat's paw rests on it
    c.ellipse(300, 896, 62, 34, GOLD)
    c.rect(238, 888, 362, 900, (214, 158, 44))

    # ---- evidence of everything already tried, scattered on the rug
    # cymbals
    c.ellipse(806, 918, 74, 20, GOLD)
    c.ellipse(918, 942, 64, 17, (214, 158, 44))
    # spilled coffee cup
    c.polygon([(120, 930), (196, 930), (184, 982), (132, 982)], WHITE)
    c.arc(204, 956, 22, -80, 80, 9, GREY)
    c.ellipse(238, 986, 66, 13, (120, 76, 44))
    # a tiny flag of surrender planted by the clock
    c.line(96, 880, 96, 770, 8, INK)
    c.polygon([(96, 770), (176, 792), (96, 818)], WHITE)
    return c


def encode_png(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw.extend(canvas.px[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    png = encode_png(draw())
    out_dir = "/output" if os.path.isdir("/output") else "."
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(png)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(png), W, H))


if __name__ == "__main__":
    main()
