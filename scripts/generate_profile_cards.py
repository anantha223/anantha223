#!/usr/bin/env python3
"""Build GitHub profile activity and language cards from public GitHub API data."""
import json
import os
import urllib.request
from collections import Counter
from html import escape

USER = "anantha223"
OUT = "."

def get_json(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-card-generator"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

repos = []
for page in range(1, 4):
    batch = get_json(f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}")
    repos.extend(batch)
    if len(batch) < 100:
        break

languages = Counter()
stars = forks = 0
for repo in repos:
    if repo.get("fork"):
        continue
    stars += repo.get("stargazers_count", 0)
    forks += repo.get("forks_count", 0)
    try:
        for lang, amount in get_json(repo["languages_url"]).items():
            languages[lang] += amount
    except Exception:
        pass

total = sum(languages.values())
palette = ["#60a5fa", "#a78bfa", "#34d399", "#fbbf24", "#f472b6", "#22d3ee", "#fb923c", "#c084fc"]
top = languages.most_common(8)
if not top:
    top = [("No language data yet", 1)]
    total = 1

def card(title, width, height, inner):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#10172d"/><stop offset="1" stop-color="#242052"/></linearGradient><linearGradient id="line"><stop stop-color="#22d3ee"/><stop offset="1" stop-color="#a78bfa"/></linearGradient></defs>
<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="16" fill="url(#bg)" stroke="#64748b" stroke-opacity=".45"/>
<text x="22" y="32" fill="#e2e8f0" font-family="Arial,sans-serif" font-size="17" font-weight="700">{escape(title)}</text>
{inner}</svg>'''

stats_inner = f'''
<text x="22" y="84" fill="#94a3b8" font-family="Arial" font-size="12">PUBLIC REPOSITORIES</text>
<text x="22" y="120" fill="#f8fafc" font-family="Arial" font-size="30" font-weight="700">{len([r for r in repos if not r.get("fork")])}</text>
<text x="182" y="84" fill="#94a3b8" font-family="Arial" font-size="12">TOTAL STARS</text>
<text x="182" y="120" fill="#f8fafc" font-family="Arial" font-size="30" font-weight="700">{stars}</text>
<text x="342" y="84" fill="#94a3b8" font-family="Arial" font-size="12">TOTAL FORKS</text>
<text x="342" y="120" fill="#f8fafc" font-family="Arial" font-size="30" font-weight="700">{forks}</text>
<rect x="22" y="145" width="416" height="3" rx="2" fill="url(#line)"/>
<text x="22" y="174" fill="#94a3b8" font-family="Arial" font-size="11">Updated automatically from public GitHub repository data</text>
'''
with open(os.path.join(OUT, "github-stats.svg"), "w", encoding="utf-8") as f:
    f.write(card("GitHub Statistics", 460, 195, stats_inner))

bar = "".join(f'<rect x="{22 + sum((v/total)*416 for _,v in top[:i]):.2f}" y="55" width="{max((v/total)*416-2,1):.2f}" height="12" rx="3" fill="{palette[i%len(palette)]}"/>' for i,(_,v) in enumerate(top))
rows = ""
for i, (name, amount) in enumerate(top):
    y = 98 + i*27
    pct = amount/total*100
    rows += f'<circle cx="30" cy="{y-4}" r="5" fill="{palette[i%len(palette)]}"/><text x="45" y="{y}" fill="#e2e8f0" font-family="Arial" font-size="13">{escape(name)}</text><text x="438" y="{y}" fill="#cbd5e1" font-family="Arial" font-size="13" text-anchor="end">{pct:.1f}%</text>'
lang_inner = f'<rect x="22" y="55" width="416" height="12" rx="5" fill="#334155"/>{bar}{rows}'
with open(os.path.join(OUT, "most-used-languages.svg"), "w", encoding="utf-8") as f:
    f.write(card("Most Used Languages", 460, 98 + len(top)*27, lang_inner))
