"""Planche des meubles repensés d'après les photos d'appartements de Pauline (21 décembre 2026) : chaque
meuble seul, vu de près à la même échelle, deux ou trois variantes côte à côte sur un écran d'iPhone de
393 points, pour les valider un à un avant de les poser dans la pièce. Les variantes d'aujourd'hui sont
là pour comparer.

Elle ne touche pas au générateur : les meubles et les couleurs sont remplacés le temps du dessin
(inspirations.py). studio.html ne change pas.

Usage, depuis maquette/ : python3 atelier/planche_inspirations.py ../planches/meubles-inspirations.html
"""
import sys

import genere_piece
import inspirations as I

pdd = genere_piece.piece_par_defaut

MUR = "#F5EFE6"
PARQUET_CHENE = ("#E6CCA4", "#DFC398", "#ECD5B1", "#CDAC7E", "#D9BA8C")
QUI = dict(dressing_ouvert="dressing", commode_metal="deco", biblio_colonne="bibliotheque",
           coiffeuse="coiffeuse", coffre_malle="coffre", carton_a_ranger="ranger")
MALLE_AUJOURDHUI, CARTON_AUJOURDHUI, SCOTCH_AUJOURDHUI = pdd.MALLE, pdd.CARTON, pdd.SCOTCH


def murs():
    out = pdd.pan_g(0, pdd.D, 0, pdd.H_MUR, MUR) + pdd.pan_d(0, pdd.W, 0, pdd.H_MUR, MUR)
    return "", out + pdd.plinthes("#EEE5D6", "#FFFFFF")


def vitrine(cle, cadre, taille):
    """La pièce avec ce seul meuble, recadrée sur lui à une taille fixe : toutes les variantes d'une même
    rangée sont à la même échelle."""
    gardes = {n: getattr(pdd, n) for n in QUI}
    for n, c in QUI.items():
        if c != cle:
            setattr(pdd, n, lambda meuble, badge: "")
    svg = genere_piece.dessine_svg()
    for n, f in gardes.items():
        setattr(pdd, n, f)
    x0, x1, y0, y1, zh = cadre
    pts = [genere_piece.p(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0, zh)]
    cx = (min(a for a, _ in pts) + max(a for a, _ in pts)) / 2
    cy = (min(b for _, b in pts) + max(b for _, b in pts)) / 2
    w, h = taille, taille * 480 / 393
    import re
    return re.sub(r'viewBox="[^"]*"', f'viewBox="{cx - w / 2:.0f} {cy - h / 2:.0f} {w:.0f} {h:.0f}"', svg, count=1)


GRAND, PETIT = 215, 150
CADRES = dict(dressing=(0.0, 1.3, 0.52, 3.32, 5.4), bibliotheque=(0.0, 1.0, 3.9, 5.5, 5.4),
              deco=(2.75, 5.25, 0.05, 1.25, 2.9), coiffeuse=(0.05, 2.0, 5.56, 7.98, 5.8),
              tabouret=(1.0, 2.0, 6.3, 7.3, 1.1), coffre=(5.85, 7.65, 0.25, 1.5, 1.5), ranger=(3.4, 4.7, 3.5, 4.6, 1.1))


def regle(**k):
    def f():
        for cle, val in k.items():
            if cle in I.V:
                I.V[cle] = val
            else:
                setattr(pdd, cle, val)
    return f


