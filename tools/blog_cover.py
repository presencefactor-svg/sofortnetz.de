#!/usr/bin/env python3
"""Blog cover pictures in the SofortNetz style (dark blue, circles, white and yellow headline, chips).

Usage:
    python3 tools/blog_cover.py <name>      build images/blog/<name>.jpg (1200×675) and <name>-640.jpg
    python3 tools/blog_cover.py --all       build every cover defined in COVERS

Needs: pip install cairocffi fonttools brotli pillow
The Figtree TTF is made from fonts/figtree-*.woff2 on the first run (kept in /tmp).
Add a new cover by adding an entry to COVERS with eyebrow, two headline lines, chips and an art function.
"""
import math, pathlib, sys

import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H = 1200, 675
NAVY = (9 / 255, 17 / 255, 36 / 255)
BLUE = (25 / 255, 54 / 255, 134 / 255)
WHITE = (255, 255, 255)
YELLOW = (243, 250, 80)
SKY = (98, 178, 245)
CHIP = (126, 196, 250)


def font_path():
    out = pathlib.Path("/tmp/figtree-sofortnetz.ttf")
    if not out.exists():
        from fontTools.ttLib import TTFont
        f = TTFont(ROOT / "fonts/figtree-latin.woff2")
        f.flavor = None
        f.save(out)
    ext = pathlib.Path("/tmp/figtree-sofortnetz-ext.ttf")
    if not ext.exists():
        from fontTools.ttLib import TTFont
        f = TTFont(ROOT / "fonts/figtree-latin-ext.woff2")
        f.flavor = None
        f.save(ext)
    return str(out)


def font(size, weight):
    f = ImageFont.truetype(font_path(), size)
    f.set_variation_by_axes([weight])
    return f


# ---------- background and shapes (cairo, antialiased) ----------

def background(ctx, cx, cy):
    g = cairo.RadialGradient(cx, cy, 30, cx, cy, 900)
    g.add_color_stop_rgb(0, *BLUE)
    g.add_color_stop_rgb(1, *NAVY)
    ctx.set_source(g)
    ctx.paint()
    ctx.set_line_width(1.4)
    for r in (150, 250, 370, 520, 700):
        ctx.set_source_rgba(0.55, 0.7, 1, 0.16)
        ctx.arc(cx, cy, r, 0, 2 * math.pi)
        ctx.stroke()


def rounded(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def dot(ctx, x, y, r, rgb):
    ctx.set_source_rgb(*[c / 255 for c in rgb])
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def dotted_curve(ctx, pts):
    ctx.set_source_rgb(*[c / 255 for c in YELLOW])
    ctx.set_line_width(4)
    ctx.set_dash([2, 11])
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(*pts[0])
    for i in range(1, len(pts), 3):
        ctx.curve_to(*pts[i], *pts[i + 1], *pts[i + 2])
    ctx.stroke()
    ctx.set_dash([])


# ---------- art per cover: returns (cairo drawer, pillow drawer) ----------

def art_europa():
    cx, cy = 975, 300

    def shapes(ctx):
        for i in range(33):
            a = -math.pi / 2 + 2 * math.pi * i / 33
            r = 190
            dot(ctx, cx + r * math.cos(a), cy + r * math.sin(a), 7 if i % 3 else 9, YELLOW if i % 11 == 0 else (120, 190, 250))
        ctx.set_source_rgba(1, 1, 1, 0.06)
        ctx.arc(cx, cy, 140, 0, 2 * math.pi)
        ctx.fill()

    def text(d):
        f = font(120, 850)
        d.text((cx, cy - 18), "33", font=f, fill=YELLOW, anchor="mm")
        d.text((cx, cy + 62), "Länder · eine eSIM", font=font(24, 600), fill=WHITE, anchor="mm")
    return (cx, cy), shapes, text


def art_schweiz():
    cx, cy = 980, 300
    de, ch = (860, 130), (1040, 360)

    def shapes(ctx):
        dotted_curve(ctx, [de, (900, 230), (1000, 250), ch])
        dot(ctx, *de, 12, WHITE)
        dot(ctx, *ch, 22, (59, 168, 245))
        dot(ctx, *ch, 9, WHITE)
        rounded(ctx, 930, 430, 230, 78, 16)
        ctx.set_source_rgba(1, 1, 1, 0.08)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.55, 0.78, 1, 0.6)
        ctx.set_line_width(2)
        ctx.stroke()

    def text(d):
        d.text((de[0] + 24, de[1]), "Deutschland", font=font(26, 700), fill=WHITE, anchor="lm")
        d.text((ch[0] - 36, ch[1]), "Schweiz", font=font(26, 700), fill=WHITE, anchor="rm")
        d.text((1045, 455), "kein EU-Roaming", font=font(22, 700), fill=YELLOW, anchor="mm")
        d.text((1045, 486), "eSIM ab 1,18 €", font=font(21, 500), fill=WHITE, anchor="mm")
    return (cx, cy), shapes, text


