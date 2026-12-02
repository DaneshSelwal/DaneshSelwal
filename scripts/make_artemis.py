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
    """Top banner: the Artemis II crew rebuilt block by block, with the Moon and Orion's path."""
    from PIL import Image
    N, B = 96, 5                      # 96 x 96 blocks of 5 px = 480 px
    im = Image.open(os.path.join(HERE, "data", "artemis2-crew.jpg")).convert("RGB")
    q = im.resize((N, N), Image.LANCZOS).quantize(colors=44, method=Image.Quantize.MEDIANCUT,
                                                   dither=Image.Dither.NONE).convert("RGB")
    px = q.load()
    rows = []
    for y in range(N):
        x = 0
        while x < N:
            c, x0 = px[x, y], x
            while x < N and px[x, y] == c:
                x += 1
            rows.append(f'<rect x="{x0 * B}" y="{y * B}" width="{(x - x0) * B}" height="{B}" fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}"/>')

    W, H = 1200, 560
    S, PX, PY = N * B, 40, 40
    # "build" animation: blocks stack up row by row from the bottom, hold, repeat
    dur, build = 16, 4.5
    vals = [f"{(N - i) * B}" for i in range(N + 1)] + ["0", f"{S}"]
    kts = [f"{build * i / N / dur:.4f}" for i in range(N + 1)] + [f"{(dur - .6) / dur:.4f}", "1"]
    anim = f'calcMode="discrete" values="{";".join(vals)}" keyTimes="{";".join(kts)}" dur="{dur}s" repeatCount="indefinite"'
    bevel = (f'<pattern id="bevel" width="{B}" height="{B}" patternUnits="userSpaceOnUse">'
             f'<path d="M0,0 H{B} V1 H1 V{B} H0z" fill="#fff" opacity=".16"/>'
             f'<path d="M{B},0 V{B} H0 V{B - 1} H{B - 1} V0z" fill="#000" opacity=".26"/></pattern>')

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="Artemis II tribute: the crew portrait of Reid Wiseman, Victor Glover, Christina Koch and Jeremy Hansen '
         f'rebuilt block by block, beside the Moon and Orion\'s free-return path.">']
    s.append(f'''<defs>{GLOW}{body_defs()}{bevel}
<clipPath id="build"><rect x="0" y="0" width="{S}" height="{S}"><animate attributeName="y" {anim}/></rect></clipPath>
<radialGradient id="bg" cx=".75" cy=".25" r="1.1"><stop offset="0" stop-color="#0f2f5c"/><stop offset=".55" stop-color="{SPACE1}"/><stop offset="1" stop-color="{SPACE0}"/></radialGradient>
<linearGradient id="word" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".6" stop-color="#ffd9bd"/><stop offset="1" stop-color="{ORANGE}"/></linearGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath></defs>''')
    s.append('<g clip-path="url(#card)">')
    s.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
    s.append(f'<g filter="url(#haze)"><ellipse cx="1000" cy="90" rx="240" ry="120" fill="#2a6fd6" opacity=".28"/>'
             f'<ellipse cx="760" cy="520" rx="300" ry="70" fill="{ORANGE}" opacity=".14"/></g>')
    s.append(stars(W, H, 190, 17, x0=PX + S))
    # the Moon rising from the top-right corner, with Orion looping round its far side
    mx, my, mr = 1128, 58, 46
    s.append(f'<circle cx="{mx}" cy="{my}" r="{mr * 1.35:.0f}" fill="#ffffff" opacity=".05"/>' + moon(mx, my, mr))
    loop = (f"M{mx - 150},{my + 30} C{mx - 120},{my - 60} {mx + 40},{my - 70} {mx + 62},{my - 10} "
            f"C{mx + 80},{my + 40} {mx + 20},{my + 75} {mx - 40},{my + 62} "
            f"C{mx - 90},{my + 52} {mx - 160},{my + 80} {mx - 150},{my + 30}")
    s.append(f'<path d="{loop}" fill="none" stroke="url(#traj)" stroke-width="1.6" stroke-dasharray="5 6" opacity=".75">'
             f'<animate attributeName="stroke-dashoffset" values="0;-110" dur="4s" repeatCount="indefinite"/></path>')
    s.append(f'<g filter="url(#glow)"><g>{orion(1.4)}<animateMotion dur="12s" repeatCount="indefinite" rotate="auto" path="{loop}"/></g></g>')

    # pixel crew
    s.append(f'<g transform="translate({PX} {PY})">'
             f'<rect x="-10" y="-10" width="{S + 20}" height="{S + 20}" rx="10" fill="#000" opacity=".35"/>'
             f'<g clip-path="url(#build)">{"".join(rows)}<rect width="{S}" height="{S}" fill="url(#bevel)"/></g>'
             f'<rect x="-4" y="0" width="{S + 8}" height="3" fill="{ORANGE}" filter="url(#glow)"><animate attributeName="y" {anim}/>'
             f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{build / dur:.4f};{(build + .3) / dur:.4f};1" dur="{dur}s" repeatCount="indefinite"/></rect>'
             f'<g fill="none" stroke="{ORANGE}" stroke-width="2.5">'
             f'<path d="M-14,22 V-14 H22"/><path d="M{S - 22},-14 H{S + 14} V22"/>'
             f'<path d="M-14,{S - 22} V{S + 14} H22"/><path d="M{S - 22},{S + 14} H{S + 14} V{S - 22}"/></g>'
             f'<text x="0" y="{S + 34}" font-family="{MONO}" font-size="11" letter-spacing="1.6" fill="{SOFT}">'
             f'CREW PORTRAIT · REBUILT IN {N}×{N} BLOCKS</text></g>')

    # mission panel
    tx = PX + S + 60
    s.append(f'<g font-family="{SANS}">')
    s.append(f'<g font-family="{MONO}" font-size="12.5" letter-spacing="1.4">'
             f'<rect x="{tx}" y="64" width="300" height="28" rx="14" fill="{ORANGE}" fill-opacity=".12" stroke="{ORANGE}" stroke-opacity=".75"/>'
             f'<circle cx="{tx + 18}" cy="78" r="4.5" fill="{GREEN}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
             f'<text x="{tx + 32}" y="82.5" fill="{INK}">CREWED LUNAR FLYBY · ORION</text></g>')
    s.append(f'<text x="{tx - 4}" y="184" font-size="88" font-weight="900" letter-spacing="-2" fill="url(#word)" filter="url(#glow)">ARTEMIS II</text>')
    s.append(f'<rect x="{tx}" y="204" width="90" height="5" rx="2" fill="{ORANGE}"/><rect x="{tx + 96}" y="204" width="40" height="5" rx="2" fill="{BLUE}"/>'
             f'<rect x="{tx + 142}" y="204" width="16" height="5" rx="2" fill="{RED}"/>')
    s.append(f'<text x="{tx}" y="246" font-size="20" fill="{INK}" opacity=".94">Four astronauts, around the Moon and home.</text>')
    s.append(f'<text x="{tx}" y="272" font-size="15" fill="{SOFT}">The first crew to fly to the Moon since Apollo 17 in 1972.</text>')
    crew = [("Reid Wiseman", "COMMANDER"), ("Victor Glover", "PILOT"),
            ("Christina Koch", "MISSION SPECIALIST"), ("Jeremy Hansen", "MISSION SPECIALIST · CSA")]
    for i, (name, role) in enumerate(crew):
        x, y = tx + (i % 2) * 272, 304 + (i // 2) * 68
        s.append(f'<rect x="{x}" y="{y}" width="260" height="56" rx="10" fill="#ffffff" fill-opacity=".045" stroke="{BLUE}" stroke-opacity=".35"/>'
                 f'<rect x="{x}" y="{y}" width="5" height="56" rx="2" fill="{ORANGE}"/>'
                 f'<text x="{x + 18}" y="{y + 25}" font-size="17" font-weight="700" fill="{INK}">{name}</text>'
                 f'<text x="{x + 18}" y="{y + 44}" font-family="{MONO}" font-size="10.5" letter-spacing="1.2" fill="{ORANGE2}">{role}</text>')
    s.append(f'<text x="{tx}" y="470" font-size="15" fill="{INK}" opacity=".9">They flew on engineering margins of safety.</text>'
             f'<text x="{tx}" y="494" font-size="15" fill="{INK}" opacity=".9">I build AI that <tspan fill="{ORANGE2}" font-weight="700">reports its margins too.</tspan></text>')
    s.append(f'<text x="{tx}" y="{PY + S + 34}" font-family="{MONO}" font-size="11" letter-spacing="1.6" fill="{ORANGE2}">'
             f'LAUNCH ✓  TLI ✓  LUNAR FLYBY ✓  SPLASHDOWN ✓</text>')
    s.append('</g></g>')
    s.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="{ORANGE}" stroke-opacity=".45"/>')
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
