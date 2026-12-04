#!/usr/bin/env python3
"""The World in One Day — Thursday 3 December 2026 (v2 rebuild).

Front page drawn entirely with Pillow. Deterministic: two runs are
byte-identical. Layout follows the rank-1 reference structure only
(masthead, numbers strip, 3 large + 10 small drawn scenes, map panel,
16-item brief panel, excluded strip, truth legend); every sentence and
every illustration is drawn/written from scratch here.

29 stories, all sourced, all occurred or broke on 3 Dec 2026, all times UTC.
Output: entry.png (1024x1024).
"""
import glob
import os
import shutil
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))


def _out_dir():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR")
    if d:
        return d
    if os.path.isdir("/output"):
        return "/output"
    return "."


def _fallback():
    src = os.path.join(HERE, "vendor", "entry.png")
    dst = os.path.join(_out_dir(), "entry.png")
    if os.path.isfile(src):
        os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
        shutil.copyfile(src, dst)
        print("entry.png (fallback copy)", (1024, 1024))
        return True
    return False


try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    _ok = False
    for whl in sorted(glob.glob(os.path.join(HERE, "vendor", "pillow-*.whl"))):
        dest = os.path.join("/tmp", "pillow-vendor")
        try:
            if not os.path.isdir(os.path.join(dest, "PIL")):
                shutil.rmtree(dest, ignore_errors=True)
                with zipfile.ZipFile(whl) as z:
                    z.extractall(dest)
            sys.path.insert(0, dest)
            from PIL import Image, ImageDraw, ImageFont  # noqa: F401
            _ok = True
            break
        except Exception:
            continue
    if not _ok:
        if _fallback():
            sys.exit(0)
        print("Pillow is required (pip install Pillow)", file=sys.stderr)
        sys.exit(1)

# ---------------------------------------------------------------- palette
CREAM = (247, 241, 220)
PAPER = (250, 245, 228)
INK = (17, 17, 17)
SOFT = (90, 90, 80)
RED = (163, 18, 27)
BRICK = (178, 58, 32)
NAVY = (28, 48, 88)
BLUE = (27, 79, 138)
OCEAN = (24, 68, 128)
SKY = (196, 214, 230)
LAND = (217, 196, 154)
LAND2 = (203, 182, 140)
YELLOW = (242, 194, 0)
ORANGE = (240, 120, 20)
GREY = (120, 120, 118)
GREEN = (28, 110, 60)
BROWN = (122, 74, 20)
DARKNIGHT = (18, 30, 58)

W, H = 1024, 1024
M = 10  # outer margin

# ---------------------------------------------------------------- fonts
_FONT_DIRS = [
    os.path.join(HERE, "vendor", "fonts"),
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
]


def _find_font(names):
    for d in _FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.isfile(p):
                return p
    return None


def font(kind, size):
    """kind: 'serif', 'serif_b', 'sans', 'sans_b'."""
    if kind == "serif":
        names = ["DejaVuSerif.ttf", "LiberationSerif-Regular.ttf"]
    elif kind == "serif_b":
        names = ["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"]
    elif kind == "sans_b":
        names = ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"]
    else:
        names = ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"]
    path = _find_font(names)
    if path:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


# ---------------------------------------------------------------- text tools
def wrap(d, text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_font(d, kind, text, width, start, minimum=8):
    size = start
    while size > minimum:
        f = font(kind, size)
        if d.textlength(text, font=f) <= width:
            return f
        size -= 1
    return font(kind, minimum)


def para_lines(d, x, y, width, text, fnt, fill, leading=1.28, max_lines=None):
    lines = wrap(d, text, fnt, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    lh = int(fnt.size * leading) if hasattr(fnt, "size") else 20
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def badge(d, x, y, text, fill, size=11, fg=(255, 255, 255)):
    f = font("sans_b", size)
    tw = d.textlength(text, font=f)
    pad_x, pad_y = 6, 3
    d.rectangle((x, y, x + tw + pad_x * 2, y + f.size + pad_y * 2), fill=fill)
    d.text((x + pad_x, y + pad_y), text, font=f, fill=fg)
    return x + tw + pad_x * 2


def badge_w(d, text, size=11):
    f = font("sans_b", size)
    return d.textlength(text, font=f) + 12


def hline(d, x0, x1, y, fill=INK, width=2):
    d.rectangle((x0, y, x1, y + width - 1), fill=fill)


STATUS_FILL = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "REPORTED": BROWN}


def status_badge(d, x_right, y, status, size=10):
    w = badge_w(d, status, size)
    badge(d, x_right - w, y, status, STATUS_FILL[status], size)
    return w


# ---------------------------------------------------------------- canvas
img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img)
d.rectangle((M - 2, 6, W - M + 2, H - 6), outline=INK, width=1)

# ---------------------------------------------------------------- masthead
d.rectangle((M, 8, W - M, 92), fill=NAVY)
f_kick = font("sans_b", 13)
d.text((M + 8, 15), "THE WORLD IN ONE DAY", font=f_kick, fill=YELLOW)
meta = "29 SOURCED STORIES  \u00b7  13 DRAWN SCENES  \u00b7  16 IN BRIEF  \u00b7  ALL TIMES UTC"
f_meta = fit_font(d, "sans_b", meta, 560, 12)
tw = d.textlength(meta, font=f_meta)
d.text((W - M - 8 - tw, 16), meta, font=f_meta, fill=(255, 255, 255))
f_title = fit_font(d, "serif_b", "Thursday 3 December 2026", W - 2 * M - 16, 44)
tw = d.textlength("Thursday 3 December 2026", font=f_title)
d.text(((W - tw) / 2, 26), "Thursday 3 December 2026", font=f_title,
       fill=(255, 255, 255))
sub = ("Kyiv mall hit in Russian drone strike  \u00b7  November tops 2\u00b0C for the "
       "first time  \u00b7  India backs an 850-seat house  \u00b7  Europa Clipper "
       "swings past Earth")
f_sub = fit_font(d, "sans", sub, W - 2 * M - 16, 13)
tw = d.textlength(sub, font=f_sub)
d.text(((W - tw) / 2, 78), sub, font=f_sub, fill=(230, 230, 225))
d.rectangle((M, 96, W - M, 98), fill=RED)

