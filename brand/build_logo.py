#!/usr/bin/env python3
"""Gera o logo da EmQube em SVG (símbolo M³ + lettering).

Uso: python3 brand/build_logo.py   (requer: pip install fonttools brotli)

As cores ficam só em PALETTES: para testar outra paleta, edite ali e rode de novo.
O lettering usa a Russo One (SIL OFL 1.1, uso comercial livre) convertida em
contornos: o SVG final não depende de a fonte estar instalada.
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "docs" / "assets" / "logo"
FONT = ROOT / "fonts" / "RussoOne-Regular.woff2"

# Paleta provisória (marinho + âmbar). "dark" é para fundos escuros.
PALETTES = {
    "light": {"ink": "#0c1631", "band1": "#fbefd2", "band2": "#f0ae1c",
              "top": ["#fdf3dc", "#f8d77f", "#f0ae1c", "#c98510"],
              "accent": "#f0ae1c", "grid": "#0c1631"},
    "dark":  {"ink": "#26365f", "band1": "#fbefd2", "band2": "#f0ae1c",
              "top": ["#fdf3dc", "#f8d77f", "#f0ae1c", "#c98510"],
              "accent": "#f0ae1c", "grid": "#000000", "text": "#f4f1ea"},
}

BAR = (0.40, 0.62, 0.20, 0.86)  # x0, y0, largura, x1 (frações do O)
C, S = 0.8660254, 0.5   # cos 30°, sin 30°
N = 16                   # células por face

def face(inner, matrix):
    return f'<g transform="matrix({matrix})">{inner}</g>'

def side_pattern(p):
    # Faixas em "Γ" (canto no alto da borda externa). Lado a lado, as duas faces formam os Ms encaixados.
    # Faixa externa: "Γ" (as duas faces juntas formam o M de fora, com o V na aresta da frente).
    # Faixa interna: "Π" (perna na borda externa e perna na aresta da frente: as duas faces
    # juntas formam o M de dentro, com a perna do meio larga).
    return (f'<rect width="{N}" height="{N}" fill="{p["ink"]}"/>'
            f'<path d="M2 2H{N}V4H4V{N}H2Z" fill="{p["band1"]}"/>'
            f'<path d="M6 6H{N}V{N}H{N-2}V8H8V{N}H6Z" fill="{p["band2"]}"/>')

def top_pattern(p):
    t = p["top"]; h = N / len(t)
    return "".join(f'<rect y="{i*h}" width="{N}" height="{h}" fill="{c}"/>' for i, c in enumerate(t))

def grid_lines(p):
    d = "".join(f"M{i} 0V{N}M0 {i}H{N}" for i in range(1, N))
    return f'<path d="{d}" stroke="{p["grid"]}" stroke-opacity=".18" stroke-width=".07" fill="none"/>'

def mark(p, grid=False):
    """Cubo isométrico. Caixa: largura 2·N·cos30, altura 2·N."""
    g = grid_lines(p) if grid else ""
    w = N * C
    left = face(side_pattern(p) + g, f"{C} {S} 0 1 0 {N*S}")
    right = face(f'<g transform="translate({N} 0) scale(-1 1)">{side_pattern(p)}</g>' + g,
                 f"{C} {-S} 0 1 {w} {N}")
    top = face(top_pattern(p) + g, f"{C} {-S} {C} {S} 0 {N*S}")
    return top + left + right, 2 * w, 2 * N

def wordmark(p, cap_h, color, uid):
    font = TTFont(FONT)
    cmap, gs, hmtx = font.getBestCmap(), font.getGlyphSet(), font["hmtx"]
    s = cap_h / font["OS/2"].sCapHeight
    x, parts, o_box = 0.0, [], None
    for ch in "EmOube":
        gname = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        gs[gname].draw(TransformPen(pen, (s, 0, 0, -s, x, cap_h)))
        if ch == "O":
            o_box = (x, gname); o_path = pen.getCommands()
        else:
            parts.append(pen.getCommands())
        x += hmtx[gname][0] * s
    ox, _ = o_box
    ow = hmtx[cmap[ord("O")]][0] * s
    # Rabo do Q: barra inclinada no acento, cruzando o canto inferior direito do O.
    bar = [(ox + ow*BAR[0], cap_h*BAR[1]), (ox + ow*(BAR[0]+BAR[2]), cap_h*BAR[1]), (ox + ow*(BAR[3]+BAR[2]), cap_h*1.18), (ox + ow*BAR[3], cap_h*1.18)]
    bar_d = "M" + "L".join(f"{a:.2f} {b:.2f}" for a, b in bar) + "Z"
    gap = cap_h * .07
    mx, my, mw_, mh_ = -cap_h, -cap_h, x + 2 * cap_h, cap_h * 3.5
    mask = (f'<mask id="q{uid}" maskUnits="userSpaceOnUse" x="{mx:.2f}" y="{my:.2f}" width="{mw_:.2f}" height="{mh_:.2f}">'
            f'<rect x="{mx:.2f}" y="{my:.2f}" width="{mw_:.2f}" height="{mh_:.2f}" fill="#fff"/>'
            f'<path d="{bar_d}" stroke="#000" stroke-width="{gap*2:.2f}" stroke-linejoin="round" fill="#000"/></mask>')
    body = (f'<path d="{" ".join(parts)}" fill="{color}"/>'
            f'<path d="{o_path}" fill="{color}" mask="url(#q{uid})"/>'
            f'<path d="{bar_d}" fill="{p["accent"]}"/>')
    return mask, body, x, cap_h * 1.16

def svg(w, h, defs, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" role="img" aria-label="{title}">'
            f'<title>{title}</title><defs>{defs}</defs>{body}</svg>\n')

def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, pal in PALETTES.items():
        sfx = "" if name == "light" else "-dark"
        for grid in (False, True):
            m, mw, mh = mark(pal, grid)
            (OUT / f"emqube-mark{'-grid' if grid else ''}{sfx}.svg").write_text(svg(mw, mh, "", m, "EmQube"))
        # Lockup horizontal: lettering com altura de maiúscula = 40% da altura do cubo, centrado nas faces.
        m, mw, mh = mark(pal, False)
        cap = mh * .40
        defs, word, ww, wh = wordmark(pal, cap, pal.get("text", pal["ink"]), sfx or "l")
        gap = mw * .28
        ty = mh * .5 + 1.0 - cap / 2
        body = f'{m}<g transform="translate({mw+gap:.2f} {ty:.2f})">{word}</g>'
        (OUT / f"emqube-logo{sfx}.svg").write_text(svg(mw + gap + ww, mh, defs, body, "EmQube"))
    # Favicon: símbolo liso numa caixa quadrada.
    m, mw, mh = mark(PALETTES["light"], False)
    pad = (mh - mw) / 2
    (ROOT.parent / "docs" / "favicon.svg").write_text(svg(mh, mh, "", f'<g transform="translate({pad:.2f} 0)">{m}</g>', "EmQube"))

if __name__ == "__main__":
    build()
    print("ok:", sorted(p.name for p in OUT.iterdir()))
