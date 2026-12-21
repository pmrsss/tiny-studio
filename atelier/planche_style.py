"""Planche d'essai du style doux (21 décembre 2026) : l'enfilade redessinée en code d'après l'image ChatGPT
que Pauline a générée, posée à côté de la référence et de l'enfilade de la planche des inspirations, sur
des écrans d'iPhone de 393 points.

Usage, depuis maquette/ : python3 atelier/planche_style.py ../planches/style-doux.html
"""
import re
import sys

import genere_piece
import inspirations as I
import style_doux

pdd = genere_piece.piece_par_defaut
MUR = "#F5EFE6"
PARQUET_CHENE = ("#E6CCA4", "#DFC398", "#ECD5B1", "#CDAC7E", "#D9BA8C")
QUI = dict(dressing_ouvert="dressing", commode_metal="deco", biblio_colonne="bibliotheque",
           coiffeuse="coiffeuse", coffre_malle="coffre", carton_a_ranger="ranger")


def murs():
    out = pdd.pan_g(0, pdd.D, 0, pdd.H_MUR, MUR) + pdd.pan_d(0, pdd.W, 0, pdd.H_MUR, MUR)
    return "", out + pdd.plinthes("#EEE5D6", "#FFFFFF")


def vitrine(dessin, cadre, taille, place="commode_metal"):
    """La pièce avec un seul meuble, posé à `place`, recadrée sur lui à une taille fixe."""
    gardes = {n: getattr(pdd, n) for n in QUI}
    for n in QUI:
        setattr(pdd, n, lambda meuble, badge: "")
    setattr(pdd, place, dessin)
    svg = genere_piece.dessine_svg()
    for n, f in gardes.items():
        setattr(pdd, n, f)
    x0, x1, y0, y1, *zz = cadre
    z0, zh = (0, zz[0]) if len(zz) == 1 else zz
    pts = [genere_piece.p(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, zh)]
    cx = (min(a for a, _ in pts) + max(a for a, _ in pts)) / 2
    cy = (min(b for _, b in pts) + max(b for _, b in pts)) / 2
    w, h = taille, taille * 480 / 393
    return re.sub(r'viewBox="[^"]*"', f'viewBox="{cx - w / 2:.0f} {cy - h / 2:.0f} {w:.0f} {h:.0f}"', svg, count=1)


pdd.murs = murs
pdd.MOBILIER = dict(parquet=PARQUET_CHENE, gauche=I.NOYER, droite=I.NOYER, coffre=I.NOYER, pieds=I.NOYER)
genere_piece.badge = lambda *a: ""
cadre = (2.75, 5.25, 0.05, 1.25, 2.6)

cartes = [
    ("De près", "Les dos des livres lisses, le pied de lampe chromé, des encoches droites, une arête plus douce, sans bol.",
     vitrine(style_doux.enfilade_douce, cadre, 120)),
    ("Dans la pièce", "À l’échelle de la pièce, contre le mur, sous la fenêtre.", vitrine(style_doux.enfilade_douce, cadre, 215)),
]
D = style_doux.dressing_doux
cadre_dressing = (0, 1.3, 0.7, 3.6, 0, 5.3)
dressing = [
    ("De près", "La commode de la variante A, en crème : six tiroirs à gorge droite, des arêtes rondes, une arête du haut roulée, un socle en retrait.",
     vitrine(D, (0, 1.3, 0.7, 3.6, 0, 1.7), 125, "dressing_ouvert")),
    ("Les vêtements", "De l’avant vers le fond : la robe noire, le t-shirt blanc, la veste en jean coupe cuir, le gilet beige, le pull marron, le trench.",
     vitrine(D, (0.1, 1.2, 0.8, 3.5, 2.0, 4.8), 120, "dressing_ouvert")),
    ("En entier", "La tringle chromée au mur, ses deux bras recourbés, les vêtements jusqu’au plateau.", vitrine(D, cadre_dressing, 190, "dressing_ouvert")),
]
B = style_doux.bibliotheque_douce


def avec_livres(cle):
    def dessin(meuble, badge):
        style_doux.CHOIX_LIVRES[0] = cle
        return B(meuble, badge)
    return dessin


cadre_haut = (0, 1.0, 3.9, 5.5, 2.6, 5.4)
biblio = [
    ("De près", "La machine centrée, le porte-filtre enclenché, son manche dans le sens de la grille, la grille fixée dans la machine.",
     vitrine(avec_livres("appartement"), (0, 1.0, 3.9, 5.5, 0.6, 3.2), 125, "biblio_colonne")),
    ("Les livres et le teckel", "Les tons de l’appartement pour les livres. Le cadre en chrome, debout au milieu de la tablette, tenu par un pied au dos.",
     vitrine(avec_livres("appartement"), cadre_haut, 125, "biblio_colonne")),
    ("En entier", "Les tablettes d’un crème plus clair que le mur, la machine à café sur le bas de noyer.",
     vitrine(avec_livres("appartement"), (0, 1.0, 3.9, 5.5, 0, 5.4), 200, "biblio_colonne")),
]
C = style_doux.coiffeuse_douce
coiffeuse = [
    ("De près", "La console en noyer fixée au mur, deux tiroirs à gorge droite, le vase blanc et ses tulipes bordeaux, le tabouret rouge devant.",
     vitrine(C, (0.05, 2.0, 5.56, 7.6, 0.4, 3.9), 150, "coiffeuse")),
    ("En entier", "Le grand miroir debout derrière la console, aux angles ronds, cerclé de chrome.",
     vitrine(C, (0.05, 2.0, 5.56, 7.98, 0, 5.8), 210, "coiffeuse")),
]
def avec_malle(cle):
    def dessin(meuble, badge):
        style_doux.CHOIX_MALLE[0] = cle
        return style_doux.malle_douce(meuble, badge)
    return dessin


