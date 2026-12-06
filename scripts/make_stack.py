"""Write assets/stack.svg: the tech stack as three animated orbits, with skill chips below.

Pure SVG with SMIL animations (no JavaScript, no web fonts), so GitHub shows it animated
in the profile README. Logos are path data from Simple Icons (CC0), kept in scripts/icons/.
Run: python3 scripts/make_stack.py
"""

from __future__ import annotations

import math
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS = Path(__file__).resolve().parent / "icons"

W = 860
CX, CY = 430, 350
TILT = -6  # degrees; every orbit shares it, so the rings never cross
MONO = 'ui-monospace, SFMono-Regular, Menlo, Consolas, "DejaVu Sans Mono", monospace'
SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif'
CHAR = 0.602  # monospace character width, in em

BLUE, GREEN, AMBER, WHITE = "#79c0ff", "#7ee787", "#e3b341", "#e6edf3"

# (name, colour, rx, ry, seconds per lap, clockwise, [(label, icon file, logo colour)])
ORBITS = [
    ("FULL STACK", GREEN, 170, 78, 34, True, [
        ("JavaScript", "javascript", "#F7DF1E"),
        ("TypeScript", "typescript", "#3178C6"),
        ("React", "react", "#61DAFB"),
        ("Next.js", "nextdotjs", WHITE),
        ("Node.js", "nodedotjs", "#5FA04E"),
        ("Express", "express", WHITE),
        ("Tailwind", "tailwindcss", "#06B6D4"),
        ("Vite", "vite", "#A06BFF"),
    ]),
    ("AI / ML", BLUE, 262, 144, 52, False, [
        ("Python", "python", "#3776AB"),
        ("TensorFlow", "tensorflow", "#FF6F00"),
        ("scikit-learn", "scikitlearn", "#F7931E"),
        ("OpenCV", "opencv", "#7C64F0"),
        ("Gemini", "googlegemini", "#A48FD6"),
        ("Streamlit", "streamlit", "#FF4B4B"),
    ]),
    ("DATA · CLOUD · TOOLS", AMBER, 350, 210, 76, True, [
        ("MongoDB", "mongodb", "#47A248"),
        ("PostgreSQL", "postgresql", "#6B8FE8"),
        ("AWS", "amazonwebservices", "#FF9900"),
        ("Docker", "docker", "#2496ED"),
        ("Git", "git", "#F05032"),
        ("GitHub Actions", "githubactions", "#2088FF"),
        ("Vercel", "vercel", WHITE),
    ]),
]

CHIP_ROWS = [
    ("LANGUAGES", WHITE, ["Python", "JavaScript", "TypeScript", "Java", "SQL", "HTML / CSS"]),
    ("FULL STACK", GREEN, ["React", "Next.js", "Node.js", "Express", "Tailwind", "Socket.io",
                    "REST APIs"]),
    ("AI / ML", BLUE, ["LLM apps", "Gemini API", "TensorFlow", "Keras", "scikit-learn",
                       "OpenCV"]),
    ("DATA · CLOUD · TOOLS", AMBER, ["MongoDB", "PostgreSQL", "AWS", "Vercel", "Docker",
                                     "GitHub Actions", "PyPI"]),
]


def _orbit_path(rx: float, ry: float, clockwise: bool) -> str:
    """A closed path around the tilted ellipse, starting at one end of its long axis."""
    t = math.radians(TILT)
    dx, dy = rx * math.cos(t), rx * math.sin(t)
    sweep = 1 if clockwise else 0
    a, b = (CX + dx, CY + dy), (CX - dx, CY - dy)
    arc = f"{rx} {ry} {TILT} 0 {sweep}"
    return (f"M{a[0]:.1f} {a[1]:.1f} A{arc} {b[0]:.1f} {b[1]:.1f} "
            f"A{arc} {a[0]:.1f} {a[1]:.1f}Z")


def _planet(label: str, icon: str, logo: str, ring: str, path: str, dur: float, phase: float) -> str:
    d = (ICONS / f"{icon}.path").read_text().strip()
    return f"""
  <g>
    <animateMotion path="{path}" dur="{dur}s" begin="-{phase:.2f}s" repeatCount="indefinite" calcMode="paced"/>
    <circle r="20" fill="#0d1117" stroke="{ring}" stroke-width="1.6"/>
    <path d="{d}" fill="{logo}" transform="translate(-9 -9) scale(0.75)"/>
    <text y="35" text-anchor="middle" class="lbl">{escape(label)}</text>
  </g>"""