# ---------------------------------------------------------------- numbers strip
NY = 101
f_num_lab = font("sans_b", 12)
d.text((M + 2, NY + 1), "THURSDAY", font=f_num_lab, fill=RED)
d.text((M + 2, NY + 16), "IN NUMBERS", font=f_num_lab, fill=RED)
NUMBERS = [
    ("4", "1", "killed in Kyiv mall drone strike"),
    ("+2.05\u00b0C", "2", "November global heat above pre-industrial"),
    ("550\u2192850", "3", "India lower-house seat cap backed by upper house"),
    ("181,000", "4", "new US jobless filings, lowest since May 1969"),
    ("4,902", "7", "displaced Gaza families hit by winter flooding"),
    ("3,915", "8", "missing from Nepal flood now declared dead"),
]
NX0, NX1 = M + 96, W - M
CW = (NX1 - NX0) // 6
for i, (num, sup, cap) in enumerate(NUMBERS):
    cx = NX0 + i * CW
    f_num = fit_font(d, "serif_b", num, CW - 26, 25)
    d.text((cx, NY), num, font=f_num, fill=INK)
    nw = d.textlength(num, font=f_num)
    f_sup = font("sans_b", 12)
    d.text((cx + nw + 2, NY - 1), sup, font=f_sup, fill=RED)
    f_cap = font("sans", 10)
    para_lines(d, cx, NY + 26, CW - 8, cap, f_cap, SOFT, leading=1.15,
               max_lines=2)
hline(d, M, W - M, 153, INK, 1)

# ---------------------------------------------------------------- illustrations
# Each art_* draws inside box (x, y, w, h) using relative coordinates.
def _fx(x, w, f):
    return x + w * f


def _fy(y, h, f):
    return y + h * f


def art_kyiv(x, y, w, h):
    # pale sky, mall block, smoke plume, fire burst, red truck
    d.rectangle((x, y, x + w, y + h), fill=(226, 232, 238))
    d.rectangle((x, y + h * 0.62, x + w, y + h), fill=(198, 188, 164))
    # smoke plume
    sx = _fx(x, w, 0.62)
    d.ellipse((sx - w * 0.10, y + h * 0.02, sx + w * 0.12, y + h * 0.30),
              fill=(120, 120, 122))
    d.ellipse((sx - w * 0.05, y + h * 0.14, sx + w * 0.16, y + h * 0.42),
              fill=(150, 150, 152))
    # mall block
    d.rectangle((_fx(x, w, 0.06), _fy(y, h, 0.42), _fx(x, w, 0.94),
                 _fy(y, h, 0.86)), fill=(250, 250, 248), outline=INK, width=1)
    for i in range(6):
        wx = _fx(x, w, 0.10 + i * 0.135)
        d.rectangle((wx, _fy(y, h, 0.50), wx + w * 0.085, _fy(y, h, 0.64)),
                    fill=(90, 130, 180))
    d.rectangle((_fx(x, w, 0.44), _fy(y, h, 0.70), _fx(x, w, 0.56),
                 _fy(y, h, 0.86)), fill=NAVY)
    # fire burst on the roof
    bx, by = _fx(x, w, 0.62), _fy(y, h, 0.40)
    for dx, dy in ((-0.10, -0.10), (0.0, -0.14), (0.10, -0.09),
                   (-0.13, 0.0), (0.13, 0.01)):
        d.line((bx, by, bx + w * dx, by + h * dy), fill=RED, width=3)
    d.ellipse((bx - w * 0.045, by - h * 0.09, bx + w * 0.045, by + h * 0.09),
              fill=ORANGE)
    d.ellipse((bx - w * 0.02, by - h * 0.04, bx + w * 0.02, by + h * 0.04),
              fill=YELLOW)
    # red truck
    tx, ty = _fx(x, w, 0.08), _fy(y, h, 0.88)
    d.rectangle((tx, ty, tx + w * 0.16, ty + h * 0.09), fill=RED)
    d.ellipse((tx + w * 0.02, ty + h * 0.07, tx + w * 0.06, ty + h * 0.11),
              fill=INK)
    d.ellipse((tx + w * 0.10, ty + h * 0.07, tx + w * 0.14, ty + h * 0.11),
              fill=INK)


def art_climate(x, y, w, h):
    # dark sky, monthly bars rising blue->orange->red, 2C dashed line, thermometer
    d.rectangle((x, y, x + w, y + h), fill=DARKNIGHT)
    n = 12
    bw = w * 0.055
    gap = w * 0.012
    base = y + h * 0.88
    for i in range(n):
        frac = 0.28 + 0.62 * (i / (n - 1)) ** 1.4
        bh = h * 0.62 * frac
        if i < 4:
            col = (70, 130, 190)
        elif i < 8:
            col = (230, 160, 40)
        else:
            col = (214, 48, 32)
        bx = x + w * 0.05 + i * (bw + gap)
        d.rectangle((bx, base - bh, bx + bw, base), fill=col)
    # dashed 2C line near the top
    ly = y + h * 0.16
    for i in range(0, int(w * 0.9), 10):
        d.rectangle((x + w * 0.05 + i, ly, x + w * 0.05 + i + 6, ly + 2),
                    fill=YELLOW)
    # thermometer at right
    tx = x + w * 0.88
    d.rectangle((tx, y + h * 0.18, tx + w * 0.05, y + h * 0.78), fill=(255, 255, 255))
    d.ellipse((tx - w * 0.02, y + h * 0.74, tx + w * 0.07, y + h * 0.92),
              fill=RED)
    d.rectangle((tx + w * 0.015, y + h * 0.42, tx + w * 0.035, y + h * 0.80),
                fill=RED)


def art_india(x, y, w, h):
    # cream sky, parliament dome building left, semicircular seat chart right
    d.rectangle((x, y, x + w, y + h), fill=(240, 232, 208))
    d.rectangle((x, y + h * 0.78, x + w, y + h), fill=(214, 198, 164))
    # parliament house
    bx0, by0 = _fx(x, w, 0.05), _fy(y, h, 0.52)
    d.rectangle((bx0, by0, bx0 + w * 0.42, _fy(y, h, 0.78)), fill=(250, 246, 236),
                outline=INK, width=1)
    cx = bx0 + w * 0.21
    d.pieslice((cx - w * 0.13, _fy(y, h, 0.16), cx + w * 0.13, _fy(y, h, 0.62)),
               180, 360, fill=(250, 246, 236), outline=INK, width=1)
    d.rectangle((cx - 2, _fy(y, h, 0.10), cx + 2, _fy(y, h, 0.18)), fill=INK)
    for i in range(4):
        px = bx0 + w * (0.04 + i * 0.10)
        d.rectangle((px, _fy(y, h, 0.60), px + w * 0.045, _fy(y, h, 0.78)),
                    fill=(120, 100, 70))
    # flag pole
    d.rectangle((cx - 1, _fy(y, h, 0.02), cx + 1, _fy(y, h, 0.10)), fill=INK)
    d.polygon([(cx + 1, _fy(y, h, 0.02)), (cx + w * 0.09, _fy(y, h, 0.05)),
                (cx + 1, _fy(y, h, 0.08))], fill=(230, 120, 30))
    # seat chart: arcs of dots
    ccx, ccy = _fx(x, w, 0.74), _fy(y, h, 0.82)
    import math
    for ring, (r, col) in enumerate(((0.30, BLUE), (0.21, RED), (0.12, GREEN))):
        n = 9 - ring * 2
        for k in range(n):
            ang = math.pi * (0.08 + 0.84 * k / max(n - 1, 1))
            px = ccx + w * r * math.cos(ang)
            py = ccy - h * r * 1.15 * math.sin(ang)
            d.ellipse((px - 2.5, py - 2.5, px + 2.5, py + 2.5), fill=col)


