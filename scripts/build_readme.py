"""Build the profile from public releases and curated, published reading links."""

import datetime
import html
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def github_json(route):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "StuBoo3i-profile",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(f"https://api.github.com{route}", headers=headers)
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def link(title, url):
    return f'<a href="{html.escape(url, quote=True)}">{html.escape(title)}</a>'


def paragraphs(items):
    return "\n".join(f"<p>{link(title, url)}</p>" for title, url in items)


def build():
    sources = json.loads((ROOT / "sources.json").read_text(encoding="utf-8-sig"))
    releases = []
    for repository in sources["release_repositories"]:
        public_releases = github_json(f"/repos/{repository}/releases?per_page=10")
        for release in public_releases:
            if release["draft"] or release["prerelease"] or not release["published_at"]:
                continue
            releases.append((repository, release))
    releases.sort(key=lambda item: item[1]["published_at"], reverse=True)
    published = []
    for repository, release in releases[:5]:
        name = repository.split("/")[1]
        title = f'{name} {release["tag_name"]}'
        instant = datetime.datetime.fromisoformat(release["published_at"].replace("Z", "+00:00"))
        date = instant.astimezone(datetime.timezone(datetime.timedelta(hours=8))).date()
        published.append(f'<p>{link(title, release["html_url"])}<br><sub>{date}</sub></p>')

    return f"""Information Security · Complex Networks · Machine Learning · Large Language Models · Developer Tools

[TeXloom](https://stuboo3i.github.io/TeXloom/) · [Data Agents](https://github.com/StuBoo3i/Agent-KDDCup2026) · [个人网站](https://stuboo3i.github.io/) / [English](https://stuboo3i.github.io/index-en.html)

<table>
<tr>
<td valign="top" width="280">

### Recent releases

{"\n".join(published)}
<p>LaTeX 写作与可视化编辑</p>
<p>{link("Windows 安装包与更新说明", "https://github.com/StuBoo3i/TeXloom/releases/latest")}</p>

[All releases](https://github.com/StuBoo3i/TeXloom/releases)

</td>
<td valign="top" width="280">

### Notes

{paragraphs(sources["notes"])}

[More on AgentNote](https://stuboo3i.github.io/AgentNote/)

</td>
<td valign="top" width="280">

### Complex networks

{paragraphs(sources["networks"])}

[More on ComplexNetwork](https://stuboo3i.github.io/ComplexNetwork/home.html)

</td>
</tr>
</table>

[How this updates](scripts/build_readme.py) · [Refresh history](https://github.com/StuBoo3i/StuBoo3i/actions/workflows/update-profile.yml)
"""


if __name__ == "__main__":
    readme = build()
    destination = ROOT / "README.md"
    if not destination.exists() or destination.read_text(encoding="utf-8") != readme:
        destination.write_text(readme, encoding="utf-8")
