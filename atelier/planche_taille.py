"""Planche de la refonte de la pièce, étape 1 : l'agencement en volumes, avant tout dessin.

La pièce d'aujourd'hui (12 × 12) et trois pièces plus petites, chacune à la largeur d'un iPhone (353 points
dans la marge de 20), donc d'autant plus « zoomée » qu'elle est petite. Les meubles gardent leur taille ;
seule la pièce rétrécit. Mêmes repère et projection que piece_par_defaut.py : x longe le mur de droite,
y le mur de gauche, z monte ; une face tournée vers +x reçoit la lumière de la fenêtre.

Usage, depuis maquette/ : python3 atelier/planche_taille.py ../planches/piece-taille.html
"""
import math
import sys

C30 = math.cos(math.radians(30))

# Les teintes : trois tons par volume (dessus, face au soleil +x, face à l'ombre +y)
BOIS = ("#B07B57", "#93603F", "#73472D")
ROTIN = ("#F3D7A4", "#E3BC7E", "#C39A5D")
ORANGE = ("#F7B07F", "#F08A4B", "#D16A2E")
CREME = ("#FBF5EA", "#EADDC2", "#CDBB9C")
VERT = ("#A3C77F", "#8DB46B", "#6F9A55")
CARTON = ("#F0D6A8", "#E4C08A", "#CFA470")

# Un objet : (nom, x0, x1, y0, y1, hauteur, tons). Les emprises d'aujourd'hui viennent de dessine().
AUJOURDHUI = dict(W=12, D=12, H=9, fenetre=(3.8, 6.8), tapis=(2.6, 9.8, 2.9, 9.7), objets=[
    ("Dressing", 0.0, 1.4, 0.68, 3.6, 4.6, BOIS),
    ("Commode", 3.0, 7.6, 0.1, 1.45, 2.4, BOIS),
    ("Bibliothèque", 0.2, 1.3, 4.37, 7.73, 4.8, BOIS),
    ("Fauteuil", 0.35, 1.95, 8.6, 10.6, 2.4, ORANGE),
    ("Table", 0.4, 1.2, 10.85, 11.65, 1.4, CREME),
    ("Coiffeuse", 8.89, 11.71, 0.1, 1.30, 2.4, BOIS),
        ("Miroir", 9.59, 11.01, 0.1, 0.35, 4.3, CREME),
        ("Tabouret", 9.69, 10.91, 1.60, 2.65, 1.5, ORANGE),
    ("Coffre", 10.4, 12.0, 7.65, 10.05, 1.6, ROTIN),
    ("Cactus", 10.4, 11.4, 11.1, 12.0, 2.6, VERT),
    ("Carton", 4.4, 5.6, 4.6, 5.8, 1.2, CARTON),
])

VARIANTES = [
    ("Aujourd’hui · 12 × 12", "Les cinq meubles, le fauteuil, la table, le cactus, avec le carton de L1-01.", AUJOURDHUI),
    ("A · 9 × 9", "Tout reste, plus serré : les meubles paraissent un tiers plus grands.", dict(W=9, D=9, H=7.5, fenetre=(2.2, 5.0), tapis=(2.2, 7.4, 2.4, 7.6), objets=[
        ("Dressing", 0.0, 1.4, 0.5, 3.4, 4.6, BOIS),
        ("Bibliothèque", 0.2, 1.3, 3.9, 7.0, 4.8, BOIS),
        ("Fauteuil", 0.35, 1.95, 7.2, 9.0, 2.4, ORANGE),
        ("Commode", 1.7, 5.5, 0.1, 1.45, 2.4, BOIS),
        ("Coiffeuse", 6.2, 9.0, 0.1, 1.30, 2.4, BOIS),
        ("Miroir", 6.90, 8.30, 0.1, 0.35, 4.3, CREME),
        ("Tabouret", 7.00, 8.20, 1.60, 2.65, 1.5, ORANGE),
        ("Coffre", 7.4, 9.0, 5.8, 8.2, 1.6, ROTIN),
        ("Cactus", 8.1, 9.0, 8.3, 9.0, 2.6, VERT),
        ("Carton", 3.6, 4.8, 3.9, 5.1, 1.2, CARTON),
    ])),
    ("B · 8 × 8", "La table part, le fauteuil se cale au fond : les meubles paraissent moitié plus grands.", dict(W=8, D=8, H=7, fenetre=(2.0, 4.6), tapis=(2.0, 6.6, 2.2, 6.8), objets=[
        ("Dressing", 0.0, 1.4, 0.4, 3.2, 4.6, BOIS),
        ("Bibliothèque", 0.2, 1.3, 3.6, 6.6, 4.8, BOIS),
        ("Fauteuil", 0.35, 1.95, 6.6, 8.0, 2.4, ORANGE),
        ("Commode", 1.5, 5.0, 0.1, 1.45, 2.4, BOIS),
        ("Coiffeuse", 5.4, 8.0, 0.1, 1.30, 2.4, BOIS),
        ("Miroir", 6.10, 7.30, 0.1, 0.35, 4.3, CREME),
        ("Tabouret", 6.20, 7.20, 1.60, 2.60, 1.5, ORANGE),
        ("Coffre", 6.4, 8.0, 5.2, 7.6, 1.6, ROTIN),
        ("Carton", 3.2, 4.4, 3.4, 4.6, 1.2, CARTON),
    ])),
    ("C · 7 × 7", "Un cocon : les cinq meubles et le carton, presque plus de déco. Les meubles paraissent deux tiers plus grands.", dict(W=7, D=7, H=6.5, fenetre=(1.6, 4.0), tapis=(1.8, 5.8, 1.9, 5.9), objets=[
        ("Dressing", 0.0, 1.4, 0.3, 3.0, 4.6, BOIS),
        ("Bibliothèque", 0.2, 1.3, 3.4, 6.4, 4.8, BOIS),
        ("Commode", 1.3, 4.3, 0.1, 1.45, 2.4, BOIS),
        ("Coiffeuse", 4.6, 7.0, 0.1, 1.30, 2.4, BOIS),
        ("Miroir", 5.30, 6.30, 0.1, 0.35, 4.3, CREME),
        ("Tabouret", 5.40, 6.20, 1.60, 2.50, 1.5, ORANGE),
        ("Coffre", 5.6, 7.0, 4.4, 6.6, 1.6, ROTIN),
        ("Carton", 2.8, 4.0, 3.0, 4.2, 1.2, CARTON),
    ])),
]

