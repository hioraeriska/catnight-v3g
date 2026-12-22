#!/usr/bin/env python3
"""Register Three, 3 A.M. - a tired tabby cashier, drawn with stdlib only."""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
rows = [bytearray(W * 3) for _ in range(H)]


def px(c):
    return bytes(c)


def span(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    rows[y][x0 * 3:(x1 + 1) * 3] = px(c) * (x1 - x0 + 1)


def rect(x, y, w, h, c):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, x * S, (x + w) * S - 1, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = ((yy / S) - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, (cx - dx) * S, (cx + dx) * S, c)


def ring(cx, cy, rx, ry, thick, c):
    ellipse(cx, cy, rx, ry, c)
    return (cx, cy, rx - thick, ry - thick)


def poly(points, c):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]; x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i] * S, xs[i + 1] * S, c)


def line(x1, y1, x2, y2, thick, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, thick / 2, thick / 2, c)


def arc(cx, cy, rx, ry, a0, a1, thick, c):
    steps = 90
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], thick, c)
        prev = p


FONT = {
    '3': ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    ':': ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    '0': ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    ' ': ["00000"] * 7,
}


def text(s, x, y, size, c):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(cx + gx * size, y + gy * size, size, size, c)
        cx += size * 6


# palette
INK = (38, 32, 48); WALL = (24, 62, 78); WALL2 = (18, 46, 62)
CREAM = (255, 238, 205); ORANGE = (238, 150, 64); ORANGE_D = (196, 104, 38)
PINK = (244, 150, 160); TEAL = (20, 160, 158); TEAL_D = (12, 110, 116)
RED = (226, 62, 72); YELLOW = (255, 205, 72); GREEN = (96, 196, 110)
BLUE = (84, 150, 230); PURPLE = (150, 110, 220); WHITE = (250, 250, 246)
GREY = (150, 158, 170); DARK = (30, 34, 46); BROWN = (120, 76, 48)

# ---- background wall with a soft vertical falloff ----
for y in range(1024):
    t = y / 1024
    c = tuple(int(WALL[i] + (WALL2[i] - WALL[i]) * t) for i in range(3))
    rect(0, y, 1024, 1, c)

# ---- snack shelves, left and right ----
snack_cols = [RED, YELLOW, GREEN, BLUE, PURPLE, (244, 130, 60), TEAL, PINK]
for side_x in (18, 826):
    for shelf in range(3):
        sy = 250 + shelf * 150
        rect(side_x, sy + 96, 180, 12, BROWN)
        for i in range(4):
            sx = side_x + 8 + i * 44
            col = snack_cols[(i + shelf * 3 + (0 if side_x < 400 else 2)) % 8]
            rect(sx, sy + 18, 36, 78, col)
            rect(sx, sy + 18, 36, 14, WHITE)
            ellipse(sx + 18, sy + 58, 11, 14, CREAM)
            ellipse(sx + 18, sy + 58, 6, 8, col)

# ---- night window, top right ----
rect(742, 36, 246, 176, DARK)
rect(742, 36, 246, 10, TEAL_D); rect(742, 202, 246, 10, TEAL_D)
rect(742, 36, 10, 176, TEAL_D); rect(978, 36, 10, 176, TEAL_D)
rect(860, 36, 8, 176, TEAL_D)
ellipse(918, 92, 34, 34, (255, 240, 180))
ellipse(902, 84, 30, 30, DARK)
for sx, sy in [(782, 70), (820, 120), (790, 165), (940, 160), (838, 60)]:
    ellipse(sx, sy, 4, 4, WHITE)
# neon paw sign in the window
ellipse(800, 150, 17, 14, (255, 110, 190))
for dx, dy in [(-24, -16), (-8, -24), (9, -24), (24, -15)]:
    ellipse(800 + dx, 150 + dy, 7, 9, (255, 110, 190))

# ---- wall clock reading three ----
ellipse(128, 122, 78, 78, WHITE)
ellipse(128, 122, 78, 78, WHITE)
arc(128, 122, 72, 72, 0, 360, 8, TEAL_D)
for a in range(0, 360, 30):
    r = math.radians(a)
    ellipse(128 + 58 * math.cos(r), 122 + 58 * math.sin(r), 4, 4, INK)
line(128, 122, 128, 74, 9, INK)          # minute hand up
line(128, 122, 172, 122, 11, RED)        # hour hand at three
ellipse(128, 122, 9, 9, INK)
text("3:00", 78, 222, 7, YELLOW)

# hanging lamp glow over the till
line(512, 0, 512, 58, 6, INK)
poly([(452, 108), (572, 108), (540, 56), (484, 56)], YELLOW)
ellipse(512, 112, 62, 14, (255, 226, 140))

