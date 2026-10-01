# -*- coding: utf-8 -*-
"""
Controls D. Automation - business card prototypes (v2).

Palette + motifs from the live site (src/app/globals.css,
concept-kit-horizon-d/tokens/design-tokens.json). Bahnschrift is the typeface the
logo wordmark is outlined from, so headings match the brand exactly; Segoe UI
stands in for the site's Source Sans 3 (not installed locally).

Geometry: US card 3.5 x 2.0 in, 0.125 in bleed. Canvas 3.75 x 2.25 in,
rendered at 300 DPI (1125 x 675), supersampled 2x.
"""
import math
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- paths
# Self-locating: run this file from anywhere and it writes back into this
# folder, reading brand masters from the repo root two levels up.
OUT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(OUT, "assets")
PREV = os.path.join(OUT, "previews")
PRINT = os.path.join(OUT, "print")
for d in (ASSETS, PREV, PRINT):
    os.makedirs(d, exist_ok=True)

REPO = os.path.abspath(os.path.join(OUT, os.pardir, os.pardir))
KIT = os.path.join(REPO, "concept-kit-horizon-d")

# ---------------------------------------------------------------- brand
NAVY = (8, 26, 43)
ROYAL = (20, 108, 148)
CIRCUIT = (57, 184, 200)
SUN = (215, 162, 58)
STEEL = (117, 131, 142)
SILVER = (215, 225, 229)
MIST = (237, 244, 245)
PAPER = (245, 241, 232)
WHITE = (255, 255, 255)

R_WHITE = (255, 255, 255)
R_ROYAL = (76, 156, 195)
R_CIRCUIT = (97, 209, 220)
R_STEEL = (184, 195, 202)
R_GOLD = (242, 185, 77)

# ---------------------------------------------------------------- content
NAME = "Derick Montes"
TITLE = "Owner"
PHONE = "(484) 951-4997"
EMAIL = "derick.montes@controlsdautomation.com"
WEB = "controlsdautomation.com"
TAGLINE = "Control today. Automate tomorrow."
SERVICES = "PLC  \u00b7  HMI  \u00b7  SCADA"
PLATFORMS = "Rockwell  \u00b7  GE  \u00b7  Keyence"
AREA = "Serving industrial facilities nationwide"
HOURS = "Mon-Fri  8:00 AM - 5:00 PM"

# ---------------------------------------------------------------- geometry
DPI, SS = 300, 2
TRIM_W, TRIM_H, BLEED = 3.5, 2.0, 0.125
CW = int(round((TRIM_W + 2 * BLEED) * DPI))
CH = int(round((TRIM_H + 2 * BLEED) * DPI))
DW, DH = CW * SS, CH * SS
M = 74

# bottom text band - explicit, non-overlapping baselines
BOT = CH - M            # 601
NAME_Y = BOT - 100      # 501
TITLE_Y = BOT - 58      # 543
RULE_Y = BOT - 152      # 449  (clear above the name)
C1_Y, C2_Y, C3_Y = BOT - 100, BOT - 64, BOT - 28

FONTS = {
    "bahn": r"C:\Windows\Fonts\bahnschrift.ttf",
    "segoe": r"C:\Windows\Fonts\segoeui.ttf",
    "segoesb": r"C:\Windows\Fonts\seguisb.ttf",
    "segoeb": r"C:\Windows\Fonts\segoeuib.ttf",
    "consola": r"C:\Windows\Fonts\consola.ttf",
}


def bahn(size, weight=700, width=100):
    f = ImageFont.truetype(FONTS["bahn"], int(round(size * SS)))
    f.set_variation_by_axes([weight, width])
    return f


def ui(size, kind="segoe"):
    return ImageFont.truetype(FONTS[kind], int(round(size * SS)))


# ---------------------------------------------------------------- assets
SRC_PALETTE = np.array([NAVY, ROYAL, CIRCUIT, STEEL, SUN], dtype=np.float32)


def recolor(src, dst, mapping):
    im = Image.open(src).convert("RGBA")
    a = np.array(im).astype(np.float32)
    rgb, alpha = a[..., :3], a[..., 3]
    idx = ((rgb[None, ...] - SRC_PALETTE[:, None, None, :]) ** 2).sum(-1).argmin(0)
    out = np.zeros_like(a)
    for i, col in enumerate(mapping):
        sel = idx == i
        out[sel, 0], out[sel, 1], out[sel, 2] = col
    out[..., 3] = alpha
    Image.fromarray(out.astype(np.uint8), "RGBA").save(dst)
    return dst


