"""Planche de proposition (20 décembre 2026) : la pièce repensée en designer, trois directions cohérentes
côte à côte, sur un écran d'iPhone de 393 points. Chaque direction est une palette stricte (une base
neutre, une matière secondaire, deux accents répétés) appliquée aux mêmes meubles, avec la même mise en
scène : murs unis, un tapis qui ancre le milieu, une grande plante dans le coin libre.

Elle ne touche pas au générateur : les couleurs sont remplacées le temps du dessin. studio.html ne change pas.

Usage, depuis maquette/ : python3 atelier/planche_proposition.py ../planches/proposition.html
"""
import re
import sys

import famille
import genere_piece

pdd = genere_piece.piece_par_defaut
COMPTES = dict(dressing=4, bibliotheque=2, deco=3, coiffeuse=1, coffre=2, ranger=5)


def bois(haut, face, cote, fond, reflet):
    return dict(haut=haut, face=face, cote=cote, fond=fond, sol=cote, paroi=cote, grain=fond, reflet=reflet)


def laque(haut, face, cote, fond, reflet):
    return dict(haut=haut, face=face, cote=cote, fond=fond, tiroir=haut, reflet=reflet)


CHENE = bois("#E2C196", "#CFA877", "#B48C5C", "#7A5C3B", "#F6E3C6")
NOYER = pdd.NOYER_MOYEN
PARQUET_CHENE = ("#E6CCA4", "#DFC398", "#ECD5B1", "#CDAC7E", "#D9BA8C")
CREME = laque("#FBF5EA", "#EEE3CF", "#D5C5A7", "#A08C6A", "#FFFFFF")

DIRECTIONS = [
    dict(cle="A", nom="Crème et cerise",
         texte="Un studio parisien : murs blancs à moulures, chêne clair, meubles crème. Un seul accent fort, la cerise, répété quatre fois, et le rose en écho.",
         reco=True,
         mur="#F8F2E9", moulures=True, plinthe=("#F1E7D8", "#FFFFFF"), parquet=PARQUET_CHENE, bois=CHENE, coiffeuse=CHENE,
         dressing=CREME, commode=("#D0626F", "#BC4F5D", "#9C3D4B"), malle=("#F4D3D9", "#E9B5BE", "#CF97A3", "#B97D8B", "#FCE6EA"),
         tabouret=("#C85A68", "#AE4755", "#8C3542"), tapis=dict(dessus="#F4EBDB", tranche="#D9C7A8", reflet="#FFFBF2", ombre="#E9DCC4", couture="#BC4F5D"), damier=("#F6EEE0", "#EDC3C8", "#C85A68"),
         nuancier=[("#F8F2E9", "Blanc chaud"), ("#E2C196", "Chêne clair"), ("#EEE3CF", "Crème"), ("#BC4F5D", "Cerise"), ("#E9B5BE", "Rose")]),
    dict(cle="B", nom="Pistache et noyer",
         texte="Tes choix du jour, accordés : le noyer pour tout le bois, la commode pistache, la malle bordeaux, sur des murs blancs unis. Le vintage éclectique du 17 octobre.",
         mur="#F7F0E4", moulures=False, plinthe=(NOYER["cote"], NOYER["face"]), parquet=pdd.PARQUET_CLAIR, bois=NOYER, coiffeuse=NOYER,
         dressing=CREME, commode=pdd.PISTACHE, malle=pdd.MALLE, tabouret=pdd.CHENILLE, tapis=pdd.TAPIS, damier=("#F3E8D3", "#9C6B4E", "#8A3549"),
         nuancier=[("#F7F0E4", "Blanc chaud"), ("#B07B57", "Noyer"), ("#DAD9A6", "Pistache"), ("#8A3549", "Bordeaux"), ("#7E7D44", "Olive")]),
    dict(cle="C", nom="Beurre et bleu poudré",
         texte="Le pastel danois : chêne très clair, une commode bleu poudré, le dressing beurre, la malle rose. Doux et lumineux, sans accent fort.",
         mur="#F8F3EA", moulures=False, plinthe=("#F1E7D8", "#FFFFFF"), parquet=PARQUET_CHENE, bois=CHENE, coiffeuse=CHENE,
         dressing=laque("#F7EABF", "#EFDDA5", "#D9C487", "#A28F58", "#FFF8E1"), commode=("#D3E1EE", "#BDD1E4", "#9FB8D0"),
         malle=("#F4D3D9", "#E9B5BE", "#CF97A3", "#B97D8B", "#FCE6EA"), tabouret=("#BDD1E4", "#A6C0D9", "#88A6C3"),
         tapis=dict(dessus="#F6EEDD", tranche="#DCCBAE", reflet="#FFFBF2", ombre="#EBDFC8", couture="#9FB8D0"), damier=("#F8F1E2", "#CFDDEB", "#E9D79C"),
         nuancier=[("#F8F3EA", "Blanc chaud"), ("#E2C196", "Chêne clair"), ("#EFDDA5", "Beurre"), ("#BDD1E4", "Bleu poudré"), ("#E9B5BE", "Rose")]),
]