SECTIONS = [
    dict(titre="Le dressing", texte="La tringle chromée reste au mur, comme sur la photo 5. C’est la commode du dessous qui change.",
         cle="dressing", taille=GRAND, variantes=[
             ("A", "Noyer, poignées en creux", "Une commode basse en noyer sur un socle en retrait, comme l’enfilade de la photo 2. Elle répond à la bibliothèque.", True, regle(dressing="noyer")),
             ("B", "Laque crème, barres chromées", "La commode blanche de la photo 5, en crème. Plus légère, elle laisse les vêtements faire la couleur.", False, regle(dressing="creme"))]),
    dict(titre="La bibliothèque", texte="Les photos 3, 4 et 6 rangent les livres dans du noyer ou sur de grosses tablettes blanches.",
         cle="bibliotheque", taille=GRAND, variantes=[
             ("A", "Casiers en noyer", "Une colonne de huit cases, au cadre épais et rond. Des livres debout et couchés, le vase prune, la coupe chromée.", True, regle(biblio="casiers")),
             ("B", "Tablettes flottantes", "Trois tablettes crème qui sortent du mur, au-dessus d’un bas de noyer à deux portes et sa lampe globe.", False, regle(biblio="tablettes")),
             ("C", "Celle d’aujourd’hui", "Les montants chromés et les tablettes en noyer, choisis le 20 décembre, pour comparer.", False, regle(biblio="chrome"))]),
    dict(titre="La commode de la déco", texte="Sous la fenêtre. Sur la photo 2, une enfilade basse en noyer porte la lampe globe, les livres et le vase.",
         cle="deco", taille=GRAND, variantes=[
             ("A", "Enfilade en noyer", "Une niche de livres à chaque bout, deux tiroirs au milieu. Dessus, la lampe globe, le vase prune et sa gypsophile, la coupe chromée.", True, regle(deco="enfilade")),
             ("B", "Celle d’aujourd’hui", "La commode pistache à tubes chromés et ses objets roses, pour comparer.", False, regle(deco="pistache"))]),
    dict(titre="La coiffeuse", texte="La photo 7 : une console en noyer fixée au mur, sans pieds, et un grand miroir. Le noir du cadre passe au chrome.",
         cle="coiffeuse", taille=GRAND, variantes=[
             ("A", "Le grand miroir", "Un miroir debout aux angles ronds, cerclé de chrome, derrière la console. Il agrandit la pièce.", True, regle(coiffeuse="grand", tabouret="olive")),
             ("B", "Le miroir bombé", "Le dôme chromé de la photo 2, rond, au-dessus de la console. Plus discret.", False, regle(coiffeuse="bombe", tabouret="olive"))]),
    dict(titre="Le tabouret", texte="Devant la coiffeuse. Le vert mousse revient sur la photo 1, le pouf graphique sur la photo 7.",
         cle="coiffeuse", cadre="tabouret", taille=PETIT, variantes=[
             ("A", "Le tabouret olive", "Celui du 20 décembre, en chenille, sur ses quatre pieds dodus. Le vert mousse de la photo 1.", True, regle(coiffeuse="grand", tabouret="olive")),
             ("B", "Le pouf graphique", "Un cube moelleux en bouclette crème, à larges vagues bordeaux plutôt que noires.", False, regle(coiffeuse="grand", tabouret="graphique"))]),
    dict(titre="La malle", texte="Aucune photo n’en montre : elle prend les matières des autres meubles.",
         cle="coffre", taille=PETIT, variantes=[
             ("A", "Bordeaux et chrome", "La malle d’aujourd’hui, ses ferrures passées au chrome comme les boutons et la tringle.", True,
              regle(MALLE=MALLE_AUJOURDHUI[:3] + (pdd.CHROME,) + MALLE_AUJOURDHUI[4:])),
             ("B", "Celle d’aujourd’hui", "Tout en bordeaux, ferrures comprises.", False, regle(MALLE=MALLE_AUJOURDHUI)),
             ("C", "Noyer et chrome", "Une malle de noyer, comme une boîte de rangement ancienne.", False,
              regle(MALLE=(I.NOYER["haut"], I.NOYER["face"], I.NOYER["cote"], pdd.CHROME, I.NOYER["reflet"])))]),
    dict(titre="Le carton « À ranger »", texte="Il doit rester un carton qu’on reconnaît au premier coup d’œil.",
         cle="ranger", taille=PETIT, variantes=[
             ("A", "Kraft", "Celui d’aujourd’hui, kraft et ruban crème.", True, regle(CARTON=CARTON_AUJOURDHUI, SCOTCH=SCOTCH_AUJOURDHUI)),
             ("B", "Crème et bordeaux", "Un carton crème au ruban bordeaux, dans la palette. Plus joli, moins carton.", False,
              regle(CARTON=dict(haut="#F6EFE3", face="#EBE0CC", cote="#D3C4A8", fond="#A39272", reflet="#FFFFFF"), SCOTCH=("#B8566A", "#9E3B4F")))]),
]

NUANCIER = [(MUR, "Blanc chaud"), ("#DFC398", "Chêne clair"), (I.NOYER["haut"], "Noyer"), ("#C3C9D0", "Chrome"),
            (pdd.MALLE[1], "Bordeaux"), (I.PRUNE[0], "Prune"), (pdd.CHENILLE[0], "Mousse")]

LECTURE = [
    ("Du noyer", "Pour les grands rangements, bas et longs : enfilade, casiers, console."),
    ("Le chrome", "En tubes, en dômes et en boules : la tringle, le miroir, une coupe."),
    ("Des murs blanc chaud", "Unis, sur un chêne clair. Ce sont les meubles qui font la couleur."),
    ("Bordeaux, prune et mousse", "En petites touches : un vase, une malle, un tabouret."),
    ("Des formes dodues", "Le fauteuil aux pieds ronds, la table empilée, le globe : le côté mignon y est déjà."),
    ("Ce qui ne passe pas", "Les tableaux, et le noir du fauteuil et du miroir, remplacé par le chrome ou le noyer."),
]

pdd.murs = murs
pdd.MOBILIER = dict(parquet=PARQUET_CHENE, gauche=I.NOYER, droite=I.NOYER, coffre=I.NOYER, pieds=I.NOYER)
genere_piece.badge = lambda *a: ""
I.installe()