def prepare_assets():
    logo_navy = os.path.join(ASSETS, "logo_navy.png")
    mark_navy = os.path.join(ASSETS, "mark_navy.png")
    shutil.copyfile(os.path.join(REPO, "public", "branding", "logo.png"), logo_navy)
    shutil.copyfile(os.path.join(KIT, "icons", "png", "horizon-d-mark-1024.png"), mark_navy)

    rev = [R_WHITE, R_ROYAL, R_CIRCUIT, R_STEEL, R_GOLD]
    logo_white = recolor(logo_navy, os.path.join(ASSETS, "logo_white.png"), rev)
    mark_white = recolor(mark_navy, os.path.join(ASSETS, "mark_white.png"), rev)
    recolor(mark_navy, os.path.join(ASSETS, "mark_white_mono.png"), [WHITE] * 5)
    recolor(mark_navy, os.path.join(ASSETS, "mark_navy_mono.png"), [NAVY] * 5)
    return dict(
        logo_navy=logo_navy, logo_white=logo_white,
        mark_navy=mark_navy, mark_white=mark_white,
        mark_white_mono=os.path.join(ASSETS, "mark_white_mono.png"),
        mark_navy_mono=os.path.join(ASSETS, "mark_navy_mono.png"),
    )


# ---------------------------------------------------------------- painter
def with_alpha(layer, opacity):
    if opacity >= 1.0:
        return layer
    out = layer.copy()
    out.putalpha(layer.getchannel("A").point(lambda v: int(v * opacity)))
    return out


class P:
    def __init__(self, bg=None):
        self.img = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))
        if bg:
            self.img.paste(Image.new("RGBA", (DW, DH), bg + (255,)), (0, 0))
        self.d = ImageDraw.Draw(self.img)

    def over(self, layer, opacity=1.0):
        self.img.alpha_composite(with_alpha(layer.convert("RGBA"), opacity))
        return self

    def rect(self, x, y, w, h, fill):
        self.d.rectangle([x * SS, y * SS, (x + w) * SS, (y + h) * SS], fill=fill)

    def rrect(self, x, y, w, h, r, fill=None, outline=None, ow=1):
        self.d.rounded_rectangle([x * SS, y * SS, (x + w) * SS, (y + h) * SS],
                                 radius=r * SS, fill=fill, outline=outline,
                                 width=max(1, int(ow * SS)))

    def line(self, x1, y1, x2, y2, fill, w=1):
        self.d.line([x1 * SS, y1 * SS, x2 * SS, y2 * SS], fill=fill, width=max(1, int(w * SS)))

    def arc(self, cx, cy, r, a0, a1, fill, w=2):
        self.d.arc([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS],
                   a0, a1, fill=fill, width=max(1, int(w * SS)))

    def poly(self, pts, fill):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill)

    def text(self, x, y, s, font, fill, anchor="ls", tracking=0.0):
        if not tracking:
            self.d.text((x * SS, y * SS), s, font=font, fill=fill, anchor=anchor)
            return
        widths = [self.d.textlength(c, font=font) for c in s]
        total = sum(widths) + tracking * SS * (len(s) - 1)
        ax = x * SS
        if anchor[0] == "m":
            ax -= total / 2
        elif anchor[0] == "r":
            ax -= total
        for c, w in zip(s, widths):
            self.d.text((ax, y * SS), c, font=font, fill=fill, anchor="l" + anchor[1])
            ax += w + tracking * SS

    def text_w(self, s, font, tracking=0.0):
        return (sum(self.d.textlength(c, font=font) for c in s)
                + tracking * SS * max(len(s) - 1, 0)) / SS

    def logo(self, path, x, y, w=None, h=None, opacity=1.0, anchor="lt"):
        lg = Image.open(path).convert("RGBA")
        if w:
            lg = lg.resize((int(round(w * SS)), int(round(lg.height * w * SS / lg.width))), Image.LANCZOS)
        elif h:
            lg = lg.resize((int(round(lg.width * h * SS / lg.height)), int(round(h * SS))), Image.LANCZOS)
        px, py = x * SS, y * SS
        if anchor[0] == "c":
            px -= lg.width / 2
        elif anchor[0] == "r":
            px -= lg.width
        if anchor[1] == "c":
            py -= lg.height / 2
        elif anchor[1] == "b":
            py -= lg.height
        self.img.alpha_composite(with_alpha(lg, opacity), (int(round(px)), int(round(py))))


