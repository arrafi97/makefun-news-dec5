#!/usr/bin/env python3
"""Render the make.fun news-image-20261205 entry: Saturday 5 December 2026.

One 1024x1024 broadsheet ("THE WORLD IN ONE DAY") drawn with PIL only.
Two layouts: A = "One Day, One Hero" (one giant hero + 12 medium cards),
B = broadsheet (3 heroes + 10 medium cards). Usage: python3 render.py A|B out.png
All facts from hidden_files/news05dec-facts/FACTS.md Run 7 (6 Dec 00:30 UTC),
BTC close refreshed to the final daily candle (Run 11, 6 Dec 16:00 UTC).
Deterministic: fixed colours, fixed geometry, no randomness, no timestamps.
"""
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1024

# ---- palette ----
PAPER = (247, 242, 231)
PAPER2 = (238, 232, 214)
NAVY = (22, 35, 63)
NAVY2 = (30, 48, 84)
RED = (178, 34, 34)
DARKRED = (139, 22, 22)
GOLD = (201, 162, 39)
INK = (28, 28, 28)
GREY = (96, 96, 96)
LGREY = (190, 186, 172)
CARD = (255, 253, 247)
GREEN = (30, 125, 50)
AMBER = (176, 124, 8)
PURPLE = (106, 63, 160)
STEEL = (70, 90, 110)
SKY = (135, 178, 205)
NIGHT = (18, 28, 52)
SAND = (214, 186, 138)
SEA = (64, 110, 148)

FDIR = "/usr/share/fonts/truetype/dejavu/"


def F(name, size):
    return ImageFont.truetype(FDIR + name, size)


