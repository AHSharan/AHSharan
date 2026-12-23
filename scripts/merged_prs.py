"""Rewrites the merged pull request list in README.md. Run daily by .github/workflows/update.yml.

Lists pull requests merged into other people's projects with at least MIN_STARS stars.
Add a line to NOTES to describe one in plain words; otherwise its own title is used.
    GITHUB_TOKEN=... python scripts/merged_prs.py AHSharan     (standard library only)
"""
import json, os, re, sys, urllib.parse, urllib.request
from datetime import date
from pathlib import Path

MIN_STARS, LIMIT = 100, 8
SKIP = {"firstcontributions/first-contributions"}
NOTES = {
    "openvinotoolkit/openvino.genai#4999": "Fixed six benchmark evaluators that crashed when no ground-truth file was given",
    "huggingface/peft#3824": "Fixed a crash when a module to save partly matched another layer's name",
    "huggingface/peft#3763": "Documented how to merge a subset of the active adapters",
}
README = Path(__file__).resolve().parent.parent / "README.md"
ICON = "![Merged](assets/merged.svg)"


def api(path, **query):
    url = f"https://api.github.com/{path}" + ("?" + urllib.parse.urlencode(query) if query else "")
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                                               "Accept": "application/vnd.github+json", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def plain(text):                             # a title must not be able to add markup to the page
    return re.sub(r"\s+", " ", re.sub(r"([\\`*_{}\[\]<>|#!~&@])", lambda m: f"&#{ord(m[1])};", text)).strip()


def rows(login):
    found = api("search/issues", q=f"is:pr is:merged is:public author:{login} -user:{login}", sort="created", order="desc", per_page=100)
    if found.get("incomplete_results"):
        sys.exit("GitHub returned partial results; leaving the README as it is")
    stars, out = {}, []
    for pr in found["items"]:
        repo = pr["repository_url"].split("/repos/")[1]
        if repo in SKIP:
            continue
        if repo not in stars:
            stars[repo] = api(f"repos/{repo}")["stargazers_count"]
        if stars[repo] >= MIN_STARS:
            out.append((pr["pull_request"]["merged_at"][:10], repo, pr["number"], pr["title"], pr["html_url"]))
    return sorted(out, reverse=True)[:LIMIT]


def listing(prs):
    lines = []
    for day, repo, num, title, url in prs:
        d = date.fromisoformat(day)
        lines.append(f"- {ICON} **[{repo} #{num}]({url})** · {d.day} {d:%b} {d.year}\\\n  {NOTES.get(f'{repo}#{num}') or plain(title)}")
    return "\n".join(lines)


if __name__ == "__main__":
    prs = rows(sys.argv[1])
    if not prs:
        sys.exit("No merged pull requests found; leaving the README as it is")
    old = README.read_text("utf-8")
    new, n = re.subn(r"(\[//\]: # \(merged-prs:start\)\n).*?(\n\[//\]: # \(merged-prs:end\))", lambda m: m[1] + "\n" + listing(prs) + "\n" + m[2], old, flags=re.S)
    if n != 1:
        sys.exit("README markers are missing")
    if new != old:
        README.write_text(new, "utf-8", newline="\n")
    print(f"{len(prs)} merged pull requests, README {'updated' if new != old else 'unchanged'}")
