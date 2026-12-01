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
  <rect x="1" y="1" width="433" height="173" rx="12" fill="#111114" stroke="#27272a" stroke-width="1.2" />
  <text x="24" y="34" fill="#fafafa" font-family="system-ui, -apple-system, sans-serif" font-size="15" font-weight="700">GitHub Overview</text>
  <circle cx="406" cy="29" r="4" fill="#f59e0b">
    <animate attributeName="opacity" values="1;0.3;1" dur="2.2s" repeatCount="indefinite" />
  </circle>

  <g font-family="system-ui, -apple-system, sans-serif" font-size="13.5">
    <text x="24" y="68" fill="#a1a1aa">Public Repositories</text>
    <text x="410" y="68" text-anchor="end" fill="#fafafa" font-weight="700">{public_repos}</text>

    <text x="24" y="96" fill="#a1a1aa">Total Stars Earned</text>
    <text x="410" y="96" text-anchor="end" fill="#fbbf24" font-weight="700">{total_stars}</text>

    <text x="24" y="124" fill="#a1a1aa">Total Forks</text>
    <text x="410" y="124" text-anchor="end" fill="#f59e0b" font-weight="700">{total_forks}</text>

    <text x="24" y="152" fill="#a1a1aa">Followers</text>
    <text x="410" y="152" text-anchor="end" fill="#e4e4e7" font-weight="700">{followers}</text>
  </g>
</svg>
"""


def render_langs_svg(top_langs: list[tuple[str, int]]) -> str:
    colors = ["#f59e0b", "#fbbf24", "#e4e4e7", "#a1a1aa", "#71717a", "#52525b"]
    total = sum(count for _, count in top_langs) or 1
    bars = []
    legend = []
    x_offset = 24
    bar_width = 387
    for idx, (lang, count) in enumerate(top_langs):
        pct = (count / total) * 100
        seg_w = max(8, (count / total) * bar_width)
        color = colors[idx % len(colors)]
        bars.append(f'<rect x="{x_offset:.1f}" y="54" width="{seg_w:.1f}" height="8" rx="3" fill="{color}" />')
        x_offset += seg_w

        col = idx % 2
        row = idx // 2
        lx = 24 + col * 200
        ly = 92 + row * 28
        legend.append(
            f'<circle cx="{lx + 4}" cy="{ly - 4}" r="4" fill="{color}" />'
            f'<text x="{lx + 15}" y="{ly}" fill="#e4e4e7" font-family="system-ui, -apple-system, sans-serif" font-size="12.5">{lang} <tspan fill="#71717a">({pct:.1f}%)</tspan></text>'
        )

    return f"""<svg width="435" height="175" viewBox="0 0 435 175" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect x="1" y="1" width="433" height="173" rx="12" fill="#111114" stroke="#27272a" stroke-width="1.2" />
  <text x="24" y="34" fill="#fafafa" font-family="system-ui, -apple-system, sans-serif" font-size="15" font-weight="700">Most Used Languages</text>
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