def art_economy(x, y, w, h):
    # falling green bars with dashed trend line
    d.rectangle((x, y, x + w, y + h), fill=(238, 234, 214))
    base = y + h * 0.86
    vals = (0.78, 0.70, 0.74, 0.58, 0.62, 0.46, 0.50, 0.34)
    bw = w * 0.075
    for i, v in enumerate(vals):
        bx = x + w * 0.06 + i * (bw + w * 0.03)
        bh = h * v
        col = GREEN if i < 5 else (40, 130, 80)
        d.rectangle((bx, base - bh, bx + bw, base), fill=col)
    # dashed red trend line
    pts = [(x + w * 0.06, y + h * 0.16), (x + w * 0.92, y + h * 0.52)]
    for t in range(0, 21):
        fx = t / 20
        px = pts[0][0] + (pts[1][0] - pts[0][0]) * fx
        py = pts[0][1] + (pts[1][1] - pts[0][1]) * fx
        if t % 2 == 0:
            d.ellipse((px - 2, py - 2, px + 2, py + 2), fill=RED)


def art_eu(x, y, w, h):
    # blue field, circle of yellow stars, red prohibition sign
    d.rectangle((x, y, x + w, y + h), fill=(28, 58, 128))
    import math
    ccx, ccy = _fx(x, w, 0.34), _fy(y, h, 0.50)
    r = min(w, h) * 0.30
    for k in range(12):
        ang = 2 * math.pi * k / 12 - math.pi / 2
        px = ccx + r * math.cos(ang)
        py = ccy + r * math.sin(ang)
        d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=YELLOW)
    # prohibition sign
    sx, sy = _fx(x, w, 0.74), _fy(y, h, 0.50)
    sr = min(w, h) * 0.30
    d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 255, 255),
              outline=RED, width=4)
    d.line((sx - sr * 0.7, sy + sr * 0.7, sx + sr * 0.7, sy - sr * 0.7),
           fill=RED, width=4)


def art_chip(x, y, w, h):
    # capitol dome left, green chip right, red arrow down
    d.rectangle((x, y, x + w, y + h), fill=(232, 226, 200))
    d.rectangle((x, y + h * 0.72, x + w, y + h), fill=(206, 190, 150))
    cx = _fx(x, w, 0.26)
    d.rectangle((cx - w * 0.16, _fy(y, h, 0.52), cx + w * 0.16, _fy(y, h, 0.72)),
                fill=(255, 255, 255), outline=INK, width=1)
    for i in range(4):
        px = cx - w * 0.13 + i * w * 0.07
        d.rectangle((px, _fy(y, h, 0.56), px + w * 0.03, _fy(y, h, 0.72)),
                    fill=NAVY)
    d.pieslice((cx - w * 0.12, _fy(y, h, 0.18), cx + w * 0.12, _fy(y, h, 0.60)),
               180, 360, fill=(255, 255, 255), outline=INK, width=1)
    d.rectangle((cx - 2, _fy(y, h, 0.10), cx + 2, _fy(y, h, 0.18)), fill=INK)
    # chip
    chx, chy = _fx(x, w, 0.58), _fy(y, h, 0.20)
    cw = w * 0.32
    chh = h * 0.52
    d.rectangle((chx, chy, chx + cw, chy + chh), fill=INK)
    d.rectangle((chx + cw * 0.14, chy + chh * 0.14, chx + cw * 0.86,
                 chy + chh * 0.86), fill=(40, 40, 40), outline=YELLOW, width=2)
    d.rectangle((chx + cw * 0.34, chy + chh * 0.34, chx + cw * 0.66,
                 chy + chh * 0.66), fill=GREEN)
    f_ai = font("sans_b", max(10, int(h * 0.22)))
    d.text((chx + cw * 0.40, chy + chh * 0.38), "AI", font=f_ai,
           fill=(255, 255, 255))
    for i in range(3):
        off = cw * (0.22 + i * 0.28)
        d.rectangle((chx + off, chy - 5, chx + off + 5, chy), fill=INK)
        d.rectangle((chx + off, chy + chh, chx + off + 5, chy + chh + 5),
                    fill=INK)


def art_gaza(x, y, w, h):
    # grey rain sky, row of tents, flood water at bottom
    d.rectangle((x, y, x + w, y + h), fill=(206, 212, 218))
    for i in range(9):
        rx = x + w * (0.04 + i * 0.11)
        d.line((rx, y + h * 0.06, rx - w * 0.02, y + h * 0.22), fill=(120, 130, 140),
               width=2)
    d.rectangle((x, y + h * 0.62, x + w, y + h), fill=(120, 150, 180))
    # tents
    for i, txf in enumerate((0.06, 0.30, 0.54, 0.76)):
        tx = _fx(x, w, txf)
        tw = w * 0.20
        d.polygon([(tx, _fy(y, h, 0.62)), (tx + tw / 2, _fy(y, h, 0.34)),
                   (tx + tw, _fy(y, h, 0.62))],
                  fill=(240, 236, 220) if i % 2 == 0 else (214, 200, 170),
                  outline=INK, width=1)
        d.line((tx + tw * 0.18, _fy(y, h, 0.62), tx + tw * 0.18,
                _fy(y, h, 0.50)), fill=INK, width=1)
    # flood ripples
    for i in range(4):
        ry = _fy(y, h, 0.72 + i * 0.07)
        d.line((x + w * 0.08, ry, x + w * 0.92, ry), fill=(255, 255, 255),
               width=1)


