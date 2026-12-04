"""Draw the profile's header banner and project cards as SVG, in a light and a dark version.

Run from the repo root: python3 tools/make_assets.py  ->  assets/*.svg
The mosaic in the header is a small vegetation-index-style grid (a green valley across bare ground),
a nod to the Earth-observation work. Everything is plain SVG text and shapes, no external fonts.
"""
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
THEMES = {
    "light": {"fg": "#1f2328", "muted": "#59636e", "line": "#d1d9e0",
              "ramp": ["#e3d9c6", "#d4c7a6", "#b9c08a", "#8fb06c", "#5f9653", "#3b7a42", "#25603a"]},
    "dark": {"fg": "#f0f6fc", "muted": "#9198a1", "line": "#3d444d",
             "ramp": ["#3a352c", "#4d4634", "#58603f", "#5f7c47", "#5c9353", "#4fa35e", "#43b06a"]},
}
CARDS = [
    ("trustloop", "TrustLoop", ["Support intelligence with a traceable path", "from ticket to decision."],
     "3rd of about 300, Hack-Nation Global AI Hackathon"),
    ("gantry", "Gantry", ["A digital twin that predicts industrial", "failures with an agent swarm."],
     "Elastic Agent Builder Hackathon 2026"),
    ("apu-guard", "APU-Guard", ["Streaming failure detection for a metro", "air compressor, built as a full MLOps system."],
     "Kafka, Spark, MLflow, Kubernetes"),
    ("pramaana", "PRAMAANA", ["Healthcare reasoning where every recommendation", "carries a confidence interval and a citation."],
     "Hack-Nation, Databricks track"),
]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def mosaic(t, x0, y0, cols=14, rows=7, size=20, gap=4):
    rnd = random.Random(7)
    ramp = THEMES[t]["ramp"]
    cells = []
    for r in range(rows):
        for c in range(cols):
            # a green band running diagonally, like an oasis along a river, with some noise
            d = abs((c - 2.2) - 1.55 * (r - 0.5) * 0.9 - 3.2) / 3.0
            v = max(0.0, 1.0 - d) * 0.85 + rnd.random() * 0.3
            if (c, r) in {(11, 1), (12, 1), (11, 2), (12, 2)}:   # a new square farm, like the ones seen from orbit
                v = 1.0
            i = min(len(ramp) - 1, int(v * (len(ramp) - 1) + 0.5))
            cells.append(f'<rect x="{x0 + c * (size + gap)}" y="{y0 + r * (size + gap)}" width="{size}" '
                         f'height="{size}" rx="3" fill="{ramp[i]}"/>')
    return "\n  ".join(cells)


def header(t):
    th = THEMES[t]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="200" viewBox="0 0 1000 200" role="img"
  aria-label="Abdelaali Mouid. ML engineer. AI systems that show their evidence.">
  <text x="0" y="66" font-family="{FONT}" font-size="40" font-weight="600" fill="{th['fg']}">Abdelaali Mouid</text>
  <text x="0" y="106" font-family="{FONT}" font-size="18" fill="{th['muted']}">ML engineer at Groupe Managem · Master 2 Data &amp; AI, INPT Rabat</text>
  <text x="0" y="140" font-family="{FONT}" font-size="18" fill="{th['fg']}">AI systems that show their evidence: agents that check their own results.</text>
  {mosaic(t, 664, 16)}
  <line x1="0" y1="196" x2="1000" y2="196" stroke="{th['line']}" stroke-width="1"/>
</svg>
"""


def card(t, name, lines, foot):
    th = THEMES[t]
    body = "\n  ".join(f'<text x="24" y="{78 + i * 24}" font-family="{FONT}" font-size="15" fill="{th["muted"]}">{esc(l)}</text>'
                       for i, l in enumerate(lines))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="480" height="168" viewBox="0 0 480 168" role="img" aria-label="{esc(name)}: {esc(' '.join(lines))}">
  <rect x="0.5" y="0.5" width="479" height="167" rx="10" fill="none" stroke="{th['line']}"/>
  <text x="24" y="44" font-family="{FONT}" font-size="20" font-weight="600" fill="{th['fg']}">{esc(name)}</text>
  {body}
  <text x="24" y="146" font-family="{FONT}" font-size="13" fill="{th['muted']}">{esc(foot)}</text>
</svg>
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    for t in THEMES:
        open(os.path.join(OUT, f"header-{t}.svg"), "w").write(header(t))
        for slug, name, lines, foot in CARDS:
            open(os.path.join(OUT, f"card-{slug}-{t}.svg"), "w").write(card(t, name, lines, foot))
    print(sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