cadre_malle = (5.9, 7.6, 0.3, 1.5, 0, 1.0)
malle = [
    ("De près", "Un corps tressé aux angles ronds, un couvercle bordé de cuir, deux sangles caramel à boucle chromée.",
     vitrine(avec_malle("osier"), cadre_malle, 92, "coffre_malle")),
    ("Dans la pièce", "Contre le mur de droite, à l’échelle de la pièce.",
     vitrine(avec_malle("osier"), (5.3, 8.0, 0, 2.0, 0, 2.2), 190, "coffre_malle")),
]
carton = [
    ("De près", "Le kraft d’aujourd’hui, des angles à peine arrondis, le ruban crème qui ferme les rabats, une étiquette, une poignée découpée.",
     vitrine(style_doux.carton_doux, (3.4, 4.7, 3.5, 4.6, 0, 1.1), 90, "carton_a_ranger")),
    ("Dans la pièce", "Posé au sol, au milieu : ce qui n’a pas encore de meuble.",
     vitrine(style_doux.carton_doux, (2.4, 5.7, 2.5, 5.6, 0, 1.6), 200, "carton_a_ranger")),
]
carte = lambda t, x, c: f'<div class="variante"><h3>{t}</h3><p>{x}</p><div class="ecran" data-moment="jour"><div class="cadre">{c}</div></div></div>'
blocs = "".join(carte(*c) for c in cartes)
blocs_dressing = "".join(carte(*c) for c in dressing)
blocs_biblio = "".join(carte(*c) for c in biblio)
blocs_coiffeuse = "".join(carte(*c) for c in coiffeuse)
blocs_malle = "".join(carte(*c) for c in malle)
blocs_carton = "".join(carte(*c) for c in carton)

open(sys.argv[1], "w", encoding="utf-8").write(f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Tiny Studio · le style doux</title>
  <link rel="stylesheet" href="../maquette/style.css">
  <style>
    /* Généré par atelier/planche_style.py */
    @font-face {{ font-family: Fredoka; src: url("../ios/TinyStudio/Polices/Fredoka.ttf"); font-weight: 300 700; }}
    @font-face {{ font-family: Nunito; src: url("../ios/TinyStudio/Polices/Nunito.ttf"); font-weight: 200 1000; }}
    body {{ display: block; background: #F3EADF; }}
    main {{ max-width: 860px; margin: 0 auto; padding: 40px 20px 80px; }}
    h1 {{ font: 700 32px/1.15 Fredoka, sans-serif; margin: 0 0 12px; }}
    h2 {{ font: 700 24px/1.2 Fredoka, sans-serif; margin: 40px 0 8px; }}
    h3 {{ font: 700 19px/1.25 Fredoka, sans-serif; margin: 0 0 8px; }}
    p {{ margin: 0; color: #85674F; }}
    .rangee {{ display: flex; flex-wrap: wrap; gap: 28px 20px; justify-content: center; margin-top: 28px; }}
    .variante {{ width: 393px; max-width: 100%; display: flex; flex-direction: column; gap: 12px; }}
    .variante > p {{ min-height: 44px; }}
    .ecran {{ width: 393px; max-width: 100%; aspect-ratio: 393 / 480; border-radius: 36px; background: #F3EADF;
             box-shadow: 0 0 0 1.5px #EAD8C6, 0 12px 28px rgba(74, 51, 40, 0.12); overflow: hidden; }}
    .cadre, .cadre .studio {{ width: 100%; height: 100%; display: block; filter: none; }}
  </style>
</head>
<body>
<main>
  <h1>Le style doux, meuble par meuble</h1>
  <h2>Le carton « À ranger »</h2>
  <p>Le kraft, un carton qu’on reconnaît au premier coup d’œil. Validé le 21 décembre.</p>
  <div class="rangee">{blocs_carton}</div>
  <h2>La malle</h2>
  <p>La malle en osier, plus légère que la malle pleine. Validée le 21 décembre.</p>
  <div class="rangee">{blocs_malle}</div>
  <h2>La coiffeuse</h2>
  <p>Le grand miroir, le tabouret rouge et les tulipes bordeaux. Validée le 21 décembre.</p>
  <div class="rangee">{blocs_coiffeuse}</div>
  <h2>La bibliothèque</h2>
  <p>La variante B, les tablettes flottantes. Validée le 21 décembre.</p>
  <div class="rangee">{blocs_biblio}</div>
  <h2>Le dressing</h2>
  <p>La variante A, en crème. Validé le 21 décembre.</p>
  <div class="rangee">{blocs_dressing}</div>
  <h2>L’enfilade</h2>
  <p>La lampe globe et deux livres, un plateau qui rejoint le corps sans cran. Validée le 21 décembre.</p>
  <div class="rangee">{blocs}</div>
</main>
</body>
</html>
""".replace("valider ;", "valider\u00a0;"))
print("ok")
