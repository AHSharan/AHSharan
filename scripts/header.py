"""Draws assets/header.svg: the name in contribution squares over the real weekly contribution count.

    GITHUB_TOKEN=... python scripts/header.py AHSharan          (standard library only, run daily by the workflow)
"""
import json, math, os, sys, urllib.request
from datetime import date
from pathlib import Path

NAME = "A. SHARAN"
FONT = {"A": "01110 10001 10001 11111 10001 10001 10001", ".": "0 0 0 0 0 0 1", " ": "0 0 0 0 0 0 0", "S": "01111 10000 10000 01110 00001 00001 11110",
        "H": "10001 10001 10001 11111 10001 10001 10001", "R": "11110 10001 10001 11110 10100 10010 10001", "N": "10001 11001 10101 10101 10011 10001 10001"}
GREEN = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
W, H, STEP, SIZE, X0 = 896, 396, 15.9, 13, 28
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"


def weeks(login):
    q = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{firstDay contributionDays{contributionCount}}}}}}"
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": login}}).encode(),
                                 {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        c = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return c["totalContributions"], [(date.fromisoformat(w["firstDay"]), sum(d["contributionCount"] for d in w["contributionDays"])) for w in c["weeks"]][-53:]


def draw(total, counts):
    cols = []
    for ch in NAME:
        g = FONT[ch].split()
        cols += [[row[c] == "1" for row in g] for c in range(len(g[0]))] + [[False] * 7]
    cols.pop()
    pad = (53 - len(cols)) // 2
    lit = {(x + pad, y) for x, col in enumerate(cols) for y, on in enumerate(col) if on}
    o = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="A. Sharan. {total} contributions in the last year.">
<style>text{{font:400 19px {SANS};fill:#9198a1}}.n{{animation:on .5s both}}.m{{font-size:13.5px}}.b{{animation:up .4s both}}
@keyframes on{{from{{fill:{GREEN[1]}}}}}@keyframes up{{from{{opacity:.15}}}}@media(prefers-reduced-motion:reduce){{.n,.b{{animation:none}}}}</style>
<rect width="{W}" height="{H}" rx="12" fill="#0d1117"/>''']
    for x in range(53):
        for y in range(7):
            on = (x, y) in lit
            o.append(f'<rect x="{X0 + x * STEP:.1f}" y="{30 + y * STEP:.1f}" width="{SIZE}" height="{SIZE}" rx="2.6" fill="{GREEN[4 if on else 0]}"'
                     + (f' class="n" style="animation-delay:{x * .014 + y * .01:.2f}s"' if on else "") + "/>")
    # One column of squares per week. Heights use a square root scale so quiet weeks still show; an empty week is one dark square.
    peak, rows, base = max(n for _, n in counts) or 1, 9, 324
    for x, (day, n) in enumerate(counts):
        tall = max(1, math.ceil(rows * math.sqrt(n / peak)))
        for k in range(tall):
            fill = GREEN[min(4, 1 + k * 4 // rows)] if n else "#21262d"
            o.append(f'<rect class="b" style="animation-delay:{.3 + x * .008 + k * .04:.2f}s" x="{X0 + x * STEP:.1f}" y="{base - SIZE - k * STEP:.1f}" width="{SIZE}" height="{SIZE}" rx="2.6" fill="{fill}"/>')
        if x < 51 and x and day.month != counts[x - 1][0].month:
            o.append(f'<text class="m" x="{X0 + x * STEP:.1f}" y="{base + 20}">{day:%b}</text>')
    o.append(f'<text x="{X0}" y="{base + 52}">{total:,} contributions in the last year</text><text class="m" x="{W - X0 - 3}" y="{base + 52}" text-anchor="end">by week, square root scale</text></svg>')
    return "\n".join(o)


if __name__ == "__main__":
    total, counts = weeks(sys.argv[1])
    (Path(__file__).resolve().parent.parent / "assets/header.svg").write_text(draw(total, counts), "utf-8", newline="\n")
    print(total, "contributions,", len(counts), "weeks")
