#!/usr/bin/env python3
"""Render the Dec 5 2026 world-news image (v4).

Layout: competitor's Dec 5 front-page language — dark charcoal masthead,
white ticker sub-bar, dark numbers strip, warm-grey UTC timeline, three
hero lead stories with full-bleed flat-vector scenes and crimson banners,
ten secondary cards in two rows of five, light lower split (world map +
dark charcoal ALSO panel), LEFT OUT footer band and legend line.

All 37 stories, numbers, timeline, map pins, briefs 14-37 and exclusion
notes are the verified Dec 5 facts from brief.md. Every illustration is
drawn here with Pillow primitives (flat-vector style, no photos).
Deterministic: no randomness, no timestamps, no network.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---------------------------------------------------------------- palette
INK = (24, 26, 31)          # charcoal
PAPER = (247, 244, 236)     # warm paper
WHITE = (255, 255, 255)
CRIMSON = (185, 43, 39)     # crimson banners / badges
CRIMSON_DK = (158, 32, 28)
GOLD = (201, 162, 39)       # masthead kicker
STRIP = (20, 28, 38)        # dark slate-black numbers strip
TIMELINE_BG = (233, 229, 217)
ALSO_BG = (24, 26, 31)      # deep charcoal #181A1F (v4: dark ALSO panel)
MAP_BG = (242, 239, 230)
OCEAN = (198, 214, 228)
LAND = (216, 201, 171)
GREEN = (30, 122, 52)       # CONFIRMED pill
AMBER = (150, 108, 0)       # REPORTED pill
BLUE = (30, 78, 140)        # ALSO numbers / DATA pill
GREY = (58, 58, 58)
LGREY = (107, 114, 128)
BORDER = (207, 201, 187)
LEFT_OUT_BG = (246, 227, 222)

# ---------------------------------------------------------------- fonts
FD = "/usr/share/fonts/truetype"
SERIF_DISP = os.path.join(FD, "noto/NotoSerifDisplay-Black.ttf")
SERIF_DISP_B = os.path.join(FD, "noto/NotoSerifDisplay-Bold.ttf")
SERIF = os.path.join(FD, "dejavu/DejaVuSerif-Bold.ttf")
SANS = os.path.join(FD, "dejavu/DejaVuSans.ttf")
SANS_B = os.path.join(FD, "dejavu/DejaVuSans-Bold.ttf")


def F(path, size):
    return ImageFont.truetype(path, int(size))


def fit_font(path, text, max_w, start, floor, draw):
    """Largest size <= start that fits max_w (deterministic shrink)."""
    size = start
    while size > floor:
        f = F(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 1
    return F(path, floor)


def wrap(d, text, font, max_w, max_lines=None):
    """Greedy word wrap; returns list of lines (never exceeds max_lines)."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
            if max_lines and len(lines) >= max_lines:
                break
    if cur and (not max_lines or len(lines) < max_lines):
        lines.append(cur)
    return lines


def draw_lines(d, x, y, lines, font, fill, lh):
    for i, line in enumerate(lines):
        d.text((x, y + i * lh), line, font=font, fill=fill)
    return y + len(lines) * lh


