"""Generate the Artemis II themed profile graphics (animated SVG, no external assets).

    python3 scripts/make_artemis.py assets

Writes hero.svg, banner.svg, header-<id>.svg and footer.svg.
hero.svg is a block-by-block (voxel style) rebuild of the Artemis II crew
portrait in scripts/data/artemis2-crew.jpg and needs Pillow.
"""
import os, random, sys

out = sys.argv[1] if len(sys.argv) > 1 else "assets"
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(out, exist_ok=True)

SPACE0, SPACE1, NAVY = "#02040a", "#081a33", "#0b2447"
ORANGE, ORANGE2 = "#ff6b1a", "#ffa04d"   # Orion crew-suit orange
BLUE, RED = "#4fa3ff", "#ff3b3b"
MOON, INK, SOFT = "#c9ccd3", "#f3f6ff", "#9fb3d1"
GREEN = "#5dffa8"
SANS = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"

GLOW = """<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="haze" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="38"/></filter>"""


def stars(w, h, n, seed, ymax=None, x0=0):
    random.seed(seed)
    s = []
    for _ in range(n):
        x, y = random.uniform(x0, w), random.uniform(0, ymax or h)
        r = random.choice([.5, .7, .7, .9, 1.2, 1.5])
        col = random.choice(["#ffffff", "#ffffff", "#ffe9d6", "#d6e8ff"])
        tw = (f'<animate attributeName="opacity" values=".15;1;.15" dur="{random.uniform(2, 6):.1f}s" '
              f'begin="{random.uniform(0, 4):.1f}s" repeatCount="indefinite"/>') if random.random() < .3 else ""
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{col}" opacity="{random.uniform(.3, .9):.2f}">{tw}</circle>')
    return "".join(s)


def body_defs():
    return f"""<radialGradient id="earth" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#7fd0ff"/>
<stop offset=".45" stop-color="#1f6fd1"/><stop offset="1" stop-color="#06204a"/></radialGradient>
<radialGradient id="atmo" cx=".5" cy=".5" r=".5"><stop offset=".78" stop-color="{BLUE}" stop-opacity="0"/>
<stop offset=".88" stop-color="{BLUE}" stop-opacity=".45"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
<radialGradient id="moon" cx=".38" cy=".32" r=".9"><stop offset="0" stop-color="#f4f4f6"/>
<stop offset=".55" stop-color="#a9adb6"/><stop offset="1" stop-color="#3b3f48"/></radialGradient>
<linearGradient id="traj" x1="0" x2="1"><stop offset="0" stop-color="{ORANGE}"/><stop offset=".5" stop-color="#fff"/>
<stop offset="1" stop-color="{BLUE}"/></linearGradient>"""


def earth(cx, cy, r):
    k = r / 60
    return (f'<circle cx="{cx}" cy="{cy}" r="{r * 1.3:.0f}" fill="url(#atmo)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#earth)"/>'
            f'<g fill="#3fbf7f" opacity=".55" transform="translate({cx} {cy}) scale({k:.3f})">'
            f'<path d="M-38,-30 q14,-12 30,-6 q6,10 -6,18 q-10,4 -12,16 q-10,2 -16,-10 q-4,-10 4,-18z"/>'
            f'<path d="M8,4 q16,-6 26,4 q4,14 -8,24 q-12,8 -16,-2 q-6,-14 -2,-26z"/>'
            f'<path d="M20,-40 q10,-4 18,2 q-2,8 -12,8z"/></g>'
            f'<g fill="#fff" opacity=".35" transform="translate({cx} {cy}) scale({k:.3f})">'
            f'<path d="M-50,-8 q20,-6 40,0 q-20,5 -40,0z"/><path d="M-10,30 q24,-6 50,0 q-24,6 -50,0z"/></g>')


def moon(cx, cy, r):
    c = [(-.3, -.25, .22), (.3, .1, .16), (-.05, .4, .13), (.35, -.4, .1), (-.45, .2, .09)]
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#moon)"/>' +
            "".join(f'<circle cx="{cx + dx * r:.1f}" cy="{cy + dy * r:.1f}" r="{rr * r:.1f}" fill="#5d626d" opacity=".45"/>'
                    for dx, dy, rr in c))