def _chips(y0: float) -> tuple[str, float]:
    out, y = [], y0
    x_start, x_max, font, pad, gap = 230, W - 40, 12, 11, 8
    for name, colour, items in CHIP_ROWS:
        out.append(f'<text x="40" y="{y + 16}" fill="{colour}" class="row">{escape(name)}</text>')
        x = x_start
        for item in items:
            w = len(item) * font * CHAR + 2 * pad
            if x + w > x_max:
                x, y = x_start, y + 32
            out.append(
                f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="24" rx="12" '
                f'fill="{colour}" fill-opacity="0.08" stroke="{colour}" stroke-opacity="0.35"/>'
                f'<text x="{x + w / 2:.1f}" y="{y + 16}" text-anchor="middle" class="chip">{escape(item)}</text>'
            )
            x += w + gap
        y += 40
    return "\n  ".join(out), y


def build() -> str:
    rings, planets = [], []
    for _, colour, rx, ry, dur, cw, items in ORBITS:
        rings.append(
            f'<ellipse cx="{CX}" cy="{CY}" rx="{rx}" ry="{ry}" transform="rotate({TILT} {CX} {CY})" '
            f'fill="none" stroke="{colour}" stroke-opacity="0.35" stroke-dasharray="2 7"/>'
        )
        path = _orbit_path(rx, ry, cw)
        for i, (label, icon, logo) in enumerate(items):
            planets.append(_planet(label, icon, logo, colour, path, dur, dur * i / len(items)))

    legend = "\n  ".join(
        f'<circle cx="{W - 224}" cy="{44 + i * 20}" r="4" fill="{c}"/>'
        f'<text x="{W - 212}" y="{48 + i * 20}" fill="{c}" class="row">{escape(n)}</text>'
        for i, (n, c, *_r) in enumerate(ORBITS)
    )
    chips, bottom = _chips(CY + 262)
    H = int(bottom + 14)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Tech stack on three orbits: full stack, AI and ML, and data, cloud and tools">
  <title>Tech stack: Full Stack, AI / ML, Data · Cloud · Tools</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0d1117"/>
      <stop offset="1" stop-color="#101824"/>
    </linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{BLUE}" stop-opacity="0.8"/>
      <stop offset="0.5" stop-color="{GREEN}" stop-opacity="0.5"/>
      <stop offset="1" stop-color="{AMBER}" stop-opacity="0.8"/>
    </linearGradient>
    <linearGradient id="core" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{GREEN}"/>
      <stop offset="1" stop-color="{BLUE}"/>
    </linearGradient>
    <radialGradient id="glow" cx="{CX}" cy="{CY}" r="300" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#1f6feb" stop-opacity="0.22"/>
      <stop offset="1" stop-color="#1f6feb" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="11" cy="11" r="0.9" fill="#30363d"/>
    </pattern>
  </defs>
  <style>
    text {{ font-family: {MONO}; white-space: pre; }}
    .eyebrow {{ font-size: 13px; letter-spacing: 2px; fill: #8b949e; }}
    .title {{ font-family: {SANS}; font-size: 38px; font-weight: 800; letter-spacing: -0.5px; }}
    .row {{ font-size: 11.5px; font-weight: 700; letter-spacing: 1.5px; }}
    .lbl {{ font-size: 11px; fill: #8b949e; paint-order: stroke; stroke: #0d1117; stroke-width: 3px; }}
    .chip {{ font-size: 12px; fill: #c9d1d9; }}
    .core {{ font-family: {SANS}; font-size: 24px; font-weight: 800; }}
  </style>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#bg)"/>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#dots)" opacity="0.6"/>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#glow)"/>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="none" stroke="url(#edge)" stroke-width="1.5"/>

  <text x="40" y="50" class="eyebrow">~/stack $ ./orbit.sh</text>
  <text x="40" y="94" class="title"><tspan fill="{WHITE}">FROM IDEA TO </tspan><tspan fill="{GREEN}">SHIPPED.</tspan></text>
  {legend}

  {chr(10).join("  " + r for r in rings).strip()}

  <circle cx="{CX}" cy="{CY}" r="32" fill="none" stroke="{GREEN}" stroke-width="1.5">
    <animate attributeName="r" values="32;58" dur="3.2s" repeatCount="indefinite"/>
    <animate attributeName="stroke-opacity" values="0.6;0" dur="3.2s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{CX}" cy="{CY}" r="32" fill="#0d1117" stroke="url(#core)" stroke-width="2.5"/>
  <text x="{CX}" y="{CY + 8.5}" text-anchor="middle" fill="url(#core)" class="core">AS</text>
{"".join(planets)}

  {chips}
</svg>
"""


if __name__ == "__main__":
    out = ROOT / "assets" / "stack.svg"
    out.write_text(build(), encoding="utf-8")
    print("wrote", out)