def murs_unis(d):
    """Deux murs unis, avec ou sans moulures parisiennes : un grand panneau par travée, une corniche."""
    def dessin():
        out = pdd.pan_g(0, pdd.D, 0, pdd.H_MUR, d["mur"]) + pdd.pan_d(0, pdd.W, 0, pdd.H_MUR, d["mur"])
        if d["moulures"]:
            clair, ombre = "#FFFFFF", "#D9C9B1"
            panneaux_g = [(0.35, 2.55), (2.85, 5.15), (5.45, 7.65)]
            panneaux_d = [(0.35, 2.15), (5.85, 7.65)]
            for (a, b) in panneaux_g:
                for (dz, c, op) in ((0.0, ombre, 0.9), (0.05, clair, 0.9)):
                    cadre = [(0.01, a, 0.85 + dz), (0.01, b, 0.85 + dz), (0.01, b, 6.25 + dz), (0.01, a, 6.25 + dz), (0.01, a, 0.85 + dz)]
                    out += pdd.trait(cadre, c, 1.8, op)
            for (a, b) in panneaux_d:
                for (dz, c, op) in ((0.0, ombre, 0.9), (0.05, clair, 0.9)):
                    cadre = [(a, 0.01, 0.85 + dz), (b, 0.01, 0.85 + dz), (b, 0.01, 6.25 + dz), (a, 0.01, 6.25 + dz), (a, 0.01, 0.85 + dz)]
                    out += pdd.trait(cadre, c, 1.8, op)
            # La corniche, en haut des deux murs
            out += pdd.trait([(0.01, pdd.D, 6.7), (0.01, 0.01, 6.7), (pdd.W, 0.01, 6.7)], ombre, 2.4, 0.9)
            out += pdd.trait([(0.01, pdd.D, 6.78), (0.01, 0.01, 6.78), (pdd.W, 0.01, 6.78)], clair, 1.6, 1)
        return "", out + pdd.plinthes(*d["plinthe"])
    return dessin


