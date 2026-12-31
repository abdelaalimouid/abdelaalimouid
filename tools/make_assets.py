"""Draws the pictures of the profile page: the exercise book at the top, and one small drawing per project.

Usage: uvx --with fonttools python tools/make_assets.py      (macOS: the letters are Charter, turned into shapes)
Everything is wrong in the same way: it looks fine, and the red pen says it isn't.
"""
import os

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTCollection

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
FONT = next(f for f in TTCollection("/System/Library/Fonts/Supplemental/Charter.ttc").fonts
            if f["name"].getDebugName(4) in ("Charter Roman", "Charter"))
GLYPHS, CMAP, EM = FONT.getGlyphSet(), FONT.getBestCmap(), FONT["head"].unitsPerEm
MODES = {
    "light": dict(paper="#fbfcff", line="#c9d2ee", thin="#e8ecf8", margin="#f2a7b3", ink="#22307a", pen="#d1322b", edge="#d5dcf0"),
    "dark": dict(paper="#141a28", line="#2f3d63", thin="#1e273d", margin="#8a4150", ink="#dbe2f8", pen="#ff7b72", edge="#27324f"),
}
STILL = "@media (prefers-reduced-motion:reduce){.pen{animation:none}}"


def text(s, x, y, size, right=False):
    """Letters as shapes, so that they look the same on every computer."""
    k = size / EM
    w = sum(GLYPHS[CMAP[ord(c)]].width for c in s) * k
    x = x - w if right else x
    out = []
    for c in s:
        g = GLYPHS[CMAP[ord(c)]]
        p = SVGPathPen(GLYPHS, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        g.draw(TransformPen(p, (k, 0, 0, -k, x, y)))
        out.append(p.getCommands())
        x += g.width * k
    return " ".join(out)


def book(w, h, margin, sums, words, name, c):
    """A page of a French-ruled exercise book, the kind used in Moroccan schools, with one sum corrected in red."""
    thin = "".join(f"M0 {y}H{w}" for y in range(10, h, 10) if y % 40)
    major = "".join(f"M0 {y}H{w}" for y in range(40, h, 40)) + "".join(f"M{x} 0V{h}" for x in range(margin % 40, w, 40))
    x, y = sums
    ink = " ".join([text(name[0], *name[1:]), *(text(*t) for t in words),
                    text("128", x, y, 34, True), text("64", x, y + 40, 34, True), text("+", x - 82, y + 40, 34),
                    text("182", x, y + 80, 34, True)])
    cx, cy = x - 27, y + 69
    ring = (f"M{cx + 22} {cy - 22}C{cx - 4} {cy - 31} {cx - 42} {cy - 22} {cx - 43} {cy + 1}"
            f"C{cx - 44} {cy + 23} {cx - 8} {cy + 27} {cx + 16} {cy + 22}C{cx + 42} {cy + 17} {cx + 49} {cy - 6} {cx + 30} {cy - 19}"
            f"C{cx + 22} {cy - 25} {cx + 8} {cy - 27} {cx - 6} {cy - 26}")
    a, b = x + 40, y + 80
    fix = [f"M{a} {b - 18}L{a + 9} {b - 26}L{a + 6} {b + 1}",
           f"M{a + 32} {b - 20}C{a + 27} {b - 29} {a + 16} {b - 24} {a + 17} {b - 16}C{a + 18} {b - 9} {a + 29} {b - 11} {a + 32} {b - 20}C{a + 32} {b - 11} {a + 29} {b - 4} {a + 25} {b + 2}",
           f"M{a + 41} {b - 20}C{a + 45} {b - 29} {a + 57} {b - 26} {a + 54} {b - 17}C{a + 52} {b - 10} {a + 44} {b - 5} {a + 40} {b}C{a + 46} {b - 4} {a + 52} {b + 3} {a + 60} {b - 2}"]
    pens = "".join(f'<path class="pen" pathLength="1" style="animation-delay:{d}s;animation-duration:{t}s" d="{p}"/>'
                   for p, d, t in zip([ring] + fix, (1.0, 1.9, 2.15, 2.5), (.8, .2, .3, .3)))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f"<style>.pen{{stroke-dasharray:1;animation:d .5s ease-out backwards}}@keyframes d{{0%{{stroke-dashoffset:1;opacity:0}}5%{{opacity:1}}100%{{stroke-dashoffset:0}}}}{STILL}</style>"
            f'<clipPath id="r"><rect width="{w}" height="{h}" rx="6"/></clipPath><g clip-path="url(#r)">'
            f'<rect width="{w}" height="{h}" fill="{c["paper"]}"/><path d="{thin}" stroke="{c["thin"]}" fill="none"/>'
            f'<path d="{major}" stroke="{c["line"]}" fill="none"/><path d="M{margin} 0V{h}" stroke="{c["margin"]}" stroke-width="1.5"/></g>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="5.5" fill="none" stroke="{c["edge"]}"/>'
            f'<path d="{ink}" fill="{c["ink"]}"/><path d="M{x - 86} {y + 49}H{x + 6}" stroke="{c["ink"]}" stroke-width="1.6"/>'
            f'<g fill="none" stroke="{c["pen"]}" stroke-width="2.600" stroke-linecap="round" stroke-linejoin="round">{pens}</g></svg>')