def pill(d, x, y, text, bg, font, fg=WHITE, pad=5, h=14):
    """Right-aligned status pill drawn with its right edge at x; returns left."""
    w = int(d.textlength(text, font=font)) + pad * 2
    d.rounded_rectangle([x - w, y, x, y + h], radius=h // 2, fill=bg)
    d.text((x - w + pad, y + (h - font.size) // 2 - 1), text, font=font, fill=fg)
    return x - w


def badge(d, cx, cy, r, num, font):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CRIMSON,
              outline=WHITE, width=2)
    t = str(num)
    tw = d.textlength(t, font=font)
    d.text((cx - tw / 2, cy - font.size / 2 - 1), t, font=font, fill=WHITE)


def banner(d, x_right, y, text, font, h=22):
    """Crimson strip whose right edge is x_right; returns left edge."""
    w = int(d.textlength(text, font=font)) + 18
    d.rectangle([x_right - w, y, x_right, y + h], fill=CRIMSON)
    d.text((x_right - w + 9, y + (h - font.size) // 2 - 1), text,
           font=font, fill=WHITE)
    return x_right - w


def mixed_line(d, x, y, segments):
    """Draw [(text, font, fill), ...] left to right; returns end x."""
    cx = x
    for text, font, fill in segments:
        d.text((cx, y), text, font=font, fill=fill)
        cx += d.textlength(text, font=font)
    return cx

# ================================================================ masthead
def draw_masthead(d):
    d.rectangle([0, 0, W, 104], fill=INK)
    d.text((16, 12), "THE WORLD IN ONE DAY", font=F(SANS_B, 13), fill=GOLD)
    head = fit_font(SERIF_DISP, "Saturday 5 December 2026", 760, 58, 44, d)
    d.text((14, 32), "Saturday 5 December 2026", font=head, fill=WHITE)
    meta = F(SANS_B, 12)
    for i, line in enumerate(["37 STORIES \u00b7 8 REGIONS",
                              "EVERY STORY DATED SAT 5 DEC", "TIMES UTC"]):
        tw = d.textlength(line, font=meta)
        d.text((W - 16 - tw, 14 + i * 20), line, font=meta, fill=WHITE)
    # white ticker sub-bar
    d.rectangle([0, 104, W, 126], fill=(253, 253, 251))
    tick = ("F-16 down near Hormuz \u00b7 Kyiv hit again \u00b7 Reko Diq hostages "
            "\u00b7 MI6: 600,000+ killed \u00b7 Bitcoin \u221214%")
    tf = fit_font(SANS_B, tick, W - 32, 14, 11, d)
    tw = d.textlength(tick, font=tf)
    d.text(((W - tw) / 2, 109), tick, font=tf, fill=INK)


def draw_numbers(d):
    d.rectangle([0, 126, W, 186], fill=STRIP)
    lab = F(SANS_B, 12)
    d.text((14, 138), "THE DAY IN", font=lab, fill=CRIMSON)
    d.text((14, 156), "NUMBERS", font=lab, fill=CRIMSON)
    nums = [("148+", "drones + missiles, Ukraine"),
            ("1.15M", "Gambian voters"),
            ("\u221214%", "bitcoin, Reuters intraday"),
            ("600,000+", "Russian troops killed, MI6"),
            ("30", "hostages, Reko Diq"),
            ("4,000+", "Gazans in flooded camps")]
    x0, cw = 112, 152
    lf = F(SANS, 10)
    for i, (num, label) in enumerate(nums):
        cx = x0 + i * cw
        if i:
            d.line([cx - 8, 138, cx - 8, 178], fill=(42, 53, 66), width=1)
        nf = fit_font(SANS_B, num, 140, 30, 22, d)
        d.text((cx, 136), num, font=nf, fill=WHITE)
        d.text((cx, 170), label, font=lf, fill=(185, 192, 201))


def draw_timeline(d):
    d.rectangle([0, 186, W, 204], fill=TIMELINE_BG)
    segs = [("04:56 ", F(SANS_B, 11), INK),
            ("tanker hit off Fujairah \u00b7 ", F(SANS, 11), GREY),
            ("05:49 ", F(SANS_B, 11), INK),
            ("M6.1 quake, East Pacific \u00b7 ", F(SANS, 11), GREY),
            ("08:00 ", F(SANS_B, 11), INK),
            ("Gambia polls open \u00b7 ", F(SANS, 11), GREY),
            ("17:00 ", F(SANS_B, 11), INK),
            ("Gambia polls close \u00b7 ", F(SANS, 11), GREY),
            ("19:00 ", F(SANS_B, 11), INK),
            ("Hasan execution due (1pm CT)", F(SANS, 11), GREY)]
    total = sum(d.textlength(t, font=f) for t, f, _ in segs)
    mixed_line(d, (W - total) / 2, 190, segs)


# ================================================================ hero scenes
def scene_hormuz(d, x, y, w, h):
    for i in range(h):
        t = i / max(1, h - 1)
        d.line([x, y + i, x + w, y + i],
               fill=(int(13 + 9 * t), int(27 + 21 * t), int(45 + 29 * t)))
    # radar rings + sweep
    rcx, rcy = x + int(w * 0.72), y + int(h * 0.32)
    for r in (14, 26, 38):
        d.ellipse([rcx - r, rcy - r, rcx + r, rcy + r],
                  outline=(46, 90, 122), width=1)
    d.line([rcx, rcy, rcx + 34, rcy - 22], fill=(96, 150, 190), width=1)
    d.line([rcx, rcy, rcx - 30, rcy + 8], fill=(96, 150, 190), width=1)
    # moon
    d.ellipse([x + w - 52, y + 8, x + w - 26, y + 34], fill=(238, 226, 190))
    # sea
    sy = y + int(h * 0.62)
    d.rectangle([x, sy, x + w, y + h], fill=(16, 42, 66))
    for k in range(4):
        wy = sy + 8 + k * 9
        d.arc([x + 10 + k * 30, wy, x + 90 + k * 30, wy + 10], 180, 360,
              fill=(70, 120, 160), width=1)
        d.arc([x + w - 120 + k * 12, wy + 3, x + w - 50 + k * 12, wy + 12],
              180, 360, fill=(70, 120, 160), width=1)
    # F-16 silhouette, nose right (light grey so it reads on the dark sky)
    fx, fy = x + int(w * 0.28), y + int(h * 0.34)
    jet = [(fx - 70, fy + 5), (fx - 40, fy - 3), (fx - 8, fy - 4),
           (fx + 46, fy - 1), (fx + 70, fy + 3), (fx + 40, fy + 7),
           (fx + 8, fy + 8), (fx - 24, fy + 16), (fx - 46, fy + 19),
           (fx - 59, fy + 11)]
    d.polygon(jet, fill=(96, 108, 124))
    d.polygon([(fx - 46, fy + 3), (fx - 19, fy - 22), (fx - 11, fy + 3)],
              fill=(96, 108, 124))
    d.polygon([(fx - 40, fy + 8), (fx - 16, fy + 27), (fx - 8, fy + 8)],
              fill=(96, 108, 124))
    # rescue drone boat on the water
    bx, by = x + int(w * 0.62), sy + 12
    d.polygon([(bx, by), (bx + 44, by), (bx + 38, by + 9), (bx + 6, by + 9)],
              fill=(226, 226, 222))
    d.line([bx + 22, by, bx + 22, by - 12], fill=(226, 226, 222), width=2)
    d.line([bx - 14, by + 12, bx + 58, by + 12], fill=(120, 170, 205), width=1)


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 24, 40))
    # searchlight beams
    d.polygon([(x + 40, y + h), (x + 90, y + h), (x + 150, y + 10)],
              fill=(52, 60, 84))
    d.polygon([(x + w - 60, y + h), (x + w - 110, y + h), (x + w - 170, y + 6)],
              fill=(52, 60, 84))
    # buildings with lit windows, separated and shaded differently
    import math as _m
    rng = [(0.00, 0.62, 0.13, (30, 42, 58)), (0.16, 0.50, 0.15, (24, 34, 48)),
           (0.34, 0.70, 0.13, (34, 48, 64)), (0.50, 0.56, 0.15, (26, 38, 52)),
           (0.68, 0.66, 0.13, (32, 46, 62)), (0.84, 0.52, 0.14, (24, 34, 48))]
    for fx, fh, fw, col in rng:
        bx = x + int(w * fx)
        bw = int(w * fw)
        bh = int(h * fh)
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=col)
        for wy in range(y + h - bh + 8, y + h - 6, 16):
            for wx in range(bx + 5, bx + bw - 5, 14):
                if (wx * 7 + wy * 3) % 7 < 2:
                    d.rectangle([wx, wy, wx + 5, wy + 6], fill=(245, 197, 66))
    # waving Ukrainian flag, top centre
    fx0, fy0 = x + int(w * 0.36), y + int(h * 0.10)
    fw, fh = int(w * 0.30), 26
    for i in range(fw):
        off = int(3 * _m.sin(i / 9.0))
        d.line([fx0 + i, fy0 + off, fx0 + i, fy0 + off + fh // 2],
               fill=(0, 91, 187))
        d.line([fx0 + i, fy0 + off + fh // 2, fx0 + i, fy0 + off + fh],
               fill=(255, 213, 0))
    # drones + air-defence streaks
    for dx, dy in [(0.12, 0.18), (0.82, 0.14), (0.68, 0.26)]:
        px, py = x + int(w * dx), y + int(h * dy)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(220, 60, 50))
    d.line([x + 30, y + h - 40, x + 120, y + 40], fill=(245, 197, 66), width=1)
    d.line([x + w - 40, y + h - 44, x + w - 130, y + 44],
           fill=(245, 197, 66), width=1)


def scene_reko(d, x, y, w, h):
    for i in range(h):
        t = i / max(1, h - 1)
        d.line([x, y + i, x + w, y + i],
               fill=(int(232 - 82 * t), int(160 - 70 * t), int(92 - 12 * t)))
    # low sun
    sx, sy = x + int(w * 0.16), y + int(h * 0.30)
    d.ellipse([sx - 16, sy - 16, sx + 16, sy + 16], fill=(245, 214, 150))
    # terraced open-pit benches
    terraces = [((0.30, 0.52), (0.55, 0.52), (0.50, 0.66), (0.34, 0.66),
                 (138, 106, 74)),
                ((0.50, 0.52), (0.72, 0.52), (0.68, 0.66), (0.54, 0.66),
                 (117, 87, 60)),
                ((0.66, 0.52), (0.92, 0.52), (0.90, 0.66), (0.70, 0.66),
                 (96, 70, 48)),
                ((0.18, 0.66), (0.44, 0.66), (0.40, 0.80), (0.22, 0.80),
                 (110, 82, 56)),
                ((0.42, 0.66), (0.66, 0.66), (0.64, 0.80), (0.44, 0.80),
                 (92, 66, 44)),
                ((0.64, 0.66), (0.94, 0.66), (0.96, 0.80), (0.66, 0.80),
                 (76, 54, 36))]
    for p1, p2, p3, p4, col in terraces:
        d.polygon([(x + int(w * px), y + int(h * py))
                   for px, py in (p1, p2, p3, p4)], fill=col)
    # distant hills
    d.polygon([(x, y + int(h * 0.52)), (x + int(w * 0.30), y + int(h * 0.40)),
               (x + int(w * 0.55), y + int(h * 0.52))], fill=(120, 78, 66))
    d.polygon([(x + int(w * 0.72), y + int(h * 0.52)),
               (x + int(w * 0.92), y + int(h * 0.44)),
               (x + w, y + int(h * 0.52))], fill=(120, 78, 66))
    # mine compound at the pit floor
    gy = y + int(h * 0.80)
    d.rectangle([x, gy, x + w, y + h], fill=(194, 164, 120))
    for bx, bw, bh in [(0.08, 0.10, 0.10), (0.20, 0.08, 0.08),
                       (0.78, 0.12, 0.11), (0.90, 0.07, 0.07)]:
        d.rectangle([x + int(w * bx), gy - int(h * bh),
                     x + int(w * (bx + bw)), gy], fill=(226, 220, 210))
    # headframe
    hx = x + int(w * 0.55)
    d.line([hx, gy, hx, gy - 34], fill=(60, 48, 40), width=3)
    d.line([hx - 10, gy, hx, gy - 34], fill=(60, 48, 40), width=2)
    d.line([hx + 10, gy, hx, gy - 34], fill=(60, 48, 40), width=2)
    d.rectangle([hx - 12, gy - 40, hx + 12, gy - 34], fill=(60, 48, 40))


# ================================================================ hero cards
def draw_hero(d, x, y0, w, h, s):
    d.rectangle([x, y0, x + w, y0 + h], fill=WHITE, outline=BORDER, width=1)
    s["scene"](d, x + 1, y0 + 1, w - 2, 128)
    badge(d, x + 18, y0 + 18, 13, s["num"], F(SANS_B, 13))
    banner(d, x + w - 1, y0 + 107, s["tag"], F(SANS_B, 12), h=21)
    d.text((x + 10, y0 + 136), s["cat"], font=F(SANS_B, 11), fill=CRIMSON)
    hl = wrap(d, s["headline"], F(SERIF, 18), w - 20, max_lines=2)
    draw_lines(d, x + 10, y0 + 152, hl, F(SERIF, 18), INK, 21)
    sm = wrap(d, s["summary"], F(SANS, 11), w - 20, max_lines=2)
    draw_lines(d, x + 10, y0 + 196, sm, F(SANS, 11), GREY, 13)
    whyf, whyt = F(SANS_B, 10), F(SANS, 10)
    label = "WHY IT MATTERS "
    lw = d.textlength(label, font=whyf)
    wl = wrap(d, s["why"], whyt, w - 20 - lw, max_lines=1)
    first = " ".join(wl)
    rest = s["why"][len(first):].strip()
    d.text((x + 10, y0 + 222), label, font=whyf, fill=CRIMSON)
    d.text((x + 10 + lw, y0 + 222), first, font=whyt, fill=GREY)
    if rest:
        rl = wrap(d, rest, whyt, w - 20, max_lines=1)
        if rl:
            d.text((x + 10, y0 + 234), rl[0], font=whyt, fill=GREY)
    sf = F(SANS, 9)
    d.text((x + 10, y0 + 250), s["sources"], font=sf, fill=LGREY)
    pill(d, x + w - 10, y0 + 248, s["status"], s["status_bg"], F(SANS_B, 9),
         h=13)

# ================================================================ secondary scenes
def scene_doha(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(217, 201, 168))
    for bx, bw, bh in [(0.02, 0.12, 0.55), (0.16, 0.09, 0.70),
                       (0.27, 0.14, 0.62), (0.44, 0.10, 0.78),
                       (0.57, 0.12, 0.58), (0.72, 0.09, 0.68),
                       (0.84, 0.13, 0.50)]:
        d.rectangle([x + int(w * bx), y + h - int(h * bh),
                     x + int(w * (bx + bw)), y + h], fill=(107, 122, 140))
        for wy in range(y + h - int(h * bh) + 5, y + h - 4, 9):
            for wx in range(x + int(w * bx) + 3, x + int(w * (bx + bw)) - 3, 8):
                if (wx * 5 + wy * 2) % 4 < 2:
                    d.rectangle([wx, wy, wx + 2, wy + 3], fill=(245, 210, 110))
    # stage + podium
    d.rectangle([x + int(w * 0.36), y + int(h * 0.62), x + int(w * 0.64),
                 y + h], fill=(52, 52, 60))
    d.rectangle([x + int(w * 0.44), y + int(h * 0.70), x + int(w * 0.56),
                 y + h], fill=(30, 30, 36))
    d.ellipse([x + int(w * 0.485), y + int(h * 0.60),
               x + int(w * 0.515), y + int(h * 0.68)], fill=(214, 164, 110))


def scene_tunnel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(26, 26, 30))
    # arch dome kept inside the scene: its top used to bleed above the
    # card (y - 0.30h) and draw over hero 1's CLAIM pill
    d.ellipse([x + int(w * 0.14), y, x + int(w * 0.86),
               y + int(h * 0.95)], outline=(90, 90, 96), width=4)
    d.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=(52, 52, 56))
    for i in range(5):
        d.line([x + int(w * (0.1 + i * 0.2)), y + int(h * 0.86),
                x + int(w * (0.16 + i * 0.2)), y + int(h * 0.86)],
               fill=(240, 200, 60), width=2)
    # flames
    for fx, fh, col in [(0.30, 0.34, (240, 120, 30)), (0.40, 0.44, (245, 170, 40)),
                        (0.50, 0.36, (240, 120, 30)), (0.60, 0.28, (250, 200, 60))]:
        px = x + int(w * fx)
        ph = int(h * fh)
        d.polygon([(px - 9, y + int(h * 0.72)), (px, y + int(h * 0.72) - ph),
                   (px + 9, y + int(h * 0.72))], fill=col)
    # smoke
    for sx, sy, r in [(0.42, 0.30, 12), (0.55, 0.22, 15), (0.68, 0.30, 11)]:
        d.ellipse([x + int(w * sx) - r, y + int(h * sy) - r,
                   x + int(w * sx) + r, y + int(h * sy) + r],
                  fill=(120, 120, 124))


