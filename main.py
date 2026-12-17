#!/usr/bin/env python3
"""Brewed to Perfection: A Sleepy Owl Barista's First Latte Art.

One picture: a tiny, sleepy owl barista in a cafe apron, one eye
half-shut and feathers ruffled, pours steamed milk into a ceramic
mug and reveals a hilariously crooked heart. Drawn from scratch
with flat shapes into a 1024x1024 PNG using only the standard
library, written to $MAKEFUN_OUTPUT_DIR/entry.png (default
/output/entry.png). Deterministic: same bytes on every run.
"""
import math
import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self, bg):
        self.px = bytearray(bytes(bg) * (W * H))

    def span(self, y, x0, x1, c):
        if y < 0 or y >= H:
            return
        x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(int(y0), int(y1) + 1):
            self.span(y, x0, x1, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, cx - dx, cx + dx, c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def ring(self, cx, cy, r, thick, c):
        for y in range(int(cy - r), int(cy + r) + 1):
            t = (y - cy) / r
            if abs(t) > 1:
                continue
            dx = r * math.sqrt(1 - t * t)
            inner = r - thick
            ti = (y - cy) / inner if inner > 0 else 2
            if abs(ti) < 1:
                di = inner * math.sqrt(1 - ti * ti)
                self.span(y, cx - dx, cx - di, c)
                self.span(y, cx + di, cx + dx, c)
            else:
                self.span(y, cx - dx, cx + dx, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(y, xs[i], xs[i + 1], c)

    def line(self, x0, y0, x1, y1, thick, c):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0)))
        for i in range(n + 1):
            t = i / n
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick / 2, c)

    def curve(self, pts, thick, c):
        # Quadratic Bezier through three control points.
        (x0, y0), (x1, y1), (x2, y2) = pts
        for i in range(81):
            t = i / 80
            x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * x1 + t * t * x2
            y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * y1 + t * t * y2
            self.circle(x, y, thick / 2, c)

    def rrect(self, x0, y0, x1, y1, r, c):
        self.rect(x0 + r, y0, x1 - r, y1, c)
        self.rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, c)

    def heart(self, cx, cy, size, tilt_deg, c, squash=1.0):
        # Implicit heart curve, rotated so the latte art leans crooked.
        a = math.radians(tilt_deg)
        ca, sa = math.cos(a), math.sin(a)
        r = int(size * 1.45)
        for y in range(cy - r, cy + r + 1):
            run = None
            for x in range(cx - r, cx + r + 1):
                dx, dy = x - cx, y - cy
                u = (dx * ca + dy * sa) / size
                v = (-dx * sa + dy * ca) / size
                v = -v * squash + 0.32  # heart points down in math coords
                inside = (u * u + v * v - 1) ** 3 - u * u * v ** 3 <= 0
                if inside and run is None:
                    run = x
                if not inside and run is not None:
                    self.span(y, run, x - 1, c)
                    run = None
            if run is not None:
                self.span(y, run, cx + r, c)

    def png(self):
        raw = b"".join(b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3])
                       for y in range(H))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data +
                    struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# Palette: dawn cafe, cocoa owl, cream apron, red mug.
WALL = (246, 226, 196)
DAWN = (255, 205, 140)
SUN = (255, 176, 92)
WOOD = (168, 112, 70)
WOOD_D = (132, 84, 50)
OWL = (146, 98, 64)
OWL_D = (112, 72, 44)
OWL_L = (196, 148, 102)
FACE = (250, 232, 200)
CREAM = (255, 250, 238)
APRON = (250, 244, 228)
APRON_D = (226, 210, 182)
BEAK = (240, 160, 60)
EYE = (52, 36, 28)
MUG = (204, 64, 54)
MUG_D = (164, 44, 40)
COFFEE = (110, 66, 38)
MILK = (255, 252, 244)
STEEL = (188, 198, 206)
STEEL_D = (138, 150, 160)
CHEEK = (246, 160, 140)
LEAF = (96, 158, 96)


