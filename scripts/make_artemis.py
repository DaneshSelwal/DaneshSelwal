"""Generate the Artemis II profile banner.

    python3 scripts/make_artemis.py assets

Writes hero.svg: a block-by-block (voxel style) rebuild of the Artemis II crew
portrait in scripts/data/artemis2-crew.jpg and needs Pillow.
"""
import os, sys

out = sys.argv[1] if len(sys.argv) > 1 else "assets"
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(out, exist_ok=True)

SPACE0 = "#02040a"
ORANGE = "#ff6b1a"   # Orion crew-suit orange
INK, SOFT = "#f3f6ff", "#9fb3d1"
SANS = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"


def hero():
    """Top banner: the Artemis II crew, cropped to their faces and rebuilt in blocks, full width."""
    from PIL import Image
    W, H, B = 1200, 704, 8            # 150 x 88 blocks of 8 px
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
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset=".8" stop-color="{SPACE0}" stop-opacity="0"/>
<stop offset=".91" stop-color="{SPACE0}" stop-opacity=".8"/><stop offset="1" stop-color="{SPACE0}" stop-opacity=".95"/></linearGradient>
<linearGradient id="top" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SPACE0}" stop-opacity=".55"/>
<stop offset=".18" stop-color="{SPACE0}" stop-opacity="0"/></linearGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>''')
    s.append(f'<g clip-path="url(#card)">{"".join(blocks)}'
             f'<rect width="{W}" height="{H}" fill="url(#bevel)"/>'
             f'<rect width="{W}" height="{H}" fill="url(#top)"/><rect width="{W}" height="{H}" fill="url(#fade)"/></g>')
    # quiet, classic type
    s.append(f'<text x="44" y="42" font-family="{SANS}" font-size="12" letter-spacing="4" fill="{INK}" opacity=".8">'
             f'CREWED LUNAR FLYBY</text>')
    s.append(f'<text x="44" y="{H - 76}" font-family="{SERIF}" font-size="64" letter-spacing="10" fill="#ffffff">ARTEMIS II</text>')
    s.append(f'<rect x="46" y="{H - 58}" width="56" height="2" fill="{ORANGE}"/>')
    s.append(f'<text x="46" y="{H - 30}" font-family="{SANS}" font-size="14" letter-spacing="3" fill="{INK}" opacity=".85">'
             f'WISEMAN  ·  GLOVER  ·  KOCH  ·  HANSEN</text>')
    s.append(f'<text x="{W - 44}" y="{H - 30}" font-family="{SERIF}" font-size="16" font-style="italic" fill="{INK}" opacity=".8" '
             f'text-anchor="end">“We leave as we came and, God willing, as we shall return, with peace and hope for all mankind.”</text>'
             f'<text x="{W - 44}" y="{H - 54}" font-family="{SANS}" font-size="11" letter-spacing="3" fill="{SOFT}" '
             f'text-anchor="end">GENE CERNAN · APOLLO 17</text>')
    s.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="#ffffff" stroke-opacity=".18"/>')
    s.append('</svg>')
    return "\n".join(s)


open(os.path.join(out, "hero.svg"), "w", encoding="utf-8").write(hero())
print("ok")