def scene_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + int(h * 0.55)], fill=(191, 211, 224))
    d.ellipse([x + int(w * 0.80), y + 6, x + int(w * 0.80) + 18,
               y + 24], fill=(245, 220, 150))
    d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(46, 107, 138))
    # hull + containers
    d.polygon([(x + int(w * 0.06), y + int(h * 0.62)),
               (x + int(w * 0.92), y + int(h * 0.62)),
               (x + int(w * 0.86), y + int(h * 0.86)),
               (x + int(w * 0.12), y + int(h * 0.86))], fill=(122, 42, 32))
    for i, col in enumerate([(200, 90, 60), (60, 120, 90), (220, 170, 60),
                             (90, 110, 170)]):
        cx = x + int(w * (0.16 + i * 0.17))
        d.rectangle([cx, y + int(h * 0.42), cx + 22, y + int(h * 0.62)],
                    fill=col)
    # smoke plume
    for sx, sy, r in [(0.62, 0.30, 10), (0.68, 0.20, 13), (0.75, 0.26, 9)]:
        d.ellipse([x + int(w * sx) - r, y + int(h * sy) - r,
                   x + int(w * sx) + r, y + int(h * sy) + r],
                  fill=(150, 150, 150))
    d.polygon([(x + int(w * 0.60), y + int(h * 0.62)),
               (x + int(w * 0.64), y + int(h * 0.40)),
               (x + int(w * 0.70), y + int(h * 0.62))], fill=(90, 90, 90))


