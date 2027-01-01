"""Dessine la pièce de Tiny Studio en vue isométrique, en SVG, et l'insère dans la page.

Repère : x va vers la droite le long du mur de droite, y vers la gauche le long du mur de gauche,
z vers le haut. Le mur de gauche est le plan x = 0, le mur de droite le plan y = 0.

Ce fichier pose le socle, le sol et l'épaisseur des murs, les badges et les boutons des meubles ;
la pièce elle-même (murs, mobilier, déco) est dessinée dans piece_par_defaut.py.

Usage : python3 atelier/genere_piece.py studio.html
"""
import math
import sys

import piece_par_defaut
import allege
import style_doux

# Les six meubles en style doux remplacent ceux de piece_par_defaut.py (21 décembre 2026)
style_doux.installe()

S = 30             # pixels par unité
OX, OY = 390, 318  # position à l'écran de l'angle du fond, au sol
C30, S30 = math.cos(math.radians(30)), 0.5
W, D, H = piece_par_defaut.W, piece_par_defaut.D, piece_par_defaut.H_MUR  # 8 × 8 et 7 depuis le 20 décembre 2026 (12 × 12 et 9 avant)


def p(x, y, z):
    return (OX + (x - y) * C30 * S, OY + (x + y) * S30 * S - z * S)


def pts(points):
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in points)


def poly(points3d, classe="", style="", extra=""):
    c = f' class="{classe}"' if classe else ""
    st = f' style="{style}"' if style else ""
    return f'<polygon points="{pts([p(*q) for q in points3d])}"{c}{st}{extra} />'


def ligne(a, b, classe, extra=""):
    (x1, y1), (x2, y2) = p(*a), p(*b)
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="{classe}"{extra} />'


# ---------- Les volumes ----------


def chemin_arrondi(points, r):
    """Le tracé d'un polygone à l'écran, chaque coin remplacé par une courbe de rayon r pixels.
    Le rayon se réduit tout seul sur les côtés courts, pour qu'une planche fine reste une planche."""
    def vers(u, v, dist):
        longueur = math.hypot(v[0] - u[0], v[1] - u[1]) or 1
        t = min(dist, longueur / 2.2) / longueur
        return (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t)
    n, d = len(points), []
    for i in range(n):
        a, b, c = points[i - 1], points[i], points[(i + 1) % n]
        p1, p2 = vers(b, a, r), vers(b, c, r)
        d.append(f"{'M' if i == 0 else 'L'}{p1[0]:.1f} {p1[1]:.1f} Q{b[0]:.1f} {b[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}")
    return " ".join(d) + " Z"


def poly_arrondi(points3d, classe="", style="", r=5):
    c = f' class="{classe}"' if classe else ""
    st = f' style="{style}"' if style else ""
    return f'<path d="{chemin_arrondi([p(*q) for q in points3d], r)}"{c}{st} />'


def boite(x, y, z, dx, dy, dz, reflet=True, bois=None, rond=5):
    """Un volume aux coins arrondis : d'abord sa silhouette, dans la teinte de l'ombre, qui
    comble le petit creux là où les trois faces se rejoignent ; puis la face tournée vers +y
    (éclairée), la face tournée vers +x (à l'ombre) et le dessus, chacune aux coins ronds,
    avec un léger dégradé, et un reflet sur les arêtes du dessus. rond, en pixels : 5 pour un
    meuble, davantage pour ce qui est moelleux (coussin, matelas, oreiller).
    Avec bois=« h » ou « v », les faces reçoivent le veinage du bois."""
    x1, y1, z1 = x + dx, y + dy, z + dz
    face_y = [(x, y1, z), (x1, y1, z), (x1, y1, z1), (x, y1, z1)]
    face_x = [(x1, y, z), (x1, y1, z), (x1, y1, z1), (x1, y, z1)]
    dessus = [(x, y, z1), (x1, y, z1), (x1, y1, z1), (x, y1, z1)]
    silhouette = [(x, y1, z), (x1, y1, z), (x1, y, z), (x1, y, z1), (x, y, z1), (x, y1, z1)]
    r = rond * 0.7
    o = [
        poly_arrondi(silhouette, "v ombre", r=rond),
        poly_arrondi(face_y, "v clair", r=r), poly_arrondi(face_y, "voile-lumiere", r=r),
        poly_arrondi(face_x, "v ombre", r=r), poly_arrondi(face_x, "voile-ombre", r=r),
        poly_arrondi(dessus, "v haut", r=r),
    ]
    if bois:
        o += [poly_arrondi(face, "grain", f"fill: url(#{motif})", r=r) for face, motif in
              ((face_y, f"grain-y-{bois}"), (face_x, f"grain-x-{bois}"), (dessus, "grain-z"))]
    if reflet and dz > 0.05:
        o.append(ligne((x + dx * 0.06, y1, z1), (x1 - dx * 0.06, y1, z1), "arete"))
        o.append(ligne((x1, y + dy * 0.06, z1), (x1, y1 - dy * 0.06, z1), "arete arete-ombre"))
    return "".join(o)