def art_check():
    cx, cy = 1010, 300
    x, y, w, h = 905, 70, 210, 430

    def shapes(ctx):
        rounded(ctx, x, y, w, h, 34)
        ctx.set_source_rgba(1, 1, 1, 0.05)
        ctx.fill_preserve()
        ctx.set_source_rgb(1, 1, 1)
        ctx.set_line_width(6)
        ctx.stroke()
        rounded(ctx, x + 70, y + 18, 70, 12, 6)
        ctx.fill()
        ctx.set_source_rgba(0.55, 0.78, 1, 0.5)
        ctx.set_line_width(2)
        ctx.move_to(x + 30, y + 235)
        ctx.line_to(x + w - 30, y + 235)
        ctx.stroke()
        dot(ctx, x + w / 2, y + 330, 30, (59, 168, 245))
        ctx.set_source_rgb(1, 1, 1)
        ctx.set_line_width(6)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x + w / 2 - 13, y + 331)
        ctx.line_to(x + w / 2 - 3, y + 342)
        ctx.line_to(x + w / 2 + 15, y + 318)
        ctx.stroke()

    def text(d):
        d.text((x + w / 2, y + 125), "*#06#", font=font(50, 850), fill=YELLOW, anchor="mm")
        d.text((x + w / 2, y + 178), "EID · 32 Stellen", font=font(21, 600), fill=(150, 200, 250), anchor="mm")
        d.text((x + w / 2, y + 392), "eSIM-fähig", font=font(22, 700), fill=WHITE, anchor="mm")
    return (cx, cy), shapes, text


COVERS = {
    "esim-europa": dict(eyebrow="EUROPA · 33 LÄNDER · EINE ESIM", lines=("eSIM Europa", "für 33 Länder"),
                        chips=("EU + Schweiz", "Großbritannien", "ab 1,32 €"), art=art_europa),
    "internet-schweiz": dict(eyebrow="ROAMING · KOSTEN · ESIM", lines=("Internet in", "der Schweiz"),
                             chips=("Telekom · Vodafone · o2", "Grenzgebiete", "eSIM"), art=art_schweiz),
    "esim-faehig-pruefen": dict(eyebrow="ESIM · GERÄTE-CHECK", lines=("Ist mein Handy", "eSIM-fähig?"),
                                chips=("*#06#", "iPhone", "Android", "Netzsperre"), art=art_check),
}


def build(name):
    spec = COVERS[name]
    (cx, cy), shapes, text = spec["art"]()
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    background(ctx, cx, cy)
    # logo tile
    rounded(ctx, 64, 54, 38, 38, 9)
    ctx.set_source_rgb(37 / 255, 99 / 255, 235 / 255)
    ctx.fill()
    ctx.set_source_rgb(*[c / 255 for c in YELLOW])
    ctx.set_line_width(3.6)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(76, 81); ctx.line_to(91, 66); ctx.stroke()
    ctx.move_to(80, 66); ctx.line_to(91, 66); ctx.line_to(91, 77); ctx.stroke()
    shapes(ctx)
    # chips outlines (sizes measured with the text font)
    f_chip = font(20, 600)
    x = 64
    boxes = []
    for c in spec["chips"]:
        tw = f_chip.getlength(c)
        boxes.append((x, c, tw))
        rounded(ctx, x, 552, tw + 40, 42, 21)
        ctx.set_source_rgb(*[v / 255 for v in CHIP])
        ctx.set_line_width(2)
        ctx.stroke()
        x += tw + 40 + 14
    tmp = pathlib.Path(f"/tmp/cover-{name}.png")
    surf.write_to_png(str(tmp))

    im = Image.open(tmp).convert("RGB")
    d = ImageDraw.Draw(im)
    d.text((114, 73), "sofortnetz", font=font(26, 800), fill=WHITE, anchor="lm")
    ey = font(22, 750)
    xx = 64
    for ch in spec["eyebrow"]:
        d.text((xx, 365), ch, font=ey, fill=SKY, anchor="lm")
        xx += ey.getlength(ch) + 2.6
    big = font(76, 820)
    d.text((62, 438), spec["lines"][0], font=big, fill=WHITE, anchor="ls")
    d.text((62, 525), spec["lines"][1], font=big, fill=YELLOW, anchor="ls")
    for bx, c, tw in boxes:
        d.text((bx + 20, 573), c, font=f_chip, fill=WHITE, anchor="lm")
    text(d)
    out = ROOT / "images/blog" / f"{name}.jpg"
    im.save(out, quality=86)
    im.resize((640, 360), Image.LANCZOS).save(ROOT / "images/blog" / f"{name}-640.jpg", quality=84)
    print("wrote", out)


if __name__ == "__main__":
    names = list(COVERS) if sys.argv[1:] == ["--all"] else sys.argv[1:]
    for n in names:
        build(n)