def scene_marbles(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 217, 176))
    # ballot drums
    for dx in (0.10, 0.40, 0.70):
        cx = x + int(w * dx)
        d.rectangle([cx, y + int(h * 0.34), cx + 34, y + h - 6],
                    fill=(96, 110, 128))
        d.ellipse([cx, y + int(h * 0.30), cx + 34, y + int(h * 0.42)],
                  fill=(60, 72, 88))
        d.ellipse([cx + 8, y + int(h * 0.32), cx + 26, y + int(h * 0.40)],
                  fill=(30, 34, 44))
    # hand dropping a marble
    hx, hy = x + int(w * 0.52), y + int(h * 0.22)
    d.rounded_rectangle([hx - 4, hy - 12, hx + 26, hy + 8], radius=8,
                        fill=(214, 164, 110))
    d.ellipse([hx + 26, hy - 6, hx + 34, hy + 2], fill=(214, 164, 110))
    for mx, my, col in [(0.30, 0.16, (200, 60, 50)), (0.36, 0.12, (50, 110, 180)),
                        (0.24, 0.20, (60, 150, 80)), (0.58, 0.14, (220, 180, 40))]:
        px, py = x + int(w * mx), y + int(h * my)
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col,
                  outline=WHITE, width=1)
    d.ellipse([hx + 8, hy + 12, hx + 16, hy + 20], fill=(200, 60, 50),
              outline=WHITE, width=1)