DRAWINGS = {
    # height lines of a hill, two of which cross: on a real map they never do
    "tellgis": ("M10 62C14 30 44 12 74 16s52 18 48 40-34 30-62 28S8 82 10 62z M26 60C30 40 50 29 70 28c13-1 20-16 32-17 13-1 14 13 9 22-4 8-1 14-4 23-5 15-24 20-45 19s-38-3-36-15z M44 58c3-11 15-17 30-16s21 7 19 14-14 10-27 9-23-1-22-7z",
                "M88 9c10-8 32-8 36 5s-7 23-20 23-28-17-16-28z"),
    # a sensor that drifts before the machine stops
    "apu-guard": ("M6 78H126 M6 66l6-8 6 8 6-9 6 9 6-8 6 8 6-9 6 9 6-8 6 8 6-10 6 6 6-14 6 4 6-20 5-12 5 40 5 7 6-8 6 8",
                  "M88 14c12-7 28-2 29 14s-11 28-24 25-18-31-5-39z"),
    # a paper form, with the figure that must be proved
    "realdoor": ("M34 8H84L100 24V82H34z M84 8V24H100 M44 34H88 M44 45H78 M44 56H64 M76 56H90 M44 67H88",
                 "M74 49c7-4 20-3 21 5s-8 11-17 9-12-10-4-14z"),
    # two exercises: the first one learnt, the second one still to prove
    "transfer": ("M12 22H56V70H12z M76 22H120V70H76z M22 47l8 9 16-20 M20 82H48 M84 82H112",
                 "M90 40c0-9 17-10 17 0 0 7-9 7-9 14M98 62v.5"),
}


def drawing(name, c):
    ink, pen = DRAWINGS[name]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -4 144 144" width="116" height="116"><g fill="none" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{ink}" stroke="{c["ink"]}" stroke-width="1.700"/><path d="{pen}" stroke="{c["pen"]}" stroke-width="2.600"/></g></svg>')


for mode, c in MODES.items():
    pages = {f"top-{mode}": book(846, 220, 80, (696, 80), [("I build AI tools,", 100, 120, 31), ("then I check their answers.", 100, 160, 31)], ("Abdelaali Mouid", 100, 40, 19), c),
             f"top-small-{mode}": book(420, 360, 40, (246, 240), [("I build AI tools,", 60, 120, 28), ("then I check their answers.", 60, 160, 28)], ("Abdelaali Mouid", 60, 40, 19), c)}
    pages.update({f"{n}-{mode}": drawing(n, c) for n in DRAWINGS})
    for name, svg in pages.items():
        with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
            f.write(svg.replace("2.600", "2.6").replace("1.700", "1.7") + "\n")