def nb(t):
    """Les espaces insécables du français : avant « : ; ! ? », dans les guillemets."""
    for a, b in ((" :", "\u00a0:"), (" ;", "\u00a0;"), (" !", "\u00a0!"), (" ?", "\u00a0?"), ("« ", "«\u00a0"), (" »", "\u00a0»")):
        t = t.replace(a, b)
    return t


blocs = []
for s in SECTIONS:
    cartes = []
    for (lettre, nom, texte, reco, f) in s["variantes"]:
        f()
        marque = ' <span class="reco">Recommandée</span>' if reco else ""
        cartes.append(f'<div class="variante"><h3>{lettre} · {nom}{marque}</h3><p>{nb(texte)}</p>'
                      f'<div class="ecran" data-moment="jour"><div class="cadre">{vitrine(s["cle"], CADRES[s.get("cadre", s["cle"])], s["taille"])}</div></div></div>')
    blocs.append(f'<section><h2>{nb(s["titre"])}</h2><p class="chapo">{nb(s["texte"])}</p><div class="rangee">{"".join(cartes)}</div></section>')

pastilles = "".join(f'<li><span style="background:{c}"></span>{n}</li>' for c, n in NUANCIER)
lecture = "".join(f"<li><b>{t}</b>{nb(x)}</li>" for t, x in LECTURE)

open(sys.argv[1], "w", encoding="utf-8").write(f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Tiny Studio · les meubles d’après tes photos</title>
  <link rel="stylesheet" href="../maquette/style.css">
  <style>
    /* Généré par atelier/planche_inspirations.py */
    @font-face {{ font-family: Fredoka; src: url("../ios/TinyStudio/Polices/Fredoka.ttf"); font-weight: 300 700; }}
    @font-face {{ font-family: Nunito; src: url("../ios/TinyStudio/Polices/Nunito.ttf"); font-weight: 200 1000; }}
    body {{ display: block; background: #F3EADF; }}
    main {{ max-width: 1260px; margin: 0 auto; padding: 40px 20px 80px; }}
    h1 {{ font: 700 32px/1.15 Fredoka, sans-serif; margin: 0 0 12px; }}
    h2 {{ font: 700 24px/1.2 Fredoka, sans-serif; margin: 0 0 8px; }}
    h3 {{ font: 700 19px/1.25 Fredoka, sans-serif; margin: 0 0 8px; }}
    p, li {{ margin: 0; color: #85674F; }}
    .bloc {{ max-width: 760px; }}
    section {{ margin-top: 40px; }}
    .chapo {{ max-width: 760px; }}
    .lecture {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; padding: 0; list-style: none; margin: 20px 0 0; }}
    .lecture li {{ background: #FBF5EC; border-radius: 20px; padding: 20px; }}
    .lecture b {{ display: block; color: #4A3328; font: 600 16px/1.3 Nunito, sans-serif; margin-bottom: 4px; }}
    .nuancier {{ display: flex; gap: 8px; padding: 0; margin: 20px 0 0; list-style: none; max-width: 640px; }}
    .nuancier li {{ flex: 1; font: 500 12px/1.3 Nunito, sans-serif; text-align: center; }}
    .nuancier span {{ display: block; height: 40px; border-radius: 12px; margin-bottom: 6px; box-shadow: inset 0 0 0 1px rgba(74, 51, 40, 0.08); }}
    .rangee {{ display: flex; flex-wrap: wrap; gap: 28px 20px; justify-content: center; margin-top: 20px; }}
    .variante {{ width: 393px; max-width: 100%; display: flex; flex-direction: column; gap: 12px; }}
    .variante > p {{ min-height: 66px; }}
    .reco {{ font: 600 13px/1 Nunito, sans-serif; color: #FFFFFF; background: #B04A6A; border-radius: 999px; padding: 6px 10px; vertical-align: 3px; margin-left: 4px; white-space: nowrap; }}
    .ecran {{ width: 393px; max-width: 100%; aspect-ratio: 393 / 480; border-radius: 36px; background: #F3EADF;
             box-shadow: 0 0 0 1.5px #EAD8C6, 0 12px 28px rgba(74, 51, 40, 0.12); overflow: hidden; }}
    .cadre, .cadre .studio {{ width: 100%; height: 100%; display: block; filter: none; }}
  </style>
</head>
<body>
<main>
  <h1>Les meubles d’après tes photos</h1>
  <div class="bloc"><p>Chaque meuble seul, vu de près et à la même échelle que ses variantes. Une lettre par meuble suffit pour valider ; la place dans la pièce se décide ensuite.</p></div>
  <ul class="lecture">{lecture}</ul>
  <ul class="nuancier">{pastilles}</ul>
  {''.join(blocs)}
</main>
</body>
</html>
""")
print("ok")