def grande_plante(x, y):
    """Une grande plante d'intérieur, façon figuier : un pot crème, trois tiges fines, de grandes feuilles
    qui s'ouvrent en éventail, plus nombreuses en haut."""
    import math
    import random
    sx, sy = pdd.p(x, y, 0)
    rng = random.Random(5)
    out = [pdd.ombre_ellipse(sx, sy + 2, 22, 9, 0.16), pdd.pot(sx, sy, 26, 24)]
    haut = sy - 24
    tiges = [(-9, 92), (2, 112), (10, 84)]
    for (dx, h) in tiges:
        out.append(f'<path d="M{sx + dx * 0.2:.1f} {haut:.1f} Q{sx + dx * 0.6:.1f} {haut - h * 0.5:.1f} {sx + dx:.1f} {haut - h:.1f}" stroke="#7A6248" stroke-width="1.8" fill="none" stroke-linecap="round" />')
    for (dx, h) in tiges:
        for k in range(9):
            f_ = 0.35 + 0.65 * k / 8
            bx = sx + dx * f_ + rng.uniform(-2, 2)
            by = haut - h * f_
            cote = -1 if k % 2 else 1
            out.append(pdd.feuille(bx, by, cote * rng.uniform(35, 75) + dx, rng.uniform(15, 21), rng.uniform(6, 8)))
        out.append(pdd.feuille(sx + dx, haut - h, rng.uniform(-15, 15), 18, 7))
    return "".join(out)


def decor_propose():
    """Ce que la proposition ajoute à la pièce : un tapis qui ancre le milieu, une grande plante feuillue
    dans le coin libre, entre le dressing et la commode."""
    return famille.tapis_damier(2.5, 7.0, 2.0, 7.0, *DAMIER[0]), [((1.6, 2.6, 0.2, 1.2), grande_plante(2.1, 0.7))]


def remplis(svg):
    return re.sub(r'data-compte="(\w+)"></text>', lambda m: f'data-compte="{m.group(1)}">{COMPTES.get(m.group(1), 0)}</text>', svg)


DAMIER = [None]


def dessine(d):
    famille.installe()
    DAMIER[0] = d["damier"]
    pdd.murs = murs_unis(d)
    pdd.decor = decor_propose
    pdd.MOBILIER = dict(parquet=d["parquet"], gauche=d["bois"], droite=d["bois"], coffre=d["bois"], pieds=d["bois"])
    pdd.RONCE, pdd.BEIGE, pdd.PISTACHE = d["coiffeuse"], d["dressing"], d["commode"]
    pdd.MALLE, pdd.CHENILLE, pdd.TAPIS = d["malle"], d["tabouret"], d["tapis"]
    return remplis(genere_piece.dessine_svg())


page = open("studio.html", encoding="utf-8").read()
actuelle = remplis(page[page.index("<!-- PIECE -->") + len("<!-- PIECE -->"):page.index("<!-- /PIECE -->")].strip())
aujourdhui = remplis(genere_piece.dessine_svg())

cartes = []
for d in DIRECTIONS:
    pastilles = "".join(f'<li><span style="background:{c}"></span>{n}</li>' for c, n in d["nuancier"])
    marque = ' <span class="reco">Recommandée</span>' if d.get("reco") else ""
    cartes.append(f'<div class="variante"><h3>{d["cle"]} · {d["nom"]}{marque}</h3><p>{d["texte"]}</p>'
                  f'<ul class="nuancier">{pastilles}</ul>'
                  f'<div class="ecran" data-moment="jour"><div class="cadre">{dessine(d)}</div></div>'
                  f'<div class="ecran" data-moment="soir"><div class="cadre">{dessine(d)}</div></div></div>')

