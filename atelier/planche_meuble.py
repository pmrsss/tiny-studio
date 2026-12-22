"""Planche d'un meuble repensé (refonte de la pièce, décembre 2026) : chaque variante dans la pièce en 8 × 8,
puis vue de près, sur un écran d'iPhone de 393 points. La place des meubles se décide après leur dessin.

Usage, depuis maquette/ : python3 atelier/planche_meuble.py coiffeuse ../planches/coiffeuse.html
"""
import re
import sys

import genere_piece

pdd = genere_piece.piece_par_defaut
COMPTES = dict(dressing=4, bibliotheque=2, deco=3, coiffeuse=1, coffre=2, ranger=5)

# Pour chaque meuble : le réglage qui choisit la variante, le texte de chaque variante, et la boîte
# (x0, x1, y0, y1, z haut) qui cadre la vue de près, dans le repère de la pièce
MEUBLES = dict(
    # La coiffeuse et la bibliothèque, tranchées le 20 décembre 2026 : leurs planches restent, coiffeuse.html et bibliotheque.html
    # Le coffre, retouché par Pauline le même jour : en bordeaux et plus petit ; sa planche reste, coffre.html
    # La commode de la déco, tranchée le même jour : les objets de la photo ; sa planche reste, commode.html
)


def remplis(svg):
    return re.sub(r'data-compte="(\w+)"></text>', lambda m: f'data-compte="{m.group(1)}">{COMPTES.get(m.group(1), 0)}</text>', svg)


def de_pres(svg, cadre):
    x0, x1, y0, y1, zh = cadre
    pts = [genere_piece.p(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0, zh)]
    gx, dx = min(a for a, _ in pts) - 10, max(a for a, _ in pts) + 10
    hy, by = min(b for _, b in pts) - 10, max(b for _, b in pts) + 10
    return re.sub(r'viewBox="[^"]*"', f'viewBox="{gx:.0f} {hy:.0f} {dx - gx:.0f} {by - hy:.0f}"', svg, count=1)


cle, sortie = sys.argv[1], sys.argv[2]
M = MEUBLES[cle]
cartes = []
for v, texte in M["variantes"].items():
    setattr(pdd, M["reglage"], v)
    svg = remplis(genere_piece.dessine_svg())
    cartes.append(f'<div class="variante"><h3>{v}</h3><p>{texte}</p>'
                  f'<div class="ecran" data-moment="jour"><div class="cadre">{svg}</div></div>'
                  f'<div class="ecran pres" data-moment="jour"><div class="cadre">{de_pres(svg, M["cadre"])}</div></div></div>')

open(sortie, "w", encoding="utf-8").write(f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Refonte de la pièce · {M["titre"].lower()}</title>
  <link rel="stylesheet" href="../maquette/style.css">
  <style>
    /* Généré par atelier/planche_meuble.py */
    @font-face {{ font-family: Fredoka; src: url("../ios/TinyStudio/Polices/Fredoka.ttf"); font-weight: 300 700; }}
    @font-face {{ font-family: Nunito; src: url("../ios/TinyStudio/Polices/Nunito.ttf"); font-weight: 200 1000; }}
    body {{ display: block; background: #F3EADF; }}
    main {{ max-width: 860px; margin: 0 auto; padding: 40px 20px 80px; }}
    h1 {{ font: 700 32px/1.15 Fredoka, sans-serif; margin: 0 0 12px; }}
    h3 {{ font: 700 19px/1.2 Fredoka, sans-serif; margin: 0 0 8px; }}
    p {{ margin: 0; color: #85674F; }}
    .variante > p {{ min-height: 44px; margin-bottom: 12px; }}
    .rangee {{ display: flex; flex-wrap: wrap; gap: 28px 20px; justify-content: center; margin-top: 28px; }}
    .variante {{ width: 393px; max-width: 100%; display: flex; flex-direction: column; gap: 20px; }}
    .ecran {{ width: 393px; max-width: 100%; height: 560px; border-radius: 36px; background: #F3EADF;
             box-shadow: 0 0 0 1.5px #EAD8C6, 0 12px 28px rgba(74, 51, 40, 0.12); display: flex; align-items: center; justify-content: center; overflow: hidden; }}
    .cadre {{ width: 93%; }}
    .pres .cadre {{ width: 100%; height: 92%; display: flex; justify-content: center; }}
    .pres .studio {{ filter: none; width: auto; max-width: 92%; height: 100%; }}
  </style>
</head>
<body>
<main>
  <h1>{M["titre"]}</h1>
  <p>{M["intro"]}</p>
  <div class="rangee">{''.join(cartes)}</div>
</main>
</body>
</html>
""")
print("ok")
