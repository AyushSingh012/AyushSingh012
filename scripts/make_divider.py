"""Write assets/divider.svg: a thin gradient line with a glowing dot that travels along it.

Pure SVG with SMIL animations, used between sections of the profile README.
Run: python3 scripts/make_divider.py
"""

from __future__ import annotations

from pathlib import Path

W, H = 860, 24
X0, X1, Y = 40, W - 40, H / 2

SVG = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="presentation">
  <defs>
    <linearGradient id="line" x1="0" x2="1">
      <stop offset="0" stop-color="#79c0ff" stop-opacity="0"/>
      <stop offset="0.2" stop-color="#79c0ff" stop-opacity="0.7"/>
      <stop offset="0.5" stop-color="#7ee787" stop-opacity="0.7"/>
      <stop offset="0.8" stop-color="#e3b341" stop-opacity="0.7"/>
      <stop offset="1" stop-color="#e3b341" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="halo">
      <stop offset="0" stop-color="#7ee787" stop-opacity="0.55"/>
      <stop offset="1" stop-color="#7ee787" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <line x1="{X0}" y1="{Y}" x2="{X1}" y2="{Y}" stroke="url(#line)" stroke-width="1"/>
  <circle cx="{W / 2}" cy="{Y}" r="3.5" fill="#0d1117" stroke="#7ee787" stroke-opacity="0.6"/>
  <g>
    <animateTransform attributeName="transform" type="translate" values="{X0} {Y};{X1} {Y};{X0} {Y}"
                      dur="9s" repeatCount="indefinite" calcMode="spline"
                      keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>
    <circle r="10" fill="url(#halo)"/>
    <circle r="2.6" fill="#f0fff4"/>
  </g>
</svg>
"""

if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "divider.svg"
    out.write_text(SVG, encoding="utf-8")
    print("wrote", out)