SERIF_B = lambda s: F("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: F("DejaVuSerif.ttf", s)
SANS = lambda s: F("DejaVuSans.ttf", s)
SANS_B = lambda s: F("DejaVuSans-Bold.ttf", s)

# ---- text bookkeeping: every drawn text box is recorded, overlaps checked ----
BOXES = []


def wrap(d, text, fnt, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text(d, x, y, s, fnt, fill, anchor="la", track=True, maxw=None, spacing=1):
    """Draw (possibly wrapped) text; record its bbox for the overlap check."""
    if maxw is not None:
        lines = wrap(d, s, fnt, maxw)
        yy = y
        for ln in lines:
            d.text((x, yy), ln, font=fnt, fill=fill, anchor=anchor)
            if track:
                b = d.textbbox((x, yy), ln, font=fnt, anchor=anchor)
                BOXES.append(b)
            yy += fnt.size + spacing
        return yy
    d.text((x, y), s, font=fnt, fill=fill, anchor=anchor)
    if track:
        b = d.textbbox((x, y), s, font=fnt, anchor=anchor)
        BOXES.append(b)
    return y + fnt.size


def text_c(d, cx, y, s, fnt, fill):
    return text(d, cx, y, s, fnt, fill, anchor="ma")


def rrect(d, box, rad, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=width)


def card(d, box, fill=CARD, outline=(200, 192, 172)):
    rrect(d, box, 3, fill=fill, outline=outline, width=1)


def badge(d, x, y, s, color, fnt=None, right=None):
    """Small status badge; x = left edge unless right= given (right edge)."""
    fnt = fnt or SANS_B(10)
    tw = d.textlength(s, font=fnt)
    pad = 6
    if right is not None:
        x = right - int(tw) - 2 * pad
    rrect(d, [x, y, x + int(tw) + 2 * pad, y + 16], 3, fill=color)
    d.text((x + pad, y + 3), s, font=fnt, fill=(255, 255, 255))
    return x + int(tw) + 2 * pad


BADGE_COLORS = {"CONFIRMED": GREEN, "OFFICIAL": NAVY2, "REPORTED": AMBER,
                "CLAIM": (120, 60, 60), "TODAY": PURPLE}


def num_badge(d, x, y, n, r=11):
    """Red numbered disc for story numbers."""
    d.ellipse([x - r, y - r, x + r, y + r], fill=RED, outline=(255, 255, 255), width=2)
    fnt = SANS_B(13 if n < 10 else 11)
    d.text((x, y), str(n), font=fnt, fill=(255, 255, 255), anchor="mm")


def vgrad(d, box, top, bottom):
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    for i in range(h):
        t = i / h
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


# ---- tiny scene helpers ----
def skyline(d, box, color, lit, windows=True):
    """City silhouette: row of dark buildings with lit windows."""
    x0, y0, x1, y1 = box
    import math
    n = 9
    bw = (x1 - x0) / n
    for i in range(n):
        bh = (y1 - y0) * (0.45 + 0.55 * abs(math.sin(i * 2.7 + 1.3)))
        bx0 = x0 + i * bw + 1
        bx1 = x0 + (i + 1) * bw - 1
        d.rectangle([bx0, y1 - bh, bx1, y1], fill=color)
        if windows:
            for wy in range(int(y1 - bh) + 4, y1 - 3, 7):
                for wx in range(int(bx0) + 3, int(bx1) - 3, 7):
                    if (wx * 7 + wy * 13) % 5 < 2:
                        d.rectangle([wx, wy, wx + 2, wy + 3], fill=lit)


def flames(d, cx, base, h, w=26):
    """Stylised flame cluster."""
    for k, (dx, fh, col) in enumerate([(-w // 2, h * 0.7, (230, 120, 30)),
                                       (0, h, (245, 180, 40)),
                                       (w // 2, h * 0.6, (220, 90, 25))]):
        d.polygon([(cx + dx - w // 3, base), (cx + dx, base - fh),
                   (cx + dx + w // 3, base)], fill=col)


def smoke(d, cx, cy, r, col=(90, 90, 95)):
    for dx, dy, rr in [(-r, -r // 2, r // 2), (0, -r, int(r * 0.65)),
                       (r, -r // 2, r // 2), (0, -int(r * 1.6), int(r * 0.5))]:
        d.ellipse([cx + dx - rr, cy + dy - rr, cx + dx + rr, cy + dy + rr], fill=col)


def sea(d, box, base=SEA):
    x0, y0, x1, y1 = box
    vgrad(d, box, (110, 160, 195), (50, 95, 135))
    for yy in range(y0 + 8, y1, 12):
        d.line([(x0 + 6, yy), (x1 - 6, yy)], fill=(200, 220, 235), width=1)


def jet(d, cx, cy, s, col=(30, 30, 36)):
    """Simple fighter-jet silhouette, nose to the right."""
    pts = [(cx - s, cy), (cx - s * 0.4, cy - s * 0.28), (cx + s * 0.5, cy - s * 0.12),
           (cx + s, cy), (cx + s * 0.5, cy + s * 0.12), (cx - s * 0.4, cy + s * 0.28)]
    d.polygon(pts, fill=col)
    d.polygon([(cx - s * 0.1, cy - s * 0.12), (cx - s * 0.55, cy - s * 0.75),
               (cx - s * 0.25, cy - s * 0.1)], fill=col)
    d.polygon([(cx - s * 0.1, cy + s * 0.12), (cx - s * 0.55, cy + s * 0.75),
               (cx - s * 0.25, cy + s * 0.1)], fill=col)


def flag_us(d, x, y, w, h, half=False):
    """Small US flag; half=True draws it lowered on its pole."""
    pole_h = h + 26
    d.line([(x, y), (x, y + pole_h)], fill=(60, 60, 60), width=2)
    fy = y if not half else y + 12
    for i in range(7):
        col = RED if i % 2 == 0 else (255, 255, 255)
        d.rectangle([x, fy + i * h // 7, x + w, fy + (i + 1) * h // 7], fill=col)
    d.rectangle([x, fy, x + w * 0.42, fy + h * 4 // 7], fill=NAVY)
    for r in range(4):
        for c in range(5):
            d.ellipse([x + 3 + c * 7, fy + 3 + r * 6, x + 6 + c * 7, fy + 6 + r * 6],
                      fill=(255, 255, 255))

# ---- the 13 drawn scenes (each draws inside box, scaled to it) ----
def sc_ukraine(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (16, 24, 48), (52, 44, 66))
    d.ellipse([x1 - 52, y0 + 8, x1 - 22, y0 + 38], fill=(232, 214, 170))
    skyline(d, [x0, y0 + 34, x1, y1], (24, 26, 40), (245, 200, 90))
    flames(d, x0 + (x1 - x0) * 0.32, y1 - 6, 42)
    flames(d, x0 + (x1 - x0) * 0.72, y1 - 6, 30)
    smoke(d, x0 + (x1 - x0) * 0.32, y0 + 30, 16, (70, 70, 78))
    smoke(d, x0 + (x1 - x0) * 0.72, y0 + 38, 12, (70, 70, 78))
    for i in range(5):  # missile trails
        mx = x0 + 14 + i * 22
        d.line([(mx, y0 + 6), (mx + 10, y0 + 26)], fill=(255, 220, 150), width=2)
        d.ellipse([mx + 8, y0 + 24, mx + 12, y0 + 28], fill=(255, 240, 200))


def sc_rekodiq(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (238, 205, 150), (214, 186, 138))
    d.ellipse([x1 - 46, y0 + 8, x1 - 18, y0 + 36], fill=(245, 200, 90))
    d.polygon([(x0, y1 - 46), (x0 + 60, y0 + 26), (x0 + 120, y1 - 46)], fill=(150, 110, 70))
    d.polygon([(x0 + 90, y1 - 46), (x0 + 170, y0 + 12), (x0 + 250, y1 - 46)], fill=(170, 128, 84))
    d.rectangle([x0, y1 - 46, x1, y1], fill=(196, 164, 116))
    for i in range(4):  # mine camp containers / tents
        cx = x0 + 22 + i * 46
        d.rectangle([cx, y1 - 34, cx + 34, y1 - 14], fill=(120, 96, 66))
        d.polygon([(cx + 38, y1 - 14), (cx + 55, y1 - 34), (cx + 72, y1 - 14)], fill=(232, 226, 208))
    smoke(d, x0 + (x1 - x0) * 0.78, y0 + 34, 15, (60, 58, 55))
    flames(d, x0 + (x1 - x0) * 0.78, y1 - 46, 26)


def sc_forthood(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (205, 190, 165), (150, 135, 110))
    d.rectangle([x0 + 26, y0 + 34, x1 - 90, y1 - 30], fill=(120, 108, 92))
    d.polygon([(x0 + 26, y0 + 34), (x0 + (x1 - x0 - 116) // 2 + 26, y0 + 12),
               (x1 - 90, y0 + 34)], fill=(90, 80, 68))
    for i in range(4):
        wx = x0 + 44 + i * 26
        d.rectangle([wx, y0 + 52, wx + 14, y0 + 76], fill=(40, 40, 48))
    flag_us(d, x1 - 72, y0 + 10, 52, 30, half=True)
    for i in range(13):  # 13 candles for the 13 killed in 2009
        cx = x0 + 16 + i * ((x1 - x0 - 32) // 13)
        d.rectangle([cx, y1 - 26, cx + 5, y1 - 10], fill=(240, 236, 220))
        d.ellipse([cx + 1, y1 - 32, cx + 4, y1 - 26], fill=(245, 180, 60))


def sc_f16(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (120, 165, 200), (170, 200, 220))
    sea(d, [x0, y0 + 52, x1, y1])
    d.ellipse([x1 - 50, y0 + 6, x1 - 20, y0 + 36], fill=(250, 210, 110))
    jet(d, x0 + (x1 - x0) * 0.42, y0 + 30, 34)
    d.line([(x0 + 10, y0 + 44), (x0 + (x1 - x0) * 0.42 - 30, y0 + 32)], fill=(240, 240, 240), width=2)
    d.arc([x0 + (x1 - x0) * 0.62, y0 + 8, x0 + (x1 - x0) * 0.62 + 44, y0 + 30],
          180, 360, fill=(250, 250, 250), width=3)
    d.line([(x0 + (x1 - x0) * 0.62 + 6, y0 + 30), (x0 + (x1 - x0) * 0.62 + 22, y0 + 46)],
           fill=(250, 250, 250), width=2)
    d.line([(x0 + (x1 - x0) * 0.62 + 38, y0 + 30), (x0 + (x1 - x0) * 0.62 + 22, y0 + 46)],
           fill=(250, 250, 250), width=2)
    bx = x0 + (x1 - x0) * 0.62 + 14
    d.polygon([(bx, y1 - 26), (bx + 34, y1 - 26), (bx + 28, y1 - 12), (bx + 6, y1 - 12)],
              fill=(245, 245, 240))
    d.rectangle([bx + 14, y1 - 38, bx + 18, y1 - 26], fill=(60, 60, 60))


def sc_gambia(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (150, 195, 225), (235, 225, 195))
    d.ellipse([x1 - 48, y0 + 8, x1 - 18, y0 + 38], fill=(250, 205, 95))
    for i in range(5):  # voters queuing
        vx = x0 + 18 + i * 26
        d.ellipse([vx, y1 - 52, vx + 12, y1 - 40], fill=(60, 50, 40))
        d.rectangle([vx - 1, y1 - 40, vx + 13, y1 - 12], fill=(90 + i * 20, 70, 120 - i * 12))
    d.rectangle([x0 + (x1 - x0) * 0.58, y1 - 44, x0 + (x1 - x0) * 0.58 + 52, y1 - 6],
                fill=(178, 34, 34))
    d.rectangle([x0 + (x1 - x0) * 0.58, y1 - 52, x0 + (x1 - x0) * 0.58 + 52, y1 - 44],
                fill=(240, 240, 240))
    d.rectangle([x0 + (x1 - x0) * 0.58 + 18, y1 - 62, x0 + (x1 - x0) * 0.58 + 34, y1 - 52],
                fill=(255, 255, 255), outline=(60, 60, 60))
    d.text((x0 + (x1 - x0) * 0.58 + 26, y1 - 60), "VOTE", font=SANS_B(9),
           fill=NAVY, anchor="ma")
    d.ellipse([x0 + (x1 - x0) * 0.84, y1 - 34, x0 + (x1 - x0) * 0.84 + 22, y1 - 12],
              fill=(30, 120, 60))


def sc_saudi(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (200, 170, 130), (235, 215, 180))
    sea(d, [x0, y0 + 58, x1, y1])
    d.rectangle([x0 + 14, y1 - 34, x1 - 14, y1 - 24], fill=(120, 110, 95))
    for i in range(3):
        d.rectangle([x0 + 22 + i * 30, y1 - 52, x0 + 40 + i * 30, y1 - 34], fill=(90, 85, 75))
    d.polygon([(x0 + (x1 - x0) * 0.62, y0 + 10), (x0 + (x1 - x0) * 0.62 + 8, y0 + 30),
               (x0 + (x1 - x0) * 0.62 + 16, y0 + 10), (x0 + (x1 - x0) * 0.62 + 24, y0 + 30),
               (x0 + (x1 - x0) * 0.62 + 32, y0 + 10)], fill=(240, 160, 40))
    d.ellipse([x0 + (x1 - x0) * 0.62 + 4, y0 + 4, x0 + (x1 - x0) * 0.62 + 30, y0 + 30],
              outline=(240, 160, 40), width=2)
    flames(d, x0 + (x1 - x0) * 0.3, y1 - 34, 22)


def sc_gaza(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (120, 130, 145), (160, 165, 170))
    for i in range(14):  # rain
        rx = x0 + 8 + i * 12
        d.line([(rx, y0 + 4), (rx - 5, y0 + 20)], fill=(200, 210, 220), width=1)
    d.rectangle([x0, y1 - 34, x1, y1], fill=(90, 130, 165))
    for i in range(4):  # flooded tents
        tx = x0 + 12 + i * 42
        d.polygon([(tx, y1 - 34), (tx + 18, y1 - 58), (tx + 36, y1 - 34)], fill=(235, 232, 220))
        d.line([(tx + 18, y1 - 58), (tx + 18, y1 - 34)], fill=(180, 175, 160), width=1)
        d.polygon([(tx + 4, y1 - 34), (tx + 18, y1 - 50), (tx + 32, y1 - 34)], fill=(190, 200, 210))


def sc_bitcoin(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(16, 24, 40))
    candles = [(0.10, 0.30, 0.42), (0.18, 0.22, 0.34), (0.26, 0.40, 0.52),
               (0.34, 0.55, 0.68), (0.44, 0.62, 0.74), (0.54, 0.72, 0.82),
               (0.64, 0.78, 0.88), (0.74, 0.60, 0.66), (0.84, 0.68, 0.76)]
    bw = (x1 - x0) / 11
    for i, (fx, tf, bf) in enumerate(candles):
        cx = x0 + (i + 1) * bw
        top = y0 + tf * (y1 - y0 - 16) + 6
        bot = y0 + bf * (y1 - y0 - 16) + 6
        col = (60, 200, 110) if i in (1, 7) else (220, 70, 60)
        d.line([(cx, top - 6), (cx, bot + 6)], fill=col, width=2)
        d.rectangle([cx - bw * 0.28, top, cx + bw * 0.28, bot], fill=col)
    d.ellipse([x1 - 46, y0 + 6, x1 - 12, y0 + 40], fill=(240, 180, 40))
    d.text((x1 - 29, y0 + 23), "B", font=SANS_B(20), fill=(16, 24, 40), anchor="mm")


def sc_doha(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (150, 190, 220), (240, 220, 185))
    d.ellipse([x1 - 48, y0 + 8, x1 - 18, y0 + 38], fill=(250, 205, 95))
    sea(d, [x0, y0 + 62, x1, y1])
    towers = [(0.08, 0.52), (0.22, 0.72), (0.38, 0.60), (0.52, 0.80),
              (0.68, 0.58), (0.82, 0.66)]
    for fx, fh in towers:
        tx = x0 + fx * (x1 - x0)
        d.rectangle([tx, y0 + 62 - fh * 52, tx + 20, y0 + 62], fill=(70, 90, 115))
        for wy in range(int(y0 + 62 - fh * 52) + 4, y0 + 58, 8):
            d.rectangle([tx + 3, wy, tx + 8, wy + 3], fill=(240, 220, 130))
            d.rectangle([tx + 12, wy, tx + 17, wy + 3], fill=(240, 220, 130))
    for i, col in enumerate([(178, 34, 34), (30, 125, 50), (22, 35, 63)]):
        fx = x0 + (x1 - x0) * (0.15 + i * 0.3)
        d.line([(fx, y0 + 62 - 66), (fx, y0 + 62 - 40)], fill=(60, 60, 60), width=2)
        d.polygon([(fx, y0 + 62 - 66), (fx + 18, y0 + 62 - 61), (fx, y0 + 62 - 56)], fill=col)


def sc_tianwen(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(8, 12, 28))
    for i in range(26):  # stars
        sx = x0 + (i * 37) % (x1 - x0 - 8) + 4
        sy = y0 + (i * 53) % (y1 - y0 - 8) + 4
        r = 1 if i % 3 else 2
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 255))
    ax, ay = x0 + (x1 - x0) * 0.62, y0 + (y1 - y0) * 0.55
    d.polygon([(ax - 42, ay + 8), (ax - 18, ay - 26), (ax + 10, ay - 30), (ax + 40, ay - 6),
               (ax + 26, ay + 18), (ax - 6, ay + 26)], fill=(150, 145, 135))
    d.polygon([(ax - 18, ay - 26), (ax + 10, ay - 30), (ax + 26, ay + 18), (ax - 6, ay + 26)],
              fill=(120, 115, 108))
    sx, sy = x0 + (x1 - x0) * 0.22, y0 + (y1 - y0) * 0.30
    d.rectangle([sx - 8, sy - 6, sx + 8, sy + 6], fill=(220, 220, 220))
    d.rectangle([sx - 30, sy - 3, sx - 8, sy + 3], fill=(40, 90, 180))
    d.rectangle([sx + 8, sy - 3, sx + 30, sy + 3], fill=(40, 90, 180))
    d.line([(sx + 8, sy + 2), (ax - 20, ay - 20)], fill=(240, 180, 40), width=2)
    d.ellipse([ax - 24, ay - 24, ax - 16, ay - 16], fill=(240, 180, 40))


def sc_spicejet(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (170, 205, 230), (225, 225, 220))
    d.rectangle([x0, y1 - 22, x1, y1], fill=(90, 90, 90))
    for i in range(6):
        d.rectangle([x0 + 10 + i * 30, y1 - 14, x0 + 24 + i * 30, y1 - 10], fill=(255, 255, 255))
    px, py = x0 + (x1 - x0) * 0.5, y1 - 34
    d.ellipse([px - 52, py - 10, px + 52, py + 10], fill=(230, 230, 230))
    d.polygon([(px + 40, py), (px + 72, py - 8), (px + 72, py + 2)], fill=(200, 60, 50))
    d.polygon([(px - 10, py - 8), (px + 6, py - 26), (px + 14, py - 8)], fill=(200, 60, 50))
    d.polygon([(px - 10, py + 8), (px + 6, py + 24), (px + 14, py + 8)], fill=(180, 50, 45))
    for i in range(4):
        d.rectangle([px - 40 + i * 14, py - 5, px - 32 + i * 14, py], fill=NAVY)
    d.line([(px - 62, py + 4), (px - 78, py + 18)], fill=(60, 60, 60), width=3)
    d.line([(px - 62, py + 4), (px - 74, py + 20)], fill=(60, 60, 60), width=3)


def sc_coromoto(d, box):
    x0, y0, x1, y1 = box
    vgrad(d, box, (165, 200, 225), (240, 228, 200))
    d.ellipse([x1 - 46, y0 + 8, x1 - 18, y0 + 36], fill=(250, 205, 95))
    d.polygon([(x0, y1 - 30), (x0 + 50, y0 + 40), (x0 + 110, y1 - 30)], fill=(120, 150, 110))
    d.polygon([(x0 + 70, y1 - 30), (x0 + 130, y0 + 28), (x0 + 190, y1 - 30)], fill=(100, 135, 95))
    cx = x0 + (x1 - x0) * 0.55
    d.rectangle([cx - 34, y1 - 52, cx + 34, y1 - 18], fill=(245, 242, 230))
    d.polygon([(cx - 40, y1 - 52), (cx, y1 - 72), (cx + 40, y1 - 52)], fill=(178, 34, 34))
    d.rectangle([cx - 3, y1 - 84, cx + 3, y1 - 70], fill=(60, 60, 60))
    d.rectangle([cx - 12, y1 - 72, cx + 12, y1 - 70], fill=(60, 60, 60))
    d.rectangle([cx - 6, y1 - 38, cx + 6, y1 - 18], fill=(90, 70, 50))
    for i in range(7):  # crowd
        vx = x0 + 12 + i * 18
        d.ellipse([vx, y1 - 16, vx + 8, y1 - 8], fill=(50, 45, 40))
        d.rectangle([vx - 1, y1 - 8, vx + 9, y1], fill=(120 + i * 10, 80, 90))


def sc_sport(d, box):
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y1], fill=(46, 125, 60))
    for i in range(5):
        d.line([(x0, y0 + 8 + i * 12), (x1, y0 + 8 + i * 12)], fill=(60, 145, 75), width=1)
    d.rectangle([x0 + 10, y0 + 8, x0 + 30, y0 + 34], fill=(255, 255, 255), outline=(40, 40, 40))
    d.ellipse([x0 + (x1 - x0) * 0.55, y0 + 12, x0 + (x1 - x0) * 0.55 + 26, y0 + 38],
              fill=(255, 255, 255), outline=(30, 30, 30))
    d.polygon([(x0 + (x1 - x0) * 0.55 + 6, y0 + 18), (x0 + (x1 - x0) * 0.55 + 12, y0 + 24),
               (x0 + (x1 - x0) * 0.55 + 20, y0 + 18)], fill=(30, 30, 30))
    for r in range(3):  # chequered flag
        for c in range(4):
            col = (20, 20, 20) if (r + c) % 2 == 0 else (255, 255, 255)
            fx = x1 - 34 + c * 8
            fy = y0 + 44 + r * 8
            d.rectangle([fx, fy, fx + 8, fy + 8], fill=col)
    d.line([(x1 - 34, y0 + 44), (x1 - 34, y0 + 72)], fill=(60, 60, 60), width=2)


SCENES = {"ukraine": sc_ukraine, "rekodiq": sc_rekodiq, "forthood": sc_forthood,
          "f16": sc_f16, "gambia": sc_gambia, "saudi": sc_saudi, "gaza": sc_gaza,
          "bitcoin": sc_bitcoin, "doha": sc_doha, "tianwen": sc_tianwen,
          "spicejet": sc_spicejet, "coromoto": sc_coromoto, "sport": sc_sport}

# Scenes are drawn once at a canonical 320x96 and resized into each card,
# so the same drawing works at hero (328x96) and medium (194x56 / 244x56) sizes.
_SCENE_CACHE = {}


def render_scene(name, w=320, h=96):
    if name not in _SCENE_CACHE:
        img = Image.new("RGB", (w, h), PAPER)
        d2 = ImageDraw.Draw(img)
        SCENES[name](d2, [0, 0, w, h])
        _SCENE_CACHE[name] = img
    return _SCENE_CACHE[name]


def paste_scene(img, name, box):
    x0, y0, x1, y1 = box
    sim = render_scene(name).resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS)
    img.paste(sim, (x0, y0))

# ---- world map (simplified equirectangular polygons, lon/lat) ----
NA = [(-168, 66), (-158, 58), (-148, 60), (-135, 58), (-128, 52), (-124, 44),
      (-120, 34), (-112, 27), (-105, 20), (-96, 16), (-90, 14), (-83, 9),
      (-79, 9), (-82, 13), (-87, 16), (-90, 21), (-96, 19), (-97, 26), (-90, 30),
      (-84, 30), (-81, 25), (-78, 33), (-74, 40), (-70, 43), (-64, 44), (-58, 47),
      (-55, 50), (-60, 53), (-66, 56), (-72, 62), (-80, 62), (-88, 66), (-95, 69),
      (-110, 68), (-128, 70), (-145, 70), (-158, 71), (-166, 68), (-168, 66)]
SA = [(-80, 9), (-77, 4), (-80, -3), (-77, -12), (-71, -19), (-70, -30),
      (-73, -40), (-74, -50), (-68, -55), (-66, -50), (-62, -41), (-57, -35),
      (-50, -30), (-41, -23), (-38, -15), (-35, -8), (-40, -3), (-48, 0),
      (-53, 4), (-59, 7), (-64, 10), (-71, 12), (-77, 10), (-80, 9)]
AF = [(-17, 15), (-16, 21), (-13, 27), (-8, 31), (-2, 35), (6, 37), (11, 34),
      (16, 32), (22, 33), (30, 31), (34, 28), (37, 20), (40, 15), (43, 11),
      (48, 11), (51, 10), (49, 2), (42, -2), (40, -9), (37, -18), (33, -26),
      (28, -33), (20, -35), (16, -30), (13, -18), (12, -8), (9, -1), (8, 4),
      (2, 6), (-8, 5), (-13, 8), (-17, 13), (-17, 15)]
EU = [(-10, 36), (-9, 39), (-9, 43), (-3, 44), (-1, 46), (-4, 48), (0, 50),
      (3, 52), (7, 54), (8, 57), (10, 59), (6, 61), (11, 64), (16, 68),
      (22, 70), (28, 71), (32, 70), (38, 68), (44, 68), (50, 69), (56, 69),
      (62, 69), (68, 70), (74, 72), (80, 73), (88, 74), (96, 76), (104, 77),
      (112, 74), (120, 73), (128, 71), (136, 71), (144, 72), (152, 70),
      (160, 69), (168, 66), (178, 65), (172, 62), (162, 58), (157, 52),
      (150, 59), (142, 55), (140, 48), (135, 43), (131, 42), (127, 40),
      (125, 38), (121, 36), (118, 31), (112, 24), (109, 18), (105, 10),
      (101, 8), (98, 12), (96, 16), (93, 20), (90, 22), (87, 21), (83, 18),
      (80, 14), (77, 8), (74, 14), (71, 20), (68, 22), (64, 25), (59, 26),
      (55, 27), (51, 27), (49, 30), (46, 29), (42, 27), (39, 23), (36, 20),
      (34, 17), (30, 16), (26, 19), (22, 22), (19, 25), (16, 29), (12, 32),
      (9, 34), (5, 37), (0, 36), (-5, 36), (-9, 37), (-10, 36)]
AU = [(113, -22), (114, -31), (117, -35), (124, -33), (130, -32), (135, -35),
      (140, -38), (146, -39), (150, -37), (153, -30), (153, -26), (150, -22),
      (146, -19), (142, -11), (140, -17), (135, -14), (131, -12), (127, -14),
      (122, -17), (117, -20), (113, -22)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-3, 50)]
JP = [(130, 31), (132, 33), (135, 34), (137, 35), (140, 37), (141, 40), (143, 43),
      (142, 45), (140, 42), (139, 38), (136, 36), (133, 34), (130, 31)]
CONTINENTS = [NA, SA, AF, EU, AU, UK, JP]

# story locations: (lon, lat) for map pins 1..13
PIN_LONLAT = {1: (30.5, 50.4), 2: (62.0, 29.0), 3: (-97.8, 31.1), 4: (56.5, 26.5),
              5: (-16.6, 13.4), 6: (42.0, 16.7), 7: (34.5, 31.5), 8: (-74.0, 40.7),
              9: (51.5, 25.3), 10: (102.0, 28.2), 11: (77.2, 28.6), 12: (-69.7, 9.0),
              13: (-0.1, 51.5)}


def draw_map(d, box, pins):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(214, 228, 238))
    mx0, mx1, my0, my1 = -172, 192, 78, -58

    def proj(lon, lat):
        px = x0 + (lon - mx0) / (mx1 - mx0) * (x1 - x0)
        py = y0 + (my0 - lat) / (my0 - my1) * (y1 - y0)
        return (px, py)

    for poly in CONTINENTS:
        d.polygon([proj(lo, la) for lo, la in poly], fill=(178, 196, 158),
                  outline=(120, 140, 105))
    d.line([(x0, y0 + (y1 - y0) * 0.62), (x1, y0 + (y1 - y0) * 0.62)],
           fill=(170, 190, 205), width=1)
    for n in pins:
        if n not in PIN_LONLAT:
            continue
        px, py = proj(*PIN_LONLAT[n])
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=2)
        d.text((px, py), str(n), font=SANS_B(9), fill=(255, 255, 255), anchor="mm")

# ---- story data (all verified in FACTS.md Run 7; HOW SURE labels honest) ----
# scene badge = short fact shown on the picture itself
CARDS = [
    dict(n=1, scene="ukraine", region="UKRAINE · WAR", badge="CONFIRMED",
         sbadge="≥12 KILLED",
         headline="Russian strikes kill at least 12 across Ukraine",
         body="25 cruise missiles — all shot down — plus 123 drones overnight; ballistic missiles hit Kyiv and the Kaniv dam.",
         why="WHY IT MATTERS: the EU says the attacks could amount to war crimes; Kyiv says it needs Patriot missiles.",
         src="5 Dec · Reuters · AP"),
    dict(n=2, scene="rekodiq", region="PAKISTAN · ATTACK", badge="CONFIRMED",
         sbadge="8 KILLED",
         headline="Mine siege ends: 8 hostages executed, 7 gunmen dead",
         body="Troops ended the raid on the Reko Diq camp; 1,251 evacuated. An Australian and two South Africans are among the dead.",
         why="WHY IT MATTERS: Barrick suspends all work at one of the world's largest copper-gold deposits.",
         src="5 Dec · ISPR · AP · BBC"),
    dict(n=3, scene="forthood", region="UNITED STATES · JUSTICE", badge="CONFIRMED",
         sbadge="1ST SINCE 1961",
         headline="Fort Hood gunman executed by firing squad",
         body="Nidal Hasan, who killed 13 on the base in 2009, was put to death at 19:17 UTC — the first since 1961.",
         why="WHY IT MATTERS: first military firing squad since 1945; 55 victims and family members watched.",
         src="5 Dec · US Army · CNN · AP"),
    dict(n=4, scene="f16", region="STRAIT OF HORMUZ · US–IRAN WAR", badge="CONFIRMED",
         sbadge="PILOT SAFE",
         headline="F-16 down; pilot rescued — US probes friendly fire",
         body="A US F-16 went down near the strait on Friday; a drone boat picked up the pilot. Cause unclear.",
         why="",
         src="WSJ · CNN · CENTCOM"),
    dict(n=5, scene="gambia", region="THE GAMBIA · ELECTION", badge="OFFICIAL",
         sbadge="1.15M VOTERS",
         headline="Gambians vote as Barrow seeks a third term",
         body="Over 1.1 million voters choose among seven candidates, led by President Barrow.",
         why="",
         src="5 Dec · IEC · AP · Al Jazeera"),
    dict(n=6, scene="saudi", region="SAUDI ARABIA · YEMEN", badge="CONFIRMED",
         sbadge="PIER HIT",
         headline="Coalition vows 'decisive response' after Houthi strikes",
         body="A Houthi missile hit the Farasan Port pier; another aimed at Riyadh was downed.",
         why="",
         src="5 Dec · Reuters · AP"),
    dict(n=7, scene="gaza", region="GAZA · HUMANITARIAN", badge="REPORTED",
         sbadge="103,000 TENTS",
         headline="Storms flood 103,000 tents; WHO warns of meningitis",
         body="A third storm wave swamped camps, hitting 220,000+ people since 7 Nov.",
         why="",
         src="5 Dec · Gaza Media Office · WHO"),
    dict(n=8, scene="bitcoin", region="MARKETS · CRYPTO", badge="CONFIRMED",
         sbadge="−5.3% DAY",
         headline="Bitcoin sinks to $40,833, lowest since January 2024",
         body="The crash deepened; the day closed near $43,079, down 5.3% on the day.",
         why="",
         src="5 Dec · Binance · Finnhub"),
    dict(n=9, scene="doha", region="QATAR · DIPLOMACY", badge="OFFICIAL",
         sbadge="24TH FORUM",
         headline="Doha Forum: Guterres offers a Hormuz way out; MI6 warns on AI",
         body="Guterres: Iran may reopen the strait if the US accepts domestic enrichment.",
         why="",
         src="5 Dec · Doha Forum · AP"),
    dict(n=10, scene="tianwen", region="SPACE · CHINA", badge="CONFIRMED",
         sbadge="03:59 UTC",
         headline="Tianwen-2 takes first samples from tiny asteroid",
         body="The probe hovered 30 m above Kamo'oalewa and took samples — a first for China.",
         why="",
         src="5 Dec · CNSA · SpaceNews"),
    dict(n=11, scene="spicejet", region="INDIA · AVIATION", badge="OFFICIAL",
         sbadge="6-DAY HALT",
         headline="SpiceJet halts scheduled flights for six days",
         body="The carrier suspends all scheduled flights 5–10 Dec; charters keep flying.",
         why="",
         src="5 Dec · PTI · DGCA"),
    dict(n=12, scene="coromoto", region="VENEZUELA · POLITICS", badge="CONFIRMED",
         sbadge="GUANARE",
         headline="González & Machado rally at Coromoto shrine",
         body="González joins Machado at Guanare's Mass — first joint appearance since July 2024.",
         why="",
         src="5 Dec · AP · EFE"),
    dict(n=13, scene="sport", region="SPORT · FOOTBALL & F1", badge="CONFIRMED",
         sbadge="3–0",
         headline="Chelsea thrash 10-man Liverpool 3–0",
         body="Caicedo, Emegha and Estevao score. Hadjar takes a maiden F1 pole; Italy 2–0 Finland.",
         why="",
         src="5 Dec · Reuters · F1 · FIFA"),
]

ALSO = [
    (14, "IRGC claims 5 tankers exploded — unverified", "AP"),
    (15, "UKMTO logs 4 tanker incidents; Desh Viraat safe", "UKMTO"),
    (16, "Chess rests; Sindarov leads Gukesh 5½–3½", "FIDE"),
    (17, "Trump names Mike Waltz press secretary", "Euronews"),
    (18, "India women beat Nepal by 10 wickets; 3–0", "PTI"),
    (19, "87 Homo skulls challenge selection story", "Nature"),
    (20, "Somalia cholera surge: 2,500+ cases in a week", "WHO"),
    (21, "Sydney hits 40°C; bushfire risk rated high", "Reuters"),
    (22, "OECD cuts Argentina 2026 growth to 0.8%", "Horizon"),
    (23, "Rubio: US–Iran reps in Qatar talks", "AP"),
    (24, "Qatar cites billions lost in Hormuz crisis", "Euronews"),
    (25, "Pezeshkian: Iran is ready for dialogue", "AP"),
    (26, "Hanukkah: second-night candles at sundown", "Calendar"),
    (27, "World Soil Day and Volunteer Day marked", "UN"),
    (28, "Thailand marks National Day for King Bhumibol", "Official"),
    (29, "Sheffield Shield: Lyon takes 5–153 for NSW", "Cricinfo"),
    (30, "Araghchi urges a negotiated solution at Doha", "Doha"),
    (31, "Yemen: 12 hurt in Sanaa strikes, 8 in Taiz", "Al Jazeera"),
    (32, "Trump Media wires $25m for BTC margin call", "Reuters"),
]

KPI = [("≥12", "killed in Russian strikes", "1"),
       ("8", "hostages executed", "2"),
       ("1961", "last US military execution", "3"),
       ("$40,833", "Bitcoin's new low", "8"),
       ("1.15M", "Gambian voters", "5"),
       ("103,000", "tents flooded in Gaza", "7")]

UTC_STRIP = ("03:59 Tianwen-2 samples asteroid · 08:00 Gambia polls open · "
             "12:30 Chelsea v Liverpool · 13:09 Bitcoin hits $40,833 low · "
             "17:00 Gambia polls close · 19:17 Fort Hood executed")
SUBHEAD = ("Russian strikes kill 12 in Ukraine · Reko Diq siege ends · "
           "Fort Hood executed · Gambia votes · Chelsea 3–0 Liverpool")
DATECHECK = ("Papua toll 64 (4 Dec) · Fujian tunnel fire, 26 dead (4 Dec) · "
             "Cuba leaflets (4 Dec) · US jobs −6,000 (4 Dec) · RBI hikes to 6.00% "
             "(4 Dec) · Sarov blast, 5 dead (3 Dec) · El Niño record (3 Dec)")
FOOTER = ("HOW SURE — CONFIRMED: two or more outlets · OFFICIAL: authority or data · "
          "REPORTED: one outlet · CLAIM: one side, unverified · All times UTC · "
          "Every story names its source · Scenes are illustrations, not photos")


def fit_lines(d, s, fnt_fn, size, maxw, max_lines):
    """Shrink font until text fits max_lines; return (size, lines)."""
    while size > 9:
        fnt = fnt_fn(size)
        lines = wrap(d, s, fnt, maxw)
        if len(lines) <= max_lines:
            return size, lines
        size -= 1
    return size, wrap(d, s, fnt_fn(size), maxw)[:max_lines]


def draw_card(img, d, box, st, hero=False, scene_h=None):
    x0, y0, x1, y1 = box
    card(d, box)
    if scene_h is None:
        scene_h = 96 if hero else 56
    paste_scene(img, st["scene"], [x0 + 1, y0 + 1, x1 - 1, y0 + scene_h])
    num_badge(d, x0 + 16, y0 + 16, st["n"], r=12 if hero else 10)
    badge(d, 0, y0 + 8, st["sbadge"], RED, fnt=SANS_B(10), right=x1 - 8)
    y = y0 + scene_h + 5
    text(d, x0 + 8, y, st["region"], SANS_B(10 if hero else 9), RED)
    y += 13 if hero else 12
    max_hl = 2
    hl_size, hl_lines = fit_lines(d, st["headline"], SANS_B, 19 if hero else 14,
                                  x1 - x0 - 16, max_hl)
    for ln in hl_lines:
        text(d, x0 + 8, y, ln, SANS_B(hl_size), INK)
        y += hl_size + 2
    body_lines_n = 2
    b_size, b_lines = fit_lines(d, st["body"], SANS, 11 if hero else 10,
                                x1 - x0 - 16, body_lines_n)
    for ln in b_lines:
        text(d, x0 + 8, y, ln, SANS(b_size), (50, 50, 50))
        y += b_size + 2
    if hero and st["why"]:
        why_lines = wrap(d, st["why"], SANS(10), x1 - x0 - 16)
        why_h = len(why_lines) * 12 + 6
        if y + why_h <= y1 - 18:
            d.rectangle([x0 + 8, y + 2, x1 - 8, y + 2 + why_h], fill=(242, 234, 214))
            wy = y + 5
            for ln in why_lines:
                text(d, x0 + 12, wy, ln, SANS(10), (80, 50, 20))
                wy += 12
            y = wy + 4
    text(d, x0 + 8, y1 - 15, st["src"], SANS(9 if hero else 8), GREY)
    badge(d, 0, y1 - 17, st["badge"], BADGE_COLORS[st["badge"]],
          fnt=SANS_B(8), right=x1 - 8)
    return y


def masthead(d, stories_line="32 DATED STORIES · 6 CONTINENTS · 13 DRAWN SCENES · EVERY ITEM SOURCED"):
    d.rectangle([0, 0, W, 28], fill=NAVY)
    text(d, 8, 7, "THE WORLD IN ONE DAY", SANS_B(14), GOLD)
    tw = d.textlength(stories_line, font=SANS_B(11))
    text(d, W - 8 - tw, 8, stories_line, SANS_B(11), (255, 255, 255))
    # title, auto-fit so the red box fits on its right
    title = "Saturday 5 December 2026"
    size = 56
    while size > 36 and d.textlength(title, font=SERIF_B(size)) > 660:
        size -= 2
    text(d, 8, 34, title, SERIF_B(size), NAVY)
    rrect(d, [688, 36, 1016, 88], 4, fill=None, outline=RED, width=2)
    text(d, 700, 42, "Every story on this page happened or was", SANS_B(12), RED,
         maxw=300)
    text(d, 700, 58, "first reported on Sat 5 Dec 2026", SANS_B(12), RED, maxw=300)
    text(d, 8, 94, SUBHEAD, SERIF(16), (60, 40, 40), maxw=1008)


def utc_strip(d, y):
    d.rectangle([0, y, W, y + 18], fill=(232, 226, 208))
    text(d, 8, y + 3, "SATURDAY IN UTC", SANS_B(10), RED)
    text(d, 118, y + 3, UTC_STRIP, SANS(10), INK, maxw=900)


def kpi_strip(d, y, h=52):
    d.rectangle([0, y, W, y + h], fill=PAPER2)
    d.rectangle([0, y, 128, y + h], fill=RED)
    text(d, 10, y + 10, "SATURDAY", SANS_B(13), (255, 255, 255))
    text(d, 10, y + 27, "IN NUMBERS", SANS_B(13), (255, 255, 255))
    cw = (W - 128) / 6
    for i, (num, cap, ref) in enumerate(KPI):
        cx = 128 + i * cw
        text_c(d, cx + cw / 2, y + 4, num, SANS_B(24), NAVY)
        sup = SANS_B(11)
        nx = cx + cw / 2 + d.textlength(num, font=SANS_B(24)) / 2 + 2
        d.text((nx, y + 2), ref, font=sup, fill=RED)
        text(d, cx + 6, y + 32, cap, SANS(9), (70, 70, 70), maxw=cw - 12)
    d.line([(0, y + h), (W, y + h)], fill=LGREY, width=1)


def also_block(d, box, cols=2):
    x0, y0, x1, y1 = box
    card(d, box, fill=(232, 226, 208))
    text(d, x0 + 8, y0 + 6, "ALSO ON SATURDAY 5 DECEMBER — 19 MORE STORIES",
         SANS_B(12), NAVY)
    text(d, x1 - 8, y0 + 6, "ALL SOURCED", SANS_B(9), GREY, anchor="ra")
    col_w = (x1 - x0 - 16) / cols
    per = (len(ALSO) + cols - 1) // cols
    for ci in range(cols):
        items = ALSO[ci * per:(ci + 1) * per]
        yy = y0 + 28
        for n, t, src in items:
            lines = wrap(d, t, SANS(10), col_w - 78)
            text(d, x0 + 8 + ci * col_w, yy, f"{n}", SANS_B(10), RED)
            ly = yy
            for ln in lines:
                text(d, x0 + 30 + ci * col_w, ly, ln, SANS(10), INK)
                ly += 12
            text(d, x1 - 8 if ci == cols - 1 else x0 + (ci + 1) * col_w - 8,
                 yy, src, SANS(8), GREY, anchor="ra")
            yy = ly + 3
        if yy > y1 - 4:
            print(f"WARNING also_block overflow col {ci}: yy={yy} box ends {y1}")


def datecheck_strip(d, y):
    d.rectangle([0, y, W, y + 26], fill=(178, 60, 30))
    text(d, 8, y + 6, "DATE CHECK — NOT 5 DECEMBER, SO LEFT OUT:  " + DATECHECK,
         SANS(10), (255, 255, 255), maxw=1008)


def footer_line(d, y):
    text(d, 8, y, FOOTER, SANS(9), GREY, maxw=1008)


def layout_b(img, d):
    masthead(d)
    utc_strip(d, 116)
    kpi_strip(d, 138)
    # 3 heroes (240 tall: scene 96 + kicker + headline + body + why + footer)
    hw, gap = 330, 7
    for i in range(3):
        x = 8 + i * (hw + gap)
        draw_card(img, d, [x, 194, x + hw, 434], CARDS[i], hero=True)
    # 10 medium: 2 rows x 5
    mw, mgap = 196, 7
    for r in range(2):
        for c in range(5):
            idx = 3 + r * 5 + c
            x = 8 + c * (mw + mgap)
            y = 440 + r * 162
            draw_card(img, d, [x, y, x + mw, y + 158], CARDS[idx])
    # bottom: map + ALSO
    d.rectangle([8, 766, 308, 950], fill=CARD, outline=(200, 192, 172))
    text(d, 16, 772, "WHERE IT HAPPENED", SANS_B(11), NAVY)
    text(d, 300, 772, "PINS 1–13", SANS_B(9), GREY, anchor="ra")
    draw_map(d, [12, 790, 304, 918], pins=list(range(1, 14)))
    text(d, 16, 926, "Pins match story numbers 1–13 · 6 continents", SANS(9), GREY)
    also_block(d, [316, 766, 1016, 950], cols=2)
    datecheck_strip(d, 956)
    footer_line(d, 990)


def layout_a(img, d):
    masthead(d)
    utc_strip(d, 116)
    # giant hero: scene + big number left, story right
    d.rectangle([8, 138, 648, 360], fill=CARD, outline=(200, 192, 172))
    st = CARDS[0]
    paste_scene(img, st["scene"], [10, 140, 380, 262])
    num_badge(d, 26, 156, 1, r=12)
    badge(d, 0, 146, st["sbadge"], RED, fnt=SANS_B(10), right=374)
    text_c(d, 195, 266, "≥12", SERIF_B(60), NAVY)
    text_c(d, 195, 330, "KILLED IN UKRAINE", SANS_B(12), RED)
    text(d, 392, 146, st["region"], SANS_B(11), RED)
    y = 164
    hl_size, hl_lines = fit_lines(d, st["headline"], SANS_B, 24, 244, 3)
    for ln in hl_lines:
        text(d, 392, y, ln, SANS_B(hl_size), INK)
        y += hl_size + 2
    b_size, b_lines = fit_lines(d, st["body"], SANS, 12, 244, 4)
    for ln in b_lines:
        text(d, 392, y, ln, SANS(b_size), (50, 50, 50))
        y += b_size + 2
    why_lines = wrap(d, st["why"], SANS(10), 244)
    wy = y + 4
    why_h = len(why_lines) * 12 + 6
    if wy + why_h <= 326:
        d.rectangle([392, wy, 640, wy + why_h], fill=(242, 234, 214))
        for ln in why_lines:
            text(d, 396, wy + 3, ln, SANS(10), (80, 50, 20))
            wy += 12
    text(d, 392, 342, st["src"], SANS(9), GREY)
    badge(d, 0, 340, st["badge"], BADGE_COLORS[st["badge"]], fnt=SANS_B(8), right=640)
    # right column: map + mini KPI
    d.rectangle([656, 138, 1016, 252], fill=CARD, outline=(200, 192, 172))
    text(d, 664, 144, "WHERE IT HAPPENED", SANS_B(11), NAVY)
    draw_map(d, [660, 162, 1012, 246], pins=list(range(1, 14)))
    d.rectangle([656, 258, 1016, 360], fill=PAPER2, outline=(200, 192, 172))
    text(d, 664, 264, "SATURDAY IN NUMBERS", SANS_B(11), RED)
    kx = 664
    for num, cap, ref in KPI[:3]:
        text(d, kx, 282, num, SANS_B(20), NAVY)
        text(d, kx, 306, cap, SANS(9), (70, 70, 70), maxw=112)
        kx += 120
    # 12 medium: 3 rows x 4 (136 tall, scene 48, body 2 lines)
    mw, mgap = 246, 7
    for r in range(3):
        for c in range(4):
            idx = 1 + r * 4 + c
            x = 8 + c * (mw + mgap)
            y = 368 + r * 136
            draw_card(img, d, [x, y, x + mw, y + 136], CARDS[idx], scene_h=48)
    # ALSO full width, 3 columns
    also_block(d, [8, 780, 1016, 968], cols=3)
    datecheck_strip(d, 974)
    footer_line(d, 1004)


def check_overlaps():
    bad = []
    for i in range(len(BOXES)):
        for j in range(i + 1, len(BOXES)):
            a, b = BOXES[i], BOXES[j]
            ox = min(a[2], b[2]) - max(a[0], b[0])
            oy = min(a[3], b[3]) - max(a[1], b[1])
            if ox > 1 and oy > 1:
                bad.append((a, b))
    return bad


def main():
    concept = sys.argv[1] if len(sys.argv) > 1 else "B"
    out = sys.argv[2] if len(sys.argv) > 2 else f"concept-{concept.lower()}.png"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    if concept.upper() == "A":
        layout_a(img, d)
    else:
        layout_b(img, d)
    bad = check_overlaps()
    print(f"concept {concept}: text boxes={len(BOXES)} overlaps={len(bad)}")
    for a, b in bad[:10]:
        print("  OVERLAP", a, b)
    # quantize to a 256-colour palette: flat print art compresses far better
    # (290 KB -> ~100 KB) with no visible loss; keeps us under the 250 KB cap
    q = img.quantize(colors=256, method=Image.MEDIANCUT)
    q.save(out, optimize=True)
    import os
    print(f"wrote {out} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