# ---- the cat: body in a vest first, head over it ----
ellipse(512, 790, 265, 215, ORANGE)                    # torso
poly([(330, 640), (512, 860), (694, 640), (730, 1024), (294, 1024)], TEAL)
poly([(430, 660), (512, 830), (594, 660), (560, 630), (464, 630)], CREAM)
poly([(496, 680), (528, 680), (540, 800), (512, 845), (484, 800)], RED)  # tie
ellipse(512, 672, 20, 16, (190, 40, 56))
# name tag with a paw
rect(330, 688, 96, 58, WHITE)
arc(378, 717, 46, 27, 0, 360, 5, GREY)
ellipse(378, 724, 15, 12, PINK)
for dx, dy in [(-20, -13), (-7, -19), (7, -19), (20, -12)]:
    ellipse(378 + dx, 724 + dy, 6, 8, PINK)

# ears
poly([(300, 300), (268, 118), (432, 196)], ORANGE)
poly([(724, 300), (756, 118), (592, 196)], ORANGE)
poly([(312, 272), (296, 166), (396, 212)], PINK)
poly([(712, 272), (728, 166), (628, 212)], PINK)

# huge tired head
ellipse(512, 428, 302, 262, ORANGE)
ellipse(512, 500, 250, 190, (244, 168, 88))
# tabby stripes on the forehead and cheeks
for dx, ln in [(-120, 66), (-60, 88), (0, 96), (60, 88), (120, 66)]:
    line(512 + dx, 196, 512 + dx * 0.82, 196 + ln, 17, ORANGE_D)
for sx, sy, ex, ey in [(232, 430, 310, 448), (240, 492, 314, 496),
                       (792, 430, 714, 448), (784, 492, 710, 496)]:
    line(sx, sy, ex, ey, 15, ORANGE_D)

# muzzle
ellipse(512, 548, 150, 96, CREAM)
ellipse(512, 516, 30, 20, PINK)                        # nose
line(512, 534, 512, 556, 6, INK)
arc(486, 548, 27, 18, 15, 150, 6, INK)                 # flat, unimpressed
arc(538, 548, 27, 18, 30, 165, 6, INK)
for sx, sy, ex, ey in [(392, 530, 268, 506), (392, 556, 272, 562),
                       (632, 530, 756, 506), (632, 556, 752, 562)]:
    line(sx, sy, ex, ey, 5, (255, 252, 240))

# half-lidded eyes, slid sideways toward the fish
for ex in (408, 616):
    ellipse(ex, 428, 62, 52, WHITE)
    ellipse(ex + 26, 440, 27, 34, (52, 120, 74))       # iris, looking right
    ellipse(ex + 30, 440, 12, 26, INK)                 # pupil
    ellipse(ex + 20, 424, 8, 8, WHITE)                 # glint
    # heavy lid drooping over the top half
    ellipse(ex, 398, 66, 48, ORANGE)
    rect(ex - 66, 398, 132, 42, ORANGE)
    arc(ex, 428, 63, 53, 180, 360, 8, ORANGE_D)
    line(ex - 58, 440, ex + 58, 440, 7, INK)           # lid line
    arc(ex, 492, 44, 20, 20, 160, 6, ORANGE_D)         # eye bag
# one raised, sceptical brow
arc(616, 352, 58, 26, 195, 340, 11, ORANGE_D)
arc(408, 362, 58, 26, 200, 335, 11, ORANGE_D)

# staff visor
ellipse(512, 244, 214, 76, TEAL)
ellipse(512, 284, 248, 36, TEAL_D)                     # brim
ellipse(512, 276, 248, 33, TEAL)
ellipse(512, 232, 34, 26, YELLOW)                      # badge on the visor
ellipse(512, 238, 13, 10, TEAL_D)
for dx, dy in [(-17, -11), (-6, -16), (6, -16), (17, -10)]:
    ellipse(512 + dx, 238 + dy, 5, 6, TEAL_D)

# sleepy Zzz drifting up
text("Z", 756, 268, 8, (170, 210, 255))
text("Z", 796, 222, 11, (200, 228, 255))

# ---- counter ----
rect(0, 806, 1024, 218, (96, 64, 92))
rect(0, 806, 1024, 26, (140, 100, 130))
rect(0, 832, 1024, 8, (70, 46, 72))
for i in range(6):
    rect(60 + i * 165, 880, 110, 96, (112, 78, 108))

# till with a fish on its screen, left
rect(96, 668, 210, 140, DARK)
rect(116, 686, 170, 84, (150, 230, 200))
ellipse(196, 728, 44, 24, BLUE)
poly([(238, 728), (272, 706), (272, 750)], BLUE)
ellipse(172, 720, 6, 6, WHITE)
rect(116, 782, 170, 14, GREY)
for i in range(5):
    rect(122 + i * 34, 784, 24, 10, YELLOW if i % 2 else WHITE)
rect(80, 800, 244, 18, INK)

