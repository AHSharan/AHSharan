"""Draws the results strip and the section headings in the same squares as the header (assets/results.svg, assets/h-*.svg).

    python scripts/squares.py                                   (standard library only; edit RESULTS and run again)
"""
from pathlib import Path

RESULTS = [("16+", "hackathons"), ("2ND", "GDG WowVerse"), ("TOP 1%", "India Runs on Voice"), ("TOP 100", "HackRx 6.0")]
HEADINGS = ["Hackathons", "Projects", "Pull requests", "Tools", "Contact"]
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "H": "10001 10001 10001 11111 10001 10001 10001", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111", "N": "10001 11001 10101 10101 10011 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000", "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001", "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "0": "01110 10001 10011 10101 11001 10001 01110", "1": "010 110 010 010 010 010 111",
    "2": "01110 10001 00001 00110 01000 10000 11111", "6": "01110 10000 10000 11110 10001 10001 01110", "+": "00000 00100 00100 11111 00100 00100 00000",
    "%": "11001 11001 00010 00100 01000 10011 10011", " ": "00 00 00 00 00 00 00"}
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
ASSETS = Path(__file__).resolve().parent.parent / "assets"


def squares(text, x, y, step, size, fill):
    out = []
    for ch in text.upper():
        rows = FONT[ch].split()
        out += [f'<rect x="{x + c * step:.1f}" y="{y + r * step:.1f}" width="{size}" height="{size}" rx="{size * .2:.1f}"/>'
                for r, row in enumerate(rows) for c, on in enumerate(row) if on == "1"]
        x += (len(rows[0]) + 1) * step
    return f'<g fill="{fill}">{"".join(out)}</g>', x - step


def results():
    w, h, gap = 442, 138, 12
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 896 {2 * h + gap}" width="896" height="{2 * h + gap}" role="img" aria-label="{", ".join(f"{a} {b}" for a, b in RESULTS)}">']
    for i, (big, small) in enumerate(RESULTS):
        x, y = (i % 2) * (w + gap), (i // 2) * (h + gap)
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#0d1117"/><rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="11.5" fill="none" stroke="#30363d"/>')
        o.append(squares(big, x + 28, y + 26, 7.6, 6.3, "#39d353")[0])
        o.append(f'<text x="{x + 28}" y="{y + 114}" font-family="{SANS}" font-size="21" fill="#c9d1d9">{small}</text>')
    return "\n".join(o + ["</svg>"])


def heading(text):
    g, w = squares(text, 0, 1, 3.4, 2.9, "#2da44e")
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} 26" width="{w:.0f}" height="26" role="img" aria-label="{text}">{g}</svg>\n'


if __name__ == "__main__":
    (ASSETS / "results.svg").write_text(results(), "utf-8", newline="\n")
    for t in HEADINGS:
        (ASSETS / f"h-{t.lower().replace(' ', '-')}.svg").write_text(heading(t), "utf-8", newline="\n")
