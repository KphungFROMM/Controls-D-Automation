from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "concept-kit-horizon-d"
OUT = KIT / "Controls-D-Horizon-D-Concept-Presentation.pdf"

W, H = landscape(letter)
DEEP = HexColor("#102536")
OCEAN = HexColor("#236489")
CYAN = HexColor("#48A6C6")
FOAM = HexColor("#F5F3ED")
SLATE = HexColor("#66717A")
GOLD = HexColor("#C9A468")
INK = HexColor("#17212A")
WHITE = HexColor("#FFFFFF")


def register_fonts():
    candidates = [
        ("BrandSans", Path("C:/Windows/Fonts/arial.ttf")),
        ("BrandSansBold", Path("C:/Windows/Fonts/arialbd.ttf")),
    ]
    for name, path in candidates:
        if path.exists():
            pdfmetrics.registerFont(TTFont(name, str(path)))


def image(c, path, x, y, w, h, preserve=True):
    c.drawImage(ImageReader(str(path)), x, y, width=w, height=h,
                preserveAspectRatio=preserve, anchor="c", mask="auto")


def label(c, text, x, y, size=8, color=SLATE, tracking=1.2):
    c.setFillColor(color)
    c.setFont("BrandSansBold", size)
    c.drawString(x, y, text.upper())


def title(c, text, x, y, size=28, color=DEEP):
    c.setFillColor(color)
    c.setFont("BrandSansBold", size)
    c.drawString(x, y, text)


def body(c, text, x, y, width, size=11, leading=16, color=INK):
    words = text.split()
    lines, line = [], ""
    c.setFont("BrandSans", size)
    for word in words:
        trial = f"{line} {word}".strip()
        if c.stringWidth(trial, "BrandSans", size) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    c.setFillColor(color)
    for item in lines:
        c.drawString(x, y, item)
        y -= leading
    return y


def footer(c, page):
    c.setStrokeColor(HexColor("#D8D9D6"))
    c.line(42, 29, W - 42, 29)
    c.setFillColor(SLATE)
    c.setFont("BrandSans", 7)
    c.drawString(42, 17, "CONTROLS D. AUTOMATION  /  HORIZON D. CONCEPT")
    c.drawRightString(W - 42, 17, f"CUSTOMER REVIEW  /  {page:02d}")


def page_cover(c):
    c.setFillColor(DEEP)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    image(c, KIT / "logos/png/horizon-d-reversed-on-deep-sea-1600.png", 95, 220, 600, 245)
    c.setFillColor(GOLD)
    c.rect(95, 184, 68, 3, fill=1, stroke=0)
    c.setFillColor(FOAM)
    c.setFont("BrandSansBold", 11)
    c.drawString(95, 158, "CONCEPT 7 / HORIZON D.")
    c.setFont("BrandSans", 10)
    c.setFillColor(HexColor("#B9CAD4"))
    c.drawString(95, 139, "Professional automation with an adventure spirit")
    c.setFont("BrandSans", 7)
    c.drawRightString(W - 38, 20, "ORIGINAL CONCEPT / SEPTEMBER 2026")
    c.showPage()


def page_story(c):
    c.setFillColor(FOAM)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    label(c, "Concept story", 42, H - 48, color=OCEAN)
    title(c, "Follow the horizon.", 42, H - 86, 31)
    body(c,
         "Horizon D. translates the founder's love of anime adventure into an original, professional identity. "
         "The symbol feels optimistic and in motion, while remaining credible on industrial controls, software, proposals, uniforms, and facility signage.",
         42, H - 122, 335, size=11, leading=17)

    sections = [
        ("01", "Compass", "Adventure, direction, and the confidence to chart a better route."),
        ("02", "The D.", "The central inherited identity—bold, memorable, and intentionally punctuated."),
        ("03", "Horizon route", "Three flowing paths suggest water, signal movement, and reliable forward progress."),
    ]
    y = 280
    for num, head, copy in sections:
        c.setFillColor(GOLD)
        c.circle(57, y + 7, 13, fill=1, stroke=0)
        c.setFillColor(DEEP)
        c.setFont("BrandSansBold", 7)
        c.drawCentredString(57, y + 4, num)
        c.setFillColor(DEEP)
        c.setFont("BrandSansBold", 12)
        c.drawString(83, y + 3, head)
        body(c, copy, 83, y - 14, 275, size=9, leading=12, color=SLATE)
        y -= 65

    c.setFillColor(WHITE)
    c.roundRect(414, 50, 335, 445, 15, fill=1, stroke=0)
    image(c, KIT / "icons/png/horizon-d-mark-1024.png", 468, 203, 225, 225)
    c.setFillColor(DEEP)
    c.setFont("BrandSansBold", 16)
    c.drawCentredString(582, 151, "ADVENTURE, REFINED")
    c.setFillColor(SLATE)
    c.setFont("BrandSans", 9)
    c.drawCentredString(582, 132, "A subtle genre influence—not a franchise imitation.")
    footer(c, 2)
    c.showPage()