def scene_bitcoin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 24, 40))
    for gx in range(x + 8, x + w, 18):
        d.line([gx, y, gx, y + h], fill=(32, 44, 62), width=1)
    for gy in range(y + 8, y + h, 18):
        d.line([x, gy, x + w, gy], fill=(32, 44, 62), width=1)
    # falling red chart line
    pts = [(x + 8, y + 14), (x + int(w * 0.30), y + 22),
           (x + int(w * 0.55), y + 16), (x + int(w * 0.80), y + 44),
           (x + w - 8, y + h - 10)]
    d.line(pts, fill=(220, 60, 50), width=3, joint="curve")
    # gold coin
    cx, cy, r = x + int(w * 0.34), y + int(h * 0.52), 24
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(242, 169, 0),
              outline=(200, 130, 0), width=2)
    d.ellipse([cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5],
              outline=(200, 130, 0), width=1)
    bf = F(SANS_B, 26)
    d.text((cx - 8, cy - 14), "B", font=bf, fill=(255, 255, 255))
    d.line([cx + 2, cy - 12, cx + 2, cy + 12], fill=WHITE, width=2)


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + int(h * 0.45)], fill=(159, 179, 200))
    d.rectangle([x, y + int(h * 0.45), x + w, y + h], fill=(196, 176, 140))
    for rx in range(x + 4, x + w, 16):
        d.line([rx, y + 6, rx - 6, y + 26], fill=(140, 160, 185), width=1)
        d.line([rx + 8, y + 30, rx + 2, y + 48], fill=(140, 160, 185), width=1)
    # rows of white relief tents
    for row, ty in enumerate((0.48, 0.66)):
        for i in range(4):
            tx = x + int(w * (0.06 + i * 0.24)) + (8 if row else 0)
            tyv = y + int(h * ty)
            d.polygon([(tx, tyv + 18), (tx + 14, tyv), (tx + 28, tyv + 18)],
                      fill=(240, 240, 236), outline=(150, 150, 145))
            d.rectangle([tx + 12, tyv + 18, tx + 16, tyv + 24],
                        fill=(90, 90, 85))
    # flood puddles
    d.ellipse([x + int(w * 0.55), y + int(h * 0.82), x + int(w * 0.95),
               y + int(h * 0.94)], fill=(150, 180, 205))


def scene_village(d, x, y, w, h):
    for i in range(h):
        t = i / max(1, h - 1)
        d.line([x, y + i, x + w, y + i],
               fill=(int(232 - 60 * t), int(160 - 40 * t), int(92 + 10 * t)))
    # smoke columns on the horizon
    for sx, sy, r in [(0.22, 0.30, 9), (0.30, 0.22, 12), (0.78, 0.26, 10)]:
        d.ellipse([x + int(w * sx) - r, y + int(h * sy) - r,
                   x + int(w * sx) + r, y + int(h * sy) + r],
                  fill=(110, 105, 100))
    gy = y + int(h * 0.66)
    d.rectangle([x, gy, x + w, y + h], fill=(138, 106, 74))
    for hx, hw in [(0.06, 0.20), (0.32, 0.18), (0.58, 0.22), (0.82, 0.14)]:
        px = x + int(w * hx)
        pw = int(w * hw)
        d.polygon([(px, gy), (px + pw // 2, gy - 26), (px + pw, gy)],
                  fill=(96, 62, 38))
        d.rectangle([px + 3, gy - 2, px + pw - 3, gy + 8], fill=(150, 110, 70))


def scene_jets(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + int(h * 0.55)], fill=(200, 204, 210))
    d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(90, 94, 102))
    d.line([x, y + int(h * 0.72), x + w, y + int(h * 0.72)],
           fill=(240, 200, 60), width=2)
    for jx, col in [(0.08, (200, 60, 50)), (0.38, (50, 90, 160)),
                    (0.68, (200, 60, 50))]:
        px = x + int(w * jx)
        py = y + int(h * 0.42)
        d.ellipse([px, py - 6, px + 52, py + 8], fill=(240, 240, 238))
        d.polygon([(px + 40, py - 6), (px + 48, py - 20), (px + 54, py - 6)],
                  fill=col)
        d.polygon([(px + 4, py + 2), (px - 6, py + 12), (px + 8, py + 6)],
                  fill=(200, 200, 198))
        for wx in range(px + 8, px + 42, 8):
            d.rectangle([wx, py - 2, wx + 4, py + 2], fill=(90, 120, 160))


def scene_court(d, x, y, w, h):
    for i in range(h):
        t = i / max(1, h - 1)
        d.line([x, y + i, x + w, y + i],
               fill=(int(107 - 20 * t), int(107 - 15 * t), int(122 - 10 * t)))
    d.ellipse([x + int(w * 0.82), y + 6, x + int(w * 0.82) + 16,
               y + 22], fill=(240, 220, 180))
    # courthouse with columns
    bx, by = x + int(w * 0.18), y + int(h * 0.34)
    bw, bh = int(w * 0.64), int(h * 0.52)
    d.polygon([(bx - 6, by), (bx + bw // 2, by - 16), (bx + bw + 6, by)],
              fill=(226, 224, 218))
    d.rectangle([bx, by, bx + bw, by + bh], fill=(206, 204, 198))
    for i in range(5):
        cx = bx + 8 + i * (bw - 16) // 4
        d.rectangle([cx, by + 6, cx + 8, by + bh - 8], fill=(245, 244, 240))
    d.rectangle([bx - 4, by + bh, bx + bw + 4, by + bh + 6], fill=(180, 178, 172))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(120, 118, 112))


def scene_cricket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(46, 110, 62))
    d.ellipse([x + int(w * 0.06), y + int(h * 0.14), x + int(w * 0.94),
               y + int(h * 0.92)], fill=(62, 138, 74))
    # pitch strip
    d.rectangle([x + int(w * 0.38), y + int(h * 0.18), x + int(w * 0.62),
                 y + int(h * 0.86)], fill=(196, 176, 130))
    # stumps at both ends
    for sy in (0.24, 0.72):
        for i in range(3):
            sx = x + int(w * (0.46 + i * 0.04))
            d.line([sx, y + int(h * sy), sx, y + int(h * sy) + 12],
                   fill=(240, 210, 60), width=2)
    # ball + bat
    d.ellipse([x + int(w * 0.60), y + int(h * 0.42), x + int(w * 0.60) + 7,
               y + int(h * 0.42) + 7], fill=(200, 50, 40))
    d.line([x + int(w * 0.30), y + int(h * 0.55), x + int(w * 0.36),
            y + int(h * 0.38)], fill=(220, 190, 140), width=4)
    # floodlights
    for fx in (0.08, 0.92):
        px = x + int(w * fx)
        d.line([px, y + 4, px, y + 22], fill=(220, 220, 210), width=2)
        d.ellipse([px - 6, y + 2, px + 6, y + 12], fill=(255, 250, 220))


