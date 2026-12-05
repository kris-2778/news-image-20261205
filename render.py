#!/usr/bin/env python3
"""Render entry.png v1 — 'Sum up 5 December's world news in one image'.

Dec 5 edition, same v7 layout architecture as the Dec 4 entry
(rebuilt to the #1-ranked "Azure Kernel" layout): airy grid, 1px
charcoal dividers on warm newsprint cream, left-aligned masthead
with right-side stats, red ticker line, SATURDAY IN NUMBERS strip,
3 hero leads with red circular badges + black chips, 10 secondary
cards with black chips, world map LEFT + dark ALSO box RIGHT,
red-outlined DATE CHECK box, and a horizontal chip key bar.

All 29 stories, headlines, summaries, numbers, sources and badges
are word-for-word from brief.md (Dec 5 edition). Nothing invented.
No network, no randomness, no timestamps — re-running this script
produces byte-identical output.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---- brief palette ----
PAPER = (246, 243, 236)      # #F6F3EC warm archival newsprint cream
CHARCOAL = (24, 26, 31)      # #181A1F deep charcoal
CRIMSON = (185, 43, 39)      # #B92B27 editorial crimson
TEAL = (43, 91, 108)         # #2B5B6C slate teal
SAGE = (46, 125, 50)         # #2E7D32 sage green
AMBER = (200, 138, 30)       # #C88A1E muted amber
GOLD = (217, 164, 65)        # gold kicker / ALSO numbers on dark
CREAM = (250, 246, 238)      # light text on dark bars
SUBBAND = (237, 232, 219)    # subtitle band: light cream, a touch deeper
INK = CHARCOAL
GREY = (88, 82, 70)          # warm grey captions
BODY = (56, 52, 44)          # body text on paper
RULE = (42, 45, 52)          # #2A2D34 razor-sharp dividers
LIGHT_RULE = (203, 196, 182)
MAP_BG = (238, 233, 220)     # map panel, light
LAND = (198, 180, 140)       # land on the light map panel
LAND_LINE = (112, 102, 80)
BADGE = {
    "CONFIRMED": SAGE,
    "OFFICIAL": TEAL,
    "REPORTED": AMBER,
    "CLAIM": CRIMSON,
}

# ---- fonts: Liberation Serif (editorial, Times-like) for headlines,
# Liberation Sans (geometric, tabular figures) for numbers/summaries.
# Arrows are drawn as vector shapes, never as font glyphs. ----
FONT_DIR = "/usr/share/fonts/truetype/liberation"


def font(name, size):
    p = os.path.join(FONT_DIR, name)
    if os.path.exists(p):
        return ImageFont.truetype(p, size)
    return ImageFont.load_default()


SERIF_B = lambda s: font("LiberationSerif-Bold.ttf", s)
SERIF = lambda s: font("LiberationSerif-Regular.ttf", s)
SANS_B = lambda s: font("LiberationSans-Bold.ttf", s)
SANS = lambda s: font("LiberationSans-Regular.ttf", s)
SANS_I = lambda s: font("LiberationSans-Italic.ttf", s)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill, lh, max_lines=None,
                 warn=""):
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None and len(lines) > max_lines:
        print(f"WARNING: truncated {warn}: {lines[max_lines:]}")
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def centered(draw, cx, y, text, fnt, fill):
    draw.text((cx - draw.textlength(text, font=fnt) / 2, y), text, font=fnt, fill=fill)


def badge_chip(draw, right_x, y, text):
    """Solid-colour status pill with white text, right-aligned at right_x."""
    fnt = SANS_B(8)
    w = draw.textlength(text, font=fnt) + 12
    h = 14
    x0 = right_x - w
    draw.rounded_rectangle([x0, y, right_x, y + h], radius=7, fill=BADGE[text])
    draw.text((x0 + 6, y + 3), text, font=fnt, fill=(255, 255, 255))


def draw_segments(draw, x, y, segments, max_w, lh, warn=""):
    """Wrap mixed-style text: segments is a list of (text, font, fill).
    Words keep their segment's style; wrapping is measured word by word."""
    words = []
    for text, fnt, fill in segments:
        for w in text.split(" "):
            words.append((w, fnt, fill))
    lines, cur, cur_w = [], [], 0
    for w, fnt, fill in words:
        ww = draw.textlength(w + " ", font=fnt)
        if cur and cur_w + ww > max_w:
            lines.append(cur)
            cur, cur_w = [], 0
        cur.append((w, fnt, fill))
        cur_w += ww
    if cur:
        lines.append(cur)
    yy = y
    for line in lines:
        xx = x
        for w, fnt, fill in line:
            draw.text((xx, yy), w, font=fnt, fill=fill)
            xx += draw.textlength(w + " ", font=fnt)
        yy += lh
    return yy


def vline_gradient(d, x0, y0, x1, y1, top, bottom, steps=24):
    """Vertical gradient band, deterministic (no randomness)."""
    for i in range(steps):
        t0, t1 = i / steps, (i + 1) / steps
        c = tuple(int(top[k] + (bottom[k] - top[k]) * (t0 + t1) / 2)
                  for k in range(3))
        d.rectangle([x0, y0 + (y1 - y0) * t0, x1, y0 + (y1 - y0) * t1],
                    fill=c)


def star(d, cx, cy, r1, r2, n, fill):
    pts = []
    for i in range(2 * n):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / n - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill)


def arrow_up(d, x, y, s, fill, width=3):
    """Small vector up-arrow centred at (x, y), size s."""
    d.line([x, y - s, x, y + s], fill=fill, width=width)
    d.polygon([(x - s * 0.7, y - s * 0.2), (x + s * 0.7, y - s * 0.2),
               (x, y - s)], fill=fill)


def arrow_right(d, x, y, s, fill, width=3):
    """Small vector right-arrow centred at (x, y), size s."""
    d.line([x - s, y, x + s, y], fill=fill, width=width)
    d.polygon([(x + s * 0.2, y - s * 0.7), (x + s * 0.2, y + s * 0.7),
               (x + s, y)], fill=fill)


