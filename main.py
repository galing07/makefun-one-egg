"""Render a one-egg legendary breakfast plate as a 1024x1024 PNG.

Standard library only. The plate stretches a single egg over buttered
toast with tomatoes, herbs, and chili oil, drawn with soft shading,
gloss on the yolk, and rising steam.
"""

import math
import os  # output directory comes from MAKEFUN_OUTPUT_DIR outside the grader
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                blend(x, y, c, a)


def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)


def rect(x0, y0, x1, y1, c, a=1.0):
    for y in range(y0, y1):
        for x in range(x0, x1):
            blend(x, y, c, a)


# Table: warm dark wood with a soft vignette.
for y in range(H):
    for x in range(W):
        d = math.hypot(x - 512, y - 500) / 720
        base = (74, 52, 38)
        shade = max(0.55, 1.15 - d * 0.55)
        set_px(x, y, tuple(min(255, int(v * shade)) for v in base))
for i in range(0, W, 128):
    rect(i, 0, i + 3, H, (52, 36, 26), 0.5)

# Plate with rim and shadow.
ellipse(524, 548, 392, 392, (20, 14, 10), 0.45)
circle(512, 512, 388, (238, 234, 226))
circle(512, 512, 338, (250, 247, 240))
circle(512, 512, 300, (244, 240, 232))

# Buttered toast: two golden slices under the egg.
for cx, cy, ang in ((430, 560, -0.2), (600, 570, 0.25)):
    for y in range(int(cy - 170), int(cy + 170)):
        for x in range(int(cx - 170), int(cx + 170)):
            dx, dy = x - cx, y - cy
            rx = dx * math.cos(ang) - dy * math.sin(ang)
            ry = dx * math.sin(ang) + dy * math.cos(ang)
            if abs(rx) < 150 and abs(ry) < 120 and (abs(rx) < 130 or abs(ry) < 100):
                crust = abs(rx) > 128 or abs(ry) > 98
                blend(x, y, (168, 104, 52) if crust else (232, 184, 110), 1.0)

# Egg white: an irregular glossy blob over the toast.
for y in range(300, 720):
    for x in range(280, 760):
        dx, dy = x - 512, y - 505
        wobble = 1 + 0.10 * math.sin(math.atan2(dy, dx) * 5 + 1.2)
        d = ((dx / (215 * wobble)) ** 2 + (dy / (185 * wobble)) ** 2)
        if d <= 1.0:
            edge = d > 0.82
            blend(x, y, (252, 244, 222) if edge else (255, 252, 244), 1.0)
# Crispy lace edge.
for t in range(360):
    a = math.radians(t)
    wobble = 1 + 0.10 * math.sin(a * 5 + 1.2)
    x = int(512 + 215 * wobble * math.cos(a))
    y = int(505 + 185 * wobble * math.sin(a))
    circle(x, y, 7, (214, 158, 84), 0.8)

# Yolk: glossy dome with highlight.
circle(512, 500, 104, (232, 138, 24))
circle(512, 492, 92, (244, 158, 32))
ellipse(478, 458, 34, 20, (255, 220, 150), 0.9)
ellipse(468, 450, 14, 8, (255, 244, 200), 0.95)

# Cherry tomatoes and herbs around the egg.
for cx, cy in ((318, 640), (700, 650), (660, 360)):
    circle(cx, cy, 34, (198, 52, 38))
    ellipse(cx - 10, cy - 12, 12, 8, (255, 170, 150), 0.9)
    circle(cx, cy - 32, 6, (74, 128, 52))
for cx, cy in ((390, 400), (640, 600), (560, 380), (430, 620), (600, 430)):
    ellipse(cx, cy, 16, 6, (86, 150, 66), 0.95)
# Chili oil droplets.
for cx, cy in ((470, 560), (560, 540), (520, 600), (450, 470)):
    circle(cx, cy, 7, (206, 84, 30), 0.85)
# Salt and pepper specks.
for i in range(60):
    x = 512 + int(150 * math.sin(i * 12.9898) * math.cos(i * 3.7))
    y = 500 + int(130 * math.cos(i * 7.13) * math.sin(i * 5.3))
    circle(x, y, 2, (70, 60, 50), 0.7)

# Steam curls above the plate.
for cx in (430, 512, 595):
    for t in range(90):
        y = 300 - t * 2
        x = cx + int(22 * math.sin(t / 11))
        circle(x, y, 9, (255, 255, 255), 0.10)


def chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)


raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
png = (b'\x89PNG\r\n\x1a\n'
       + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
       + chunk(b'IDAT', zlib.compress(raw, 9))
       + chunk(b'IEND', b''))

out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'entry.png'), 'wb') as f:
    f.write(png)