# ---------------------------------------------------------------- effects
def multistop_grad(stops, positions, angle):
    """Correct multi-stop linear gradient (v1's arithmetic produced a black wedge)."""
    yy, xx = np.mgrid[0:DH, 0:DW].astype(np.float32)
    a = math.radians(angle)
    t = xx * math.cos(a) + yy * math.sin(a)
    t = (t - t.min()) / max(t.max() - t.min(), 1e-6)
    stops = np.array(stops, np.float32)
    pos = np.array(positions, np.float32)
    out = np.zeros((DH, DW, 3), np.float32)
    for i in range(len(pos) - 1):
        p0, p1 = pos[i], pos[i + 1]
        local = np.clip((t - p0) / max(p1 - p0, 1e-6), 0, 1)
        blend = stops[i][None, None, :] * (1 - local[..., None]) + stops[i + 1][None, None, :] * local[..., None]
        m = ((t >= p0) & (t <= p1))[..., None]
        out = np.where(m, blend, out)
    out = np.where((t < pos[0])[..., None], stops[0][None, None, :], out)
    out = np.where((t > pos[-1])[..., None], stops[-1][None, None, :], out)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def linear_grad(c1, c2, angle=90.0):
    return multistop_grad([c1, c2], [0.0, 1.0], angle)


def radial(cx, cy, rx, ry, color, alpha, power=2.0):
    yy, xx = np.mgrid[0:DH, 0:DW].astype(np.float32)
    d = np.sqrt(((xx - cx * DW) / (rx * DW)) ** 2 + ((yy - cy * DH) / (ry * DH)) ** 2)
    a = (np.clip(1 - d, 0, 1) ** power) * alpha
    lay = np.zeros((DH, DW, 4), np.uint8)
    lay[..., 0], lay[..., 1], lay[..., 2] = color
    lay[..., 3] = a.astype(np.uint8)
    return Image.fromarray(lay, "RGBA")


def circuit_grid(spacing=56.0, color=CIRCUIT, alpha=12, lw=1.0):
    lay = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    sp, w = spacing * SS, max(1, int(lw * SS))
    x = 0.0
    while x <= DW:
        d.line([(x, 0), (x, DH)], fill=color + (alpha,), width=w)
        x += sp
    y = 0.0
    while y <= DH:
        d.line([(0, y), (DW, y)], fill=color + (alpha,), width=w)
        y += sp
    return lay


def arc_glow(cx, cy, r, a0, a1, color, width, layers=3):
    lay = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(layers):
        grow = i * width * 1.5
        al = int(46 / (i + 1.6))
        d.arc([(cx - r - grow) * SS, (cy - r - grow) * SS,
               (cx + r + grow) * SS, (cy + r + grow) * SS],
              a0, a1, fill=color + (al,), width=max(1, int(width * SS)))
    return lay


def centre_chips(p, y, items, font, fg, bg, gap=12.0, px=17.0, h=36.0):
    widths = [p.text_w(it, font) + px * 2 for it in items]
    total = sum(widths) + gap * (len(items) - 1)
    cx = (CW - total) / 2
    for it, w in zip(items, widths):
        p.rrect(cx, y, w, h, h / 2, fill=bg + (255,))
        p.text(cx + w / 2, y + h * 0.68, it, font, fg + (255,), anchor="ms")
        cx += w + gap