def draw():
    cv = Canvas(WALL)
    # Dawn window behind the counter, sun just up.
    cv.rrect(96, 70, 928, 640, 48, WOOD_D)
    cv.rrect(126, 100, 898, 610, 36, DAWN)
    cv.circle(760, 250, 86, SUN)
    cv.rect(126, 470, 898, 610, (244, 188, 130))
    cv.rect(498, 100, 526, 610, WOOD_D)
    cv.rect(126, 340, 898, 366, WOOD_D)
    # Hanging plant and a shelf of cups, kept simple.
    cv.line(196, 70, 196, 150, 8, WOOD_D)
    cv.poly([(150, 150), (242, 150), (222, 212), (170, 212)], MUG)
    for dx, dy in ((-38, -6), (0, -26), (38, -8), (-18, 14), (22, 12)):
        cv.ellipse(196 + dx, 140 + dy, 30, 16, LEAF)
    # Counter.
    cv.rect(0, 796, W - 1, H - 1, WOOD)
    cv.rect(0, 796, W - 1, 832, WOOD_D)
    cv.ellipse(600, 810, 300, 22, (190, 132, 86))

    # --- Owl body, plump and leaning into the pour. ---
    cv.ellipse(408, 600, 196, 238, OWL)
    cv.ellipse(408, 660, 128, 168, OWL_L)          # belly
    for i in range(3):                              # belly feather arcs
        cv.ring(408, 600 + i * 62, 62 - i * 8, 9, OWL)
        cv.rect(330, 600 + i * 62, 486, 640 + i * 62, OWL_L)
    # Ruffled ear tufts, one flopped over.
    cv.poly([(272, 400), (238, 286), (344, 352)], OWL_D)
    cv.poly([(540, 392), (612, 330), (556, 452)], OWL_D)
    cv.poly([(540, 392), (640, 386), (556, 452)], OWL)
    # Head with a pale face disc.
    cv.ellipse(408, 452, 178, 162, OWL)
    cv.ellipse(408, 466, 142, 128, FACE)
    cv.ellipse(338, 452, 72, 80, CREAM)
    cv.ellipse(478, 452, 72, 80, CREAM)
    # Left eye: barely open. Right eye: half-shut, watching the mug.
    cv.ellipse(338, 452, 30, 34, EYE)
    cv.rect(304, 414, 372, 452, OWL_L)              # heavy lid
    cv.line(308, 452, 368, 452, 10, OWL_D)
    cv.ellipse(478, 452, 32, 36, EYE)
    cv.rect(442, 410, 514, 438, OWL_L)              # half lid
    cv.circle(490, 466, 9, CREAM)                   # glint, low and sleepy
    cv.line(446, 438, 510, 438, 9, OWL_D)
    # Tiny beak, slightly open with concentration.
    cv.poly([(388, 500), (428, 500), (408, 534)], BEAK)
    cv.ellipse(316, 516, 26, 15, CHEEK)
    cv.ellipse(500, 516, 26, 15, CHEEK)
    # Sleepy Z drifting up from the flopped tuft.
    for (x, y, s) in ((618, 300, 34), (668, 238, 46), (730, 162, 60)):
        cv.line(x, y, x + s, y, 11, OWL_D)
        cv.line(x + s, y, x, y + s, 11, OWL_D)
        cv.line(x, y + s, x + s, y + s, 11, OWL_D)

    # --- Cafe apron over the belly, straps and a pocket. ---
    cv.poly([(322, 588), (494, 588), (532, 836), (284, 836)], APRON)
    cv.line(332, 592, 318, 540, 18, APRON_D)
    cv.line(484, 592, 498, 540, 18, APRON_D)
    cv.rect(322, 588, 494, 614, APRON_D)
    cv.rrect(362, 724, 454, 800, 14, APRON_D)
    cv.heart(408, 762, 17, 0, MUG)                  # little apron heart

    # --- Wing stretched out, tipping the milk pitcher. ---
    cv.line(536, 630, 640, 512, 76, OWL_D)
    cv.ellipse(560, 660, 74, 110, OWL)              # resting left wing
    # Steel pitcher, tilted hard toward the mug.
    cv.poly([(618, 402), (756, 448), (718, 584), (596, 540)], STEEL)
    cv.poly([(618, 402), (756, 448), (744, 486), (610, 442)], STEEL_D)
    cv.poly([(756, 448), (820, 424), (774, 482)], STEEL)   # spout
    cv.ring(606, 484, 46, 16, STEEL_D)                     # handle
    cv.ellipse(632, 510, 32, 46, OWL_D)                    # wingtip grip

    # --- The mug, big and red, waiting on the counter. ---
    cv.ring(918, 724, 56, 26, MUG_D)                # handle
    cv.poly([(640, 636), (896, 636), (872, 846), (664, 846)], MUG)
    cv.ellipse(768, 846, 104, 20, MUG_D)
    cv.ellipse(768, 640, 128, 34, MUG_D)            # rim
    cv.ellipse(768, 642, 112, 27, COFFEE)           # coffee surface
    # The star: a crooked heart, leaning a good 24 degrees.
    cv.heart(756, 638, 31, 28, MILK, squash=1.55)
    cv.circle(712, 652, 9, MILK)                    # stray milk blob
    # Milk stream arcing from spout to heart.
    cv.curve([(806, 440), (800, 548), (766, 624)], 13, MILK)
    cv.curve([(806, 440), (786, 544), (754, 618)], 6, CREAM)
    # Steam curls rising past the owl's face.
    for x in (676, 848):
        cv.curve([(x, 596), (x - 34, 540), (x + 6, 486)], 12, (255, 255, 255))
    # Saucer and a spoon.
    cv.ellipse(768, 862, 168, 24, CREAM)
    cv.ellipse(768, 858, 128, 16, APRON_D)
    cv.line(560, 872, 660, 856, 14, STEEL)
    cv.ellipse(548, 874, 26, 15, STEEL)
    # Croissant on a plate at the far left, for the first customer.
    cv.ellipse(150, 852, 104, 20, CREAM)
    cv.ellipse(150, 824, 76, 36, (222, 156, 78))
    cv.ellipse(104, 830, 34, 26, (202, 130, 58))
    cv.ellipse(196, 830, 34, 26, (202, 130, 58))
    cv.line(128, 800, 128, 846, 9, (176, 106, 44))
    cv.line(172, 800, 172, 846, 9, (176, 106, 44))
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = draw().png()
    assert len(data) <= 1024 * 1024, "entry.png must stay under 1 MiB"
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