# ================================================================ secondary cards
def draw_secondary(d, x, y0, w, h, s):
    d.rectangle([x, y0, x + w, y0 + h], fill=WHITE, outline=BORDER, width=1)
    s["scene"](d, x + 1, y0 + 1, w - 2, 66)
    badge(d, x + 15, y0 + 15, 11, s["num"], F(SANS_B, 11))
    banner(d, x + w - 1, y0 + 50, s["tag"], F(SANS_B, 10), h=16)
    d.text((x + 8, y0 + 71), s["cat"], font=F(SANS_B, 9), fill=CRIMSON)
    hl = wrap(d, s["headline"], F(SERIF, 13), w - 16, max_lines=2)
    draw_lines(d, x + 8, y0 + 83, hl, F(SERIF, 13), INK, 15)
    sm = wrap(d, s["summary"], F(SANS, 9), w - 16, max_lines=2)
    draw_lines(d, x + 8, y0 + 114, sm, F(SANS, 9), GREY, 11)
    sf = F(SANS, 8)
    d.text((x + 8, y0 + 138), s["sources"], font=sf, fill=LGREY)
    pill(d, x + w - 8, y0 + 136, s["status"], s["status_bg"], F(SANS_B, 8),
         h=12)

# ================================================================ story data
HEROES = [
    {"num": 1, "scene": scene_hormuz, "tag": "PILOT RESCUED",
     "cat": "HORMUZ \u00b7 CONFLICT",
     "headline": "F-16 down near Hormuz \u2014 who fired it?",
     "summary": ("A US F-16 went down near Hormuz; the pilot was rescued by "
                 "an uncrewed drone boat, in good condition."),
     "why": ("Rival accounts from Tehran and Washington \u2014 the Dec 5 "
             "story is the clash of claims."),
     "sources": "REUTERS \u00b7 CENTCOM", "status": "CLAIM",
     "status_bg": CRIMSON},
    {"num": 2, "scene": scene_kyiv, "tag": "148 DRONES + MISSILES",
     "cat": "UKRAINE \u00b7 WAR",
     "headline": "Kyiv hit again as EU alleges war crimes",
     "summary": ("123 drones and 25 missiles overnight; 4 killed across "
                 "Ukraine, 2 killed and 17 wounded in Kyiv."),
     "why": ("The EU\u2019s top diplomat said strikes on civilian targets "
             "could amount to war crimes."),
     "sources": "AP \u00b7 UKRINFORM", "status": "CONFIRMED",
     "status_bg": GREEN},
    {"num": 3, "scene": scene_reko, "tag": "~30 HOSTAGES",
     "cat": "PAKISTAN \u00b7 BALOCHISTAN",
     "headline": "Militants storm Reko Diq mine, seize hostages",
     "summary": ("Militants stormed the Reko Diq mine camp; 5 killed, about "
                 "30 hostages seized, some 950 rescued."),
     "why": ("The attack hits a flagship foreign-run mine; an operation is "
             "under way to free the rest."),
     "sources": "AP \u00b7 AFP", "status": "CONFIRMED", "status_bg": GREEN},
]

