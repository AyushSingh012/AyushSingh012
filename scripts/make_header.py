"""Write assets/terminal.svg: a terminal window that types a few lines, then loops.

Pure SVG with SMIL animations (no JavaScript, no web fonts), so GitHub shows it animated
in the profile README. Run: python3 scripts/make_header.py
"""

from __future__ import annotations

from html import escape
from pathlib import Path

W, H = 860, 215
FONT = 17
CHAR = FONT * 0.602  # width of one monospace character (Menlo / DejaVu / Consolas ≈ 0.6em)
LINE = 30
X0, Y0 = 34, 92
CYCLE = 16.0  # seconds for the whole loop
TYPE_SPEED = 0.045  # seconds per character

# (prompt, text typed after it, colour of the typed text)
LINES = [
    ("~ $ ", "whoami", "#e6edf3"),
    ("", "Ayush Kumar Singh · Full Stack Developer · Bengaluru, India", "#7ee787"),
    ("~ $ ", "cat now.txt", "#e6edf3"),
    ("", "Shipping products people use, and building cool things with AI", "#79c0ff"),
]


def _reveal(n_chars: int, start: float, x: float, idx: int) -> tuple[str, float]:
    """A clip rectangle that grows one character at a time from ``start``; it stays
    open until the loop restarts."""
    end = start + n_chars * TYPE_SPEED
    times, widths = [0.0], [0.0]
    for i in range(n_chars + 1):
        t = start + i * TYPE_SPEED
        times.append(t)
        widths.append(i * CHAR + (CHAR if i else 0))
    times += [CYCLE - 0.6, CYCLE - 0.3, CYCLE]
    widths += [widths[-1], 0.0, 0.0]
    key = ";".join(f"{t / CYCLE:.4f}" for t in times)
    vals = ";".join(f"{w:.1f}" for w in widths)
    clip = f"""
    <clipPath id="c{idx}">
      <rect x="{x:.1f}" y="{Y0 + idx * LINE - FONT}" height="{FONT + 8}" width="0">
        <animate attributeName="width" dur="{CYCLE}s" repeatCount="indefinite"
                 calcMode="discrete" keyTimes="{key}" values="{vals}"/>
      </rect>
    </clipPath>"""
    return clip, end


def build() -> str:
    clips, texts = [], []
    t = 0.8
    last_end, last_x, last_y = 0.0, 0.0, 0
    for i, (prompt, text, colour) in enumerate(LINES):
        y = Y0 + i * LINE
        x = X0 + len(prompt) * CHAR
        if prompt:
            texts.append(
                f'<text x="{X0}" y="{y}" fill="#3fb950" class="p">{escape(prompt)}</text>'
            )
        clip, end = _reveal(len(text), t, x, i)
        clips.append(clip)
        texts.append(
            f'<text x="{x:.1f}" y="{y}" fill="{colour}" clip-path="url(#c{i})">{escape(text)}</text>'
        )
        last_end, last_x, last_y = end, x + len(text) * CHAR + 4, y
        t = end + (0.5 if prompt else 0.9)
    shown = last_end / CYCLE
    cursor = f"""
  <rect x="{last_x:.1f}" y="{last_y - FONT + 3}" width="{CHAR:.1f}" height="{FONT + 2}" fill="#7ee787">
    <animate attributeName="opacity" dur="{CYCLE}s" repeatCount="indefinite" calcMode="discrete"
             keyTimes="0;{shown:.4f};{(CYCLE - 0.6) / CYCLE:.4f}" values="0;1;0"/>
    <animate attributeName="fill-opacity" dur="1s" repeatCount="indefinite"
             values="1;1;0;0" keyTimes="0;0.5;0.5;1" calcMode="discrete"/>
  </rect>"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Ayush Kumar Singh, Full Stack Developer">
  <title>Ayush Kumar Singh · Full Stack Developer</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0d1117"/>
      <stop offset="1" stop-color="#111a24"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.15" cy="0.2" r="0.6">
      <stop offset="0" stop-color="#2ea043" stop-opacity="0.18"/>
      <stop offset="1" stop-color="#2ea043" stop-opacity="0"/>
      <animate attributeName="cx" values="0.15;0.85;0.15" dur="18s" repeatCount="indefinite"/>
    </radialGradient>{"".join(clips)}
  </defs>
  <style>
    text {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "DejaVu Sans Mono", monospace; font-size: {FONT}px; white-space: pre; }}
    .p {{ font-weight: 600; }}
  </style>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="url(#bg)" stroke="#30363d"/>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="url(#glow)"/>
  <rect x="1" y="1" width="{W - 2}" height="38" rx="14" fill="#161b22"/>
  <rect x="1" y="26" width="{W - 2}" height="13" fill="#161b22"/>
  <line x1="1" y1="39" x2="{W - 1}" y2="39" stroke="#30363d"/>
  <circle cx="26" cy="20" r="6.5" fill="#ff5f57"/>
  <circle cx="48" cy="20" r="6.5" fill="#febc2e"/>
  <circle cx="70" cy="20" r="6.5" fill="#28c840"/>
  <text x="{W / 2}" y="25" fill="#8b949e" text-anchor="middle" style="font-size:13px">ayush@github: ~</text>
  {chr(10).join("  " + t for t in texts)}{cursor}
</svg>
"""


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "terminal.svg"
    out.write_text(build(), encoding="utf-8")
    print("wrote", out)