# ============================================================ 01 Horizon Navy
def d01(A):
    p = P()
    p.over(linear_grad(NAVY, (12, 44, 68), 118))
    p.over(radial(0.06, -0.10, 0.85, 1.00, CIRCUIT, 54))
    p.over(radial(1.04, 1.10, 0.70, 0.85, SUN, 30))
    p.over(circuit_grid(56, CIRCUIT, 11))
    p.over(arc_glow(-40, 760, 560, 258, 342, CIRCUIT, 5.0, 3))
    p.over(arc_glow(-40, 760, 505, 262, 338, ROYAL, 8.0, 3))
    p.over(arc_glow(-40, 760, 448, 266, 334, SUN, 2.6, 2))
    # watermark bleeds off the empty top-right corner
    p.logo(A["mark_white_mono"], CW + 52, -46, h=460, opacity=0.07, anchor="rt")
    p.logo(A["logo_white"], M, M - 6, w=352)
    p.rect(M, RULE_Y, 46, 3.0, SUN + (255,))
    p.text(M, NAME_Y, NAME, bahn(49, 700), WHITE + (255,))
    p.text(M, TITLE_Y, TITLE.upper(), ui(23, "segoesb"), CIRCUIT + (255,), tracking=3.4)
    p.text(M, BOT - 4, SERVICES, ui(21, "segoe"), (150, 172, 186, 255), tracking=1.4)
    cf = ui(27, "segoe")
    for ln, yy in [(PHONE, C1_Y), (EMAIL, C2_Y), (WEB, C3_Y)]:
        p.text(CW - M, yy, ln, cf, SILVER + (255,), anchor="rs")

    b = P()
    b.over(linear_grad((10, 33, 53), NAVY, 128))
    b.over(radial(0.5, 1.22, 0.95, 0.85, CIRCUIT, 44))
    b.over(radial(0.5, -0.16, 0.80, 0.60, ROYAL, 40))
    b.over(circuit_grid(56, CIRCUIT, 10))
    b.logo(A["mark_white"], CW / 2, 150, h=180, anchor="ct")
    b.text(CW / 2, 400, TAGLINE, bahn(35, 600), SUN + (255,), anchor="ms", tracking=3.0)
    b.rect(CW / 2 - 150, 432, 300, 1.6, (255, 255, 255, 70))
    b.text(CW / 2, 486, SERVICES, ui(28, "segoe"), WHITE + (255,), anchor="ms", tracking=1.4)
    b.text(CW / 2, 524, PLATFORMS, ui(24, "segoe"), (183, 199, 210, 255), anchor="ms", tracking=1.0)
    b.text(CW / 2, BOT + 8, AREA, ui(21, "segoe"), (140, 160, 174, 255), anchor="ms", tracking=1.6)
    return p, b


# ============================================================ 02 Paper Light
def d02(A):
    p = P()
    p.over(linear_grad(PAPER, (253, 252, 249), 108))
    p.over(radial(0.92, -0.12, 0.80, 0.95, CIRCUIT, 26))
    p.over(radial(-0.05, 1.12, 0.75, 0.80, SUN, 22))
    p.over(circuit_grid(56, ROYAL, 7))
    p.rect(0, 0, CW, 11, SUN + (255,))
    p.logo(A["logo_navy"], M, M - 8, w=430)
    p.rect(M, RULE_Y, CW - 2 * M, 1.8, (8, 26, 43, 46))
    p.text(M, NAME_Y, NAME, bahn(50, 700), NAVY + (255,))
    p.text(M, TITLE_Y, TITLE.upper(), ui(23, "segoesb"), ROYAL + (255,), tracking=3.4)
    p.text(M, BOT - 4, SERVICES, ui(21, "segoe"), (120, 138, 150, 255), tracking=1.4)
    cf = ui(27, "segoe")
    for ln, yy in [(PHONE, C1_Y), (EMAIL, C2_Y), (WEB, C3_Y)]:
        p.text(CW - M, yy, ln, cf, (74, 90, 102, 255), anchor="rs")

    # back: navy logo on the light upper area, angled navy band below
    b = P()
    b.over(linear_grad((253, 252, 249), PAPER, 108))
    b.over(circuit_grid(56, ROYAL, 6))
    b.logo(A["logo_navy"], M, M - 6, w=380)
    b.poly([(0, 286), (CW, 238), (CW, CH), (0, CH)], NAVY + (255,))
    b.over(radial(0.18, 1.32, 0.72, 0.78, CIRCUIT, 36))
    b.over(radial(0.95, 1.42, 0.62, 0.72, SUN, 26))
    b.over(circuit_grid(56, CIRCUIT, 9))
    b.over(arc_glow(1120, 1180, 560, 212, 288, CIRCUIT, 4.0, 2))
    b.logo(A["mark_white_mono"], CW - M + 14, CH - M + 26, h=190, opacity=0.13, anchor="rb")
    b.text(M, 356, TAGLINE, bahn(31, 600), SUN + (255,), tracking=2.6)
    b.text(M, 420, SERVICES, ui(28, "segoe"), WHITE + (255,), tracking=1.2)
    b.text(M, 462, PLATFORMS, ui(24, "segoe"), (183, 199, 210, 255), tracking=0.8)
    cf2 = ui(25, "segoe")
    for ln, yy in [(PHONE, 516), (EMAIL, 548), (WEB, 580)]:
        b.text(M, yy, ln, cf2, (205, 219, 227, 255))
    return p, b