SECONDARIES = [
    {"num": 4, "scene": scene_doha, "tag": "600,000+ DEAD",
     "cat": "QATAR \u00b7 DOHA FORUM",
     "headline": "MI6: 600,000+ Russian troops killed",
     "summary": ("Its chief told the Doha Forum that over 600,000 Russian "
                 "troops have been killed."),
     "sources": "CNN \u00b7 AP \u00b7 THE TIMES", "status": "CONFIRMED",
     "status_bg": GREEN},
    {"num": 5, "scene": scene_tunnel, "tag": "26 KILLED",
     "cat": "CHINA \u00b7 FUJIAN",
     "headline": "Tunnel fire kills 26 in Fujian",
     "summary": ("A truck fire in the Jikeng Tunnel killed 26, most of them "
                 "on a bus behind it."),
     "sources": "CCTV \u00b7 REUTERS", "status": "CONFIRMED",
     "status_bg": GREEN},
    {"num": 6, "scene": scene_tanker, "tag": "04:56 UTC",
     "cat": "UAE \u00b7 SHIPPING",
     "headline": "Projectile hits tanker off Fujairah",
     "summary": ("An unidentified projectile struck the Indian tanker MT "
                 "Desh Viraat; fire out, crew safe."),
     "sources": "UKMTO \u00b7 REUTERS", "status": "CONFIRMED",
     "status_bg": GREEN},
    {"num": 7, "scene": scene_marbles, "tag": "1.15M VOTERS",
     "cat": "THE GAMBIA \u00b7 ELECTION",
     "headline": "Gambia votes with marbles",
     "summary": ("Voters cast glass marbles into drums as Barrow seeks a "
                 "third term; results due Sunday."),
     "sources": "AFP \u00b7 REUTERS", "status": "CONFIRMED",
     "status_bg": GREEN},
    {"num": 8, "scene": scene_bitcoin, "tag": "-14%",
     "cat": "MARKETS \u00b7 CRYPTO",
     "headline": "Bitcoin slides ~14% to near 3-year low",
     "summary": ("Down about 14% intraday to $41,400, near a three-year low, "
                 "as post-quantum fears spread."),
     "sources": "REUTERS", "status": "REPORTED", "status_bg": AMBER},
    {"num": 9, "scene": scene_gaza, "tag": "4,000+ FLOODED",
     "cat": "GAZA \u00b7 WEATHER",
     "headline": "Storms flood 12 tent camps",
     "summary": ("Overnight storms flooded 12 camps; WHO warns of meningitis "
                 "as tents are wrecked."),
     "sources": "AL JAZEERA \u00b7 ANADOLU", "status": "CONFIRMED",
     "status_bg": GREEN},
    {"num": 10, "scene": scene_village, "tag": "30+ KILLED",
     "cat": "NIGERIA \u00b7 PLATEAU",
     "headline": "Dozens killed in Plateau village raids",
     "summary": ("Raids on villages in Barkin Ladi killed at least 30 and "
                 "burnt 1,000+ homes."),
     "sources": "REUTERS", "status": "REPORTED", "status_bg": AMBER},
    {"num": 11, "scene": scene_jets, "tag": "GROUNDED 5\u201310 DEC",
     "cat": "INDIA \u00b7 AVIATION",
     "headline": "SpiceJet grounds every scheduled flight",
     "summary": ("The airline grounded all scheduled flights Dec 5\u201310 "
                 "after its schedule was cut to 20 a day."),
     "sources": "PTI \u00b7 XINHUA", "status": "CONFIRMED",
     "status_bg": GREEN},
    {"num": 12, "scene": scene_court, "tag": "19:00 UTC",
     "cat": "USA \u00b7 JUSTICE",
     "headline": "Courts clear Hasan firing-squad execution",
     "summary": ("Courts refused to halt the Fort Hood shooter\u2019s "
                 "execution, set for 1pm CT on Saturday."),
     "sources": "CNN \u00b7 AP", "status": "CONFIRMED", "status_bg": GREEN},
    {"num": 13, "scene": scene_cricket, "tag": "1 WICKET",
     "cat": "AUSTRALIA \u00b7 CRICKET",
     "headline": "Sixers win WBBL final off last over",
     "summary": ("Sixers 124/9 beat Scorchers 123/9 by one wicket off the "
                 "last ball for a third title."),
     "sources": "CRICKET.COM.AU \u00b7 ESPNCRICINFO", "status": "CONFIRMED",
     "status_bg": GREEN},
]

ALSO = [
    (14, "Second tanker hit off Dibba", "\u2014 crew unknown (UKMTO)"),
    (15, "Fourth tanker incident off Fujairah", "(UKMTO)"),
    (16, "IRGC tanker claim", "[CLAIM] (IRGC)"),
    (17, "Kremlin wants EU to clarify Ukraine talks", "(Reuters)"),
    (18, "Burhan threatens four neighbours over RSF aid", "(Sudan Times)"),
    (19, "RSF seizes two areas in South Kordofan", "(Sudan Times)"),
    (20, "BLF claims 50 soldiers killed at Reko Diq", "[CLAIM] (BLF)"),
    (21, "Karachi first winter rain, 2 killed", "(Dawn)"),
    (22, "M6.1 quake, East Pacific Rise", "(USGS)"),
    (23, "Norris fastest in F1 practice, Abu Dhabi", "(Reuters)"),
    (24, "Post-quantum crypto fears rattle markets", "(Courrier Intl)"),
    (25, "Solana slides 14.5% in 24h rout", "(Market data)"),
    (26, "Brent falls to $91.63 as Gulf tensions rise", "(Market data)"),
    (27, "1,900 police rush to Papua", "(Indonesian police)"),
    (28, "French Polynesia internet at 36% after outage", "(Cloudflare)"),
    (29, "Pope Leo at Concert with the Poor", "(Vatican News)"),
    (30, "Pope Leo visits Sant\u2019Eligio parish Sunday", "(Vatican News)"),
    (31, "Gonz\u00e1lez, Machado due at Guanare pilgrimage", "(AP)"),
    (32, "Arsenal stay top as Chelsea climb to sixth", "(NBC Sports)"),
    (33, "Chelsea thrash 10-man Liverpool 3-0", "(NBC Sports)"),
    (34, "Nauru orders HIV tests for Fiji travellers", "(ABC / AFP)"),
    (35, "WHO: mandatory HIV tests \u2018not effective\u2019", "(WHO)"),
    (36, "SFR buyout signing blocked by union talks", "(La Tribune)"),
    (37, "Korea, Mercosur revive free-trade talks", "(Yonhap)"),
]