def orion(scale=1.0, wings=True):
    """Orion: crew module cone + service module + X-wing solar arrays. Nose points +x."""
    w = (f'<g fill="#1d3b6b" stroke="{BLUE}" stroke-width=".6">'
         f'<path d="M-6,-3 L-14,-15 L-11,-16 L-3,-3z"/><path d="M-6,3 L-14,15 L-11,16 L-3,3z"/></g>') if wings else ""
    return (f'<g transform="scale({scale})">{w}'
            f'<rect x="-9" y="-4" width="8" height="8" rx="1" fill="#e9ecf2"/>'
            f'<rect x="-10" y="-2.4" width="2" height="4.8" fill="#7d8594"/>'
            f'<path d="M-1,-5 L8,-1.6 L8,1.6 L-1,5z" fill="#f6f7fb" stroke="#9aa3b2" stroke-width=".5"/>'
            f'<rect x="-1.3" y="-5" width="1.6" height="10" fill="{ORANGE}"/></g>')


def chip(x, y, label, col, fs=14):
    w = len(label) * fs * .6 + 34
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="32" rx="16" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".75"/>'
            f'<circle cx="{x + 16}" cy="{y + 16}" r="3.5" fill="{col}"/>'
            f'<text x="{x + 27}" y="{y + 21}" font-size="{fs}" font-weight="600" fill="{INK}">{label}</text>'), w