# ============================================================ 03 Royal Split
def d03(A):
    p = P()
    p.over(linear_grad(NAVY, (14, 52, 78), 120))
    p.poly([(0, CH), (0, 344), (CW, 96), (CW, CH)], ROYAL + (255,))
    p.poly([(0, 470), (0, 386), (CW, 138), (CW, 222)], CIRCUIT + (255,))
    p.over(radial(0.98, 0.02, 0.75, 0.85, CIRCUIT, 40))
    p.over(radial(0.05, 1.05, 0.75, 0.75, SUN, 26))
    p.over(circuit_grid(56, CIRCUIT, 12))
    p.over(arc_glow(1120, 1160, 620, 208, 292, CIRCUIT, 4.0, 2))
    p.logo(A["logo_white"], CW - M, M - 4, w=358, anchor="rt")
    # name/title left, contact right - the diagonal cyan stripe passes through
    # y=375..448 at this x, so the text band must start below it.
    p.text(M, NAME_Y, NAME, bahn(50, 700), WHITE + (255,))
    p.text(M, TITLE_Y, TITLE.upper(), ui(23, "segoesb"), (226, 244, 248, 255), tracking=3.4)
    cf = ui(26, "segoe")
    for ln, yy in [(PHONE, C1_Y), (EMAIL, C2_Y), (WEB, C3_Y)]:
        p.text(CW - M, yy, ln, cf, (226, 240, 245, 255), anchor="rs")

    b = P()
    b.over(linear_grad(NAVY, (10, 36, 56), 125))
    b.over(radial(0.5, 1.30, 1.00, 0.95, ROYAL, 70))
    b.over(radial(0.5, -0.20, 0.85, 0.65, CIRCUIT, 40))
    b.over(circuit_grid(56, CIRCUIT, 11))
    for r, (a0, a1), col, w in [(760, (198, 344), CIRCUIT, 5.0),
                               (668, (204, 338), ROYAL, 9.0),
                               (576, (210, 332), SUN, 2.8)]:
        b.over(arc_glow(CW / 2, 980, r, a0, a1, col, w, 3))
    b.logo(A["mark_white"], CW / 2, 128, h=172, anchor="ct")
    b.text(CW / 2, 372, TAGLINE, bahn(34, 600), SUN + (255,), anchor="ms", tracking=3.0)
    b.rect(CW / 2 - 140, 404, 280, 1.6, (255, 255, 255, 70))
    b.text(CW / 2, 466, SERVICES, ui(28, "segoe"), WHITE + (255,), anchor="ms", tracking=1.4)
    b.text(CW / 2, 508, PLATFORMS, ui(24, "segoe"), (183, 199, 210, 255), anchor="ms", tracking=1.0)
    b.text(CW / 2, BOT + 6, AREA, ui(21, "segoe"), (150, 172, 186, 255), anchor="ms", tracking=1.6)
    return p, b