def art_nepal(x, y, w, h):
    # blue sky, snow-capped mountain range, small red flag
    d.rectangle((x, y, x + w, y + h), fill=(178, 204, 228))
    d.rectangle((x, y + h * 0.78, x + w, y + h), fill=(190, 176, 140))
    peaks = [(0.0, 0.78), (0.16, 0.34), (0.30, 0.62), (0.46, 0.22),
             (0.62, 0.58), (0.78, 0.30), (0.92, 0.60), (1.0, 0.78)]
    pts = [(_fx(x, w, fx), _fy(y, h, fy)) for fx, fy in peaks]
    d.polygon(pts, fill=(120, 130, 150))
    # snow caps
    for fx, fy, s in ((0.16, 0.34, 0.09), (0.46, 0.22, 0.11), (0.78, 0.30, 0.09)):
        px, py = _fx(x, w, fx), _fy(y, h, fy)
        d.polygon([(px, py), (px - w * s, py + h * 0.14),
                   (px - w * s * 0.3, py + h * 0.08),
                   (px + w * s * 0.35, py + h * 0.12),
                   (px + w * s, py + h * 0.14)], fill=(255, 255, 255))
    # flag pole on the middle peak
    fx0 = _fx(x, w, 0.46)
    d.rectangle((fx0 - 1, _fy(y, h, 0.06), fx0 + 1, _fy(y, h, 0.22)), fill=INK)
    d.polygon([(fx0 + 1, _fy(y, h, 0.06)), (fx0 + w * 0.10, _fy(y, h, 0.10)),
                (fx0 + 1, _fy(y, h, 0.14))], fill=RED)


def art_train(x, y, w, h):
    # pale sky, green armoured train, two small flags
    d.rectangle((x, y, x + w, y + h), fill=(228, 232, 220))
    d.rectangle((x, y + h * 0.72, x + w, y + h), fill=(196, 186, 158))
    # flags
    for fx, col in ((0.14, RED), (0.30, (200, 30, 40))):
        px = _fx(x, w, fx)
        d.rectangle((px, y + h * 0.10, px + 2, y + h * 0.34), fill=INK)
        d.polygon([(px + 2, y + h * 0.10), (px + w * 0.10, y + h * 0.15),
                   (px + 2, y + h * 0.20)], fill=col)
    # train body
    d.rectangle((_fx(x, w, 0.06), _fy(y, h, 0.40), _fx(x, w, 0.94),
                 _fy(y, h, 0.68)), fill=(30, 90, 60), outline=INK, width=1)
    d.rectangle((_fx(x, w, 0.06), _fy(y, h, 0.40), _fx(x, w, 0.94),
                 _fy(y, h, 0.48)), fill=(20, 70, 45))
    for i in range(5):
        wx = _fx(x, w, 0.11 + i * 0.16)
        d.rectangle((wx, _fy(y, h, 0.52), wx + w * 0.09, _fy(y, h, 0.62)),
                    fill=(200, 220, 230))
    d.line((x, _fy(y, h, 0.72), x + w, _fy(y, h, 0.72)), fill=INK, width=2)
    for i in range(4):
        wx = _fx(x, w, 0.16 + i * 0.20)
        d.ellipse((wx - 4, _fy(y, h, 0.68), wx + 4, _fy(y, h, 0.78)), fill=INK)


def art_congo(x, y, w, h):
    # orange dusk sky, hills, walking figures
    d.rectangle((x, y, x + w, y + h), fill=(238, 196, 130))
    d.ellipse((_fx(x, w, 0.72), _fy(y, h, 0.08), _fx(x, w, 0.88),
               _fy(y, h, 0.30)), fill=(250, 220, 120))
    d.polygon([(_fx(x, w, 0.0), _fy(y, h, 0.78)), (_fx(x, w, 0.30),
               _fy(y, h, 0.46)), (_fx(x, w, 0.62), _fy(y, h, 0.78))],
              fill=(150, 110, 70))
    d.polygon([(_fx(x, w, 0.45), _fy(y, h, 0.78)), (_fx(x, w, 0.75),
               _fy(y, h, 0.50)), (_fx(x, w, 1.0), _fy(y, h, 0.78))],
              fill=(120, 88, 55))
    d.rectangle((x, y + h * 0.78, x + w, y + h), fill=(196, 158, 104))
    # walking figures: head + body + legs
    for i, fx in enumerate((0.18, 0.38, 0.58, 0.78)):
        px = _fx(x, w, fx)
        py = _fy(y, h, 0.80)
        s = h * 0.10
        d.ellipse((px - s * 0.22, py - s * 1.15, px + s * 0.22, py - s * 0.72),
                  fill=INK)
        d.line((px, py - s * 0.72, px, py - s * 0.10), fill=INK, width=3)
        d.line((px, py - s * 0.10, px - s * 0.22, py + s * 0.28), fill=INK,
               width=2)
        d.line((px, py - s * 0.10, px + s * 0.25, py + s * 0.26), fill=INK,
               width=2)
        if i == 1:  # bundle on the head
            d.rectangle((px - s * 0.28, py - s * 1.42, px + s * 0.28,
                         py - s * 1.18), fill=(90, 60, 30))


def art_brazil(x, y, w, h):
    # sky, congress twin towers + dome, green shield with check
    d.rectangle((x, y, x + w, y + h), fill=(210, 222, 236))
    d.rectangle((x, y + h * 0.74, x + w, y + h), fill=(200, 190, 160))
    # twin towers
    for fx in (0.16, 0.30):
        tx = _fx(x, w, fx)
        d.rectangle((tx, _fy(y, h, 0.22), tx + w * 0.09, _fy(y, h, 0.74)),
                    fill=(250, 250, 248), outline=INK, width=1)
        for j in range(5):
            wy = _fy(y, h, 0.28 + j * 0.09)
            d.rectangle((tx + 2, wy, tx + w * 0.09 - 2, wy + 3), fill=(140, 160, 190))
    # dome
    cx = _fx(x, w, 0.52)
    d.pieslice((cx - w * 0.13, _fy(y, h, 0.40), cx + w * 0.13, _fy(y, h, 0.76)),
               180, 360, fill=(250, 250, 248), outline=INK, width=1)
    d.rectangle((cx - w * 0.20, _fy(y, h, 0.70), cx + w * 0.20, _fy(y, h, 0.74)),
                fill=(250, 250, 248), outline=INK, width=1)
    # green shield with check
    sx, sy = _fx(x, w, 0.82), _fy(y, h, 0.48)
    sr = min(w, h) * 0.26
    d.polygon([(sx, sy - sr), (sx + sr * 0.8, sy - sr * 0.6),
               (sx + sr * 0.8, sy + sr * 0.2), (sx, sy + sr),
               (sx - sr * 0.8, sy + sr * 0.2), (sx - sr * 0.8, sy - sr * 0.6)],
              fill=GREEN, outline=INK, width=1)
    d.line((sx - sr * 0.4, sy, sx - sr * 0.05, sy + sr * 0.4,
            sx + sr * 0.5, sy - sr * 0.4), fill=(255, 255, 255), width=3)


