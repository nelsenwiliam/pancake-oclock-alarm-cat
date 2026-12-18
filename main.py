#!/usr/bin/env python3
"""Pancake O'Clock: a huge orange cat asleep on top of a tiny alarm clock.

Pure-stdlib flat illustration rendered at 2x and box-downsampled to a
1024x1024 PNG. No text anywhere in the picture: the joke is the size
contrast -- the clock is being squashed flat, bells ringing, arms pushing
up with everything it has, while the cat snores on, tongue out.
"""
import math
import os
import struct
import zlib

W = 1024
SS = 2
S = W * SS
buf = bytearray(S * S * 3)

INK = (59, 42, 32)        # warm dark-brown outline
CAT = (244, 141, 44)      # orange
CAT_D = (214, 104, 26)    # stripes / shading
CAT_L = (255, 176, 92)    # highlight
CREAM = (255, 238, 205)   # belly, muzzle, clock face
PINK = (244, 130, 140)
RED = (216, 54, 48)       # clock body
RED_D = (170, 36, 34)
GOLD = (250, 190, 60)     # bells
GOLD_D = (222, 152, 32)
TEAL = (64, 150, 150)
TEAL_D = (44, 116, 120)
SKY_T = (168, 208, 228)
SKY_B = (255, 226, 178)
FLOOR = (226, 168, 112)
FLOOR_D = (204, 144, 88)
SUN = (255, 205, 64)
WHITE = (255, 252, 244)
SWEAT = (110, 190, 235)