# ============================================================ 04 Metallic Panel
def d04(A):
    metal = [(255, 255, 255), (243, 247, 247), (225, 235, 237)]
    p = P()
    p.over(multistop_grad(metal, [0.0, 0.5, 1.0], 135))
    p.over(circuit_grid(56, ROYAL, 8))
    p.over(radial(0.96, 0.04, 0.62, 0.80, CIRCUIT, 20))
    p.rrect(38, 38, CW - 76, CH - 76, 17, outline=(201, 214, 219, 255), ow=1.6)
    p.rrect(47, 47, CW - 94, CH - 94, 13, outline=(255, 255, 255, 255), ow=1.2)
    p.rect(M - 40, M - 30, 4.0, 74, SUN + (255,))
    p.logo(A["logo_navy"], M - 22, M - 26, w=400)
    p.logo(A["mark_navy_mono"], CW - 96, 92, h=140, opacity=0.09, anchor="ct")
    p.rect(M - 22, RULE_Y, CW - 2 * M + 44, 1.8, (8, 26, 43, 44))
    p.text(M - 22, NAME_Y, NAME, bahn(48, 700), NAVY + (255,))
    p.text(M - 22, TITLE_Y, TITLE.upper(), ui(23, "segoesb"), ROYAL + (255,), tracking=3.4)
    p.text(M - 22, BOT - 20, SERVICES, ui(21, "segoe"), (108, 126, 138, 255), tracking=1.4)
    cf = ui(26, "segoe")
    for ln, yy in [(PHONE, C1_Y), (EMAIL, C2_Y), (WEB, C3_Y)]:
        p.text(CW - M + 22, yy, ln, cf, (72, 88, 100, 255), anchor="rs")

    b = P()
    b.over(multistop_grad([(246, 249, 250), (233, 241, 242), (214, 227, 230)], [0.0, 0.5, 1.0], 135))
    b.over(circuit_grid(56, ROYAL, 7))
    b.rrect(38, 38, CW - 76, CH - 76, 17, outline=(190, 206, 212, 255), ow=1.6)
    b.rrect(47, 47, CW - 94, CH - 94, 13, outline=(255, 255, 255, 255), ow=1.2)
    b.logo(A["mark_navy"], CW / 2, 140, h=158, anchor="ct")
    b.text(CW / 2, 376, TAGLINE, bahn(33, 600), NAVY + (255,), anchor="ms", tracking=2.8)
    b.rect(CW / 2 - 130, 406, 260, 1.8, SUN + (255,))
    centre_chips(b, 452, ["PLC", "HMI", "SCADA", "Migrations"], ui(23, "segoesb"), NAVY, WHITE)
    b.text(CW / 2, 548, PLATFORMS, ui(23, "segoe"), (96, 114, 126, 255), anchor="ms", tracking=0.8)
    b.text(CW / 2, BOT + 4, AREA, ui(21, "segoe"), (108, 124, 136, 255), anchor="ms", tracking=1.6)
    return p, b


# ============================================================ 05 Blueprint
def d05(A):
    p = P()
    p.over(linear_grad((5, 18, 30), (9, 31, 50), 115))
    p.over(circuit_grid(37.5, CIRCUIT, 20, lw=1.0))
    p.over(circuit_grid(150, CIRCUIT, 34, lw=1.2))
    p.over(radial(0.10, -0.06, 0.80, 0.90, CIRCUIT, 40))
    p.over(radial(1.00, 1.06, 0.62, 0.75, SUN, 24))
    p.logo(A["mark_white_mono"], CW - 120, 300, h=250, opacity=0.04, anchor="ct")
    for cx, cy, dx, dy in [(M - 18, M - 18, 1, 1), (CW - M + 18, M - 18, -1, 1),
                           (M - 18, CH - M + 18, 1, -1), (CW - M + 18, CH - M + 18, -1, -1)]:
        p.line(cx, cy, cx + 34 * dx, cy, CIRCUIT + (150,), 1.6)
        p.line(cx, cy, cx, cy + 34 * dy, CIRCUIT + (150,), 1.6)
    p.logo(A["logo_white"], M, M - 4, w=336)
    p.line(M, M + 88, CW - M, M + 88, (57, 184, 200, 90), 1.4)
    p.text(M, M + 116, "// CONTROLS ENGINEERING", ui(20, "consola"), CIRCUIT + (255,), tracking=1.2)
    p.text(M, NAME_Y, NAME, bahn(48, 700), WHITE + (255,))
    p.text(M, TITLE_Y, TITLE.upper(), ui(23, "segoesb"), SUN + (255,), tracking=3.4)
    p.line(M, BOT - 6, M + 300, BOT - 6, (255, 255, 255, 55), 1.4)
    cf = ui(25, "consola")
    for ln, yy in [(PHONE, C1_Y), (EMAIL, C2_Y), (WEB, C3_Y)]:
        p.text(CW - M, yy, ln, cf, (198, 214, 224, 255), anchor="rs")

    b = P()
    b.over(linear_grad((6, 20, 33), (8, 27, 44), 115))
    b.over(circuit_grid(37.5, CIRCUIT, 18, lw=1.0))
    b.over(circuit_grid(150, CIRCUIT, 30, lw=1.2))
    b.over(radial(0.5, 1.28, 1.00, 0.95, ROYAL, 62))
    b.rrect(M - 26, 104, CW - 2 * (M - 26), CH - 208, 6, outline=(57, 184, 200, 110), ow=1.4)
    b.logo(A["mark_white"], CW / 2, 156, h=148, anchor="ct")
    b.text(CW / 2, 356, TAGLINE, bahn(33, 600), SUN + (255,), anchor="ms", tracking=2.8)
    b.line(CW / 2 - 140, 388, CW / 2 + 140, 388, (57, 184, 200, 110), 1.4)
    b.text(CW / 2, 436, SERVICES, ui(26, "consola"), WHITE + (255,), anchor="ms", tracking=1.0)
    b.text(CW / 2, 474, PLATFORMS, ui(22, "consola"), (170, 194, 208, 255), anchor="ms", tracking=0.8)
    b.text(CW / 2, 534, HOURS, ui(21, "consola"), (146, 172, 188, 255), anchor="ms", tracking=1.0)
    b.text(CW / 2, BOT + 2, AREA, ui(20, "consola"), (120, 148, 166, 255), anchor="ms", tracking=1.2)
    return p, b