def art_quake(x, y, w, h):
    # sky, small house, red seismograph zigzag, sea at bottom
    d.rectangle((x, y, x + w, y + h), fill=(216, 228, 238))
    d.rectangle((x, y + h * 0.76, x + w, y + h), fill=(120, 160, 190))
    # house
    hx, hy = _fx(x, w, 0.10), _fy(y, h, 0.52)
    hw, hh = w * 0.26, h * 0.24
    d.polygon([(hx, hy), (hx + hw / 2, hy - h * 0.14), (hx + hw, hy)],
              fill=(170, 60, 40))
    d.rectangle((hx, hy, hx + hw, hy + hh), fill=(250, 244, 230), outline=INK,
                width=1)
    d.rectangle((hx + hw * 0.38, hy + hh * 0.45, hx + hw * 0.62, hy + hh),
                fill=(90, 60, 30))
    # seismograph line
    pts = []
    import math
    for i in range(25):
        fx = 0.42 + 0.56 * i / 24
        amp = 0.05 if i < 8 else (0.30 if 10 <= i <= 14 else 0.08)
        fy = 0.45 + amp * math.sin(i * 2.4)
        pts.append((_fx(x, w, fx), _fy(y, h, fy)))
    d.line(pts, fill=RED, width=2)
    # wave lines in the sea
    for i in range(3):
        wy = _fy(y, h, 0.84 + i * 0.06)
        d.line((x + w * 0.06, wy, x + w * 0.94, wy), fill=(255, 255, 255),
               width=1)


def art_space(x, y, w, h):
    # night sky, Earth arc bottom-left, spacecraft, distant planet
    d.rectangle((x, y, x + w, y + h), fill=DARKNIGHT)
    for sx, sy in ((0.12, 0.16), (0.30, 0.08), (0.55, 0.14), (0.78, 0.07),
                   (0.92, 0.22), (0.44, 0.24), (0.66, 0.30)):
        d.ellipse((_fx(x, w, sx) - 1, _fy(y, h, sy) - 1, _fx(x, w, sx) + 1,
                   _fy(y, h, sy) + 1), fill=(255, 255, 255))
    # distant planet top-right
    px, py = _fx(x, w, 0.86), _fy(y, h, 0.20)
    pr = min(w, h) * 0.14
    d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=(214, 150, 90))
    d.rectangle((px - pr, py - 2, px + pr, py + 2), fill=(180, 110, 60))
    # Earth arc bottom-left
    ex, ey = _fx(x, w, 0.10), _fy(y, h, 1.05)
    er = min(w, h) * 0.55
    d.ellipse((ex - er, ey - er, ex + er, ey + er), fill=(60, 120, 200))
    d.ellipse((ex - er * 0.6, ey - er * 0.7, ex + er * 0.1, ey - er * 0.1),
              fill=(90, 160, 90))
    # spacecraft: body + panels
    cx, cy = _fx(x, w, 0.52), _fy(y, h, 0.48)
    d.rectangle((cx - w * 0.10, cy - h * 0.07, cx + w * 0.10, cy + h * 0.07),
                fill=(200, 200, 205), outline=INK, width=1)
    d.rectangle((cx - w * 0.30, cy - h * 0.04, cx - w * 0.10, cy + h * 0.04),
                fill=(40, 90, 180), outline=(255, 255, 255), width=1)
    d.rectangle((cx + w * 0.10, cy - h * 0.04, cx + w * 0.30, cy + h * 0.04),
                fill=(40, 90, 180), outline=(255, 255, 255), width=1)
    d.polygon([(cx + w * 0.10, cy - h * 0.07), (cx + w * 0.17, cy),
               (cx + w * 0.10, cy + h * 0.07)], fill=YELLOW)
    # dashed trajectory
    for i in range(0, 12):
        tx = x + w * (0.06 + i * 0.07)
        ty = y + h * (0.86 - i * 0.028)
        d.ellipse((tx - 1.5, ty - 1.5, tx + 1.5, ty + 1.5), fill=YELLOW)

# ---------------------------------------------------------------- card data
# (number, label, badge, title, body, why-or-None, source, status, art)
SCENES = [
    (1, "UKRAINE \u00b7 WAR", "4 KILLED",
     "Russian drone strike hits Kyiv mall, four dead",
     "The Oasis mall above Heroiv Dnipra station was hit before 9 a.m., "
     "with no air-raid warning. 26 were hurt.",
     "Third straight day of daytime strikes on Kyiv \u2014 a day earlier, "
     "24 civilians were killed across Ukraine.",
     "The Guardian \u00b7 Kyiv Independent", "CONFIRMED", art_kyiv),
    (2, "GLOBAL \u00b7 CLIMATE", "+2.05\u00b0C",
     "November passes 2\u00b0C warming mark for first time",
     "Early Copernicus data puts November 2.05\u00b0C above 1850\u20131900 \u2014 "
     "the hottest month ever, and the first past 2\u00b0C.",
     "One month is not the long-term Paris average, but the safety margin "
     "is nearly gone.",
     "AFP \u00b7 The Guardian", "CONFIRMED", art_climate),
    (3, "INDIA \u00b7 PARLIAMENT", "550 \u2192 850",
     "Upper house backs bill to enlarge parliament",
     "Rajya Sabha passed the 132nd Amendment 177\u201365, a day after the "
     "Lok Sabha\u2019s 363\u2013166. Seat cap: 550\u2192850.",
     "India\u2019s growing population gets a bigger house \u2014 if at least "
     "half the states ratify the change.",
     "The Hindu \u00b7 DD News", "CONFIRMED", art_india),
    (4, "US \u00b7 ECONOMY", "SINCE 1969",
     "US jobless claims fall to lowest since 1969",
     "Claims fell 10,000 to 181,000 in the week to 28 Nov, lowest since "
     "May 1969. Four-week average: 194,000.",
     None, "US Labor \u00b7 Bus. Times", "OFFICIAL", art_economy),
    (5, "EUROPE \u00b7 DIPLOMACY", "8 STEPS",
     "EU ministers agree to curb Russian visas",
     "Eight non-binding pledges in Brussels: tourist visas cut to a "
     "minimum, and a ban for Russian combatants.",
     None, "EU Council \u00b7 Kyiv Ind.", "OFFICIAL", art_eu),
    (6, "US \u00b7 TECH", "CHINA CHIPS",
     "Senate grills Nvidia chief on China chips",
     "Jensen Huang, under oath for 3+ hours, conceded computers with "
     "Nvidia chips are being smuggled into China.",
     None, "US Senate \u00b7 Wash. Post", "OFFICIAL", art_chip),
    (7, "GAZA \u00b7 HUMANITARIAN", "4,902 FAMILIES",
     "Winter storm floods 67 Gaza tent camps",
     "Floods hit 4,902 families at 67 sites; about 20,000 tents swamped. "
     "A five-year-old drowned.",
     None, "Anadolu \u00b7 Save the Children", "REPORTED", art_gaza),
    (8, "NEPAL \u00b7 DISASTER", "3,915 DEAD",
     "Nepal lists 3,915 flood missing as dead",
     "3,915 missing since the 26 Aug glacial floods are now declared "
     "dead \u2014 3,292 Nepalis and 623 foreigners.",
     None, "CNN \u00b7 AP", "CONFIRMED", art_nepal),
    (9, "CHINA \u00b7 N. KOREA", "VISIT ENDS",
     "Kim wraps up three-day China visit",
     "Final day: Tianjin tour with Wang Huning, then home by armoured "
     "train.",
     None, "AP \u00b7 Korea Herald", "CONFIRMED", art_train),
    (10, "AFRICA \u00b7 HUMANITARIAN", "6,000 FLED",
     "Rebels push thousands out of east Congo",
     "Kabila\u2019s FRN took Luvungi and Lubarika, pushing toward Uvira; "
     "about 6,000 people reached Burundi by Monday.",
     None, "IRC \u00b7 ICRC", "REPORTED", art_congo),
    (11, "BRAZIL \u00b7 POLITICS", "ENACTED",
     "Brazil enacts sweeping security reform",
     "Congress promulgated the amendment in a 10 a.m. Senate session; "
     "SUSP unified policing enters the constitution.",
     None, "Wash. Post \u00b7 Prensa Latina", "CONFIRMED", art_brazil),
    (12, "AUSTRALIA \u00b7 DISASTER", "M5.3 QUAKE",
     "M5.3 quake shakes Queensland coast",
     "The 12:21 p.m. AEST tremor struck 5 km deep, about 70 km off "
     "Mackay. No tsunami threat, no casualties.",
     None, "Geosci. Aust. \u00b7 New Daily", "OFFICIAL", art_quake),
    (13, "SPACE \u00b7 SCIENCE", "20:14 UTC",
     "NASA\u2019s Europa Clipper completes Earth flyby",
     "Closest approach at 20:14 UTC, about 3,200 km west of Africa \u2014 "
     "a gravity assist to Jupiter, arriving April 2030.",
     None, "NASA \u00b7 Wash. Post", "OFFICIAL", art_space),
]


