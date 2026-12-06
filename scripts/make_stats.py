"""Write a stats card (SVG) from the GitHub API: repos, stars, contributions, languages.

Runs daily in GitHub Actions with the workflow's token; no third-party service.
Usage: GITHUB_TOKEN=... python3 scripts/make_stats.py <user> <out.svg>
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from collections import Counter
from html import escape

API = "https://api.github.com"

# GitHub's own language colours (linguist) for the usual suspects.
COLOURS = {
    "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Python": "#3572A5", "Java": "#b07219",
    "HTML": "#e34c26", "CSS": "#663399", "EJS": "#a91e50", "Jupyter Notebook": "#DA5B0B",
    "Shell": "#89e051", "Go": "#00ADD8", "SCSS": "#c6538c", "Dockerfile": "#384d54",
    "Makefile": "#427819", "C++": "#f34b7d", "C": "#555555",
}  # fmt: skip
SKIP_LANGS = {"Makefile", "Dockerfile", "Procfile", "Batchfile"}


def _get(url: str, token: str, body: dict[str, object] | None = None) -> object:
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode() if body is not None else None,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "profile-stats",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def collect(user: str, token: str) -> dict[str, object]:
    repos: list[dict[str, object]] = []
    page = 1
    while True:
        batch = _get(f"{API}/users/{user}/repos?per_page=100&page={page}&type=owner", token)
        assert isinstance(batch, list)
        repos += batch
        if len(batch) < 100:
            break
        page += 1
    own = [r for r in repos if not r.get("fork") and not r.get("archived")]
    langs: Counter[str] = Counter()
    for r in own:
        data = _get(str(r["languages_url"]), token)
        assert isinstance(data, dict)
        for name, size in data.items():
            if name not in SKIP_LANGS:
                langs[name] += int(size)
    query = {
        "query": "query($u:String!){user(login:$u){createdAt followers{totalCount} "
        "contributionsCollection{contributionCalendar{totalContributions}}}}",
        "variables": {"u": user},
    }
    gql = _get(f"{API}/graphql", token, query)
    assert isinstance(gql, dict)
    u = gql["data"]["user"]
    return {
        "repos": len(own),
        "stars": sum(int(r.get("stargazers_count") or 0) for r in own),
        "followers": u["followers"]["totalCount"],
        "contributions": u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "since": str(u["createdAt"])[:4],
        "language_count": len(langs),
        "languages": langs.most_common(6),
    }


def render(stats: dict[str, object]) -> str:
    w, h = 860, 210
    rows: list[tuple[str, object]] = [
        ("Contributions (last year)", stats["contributions"]),
        ("Public repositories", stats["repos"]),
    ]
    # Stars and followers only once there are some; until then, two facts that are true now.
    extras = [("Stars earned", stats["stars"]), ("Followers", stats["followers"])]
    rows += [(label, n) for label, n in extras if isinstance(n, int) and n > 0]
    rows += [("Languages used", stats["language_count"]), ("On GitHub since", stats["since"])]
    rows = rows[:4]
    left = []
    for i, (label, value) in enumerate(rows):
        y = 84 + i * 30
        delay = 0.15 * i
        left.append(
            f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" '
            f'dur="0.6s" fill="freeze"/>'
            f'<circle cx="38" cy="{y - 5}" r="3.5" fill="#3fb950"/>'
            f'<text x="52" y="{y}" class="l">{escape(label)}</text>'
            f'<text x="390" y="{y}" class="v" text-anchor="end">{value}</text></g>'
        )
    langs = stats["languages"]
    assert isinstance(langs, list)
    total = sum(size for _, size in langs) or 1
    right = []
    bar_w = 220
    for i, (name, size) in enumerate(langs):
        y = 78 + i * 21
        share = size / total
        colour = COLOURS.get(name, "#8b949e")
        delay = 0.3 + 0.12 * i
        right.append(
            f'<text x="460" y="{y + 4}" class="s">{escape(name)}</text>'
            f'<rect x="580" y="{y - 6}" width="{bar_w}" height="8" rx="4" fill="#21262d"/>'
            f'<rect x="580" y="{y - 6}" width="0" height="8" rx="4" fill="{colour}">'
            f'<animate attributeName="width" from="0" to="{max(share * bar_w, 3):.1f}" '
            f'begin="{delay:.2f}s" dur="1.2s" fill="freeze" calcMode="spline" '
            f'keySplines="0.2 0.8 0.2 1" keyTimes="0;1"/></rect>'
            f'<text x="{w - 30}" y="{y + 4}" class="s" text-anchor="end">{share:.0%}</text>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub stats">
  <title>GitHub stats</title>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; fill: #c9d1d9; }}
    .h {{ font-size: 15px; font-weight: 600; fill: #e6edf3; }}
    .l {{ font-size: 14px; fill: #8b949e; }}
    .v {{ font-size: 15px; font-weight: 600; fill: #7ee787; }}
    .s {{ font-size: 13px; fill: #c9d1d9; }}
  </style>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="#0d1117" stroke="#30363d"/>
  <text x="30" y="44" class="h">GitHub at a glance</text>
  <text x="460" y="44" class="h">Most used languages</text>
  <line x1="430" y1="30" x2="430" y2="{h - 26}" stroke="#21262d"/>
  {"".join(left)}
  {"".join(right)}
</svg>
"""


def main() -> None:
    user, out = sys.argv[1], sys.argv[2]
    token = os.environ["GITHUB_TOKEN"]
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(render(collect(user, token)))
    print("wrote", out)


if __name__ == "__main__":
    main()