LARGEUR = 353.0


def svg_piece(v):
    W, D, H = v["W"], v["D"], v["H"]
    # Le socle déborde de 0,5 ; la vue doit tenir dans 353 points de large
    S = LARGEUR / ((W + D + 1.0) * C30)
    ox = (D + 0.5) * C30 * S
    oy = H * S + 4

    def p(x, y, z):
        return (ox + (x - y) * C30 * S, oy + (x + y) * 0.5 * S - z * S)

    def poly(pts, couleur, extra=""):
        return '<polygon points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in (p(*q) for q in pts)) + f'" fill="{couleur}"{extra} />'

    def boite(x0, x1, y0, y1, z0, z1, t):
        haut, soleil, ombre = t
        return (poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], soleil)
                + poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], ombre)
                + poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], haut))

    o = []
    # Le socle, le sol, les murs
    o.append(boite(-0.5, W + 0.5, -0.5, D + 0.5, -0.7, 0, ("#B98A5E", "#9C6B45", "#7E5235")))
    o.append(poly([(0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0)], "#D9B384"))
    o.append(poly([(0, 0, 0), (0, D, 0), (0, D, H), (0, 0, H)], "#F1D3D8"))
    o.append(poly([(0, 0, 0), (W, 0, 0), (W, 0, H), (0, 0, H)], "#FBF4EA"))
    xa, xb = v["fenetre"]
    o.append(poly([(xa, 0, H * 0.4), (xb, 0, H * 0.4), (xb, 0, H * 0.77), (xa, 0, H * 0.77)], "#CFE3EC"))
    tx0, tx1, ty0, ty1 = v["tapis"]
    o.append(poly([(tx0, ty0, 0.01), (tx1, ty0, 0.01), (tx1, ty1, 0.01), (tx0, ty1, 0.01)], "#F3E8D3"))
    # Les objets, du fond vers l'avant (somme des coins)
    for nom, x0, x1, y0, y1, h, t in sorted(v["objets"], key=lambda q: q[2] + q[4]):
        o.append(boite(x0, x1, y0, y1, 0, h, t))
    hauteur = (W + D) * 0.5 * S + H * S + 0.7 * S + 0.5 * S + 8
    return (f'<svg width="{LARGEUR:.0f}" height="{hauteur:.0f}" viewBox="0 0 {LARGEUR:.0f} {hauteur:.0f}" role="img" '
            f'aria-label="Pièce de {W} sur {D} en volumes">' + "".join(o) + "</svg>"), S


def page():
    cartes = []
    reference = None
    for titre, texte, v in VARIANTES:
        svg, S = svg_piece(v)
        reference = reference or S
        zoom = S / reference
        cartes.append(f'<div class="variante"><h3>{titre}</h3><p>{texte}</p><p class="zoom">Échelle × {zoom:.2f}</p>'
                      f'<div class="ecran">{svg}</div></div>')
    return f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Refonte de la pièce · la taille</title>
  <style>
    /* Généré par planche_taille.py (20 décembre 2026) : l'agencement en volumes, avant le dessin */
    @font-face {{ font-family: Fredoka; src: url("../ios/TinyStudio/Polices/Fredoka.ttf"); font-weight: 300 700; }}
    @font-face {{ font-family: Nunito; src: url("../ios/TinyStudio/Polices/Nunito.ttf"); font-weight: 200 1000; }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: #F3EADF; color: #4A3328; font: 600 15px/1.45 Nunito, sans-serif; }}
    main {{ max-width: 1680px; margin: 0 auto; padding: 40px 20px 80px; }}
    h1 {{ font: 700 32px/1.15 Fredoka, sans-serif; margin: 0 0 12px; }}
    h3 {{ font: 700 19px/1.2 Fredoka, sans-serif; margin: 0 0 8px; }}
    p {{ margin: 0; color: #85674F; }}
    .intro {{ max-width: 640px; }}
    .rangee {{ display: flex; flex-wrap: wrap; gap: 28px 20px; justify-content: center; margin-top: 28px; }}
    .variante {{ width: 393px; max-width: 100%; }}
    .variante > p {{ min-height: 44px; }}
    .zoom {{ margin-top: 4px; font-weight: 800; color: #4A3328; min-height: 0 !important; }}
    .ecran {{ margin-top: 12px; width: 393px; height: 560px; border-radius: 36px; background: #F3EADF;
             box-shadow: 0 0 0 1.5px #EAD8C6, 0 12px 28px rgba(74, 51, 40, 0.12); display: flex; align-items: center; justify-content: center; }}
  </style>
</head>
<body>
<main>
  <h1>La pièce plus petite, vue de plus près</h1>
  <p class="intro">L’agencement en volumes, avant tout dessin. Chaque pièce occupe la largeur de l’iPhone ; les meubles gardent leur taille, seule la pièce rétrécit. Les vrais meubles, repensés, viendront une fois la taille choisie.</p>
  <div class="rangee">{''.join(cartes)}</div>
</main>
</body>
</html>
"""


open(sys.argv[1], "w", encoding="utf-8").write(page())
print("ok")