# coffee, going cold
poly([(356, 742), (424, 742), (414, 824), (366, 824)], WHITE)
rect(356, 742, 68, 16, RED)
arc(430, 782, 22, 26, -80, 80, 9, WHITE)
ellipse(390, 786, 15, 12, PINK)
line(378, 734, 370, 712, 5, (210, 225, 235)); line(370, 712, 382, 694, 5, (210, 225, 235))
line(404, 734, 396, 712, 5, (210, 225, 235)); line(396, 712, 408, 694, 5, (210, 225, 235))

# ---- the oversized fish on the scanner, right ----
ellipse(742, 800, 168, 58, (120, 190, 235))            # scanner glass glow
rect(596, 792, 292, 34, DARK)
rect(612, 798, 260, 20, (90, 200, 230))
ellipse(742, 742, 150, 74, (96, 168, 226))             # fish body
ellipse(712, 758, 112, 52, (160, 212, 246))
poly([(878, 742), (962, 676), (962, 808)], (70, 140, 205))   # tail
arc(668, 742, 40, 58, -70, 70, 8, (70, 140, 205))      # gill
ellipse(652, 706, 15, 15, WHITE)
ellipse(648, 708, 8, 8, INK)                           # fish eye, also tired
arc(612, 762, 22, 14, 20, 160, 6, INK)
for fx in (716, 762, 808):                             # scales
    arc(fx, 716, 26, 30, 200, 340, 6, (70, 140, 205))
    arc(fx + 22, 752, 26, 30, 200, 340, 6, (70, 140, 205))
poly([(720, 800), (772, 800), (746, 838)], (70, 140, 205))   # fin
# barcode sticker on the fish
rect(782, 700, 62, 42, WHITE)
bx = 788
for wd in (3, 6, 2, 5, 3, 7, 2, 4, 6, 3):
    rect(bx, 706, wd, 30, INK)
    bx += wd + 4

# red scanner lasers fanning over the fish
for tx in (640, 712, 784, 856):
    line(742, 812, tx, 690, 5, RED)
ellipse(742, 812, 16, 10, RED)

# the paw, flat on the scanner like it has done this for years
ellipse(560, 760, 92, 58, ORANGE)                      # forearm
for dx in (-46, 0, 46):
    line(560 + dx, 716, 560 + dx, 748, 13, ORANGE_D)
ellipse(636, 792, 76, 46, ORANGE)                      # paw
ellipse(636, 806, 44, 26, PINK)                        # pad
for dx in (-48, -16, 16, 48):
    ellipse(636 + dx, 762, 15, 17, ORANGE)
    ellipse(636 + dx, 766, 8, 9, PINK)

# BEEP starburst at the scanner
cx, cy = 902, 596
star = []
for i in range(16):
    a = math.pi * i / 8
    r = 92 if i % 2 == 0 else 52
    star.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.82))
poly(star, YELLOW)
text("BEEP!", cx - 70, cy - 14, 4, RED)

# striped tail curling round the counter front
arc(884, 946, 118, 74, 180, 430, 44, ORANGE)
for a in range(200, 421, 36):
    r = math.radians(a)
    x1 = 884 + 96 * math.cos(r); y1 = 946 + 54 * math.sin(r)
    x2 = 884 + 140 * math.cos(r); y2 = 946 + 94 * math.sin(r)
    line(x1, y1, x2, y2, 15, ORANGE_D)
ellipse(986, 884, 30, 30, CREAM)

# ---- downsample 2x and write a deterministic PNG ----
out_rows = []
for y in range(1024):
    top, bot = rows[2 * y], rows[2 * y + 1]
    line_b = bytearray(1024 * 3)
    for x in range(1024):
        i, j = x * 6, x * 3
        line_b[j] = (top[i] + top[i + 3] + bot[i] + bot[i + 3]) // 4
        line_b[j + 1] = (top[i + 1] + top[i + 4] + bot[i + 1] + bot[i + 4]) // 4
        line_b[j + 2] = (top[i + 2] + top[i + 5] + bot[i + 2] + bot[i + 5]) // 4
    out_rows.append(bytes(line_b))

raw = b''.join(b'\x00' + r for r in out_rows)


def chunk(kind, data):
    return (struct.pack('>I', len(data)) + kind + data
            + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff))


png = (b'\x89PNG\r\n\x1a\n'
       + chunk(b'IHDR', struct.pack('>IIBBBBB', 1024, 1024, 8, 2, 0, 0, 0))
       + chunk(b'IDAT', zlib.compress(raw, 9))
       + chunk(b'IEND', b''))

dest_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
os.makedirs(dest_dir, exist_ok=True)
with open(os.path.join(dest_dir, 'entry.png'), 'wb') as fh:
    fh.write(png)
print('entry.png', len(png), 'bytes')
