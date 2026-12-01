import json
import os
import urllib.request
from collections import Counter

USERNAME = os.environ.get("GITHUB_USERNAME", "jojin1709")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")


def gh_get(url: str):
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "profile-stats-generator")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_all_repos():
    repos = []
    page = 1
    while True:
        data = gh_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&page={page}&type=owner")
        if not data:
            break
        repos.extend(data)
        if len(data) < 100:
            break
        page += 1
    return repos


def render_stats_svg(public_repos: int, total_stars: int, total_forks: int, followers: int) -> str:
    return f"""<svg width="435" height="175" viewBox="0 0 435 175" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="sBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#6366f1" stop-opacity="0.55" />
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.45" />
    </linearGradient>
  </defs>
  <rect x="1.5" y="1.5" width="432" height="172" rx="14" fill="#0d111a" stroke="url(#sBorder)" stroke-width="1.4" />
  <text x="24" y="34" fill="#a5b4fc" font-family="system-ui, -apple-system, sans-serif" font-size="15.5" font-weight="700">GitHub Overview</text>
  <circle cx="405" cy="29" r="4" fill="#38bdf8">
    <animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite" />
  </circle>

  <g font-family="system-ui, -apple-system, sans-serif" font-size="13.5">
    <text x="24" y="68" fill="#94a3b8">Public Repositories</text>
    <text x="410" y="68" text-anchor="end" fill="#f8fafc" font-weight="700">{public_repos}</text>

    <text x="24" y="96" fill="#94a3b8">Total Stars Earned</text>
    <text x="410" y="96" text-anchor="end" fill="#fbbf24" font-weight="700">{total_stars}</text>

    <text x="24" y="124" fill="#94a3b8">Total Forks</text>
    <text x="410" y="124" text-anchor="end" fill="#38bdf8" font-weight="700">{total_forks}</text>

    <text x="24" y="152" fill="#94a3b8">Followers</text>
    <text x="410" y="152" text-anchor="end" fill="#c4b5fd" font-weight="700">{followers}</text>
  </g>
</svg>
"""


def render_langs_svg(top_langs: list[tuple[str, int]]) -> str:
    colors = ["#6366f1", "#38bdf8", "#8b5cf6", "#ec4899", "#f59e0b"]
    total = sum(count for _, count in top_langs) or 1
    bars = []
    legend = []
    x_offset = 24
    bar_width = 387
    for idx, (lang, count) in enumerate(top_langs):
        pct = (count / total) * 100
        seg_w = max(8, (count / total) * bar_width)
        color = colors[idx % len(colors)]
        bars.append(f'<rect x="{x_offset:.1f}" y="54" width="{seg_w:.1f}" height="10" rx="3" fill="{color}" />')
        x_offset += seg_w

        col = idx % 2
        row = idx // 2
        lx = 24 + col * 200
        ly = 92 + row * 28
        legend.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.5" fill="{color}" />'
            f'<text x="{lx + 16}" y="{ly}" fill="#e2e8f0" font-family="system-ui, -apple-system, sans-serif" font-size="12.5">{lang} <tspan fill="#94a3b8">({pct:.1f}%)</tspan></text>'
        )

    return f"""<svg width="435" height="175" viewBox="0 0 435 175" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="lBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#8b5cf6" stop-opacity="0.55" />
      <stop offset="100%" stop-color="#6366f1" stop-opacity="0.45" />
    </linearGradient>
  </defs>
  <rect x="1.5" y="1.5" width="432" height="172" rx="14" fill="#0d111a" stroke="url(#lBorder)" stroke-width="1.4" />
  <text x="24" y="34" fill="#c4b5fd" font-family="system-ui, -apple-system, sans-serif" font-size="15.5" font-weight="700">Most Used Languages</text>
  {''.join(bars)}
  {''.join(legend)}
</svg>
"""


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    user = gh_get(f"https://api.github.com/users/{USERNAME}")
    repos = fetch_all_repos()

    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    total_forks = sum(r.get("forks_count", 0) for r in repos)
    lang_counts = Counter(r.get("language") for r in repos if r.get("language"))
    top_langs = lang_counts.most_common(6)

    with open(os.path.join(OUT_DIR, "github-stats.svg"), "w", encoding="utf-8") as f:
        f.write(render_stats_svg(user.get("public_repos", 0), total_stars, total_forks, user.get("followers", 0)))

    with open(os.path.join(OUT_DIR, "top-langs.svg"), "w", encoding="utf-8") as f:
        f.write(render_langs_svg(top_langs))


if __name__ == "__main__":
    main()