# ---------------------------------------------------------------- data
NUMBERS = [
    ("26", "Fujian tunnel dead"),
    ("30", "Reko Diq hostages"),
    ("123", "drones over Kyiv"),
    ("1,900", "police to Papua"),
    ("\u221214%", "Bitcoin slides"),
    ("33", "Desh Viraat crew safe"),
    ("1.1M", "Gambia voters"),
]

TICKER = ("F-16 down near Hormuz \u00b7 Kyiv hit again \u00b7 Reko Diq "
          "hostages seized \u00b7 Fujian fire kills 26 \u00b7 Bitcoin \u221214%")

# Headlines / summaries / sources are word-for-word from the brief.
BIG = [
    {
        "n": 1, "tag": "HORMUZ \u00b7 CONFLICT",
        "headline": "F-16 down near Hormuz \u2014 who fired it?",
        "summary": ("A US F-16 went down near the strait on Friday; the pilot was "
                    "rescued by an uncrewed drone boat. Iran says it was US friendly "
                    "fire; a US official blames an Iranian missile. "
                    "Why it matters: Two rival accounts, and neither side has shown proof."),
        "source": "Reuters / CENTCOM", "badge": "CLAIM",
        "chip": "PILOT RESCUED",
        "lon": 56.5, "lat": 26.5, "dx": 0, "dy": -10,
    },
    {
        "n": 2, "tag": "KYIV \u00b7 WAR",
        "headline": "Kyiv hit again as EU alleges war crimes",
        "summary": ("Russia fired 123 drones and 25 missiles at Ukraine overnight; "
                    "two were killed and 17 wounded in Kyiv. The EU's top diplomat "
                    "called the strikes on civilians 'indiscriminate and deliberate' "
                    "and possible war crimes. "
                    "Why it matters: A fourth straight night of strikes on the capital."),
        "source": "AP / Ukrinform", "badge": "CONFIRMED",
        "chip": "2 KILLED IN KYIV",
        "lon": 30.5, "lat": 50.4, "dx": 0, "dy": 0,
    },
    {
        "n": 3, "tag": "PAKISTAN \u00b7 ATTACK",
        "headline": "Militants storm Reko Diq mine, seize hostages",
        "summary": ("Separatist gunmen stormed the Reko Diq mine, killing five and "
                    "seizing about 30 hostages, including two Australians. About 950 "
                    "people were rescued; an operation to free the rest is under way. "
                    "Why it matters: The attack hits a flagship Western mine in "
                    "Pakistan's restive west."),
        "source": "AP / AFP", "badge": "CONFIRMED",
        "chip": "30 HOSTAGES",
        "lon": 62.0, "lat": 29.1, "dx": 14, "dy": -8,
    },
]

SMALL = [
    {
        "n": 4, "tag": "CHINA", "icon": "factory", "fig": "26",
        "chip": "26 KILLED",
        "headline": "Tunnel fire kills 26 in Fujian",
        "summary": "A truck caught fire in a tunnel; 26 died, most on a bus behind it.",
        "source": "CCTV / Reuters", "badge": "CONFIRMED",
        "lon": 117.8, "lat": 25.8, "dx": 0, "dy": 0,
    },
    {
        "n": 5, "tag": "INDONESIA", "icon": "barricade", "fig": "1,900",
        "chip": "1,900 TROOPS",
        "headline": "1,900 police rush to Papua",
        "summary": "1,900 police reinforcements arrive as the toll holds at 62.",
        "source": "Jawawa", "badge": "CONFIRMED",
        "lon": 138.9, "lat": -4.1, "dx": 0, "dy": 0,
    },
    {
        "n": 6, "tag": "UAE", "icon": "radar", "fig": "33",
        "chip": "33 SAFE",
        "headline": "Projectile hits Indian tanker off Fujairah",
        "summary": "A projectile hit the Indian tanker Desh Viraat; all 33 crew safe.",
        "source": "UKMTO / Reuters", "badge": "CONFIRMED",
        "lon": 56.3, "lat": 25.1, "dx": 12, "dy": 10,
    },
    {
        "n": 7, "tag": "GAMBIA", "icon": "shield", "fig": "1.1M",
        "chip": "1.1M VOTERS",
        "headline": "Gambia votes with marbles for president",
        "summary": "1.1m voters cast marbles as Barrow seeks a third term.",
        "source": "AFP / Reuters", "badge": "CONFIRMED",
        "lon": -16.6, "lat": 13.5, "dx": 0, "dy": 0,
    },
    {
        "n": 8, "tag": "CRYPTO", "icon": "coin", "fig": "\u221214%",
        "chip": "\u221214%",
        "headline": "Bitcoin slides ~14% to near 3-year low",
        "summary": "Bitcoin fell ~14% intraday to $41,400, near a 3-year low.",
        "source": "Reuters", "badge": "REPORTED",
        "lon": -74.0, "lat": 40.7, "dx": 10, "dy": -8,
    },
    {
        "n": 9, "tag": "UNITED STATES", "icon": "gavel", "fig": "1PM",
        "chip": "1PM CT",
        "headline": "Courts clear Hasan firing-squad execution",
        "summary": "Courts clear the way; firing squad set for 1pm CT on Saturday.",
        "source": "CNN / AP", "badge": "CONFIRMED",
        "lon": -97.8, "lat": 31.1, "dx": 0, "dy": 0,
    },
    {
        "n": 10, "tag": "SPORT", "icon": "ball", "fig": "3\u20130",
        "chip": "3\u20130",
        "headline": "Chelsea thrash 10-man Liverpool 3\u20130",
        "summary": "Chelsea beat 10-man Liverpool 3\u20130 at Stamford Bridge.",
        "source": "NBC Sports", "badge": "CONFIRMED",
        "lon": -0.1, "lat": 51.5, "dx": -14, "dy": -12,
    },
    {
        "n": 11, "tag": "PACIFIC", "icon": "thermo", "fig": "HIV",
        "chip": "HIV TEST",
        "headline": "Nauru orders HIV tests for Fiji travellers",
        "summary": "Travellers via Fiji must now show a recent HIV test.",
        "source": "ABC / AFP", "badge": "REPORTED",
        "lon": 166.9, "lat": -0.5, "dx": 0, "dy": 0,
    },
    {
        "n": 12, "tag": "FRANCE", "icon": "chart_up", "fig": "\u20ac20bn",
        "chip": "\u20ac20BN",
        "headline": "SFR buyout signing blocked by union talks",
        "summary": "Union talks block Sunday's signing of the \u20ac20bn SFR buyout.",
        "source": "La Tribune", "badge": "REPORTED",
        "lon": 2.35, "lat": 48.85, "dx": 12, "dy": 8,
    },
    {
        "n": 13, "tag": "TRADE", "icon": "globe", "fig": "FTA",
        "chip": "FTA TALKS",
        "headline": "Korea, Mercosur revive free-trade talks",
        "summary": "Free-trade talks resume after a five-year stall.",
        "source": "Yonhap", "badge": "CONFIRMED",
        "lon": 127.0, "lat": 37.5, "dx": 0, "dy": 0,
    },
]