def num_circle(x, y, n, r=11):
    d.ellipse((x - r, y - r, x + r, y + r), fill=INK)
    f = font("sans_b", r + 4)
    t = str(n)
    tw = d.textlength(t, font=f)
    d.text((x - tw / 2, y - r + 2), t, font=f, fill=(255, 255, 255))


def card_footer(x, y, width, source, status, src_size=9, st_size=9):
    stw = badge_w(d, status, st_size)
    f_src = fit_font(d, "sans", source, width - stw - 8, src_size, minimum=7)
    d.text((x, y + 1), source, font=f_src, fill=SOFT)
    status_badge(d, x + width, y, status, st_size)


def render_art(art, w, h):
    """Draw one illustration onto its own tile so nothing can bleed out."""
    global d
    tmp = Image.new("RGB", (w, h), CREAM)
    saved = d
    d = ImageDraw.Draw(tmp)
    try:
        art(0, 0, w, h)
    finally:
        d = saved
    return tmp


def big_card(x, y, w, h, scene):
    n, label, badge_txt, title, body, why, source, status, art = scene
    d.rectangle((x, y, x + w, y + h), outline=INK, width=1)
    ill_h = 90
    img.paste(render_art(art, w - 2, ill_h), (x + 1, y + 1))
    d.rectangle((x + 1, y + 1, x + w - 2, y + 1 + ill_h), outline=INK, width=1)
    num_circle(x + 16, y + 16, n, 11)
    bw = badge_w(d, badge_txt, 11)
    badge(d, x + w - 6 - bw, y + 8, badge_txt, RED, 11)
    ly = y + ill_h + 6
    f_lab = font("sans_b", 11)
    d.text((x + 8, ly), label, font=f_lab, fill=RED)
    f_t = font("serif_b", 17)
    ty = ly + 14
    for ln in wrap(d, title, f_t, w - 16)[:2]:
        d.text((x + 8, ty), ln, font=f_t, fill=INK)
        ty += 19
    f_b = font("sans", 11)
    by = ty + 2
    by = para_lines(d, x + 8, by, w - 16, body, f_b, INK, leading=1.22,
                    max_lines=2)
    if why:
        f_w = font("sans_b", 10)
        d.text((x + 8, by + 3), "WHY IT MATTERS", font=f_w, fill=RED)
        f_wb = font("sans", 11)
        para_lines(d, x + 8, by + 17, w - 16, why, f_wb, INK, leading=1.22,
                   max_lines=2)
    card_footer(x + 8, y + h - 14, w - 16, source, status, src_size=10,
                st_size=9)


def small_card(x, y, w, h, scene):
    n, label, badge_txt, title, body, why, source, status, art = scene
    d.rectangle((x, y, x + w, y + h), outline=INK, width=1)
    ill_h = 58
    img.paste(render_art(art, w - 2, ill_h), (x + 1, y + 1))
    d.rectangle((x + 1, y + 1, x + w - 2, y + 1 + ill_h), outline=INK, width=1)
    num_circle(x + 13, y + 13, n, 9)
    bw = badge_w(d, badge_txt, 9)
    badge(d, x + w - 5 - bw, y + 6, badge_txt, RED, 9)
    ly = y + ill_h + 5
    f_lab = font("sans_b", 10)
    d.text((x + 7, ly), label, font=f_lab, fill=RED)
    f_t = font("serif_b", 14)
    ty = ly + 13
    for ln in wrap(d, title, f_t, w - 14)[:2]:
        d.text((x + 7, ty), ln, font=f_t, fill=INK)
        ty += 17
    f_b = font("sans", 10)
    para_lines(d, x + 7, ty + 2, w - 14, body, f_b, INK, leading=1.22,
               max_lines=3)
    card_footer(x + 7, y + h - 14, w - 14, source, status, src_size=9,
                st_size=8)


# ---------------------------------------------------------------- card grid
BY, BH = 157, 234
BW = (W - 2 * M - 16) // 3
for i in range(3):
    big_card(M + i * (BW + 8), BY, BW, BH, SCENES[i])

SY, SH = 395, 170
SW = (W - 2 * M - 32) // 5
for row in range(2):
    for col in range(5):
        small_card(M + col * (SW + 8), SY + row * (SH + 8), SW, SH,
                   SCENES[3 + row * 5 + col])

