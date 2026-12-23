"""Makes the four project pictures in assets/, all the same size and shape.

    python scripts/cards.py <folder> [depthwizard bolpen traffisim lyrics]        (needs Pillow)
<folder> holds: depth.webp (DepthWizard render), b-*.png (Bolpen docs/img), the TraffiSim package from PyPI (as TraffiSim/) and
Spotify-lyrics-overlay (as ov/). The lyrics picture is the app's own page with made-up lines, not a real song.
"""
import contextlib, io, math, random, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

W, H, SRC, OUT = 840, 525, Path(sys.argv[1]).resolve(), Path(__file__).resolve().parent.parent / "assets"
MASK = Image.new("L", (W * 2, H * 2))
ImageDraw.Draw(MASK).rounded_rectangle((0, 0, W * 2 - 1, H * 2 - 1), 44, fill=255)
MASK = MASK.resize((W, H), Image.LANCZOS)


def save(name, frames, ms, quality=62):
    out = []
    for f in frames:
        f = f.convert("RGBA"); f.putalpha(MASK); out.append(f)
    kw = dict(quality=quality, method=4)
    if len(out) == 1:
        out[0].save(OUT / f"{name}.webp", **kw)
    else:
        out[0].save(OUT / f"{name}.webp", save_all=True, append_images=out[1:], duration=ms, loop=0, **kw)
    print(name, len(out), "frames", (OUT / f"{name}.webp").stat().st_size // 1024, "KB")


def slides(images, hold, fade=6, step=60):               # hold each image, then cross-fade to the next
    frames, ms = [], []
    for a, b in zip(images, images[1:] + images[:1]):
        frames.append(a); ms.append(hold)
        for k in range(1, fade):
            frames.append(Image.blend(a, b, k / fade)); ms.append(step)
    return frames, ms


def depthwizard():
    im, frames, ms = Image.open(SRC / "depth.webp"), [], []
    for i in range(im.n_frames):
        im.seek(i); f = im.convert("RGBA"); f = f.resize((800, 502), Image.LANCZOS)
        bg = Image.new("RGBA", (W, H), "#161b22"); bg.alpha_composite(f, (20, 12))
        frames.append(bg.convert("RGB")); ms.append(im.info["duration"])
    save("depthwizard", frames, ms, 58)


def bolpen():
    shots = [Image.open(SRC / f"b-{n}.png").convert("RGB").crop((225, 78, 1087, 617)).resize((W, H), Image.LANCZOS)
             for n in ("04-circuit", "05-graph", "06-construction", "02-text")]
    save("bolpen", *slides(shots, 2200), 80)


def traffisim():
    sys.path.insert(0, str(SRC / "TraffiSim"))
    from traffisim.intersection import IntersectionSim
    VEHICLE_COLORS = {"car": "#26a641", "truck": "#8b949e", "bus": "#c9d1d9", "scooter": "#39d353", "motorcycle": "#7ee787"}
    random.seed(11)
    sim = IntersectionSim(junction_type="4way", multiple_lights=False, total_time=400, simulation_speed=0, multiple_lanes=True,
                          lane_count=2, india_mode=False, show_visuals=False, renderer_class=None, simulate_full_route=True, adaptive_signals=True)
    log = []
    with contextlib.redirect_stdout(io.StringIO()):
        for t in range(95):
            sim.sim_update()
            cars = {id(v): (v.x, v.y, v.vehicle_type, v.direction)
                    for v in [v for d in sim.directions for lane in sim.queues[d] for v in lane] + sim.crossing_vehicles}
            log.append((cars, sim.current_green, sim.signal_state))
    log, S, Z = log[45:], 2, 1.02
    size = {"car": (12, 18), "truck": (14, 21), "bus": (14, 22), "scooter": (7, 12), "motorcycle": (7, 13)}
    P = lambda x, y: ((x - 500) * Z * S + W * S / 2, (y - 400) * Z * S + H * S / 2)
    base = Image.new("RGB", (W * S, H * S), "#161b22"); d = ImageDraw.Draw(base)
    d.rectangle((0, P(0, 330)[1], W * S, P(0, 470)[1]), fill="#2d333b"); d.rectangle((P(430, 0)[0], 0, P(570, 0)[0], H * S), fill="#2d333b")
    for k in range(-60, 60):
        a = k * 22
        for o in (-35, 0, 35):
            c = "#6e7681"
            if abs(a) > 78 or abs(a + 11) > 78:
                if abs(a) > 74:
                    d.line((*P(500 + a, 400 + o), *P(500 + a + 11, 400 + o)), fill=c, width=3); d.line((*P(500 + o, 400 + a), *P(500 + o, 400 + a + 11)), fill=c, width=3)
    light = {"green": "#3fb950", "yellow": "#d29922", "red": "#f85149"}
    frames, SUB, heading = [], 5, {}
    for (now, _, _), (nxt, green, state) in zip(log, log[1:]):
        for s in range(SUB):
            u, im = s / SUB, base.copy(); d = ImageDraw.Draw(im)
            for key, (x1, y1, kind, side) in nxt.items():
                x0, y0 = now[key][:2] if key in now else (x1, y1)
                if math.hypot(x1 - x0, y1 - y0) > 3: heading[key] = math.atan2(y1 - y0, x1 - x0)
                ang = heading.get(key, {"N": math.pi / 2, "S": -math.pi / 2, "E": math.pi, "W": 0}[side])
                x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
                w, l = size[kind]; c, n = math.cos(ang), math.sin(ang)
                quad = [P(x + a * l / 2 * c - b * w / 2 * n, y + a * l / 2 * n + b * w / 2 * c) for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
                d.polygon(quad, fill=VEHICLE_COLORS[kind]); d.line(quad + quad[:2], fill=VEHICLE_COLORS[kind], width=5, joint="curve")
            for side, (ox, oy) in {"N": (0, -88), "S": (0, 88), "E": (88, 0), "W": (-88, 0)}.items():
                x, y = P(500 + ox, 400 + oy); col = light.get(state, light["red"]) if side == green else light["red"]
                d.ellipse((x - 19, y - 19, x + 19, y + 19), fill="#0d1117"); d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=col)
            frames.append(im.resize((W, H), Image.LANCZOS))
    fade = 8                                              # blend the end into the start so the loop has no jump
    for k in range(fade):
        frames[k] = Image.blend(frames[len(frames) - fade + k], frames[k], (k + 1) / (fade + 1))
    frames = frames[:-fade]
    save("traffisim", frames[40:] + frames[:40], 80, 60)


LINES = [f"{n} line of the song" for n in ("First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth")]


def lyrics():
    css, n = (SRC / "ov/styles.css").read_text("utf-8"), 5
    def panel(a):
        rows = "".join(f'<div class="{"active" if i == a else "past" if i < a else "future"}">{t}</div>' for i, t in enumerate(LINES))
        return f'''<div class="slot"><div class="overlay"><div class="header"><div id="title">Your song</div><div id="controls">
        <button>🎵</button><button>↻</button><button id="closeBtn">×</button></div></div><div class="status">▶ Playing</div><div class="lyrics">{rows}</div></div></div>'''
    page = f'''<!doctype html><meta charset="utf-8"><style>{css} body{{display:flex;width:{320 * n}px}} .slot{{width:320px;height:460px;padding:20px}} *{{transition:none!important}}
    .overlay{{box-shadow:0 0 0 1px rgba(255,255,255,.1) inset}} .lyrics::-webkit-scrollbar{{width:0}}</style>{"".join(panel(i + 1) for i in range(n))}
    <script>document.querySelectorAll('.lyrics').forEach(l=>{{const a=l.querySelector('.active');l.scrollTop=a.offsetTop-l.clientHeight/2+a.clientHeight/2}})</script>'''
    (SRC / "ov.html").write_text(page, "utf-8")
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
                    "--force-device-scale-factor=2", f"--window-size={320 * n},460", f"--user-data-dir={SRC / 'edge'}", f"--screenshot={SRC / 'ov.png'}", (SRC / "ov.html").as_uri()],
                   check=True, capture_output=True, timeout=60)
    strip = Image.open(SRC / "ov.png").convert("RGBA")
    back = Image.new("RGB", (W, H))                       # a plain desktop with an editor window behind the overlay
    for y in range(H):
        for x0 in (0,): ImageDraw.Draw(back).line((0, y, W, y), fill="#161b22")
    d = ImageDraw.Draw(back); d.rounded_rectangle((44, 58, 640, 600), 14, fill="#0d1117")
    for i, c in enumerate(("#f85149", "#d29922", "#3fb950")): d.ellipse((66 + i * 22, 76, 78 + i * 22, 88), fill=c)
    r = random.Random(4)
    for i in range(14):
        x = 70 + r.choice((0, 0, 26, 52))
        for _ in range(r.randint(1, 4)):
            w = r.randint(28, 120); d.rounded_rectangle((x, 118 + i * 29, x + w, 128 + i * 29), 5, fill=r.choice(("#30363d", "#30363d", "#21262d", "#0e4429", "#006d32"))); x += w + 12
    shots = []
    for i in range(n):
        p = strip.crop((640 * i + 40, 40, 640 * i + 600, 880)); p = p.resize((310, 465), Image.LANCZOS)
        f = back.convert("RGBA"); sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).rounded_rectangle((488, 44, 798, 509), 20, fill=(0, 0, 0, 190))
        f.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16))); f.alpha_composite(p, (488, 32)); shots.append(f.convert("RGB"))
    save("lyrics", *slides(shots, 1300, 5, 50), 80)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name in sys.argv[2:] or ["depthwizard", "bolpen", "traffisim", "lyrics"]:
        globals()[name]()
