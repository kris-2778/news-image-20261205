#!/usr/bin/env python3
"""Render the Dec 5 2026 world-news image (v2, competitor design language).
1024x1024, deterministic, Pillow only, no network, no timestamps, no random.
All illustrations are program-drawn flat-vector scenes, never photos.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (246, 243, 236)
INK = (24, 26, 31)
DARK = (17, 20, 24)
RED = (185, 43, 39)
RED_DK = (150, 28, 24)
GOLD = (217, 164, 65)
CREAM = (245, 238, 220)
GREEN = (31, 107, 58)
AMBER = (138, 109, 27)
GREY = (96, 98, 104)
LIGHT_GREY = (210, 207, 198)
SEA = (232, 230, 221)
LAND = (196, 203, 172)
LAND_LINE = (140, 150, 122)
WHITE = (255, 255, 255)
SKY = (176, 203, 224)
SKY_DK = (120, 150, 180)

_FONTS = {
    "serif_b": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "sans_b": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
}


def font(name, size):
    try:
        return ImageFont.truetype(_FONTS[name], size)
    except Exception:
        return ImageFont.load_default()


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, line_h, align="left", max_w=None):
    for ln in lines:
        if align == "center":
            lx = x + (max_w - draw.textlength(ln, font=fnt)) / 2 if max_w else x
        else:
            lx = x
        draw.text((lx, y), ln, font=fnt, fill=fill)
        y += line_h
    return y


def badge(draw, x, y, label, bg, fg=WHITE, fnt=None, pad=5, h=16):
    fnt = fnt or font("sans_b", 9)
    w = draw.textlength(label, font=fnt) + pad * 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + pad, y + (h - 11) / 2), label, font=fnt, fill=fg)
    return w


BADGE_COLORS = {"CONFIRMED": GREEN, "REPORTED": AMBER, "CLAIM": RED, "DATA": (60, 90, 130)}


def chip(draw, x, y, label, bg=INK, fg=WHITE, size=9):
    fnt = font("sans_b", size)
    w = draw.textlength(label, font=fnt) + 10
    h = size + 7
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + 5, y + 3), label, font=fnt, fill=fg)
    return w


def num_badge(draw, cx, cy, n, r=13):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=2)
    fnt = font("sans_b", 15)
    t = str(n)
    draw.text((cx - draw.textlength(t, font=fnt) / 2, cy - 8), t, font=fnt, fill=WHITE)


# Scenes are drawn in a fixed native box (321 x 140). ScaledDraw maps that
# native space onto any target box, scaling coordinates and font sizes, so
# the same scene works for wide hero cards and narrow secondary cards.
class ScaledDraw:
    def __init__(self, draw, x0, y0, tw, th):
        self.d = draw
        self.x0, self.y0 = x0, y0
        self.sx, self.sy = tw / 321.0, th / 140.0
        self._fonts = {}

    def _pt(self, p):
        return (self.x0 + p[0] * self.sx, self.y0 + p[1] * self.sy)

    def _box(self, b):
        return [self.x0 + b[0] * self.sx, self.y0 + b[1] * self.sy,
                self.x0 + b[2] * self.sx, self.y0 + b[3] * self.sy]

    def _f(self, fnt):
        if fnt is None:
            return None
        s = max(6, int(fnt.size * min(self.sx, self.sy)))
        key = (getattr(fnt, "path", "?"), s)
        if key not in self._fonts:
            try:
                self._fonts[key] = ImageFont.truetype(fnt.path, s)
            except Exception:
                self._fonts[key] = fnt
        return self._fonts[key]

    def rectangle(self, xy, **kw):
        self.d.rectangle(self._box(xy), **kw)

    def polygon(self, xy, **kw):
        self.d.polygon([self._pt(p) for p in xy], **kw)

    def ellipse(self, xy, **kw):
        self.d.ellipse(self._box(xy), **kw)

    def line(self, xy, **kw):
        kw = dict(kw)
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * min(self.sx, self.sy)))
        # Pillow accepts either [(x, y), ...] or a flat [x1, y1, x2, y2, ...]
        if xy and isinstance(xy[0], (int, float)):
            pts = [(xy[i], xy[i + 1]) for i in range(0, len(xy) - 1, 2)]
        else:
            pts = xy
        self.d.line([self._pt(p) for p in pts], **kw)

    def pieslice(self, xy, a, b, **kw):
        self.d.pieslice(self._box(xy), a, b, **kw)

    def text(self, xy, t, font=None, fill=None):
        self.d.text(self._pt(xy), t, font=self._f(font), fill=fill)

    def textlength(self, t, font=None):
        return self.d.textlength(t, font=self._f(font))


def draw_scene(d, scene, x0, y0, x1, y1):
    SCENES[scene](ScaledDraw(d, x0, y0, x1 - x0, y1 - y0), 0, 0, 321, 140)


# ---------------------------------------------------------------- scenes
def scene_jet(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=SKY)
    d.rectangle([x0, y1 - 34, x1, y1], fill=(52, 110, 140))
    for i in range(5):
        d.line([x0 + 8 + i * 46, y1 - 30, x0 + 30 + i * 46, y1 - 8], fill=(120, 180, 210), width=2)
    cx, cy = (x0 + x1) // 2, y0 + 52
    d.polygon([(cx - 78, cy + 6), (cx - 30, cy - 4), (cx + 30, cy - 8), (cx + 86, cy + 2),
               (cx + 30, cy + 10), (cx - 30, cy + 12)], fill=(60, 64, 72))
    d.polygon([(cx - 10, cy - 4), (cx + 6, cy - 26), (cx + 16, cy - 4)], fill=(60, 64, 72))
    d.polygon([(cx - 24, cy + 10), (cx - 44, cy + 30), (cx - 14, cy + 12)], fill=(60, 64, 72))
    d.polygon([(cx + 8, cy + 10), (cx + 30, cy + 30), (cx + 18, cy + 10)], fill=(60, 64, 72))
    d.ellipse([x1 - 62, y0 + 16, x1 - 18, y0 + 60], fill=(240, 170, 40))
    for k in range(8):
        import math
        a = k * math.pi / 4
        d.line([x1 - 40 + 20 * math.cos(a), y0 + 38 + 20 * math.sin(a),
                x1 - 40 + 30 * math.cos(a), y0 + 38 + 30 * math.sin(a)], fill=(240, 170, 40), width=3)
    f = font("sans_b", 26)
    d.text((x0 + 70, y0 + 8), "F-16", font=f, fill=RED)
    d.text((x0 + 10, y1 - 30), "WHO FIRED?", font=font("sans_b", 13), fill=WHITE)


def scene_kyiv(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(38, 44, 58))
    d.rectangle([x0, y0 + 78, x1, y1], fill=(22, 24, 30))
    for i, (bx, bw, bh) in enumerate([(0, 52, 62), (58, 44, 88), (108, 60, 54), (174, 46, 96), (226, 52, 70), (284, 40, 84)]):
        bx += x0
        d.rectangle([bx, y1 - bh, bx + bw, y1], fill=(58, 62, 76))
        for wy in range(y1 - bh + 8, y1 - 6, 14):
            for wx in range(bx + 6, bx + bw - 6, 12):
                d.rectangle([wx, wy, wx + 5, wy + 7], fill=GOLD if (wx + wy) % 3 else (90, 96, 110))
    for cx, cy, r in [(x0 + 90, y0 + 34, 16), (x0 + 120, y0 + 22, 12), (x0 + 240, y0 + 30, 14)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 124, 132))
    d.rectangle([x0 + 12, y0 + 10, x0 + 92, y0 + 30], fill=(0, 91, 187))
    d.rectangle([x0 + 12, y0 + 30, x0 + 92, y0 + 50], fill=(255, 213, 0))
    f = font("sans_b", 26)
    d.text((x1 - 92, y0 + 8), "148", font=f, fill=RED)
    d.text((x1 - 92, y0 + 36), "DRONES+", font=font("sans_b", 11), fill=WHITE)


def scene_mine(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(214, 190, 150))
    d.rectangle([x0, y0, x1, y0 + 34], fill=(150, 190, 210))
    steps = [(x0 + 18, y0 + 40, x1 - 18, y0 + 58), (x0 + 34, y0 + 58, x1 - 34, y0 + 76),
             (x0 + 50, y0 + 76, x1 - 50, y0 + 94), (x0 + 66, y0 + 94, x1 - 66, y0 + 112)]
    cols = [(176, 140, 96), (160, 124, 82), (146, 110, 70), (128, 96, 60)]
    for (sx0, sy0, sx1, sy1), c in zip(steps, cols):
        d.polygon([(sx0, sy0), (sx1, sy0), (sx1 - 10, sy1), (sx0 + 10, sy1)], fill=c)
    d.rectangle([x0 + 150, y0 + 118, x0 + 176, y0 + 132], fill=(240, 180, 40))
    d.text((x0 + 70, y0 + 6), "REKO DIQ", font=font("sans_b", 13), fill=INK)
    f = font("sans_b", 26)
    d.text((x1 - 62, y0 + 6), "~30", font=f, fill=RED)


def scene_mi6(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(228, 226, 218))
    d.rectangle([x0 + 64, y0 + 26, x0 + 124, y0 + 66], fill=(52, 56, 66))
    d.rectangle([x0 + 70, y0 + 32, x0 + 118, y0 + 42], fill=(210, 210, 200))
    d.line([x0 + 94, y0 + 26, x0 + 94, y0 + 14], fill=(52, 56, 66), width=3)
    d.polygon([(x0 + 140, y0 + 20), (x0 + 208, y0 + 30), (x0 + 200, y0 + 66), (x0 + 136, y0 + 60)], fill=(150, 160, 170))
    d.text((x0 + 8, y0 + 74), "MI6 · DOHA", font=font("sans_b", 10), fill=GREY)
    f = font("sans_b", 24)
    d.text((x0 + 8, y0 + 88), "600,000+", font=f, fill=RED)
    d.text((x0 + 8, y0 + 116), "KILLED", font=font("sans_b", 12), fill=INK)


def scene_tunnel(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(70, 72, 78))
    d.pieslice([x0 + 16, y0 + 10, x1 - 16, y1 + 40], 180, 360, fill=(30, 30, 34))
    d.rectangle([x0, y0 + 62, x1, y1], fill=(44, 44, 48))
    for fx, fh in [(x0 + 60, 34), (x0 + 84, 48), (x0 + 108, 30)]:
        d.polygon([(fx - 14, y1 - 6), (fx, y1 - 6 - fh), (fx + 14, y1 - 6)], fill=(240, 120, 20))
        d.polygon([(fx - 7, y1 - 6), (fx, y1 - 6 - fh + 14), (fx + 7, y1 - 6)], fill=(250, 210, 60))
    d.rectangle([x0 + 20, y1 - 12, x1 - 20, y1 - 6], fill=(200, 200, 190))
    f = font("sans_b", 24)
    d.text((x0 + 60, y0 + 6), "26", font=f, fill=(255, 210, 60))
    d.text((x0 + 96, y0 + 12), "KILLED", font=font("sans_b", 11), fill=WHITE)


def scene_tanker(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=SKY)
    d.rectangle([x0, y1 - 40, x1, y1], fill=(46, 100, 132))
    for i in range(4):
        d.line([x0 + 10 + i * 48, y1 - 34, x0 + 34 + i * 48, y1 - 14], fill=(120, 180, 210), width=2)
    d.polygon([(x0 + 26, y1 - 66), (x1 - 26, y1 - 66), (x1 - 44, y1 - 40), (x0 + 44, y1 - 40)], fill=(120, 40, 36))
    d.rectangle([x0 + 40, y1 - 92, x0 + 60, y1 - 66], fill=(200, 200, 190))
    d.rectangle([x0 + 96, y1 - 84, x0 + 116, y1 - 66], fill=(200, 200, 190))
    d.polygon([(x1 - 40, y0 + 22), (x1 - 26, y0 + 44), (x1 - 54, y0 + 44)], fill=(240, 170, 40))
    d.text((x0 + 60, y0 + 6), "FUJAIRAH", font=font("sans_b", 11), fill=INK)
    d.text((x0 + 60, y0 + 22), "04:56 UTC", font=font("sans_b", 11), fill=RED)


def scene_gambia(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(238, 228, 200))
    d.ellipse([x0 + 56, y0 + 30, x0 + 136, y0 + 52], fill=(120, 70, 40))
    d.rectangle([x0 + 56, y0 + 40, x0 + 136, y0 + 108], fill=(150, 92, 52))
    d.ellipse([x0 + 56, y0 + 96, x0 + 136, y0 + 118], fill=(120, 70, 40))
    for i, c in enumerate([(200, 60, 60), (60, 120, 200), (240, 200, 40), (60, 180, 90)]):
        cx = x0 + 74 + i * 16
        d.ellipse([cx, y0 + 18, cx + 12, y0 + 30], fill=c, outline=INK, width=1)
    d.text((x0 + 8, y0 + 122), "MARBLES IN A DRUM", font=font("sans_b", 10), fill=INK)
    f = font("sans_b", 22)
    d.text((x0 + 140, y0 + 8), "1.15M", font=f, fill=RED)


def scene_bitcoin(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(30, 32, 40))
    cx, cy = x0 + 62, y0 + 66
    d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], fill=(247, 147, 26))
    d.ellipse([cx - 38, cy - 38, cx + 38, cy + 38], outline=(255, 210, 120), width=2)
    d.text((cx - 16, cy - 24), "B", font=font("sans_b", 44), fill=WHITE)
    d.polygon([(x1 - 66, y0 + 26), (x1 - 30, y0 + 26), (x1 - 30, y0 + 66), (x1 - 18, y0 + 66),
               (x1 - 48, y0 + 104), (x1 - 78, y0 + 66), (x1 - 66, y0 + 66)], fill=RED)
    d.text((x0 + 60, y0 + 6), "BITCOIN", font=font("sans_b", 11), fill=WHITE)
    f = font("sans_b", 24)
    d.text((x0 + 118, y0 + 108), "-14%", font=f, fill=RED)


def scene_gaza(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(150, 170, 190))
    d.rectangle([x0, y0 + 96, x1, y1], fill=(90, 140, 190))
    for tx in [x0 + 16, x0 + 66, x0 + 116, x0 + 156]:
        d.polygon([(tx, y0 + 62), (tx + 22, y0 + 96), (tx + 44, y0 + 62)], fill=(230, 220, 190))
        d.polygon([(tx + 20, y0 + 62), (tx + 24, y0 + 96), (tx + 28, y0 + 96), (tx + 24, y0 + 62)], fill=(120, 100, 70))
    for rx in range(x0 + 8, x1 - 6, 18):
        d.line([rx, y0 + 8, rx - 6, y0 + 34], fill=(220, 230, 240), width=2)
    d.text((x0 + 8, y0 + 104), "12 CAMPS FLOODED", font=font("sans_b", 11), fill=WHITE)
    f = font("sans_b", 22)
    d.text((x0 + 8, y0 + 122), "4,000+", font=f, fill=WHITE)


def scene_nigeria(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(222, 200, 150))
    d.rectangle([x0, y0 + 100, x1, y1], fill=(150, 120, 70))
    for hx in [x0 + 14, x0 + 62, x0 + 110, x0 + 150]:
        d.rectangle([hx, y0 + 66, hx + 34, y0 + 100], fill=(120, 84, 52))
        d.polygon([(hx - 4, y0 + 66), (hx + 17, y0 + 44), (hx + 38, y0 + 66)], fill=(90, 60, 36))
    for fx in [x0 + 30, x0 + 80, x0 + 130, x0 + 168]:
        d.polygon([(fx - 8, y0 + 66), (fx, y0 + 40), (fx + 8, y0 + 66)], fill=(240, 120, 20))
    d.text((x0 + 60, y0 + 8), "PLATEAU STATE", font=font("sans_b", 11), fill=INK)
    f = font("sans_b", 22)
    d.text((x0 + 8, y0 + 108), "30+ KILLED", font=f, fill=RED)


def scene_spicejet(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(210, 225, 235))
    d.rectangle([x0, y0 + 104, x1, y1], fill=(120, 130, 140))
    cx, cy = (x0 + x1) // 2, y0 + 56
    d.polygon([(cx - 70, cy + 4), (cx - 24, cy - 4), (cx + 26, cy - 8), (cx + 76, cy), (cx + 26, cy + 8), (cx - 24, cy + 10)], fill=(220, 60, 50))
    d.polygon([(cx - 8, cy - 4), (cx + 6, cy - 22), (cx + 14, cy - 4)], fill=(220, 60, 50))
    d.polygon([(cx - 20, cy + 8), (cx - 38, cy + 26), (cx - 12, cy + 10)], fill=(220, 60, 50))
    d.line([x0 + 14, y0 + 108, x1 - 14, y0 + 108], fill=(240, 240, 240), width=3)
    d.ellipse([x0 + 140, y0 + 8, x0 + 182, y0 + 50], fill=RED)
    d.line([x0 + 150, y0 + 18, x0 + 172, y0 + 40], fill=WHITE, width=5)
    d.line([x0 + 172, y0 + 18, x0 + 150, y0 + 40], fill=WHITE, width=5)
    d.text((x0 + 8, y0 + 112), "GROUNDED DEC 5-10", font=font("sans_b", 11), fill=WHITE)


def scene_hasan(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(226, 222, 210))
    d.polygon([(x0 + 20, y0 + 26), (x0 + 96, y0 + 8), (x0 + 172, y0 + 26)], fill=(120, 120, 112))
    for cx in [x0 + 36, x0 + 76, x0 + 116, x0 + 156]:
        d.rectangle([cx, y0 + 28, cx + 10, y0 + 96], fill=(200, 196, 182))
    d.rectangle([x0 + 20, y0 + 96, x0 + 172, y0 + 104], fill=(120, 120, 112))
    d.rectangle([x0 + 20, y0 + 104, x0 + 172, y0 + 112], fill=(90, 90, 84))
    d.line([x0 + 60, y0 + 128, x0 + 132, y0 + 128], fill=(120, 90, 50), width=4)
    d.rectangle([x0 + 88, y0 + 116, x0 + 104, y0 + 128], fill=(120, 90, 50))
    d.text((x0 + 8, y0 + 116), "1PM CT", font=font("sans_b", 12), fill=RED)
    d.text((x0 + 118, y0 + 116), "FORT HOOD", font=font("sans_b", 10), fill=INK)


def scene_wbbl(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(120, 170, 90))
    d.ellipse([x0 + 20, y0 + 70, x1 - 20, y0 + 130], fill=(150, 195, 110))
    for sx in [x0 + 66, x0 + 76, x0 + 86]:
        d.rectangle([sx, y0 + 34, sx + 4, y0 + 78], fill=(240, 220, 140))
    d.rectangle([x0 + 64, y0 + 30, x0 + 94, y0 + 36], fill=(200, 180, 100))
    d.line([x0 + 120, y0 + 30, x0 + 160, y0 + 96], fill=(180, 130, 80), width=8)
    d.ellipse([x0 + 150, y0 + 96, x0 + 166, y0 + 112], fill=RED)
    d.text((x0 + 60, y0 + 8), "WBBL FINAL", font=font("sans_b", 11), fill=WHITE)
    f = font("sans_b", 20)
    d.text((x0 + 8, y0 + 112), "1 WICKET", font=f, fill=WHITE)


SCENES = {
    "jet": scene_jet, "kyiv": scene_kyiv, "mine": scene_mine, "mi6": scene_mi6,
    "tunnel": scene_tunnel, "tanker": scene_tanker, "gambia": scene_gambia,
    "bitcoin": scene_bitcoin, "gaza": scene_gaza, "nigeria": scene_nigeria,
    "spicejet": scene_spicejet, "hasan": scene_hasan, "wbbl": scene_wbbl,
}


# ---------------------------------------------------------------- cards
HEROES = [
    {"n": 1, "scene": "jet", "headline": "F-16 DOWN NEAR HORMUZ \u2014 WHO FIRED IT?",
     "source": "Reuters / CENTCOM", "status": "CLAIM", "chip": "PILOT RESCUED"},
    {"n": 2, "scene": "kyiv", "headline": "KYIV HIT AGAIN AS EU ALLEGES WAR CRIMES",
     "source": "AP / Ukrinform", "status": "CONFIRMED", "chip": "148 DRONES + MISSILES"},
    {"n": 3, "scene": "mine", "headline": "MILITANTS STORM REKO DIQ MINE, SEIZE HOSTAGES",
     "source": "AP / AFP", "status": "CONFIRMED", "chip": "~30 HOSTAGES"},
]

SECONDARY = [
    {"n": 4, "scene": "mi6", "headline": "MI6: 600,000+ RUSSIAN TROOPS KILLED",
     "source": "CNN / AP / The Times", "status": "CONFIRMED", "chip": "600K KILLED"},
    {"n": 5, "scene": "tunnel", "headline": "TUNNEL FIRE KILLS 26 IN FUJIAN",
     "source": "CCTV / Reuters", "status": "CONFIRMED", "chip": "26 KILLED"},
    {"n": 6, "scene": "tanker", "headline": "PROJECTILE HITS TANKER OFF FUJAIRAH",
     "source": "UKMTO / Reuters", "status": "CONFIRMED", "chip": "04:56 UTC"},
    {"n": 7, "scene": "gambia", "headline": "GAMBIA VOTES WITH MARBLES",
     "source": "AFP / Reuters", "status": "CONFIRMED", "chip": "1.15M VOTERS"},
    {"n": 8, "scene": "bitcoin", "headline": "BITCOIN SLIDES ~14% TO NEAR 3-YEAR LOW",
     "source": "Reuters", "status": "REPORTED", "chip": "-14%"},
    {"n": 9, "scene": "gaza", "headline": "GAZA STORMS FLOOD 12 TENT CAMPS",
     "source": "Al Jazeera / Anadolu", "status": "CONFIRMED", "chip": "4,000+ FLOODED"},
    {"n": 10, "scene": "nigeria", "headline": "DOZENS KILLED IN PLATEAU VILLAGE RAIDS",
     "source": "Reuters", "status": "REPORTED", "chip": "30+ KILLED"},
    {"n": 11, "scene": "spicejet", "headline": "SPICEJET GROUNDS EVERY SCHEDULED FLIGHT",
     "source": "PTI / Xinhua", "status": "CONFIRMED", "chip": "DEC 5-10"},
    {"n": 12, "scene": "hasan", "headline": "COURTS CLEAR HASAN FIRING-SQUAD EXECUTION",
     "source": "CNN / AP", "status": "CONFIRMED", "chip": "1PM CT"},
    {"n": 13, "scene": "wbbl", "headline": "SIXERS WIN WBBL FINAL OFF LAST OVER",
     "source": "cricket.com.au / ESPNcricinfo", "status": "CONFIRMED", "chip": "1 WICKET"},
]

ALSO = [
    (14, "Second tanker hit off Dibba \u2014 crew unknown", "UKMTO"),
    (15, "Fourth tanker incident off Fujairah", "UKMTO"),
    (16, "IRGC: tanker exploded as US hit mine drone [CLAIM]", "IRGC"),
    (17, "Kremlin wants EU to clarify Ukraine talks", "Reuters"),
    (18, "Burhan threatens four neighbours over RSF aid", "Sudan Times"),
    (19, "RSF seizes two areas in South Kordofan", "Sudan Times"),
    (20, "BLF claims 50 soldiers killed at Reko Diq [CLAIM]", "BLF claim"),
    (21, "Karachi: first winter rain, 2 killed", "Dawn"),
    (22, "M6.1 quake, southern East Pacific Rise", "USGS"),
    (23, "Norris fastest in final F1 practice, Abu Dhabi", "Reuters"),
    (24, "Post-quantum crypto fears rattle markets", "Courrier Intl"),
    (25, "Solana slides 14.5% in 24h rout [DATA]", "Market data"),
    (26, "Brent falls to $91.63 as Gulf tensions rise [DATA]", "Market data"),
    (27, "1,900 police rush to Papua", "Indonesian police"),
    (28, "French Polynesia internet at 36% after outage", "Cloudflare"),
    (29, "Pope Leo thanks artists at Concert with the Poor", "Vatican News"),
    (30, "Pope Leo to visit Sant\u2019Eligio parish Sunday", "Vatican News"),
    (31, "Gonz\u00e1lez, Machado due at Guanare pilgrimage", "AP"),
    (32, "Arsenal stay top as Chelsea climb to sixth", "NBC Sports"),
    (33, "Chelsea thrash 10-man Liverpool 3\u20130", "NBC Sports"),
    (34, "Nauru orders HIV tests for Fiji travellers", "ABC / AFP"),
    (35, "WHO: mandatory HIV tests \u201cnot effective\u201d", "WHO"),
    (36, "SFR buyout signing blocked by union talks", "La Tribune"),
    (37, "Korea, Mercosur revive free-trade talks", "Yonhap"),
]

NUMBERS = [
    ("148+", "drones + missiles, Ukraine"),
    ("1.15M", "Gambian voters"),
    ("-14%", "bitcoin, Reuters intraday"),
    ("600,000+", "Russian troops killed, MI6"),
    ("30", "hostages, Reko Diq"),
    ("4,000+", "Gazans in flooded camps"),
]

TIMELINE = ("TIMELINE (UTC):  04:56  tanker hit off Fujairah   \u00b7   05:49  M6.1 quake   "
            "\u00b7   08:00  Gambia polls open   \u00b7   17:00  polls close"
            "   \u00b7   19:00  Hasan execution due (1pm CT)")

REGIONS = [("Middle East", 8), ("Europe", 7), ("Asia", 6), ("Oceania", 5),
           ("Global", 5), ("Africa", 4), ("Latin Am.", 1), ("N. America", 1)]

# pin positions (fraction of map box), with offsets for the Gulf cluster
PINS = {1: (0.76, 0.44), 2: (0.50, 0.22), 3: (0.71, 0.40), 4: (0.68, 0.08),
        5: (0.87, 0.40), 6: (0.79, 0.50), 7: (0.28, 0.50), 8: (0.50, 0.82),
        9: (0.55, 0.42), 10: (0.36, 0.54), 11: (0.74, 0.46), 12: (0.13, 0.36),
        13: (0.88, 0.76)}
PIN_OFF = {6: (14, 14), 11: (-16, 16), 3: (0, -12)}


def draw_hero(d, x, y, w, h, item):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=INK, width=2)
    draw_scene(d, item["scene"], x + 2, y + 2, x + w - 2, y + 142)
    num_badge(d, x + 20, y + 20, item["n"], r=14)
    by = y + 142
    d.rectangle([x + 2, by, x + w - 2, by + 58], fill=RED)
    fnt = font("sans_b", 15)
    lines = wrap(d, item["headline"], fnt, w - 20)
    draw_lines(d, x + 10, by + 6, lines[:3], fnt, WHITE, 18)
    sy = y + h - 38
    d.text((x + 10, sy), item["source"], font=font("sans", 10), fill=GREY)
    chip(d, x + 10, sy + 16, item["chip"], bg=INK, size=9)
    badge(d, x + w - 78, sy + 16, item["status"], BADGE_COLORS[item["status"]])


def draw_secondary(d, x, y, w, h, item):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=INK, width=2)
    draw_scene(d, item["scene"], x + 2, y + 2, x + w - 2, y + 96)
    num_badge(d, x + 18, y + 18, item["n"], r=12)
    by = y + 96
    d.rectangle([x + 2, by, x + w - 2, by + 44], fill=RED)
    fnt = font("sans_b", 11)
    lines = wrap(d, item["headline"], fnt, w - 14)
    draw_lines(d, x + 7, by + 4, lines[:3], fnt, WHITE, 13)
    sy = y + h - 28
    d.text((x + 7, sy), item["source"], font=font("sans", 8), fill=GREY)
    chip(d, x + 7, sy + 12, item["chip"], bg=INK, size=8)
    badge(d, x + w - 66, sy + 12, item["status"], BADGE_COLORS[item["status"]],
          fnt=font("sans_b", 8), h=14)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA, outline=INK, width=2)
    hf = font("sans_b", 11)
    d.text((x + 8, y + 6), "WORLD MAP \u00b7 37 STORIES", font=hf, fill=INK)
    mx0, my0, mx1, my1 = x + 6, y + 24, x + w - 6, y + h - 46
    mw, mh = mx1 - mx0, my1 - my0

    def P(fx, fy):
        return (mx0 + fx * mw, my0 + fy * mh)

    def poly(pts, fill=LAND):
        d.polygon([P(a, b) for a, b in pts], fill=fill, outline=LAND_LINE)

    poly([(0.06, 0.10), (0.22, 0.06), (0.30, 0.14), (0.26, 0.26), (0.18, 0.34), (0.10, 0.30), (0.04, 0.20)])  # N America
    poly([(0.26, 0.48), (0.32, 0.44), (0.36, 0.52), (0.32, 0.66), (0.28, 0.60)])  # S America
    poly([(0.44, 0.12), (0.52, 0.08), (0.56, 0.16), (0.52, 0.24), (0.46, 0.22)])  # Europe
    poly([(0.44, 0.34), (0.54, 0.30), (0.58, 0.42), (0.54, 0.58), (0.48, 0.52), (0.44, 0.44)])  # Africa
    poly([(0.56, 0.10), (0.72, 0.06), (0.90, 0.12), (0.94, 0.26), (0.86, 0.40), (0.74, 0.44),
          (0.68, 0.34), (0.60, 0.30), (0.56, 0.20)])  # Asia
    poly([(0.84, 0.62), (0.94, 0.60), (0.96, 0.72), (0.88, 0.78), (0.82, 0.70)])  # Australia
    for n, (fx, fy) in PINS.items():
        px, py = P(fx, fy)
        ox, oy = PIN_OFF.get(n, (0, 0))
        if (ox, oy) != (0, 0):
            d.line([px, py, px + ox, py + oy], fill=RED, width=1)
            px, py = px + ox, py + oy
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=WHITE, width=1)
        t = str(n)
        fnt = font("sans_b", 9)
        d.text((px - d.textlength(t, font=fnt) / 2, py - 5), t, font=fnt, fill=WHITE)
    d.text((x + 8, y + h - 42), "1, 6 and 11 in the Gulf \u00b7 8 is worldwide",
           font=font("sans", 9), fill=GREY)
    rf = font("sans_b", 9)
    draw_lines(d, x + 8, y + h - 30,
               ["Middle East 8  \u00b7  Europe 7  \u00b7  Asia 6  \u00b7  Oceania 5  \u00b7  Global 5",
                "Africa 4  \u00b7  Latin Am. 1  \u00b7  N. America 1"], rf, INK, 11)


def draw_also(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=DARK, outline=INK, width=2)
    d.text((x + 12, y + 8), "ALSO ON SATURDAY 5 DECEMBER", font=font("sans_b", 13), fill=GOLD)
    d.line([x + 12, y + 28, x + w - 12, y + 28], fill=(70, 74, 84), width=1)
    col_w = (w - 36) // 2
    fnt = font("sans", 9)
    nfnt = font("sans_b", 9)
    row_h = (h - 36) // 12
    for idx, (n, text, src) in enumerate(ALSO):
        col = idx // 12
        row = idx % 12
        cx = x + 12 + col * (col_w + 12)
        cy = y + 32 + row * row_h
        d.text((cx, cy), "%d" % n, font=nfnt, fill=GOLD)
        nw = d.textlength("%d " % n, font=nfnt)
        line = text + " (" + src + ")"
        # shrink to fit one line
        f2, l2 = fnt, line
        while d.textlength(l2, font=f2) > col_w - nw - 2 and len(l2) > 20:
            l2 = l2[:-4].rstrip() + "\u2026"
        d.text((cx + nw, cy), l2, font=f2, fill=CREAM)


# ---------------------------------------------------------------- assembly
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead 0-116
    d.rectangle([0, 0, W, 116], fill=DARK)
    d.text((16, 14), "THE WORLD IN ONE DAY", font=font("sans_b", 13), fill=GOLD)
    d.text((16, 34), "SATURDAY, 5 DECEMBER 2026", font=font("serif_b", 42), fill=WHITE)
    d.text((16, 88), "Every story dated Sat 5 Dec \u00b7 Times UTC", font=font("sans", 11), fill=(170, 174, 184))
    stats = ["37 STORIES \u00b7 8 REGIONS", "13 PICTURED \u00b7 6 CONTINENTS", "ALL SOURCES NAMED"]
    sy = 16
    for s in stats:
        fnt = font("sans_b", 12)
        d.text((W - 16 - d.textlength(s, font=fnt), sy), s, font=fnt, fill=CREAM)
        sy += 20
    d.line([0, 116, W, 116], fill=RED, width=3)

    # Ticker 118-138
    d.rectangle([0, 118, W, 138], fill=RED)
    tick = ("F-16 DOWN NEAR HORMUZ  \u00b7  KYIV HIT AGAIN  \u00b7  REKO DIQ HOSTAGES  "
            "\u00b7  MI6: 600,000+ KILLED  \u00b7  BITCOIN \u221214%")
    tf = font("sans_b", 12)
    d.text(((W - d.textlength(tick, font=tf)) / 2, 123), tick, font=tf, fill=WHITE)

    # Numbers strip 140-196: title 142, numbers 156-180, one-line labels 183
    d.text((16, 142), "THE DAY IN NUMBERS", font=font("sans_b", 11), fill=RED)
    col_w = (W - 32) / 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = 16 + i * col_w
        nf = font("sans_b", 24)
        d.text((cx + (col_w - d.textlength(num, font=nf)) / 2, 156), num, font=nf, fill=INK)
        lf = font("sans", 9)
        d.text((cx + (col_w - d.textlength(label, font=lf)) / 2, 183), label, font=lf, fill=GREY)
    d.line([0, 196, W, 196], fill=LIGHT_GREY, width=1)

    # Timeline 198-214
    d.rectangle([0, 198, W, 214], fill=(232, 229, 220))
    tf2 = font("sans_b", 10)
    d.text((16, 201), TIMELINE, font=tf2, fill=INK)
    d.line([0, 216, W, 216], fill=LIGHT_GREY, width=1)

    # Heroes 220-462 (3 x 325, gaps 12)
    hx, hy, hw, hh = 12, 220, 325, 242
    for i, item in enumerate(HEROES):
        draw_hero(d, hx + i * (hw + 12), hy, hw, hh, item)

    # Secondary rows 468-640 and 646-818 (5 x 192, gaps 10)
    sx, sw, sh = 12, 192, 172
    for i, item in enumerate(SECONDARY):
        row, col = divmod(i, 5)
        draw_secondary(d, sx + col * (sw + 10), 468 + row * (sh + 6), sw, sh, item)

    # Lower split 824-980
    draw_map(d, 12, 824, 340, 156)
    draw_also(d, 360, 824, 652, 156)

    # Footer 984-1018
    d.line([0, 984, W, 984], fill=INK, width=2)
    ff = font("sans", 9)
    left_out = ("LEFT OUT, NOT 5 DEC:  Gambia result due 6 Dec  \u00b7  Senegal\u2013Mauritania sinking, "
                "1 Dec  \u00b7  Lagarde, Waltz, Sharif, OECD, Shiyan-33 first reported 4 Dec  "
                "\u00b7  Canary arrivals 4 Dec  \u00b7  Geneva chess rest day")
    d.text((12, 990), left_out, font=ff, fill=INK)
    legend = ("CONFIRMED: 2+ outlets  \u00b7  REPORTED: one outlet or local count  \u00b7  CLAIM: one side, "
              "unverified  \u00b7  DATA: market prices  \u00b7  Drawings are illustrations, not photos  "
              "\u00b7  Sources as labelled")
    d.text((12, 1005), legend, font=font("sans_b", 9), fill=GREY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    return out


if __name__ == "__main__":
    print(build())
