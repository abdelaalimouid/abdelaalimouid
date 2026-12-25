"""Draw the four project cards as SVG, light and dark: python3 tools/make_assets.py  ->  assets/card-*.svg

Each card has a small drawing of what the project does. Plain SVG, no external fonts.
"""
import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
THEMES = {"light": {"fg": "#1f2328", "muted": "#59636e", "line": "#d1d9e0", "tint": "#f3f6f6", "a": "#008a7a", "b": "#b4552f"},
          "dark": {"fg": "#f0f6fc", "muted": "#9198a1", "line": "#3d444d", "tint": "#151b23", "a": "#2fb8a4", "b": "#e0855c"}}


def trustloop(c):
    """A ticket, the steps that lead from it, and the decision, all linked."""
    way = "M30 34H62V76H94V48H118"
    return (f'<path d="{way}" fill="none" stroke="{c["muted"]}" stroke-width="2"/>'
            f'<rect x="16" y="24" width="28" height="20" rx="3" fill="{c["tint"]}" stroke="{c["muted"]}" stroke-width="2"/>'
            f'<path d="M22 31h16M22 37h10" stroke="{c["muted"]}" stroke-width="2"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="{c["tint"]}" stroke="{c["a"]}" stroke-width="2.5"/>' for x, y in ((62, 56), (78, 76), (94, 60)))
            + f'<circle cx="122" cy="48" r="11" fill="{c["a"]}"/><path d="M117 48l4 4 7-8" fill="none" stroke="{c["tint"]}" stroke-width="2.5"/>')


def gantry(c):
    """A gantry crane and its digital twin."""
    crane = "M0 60V14H64V60M-8 14H72M22 14V34M16 34h12v12H16z"
    return (f'<path transform="translate(52 30)" d="{crane}" fill="none" stroke="{c["a"]}" stroke-width="2" stroke-dasharray="4 4"/>'
            f'<path transform="translate(32 16)" d="{crane}" fill="none" stroke="{c["fg"]}" stroke-width="2.5"/>')


def apu_guard(c):
    """Air pressure cycles, and the moment one goes wrong."""
    good = "M10 66L24 32L34 66L48 32L58 66L72 32"
    return (f'<path d="{good}" fill="none" stroke="{c["a"]}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<path d="M72 32L80 60L92 52L104 74L132 80" fill="none" stroke="{c["b"]}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<circle cx="80" cy="60" r="10" fill="none" stroke="{c["b"]}" stroke-width="2"/>')


def pramaana(c):
    """Estimates with their confidence intervals."""
    rows = ((22, 40, 74, 58), (42, 62, 118, 92), (62, 52, 96, 72), (82, 74, 126, 104))
    return (f'<path d="M50 10V94" stroke="{c["muted"]}" stroke-width="1.5" stroke-dasharray="5 4"/>'
            + "".join(f'<path d="M{a} {y}H{b}" stroke="{c["a"]}" stroke-width="2.5"/><circle cx="{m}" cy="{y}" r="5" fill="{c["a"]}"/>' for y, a, b, m in rows))


CARDS = [
    ("trustloop", "TrustLoop", ["Support intelligence with a", "traceable path from ticket", "to decision."],
     "3rd of about 300, Hack-Nation", trustloop),
    ("gantry", "Gantry", ["A digital twin that predicts", "industrial failures with", "an agent swarm."],
     "Elastic Agent Builder Hackathon", gantry),
    ("apu-guard", "APU-Guard", ["Streaming failure detection", "for a metro air compressor,", "as a full MLOps system."],
     "Kafka, Spark, MLflow, Kubernetes", apu_guard),
    ("pramaana", "PRAMAANA", ["Healthcare reasoning where", "every answer has a confidence", "interval and a citation."],
     "Hack-Nation, Databricks track", pramaana),
]


def card(c, side, name, lines, foot, drawing):
    # two cards make one 846-pixel row: the gap between them is inside the pictures
    write = lambda y, s, size, fill, more="": (f'<text x="172" y="{y}" font-family="{FONT}" font-size="{size}" '   # noqa: E731
                                               f'fill="{fill}" {more}>{s}</text>')
    body = "\n  ".join(write(66 + i * 22, s, 16, c["muted"]) for i, s in enumerate(lines))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="423" height="178" viewBox="{-6 * side} 0 423 178" role="img" aria-label="{name}: {' '.join(lines)}">
  <path d="M10 .5H148V163.500H10A9.500 9.500 0 0 1 .5 154V10A9.500 9.500 0 0 1 10 .5Z" fill="{c['tint']}"/>
  <rect x=".5" y=".5" width="416" height="163" rx="9.500" fill="none" stroke="{c['line']}"/>
  <g transform="translate(4 30)">{drawing(c)}</g>
  {write(38, name, 20, c['fg'], 'font-weight="600"')}
  {body}
  {write(144, foot, 13, c['fg'])}
</svg>
"""


if __name__ == "__main__":
    for theme, c in THEMES.items():
        for i, (slug, *rest) in enumerate(CARDS):
            with open(os.path.join(OUT, f"card-{slug}-{theme}.svg"), "w") as f:
                f.write(card(c, i % 2, *rest))