# ============================================================ render / export
DESIGNS = [
    ("01", "horizon-navy", d01, "Horizon Navy"),
    ("02", "paper-light", d02, "Paper Light"),
    ("03", "royal-split", d03, "Royal Split"),
    ("04", "metallic-panel", d04, "Metallic Panel"),
    ("05", "blueprint", d05, "Blueprint"),
]
FLATTEN = {"01": NAVY, "02": PAPER, "03": NAVY, "04": (255, 255, 255), "05": (6, 20, 33)}


def finalize(p, key):
    hi = p.img
    lo = hi.resize((CW, CH), Image.LANCZOS)
    flat = Image.new("RGB", (CW, CH), FLATTEN[key])
    flat.paste(lo, (0, 0), lo)
    return lo, hi, flat


def build_preview(lo_f, lo_b, title, path):
    gap, pad, cap = 46, 46, 56
    W = pad * 2 + CW * 2 + gap
    H = pad * 2 + CH + cap
    sheet = Image.new("RGB", (W, H), (231, 235, 237))
    d = ImageDraw.Draw(sheet)
    ft, fs = bahn(32, 700), ui(23, "segoe")
    d.text((pad, 32), title, font=ft, fill=(16, 37, 54), anchor="lm")
    d.text((pad + d.textlength(title, font=ft) + 20, 34),
           "controls D. automation  /  business card prototype",
           font=fs, fill=(116, 132, 144), anchor="lm")
    y = pad + 18
    for i, (im, cap_txt) in enumerate([(lo_f, "FRONT"), (lo_b, "BACK")]):
        x = pad + i * (CW + gap)
        d.rectangle([x - 3, y - 3, x + CW + 2, y + CH + 2], outline=(190, 200, 207), width=1)
        sheet.paste(im, (x, y), im)
        d.text((x, y + CH + 28), cap_txt, font=ui(22, "segoesb"), fill=(120, 136, 148))
    sheet.save(path)
    return sheet


def main():
    A = prepare_assets()
    sheets = []
    for key, slug, fn, title in DESIGNS:
        front, back = fn(A)
        lo_f, hi_f, flat_f = finalize(front, key)
        lo_b, hi_b, flat_b = finalize(back, key)
        base = "{}-{}".format(key, slug)
        flat_f.save(os.path.join(PRINT, base + "-front.png"), dpi=(DPI, DPI))
        flat_b.save(os.path.join(PRINT, base + "-back.png"), dpi=(DPI, DPI))
        flat_f.save(os.path.join(PRINT, base + ".pdf"), "PDF", resolution=DPI,
                    save_all=True, append_images=[flat_b])
        for im_hi, side in ((hi_f, "front"), (hi_b, "back")):
            rgb = Image.new("RGB", (DW, DH), FLATTEN[key])
            rgb.paste(im_hi, (0, 0), im_hi)
            rgb.save(os.path.join(PRINT, "{}-{}@600dpi.png".format(base, side)), dpi=(600, 600))
        sheets.append(build_preview(lo_f, lo_b, "{}   {}".format(key, title),
                                    os.path.join(PREV, base + ".png")))
        print("built {} ({})".format(base, title))

    pad, gap = 40, 34
    sw = max(s.width for s in sheets)
    total = pad * 2 + sum(s.height for s in sheets) + gap * (len(sheets) - 1)
    board = Image.new("RGB", (sw + pad * 2, total), (219, 224, 227))
    y = pad
    for s in sheets:
        board.paste(s, (pad + (sw - s.width) // 2, y))
        y += s.height + gap
    board.save(os.path.join(OUT, "00-all-concepts.png"))
    print("built 00-all-concepts.png {}".format(board.size))


if __name__ == "__main__":
    main()