def face_x(xc, points_yz, classe, style=""):
    return poly([(xc, y, z) for y, z in points_yz], classe, style)


def face_y(yc, points_xz, classe, style=""):
    return poly([(x, yc, z) for x, z in points_xz], classe, style)


def teinte(var):
    return f"--c: var(--{var})"


# Dessinés mais pas encore branchés : ni le web ni l'iPhone n'ont de quoi ouvrir le carton « À ranger ». Il
# reste un décor, sans pastille ni clic, tant que sa fonction n'est pas construite (lot 1, L1-01)
A_VENIR = {"ranger"}


def badge(cle, x, y, z):
    if cle in A_VENIR:
        return ""
    sx, sy = p(x, y, z)
    return (f'<g class="badge"><path d="M{sx - 6:.1f} {sy + 10:.1f} L{sx:.1f} {sy + 17:.1f} L{sx + 6:.1f} {sy + 10:.1f} Z" class="badge-pointe" />'
            f'<rect x="{sx - 17:.1f}" y="{sy - 13:.1f}" width="34" height="25" rx="12.5" class="badge-fond" />'
            f'<text x="{sx:.1f}" y="{sy + 5:.1f}" data-compte="{cle}"></text>'
            # La pièce dorée « % », visible quand le meuble contient un article en promotion (19 octobre 2026)
            f'<g class="badge-promo"><circle cx="{sx + 16:.1f}" cy="{sy - 12:.1f}" r="8.5" class="piece-fond" />'
            f'<text x="{sx + 16:.1f}" y="{sy - 8.6:.1f}">%</text></g></g>')


def meuble(cle, contenu):
    if cle in A_VENIR:
        return f'<g class="a-venir">{contenu}</g>'
    return f'<g class="meuble" data-meuble="{cle}" tabindex="0" role="button">{contenu}</g>'


# ---------- La pièce par défaut ----------
# Une seule pièce, sans style au sens d'un thème : la version de départ, dessinée dans piece_par_defaut.py.


def piece():
    """Le socle, le sol et les murs de fond, l'épaisseur des murs, puis la pièce dessinée dans
    piece_par_defaut.py, qui recouvre le sol et les murs."""
    if style_doux.PIECE[0]:
        # En style doux : le socle arrondi, l'épaisseur des murs d'un seul tenant, puis le parquet
        return allege.allege('<g class="coque">' + style_doux.socle_doux() + style_doux.murs_epaisseur() + '</g>' + piece_par_defaut.parquet()
                + piece_par_defaut.dessine(meuble, badge))
    o = [f'<g style="{teinte("socle")}">' + boite(-0.5, -0.5, -0.7, W + 0.5, D + 0.5, 0.7, reflet=False) + "</g>"]
    o.append(poly([(0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0)], "sol"))
    o.append(poly([(0, 0, 0), (0, D, 0), (0, D, H), (0, 0, H)], "mur-g"))
    o.append(poly([(0, 0, 0), (W, 0, 0), (W, 0, H), (0, 0, H)], "mur-d"))
    o.append(piece_par_defaut.parquet())
    o.append(poly([(-0.5, -0.5, H), (W, -0.5, H), (W, 0, H), (0, 0, H), (0, D, H), (-0.5, D, H)], "tranche-haut"))
    o.append(poly([(-0.5, D, 0), (0, D, 0), (0, D, H), (-0.5, D, H)], "tranche-g"))
    o.append(poly([(W, -0.5, 0), (W, 0, 0), (W, 0, H), (W, -0.5, H)], "tranche-d"))
    o.append(piece_par_defaut.dessine(meuble, badge))
    return "".join(o)