def _span(y, x0, x1, color):
    if y < 0 or y >= S:
        return
    x0 = max(0, x0)
    x1 = min(S - 1, x1)
    if x1 < x0:
        return
    i = (y * S + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def ellipse(cx, cy, rx, ry, color, ang=0.0):
    """Filled (optionally rotated) ellipse via per-row quadratic spans."""
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    ca, sa = math.cos(ang), math.sin(ang)
    ext = math.hypot(rx, ry) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        dy = y - cy
        # u = dx*ca + dy*sa ; v = -dx*sa + dy*ca ; (u/rx)^2 + (v/ry)^2 <= 1
        a = (ca / rx) ** 2 + (sa / ry) ** 2
        b = 2 * dy * sa * ca * (1 / rx ** 2 - 1 / ry ** 2)
        c = (dy * sa / rx) ** 2 + (dy * ca / ry) ** 2 - 1
        disc = b * b - 4 * a * c
        if disc < 0:
            continue
        root = math.sqrt(disc)
        x0 = cx + (-b - root) / (2 * a)
        x1 = cx + (-b + root) / (2 * a)
        _span(y, int(math.ceil(x0)), int(math.floor(x1)), color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def outlined_ellipse(cx, cy, rx, ry, color, ang=0.0, ow=5):
    ellipse(cx, cy, rx + ow, ry + ow, INK, ang)
    ellipse(cx, cy, rx, ry, color, ang)


def polygon(points, color):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(y, int(math.ceil(xs[i])), int(math.floor(xs[i + 1])), color)


def outlined_polygon(points, color, ow=5):
    polygon(points, INK)
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    inner = []
    for x, y in points:
        d = math.hypot(x - cx, y - cy) or 1
        inner.append((x - (x - cx) / d * ow * 1.4, y - (y - cy) / d * ow * 1.4))
    polygon(inner, color)


def capsule(x1, y1, x2, y2, r, color):
    x1, y1, x2, y2, r = x1 * SS, y1 * SS, x2 * SS, y2 * SS, r * SS
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1.0
    for y in range(int(min(y1, y2) - r), int(max(y1, y2) + r) + 1):
        if y < 0 or y >= S:
            continue
        # x-interval of the capsule on this row, solved from distance <= r
        # sample the projection parameter range analytically per row end
        lo = hi = None
        for x in range(int(min(x1, x2) - r), int(max(x1, x2) + r) + 1):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            px, py = x1 + t * dx - x, y1 + t * dy - y
            if px * px + py * py <= r * r:
                if lo is None:
                    lo = x
                hi = x
        if lo is not None:
            _span(y, lo, hi, color)


def line(x1, y1, x2, y2, w, color):
    capsule(x1, y1, x2, y2, w / 2, color)


def polyline(points, w, color):
    for i in range(len(points) - 1):
        capsule(points[i][0], points[i][1], points[i + 1][0],
                points[i + 1][1], w / 2, color)
    for x, y in points:
        circle(x, y, w / 2, color)


def bezier(p0, p1, p2, w, color, steps=28):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    polyline(pts, w, color)
    return pts


def arc(cx, cy, r, a0, a1, w, color):
    """Ring segment; angles in radians, 0 = +x, positive = clockwise (y down)."""
    cx, cy, r, hw = cx * SS, cy * SS, r * SS, w * SS / 2
    ext = r + hw + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        if y < 0 or y >= S:
            continue
        dy = y - cy
        lo = None
        for x in range(int(cx - ext), int(cx + ext) + 2):
            ok = False
            if x <= cx + ext:
                dx = x - cx
                if abs(math.hypot(dx, dy) - r) <= hw:
                    rel = (math.atan2(dy, dx) - a0) % (2 * math.pi)
                    ok = rel <= a1 - a0
            if ok and lo is None:
                lo = x
            elif not ok and lo is not None:
                _span(y, lo, x - 1, color)
                lo = None


def teardrop(cx, cy, r, color, ang=0.0):
    """Sweat / drool drop: circle with a pointed top, rotated by ang."""
    ca, sa = math.cos(ang), math.sin(ang)

    def rot(x, y):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca)

    pts = [rot(0, -r * 1.9), rot(r * 0.85, r * 0.35), rot(-r * 0.85, r * 0.35)]
    polygon(pts, color)
    circle(cx, cy + r * 0.25, r * 0.92, color)


# ---------------------------------------------------------------- scene

def background():
    for y in range(S):
        t = y / S
        if t < 0.78:
            k = t / 0.78
            color = tuple(int(SKY_T[i] + (SKY_B[i] - SKY_T[i]) * k)
                          for i in range(3))
        else:
            color = FLOOR
        _span(y, 0, S - 1, color)
    # floor plank seams
    for i, yy in enumerate(range(812, 1024, 52)):
        line(0, yy, 1024, yy, 4, FLOOR_D)
    for xx in (140, 420, 700, 940):
        line(xx, 800, xx - 60, 1024, 4, FLOOR_D)
    # sunrise the cat is ignoring, top-left
    for a in range(0, 360, 30):
        rad = math.radians(a)
        line(122 + 70 * math.cos(rad), 118 + 70 * math.sin(rad),
             122 + 100 * math.cos(rad), 118 + 100 * math.sin(rad), 12, SUN)
    outlined_ellipse(122, 118, 58, 58, SUN, ow=5)
    circle(102, 98, 15, (255, 228, 130))
    # a few sleepy stars still hanging around, top-right
    for sx, sy, sr in ((880, 96, 16), (958, 176, 12), (800, 60, 11)):
        polygon([(sx, sy - sr), (sx + sr * 0.32, sy - sr * 0.32),
                 (sx + sr, sy), (sx + sr * 0.32, sy + sr * 0.32),
                 (sx, sy + sr), (sx - sr * 0.32, sy + sr * 0.32),
                 (sx - sr, sy), (sx - sr * 0.32, sy - sr * 0.32)], WHITE)
    # rug
    outlined_ellipse(512, 902, 438, 96, TEAL, ow=5)
    ellipse(512, 902, 372, 72, TEAL_D)
    ellipse(512, 902, 300, 50, TEAL)


def clock():
    cx, cy, r = 500, 672, 200
    # buckling legs, feet slipping outward
    polyline([(420, 828), (388, 878), (330, 898)], 26, INK)
    polyline([(420, 828), (388, 878), (330, 898)], 16, RED_D)
    polyline([(584, 828), (622, 876), (686, 894)], 26, INK)
    polyline([(584, 828), (622, 876), (686, 894)], 16, RED_D)
    outlined_ellipse(318, 904, 44, 17, RED, ang=0.12, ow=5)
    outlined_ellipse(700, 900, 44, 17, RED, ang=-0.12, ow=5)
    # dust puffs at the slipping feet
    for px, py, pr in ((258, 892, 15), (230, 906, 10), (762, 888, 15),
                       (792, 902, 10)):
        ellipse(px, py, pr, pr * 0.72, (240, 220, 190))
    # body + face
    outlined_ellipse(cx, cy, r, r, RED, ow=7)
    ellipse(cx - 62, cy - 78, 92, 52, RED_D, ang=-0.6)
    outlined_ellipse(cx, cy, r - 34, r - 34, CREAM, ow=5)
    # tick marks (no numerals: no text in the picture)
    for i in range(12):
        a = math.radians(i * 30 - 90)
        big = i % 3 == 0
        r0, r1 = (r - 62, r - 42) if big else (r - 56, r - 44)
        line(cx + r0 * math.cos(a), cy + r0 * math.sin(a),
             cx + r1 * math.cos(a), cy + r1 * math.sin(a),
             11 if big else 7, INK)
    # hands thrown up in surrender / alarm: 7 o'clock-ish, both up
    line(cx, cy, cx - 58, cy - 96, 15, INK)
    line(cx, cy, cx + 92, cy - 62, 11, INK)
    # strained face: squeezed-shut eyes, wailing mouth
    polyline([(cx - 108, cy - 18), (cx - 78, cy - 2), (cx - 108, cy + 16)],
              13, INK)   # > eye
    polyline([(cx + 108, cy - 18), (cx + 78, cy - 2), (cx + 108, cy + 16)],
              13, INK)   # < eye
    line(cx - 116, cy - 44, cx - 66, cy - 30, 12, INK)   # brows
    line(cx + 116, cy - 44, cx + 66, cy - 30, 12, INK)
    outlined_ellipse(cx, cy + 78, 40, 52, (122, 44, 44), ow=6)  # open mouth
    ellipse(cx, cy + 104, 26, 20, PINK)                          # tongue
    circle(cx, cy, 15, RED)                                      # nose hub
    # stress blush
    ellipse(cx - 122, cy + 52, 26, 14, (248, 170, 140))
    ellipse(cx + 122, cy + 52, 26, 14, (248, 170, 140))
    # stick arms pushing up against the cat's belly with everything
    polyline([(318, 692), (206, 596), (220, 462)], 24, INK)
    polyline([(318, 692), (206, 596), (220, 462)], 14, RED_D)
    polyline([(684, 692), (798, 596), (784, 466)], 24, INK)
    polyline([(684, 692), (798, 596), (784, 466)], 14, RED_D)
    for hx, hy in ((222, 454), (782, 458)):  # flat pushing hands
        outlined_ellipse(hx, hy, 34, 17, GOLD, ow=5)
    # sweat flying off
    for sx, sy, sr, ang in ((168, 548, 15, -0.7), (140, 648, 12, -1.1),
                            (852, 560, 15, 0.7), (880, 652, 12, 1.1),
                            (196, 452, 11, -0.4), (824, 452, 11, 0.4)):
        teardrop(sx, sy, sr, SWEAT, ang)


def cat():
    # tail draped down the left side, tip curling, stripes
    tail = bezier((196, 420), (96, 560), (150, 742), 62, INK)
    bezier((196, 420), (96, 560), (150, 742), 48, CAT)
    for t in (0.35, 0.55, 0.75):
        i = int(t * (len(tail) - 1))
        x, y = tail[i]
        line(x - 20, y - 6, x + 20, y + 8, 15, CAT_D)
    outlined_ellipse(158, 752, 34, 26, CAT_L, ang=0.5, ow=5)  # tail tip
    # hind foot kicked up in the air, top-left: deeply unbothered
    polyline([(286, 338), (228, 262)], 74, INK)
    polyline([(286, 338), (228, 262)], 58, CAT)
    outlined_ellipse(214, 238, 52, 62, CAT, ang=-0.35, ow=6)
    ellipse(214, 250, 30, 36, PINK, ang=-0.35)                  # main pad
    for tx, ty in ((174, 192), (214, 178), (254, 192)):
        circle(tx, ty, 15, PINK)                                # toe beans
    # the great loaf of a body, sagging over the clock
    outlined_ellipse(500, 365, 342, 160, CAT, ang=-0.03, ow=7)
    ellipse(430, 296, 190, 54, CAT_L, ang=-0.05)                # back highlight
    # belly sagging down over the clock's top
    outlined_ellipse(500, 460, 196, 64, (255, 216, 172), ow=5)
    arc(500, 468, 13, math.radians(-40), math.radians(300), 6, CAT_D)
    # back stripes
    for sx, sy in ((306, 282), (402, 258), (500, 250), (598, 258), (690, 284)):
        line(sx, sy - 20, sx, sy + 26, 19, CAT_D)
    # front paws dangling limp either side of the clock
    for px, py, ang in ((312, 624, 0.10), (692, 624, -0.10)):
        polyline([(px + (18 if px < 500 else -18), 486), (px, py - 40)],
                 76, INK)
        polyline([(px + (18 if px < 500 else -18), 486), (px, py - 40)],
                 60, CAT)
        outlined_ellipse(px, py, 42, 52, CAT, ang=ang, ow=6)
        for tx in (-20, 0, 20):  # toe lines
            line(px + tx, py + 26, px + tx, py + 46, 7, CAT_D)
    # head lolling off the right side, tilted, utterly gone
    hx, hy = 792, 392
    outlined_polygon([(hx - 104, hy - 74), (hx - 118, hy - 168),
                      (hx - 28, hy - 116)], CAT, ow=6)          # ear L
    outlined_polygon([(hx + 66, hy - 104), (hx + 122, hy - 176),
                      (hx + 122, hy - 62)], CAT, ow=6)          # ear R
    polygon([(hx - 92, hy - 92), (hx - 100, hy - 142), (hx - 48, hy - 108)],
            PINK)
    polygon([(hx + 84, hy - 100), (hx + 110, hy - 146), (hx + 108, hy - 82)],
            PINK)
    outlined_ellipse(hx, hy, 138, 122, CAT, ang=0.16, ow=7)
    ellipse(hx - 40, hy - 58, 74, 40, CAT_L, ang=0.16)
    for sx in (-52, 0, 52):  # forehead stripes
        line(hx + sx, hy - 102, hx + sx + 5, hy - 70, 15, CAT_D)
    # muzzle + blissful face
    ellipse(hx + 8, hy + 52, 78, 52, CREAM, ang=0.1)
    arc(hx - 62, hy - 6, 30, math.radians(15), math.radians(165), 11, INK)
    arc(hx + 66, hy - 2, 30, math.radians(15), math.radians(165), 11, INK)
    outlined_polygon([(hx - 16, hy + 34), (hx + 30, hy + 34),
                      (hx + 7, hy + 56)], PINK, ow=4)          # nose
    arc(hx - 22, hy + 52, 30, math.radians(20), math.radians(150), 9, INK)
    arc(hx + 38, hy + 52, 30, math.radians(30), math.radians(160), 9, INK)
    # tongue lolling out of the side of the mouth
    outlined_ellipse(hx + 66, hy + 96, 24, 40, PINK, ang=-0.35, ow=5)
    line(hx + 58, hy + 72, hx + 74, hy + 122, 6, (222, 100, 112))
    ellipse(hx - 96, hy + 40, 28, 16, (248, 170, 140))          # blush
    # whiskers, drooping
    for wy, tilt in ((30, 14), (52, 26), (74, 40)):
        line(hx - 70, hy + wy, hx - 168, hy + wy + tilt, 6, INK)
        line(hx + 84, hy + wy, hx + 178, hy + wy + tilt - 8, 6, INK)
    # snore bubble growing at the nose + a drool drop
    circle(hx + 88, hy + 4, 12, (196, 228, 246))
    circle(hx + 126, hy - 32, 20, (196, 228, 246))
    circle(hx + 168, hy - 78, 30, (196, 228, 246))
    circle(hx + 156, hy - 90, 10, WHITE)
    teardrop(hx + 96, hy + 138, 11, SWEAT, 0.15)


def bells():
    """Twin bells squished out sideways from under the cat, ringing hard."""
    for bx, by, ang, side in ((246, 514, -0.7, -1), (760, 550, 0.7, 1)):
        line(bx - side * 66, by + 42, bx - side * 18, by + 14, 15, INK)
        outlined_ellipse(bx, by, 64, 46, GOLD, ang=ang, ow=6)
        ellipse(bx - 14, by - 13, 28, 15, (255, 220, 120), ang=ang)
        circle(bx + side * 8, by - 34, 13, GOLD_D)  # hammer knob
    for rr in (92, 124):
        arc(246, 514, rr, math.radians(138), math.radians(228), 10, INK)
        arc(760, 550, rr, math.radians(-48), math.radians(42), 10, INK)
    # shake lines beside the clock body
    for sx, sy in ((272, 716), (262, 772), (734, 716), (744, 772)):
        line(sx - 16, sy, sx + 16, sy - 12, 9, INK)


def write_png(path):
    raw = bytearray()
    for y in range(W):
        raw.append(0)
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(SS):
                base = ((y * SS + dy) * S + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    acc[0] += buf[i]
                    acc[1] += buf[i + 1]
                    acc[2] += buf[i + 2]
            n = SS * SS
            raw += bytes((acc[0] // n, acc[1] // n, acc[2] // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    background()
    ellipse(512, 912, 330, 42, (38, 100, 104))  # ground shadow
    clock()
    cat()
    bells()
    out = os.environ.get("OUTPUT_PATH") or os.path.join(
        os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
    write_png(out)


if __name__ == "__main__":
    main()