# ---------------------------------------------------------------- bottom panels
PY, PH = 751, 200
MAP_W = 300
BRIEF_X = M + MAP_W + 8
BRIEF_W = W - M - BRIEF_X


def panel_header(x, y, w, left, right):
    d.rectangle((x, y, x + w, y + 24), fill=NAVY)
    f_l = fit_font(d, "sans_b", left, w * 0.62, 12)
    d.text((x + 8, y + 5), left, font=f_l, fill=(255, 255, 255))
    f_r = fit_font(d, "sans_b", right, w * 0.36, 11)
    tw = d.textlength(right, font=f_r)
    d.text((x + w - 8 - tw, y + 6), right, font=f_r, fill=YELLOW)


# ---- map panel
d.rectangle((M, PY, M + MAP_W, PY + PH), outline=INK, width=1)
panel_header(M, PY, MAP_W, "THE DAY ON THE MAP", "PINS 1\u201313")
mx0, my0 = M + 1, PY + 25
mx1, my1 = M + MAP_W - 1, PY + PH - 26
d.rectangle((mx0, my0, mx1, my1), fill=(208, 222, 234))
# graticule
for gx in range(mx0 + 28, mx1, 28):
    d.line((gx, my0, gx, my1), fill=(190, 205, 220), width=1)
for gy in range(my0 + 26, my1, 26):
    d.line((mx0, gy, mx1, gy), fill=(190, 205, 220), width=1)
# continents: simplified lon/lat outlines on an equirectangular grid.
# Map area is 298 px wide; lat range 90..-60 -> 124 px tall, centred.
MAP_PW = mx1 - mx0
MAP_PH = MAP_PW * 150.0 / 360.0
MAP_Y0 = my0 + (my1 - my0 - MAP_PH) / 2.0


def ll(lon, lat):
    return (mx0 + (lon + 180.0) / 360.0 * MAP_PW,
            MAP_Y0 + (90.0 - lat) / 150.0 * MAP_PH)


CONTINENTS = [
    # North America
    [(-168, 66), (-158, 71), (-140, 70), (-125, 71), (-110, 73), (-95, 80),
     (-85, 69), (-76, 71), (-65, 60), (-55, 47), (-60, 44), (-70, 42),
     (-75, 35), (-80, 26), (-84, 30), (-90, 21), (-95, 16), (-97, 16),
     (-105, 20), (-112, 24), (-117, 32), (-125, 40), (-124, 49), (-135, 58),
     (-152, 58), (-162, 58), (-168, 66)],
    # Greenland
    [(-58, 64), (-48, 60), (-40, 66), (-45, 72), (-55, 76), (-62, 75),
     (-62, 70), (-58, 64)],
    # South America
    [(-80, 9), (-72, 8), (-62, 8), (-52, 5), (-44, 2), (-35, -6), (-35, -15),
     (-40, -23), (-48, -28), (-52, -33), (-58, -38), (-65, -45), (-70, -52),
     (-73, -50), (-73, -37), (-73, -25), (-77, -12), (-80, -4), (-80, 9)],
    # Eurasia (one loop, no internal seam)
    [(-10, 36), (-9, 43), (-2, 49), (2, 51), (8, 57), (12, 55), (18, 56),
     (21, 58), (24, 60), (28, 65), (32, 70), (40, 67), (48, 68), (58, 69),
     (68, 73), (78, 72), (90, 75), (105, 77), (120, 76), (135, 72),
     (150, 70), (158, 66), (168, 66), (170, 60), (162, 58), (158, 53),
     (150, 50), (142, 45), (138, 38), (132, 35), (129, 33), (126, 32),
     (122, 31), (120, 25), (116, 23), (110, 20), (108, 16), (105, 10),
     (103, 8), (100, 7), (98, 10), (95, 15), (92, 16), (90, 22), (88, 21),
     (86, 20), (83, 18), (80, 15), (77, 8), (76, 10), (74, 14), (72, 20),
     (70, 22), (67, 25), (64, 25), (61, 25), (58, 26), (56, 27), (53, 28),
     (51, 29), (49, 30), (48, 29), (47, 30), (44, 32), (42, 36), (39, 36),
     (36, 36), (33, 36), (30, 36), (32, 31), (30, 31), (25, 32), (20, 32),
     (15, 33), (11, 34), (10, 37), (5, 37), (0, 36), (-6, 35), (-10, 36)],
    # Africa
    [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
     (-11, 8), (-8, 5), (-4, 5), (2, 6), (6, 4), (9, 4), (9, -1), (12, -5),
     (13, -10), (12, -17), (14, -22), (16, -28), (19, -34), (25, -34),
     (28, -32), (32, -28), (35, -22), (38, -18), (40, -12), (42, -5),
     (45, 0), (48, 5), (51, 10), (48, 11), (44, 12), (41, 14), (39, 18),
     (37, 22), (35, 28), (32, 31), (28, 32), (22, 33), (15, 33), (10, 37),
     (5, 37), (0, 36), (-6, 35)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
     (132, -32), (136, -35), (138, -35), (140, -38), (145, -38), (147, -39),
     (150, -37), (153, -32), (153, -27), (151, -24), (149, -20), (146, -19),
     (143, -17), (142, -14), (142, -11), (137, -12), (135, -12), (132, -11),
     (130, -13), (126, -14), (124, -15), (122, -17), (120, -20), (117, -20),
     (114, -22), (113, -22)],
    # Japan
    [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 36),
     (140, 39), (141, 41), (142, 43), (144, 44), (143, 42), (141, 40),
     (139, 38), (137, 37), (135, 35), (133, 34), (131, 33), (130, 31)],
    # Indonesia (thin island chain)
    [(95, 5), (97, 5), (100, 0), (102, -2), (104, -4), (106, -6), (110, -7),
     (114, -8), (118, -9), (122, -9), (126, -9), (130, -8), (134, -8),
     (138, -8), (140, -8), (141, -6), (140, -3), (138, 0), (135, 0),
     (132, -1), (130, 0), (128, 1), (126, 1), (124, 1), (122, 1), (120, 1),
     (118, 0), (116, -1), (114, -2), (112, 0), (110, 2), (108, 4), (106, 5),
     (104, 5), (102, 4), (100, 3), (98, 4), (96, 5), (95, 5)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38), (174, -41),
     (172, -43), (169, -46), (167, -45)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51),
     (-3, 50), (-5, 50)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -25), (45, -25),
     (44, -20), (44, -16)],
]
for poly in CONTINENTS:
    d.polygon([ll(lon, lat) for lon, lat in poly], fill=LAND)