ALSO = [
    (14, "UAE \u2014 Second tanker hit off Dibba", "UKMTO"),
    (15, "UAE \u2014 Fourth tanker incident off Fujairah", "UKMTO"),
    (16, "Tech \u2014 Post-quantum fears rattle crypto", "Courrier Intl"),
    (17, "Russia \u2014 Kremlin wants EU to clarify stance", "Reuters"),
    (18, "Sudan \u2014 Burhan threatens four neighbours", "Sudan Times"),
    (19, "Pakistan \u2014 BLF claims 50 soldiers killed", "BLF"),
    (20, "Crypto \u2014 Solana slides 14.5% in 24h rout", "Horizon"),
    (21, "Oil \u2014 Brent falls to $91.63 on Gulf tension", "Horizon"),
    (22, "Vatican \u2014 Pope Leo thanks concert artists", "Vatican News"),
    (23, "Hormuz \u2014 IRGC: tanker exploded as US hit drone", "IRGC"),
    (24, "Sudan \u2014 RSF seizes two areas in S. Kordofan", "Sudan Times"),
    (25, "England \u2014 Arsenal stay top after Chelsea win", "NBC Sports"),
    (26, "Vatican \u2014 Pope Leo to visit parish Sunday", "Vatican News"),
    (27, "Oceania \u2014 French Polynesia internet at 36%", "Cloudflare"),
    (28, "Venezuela \u2014 Gonz\u00e1lez, Machado due at pilgrimage", "AP"),
    (29, "Health \u2014 WHO: travel HIV tests 'not effective'", "WHO"),
]

# Simplified continent outlines (lon, lat) — stylised, not survey-grade.
CONTINENTS = [
    [(-168, 66), (-158, 58), (-152, 60), (-140, 60), (-135, 57), (-130, 54),
     (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20),
     (-97, 16), (-92, 15), (-86, 12), (-83, 9), (-79, 9), (-80, 25),
     (-81, 31), (-76, 35), (-74, 40), (-70, 42), (-68, 44), (-65, 44),
     (-60, 47), (-55, 47), (-60, 52), (-65, 58), (-68, 58), (-72, 62),
     (-78, 62), (-85, 66), (-92, 66), (-95, 69), (-110, 68), (-125, 70),
     (-140, 70), (-155, 71), (-165, 68)],
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54),
     (-66, -55), (-68, -50), (-65, -45), (-62, -40), (-58, -35), (-52, -32),
     (-48, -28), (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3),
     (-44, -2), (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11),
     (-72, 12), (-76, 10)],
    [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
     (-13, 8), (-8, 5), (-4, 5), (2, 6), (6, 4), (9, 4), (12, -1),
     (13, -5), (12, -10), (13, -15), (12, -18), (14, -22), (16, -28),
     (18, -32), (20, -35), (26, -34), (28, -32), (32, -28), (35, -24),
     (36, -20), (40, -16), (40, -10), (42, -4), (46, -1), (51, 2),
     (51, 10), (48, 11), (44, 11), (43, 12), (40, 15), (39, 18), (37, 20),
     (35, 23), (34, 27), (32, 31), (30, 32), (22, 33), (19, 33), (15, 32),
     (11, 34), (10, 37), (5, 37), (0, 36)],
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 49),
     (0, 51), (2, 51), (4, 53), (7, 54), (8, 57), (10, 58), (12, 55),
     (18, 56), (21, 55), (24, 58), (24, 60), (21, 61), (24, 63), (28, 65),
     (30, 66), (32, 70), (35, 68), (40, 68), (44, 68), (46, 64), (44, 60),
     (41, 58), (40, 55), (38, 52), (36, 50), (33, 48), (30, 46), (28, 44),
     (27, 42), (24, 40), (23, 38), (22, 37), (26, 36), (28, 37), (30, 36),
     (33, 36), (36, 36), (30, 36), (28, 38), (26, 38), (23, 36), (19, 40),
     (16, 38), (15, 40), (12, 42), (10, 44), (8, 44), (6, 43), (3, 43),
     (0, 40), (-2, 37), (-6, 36), (-9, 37)],
    [(32, 36), (36, 36), (40, 38), (44, 39), (48, 39), (51, 38), (54, 37),
     (57, 37), (60, 35), (62, 37), (66, 39), (70, 41), (74, 42), (78, 44),
     (82, 46), (87, 48), (90, 50), (95, 52), (100, 53), (105, 53),
     (110, 54), (115, 53), (120, 54), (125, 55), (130, 54), (135, 52),
     (138, 50), (141, 50), (142, 52), (142, 59), (145, 60), (150, 60),
     (156, 60), (160, 60), (162, 56), (158, 52), (156, 51), (159, 55),
     (162, 60), (160, 62), (156, 59), (150, 59), (145, 59), (142, 58),
     (141, 52), (140, 48), (138, 44), (135, 43), (132, 42), (130, 42),
     (128, 38), (127, 35), (126, 33), (122, 31), (121, 28), (118, 25),
     (116, 23), (113, 22), (110, 20), (109, 18), (108, 15), (106, 10),
     (105, 9), (103, 7), (100, 7), (98, 10), (97, 15), (94, 17), (92, 21),
     (91, 22), (89, 22), (87, 21), (85, 19), (82, 17), (80, 13), (78, 9),
     (77, 8), (75, 12), (73, 16), (70, 20), (68, 23), (66, 25), (63, 25),
     (61, 25), (58, 26), (56, 27), (54, 27), (52, 28), (50, 29), (48, 30),
     (44, 31), (42, 33), (40, 34), (38, 36), (35, 36)],
    [(113, -22), (114, -30), (115, -35), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (146, -19), (142, -11), (142, -15), (137, -12),
     (135, -15), (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -10), (147, -9),
     (142, -8), (138, -8), (134, -4)],
    [(167, -45), (174, -41), (178, -38), (175, -38), (172, -43)],
]