# ------------------------------------------------------------------ banner ---
def banner():
    W, H = 1200, 360
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="Danesh Selwal, Artemis II tribute. Civil engineer building AI that knows when it might be wrong. '
         f'Orion flies home on a predicted path with an uncertainty band.">']
    s.append(f'''<defs>{GLOW}{body_defs()}
<radialGradient id="bg" cx=".72" cy=".45" r="1"><stop offset="0" stop-color="{SPACE1}"/><stop offset="1" stop-color="{SPACE0}"/></radialGradient>
<linearGradient id="name" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#ffe2c8"/><stop offset="1" stop-color="{ORANGE}"/></linearGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>''')
    s.append('<g clip-path="url(#card)">')
    s.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
    s.append(f'<g filter="url(#haze)"><ellipse cx="900" cy="150" rx="260" ry="120" fill="#1d5fd1" opacity=".30"/>'
             f'<ellipse cx="1120" cy="300" rx="180" ry="80" fill="{ORANGE}" opacity=".12"/>'
             f'<ellipse cx="120" cy="40" rx="220" ry="80" fill="#0e3a7a" opacity=".35"/></g>')
    s.append(stars(W, H, 170, 11))

    # flight-dynamics plot: Orion's predicted return path with a widening uncertainty cone,
    # the same idea as my research (a prediction plus an honest range)
    import math
    x0, x1, yb = 690, 1140, 175
    pts = [(x0 + (x1 - x0) * t, yb - 70 * math.sin(math.pi * t * .9) + 40 * t) for t in [i / 40 for i in range(41)]]
    up = " ".join(f"{x:.1f},{y - 6 - 58 * t:.1f}" for (x, y), t in zip(pts, [i / 40 for i in range(41)]))
    lo = " ".join(f"{x:.1f},{y + 6 + 58 * t:.1f}" for (x, y), t in reversed(list(zip(pts, [i / 40 for i in range(41)]))))
    mid = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    s.append(f'<g font-family="{MONO}" font-size="10.5" letter-spacing="1" fill="{SOFT}">'
             + "".join(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{SOFT}" stroke-opacity=".12"/>' for y in range(70, 300, 40))
             + f'<text x="{x0}" y="56" fill="{ORANGE2}">FLIGHT DYNAMICS · PREDICTED PATH ± 95% INTERVAL</text></g>')
    s.append(f'<polygon points="{up} {lo}" fill="{BLUE}" fill-opacity=".16" stroke="{BLUE}" stroke-opacity=".45"/>')
    s.append(f'<path d="{mid}" fill="none" stroke="{ORANGE}" stroke-width="2.4" stroke-dasharray="7 6" filter="url(#glow)">'
             f'<animate attributeName="stroke-dashoffset" values="0;-130" dur="4s" repeatCount="indefinite"/></path>')
    s.append(f'<g filter="url(#glow)"><g>{orion(1.4)}<animateMotion dur="9s" repeatCount="indefinite" rotate="auto" path="{mid}"/></g></g>')
    s.append(moon(x0 - 2, yb + 10, 18))
    s.append(f'<g transform="translate({x1 + 4} {pts[-1][1]:.1f})"><circle r="18" fill="url(#earth)"/><circle r="24" fill="url(#atmo)"/></g>')
    s.append(f'<g font-family="{MONO}" font-size="10.5" letter-spacing="1" fill="{SOFT}">'
             f'<text x="{x0 - 2}" y="{yb + 46}" text-anchor="middle">MOON</text>'
             f'<text x="{x1 + 4}" y="{pts[-1][1] + 44:.0f}" text-anchor="middle">EARTH</text>'
             f'<text x="{(x0 + x1) / 2:.0f}" y="{H - 30}" text-anchor="middle" fill="{ORANGE2}">'
             f'A PREDICTION IS ONLY AS GOOD AS ITS ERROR BARS</text></g>')

    # text block
    s.append(f'<g font-family="{SANS}">')
    s.append(f'<g font-family="{MONO}" font-size="12.5" letter-spacing="1.2">'
             f'<rect x="60" y="34" width="360" height="28" rx="14" fill="{ORANGE}" fill-opacity=".10" stroke="{ORANGE}" stroke-opacity=".7"/>'
             f'<circle cx="78" cy="48" r="4.5" fill="{GREEN}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
             f'<text x="92" y="52.5" fill="{INK}"><tspan font-weight="700">ARTEMIS II</tspan>'
             f'<tspan fill="{SOFT}"> · FLIGHT ENGINEER PROFILE</tspan></text></g>')
    s.append(f'<text x="58" y="140" font-size="66" font-weight="800" fill="url(#name)" filter="url(#glow)">Danesh Selwal</text>')
    s.append(f'<text x="62" y="184" font-size="21" fill="{INK}" opacity=".92">Building AI that knows when it might be wrong,</text>')
    s.append(f'<text x="62" y="212" font-size="21" fill="{INK}" opacity=".92">for <tspan fill="{ORANGE2}" font-weight="700">civil engineering</tspan> '
             f'and beyond <tspan fill="{BLUE}" font-weight="700">☾</tspan></text>')
    x = 62
    for label, col in [("Uncertainty Quantification", ORANGE), ("AI / ML", BLUE), ("Civil Engineering", MOON)]:
        c, w = chip(x, 240, label, col)
        s.append(c)
        x += w + 10
    s.append(f'<text x="62" y="306" font-family="{MONO}" font-size="12" letter-spacing="1" fill="{SOFT}">'
             f'GROUND STATION · TASHKENT, UZBEKISTAN · 41.3°N 69.2°E</text>')
    s.append('</g></g>')
    s.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="{ORANGE}" stroke-opacity=".4"/>')
    s.append('</svg>')
    return "\n".join(s)


# ------------------------------------------------------------ hero banner ---
def hero():
    """Top banner: the Artemis II crew, cropped to their faces and rebuilt in blocks, full width."""
    from PIL import Image
    W, H, B = 1200, 600, 8            # 150 x 75 blocks of 8 px
    cols, rows_n = W // B, H // B
    im = Image.open(os.path.join(HERE, "data", "artemis2-crew.jpg")).convert("RGB")
    crop = im.crop((0, 22, 554, 22 + round(554 * H / W)))          # the band holding all four faces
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
    bevel = (f'<pattern id="bevel" width="{B}" height="{B}" patternUnits="userSpaceOnUse">'
             f'<path d="M0,0 H{B} V1 H1 V{B} H0z" fill="#fff" opacity=".10"/>'
             f'<path d="M{B},0 V{B} H0 V{B - 1} H{B - 1} V0z" fill="#000" opacity=".20"/></pattern>')
    SERIF = "Georgia,'Times New Roman',serif"
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="Artemis II: Reid Wiseman, Victor Glover, Christina Koch and Jeremy Hansen, rebuilt in blocks.">']
    s.append(f'''<defs>{bevel}
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset=".74" stop-color="{SPACE0}" stop-opacity="0"/>
<stop offset=".88" stop-color="{SPACE0}" stop-opacity=".8"/><stop offset="1" stop-color="{SPACE0}" stop-opacity=".95"/></linearGradient>
<linearGradient id="top" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SPACE0}" stop-opacity=".55"/>
<stop offset=".18" stop-color="{SPACE0}" stop-opacity="0"/></linearGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>''')
    s.append(f'<g clip-path="url(#card)">{"".join(blocks)}'
             f'<rect width="{W}" height="{H}" fill="url(#bevel)"/>'
             f'<rect width="{W}" height="{H}" fill="url(#top)"/><rect width="{W}" height="{H}" fill="url(#fade)"/></g>')
    # quiet, classic type
    s.append(f'<text x="44" y="42" font-family="{SANS}" font-size="12" letter-spacing="4" fill="{INK}" opacity=".8">'
             f'CREWED LUNAR FLYBY</text>')
    s.append(f'<text x="{W - 44}" y="42" font-family="{SANS}" font-size="12" letter-spacing="4" fill="{INK}" opacity=".8" '
             f'text-anchor="end">AROUND THE MOON AND HOME</text>')
    s.append(f'<text x="44" y="{H - 76}" font-family="{SERIF}" font-size="64" letter-spacing="10" fill="#ffffff">ARTEMIS II</text>')
    s.append(f'<rect x="46" y="{H - 58}" width="56" height="2" fill="{ORANGE}"/>')
    s.append(f'<text x="46" y="{H - 30}" font-family="{SANS}" font-size="14" letter-spacing="3" fill="{INK}" opacity=".85">'
             f'WISEMAN  ·  GLOVER  ·  KOCH  ·  HANSEN</text>')
    s.append(f'<text x="{W - 44}" y="{H - 30}" font-family="{SERIF}" font-size="16" font-style="italic" fill="{INK}" opacity=".8" '
             f'text-anchor="end">They flew on margins of safety. I build AI that reports its margins too.</text>')
    s.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="#ffffff" stroke-opacity=".18"/>')
    s.append('</svg>')
    return "\n".join(s)


# ---------------------------------------------------------------- headers ---
PHASES = ["LAUNCH", "ASCENT", "TLI", "COAST", "FLYBY", "RETURN", "SPLASHDOWN"]


def header(n, title, col, seed):
    w, h = 900, 64
    tx0, tx1 = 640, 870                     # mission progress track
    step = (tx1 - tx0) / (len(PHASES) - 1)
    dots = []
    for i in range(len(PHASES)):
        x = tx0 + i * step
        if i < n:
            dots.append(f'<circle cx="{x:.1f}" cy="40" r="3.2" fill="{col}"/>')
        elif i == n:
            dots.append(f'<circle cx="{x:.1f}" cy="40" r="6" fill="none" stroke="{col}" stroke-width="1.5">'
                        f'<animate attributeName="r" values="4;9;4" dur="2s" repeatCount="indefinite"/>'
                        f'<animate attributeName="opacity" values="1;0;1" dur="2s" repeatCount="indefinite"/></circle>'
                        f'<circle cx="{x:.1f}" cy="40" r="4" fill="{col}" filter="url(#glow)"/>')
        else:
            dots.append(f'<circle cx="{x:.1f}" cy="40" r="3" fill="none" stroke="{SOFT}" stroke-opacity=".5"/>')
    cur = tx0 + n * step
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">
<defs>{GLOW}<linearGradient id="hb" x1="0" x2="1"><stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="{SPACE0}"/></linearGradient>
<clipPath id="c"><rect width="{w}" height="{h}" rx="14"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#hb)"/>{stars(w, h, 45, seed)}
<rect width="6" height="{h}" fill="{col}"/></g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="{col}" stroke-opacity=".5"/>
<g transform="translate(40 32) rotate(-20)" filter="url(#glow)"><g>{orion(1.15)}
<animateTransform attributeName="transform" type="translate" values="0 0;0 -2;0 0" dur="3s" repeatCount="indefinite"/></g></g>
<text x="74" y="25" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{col}">PHASE {n + 1:02d} · {PHASES[n]}</text>
<text x="74" y="49" font-family="{SANS}" font-size="22" font-weight="800" fill="{INK}">{title}</text>
<line x1="{tx0}" y1="40" x2="{tx1}" y2="40" stroke="{SOFT}" stroke-opacity=".3" stroke-dasharray="2 4"/>
<line x1="{tx0}" y1="40" x2="{cur:.1f}" y2="40" stroke="{col}" stroke-width="2"/>
{"".join(dots)}
<text x="{tx1}" y="22" font-family="{MONO}" font-size="10" letter-spacing="1.5" fill="{SOFT}" text-anchor="end">MISSION PROGRESS {n + 1}/{len(PHASES)}</text>
</svg>'''


# ----------------------------------------------------------------- footer ---
def footer():
    w, h = 900, 200
    chute = lambda dx, rot, c: (f'<g transform="translate({dx} 0) rotate({rot} 0 62)">'
                                f'<path d="M-26,0 Q0,-26 26,0 Q13,-4 0,0 Q-13,-4 -26,0z" fill="{c}"/>'
                                f'<path d="M-26,0 Q0,-26 26,0" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1"/>'
                                f'<path d="M-26,0 L0,62 M26,0 L0,62 M0,0 L0,62" stroke="#fff" stroke-opacity=".45" stroke-width=".7"/></g>')
    waves = "".join(
        f'<path d="M-40,{164 + i * 10} q25,-6 50,0 t50,0 t50,0 t50,0 t50,0 t50,0 t50,0 t50,0 t50,0 t50,0 t50,0 t50,0 t50,0 t50,0 t50,0 t50,0 t50,0 t50,0 t50,0" '
        f'fill="none" stroke="{BLUE}" stroke-opacity="{.5 - i * .12:.2f}" stroke-width="1.5">'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;-100 0" dur="{6 + i * 2}s" repeatCount="indefinite"/></path>'
        for i in range(3))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Splashdown. Thanks for flying along.">
<defs>{GLOW}<clipPath id="c"><rect width="{w}" height="{h}" rx="16"/></clipPath>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SPACE0}"/><stop offset=".6" stop-color="#0b2a55"/><stop offset="1" stop-color="#1a4f8f"/></linearGradient>
<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b3d7a"/><stop offset="1" stop-color="#041a3a"/></linearGradient></defs>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#sky)"/>{stars(w, h, 70, 23, ymax=110)}
<rect y="156" width="{w}" height="{h - 156}" fill="url(#sea)"/>{waves}
<g transform="translate(730 50)"><g>
{chute(-30, -14, ORANGE)}{chute(0, 0, "#f3f6ff")}{chute(30, 14, ORANGE)}
<path d="M-7,62 L7,62 L19,84 L-19,84z" fill="#e9ecf2" stroke="#9aa3b2" stroke-width=".8"/>
<rect x="-20" y="83" width="40" height="5" rx="2" fill="#6b4a2f"/>
<animateTransform attributeName="transform" type="translate" values="0 -6;0 4;0 -6" dur="5s" repeatCount="indefinite"/></g></g></g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="none" stroke="{ORANGE}" stroke-opacity=".4"/>
<text x="48" y="62" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{ORANGE2}">PHASE 07 · SPLASHDOWN · MISSION COMPLETE</text>
<text x="48" y="98" font-family="{SANS}" font-size="26" font-weight="800" fill="{INK}" filter="url(#glow)">Thanks for flying along ☾</text>
<text x="48" y="126" font-family="{SANS}" font-size="14.5" font-style="italic" fill="{SOFT}">built on curiosity, one honest prediction at a time</text>
</svg>'''


HEADERS = [("about", "About me", ORANGE, 1),
           ("explore", "Where AI meets civil engineering", BLUE, 2),
           ("publications", "Publications", "#ffd27a", 7),
           ("current", "Currently working on", GREEN, 5),
           ("pinned", "Pinned projects", ORANGE, 3),
           ("built", "Other things I have built", BLUE, 6),
           ("toolkit", "Toolkit", MOON, 4)]

open(os.path.join(out, "banner.svg"), "w", encoding="utf-8").write(banner())
open(os.path.join(out, "hero.svg"), "w", encoding="utf-8").write(hero())
for n, (key, title, col, seed) in enumerate(HEADERS):
    open(os.path.join(out, f"header-{key}.svg"), "w", encoding="utf-8").write(header(n, title, col, seed))
open(os.path.join(out, "footer.svg"), "w", encoding="utf-8").write(footer())
print("ok")