# La lumière du soir et de la nuit sur les meubles, la fenêtre et la coque : clarté, sépia, saturation, et
# pour les pastilles leur ombre. Écrite en filtres SVG, parce que Safari n'applique pas les fonctions CSS
# (brightness, sepia) à un morceau de SVG
TEINTES_MOMENT = {
    "soir-objets": (0.93, 0.14, 1.08, False), "nuit-objets": (0.82, 0.28, 1.1, False),
    "nuit-fenetre": (0.82, 0.2, 1.05, False),
    "soir-coque": (0.96, 0.08, 1, False), "nuit-coque": (0.86, 0.12, 1, False),
    "soir-badge": (1.07, 0, 1, True), "nuit-badge": (1.22, 0, 0.95, True),
}


def filtres_moment():
    """Les mêmes calculs que brightness(), sepia() et saturate() en CSS, réunis en une matrice."""
    out = []
    for nom, (clarte, sepia, sat, ombre) in TEINTES_MOMENT.items():
        k = 1 - sepia
        se = [[0.393 + 0.607 * k, 0.769 * (1 - k), 0.189 * (1 - k)],
              [0.349 * (1 - k), 0.686 + 0.314 * k, 0.168 * (1 - k)],
              [0.272 * (1 - k), 0.534 * (1 - k), 0.131 + 0.869 * k]]
        gris = (0.213, 0.715, 0.072)
        sa = [[gris[j] * (1 - sat) + (sat if i == j else 0) for j in range(3)] for i in range(3)]
        m = [[clarte * sum(sa[i][n] * se[n][j] for n in range(3)) for j in range(3)] for i in range(3)]
        valeurs = " ".join(" ".join(f"{v:.4f}" for v in ligne) + " 0 0" for ligne in m) + " 0 0 0 1 0"
        out.append(f'<filter id="teinte-{nom}" x="-0.1" y="-0.1" width="1.2" height="1.3" color-interpolation-filters="sRGB">'
                   f'<feColorMatrix type="matrix" values="{valeurs}" />'
                   + ('<feDropShadow dx="0" dy="3" stdDeviation="0" flood-color="#4A3328" flood-opacity="0.28" />' if ombre else "") + "</filter>")
    return "".join(out)


def dessine_svg():
    """La pièce entière, avec ses définitions."""
    # Le cadre suit la taille de la pièce, à 8 de marge : 660 × 676 à partir de (60, 26) en 12 × 12
    gauche, haut = p(-0.5, D, 0)[0] - 8, p(-0.5, -0.5, H)[1] - 7
    droite, bas = p(W, -0.5, 0)[0] + 8, p(W, D, -0.7)[1] + 3
    return f'''<svg class="studio" viewBox="{gauche:.0f} {haut:.0f} {droite - gauche:.0f} {bas - haut:.0f}" role="group" aria-label="Le studio en vue isométrique, avec ses cinq meubles">
        <defs>
          <linearGradient id="g-lumiere" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.22" /><stop offset="1" stop-color="#FFFFFF" stop-opacity="0" /></linearGradient>
          <linearGradient id="g-ombre" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3B2414" stop-opacity="0" /><stop offset="1" stop-color="#3B2414" stop-opacity="0.18" /></linearGradient>
          <linearGradient id="g-ciel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" class="ciel-haut" /><stop offset="1" class="ciel-bas" /></linearGradient>
          <radialGradient id="g-papier" cx="0.5" cy="0.45" r="0.7"><stop offset="0" stop-color="#FFF1D2" stop-opacity="0.75" /><stop offset="1" stop-color="#FFFFFF" stop-opacity="0" /></radialGradient>
          {filtres_moment()}
        </defs>
        {piece()}
      </svg>'''


SVG = dessine_svg()

if __name__ == "__main__":
    page = open(sys.argv[1], encoding="utf-8").read()
    debut, fin = "<!-- PIECE -->", "<!-- /PIECE -->"
    i, j = page.index(debut) + len(debut), page.index(fin)
    page = page[:i] + "\n      " + SVG + "\n      " + page[j:]
    open(sys.argv[1], "w", encoding="utf-8").write(page)
    print("pièce insérée,", len(SVG), "caractères")
