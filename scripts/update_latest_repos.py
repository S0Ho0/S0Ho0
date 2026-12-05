import json
import os
import re
import textwrap
import urllib.request
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "S0Ho0")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

def fetch_latest_repos(limit=3):
    url = f"https://api.github.com/users/{OWNER}/repos?sort=pushed&direction=desc&type=public&per_page=15"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "S0Ho0-Latest-Repos-Updater",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        repos = json.loads(resp.read().decode("utf-8"))
    filtered = [r for r in repos if r.get("name", "").lower() != OWNER.lower() and not r.get("archived")]
    return filtered[:limit]

def render_repo_svg(repo):
    full_name = escape(repo.get("full_name", ""))
    desc_raw = (repo.get("description") or "No description provided.").strip()
    lines = textwrap.wrap(desc_raw, width=64)[:2]
    if len(lines) == 2 and len(desc_raw) > 128:
        lines[1] = lines[1].rstrip(" .") + "..."
    line1 = escape(lines[0]) if lines else ""
    line2 = escape(lines[1]) if len(lines) > 1 else ""
    lang = escape(repo.get("language") or "Code")
    stars = repo.get("stargazers_count", 0)
    forks = repo.get("forks_count", 0)
    updated = escape((repo.get("pushed_at") or "")[:10])

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 144" width="100%">
  <defs>
    <linearGradient id="pBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0d1117"/>
      <stop offset="100%" stop-color="#161b22"/>
    </linearGradient>
    <linearGradient id="pAccent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#a855f7"/>
      <stop offset="100%" stop-color="#38bdf8"/>
    </linearGradient>
  </defs>
  <rect x="2" y="2" width="536" height="140" rx="12" fill="url(#pBg)" stroke="#30363d" stroke-width="1.3"/>
  <rect x="2" y="2" width="536" height="4" rx="2" fill="url(#pAccent)"/>
  <rect x="20" y="22" width="34" height="34" rx="8" fill="#1f1635" stroke="#a855f7" stroke-opacity="0.5"/>
  <g transform="translate(27, 29) scale(0.85)" fill="none" stroke="#a855f7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/>
  </g>
  <text x="66" y="37" fill="#c084fc" font-family="Segoe UI, -apple-system, sans-serif" font-size="15.5" font-weight="700">{full_name}</text>
  <text x="66" y="55" fill="#8b949e" font-family="Consolas, Monaco, monospace" font-size="11">LATEST REPOSITORY &#8226; UPDATED {updated}</text>
  <text x="20" y="84" fill="#e6edf3" font-family="Segoe UI, -apple-system, sans-serif" font-size="13">{line1}</text>
  <text x="20" y="103" fill="#e6edf3" font-family="Segoe UI, -apple-system, sans-serif" font-size="13">{line2}</text>
  <rect x="20" y="115" width="96" height="19" rx="5" fill="#1f1635" stroke="#a855f7" stroke-opacity="0.4"/>
  <text x="68" y="128" text-anchor="middle" fill="#c084fc" font-family="Consolas, monospace" font-size="10.5" font-weight="600">{lang}</text>
  <rect x="124" y="115" width="84" height="19" rx="5" fill="#172554" stroke="#38bdf8" stroke-opacity="0.4"/>
  <text x="166" y="128" text-anchor="middle" fill="#7dd3fc" font-family="Consolas, monospace" font-size="10.5" font-weight="600">Stars: {stars}</text>
  <rect x="216" y="115" width="84" height="19" rx="5" fill="#13221d" stroke="#10b981" stroke-opacity="0.4"/>
  <text x="258" y="128" text-anchor="middle" fill="#6ee7b7" font-family="Consolas, monospace" font-size="10.5" font-weight="600">Forks: {forks}</text>
</svg>"""
    ET.fromstring(svg)
    return svg

def main():
    os.makedirs("assets", exist_ok=True)
    repos = fetch_latest_repos(limit=3)
    cards_md = []
    for idx, repo in enumerate(repos, start=1):
        svg = render_repo_svg(repo)
        out_path = f"assets/latest-repo-{idx}.svg"
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(svg)
        ver = (repo.get("pushed_at") or "1").replace(":", "").replace("-", "")
        cards_md.append(
            f'  <a href="{repo["html_url"]}"><img src="./{out_path}?v={ver}" width="540" alt="{escape(repo["name"])}" /></a>'
        )
    block = "<!-- LATEST-PROJECTS:START -->\n<p align=\"center\">\n" + "\n".join(cards_md) + "\n</p>\n<!-- LATEST-PROJECTS:END -->"
    with open("README.md", "r", encoding="utf-8") as f:
        readme = f.read()
    updated = re.sub(
        r"<!-- LATEST-PROJECTS:START -->.*?<!-- LATEST-PROJECTS:END -->",
        block,
        readme,
        flags=re.DOTALL,
    )
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(updated)
    print(f"Updated {len(repos)} latest repo card(s).")

if __name__ == "__main__":
    main()