# ================================================================ lower split
def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=MAP_BG, outline=BORDER, width=1)
    d.text((x + 10, y + 8), "WHERE IT HAPPENED", font=F(SANS_B, 11),
           fill=INK)
    mx, my, mw, mh = x + 10, y + 26, w - 20, h - 62
    d.rectangle([mx, my, mx + mw, my + mh], fill=OCEAN)
    continents = [
        [(0.02, 0.28), (0.10, 0.12), (0.20, 0.10), (0.26, 0.20),
         (0.22, 0.30), (0.14, 0.38), (0.06, 0.36)],
        [(0.20, 0.48), (0.26, 0.44), (0.30, 0.52), (0.28, 0.66),
         (0.23, 0.72), (0.19, 0.58)],
        [(0.44, 0.16), (0.50, 0.10), (0.56, 0.14), (0.54, 0.24),
         (0.48, 0.26), (0.43, 0.22)],
        [(0.44, 0.34), (0.52, 0.32), (0.56, 0.40), (0.54, 0.54),
         (0.48, 0.62), (0.44, 0.52)],
        [(0.56, 0.12), (0.70, 0.08), (0.86, 0.12), (0.94, 0.22),
         (0.88, 0.34), (0.74, 0.36), (0.64, 0.30), (0.56, 0.22)],
        [(0.82, 0.62), (0.90, 0.60), (0.95, 0.66), (0.90, 0.72),
         (0.83, 0.70)],
        [(0.30, 0.06), (0.36, 0.04), (0.38, 0.10), (0.32, 0.12)],
    ]
    for poly in continents:
        d.polygon([(mx + int(mw * px), my + int(mh * py)) for px, py in poly],
                  fill=LAND)
    # pins spread into two alternating rows so no two numbers touch
    pins = {1: (0.540, 0.270), 2: (0.460, 0.150), 3: (0.700, 0.280),
            4: (0.620, 0.180), 5: (0.850, 0.300), 6: (0.590, 0.400),
            7: (0.400, 0.440), 8: (0.290, 0.580), 9: (0.500, 0.420),
            10: (0.440, 0.580), 11: (0.730, 0.420), 12: (0.120, 0.300),
            13: (0.880, 0.680)}
    pf = F(SANS_B, 7)
    for num, (fx, fy) in pins.items():
        cx, cy = mx + int(mw * fx), my + int(mh * fy)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=CRIMSON,
                  outline=WHITE, width=1)
        t = str(num)
        tw = d.textlength(t, font=pf)
        d.text((cx - tw / 2, cy - 4), t, font=pf, fill=WHITE)
    tf = F(SANS, 9)
    d.text((x + 10, y + h - 34),
           "Middle East 8 \u00b7 Europe 7 \u00b7 Asia 6 \u00b7 Oceania 5 \u00b7 Global 5",
           font=tf, fill=GREY)
    d.text((x + 10, y + h - 23),
           "Africa 4 \u00b7 Latin Am. 1 \u00b7 N. America 1",
           font=tf, fill=GREY)
    d.text((x + 10, y + h - 12), "1, 6 and 11 in the Gulf \u00b7 8 is worldwide",
           font=F(SANS, 8), fill=LGREY)


def draw_also(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=ALSO_BG, outline=BORDER, width=1)
    d.text((x + 12, y + 8), "ALSO ON SATURDAY 5 DECEMBER",
           font=F(SANS_B, 12), fill=WHITE)
    mf = F(SANS_B, 9)
    tag = "24 MORE"
    tw = int(d.textlength(tag, font=mf)) + 12
    d.rounded_rectangle([x + w - 12 - tw, y + 7, x + w - 12, y + 21],
                        radius=7, fill=CRIMSON)
    d.text((x + w - 12 - tw + 6, y + 9), tag, font=mf, fill=WHITE)
    cols = [(x + 12, ALSO[:12]), (x + w // 2 + 8, ALSO[12:])]
    for cx, items in cols:
        for i, (num, lead, rest) in enumerate(items):
            ry = y + 30 + i * 10
            size = 10
            while size >= 9:
                nf, bf, rf = F(SANS_B, size), F(SANS_B, size), F(SANS, size)
                parts = [(str(num) + "  ", nf, GOLD),
                         (lead + " ", bf, WHITE), (rest, rf, (186, 192, 201))]
                total = sum(d.textlength(t, font=f) for t, f, _ in parts)
                if total <= (w // 2 - 26):
                    break
                size -= 1
            mixed_line(d, cx, ry, parts)


def draw_footer(d):
    d.rectangle([0, 958, W, 980], fill=LEFT_OUT_BG)
    d.line([0, 958, W, 958], fill=CRIMSON, width=1)
    d.line([0, 980, W, 980], fill=CRIMSON, width=1)
    lab = "LEFT OUT, NOT 5 DEC: "
    rest = ("Gambia result due 6 Dec \u00b7 Senegal\u2013Mauritania sinking, "
            "1 Dec \u00b7 Lagarde, Waltz, Sharif, OECD, Shiyan-33 first "
            "reported 4 Dec \u00b7 Canary arrivals 4 Dec \u00b7 Geneva chess "
            "rest day")
    size = 11
    while size >= 9:
        lf, rf = F(SANS_B, size), F(SANS, size)
        if (d.textlength(lab, font=lf) + d.textlength(rest, font=rf)
                <= W - 24):
            break
        size -= 1
    lf, rf = F(SANS_B, size), F(SANS, size)
    x = mixed_line(d, 12, 965, [(lab, lf, CRIMSON), (rest, rf, GREY)])
    legend = ("Every story happened or was first reported on Sat 5 Dec 2026. "
              "Scenes are drawn. CONFIRMED: 2+ outlets \u00b7 REPORTED: one "
              "outlet or local count \u00b7 CLAIM: one side, unverified "
              "\u00b7 DATA: market prices \u00b7 Sources as labelled")
    lf2 = fit_font(SANS, legend, W - 24, 10, 8, d)
    tw = d.textlength(legend, font=lf2)
    d.text(((W - tw) / 2, 986), legend, font=lf2, fill=LGREY)


# ================================================================ build
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_numbers(d)
    draw_timeline(d)
    for i, s in enumerate(HEROES):
        draw_hero(d, 8 + i * 340, 210, 328, 264, s)
    for i, s in enumerate(SECONDARIES):
        row, col = divmod(i, 5)
        draw_secondary(d, 8 + col * 204, 478 + row * 160, 196, 154, s)
    draw_map(d, 8, 798, 322, 156)
    draw_also(d, 338, 798, 678, 156)
    draw_footer(d)
    img.save(OUT, "PNG", optimize=True)
    print(OUT)


if __name__ == "__main__":
    main()
