"""Generate the cyberpunk-space profile graphics (animated SVG, no external assets).

    python3 scripts/make_profile.py assets

Writes hero.svg (Artemis II crew rebuilt in blocks, from scripts/data/artemis2-crew.jpg;
needs Pillow), name.svg, header-<id>.svg, pins/<n>.svg, tools.svg, links/<id>.svg and footer.svg.
Every panel shares the same background, so stacked together they read as one page.
"""
import os, random, sys, textwrap

out = sys.argv[1] if len(sys.argv) > 1 else "assets"
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("", "pins", "links"):
    os.makedirs(os.path.join(out, d), exist_ok=True)

BG0, BG1 = "#05010f", "#12032e"
MAGENTA, CYAN, YELLOW, VIOLET = "#ff2bd6", "#00f0ff", "#f9f002", "#7a2bff"
INK, SOFT = "#f2ecff", "#a99cc9"
SANS = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
W = 1200

GLOW = """<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.4" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="haze" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>"""


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def stars(w, h, n, seed):
    random.seed(seed)
    s = []
    for _ in range(n):
        x, y = random.uniform(0, w), random.uniform(0, h)
        r = random.choice([.5, .7, .9, 1.2, 1.5])
        col = random.choice(["#ffffff", "#ffffff", "#ffd6f7", "#c9fbff"])
        tw = (f'<animate attributeName="opacity" values=".15;1;.15" dur="{random.uniform(2, 6):.1f}s" '
              f'begin="{random.uniform(0, 4):.1f}s" repeatCount="indefinite"/>') if random.random() < .3 else ""
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{col}" opacity="{random.uniform(.3, .9):.2f}">{tw}</circle>')
    return "".join(s)


def backdrop(w, h, seed, nstars=60):
    """The shared space background: deep violet gradient, nebula haze, stars, faint scanlines."""
    return (f'<rect width="{w}" height="{h}" fill="url(#bg)"/>'
            f'<g filter="url(#haze)"><ellipse cx="{w * .15:.0f}" cy="{h * .2:.0f}" rx="{w * .25:.0f}" ry="{h * .45:.0f}" fill="{VIOLET}" opacity=".25"/>'
            f'<ellipse cx="{w * .85:.0f}" cy="{h * .8:.0f}" rx="{w * .22:.0f}" ry="{h * .4:.0f}" fill="{MAGENTA}" opacity=".14"/></g>'
            f'{stars(w, h, nstars, seed)}<rect width="{w}" height="{h}" fill="url(#scan)"/>')


def defs(extra=""):
    return (f'<defs>{GLOW}<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG1}"/>'
            f'<stop offset="1" stop-color="{BG0}"/></linearGradient>'
            f'<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".22"/></pattern>'
            f'{extra}</defs>')


def grid_floor(w, top, h, col=MAGENTA):
    """Synthwave perspective grid from y=top to y=top+h, scrolling toward the viewer."""
    cx = w / 2
    v = "".join(f'<line x1="{cx + (x - cx) * .08:.0f}" y1="{top}" x2="{x:.0f}" y2="{top + h}"/>'
                for x in range(-1200, w + 1201, 100))
    hl = "".join(f'<line x1="0" y1="{top + h * (i / 9) ** 2:.1f}" x2="{w}" y2="{top + h * (i / 9) ** 2:.1f}"/>' for i in range(1, 10))
    return (f'<g stroke="{col}" stroke-width="1.2" opacity=".55">{v}</g>'
            f'<g stroke="{col}" stroke-width="1.2" opacity=".55">{hl}'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {h / 9 ** 2 * 3:.1f}" dur="1.2s" repeatCount="indefinite"/></g>'
            f'<line x1="0" y1="{top}" x2="{w}" y2="{top}" stroke="{CYAN}" stroke-width="2" filter="url(#glow)"/>')


def svg(w, h, label, body, extra_defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">'
            f'{defs(extra_defs)}{body}</svg>')


def notched(w, h, c=18):
    return f"M{c},0 H{w} V{h - c} L{w - c},{h} H0 V{c} Z"