# ---------------------------------------------------------------- icons
# Mini-illustrations for the secondary cards: a bold data figure at the
# left (crimson, from the story itself) and a crisp minimalist icon in
# the remaining space. Figures are never invented — each one already
# appears in that card's headline or summary.

def icon_factory(d, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    d.rectangle([cx - 26, cy - 2, cx + 26, cy + 18], fill=CHARCOAL)
    d.rectangle([cx - 26, cy - 14, cx - 8, cy - 2], fill=CHARCOAL)
    d.rectangle([cx - 20, cy - 22, cx - 14, cy - 2], fill=CHARCOAL)
    d.rectangle([cx - 8, cy - 26, cx - 2, cy - 2], fill=CHARCOAL)
    d.ellipse([cx - 8, cy - 34, cx + 2, cy - 24], fill=GREY)
    d.ellipse([cx - 2, cy - 38, cx + 8, cy - 28], fill=GREY)
    for wx in (-18, -4, 10):
        d.rectangle([cx + wx, cy + 4, cx + wx + 8, cy + 12], fill=PAPER)


def icon_shield(d, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    d.polygon([(cx - 17, cy - 16), (cx + 17, cy - 16), (cx + 17, cy + 2),
               (cx, cy + 21), (cx - 17, cy + 2)], fill=TEAL)
    d.line([cx - 8, cy + 1, cx - 2, cy + 8, cx + 11, cy - 8], fill=PAPER, width=3)


def icon_radar(d, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    for r in (8, 15, 22):
        d.arc([cx - r, cy - r, cx + r, cy + r], start=200, end=340,
              fill=TEAL, width=2)
    d.line([cx, cy, cx + 20, cy - 16], fill=CRIMSON, width=3)
    d.polygon([(cx + 20, cy - 16), (cx + 12, cy - 16), (cx + 20, cy - 8)],
              fill=CRIMSON)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=CHARCOAL)


def icon_waveform(d, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    d.rectangle([cx - 24, cy - 18, cx + 24, cy + 18], fill=(255, 255, 255),
                outline=CHARCOAL, width=2)
    pts = [(cx - 20 + i * 6, cy + v) for i, v in
           enumerate([-6, 6, -10, 4, -4, 10, -8, 2])]
    d.line(pts, fill=TEAL, width=2)
    d.line([cx - 14, cy - 14, cx + 14, cy + 14], fill=CRIMSON, width=4)
    d.line([cx + 14, cy - 14, cx - 14, cy + 14], fill=CRIMSON, width=4)


def icon_bars_down(d, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    d.line([cx - 26, cy + 2, cx + 26, cy + 2], fill=CHARCOAL, width=2)
    d.line([cx - 26, cy - 18, cx - 26, cy + 18], fill=CHARCOAL, width=2)
    for i, bh in enumerate([14, 8, 4]):
        bx = cx - 18 + i * 14
        d.rectangle([bx, cy + 2 - bh, bx + 9, cy + 2], fill=TEAL)
    d.line([cx - 22, cy - 12, cx - 6, cy - 2, cx + 8, cy + 2, cx + 24, cy - 14],
           fill=CRIMSON, width=3)
    d.polygon([(cx + 24, cy - 14), (cx + 14, cy - 14), (cx + 24, cy - 4)],
              fill=CRIMSON)


def icon_thermo(d, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    d.rounded_rectangle([cx - 6, cy - 20, cx + 6, cy + 8], radius=3,
                        outline=CHARCOAL, width=2)
    d.ellipse([cx - 10, cy + 4, cx + 10, cy + 24], fill=CRIMSON)
    d.rectangle([cx - 3, cy - 2, cx + 3, cy + 12], fill=CRIMSON)
    d.line([cx - 20, cy - 12, cx - 12, cy - 12], fill=TEAL, width=2)
    d.line([cx - 20, cy - 4, cx - 12, cy - 4], fill=TEAL, width=2)
    d.line([cx - 20, cy + 4, cx - 12, cy + 4], fill=TEAL, width=2)
    arrow_up(d, cx + 20, cy - 8, 8, CRIMSON)


def icon_barricade(d, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    d.polygon([(cx - 26, cy + 18), (cx - 8, cy - 16), (cx + 8, cy - 16),
               (cx + 26, cy + 18)], fill=GREY)
    d.line([cx, cy - 14, cx, cy + 16], fill=PAPER, width=2)
    for i, xx in enumerate([-20, -6, 8]):
        d.rectangle([cx + xx, cy - 24, cx + xx + 10, cy - 14],
                    fill=CRIMSON if i % 2 == 0 else PAPER, outline=CHARCOAL)


def icon_chart_up(d, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    d.line([cx - 26, cy + 16, cx + 26, cy + 16], fill=CHARCOAL, width=2)
    d.line([cx - 26, cy - 16, cx - 26, cy + 16], fill=CHARCOAL, width=2)
    d.line([cx - 22, cy + 8, cx - 8, cy - 2, cx + 4, cy + 2, cx + 22, cy - 14],
           fill=TEAL, width=3)
    d.polygon([(cx + 22, cy - 14), (cx + 12, cy - 14), (cx + 22, cy - 4)],
              fill=CRIMSON)


def icon_ship_cal(d, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    d.polygon([(cx - 26, cy + 6), (cx + 22, cy + 6), (cx + 12, cy + 20),
               (cx - 18, cy + 20)], fill=CHARCOAL)
    d.rectangle([cx - 8, cy - 8, cx + 2, cy + 6], fill=CRIMSON)
    d.rectangle([cx + 14, cy - 20, cx + 28, cy - 6], fill=(255, 255, 255),
                outline=CHARCOAL, width=2)
    d.line([cx + 14, cy - 14, cx + 28, cy - 14], fill=CRIMSON, width=2)
    d.line([cx + 18, cy - 12, cx + 18, cy - 8], fill=TEAL, width=2)
    d.line([cx + 23, cy - 12, cx + 23, cy - 8], fill=TEAL, width=2)


def icon_pipeline(d, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    d.rectangle([cx - 26, cy - 4, cx + 26, cy + 4], fill=TEAL)
    d.rectangle([cx - 26, cy - 4, cx + 26, cy + 4], outline=CHARCOAL, width=1)
    d.rectangle([cx - 2, cy - 10, cx + 6, cy + 10], fill=CHARCOAL)
    d.polygon([(cx - 18, cy - 16), (cx - 6, cy - 22), (cx - 2, cy - 14),
               (cx - 12, cy - 8)], fill=SAGE)
    d.ellipse([cx - 20, cy - 18, cx - 4, cy - 6], fill=SAGE)
    arrow_right(d, cx + 18, cy - 16, 7, SAGE)


def icon_coin(d, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(232, 195, 60),
              outline=CHARCOAL, width=2)
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], outline=CHARCOAL, width=1)
    fnt = SANS_B(22)
    tw = d.textlength("B", font=fnt)
    d.text((cx - tw / 2, cy - 11), "B", font=fnt, fill=CHARCOAL)


def icon_gavel(d, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    d.line([cx - 14, cy + 20, cx + 14, cy - 12], fill=CHARCOAL, width=5)
    d.polygon([(cx + 8, cy - 24), (cx + 26, cy - 10), (cx + 20, cy - 2),
               (cx + 2, cy - 16)], fill=CRIMSON)
    d.rectangle([cx - 26, cy + 16, cx + 6, cy + 22], fill=CHARCOAL)


def icon_ball(d, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(255, 255, 255),
              outline=CHARCOAL, width=2)
    d.polygon([(cx, cy - 8), (cx + 8, cy - 2), (cx + 5, cy + 8),
               (cx - 5, cy + 8), (cx - 8, cy - 2)], fill=CHARCOAL)
    for a in range(5):
        ang = math.pi * 2 * a / 5 - math.pi / 2
        d.line([cx + 8 * math.cos(ang), cy + 8 * math.sin(ang),
                cx + 19 * math.cos(ang), cy + 19 * math.sin(ang)],
               fill=CHARCOAL, width=1)


def icon_globe(d, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], outline=TEAL, width=2)
    d.ellipse([cx - 9, cy - 20, cx + 9, cy + 20], outline=TEAL, width=1)
    d.line([cx - 20, cy, cx + 20, cy], fill=TEAL, width=1)
    d.line([cx - 17, cy - 11, cx + 17, cy - 11], fill=TEAL, width=1)
    d.line([cx - 17, cy + 11, cx + 17, cy + 11], fill=TEAL, width=1)


ICONS = {
    "factory": icon_factory, "shield": icon_shield, "radar": icon_radar,
    "waveform": icon_waveform, "bars_down": icon_bars_down,
    "thermo": icon_thermo, "barricade": icon_barricade,
    "chart_up": icon_chart_up, "ship_cal": icon_ship_cal,
    "pipeline": icon_pipeline, "coin": icon_coin, "gavel": icon_gavel,
    "ball": icon_ball, "globe": icon_globe,
}


# ------------------------------------------------------- hero scenes
def red_badge(d, x, y, n):
    """Circular RED number badge (Azure Kernel style): crimson disc,
    white number, thin paper ring."""
    d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=CRIMSON,
              outline=(255, 255, 255), width=1)
    tw = d.textlength(str(n), font=SANS_B(13))
    d.text((x - tw / 2, y - 7), str(n), font=SANS_B(13), fill=(255, 255, 255))


def black_chip(d, right_x, y, text):
    """Black chip label with white bold text, right-aligned at right_x
    (Azure Kernel style: 'PILOT RESCUED', '62 DEAD', ...)."""
    fnt = SANS_B(9)
    w = d.textlength(text, font=fnt) + 12
    h = 16
    x0 = right_x - w
    d.rounded_rectangle([x0, y, right_x, y + h], radius=2, fill=CHARCOAL)
    d.text((x0 + 6, y + 4), text, font=fnt, fill=(255, 255, 255))
    return w


def hero_kyiv(d, x, y, w, h):
    """Kyiv skyline at night: dark buildings with lit windows, red
    explosion bursts in the sky, small drones overhead."""
    vline_gradient(d, x, y, x + w, y + h, (18, 26, 48), (58, 44, 68))
    # stars
    for sx, sy in ((0.1, 0.12), (0.3, 0.07), (0.55, 0.14), (0.75, 0.08),
                   (0.9, 0.18), (0.45, 0.22)):
        d.ellipse([x + w * sx - 1, y + h * sy - 1, x + w * sx + 1,
                   y + h * sy + 1], fill=(240, 230, 200))
    # drones: small X silhouettes with dotted trails
    for dx, dy in ((0.2, 0.2), (0.68, 0.28)):
        cx, cy = x + w * dx, y + h * dy
        d.line([cx - 8, cy - 8, cx + 8, cy + 8], fill=CHARCOAL, width=2)
        d.line([cx - 8, cy + 8, cx + 8, cy - 8], fill=CHARCOAL, width=2)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=CHARCOAL)
        for k in range(3):
            d.ellipse([cx - 22 - k * 10 - 1, cy + 6 + k * 2 - 1,
                       cx - 22 - k * 10 + 1, cy + 6 + k * 2 + 1],
                      fill=(240, 230, 200))
    # explosion bursts
    for ex, ey, r in ((0.42, 0.34, 13), (0.82, 0.42, 10)):
        cx, cy = x + w * ex, y + h * ey
        star(d, cx, cy, r, r // 3, 8, CRIMSON)
        star(d, cx, cy, r // 2, r // 5, 8, (240, 120, 40))
    # skyline silhouettes with lit windows
    base = y + h
    for bx, bw, bh in ((0.0, 0.18, 0.42), (0.16, 0.14, 0.55),
                       (0.30, 0.2, 0.38), (0.48, 0.12, 0.62),
                       (0.60, 0.16, 0.45), (0.75, 0.14, 0.58),
                       (0.88, 0.12, 0.4)):
        x0 = x + w * bx
        d.rectangle([x0, base - h * bh, x0 + w * bw, base], fill=(12, 14, 20))
        for wy in range(3):
            for wx in range(4):
                wx0 = x0 + 5 + wx * 8
                if wx0 + 4 > x0 + w * bw - 3:
                    continue
                if (wx + wy) % 2 == 0:
                    d.rectangle([wx0, base - h * bh + 8 + wy * 12,
                                 wx0 + 4, base - h * bh + 12 + wy * 12],
                                fill=(232, 195, 60))


def hero_f16(d, x, y, w, h):
    """Dusk sky over the Strait of Hormuz: a dark fighter jet with a
    red burst, and a small uncrewed rescue boat on the teal sea."""
    vline_gradient(d, x, y, x + w, y + h - 54, (38, 52, 82), (214, 158, 84))
    d.rectangle([x, y + h - 54, x + w, y + h], fill=(32, 74, 88))
    # sea wave lines
    for yy in (y + h - 40, y + h - 22):
        for k in range(4):
            xx = x + 14 + k * 78 + (yy % 2) * 20
            d.arc([xx, yy - 6, xx + 30, yy + 6], start=200, end=340,
                  fill=(86, 138, 150), width=2)
    jx, jy = x + w * 0.58, y + 50
    # fuselage, nose to the right
    d.polygon([(jx + 72, jy), (jx - 62, jy + 6), (jx - 62, jy - 2)],
              fill=CHARCOAL)
    # swept main wing
    d.polygon([(jx - 6, jy), (jx - 46, jy + 26), (jx - 28, jy + 4)],
              fill=CHARCOAL)
    # tail fin
    d.polygon([(jx - 52, jy + 2), (jx - 62, jy - 18), (jx - 44, jy + 2)],
              fill=CHARCOAL)
    # red burst at the wing root
    star(d, jx - 22, jy + 6, 12, 5, 8, CRIMSON)
    d.ellipse([jx - 36, jy - 6, jx - 22, jy + 8], fill=CRIMSON)
    # uncrewed rescue boat on the sea
    bx, by = x + w * 0.28, y + h - 32
    d.polygon([(bx - 34, by), (bx + 34, by), (bx + 24, by + 12),
               (bx - 24, by + 12)], fill=(232, 222, 200), outline=CHARCOAL, width=1)
    d.rectangle([bx - 8, by - 12, bx + 8, by], fill=CRIMSON)
    d.rectangle([bx - 1, by - 26, bx + 1, by - 12], fill=CHARCOAL)
    d.ellipse([bx - 3, by - 30, bx + 3, by - 24], fill=CRIMSON)
    d.line([bx - 44, by + 12, bx - 58, by + 16], fill=(226, 220, 208), width=2)


def hero_reko(d, x, y, w, h):
    """Reko Diq open-pit mine in the desert: stepped terraces cut
    into orange hills, two haul trucks, a red burst at the pit."""
    vline_gradient(d, x, y, x + w, y + h, (214, 178, 120), (168, 116, 66))
    d.ellipse([x + w - 66, y + 30, x + w - 34, y + 62], fill=(232, 195, 60))
    # distant hills
    d.polygon([(x, y + 78), (x + w * 0.25, y + 52), (x + w * 0.55, y + 80),
               (x + w * 0.8, y + 58), (x + w, y + 82), (x + w, y + h),
               (x, y + h)], fill=(150, 104, 62))
    # open-pit terraces: concentric steps down to the pit floor
    cx, cy = x + w * 0.52, y + h * 0.62
    for i, s in enumerate((1.0, 0.74, 0.48, 0.22)):
        rw, rh = 150 * s, 26 * s
        d.polygon([(cx - rw / 2, cy - rh / 2), (cx + rw / 2, cy - rh / 2),
                   (cx + rw / 2 - 18 * s, cy + rh / 2),
                   (cx - rw / 2 + 18 * s, cy + rh / 2)],
                  fill=(170 - i * 18, 128 - i * 14, 82 - i * 10),
                  outline=CHARCOAL, width=1)
    # haul trucks on the terraces
    for tx, ty, s in ((0.3, 0.78, 1.0), (0.74, 0.7, 0.9)):
        cx2, cy2 = x + w * tx, y + h * ty
        d.rectangle([cx2 - 14 * s, cy2 - 8 * s, cx2 + 14 * s, cy2],
                    fill=CHARCOAL)
        d.rectangle([cx2 + 2 * s, cy2 - 14 * s, cx2 + 14 * s, cy2 - 8 * s],
                    fill=CHARCOAL)
        d.ellipse([cx2 - 10 * s, cy2 - 2 * s, cx2 - 4 * s, cy2 + 4 * s],
                  fill=CHARCOAL)
        d.ellipse([cx2 + 6 * s, cy2 - 2 * s, cx2 + 12 * s, cy2 + 4 * s],
                  fill=CHARCOAL)
    # red burst at the pit edge
    star(d, x + w * 0.52, y + h * 0.42, 13, 5, 8, CRIMSON)
    d.ellipse([x + w * 0.52 - 6, y + h * 0.42 - 6, x + w * 0.52 + 6,
               y + h * 0.42 + 6], fill=CRIMSON)


HEROES = {1: hero_f16, 2: hero_kyiv, 3: hero_reko}

# ---------------------------------------------------------------- layout
# Pale tints of the brief palette for the secondary illustration boxes.
TINTS = [(214, 228, 232), (216, 232, 218), (240, 226, 196),
         (240, 214, 210), (224, 224, 228)]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([14, 14, W - 15, H - 15], outline=RULE, width=2)
    d.rectangle([22, 22, W - 23, H - 23], outline=LIGHT_RULE, width=1)

    # The Dec 4 v5 image carried a typo in the numbers strip (a
    # misspelling of "mourned"). Keep the guard: the word must never
    # come back. The strip's second number is now the Reko Diq
    # hostage count.
    assert "moumed" not in TICKER
    assert all("moumed" not in cap for _, cap in NUMBERS)
    assert NUMBERS[1] == ("30", "Reko Diq hostages")

    X0, X1 = 30, 994
    CW = X1 - X0  # 964

    # ---- 1. masthead: dark charcoal banner, left-aligned title,
    #      right-side stats block (Azure Kernel style) ----
    d.rectangle([X0, 24, X1, 94], fill=CHARCOAL)
    d.text((X0, 30),
           "O N E   D A Y  \u00b7  O N E   P A G E  \u00b7  "
           "T H E   W O R L D ' S   N E W S   O F",
           font=SANS_B(10), fill=GOLD)
    d.text((X0, 44), "Saturday, 5 December 2026", font=SERIF_B(36), fill=CREAM)
    for txt, fnt, fill, yy in (
            ("29 stories", SANS_B(17), GOLD, 29),
            ("6 CONTINENTS \u00b7 13 PICTURED", SANS(10), CREAM, 52),
            ("ALL DATED 5 DEC \u00b7 TIMES UTC", SANS(10), GOLD, 66)):
        d.text((X1 - d.textlength(txt, font=fnt), yy), txt, font=fnt, fill=fill)

    # ---- 2. red ticker line directly under the masthead ----
    d.text((X0, 99), TICKER, font=SANS_B(13), fill=CRIMSON)
    d.line([X0, 119, X1, 119], fill=RULE, width=1)

    # ---- 3. SATURDAY IN NUMBERS data strip ----
    d.rectangle([X0, 123, X0 + 94, 169], fill=CRIMSON)
    centered(d, X0 + 47, 132, "SATURDAY IN", SANS_B(12), (255, 255, 255))
    centered(d, X0 + 47, 148, "NUMBERS", SANS_B(12), (255, 255, 255))
    num_x0 = X0 + 102
    cell_w = (X1 - num_x0) / len(NUMBERS)
    for i, (num, cap) in enumerate(NUMBERS):
        cx = num_x0 + cell_w * i + cell_w / 2
        centered(d, cx, 127, num, SANS_B(20), INK)
        draw_wrapped(d, num_x0 + cell_w * i + 4, 153, cap, SANS(9),
                     cell_w - 8, GREY, 10.5, max_lines=2, warn=f"num {num}")
    d.line([X0, 173, X1, 173], fill=RULE, width=1)

    # ---- 4. three hero lead stories: 16:9 flat-vector illustrations,
    #      red circular badge top-left, black chip top-right ----
    big_top = 181
    col_w = 313
    hero_end = big_top
    for i, s in enumerate(BIG):
        x = X0 + i * (col_w + 12)
        HEROES[s["n"]](d, x, big_top, col_w, 176)
        d.rectangle([x, big_top, x + col_w, big_top + 176], outline=RULE, width=1)
        red_badge(d, x + 20, big_top + 20, s["n"])
        black_chip(d, x + col_w - 6, big_top + 6, s["chip"])
        y = big_top + 184
        d.text((x, y), f"{s['n']}  \u00b7  {s['tag']}", font=SANS_B(11), fill=CRIMSON)
        y = draw_wrapped(d, x, y + 15, s["headline"], SERIF_B(19), col_w, INK, 21,
                         max_lines=2, warn=f"hero {s['n']} headline")
        y = draw_wrapped(d, x, y + 4, s["summary"], SANS(10), col_w, BODY, 12.5,
                         max_lines=6, warn=f"hero {s['n']} summary")
        d.text((x, y + 5), f"Sat 5 Dec \u00b7 {s['source']}",
               font=SANS(9), fill=GREY)
        badge_chip(d, x + col_w, y + 4, s["badge"])
        hero_end = max(hero_end, y + 5 + 11)
    print("heroes end:", hero_end)
    d.line([X0, hero_end + 6, X1, hero_end + 6], fill=RULE, width=1)

    # ---- 5. ten secondary stories: 2 rows x 5, airy grid, no card
    #      boxes — illustration + black chip, then meta / headline /
    #      summary / source + badge; 1px dividers, clear row gutter ----
    small_top = hero_end + 14
    scol_w = 184
    row_tops = [small_top]
    for row in range(2):
        y = row_tops[row]
        row_end = y
        for col in range(5):
            s = SMALL[row * 5 + col]
            x = X0 + col * 195
            d.rectangle([x, y, x + scol_w, y + 56],
                        fill=TINTS[(row * 5 + col) % len(TINTS)])
            ICONS[s["icon"]](d, x + 2, y + 4, 118, 52)
            black_chip(d, x + scol_w - 5, y + 5, s["chip"])
            d.rectangle([x, y, x + scol_w, y + 56], outline=RULE, width=1)
            d.text((x, y + 62), f"{s['n']} \u00b7 {s['tag']}", font=SANS_B(10),
                   fill=CRIMSON)
            ny = draw_wrapped(d, x, y + 76, s["headline"], SERIF_B(13), scol_w,
                              INK, 15, max_lines=2, warn=f"card {s['n']} headline")
            ny = draw_wrapped(d, x, ny + 2, s["summary"], SANS(9), scol_w, BODY,
                              11.5, max_lines=3, warn=f"card {s['n']} summary")
            d.text((x, ny + 3), f"Sat 5 Dec \u00b7 {s['source']}",
                   font=SANS(8), fill=GREY)
            badge_chip(d, x + scol_w, ny + 2, s["badge"])
            row_end = max(row_end, ny + 3 + 10)
        row_tops.append(row_end + 12)
    small_end = row_tops[2] - 12
    print("secondary end:", small_end)
    d.line([X0, small_end + 6, X1, small_end + 6], fill=RULE, width=1)

    # ---- 6. lower split (SWAPPED vs v6, like Azure Kernel):
    #      world map LEFT, dark ALSO box RIGHT ----
    low_top = small_end + 14
    low_h = 104
    map_x, map_w = X0, 370
    also_x, also_w = 412, X1 - 412
    d.rectangle([map_x, low_top, map_x + map_w, low_top + low_h],
                fill=MAP_BG, outline=RULE, width=1)
    d.text((map_x + 8, low_top + 5), "WHERE THE NEWS HAPPENED \u00b7 PINS 1\u201313",
           font=SANS_B(11), fill=INK)
    d.text((map_x + 8, low_top + 19), "red = the three lead stories",
           font=SANS_I(8), fill=GREY)
    mx, my = map_x + 8, low_top + 32
    mw, mh = map_w - 16, low_h - 40

    def proj(lon, lat):
        return (mx + (lon + 180) / 360 * mw, my + (85 - lat) / 145 * mh)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    for s in BIG + SMALL:
        px, py = proj(s["lon"], s["lat"])
        if s["dx"] or s["dy"]:
            d.line([px, py, px + s["dx"], py + s["dy"]],
                   fill=(140, 132, 118), width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=INK)
    for s in BIG + SMALL:
        px, py = proj(s["lon"], s["lat"])
        cx, cy = px + s["dx"], py + s["dy"]
        pin = CRIMSON if s["n"] <= 3 else CHARCOAL
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=pin,
                  outline=PAPER, width=1)
        tw = d.textlength(str(s["n"]), font=SANS_B(7))
        d.text((cx - tw / 2, cy - 4), str(s["n"]), font=SANS_B(7),
               fill=(255, 255, 255))

    d.rectangle([also_x, low_top, also_x + also_w, low_top + low_h],
                fill=CHARCOAL)
    d.text((also_x + 10, low_top + 5),
           "ALSO ON SATURDAY 5 DECEMBER \u00b7 14\u201329",
           font=SANS_B(11), fill=GOLD)
    d.rectangle([also_x + 10, low_top + 21, also_x + also_w - 10, low_top + 23],
                fill=CRIMSON)
    col_w2 = 275
    for i, (n, text, src) in enumerate(ALSO):
        col = i // 8
        row = i % 8
        x = also_x + 10 + col * (col_w2 + 12)
        y = low_top + 26 + row * 9.5
        line = f"{text} \u00b7 {src}"
        fnt = SANS(9)
        while d.textlength(f"{n} \u00b7 {line}", font=fnt) > col_w2 \
                and fnt.size > 8:
            fnt = SANS(fnt.size - 1)
        prefix = f"{n} \u00b7 "
        d.text((x, y), prefix, font=SANS_B(fnt.size), fill=GOLD)
        d.text((x + d.textlength(prefix, font=SANS_B(fnt.size)), y),
               line, font=fnt, fill=CREAM)
    low_end = low_top + low_h
    print("lower end:", low_end)

    # ---- 7. DATE CHECK box: thin crimson border, exact text ----
    fy = low_end + 6
    fy = draw_segments(d, X0 + 8, fy + 6, [
        ("DATE CHECK \u2014 ", SANS_B(9), CRIMSON),
        ("Every story above was published on Saturday 5 December 2026. "
         "Story 1 covers a crash on 4 Dec; the Dec 5 development is the clash "
         "of claims over who fired. ", SANS(9), INK),
        ("EXCLUDED \u2014 ", SANS_B(9), CRIMSON),
        ("The Gambia result is expected on 6 Dec. The Senegal\u2013Mauritania "
         "sinking (224 dead) was 1 Dec. Lagarde's WEF election, the Waltz pick, "
         "the Sharif talks offer, the OECD Argentina cut and the Shiyan-33 report "
         "were first reported on 4 Dec. Casualty figures are as reported on the day "
         "and may be revised.", SANS(9), INK),
    ], CW - 16, 11.5)
    fy = draw_segments(d, X0 + 8, fy + 1, [
        ("ALL SOURCES \u2014 ", SANS_B(9), CRIMSON),
        ("AP \u00b7 Reuters \u00b7 AFP \u00b7 CCTV \u00b7 NBC Sports \u00b7 La Tribune \u00b7 "
         "Yonhap \u00b7 UKMTO \u00b7 Sudan Times \u00b7 Courrier International \u00b7 ABC \u00b7 "
         "WHO \u00b7 Vatican News \u00b7 Horizon \u00b7 Jawawa \u00b7 IRGC \u00b7 BLF \u00b7 "
         "IEC \u00b7 Cloudflare.", SANS(9), INK),
    ], CW - 16, 11.5)
    box_bottom = fy + 6
    d.rectangle([X0, low_end + 6, X1, box_bottom], outline=CRIMSON, width=1)
    print("datecheck end:", box_bottom)

    # ---- 8. footer key bar: coloured chips + definitions, note right
    ky = box_bottom + 8
    x = X0
    for label, definition in (
            ("OFFICIAL", "authority's own word"),
            ("CONFIRMED", "2+ outlets"),
            ("REPORTED", "one source's account"),
            ("CLAIM", "one side, unverified")):
        fnt = SANS_B(8)
        w = d.textlength(label, font=fnt) + 10
        d.rounded_rectangle([x, ky, x + w, ky + 13], radius=2, fill=BADGE[label])
        d.text((x + 5, ky + 3), label, font=fnt, fill=(255, 255, 255))
        x += w + 5
        d.text((x, ky + 2), definition, font=SANS(8), fill=INK)
        x += d.textlength(definition, font=SANS(8)) + 14
    note = "Drawings are illustrations, not photos \u00b7 sources as labelled"
    d.text((X1 - d.textlength(note, font=SANS_I(9)), ky + 1), note,
           font=SANS_I(9), fill=GREY)
    print("footer end:", ky + 13)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
