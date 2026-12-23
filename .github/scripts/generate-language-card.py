import json
import os
import urllib.request
from html import escape

username = os.environ["GITHUB_REPOSITORY"].split("/")[0]
token = os.environ["GITHUB_TOKEN"]

headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "github-profile-language-card",
}

def api_get(url):
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request) as response:
        return json.loads(response.read())

# Fetch all public repositories owned by the user.
totals = {}
page = 1

while True:
    repos = api_get(
        f"https://api.github.com/users/{username}/repos"
        f"?type=owner&per_page=100&page={page}"
    )

    if not repos:
        break

    for repo in repos:
        if repo["private"] or repo["fork"]:
            continue

        languages = api_get(repo["languages_url"])

        for language, byte_count in languages.items():
            totals[language] = totals.get(language, 0) + byte_count

    if len(repos) < 100:
        break

    page += 1

if not totals:
    raise RuntimeError("No language data found.")

# Sort all languages by total bytes.
languages = sorted(totals.items(), key=lambda x: x[1], reverse=True)
total_bytes = sum(totals.values())

colors = {
    "Python": "#3572A5",
    "HCL": "#844FBA",
    "Terraform": "#844FBA",
    "Kotlin": "#A97BFF",
    "TypeScript": "#3178C6",
    "JavaScript": "#F1E05A",
    "CSS": "#563D7C",
    "HTML": "#E34C26",
    "Shell": "#89E051",
    "Dockerfile": "#384D54",
    "Go": "#00ADD8",
    "Rust": "#DEA584",
    "Java": "#B07219",
    "Ruby": "#701516",
    "PHP": "#4F5D95",
}

width = 560
row_height = 30
height = 90 + len(languages) * row_height

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
    '<rect width="100%" height="100%" rx="14" fill="#222831"/>',
    '<text x="24" y="34" fill="#F2F4F8" font-size="18" font-weight="bold" font-family="Arial">Languages across public repositories</text>',
    f'<text x="24" y="57" fill="#AEB8C4" font-size="11" font-family="Arial">{len(languages)} languages · aggregated by code bytes</text>',
]

y = 78

for language, byte_count in languages:
    percentage = byte_count / total_bytes * 100
    color = colors.get(language, "#9AA7B2")
    bar_width = 300 * percentage / 100

    svg.extend([
        f'<text x="24" y="{y + 12}" fill="#E8EDF2" font-size="12" font-family="Arial">{escape(language)}</text>',
        f'<rect x="170" y="{y}" width="300" height="10" rx="5" fill="#414A55"/>',
        f'<rect x="170" y="{y}" width="{bar_width:.2f}" height="10" rx="5" fill="{color}"/>',
        f'<text x="536" y="{y + 9}" text-anchor="end" fill="#C5CED8" font-size="11" font-family="Arial">{percentage:.1f}%</text>',
    ])

    y += row_height

svg.append("</svg>")

output = "profile-summary-card-output/arirang/all-languages.svg"
os.makedirs(os.path.dirname(output), exist_ok=True)

with open(output, "w", encoding="utf-8") as file:
    file.write("\n".join(svg))

print("Generated languages:", ", ".join(name for name, _ in languages))