# ------------------------------------------------------------------- hero ---
def hero():
    """Artemis II crew, cropped to their faces and rebuilt in blocks, with a neon cyberpunk finish."""
    from PIL import Image
    H, B = 704, 8
    cols, rows_n = W // B, H // B
    im = Image.open(os.path.join(HERE, "data", "artemis2-crew.jpg")).convert("RGB")
    crop = im.crop((0, 22, 554, 22 + round(554 * H / W)))
    q = crop.resize((cols, rows_n), Image.LANCZOS).quantize(
        colors=56, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    px = q.load()
    blocks = []
    for y in range(rows_n):
        x = 0
        while x < cols:
            c, x0 = px[x, y], x
            while x < cols and px[x, y] == c:
                x += 1
            blocks.append(f'<rect x="{x0 * B}" y="{y * B}" width="{(x - x0) * B}" height="{B}" fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"/>')
    extra = (f'<pattern id="bevel" width="{B}" height="{B}" patternUnits="userSpaceOnUse">'
             f'<path d="M0,0 H{B} V1 H1 V{B} H0z" fill="#fff" opacity=".10"/>'
             f'<path d="M{B},0 V{B} H0 V{B - 1} H{B - 1} V0z" fill="#000" opacity=".22"/></pattern>'
             f'<linearGradient id="tint" x1="0" x2="1"><stop offset="0" stop-color="{MAGENTA}" stop-opacity=".22"/>'
             f'<stop offset=".5" stop-color="{VIOLET}" stop-opacity="0"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".2"/></linearGradient>'
             f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset=".78" stop-color="{BG0}" stop-opacity="0"/>'
             f'<stop offset=".91" stop-color="{BG0}" stop-opacity=".82"/><stop offset="1" stop-color="{BG0}" stop-opacity=".96"/></linearGradient>'
             f'<linearGradient id="top" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG0}" stop-opacity=".6"/>'
             f'<stop offset=".18" stop-color="{BG0}" stop-opacity="0"/></linearGradient>'
             f'<linearGradient id="sweep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>'
             f'<stop offset=".5" stop-color="{CYAN}" stop-opacity=".22"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>')
    b = [f'{"".join(blocks)}<rect width="{W}" height="{H}" fill="url(#bevel)"/>'
         f'<rect width="{W}" height="{H}" fill="url(#tint)"/><rect width="{W}" height="{H}" fill="url(#scan)"/>'
         f'<rect y="-60" width="{W}" height="60" fill="url(#sweep)"><animate attributeName="y" values="-60;{H}" dur="6s" repeatCount="indefinite"/></rect>'
         f'<rect width="{W}" height="{H}" fill="url(#top)"/><rect width="{W}" height="{H}" fill="url(#fade)"/>']
    b.append(f'<text x="40" y="42" font-family="{MONO}" font-size="13" letter-spacing="4" fill="{CYAN}">// ARTEMIS_II.CREW</text>')
    b.append(f'<text x="{W - 40}" y="42" font-family="{MONO}" font-size="13" letter-spacing="4" fill="{MAGENTA}" text-anchor="end">'
             f'<tspan>● REC</tspan><animate attributeName="opacity" values="1;.2;1" dur="1.4s" repeatCount="indefinite"/></text>')
    b.append(f'<g font-family="{SANS}" font-size="66" font-weight="900" letter-spacing="10">'
             f'<text x="37" y="{H - 82}" fill="{MAGENTA}" opacity=".8">ARTEMIS II</text>'
             f'<text x="43" y="{H - 78}" fill="{CYAN}" opacity=".8">ARTEMIS II</text>'
             f'<text x="40" y="{H - 80}" fill="#ffffff">ARTEMIS II</text></g>')
    b.append(f'<text x="42" y="{H - 34}" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{INK}" opacity=".9">'
             f'WISEMAN · GLOVER · KOCH · HANSEN</text>')
    b.append(f'<text x="{W - 40}" y="{H - 58}" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{MAGENTA}" text-anchor="end">'
             f'GENE CERNAN · APOLLO 17</text>'
             f'<text x="{W - 40}" y="{H - 34}" font-family="{SANS}" font-size="15" font-style="italic" fill="{INK}" opacity=".85" text-anchor="end">'
             f'“We leave as we came and, God willing, as we shall return, with peace and hope for all mankind.”</text>')
    b.append(f'<g fill="none" stroke="{CYAN}" stroke-width="3" filter="url(#glow)"><path d="M14,60 V14 H60"/>'
             f'<path d="M{W - 60},{H - 14} H{W - 14} V{H - 60}"/></g>'
             f'<g fill="none" stroke="{MAGENTA}" stroke-width="3" filter="url(#glow)"><path d="M{W - 60},14 H{W - 14} V60"/>'
             f'<path d="M14,{H - 60} V{H - 14} H60"/></g>')
    return svg(W, H, "Artemis II: Reid Wiseman, Victor Glover, Christina Koch and Jeremy Hansen, rebuilt in blocks. "
                     "Quote: We leave as we came and, God willing, as we shall return, with peace and hope for all mankind. Gene Cernan, Apollo 17.",
               "".join(b), extra)


# ------------------------------------------------------------------- name ---
def name():
    H = 300
    sun = (f'<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{YELLOW}"/>'
           f'<stop offset=".55" stop-color="#ff6b3d"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>'
           f'<mask id="bands"><rect width="{W}" height="{H}" fill="#fff"/>' +
           "".join(f'<rect x="0" y="{150 + i * 14 + i * i * .8:.0f}" width="{W}" height="{2 + i * 1.6:.1f}" fill="#000"/>' for i in range(8)) +
           '</mask>')
    word = "DANESH"
    glitch = lambda col, dx: (f'<text x="{W / 2 + dx}" y="196" fill="{col}" opacity=".85">{word}'
                              f'<animate attributeName="x" calcMode="discrete" values="{W / 2 + dx};{W / 2 + dx * 3};{W / 2 + dx};{W / 2 + dx};{W / 2 - dx * 2};{W / 2 + dx}" '
                              f'keyTimes="0;.06;.1;.7;.74;1" dur="5s" repeatCount="indefinite"/></text>')
    b = [backdrop(W, H, 3, 70),
         f'<circle cx="{W / 2}" cy="168" r="112" fill="url(#sun)" mask="url(#bands)" opacity=".9"/>',
         grid_floor(W, 214, H - 214),
         f'<g font-family="{SANS}" font-size="128" font-weight="900" letter-spacing="26" text-anchor="middle">'
         f'{glitch(MAGENTA, -5)}{glitch(CYAN, 5)}'
         f'<text x="{W / 2}" y="196" fill="#ffffff" filter="url(#glow)">{word}</text></g>']
    return svg(W, H, "Danesh", "".join(b), sun)


# ---------------------------------------------------------------- headers ---
def header(title, sub, col):
    H = 76
    b = [backdrop(W, H, len(title), 25),
         f'<text x="40" y="47" font-family="{MONO}" font-size="22" font-weight="700" letter-spacing="4" fill="{col}" filter="url(#glow)">// {title}</text>',
         f'<line x1="{60 + len(title) * 17}" y1="40" x2="{W - 40 - len(sub) * 9}" y2="40" stroke="{col}" stroke-opacity=".5" stroke-dasharray="2 6"/>',
         f'<text x="{W - 40}" y="45" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{SOFT}" text-anchor="end">{sub}</text>']
    return svg(W, H, title.replace("_", " ").title(), "".join(b))


# ------------------------------------------------------------- pin cards ---
PINS = [
    ("Classification_Uncertainty_Quantification_Analysis", "Classification UQ",
     "Uncertainty estimation for land-cover maps: ensembles, Bayesian deep learning, conformal and evidential methods.",
     "Jupyter · Python", "#DA5B0B", False),
    ("Regression-UQ-Benchmark", "Regression UQ Benchmark",
     "30+ uncertainty methods (conformal, CQR, NGBoost, CARD…) on nine tuned regressors and nine engineering datasets.",
     "Jupyter · Python", "#DA5B0B", False),
    ("reguq", "RegUQ",
     "pip-installable Python library that gives every regression prediction a calibrated interval.",
     "Python", "#3572A5", False),
    ("verano6", "Verano 6",
     "Native desktop planning and CPM scheduling app in Rust: P6 XER import/export, levelling and Gantt.",
     "Rust", "#dea584", False),
    ("LULC_Classification_Singrauli_region", "Singrauli LULC",
     "Land-use and land-cover maps of the Singrauli coal region from Sentinel-2 with Earth Engine and deep learning.",
     "Jupyter · Python", "#DA5B0B", True),
    ("Mytube_music", "MyTube Music",
     "Android music player in Kotlin and Jetpack Compose with synced lyrics, vinyl animation and a sleep timer.",
     "Kotlin", "#A97BFF", True),
]


def pin(i, repo, title, desc, lang, lang_col, done):
    w, h = 590, 210
    col = CYAN if done else YELLOW
    status = "COMPLETE ✓" if done else "IN PROGRESS"
    pill_w = len(status) * 9 + 40
    lines = textwrap.wrap(desc, 58)[:3]
    dot = (f'<circle cx="{w - pill_w - 4}" cy="34" r="4" fill="{col}">'
           + ('' if done else '<animate attributeName="opacity" values="1;.2;1" dur="1.2s" repeatCount="indefinite"/>') + '</circle>')
    b = [f'<clipPath id="n"><path d="{notched(w, h)}"/></clipPath>',
         f'<g clip-path="url(#n)">{backdrop(w, h, 40 + i, 30)}</g>',
         f'<path d="{notched(w - 2, h - 2)}" transform="translate(1 1)" fill="none" stroke="{col}" stroke-opacity=".75" stroke-width="1.6"/>',
         f'<path d="M0,18 L18,0" stroke="{col}" stroke-width="3" filter="url(#glow)"/>'
         f'<path d="M{w},{h - 18} L{w - 18},{h}" stroke="{col}" stroke-width="3" filter="url(#glow)"/>',
         f'<text x="28" y="44" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{MAGENTA}">PIN_{i + 1:02d}</text>',
         f'<rect x="{w - pill_w - 20}" y="20" width="{pill_w}" height="28" rx="3" fill="{col}" fill-opacity=".12" stroke="{col}"/>{dot}'
         f'<text x="{w - pill_w / 2 - 12}" y="39" font-family="{MONO}" font-size="12.5" font-weight="700" letter-spacing="2" fill="{col}" text-anchor="middle">{status}</text>',
         f'<text x="28" y="88" font-family="{SANS}" font-size="27" font-weight="800" fill="#ffffff">{esc(title)}</text>']
    for k, ln in enumerate(lines):
        b.append(f'<text x="28" y="{120 + k * 22}" font-family="{SANS}" font-size="15" fill="{SOFT}">{esc(ln)}</text>')
    b.append(f'<circle cx="34" cy="{h - 26}" r="6" fill="{lang_col}"/>'
             f'<text x="48" y="{h - 21}" font-family="{MONO}" font-size="12.5" letter-spacing="1" fill="{INK}">{esc(lang)}</text>'
             f'<text x="{w - 28}" y="{h - 21}" font-family="{MONO}" font-size="12" fill="{SOFT}" text-anchor="end">DaneshSelwal/{esc(repo[:26] + ("…" if len(repo) > 26 else ""))}</text>')
    return svg(w, h, f"{title}: {'complete' if done else 'in progress'}. {desc}", "".join(b))


# ------------------------------------------------------------------ tools ---
TOOLS = [
    ("AI AGENTS", ["Claude Code", "Antigravity (agy)", "Gemini CLI", "Hermes Agent"], MAGENTA),
    ("LANGUAGES", ["Python", "Rust", "Kotlin"], CYAN),
    ("MACHINE LEARNING", ["PyTorch", "TensorFlow", "scikit-learn", "XGBoost", "LightGBM", "CatBoost", "NGBoost", "MAPIE"], YELLOW),
    ("DATA & COMPUTE", ["Jupyter", "Google Colab", "Kaggle", "Google Earth Engine", "ArcGIS"], MAGENTA),
    ("BUILD & SHIP", ["Git", "GitHub Actions", "GitHub Pages", "Docker", "Jetpack Compose", "Android Studio"], CYAN),
]


def tools():
    row_h, top = 62, 30
    H = top * 2 + row_h * len(TOOLS) - 14
    b = [backdrop(W, H, 77, 60)]
    for r, (label, items, col) in enumerate(TOOLS):
        y = top + r * row_h
        b.append(f'<text x="40" y="{y + 27}" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{col}">{esc(label)}</text>')
        x = 270
        for it in items:
            w = len(it) * 8.6 + 34
            b.append(f'<rect x="{x}" y="{y + 4}" width="{w:.0f}" height="34" rx="3" fill="{col}" fill-opacity=".07" stroke="{col}" stroke-opacity=".7"/>'
                     f'<text x="{x + w / 2:.0f}" y="{y + 26}" font-family="{SANS}" font-size="15" font-weight="600" fill="{INK}" text-anchor="middle">{esc(it)}</text>')
            x += w + 10
    return svg(W, H, "Tools: " + "; ".join(f"{l.title()}: {', '.join(i)}" for l, i, _ in TOOLS), "".join(b))


# ------------------------------------------------------------------ links ---
LINKS = [("github", "GITHUB", CYAN), ("linkedin", "LINKEDIN", CYAN), ("huggingface", "HUGGING FACE", YELLOW),
         ("kaggle", "KAGGLE", CYAN), ("google", "GOOGLE DEV", MAGENTA)]


def link(key, label, col):
    w, h = 230, 58
    b = [f'<clipPath id="n"><path d="{notched(w, h, 12)}"/></clipPath><g clip-path="url(#n)">{backdrop(w, h, len(key), 12)}</g>',
         f'<path d="{notched(w - 2, h - 2, 12)}" transform="translate(1 1)" fill="{col}" fill-opacity=".08" stroke="{col}" stroke-width="1.6"/>',
         f'<text x="{w / 2}" y="35" font-family="{MONO}" font-size="15" font-weight="700" letter-spacing="3" fill="{col}" '
         f'text-anchor="middle" filter="url(#glow)">{label} ↗</text>']
    return svg(w, h, label.title(), "".join(b))


# ----------------------------------------------------------------- footer ---
def footer():
    H = 240
    random.seed(9)
    sky, x = [], 0
    while x < W:
        bw, bh = random.randint(30, 80), random.randint(30, 110)
        sky.append(f'<rect x="{x}" y="{170 - bh}" width="{bw}" height="{bh}" fill="#0b0220" stroke="{VIOLET}" stroke-opacity=".5"/>')
        for _ in range(bh // 14):
            if random.random() < .5:
                sky.append(f'<rect x="{x + random.randint(4, bw - 8)}" y="{170 - bh + random.randint(6, bh - 8)}" width="3" height="3" '
                           f'fill="{random.choice([CYAN, MAGENTA, YELLOW])}" opacity=".8"/>')
        x += bw + random.randint(2, 10)
    b = [backdrop(W, H, 99, 50), "".join(sky), grid_floor(W, 170, H - 170, VIOLET),
         f'<text x="{W / 2}" y="54" font-family="{SANS}" font-size="20" font-style="italic" fill="#ffffff" text-anchor="middle" filter="url(#glow)">'
         f'“We came all this way to explore the Moon, and the most important thing is that we discovered the Earth.”</text>',
         f'<text x="{W / 2}" y="84" font-family="{MONO}" font-size="12" letter-spacing="4" fill="{MAGENTA}" text-anchor="middle">BILL ANDERS · APOLLO 8</text>']
    return svg(W, H, "We came all this way to explore the Moon, and the most important thing is that we discovered the Earth. Bill Anders, Apollo 8.", "".join(b))


def write(path, text):
    open(os.path.join(out, path), "w", encoding="utf-8").write(text)


write("hero.svg", hero())
write("name.svg", name())
write("header-pinned.svg", header("PINNED_REPOS", "06", CYAN))
write("header-tools.svg", header("TOOLS", "STACK", MAGENTA))
write("header-links.svg", header("PROFILES", "05", YELLOW))
for i, p in enumerate(PINS):
    write(f"pins/{i + 1}.svg", pin(i, *p))
write("tools.svg", tools())
for key, label, col in LINKS:
    write(f"links/{key}.svg", link(key, label, col))
write("footer.svg", footer())
print("ok")