def page_system(c):
    c.setFillColor(WHITE)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    label(c, "Identity system", 42, H - 48, color=OCEAN)
    title(c, "One idea. Four practical forms.", 42, H - 86, 28)

    cards = [
        (42, 273, 455, 190, "PRIMARY HORIZONTAL", KIT / "logos/png/horizon-d-horizontal-1600.png", 405, 130),
        (514, 273, 235, 190, "STACKED", KIT / "logos/png/horizon-d-stacked-1400.png", 195, 135),
        (42, 64, 455, 190, "REVERSED", KIT / "logos/png/horizon-d-reversed-on-deep-sea-1600.png", 405, 135),
        (514, 64, 235, 190, "APP / AVATAR", KIT / "icons/png/horizon-d-app-icon-1024.png", 136, 136),
    ]
    for idx, (x, y, w, h, cap, p, iw, ih) in enumerate(cards):
        bg = DEEP if cap == "REVERSED" else FOAM
        c.setFillColor(bg)
        c.roundRect(x, y, w, h, 10, fill=1, stroke=0)
        label(c, cap, x + 16, y + h - 22, color=HexColor("#B9CAD4") if cap == "REVERSED" else SLATE)
        image(c, p, x + (w - iw) / 2, y + 24, iw, ih)
    footer(c, 3)
    c.showPage()


def page_color(c):
    c.setFillColor(FOAM)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    label(c, "Brand language", 42, H - 48, color=OCEAN)
    title(c, "Built for sea, steel, and screens.", 42, H - 86, 28)
    body(c,
         "A dark maritime foundation communicates trust and technical competence. Ocean blue and signal cyan add motion; warm compass gold provides a premium human accent.",
         42, H - 116, 540, size=10, leading=15)

    swatches = [
        ("DEEP SEA", "#102536", DEEP), ("OCEAN", "#236489", OCEAN),
        ("SIGNAL CYAN", "#48A6C6", CYAN), ("COMPASS GOLD", "#C9A468", GOLD),
        ("SLATE", "#66717A", SLATE), ("FOAM", "#F5F3ED", HexColor("#E8E6DF")),
    ]
    x = 42
    for name, code, color in swatches:
        c.setFillColor(color)
        c.roundRect(x, 278, 106, 92, 7, fill=1, stroke=0)
        c.setFillColor(DEEP)
        c.setFont("BrandSansBold", 8)
        c.drawString(x, 259, name)
        c.setFont("BrandSans", 8)
        c.setFillColor(SLATE)
        c.drawString(x, 246, code)
        x += 118

    c.setFillColor(WHITE)
    c.roundRect(42, 55, 707, 155, 10, fill=1, stroke=0)
    label(c, "Typography direction", 63, 184, color=OCEAN)
    c.setFillColor(DEEP)
    c.setFont("BrandSansBold", 25)
    c.drawString(63, 145, "CONTROLS D.")
    c.setFont("BrandSans", 11)
    c.setFillColor(SLATE)
    c.drawString(63, 120, "Wide technical capitals for authority and clarity")
    c.setStrokeColor(HexColor("#D8D9D6"))
    c.line(410, 78, 410, 185)
    c.setFillColor(DEEP)
    c.setFont("BrandSansBold", 12)
    c.drawString(438, 156, "Clear at every scale")
    body(c, "The outlined vector masters do not depend on a font installation and remain consistent across vendors and platforms.", 438, 133, 265, size=9, leading=13, color=SLATE)
    footer(c, 4)
    c.showPage()


def page_close(c):
    c.setFillColor(DEEP)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    image(c, KIT / "icons/png/horizon-d-mark-1024.png", 70, 175, 235, 235)
    c.setFillColor(FOAM)
    c.setFont("BrandSansBold", 28)
    c.drawString(352, 362, "Ready to chart the system.")
    c.setFillColor(HexColor("#B9CAD4"))
    body(c,
         "If this creative direction is approved, the same geometry can be extended into the complete production kit: web favicon, social avatar, Windows ICO, macOS ICNS, software splash assets, signage, embroidery, document templates, and usage guidelines.",
         352, 323, 354, size=11, leading=17, color=HexColor("#B9CAD4"))
    c.setFillColor(GOLD)
    c.rect(352, 220, 68, 3, fill=1, stroke=0)
    c.setFillColor(FOAM)
    c.setFont("BrandSansBold", 11)
    c.drawString(352, 190, "ORIGINAL ART DIRECTION")
    c.setFont("BrandSans", 9)
    c.setFillColor(HexColor("#B9CAD4"))
    c.drawString(352, 172, "Nautical anime-adventure energy, professionally translated.")
    c.drawString(352, 154, "No copied characters, skulls, hats, or franchise artwork.")
    c.setFont("BrandSans", 7)
    c.drawRightString(W - 38, 20, "CONTROLS D. AUTOMATION / HORIZON D.")
    c.showPage()


def main():
    register_fonts()
    c = canvas.Canvas(str(OUT), pagesize=(W, H), pageCompression=1)
    c.setTitle("Controls D. Automation - Horizon D. Concept")
    c.setAuthor("Controls D. Automation")
    page_cover(c)
    page_story(c)
    page_system(c)
    page_color(c)
    page_close(c)
    c.save()
    print(OUT)


if __name__ == "__main__":
    main()