open(sys.argv[1], "w", encoding="utf-8").write(f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Tiny Studio · la pièce repensée</title>
  <link rel="stylesheet" href="../maquette/style.css">
  <style>
    /* Généré par atelier/planche_proposition.py */
    @font-face {{ font-family: Fredoka; src: url("../ios/TinyStudio/Polices/Fredoka.ttf"); font-weight: 300 700; }}
    @font-face {{ font-family: Nunito; src: url("../ios/TinyStudio/Polices/Nunito.ttf"); font-weight: 200 1000; }}
    body {{ display: block; background: #F3EADF; }}
    main {{ max-width: 1260px; margin: 0 auto; padding: 40px 20px 80px; }}
    h1 {{ font: 700 32px/1.15 Fredoka, sans-serif; margin: 0 0 12px; }}
    h2 {{ font: 700 22px/1.2 Fredoka, sans-serif; margin: 40px 0 12px; }}
    h3 {{ font: 700 19px/1.2 Fredoka, sans-serif; margin: 0 0 8px; }}
    p, li {{ margin: 0; color: #85674F; }}
    .bloc {{ max-width: 760px; }}
    .principes {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; padding: 0; list-style: none; margin: 0; }}
    .principes li {{ background: #FBF5EC; border-radius: 20px; padding: 20px; }}
    .principes b {{ display: block; color: #4A3328; font: 600 16px/1.3 Nunito, sans-serif; margin-bottom: 4px; }}
    .rangee {{ display: flex; flex-wrap: wrap; gap: 28px 20px; justify-content: center; margin-top: 28px; }}
    .variante {{ width: 393px; max-width: 100%; display: flex; flex-direction: column; gap: 20px; }}
    .variante > p {{ min-height: 66px; }}
    .reco {{ font: 600 13px/1 Nunito, sans-serif; color: #FFFFFF; background: #B04A6A; border-radius: 999px; padding: 6px 10px; vertical-align: 3px; margin-left: 4px; }}
    .nuancier {{ display: flex; gap: 8px; padding: 0; margin: 0; list-style: none; }}
    .nuancier li {{ flex: 1; font: 500 12px/1.3 Nunito, sans-serif; text-align: center; }}
    .nuancier span {{ display: block; height: 40px; border-radius: 12px; margin-bottom: 6px; box-shadow: inset 0 0 0 1px rgba(74, 51, 40, 0.08); }}
    .ecran {{ width: 393px; max-width: 100%; height: 520px; border-radius: 36px; background: #F3EADF;
             box-shadow: 0 0 0 1.5px #EAD8C6, 0 12px 28px rgba(74, 51, 40, 0.12); display: flex; align-items: center; justify-content: center; overflow: hidden; }}
    .cadre {{ width: 93%; }}
  </style>
</head>
<body>
<main>
  <h1>La pièce repensée</h1>
  <div class="bloc"><p>Six meubles venus de six photos donnent six matières et six styles qui ne se parlent pas. Une pièce qui fonctionne part d’une palette et d’une famille de meubles, puis fait entrer chaque envie dedans.</p></div>

  <h2>Les règles du studio</h2>
  <ul class="principes">
    <li><b>Une base neutre, 60 %</b>Murs et sol clairs et unis : ce sont eux qui font le calme de la pièce.</li>
    <li><b>Une matière secondaire, 30 %</b>Un seul bois et une seule laque pour les grands meubles, qui deviennent une famille.</li>
    <li><b>Deux accents, 10 %</b>Chacun répété trois fois au moins, pour que l’œil circule dans la pièce.</li>
    <li><b>Un tapis et une plante</b>Le tapis damier tient le milieu, seul motif de la pièce ; la grande plante remplit le coin vide.</li>
    <li><b>Un clin d’œil aux tendances par meuble</b>La commode cannelée, les pieds bobine, les tubes chromés, la lampe champignon, le tabouret dodu.</li>
    <li><b>Une famille de meubles</b>Un corps laqué aux angles ronds, un plateau de bois épais, des pieds en galette, un bouton rond chromé.</li>
    <li><b>Un seul métal</b>Le chrome, en petites touches : boutons, tringle, cercle du miroir. Jamais doré.</li>
    <li><b>Des hauteurs qui alternent</b>Haut, bas, haut : dressing, commode, bibliothèque, coiffeuse, malle.</li>
  </ul>

  <h2>La même famille, trois palettes, au jour et au soir</h2>
  <div class="rangee">{''.join(cartes)}</div>

  <h2>Pour comparer, la pièce d’aujourd’hui</h2>
  <div class="rangee"><div class="variante"><div class="ecran" data-moment="jour"><div class="cadre">{aujourdhui}</div></div></div></div>
</main>
</body>
</html>
""")
print("ok")