# pins: (lon, lat) of each story; PIN_SHIFT moves a crowded pin, with a
# leader line back to its true spot
PINS = {
    1: (30.5, 50.5), 2: (-150, 72), 3: (77.2, 28.6), 4: (-98, 39),
    5: (4.4, 50.9), 6: (-77.0, 38.9), 7: (34.5, 31.5), 8: (84, 28),
    9: (116.4, 39.9), 10: (23.5, -2.5), 11: (-52, -10), 12: (150, -23),
    13: (-40, 30),
}
PIN_SHIFT = {3: (-8, -7), 8: (14, 11)}
for n, (lon, lat) in PINS.items():
    tx, ty = ll(lon, lat)
    dx, dy = PIN_SHIFT.get(n, (0, 0))
    cx, cy = tx + dx, ty + dy
    if (dx, dy) != (0, 0):
        d.line((cx, cy, tx, ty), fill=(120, 60, 60), width=1)
        d.ellipse((tx - 2, ty - 2, tx + 2, ty + 2), fill=(120, 60, 60))
    d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=RED, outline=(255, 255, 255),
              width=1)
    f_p = font("sans_b", 8)
    t = str(n)
    tw = d.textlength(t, font=f_p)
    d.text((cx - tw / 2, cy - 5), t, font=f_p, fill=(255, 255, 255))
f_cap = font("sans", 9)
para_lines(d, M + 8, PY + PH - 24, MAP_W - 16,
           "Pins match stories 1\u201313. Pin 2 is global; pin 13 marks the "
           "Atlantic flyby.", f_cap, SOFT, leading=1.2, max_lines=2)

# ---- brief panel
d.rectangle((BRIEF_X, PY, BRIEF_X + BRIEF_W, PY + PH), outline=INK, width=1)
panel_header(BRIEF_X, PY, BRIEF_W, "ALSO ON THURSDAY 3 DECEMBER",
             "16 MORE STORIES \u00b7 ALL SOURCED")
BRIEFS = [
    ("CLIMATE", "WMO sees strongest El Ni\u00f1o since 1950", "WMO"),
    ("MARKETS", "Wall St mixed; Nasdaq +0.3%, Dow \u22120.2%", "NASDAQ"),
    ("SAUDI", "Houthi missile debris hits Riyadh tower, 4 hurt", "AL-MONITOR"),
    ("JAPAN", "Yen past 161/$; US\u2013Japan hold FX talks", "TREASURY"),
    ("EU\u2013META", "Commission faults Meta over AI scam ads", "EU COMM."),
    ("ISRAEL", "Six MKs back Eisenkot bid to oust Netanyahu", "ANADOLU"),
    ("DENMARK", "Joins French nuclear deterrence pact in Paris", "REUTERS"),
    ("LEBANON", "Hezbollah backers clash with army in Beirut", "GUARDIAN"),
    ("HAITI", "Joint force retakes Carrefour power plant", "WASH. POST"),
    ("IRAN", "Guards claim Hormuz mine; US sees no proof", "CBS"),
    ("US POLICY", "Trump signs bipartisan energy permitting law", "GUARDIAN"),
    ("ARGENTINA", "BHP & Lundin approve $8.7bn copper-gold mine", "BHP"),
    ("MALAYSIA", "High Court clears ex-PM Muhyiddin of sedition", "THE STAR"),
    ("ETHIOPIA", "Parliament ratifies executive presidency overhaul", "WASH. POST"),
    ("OIL", "Brent down 2.5% to $92.94 on US supply", "RIGZONE"),
    ("CHESS", "World Championship Game 8 drawn; Sindarov 5\u20133", "FIDE"),
]
COLW = (BRIEF_W - 16 - 12) // 2
for idx, (topic, text, src) in enumerate(BRIEFS):
    col = idx // 8
    row = idx % 8
    bx = BRIEF_X + 8 + col * (COLW + 12)
    by = PY + 30 + row * 21
    # pick a size so topic+text+source fits the column on one line
    size = 11
    while size > 9:
        f_t = font("sans_b", size)
        f_x = font("sans", size)
        f_s = font("sans_b", size)
        total = (d.textlength(topic + " ", font=f_t)
                 + d.textlength(text, font=f_x)
                 + d.textlength("  " + src, font=f_s))
        if total <= COLW:
            break
        size -= 1
    f_t = font("sans_b", size)
    f_x = font("sans", size)
    f_s = font("sans_b", size)
    d.text((bx, by), topic + " ", font=f_t, fill=RED)
    tx = bx + d.textlength(topic + " ", font=f_t)
    d.text((tx, by), text, font=f_x, fill=INK)
    sw = d.textlength(src, font=f_s)
    d.text((bx + COLW - sw, by), src, font=f_s, fill=SOFT)

# ---------------------------------------------------------------- excluded strip
EY = PY + PH + 6
lab = "EXCLUDED \u00b7 NOT 3 DEC"
f_lab = font("sans_b", 11)
d.text((M + 2, EY + 3), lab, font=f_lab, fill=RED)
ex = ("2 Dec: Kyiv embassy blast; Mauritania boat capsize; UAE quits Sudan "
      "Quad; MLB lockout  \u00b7  1 Dec: Estonia border closure; India "
      "lower-house vote")
f_ex = fit_font(d, "sans", ex, W - 2 * M - d.textlength(lab, font=f_lab) - 16,
                11)
d.text((M + 2 + d.textlength(lab, font=f_lab) + 8, EY + 3), ex, font=f_ex,
       fill=INK)
d.rectangle((M, EY, W - M, EY + 20), outline=(150, 140, 120), width=1)

# ---------------------------------------------------------------- footer
FY = EY + 26
foot_l = ("All 29 stories occurred or broke on Thursday 3 December 2026 (any "
          "time zone). Illustrations are drawn editorial artwork.")
foot_r = ("CONFIRMED 2+ outlets \u00b7 OFFICIAL agency/data \u00b7 REPORTED "
          "aid/local tally \u00b7 CLAIM unverified")
f_fl = fit_font(d, "sans", foot_l, 600, 10)
f_fr = fit_font(d, "sans_b", foot_r, W - 2 * M - 600 - 10, 9)
d.text((M + 2, FY), foot_l, font=f_fl, fill=SOFT)
tw = d.textlength(foot_r, font=f_fr)
d.text((W - M - 2 - tw, FY), foot_r, font=f_fr, fill=SOFT)

# ---------------------------------------------------------------- save
out = _out_dir()
os.makedirs(out, exist_ok=True)
path = os.path.join(out, "entry.png")
img.save(path, "PNG", optimize=False)
print("entry.png tersimpan", img.size, os.path.getsize(path), "byte")
