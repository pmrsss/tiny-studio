"""Le studio vu de dehors, en style doux : trois façades à comparer pour l'écran de démarrage (21 décembre
2026). Mêmes volumes arrondis, même lumière et même taille que la pièce (8 × 8, les murs à 7) : la façade
la recouvre exactement, pour qu'elle puisse s'effacer et laisser voir le studio à sa place.

- « immeuble » : l'immeuble d'aujourd'hui, adouci, avec moins de détails
- « maison » : une petite maison parisienne au toit de zinc, comme ceux qu'on voit par la fenêtre
- « studio » : le studio seul, sa grande fenêtre, son voilage et sa guirlande
- « choisie » : la maison, avec le rez-de-chaussée de l'immeuble, une fenêtre et son appui, sans volets
  ni jardinière (choix de Pauline, 21 décembre 2026). C'est elle qui est sur l'écran de démarrage.

Chaque façade rend cinq calques, que l'entrée fait partir un à un : sol, murs, battants, devant, toit.
Elle remplace le dessin d'atelier/immeuble.py, gardé pour mémoire.

Usage, depuis maquette/ : python3 atelier/facades_douces.py studio.html
La façade choisie s'insère dans la page, entre les marqueurs <!-- IMMEUBLE --> et <!-- /IMMEUBLE -->.
"""
import math
import re
import sys

import allege
import piece_par_defaut as P
import style_doux as S
from style_doux import arrondi, flanc, ligne, melange, poly

W = 8.0          # le nu des façades, à l'aplomb des murs de la pièce
A = -0.5         # le fond
ZT = -0.38       # le dessus du trottoir ; le sol du studio est à 0, une marche plus haut
XC = 3.75        # le milieu du pan de gauche, où est la porte
HS = 7.15        # le haut du studio

MIEL = dict(haut="#FCEEDA", x="#F9E5C8", y="#E9CFAC", reflet="#FFF9EC")
CREME = dict(haut="#FFFCF6", x="#FBF4E7", y="#E9DDC8", reflet="#FFFFFF")
PIERRE = dict(haut="#F6EDDE", x="#EFE3CF", y="#D8C7AC", reflet="#FFFFFF")
ZINC = dict(haut="#C6D2D8", x="#B7C5CD", y="#98A9B4", reflet="#EAF0F2")
CHENE = S.CHENE_CLAIR
ROSE = dict(haut="#E6A5B3", x="#DD94A5", y="#CC7D91", reflet="#F2C3CD")
POT = dict(haut="#E2B09A", x="#D9A08A", y="#C28772", reflet="#F0CBBB")
OMBRE = "#6E4426"


def volume(x0, x1, y0, y1, z0, z1, r, T, roule=0.0, eclat=0.55):
    """Le volume du style doux, avec moins d'étages et de points : la façade se voit de plus loin que les
    meubles, et son dessin pesait plus lourd que la pièce."""
    n = 5 if r <= 0.12 else 9
    m = 0 if roule <= 0 else (6 if roule > 0.1 else 4)
    base, zc, out = arrondi(x0, x1, y0, y1, r, n), z1 - roule, []
    niveaux = [(base, zc)]
    for k in range(1, m + 1):
        th = math.pi / 2 * k / m
        e = roule * (1 - math.cos(th))
        niveaux.append((arrondi(x0 + e, x1 - e, y0 + e, y1 - e, r - e, n), zc + roule * math.sin(th)))
    for cont, z in niveaux[:-1]:
        out.append(poly([(a, b, z) for a, b in cont], T["haut"]))
    out.append(flanc(base, z0, base, zc, T))
    for k in range(1, m + 1):
        (c0, za), (c1, zb), t = niveaux[k - 1], niveaux[k], (k - 0.5) / m
        out.append(flanc(c0, za, c1, zb, T, t, eclat * math.sin(math.pi * t)))
    out.append(poly([(a, b, z1) for a, b in niveaux[-1][0]], T["haut"]))
    return "".join(out)


def pt(face, u, e, z):
    """Un point d'une façade : u le long du mur, e devant lui, z la hauteur."""
    return (u, W + e, z) if face == "g" else (W + e, u, z)


def vol(face, u0, u1, e0, e1, z0, z1, r, T, **k):
    return volume(u0, u1, W + e0, W + e1, z0, z1, r, T, **k) if face == "g" else volume(W + e0, W + e1, u0, u1, z0, z1, r, T, **k)


def ton(face, T):
    return T["y"] if face == "g" else T["x"]


def pan(face, u0, u1, z0, z1, e, r, c, extra=""):
    return poly([pt(face, u, e, z) for u, z in arrondi(u0, u1, z0, z1, r, 10)], c, extra)


def fondu(face, za, zb, c, op, u0=A, u1=W, e=0.004):
    """Une ombre qui s'éteint de za à zb, parallèle au bord du mur."""
    a, b = P.p(*pt(face, u0, e, za)), P.p(*pt(face, u1, e, za))
    dx, dy = b[0] - a[0], b[1] - a[1]
    lg = math.hypot(dx, dy)
    nx, ny = -dy / lg, dx / lg
    if ny < 0:
        nx, ny = -nx, -ny
    h = (za - zb) * P.S * abs(dx) / lg
    gid = S._id("fondu")
    P.DEFS.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{a[0] + nx * h:.1f}" y2="{a[1] + ny * h:.1f}">'
                  f'<stop offset="0" stop-color="{c}" stop-opacity="{op}" /><stop offset="1" stop-color="{c}" stop-opacity="0" /></linearGradient>')
    return S.plan([pt(face, u0, e, za), pt(face, u1, e, za), pt(face, u1, e, zb), pt(face, u0, e, zb)], f"url(#{gid})")


def embrasure(face, u0, u1, z0, z1, r, prof, T, dedans, e=0.0):
    """Une ouverture creusée dans le mur : la joue et l'appui qu'on voit, puis ce qu'il y a au fond."""
    ident = S._id("embrasure")
    bord = [pt(face, u, e, z) for u, z in arrondi(u0, u1, z0, z1, r, 10)]
    P.DEFS.append(f'<clipPath id="{ident}"><polygon points="{S.contour_ecran(bord)}" /></clipPath>')
    joue = T["x"] if face == "g" else T["y"]
    fond = e - prof
    return (f'<g clip-path="url(#{ident})">' + poly(bord, ton(face, T))
            + dedans(fond)
            + poly([pt(face, u0, e, z0), pt(face, u0, fond, z0), pt(face, u0, fond, z1), pt(face, u0, e, z1)], joue)
            + poly([pt(face, u0, e, z0), pt(face, u1, e, z0), pt(face, u1, fond, z0), pt(face, u0, fond, z0)], T["haut"]) + "</g>")


def voile(face, u0, u1, z0, z1, e, plis):
    stops = []
    for i in range(plis * 4 + 1):
        u = u0 + (u1 - u0) * i / (plis * 4)
        stops.append((P.p(*pt(face, u, e, 0))[0], (S.VOILE[0], S.VOILE[1], S.VOILE[2], S.VOILE[1])[i % 4]))
    return poly([pt(face, u0, e, z0), pt(face, u1, e, z0), pt(face, u1, e, z1), pt(face, u0, e, z1)], S.degrade(stops), ' opacity="0.9"')


def vitrage(face, u0, u1, z0, z1, montants=1, traverse=0.62, rideaux=True):
    """Le fond d'une fenêtre : le ciel dans la vitre, le voilage tiré, les petits bois en chêne clair."""
    def dedans(e):
        a, b = P.p(*pt(face, (u0 + u1) / 2, e, z1)), P.p(*pt(face, (u0 + u1) / 2, e, z0))
        gid = S._id("verre")
        c = ("#B9CCD4", "#DCE6E4") if face == "g" else ("#C3DAE3", "#EAF1EC")
        P.DEFS.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="{a[1]:.1f}" x2="0" y2="{b[1]:.1f}">'
                      f'<stop offset="0" stop-color="{c[0]}" /><stop offset="1" stop-color="{c[1]}" /></linearGradient>')
        L = u1 - u0
        out = [S.plan([pt(face, u0, e, z0), pt(face, u1, e, z0), pt(face, u1, e, z1), pt(face, u0, e, z1)], f"url(#{gid})")]
        if rideaux:
            out += [voile(face, u0, u0 + L * 0.27, z0, z1, e + 0.01, 3), voile(face, u1 - L * 0.25, u1, z0, z1, e + 0.01, 3)]
        m, B = 0.1, dict(CHENE)
        t = ton(face, B)
        # Le dormant tout autour, les montants et la traverse, d'un seul ton, l'arête claire à gauche
        for ua, ub in [(u0, u0 + m + 0.03), (u1 - m, u1)] + [(u0 + L * k / (montants + 1) - m / 2, u0 + L * k / (montants + 1) + m / 2) for k in range(1, montants + 1)]:
            out.append(poly([pt(face, ua, e + 0.03, z0), pt(face, ub, e + 0.03, z0), pt(face, ub, e + 0.03, z1), pt(face, ua, e + 0.03, z1)], t))
        zt = z0 + (z1 - z0) * traverse
        for za, zb in ((z0, z0 + 0.13), (z1 - 0.13, z1)) + (((zt - m / 2, zt + m / 2),) if traverse else ()):
            out.append(poly([pt(face, u0, e + 0.03, za), pt(face, u1, e + 0.03, za), pt(face, u1, e + 0.03, zb), pt(face, u0, e + 0.03, zb)], t))
        # L'ombre du mur en haut de la vitre
        out.append(fondu(face, z1, z1 - 0.55, OMBRE, 0.22, u0, u1, e + 0.035))
        return "".join(out)
    return dedans


def fenetre(face, u0, u1, z0, z1, montants=1, traverse=0.62, volets=False, appui=True, r=0.16, rideaux=True):
    """Un encadrement crème en léger relief, l'ouverture creusée, un appui rond, des volets roses."""
    k = 0.2
    out = []
    if volets:
        lv = (u1 - u0) * 0.46
        for a, b in ((u0 - k - lv, u0 - k - 0.03), (u1 + k + 0.03, u1 + k + lv)):
            out.append(vol(face, a, b, 0, 0.1, z0 - 0.06, z1 + 0.08, 0.04, ROSE, roule=0.03))
            n = 6
            for j in range(1, n):
                z = z0 + (z1 - z0) * j / n
                out.append(ligne([pt(face, a + 0.14, 0.104, z), pt(face, b - 0.14, 0.104, z)], melange(ton(face, ROSE), "#8E4A5E", 0.32), 1.2, 0.7))
    out.append(vol(face, u0 - k, u1 + k, 0, 0.09, z0 - k * 0.4, z1 + k, 0.04, CREME, roule=0.05))
    out.append(embrasure(face, u0, u1, z0, z1, r, 0.3, PIERRE, vitrage(face, u0, u1, z0, z1, montants, traverse, rideaux), e=0.092))
    if appui:
        out.append(vol(face, u0 - k - 0.12, u1 + k + 0.12, 0, 0.34, z0 - 0.3, z0 - 0.06, 0.08, CREME, roule=0.07))
    return "".join(out)


def rond(cx, cy, r, clair, fonce):
    g = S.radial(((0, clair, 1), (1, fonce, 1)), 0.64, 0.3)
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{g}" />'


def jardiniere(face, u0, u1, z):
    """Une jardinière sous une fenêtre : un feuillage rond et trois fleurs, rien de plus."""
    out = [vol(face, u0, u1, 0.02, 0.5, z - 0.5, z, 0.12, CREME, roule=0.06)]
    n = 6
    pts = [P.p(*pt(face, u0 + 0.28 + (u1 - u0 - 0.56) * i / (n - 1), 0.26, z)) for i in range(n)]
    for i, (x, y) in enumerate(pts):
        out.append(rond(x, y - 5 - (i % 2) * 2.5, 8.6, "#B4C79F", "#86A274"))
    for i in (0, 2, 3, 5):
        x, y = pts[i]
        out.append(rond(x + 1.5, y - 11 - (i % 2) * 2, 3.7, "#F4CBD2", "#DC93A4"))
    return "".join(out)


def arbuste(x, y, z, k=1.0):
    """Une boule de buis sur sa tige, dans un pot crème."""
    out = [f'<g filter="url(#{S.flou(3)})" opacity="0.2">' + poly([(a - 0.15, b + 0.25, z) for a, b in arrondi(x - 0.45, x + 0.45, y - 0.45, y + 0.45, 0.45)], OMBRE) + "</g>",
           volume(x - 0.36 * k, x + 0.36 * k, y - 0.36 * k, y + 0.36 * k, z, z + 0.72 * k, 0.36 * k, CREME, roule=0.06)]
    out.append(poly([(a, b, z + 0.725 * k) for a, b in arrondi(x - 0.27 * k, x + 0.27 * k, y - 0.27 * k, y + 0.27 * k, 0.27 * k)], "#8A6A50"))
    out.append(ligne([(x, y, z + 0.72 * k), (x, y, z + 1.5 * k)], "#A67C5B", 3.2 * k))
    sx, sy = P.p(x, y, z + 2.05 * k)
    R = 21 * k
    out.append("".join(rond(sx + R * 0.8 * math.cos(a), sy + R * 0.8 * math.sin(a), R * 0.36, "#A9BF94", "#7F9C6E") for a in [2 * math.pi * i / 11 for i in range(11)]))
    out.append(rond(sx, sy, R * 0.98, "#B9CCA4", "#84A173"))
    return "".join(out)


def sol():
    """Le trottoir : une dalle de pierre au grand coin arrondi, posée par terre. Les ombres sont de contact,
    collées au pied de la dalle et des murs : plus loin, la maison avait l'air de flotter (Pauline)."""
    m, zb = 1.55, -0.78

    def nappe(d0, d1, z, r, force, op):
        """Une ombre au sol, qui dépasse d'une emprise carrée de d0 côté soleil et de d1 côté ombre."""
        pts = arrondi(A, W + d0, A, W + d1, r, 9)
        return f'<g filter="url(#{S.flou(force)})" opacity="{op}">' + poly([(a, b, z) for a, b in pts], OMBRE) + "</g>"

    return "".join([nappe(m + 0.3, m + 0.55, zb, 1.1, 6, 0.2), nappe(m + 0.06, m + 0.14, zb, 1.0, 1.6, 0.42),
                    volume(A, W + m, A, W + m, zb, ZT, 0.95, PIERRE, roule=0.12, eclat=0.4),
                    nappe(0.3, 0.75, ZT, 0.4, 5, 0.2), nappe(0.15, 0.22, ZT, 0.36, 1.4, 0.42)])


def ombre_tour(z, h, op, r=0.3, n=12):
    """L'ombre d'une corniche sur les deux murs, d'un seul tenant autour de l'angle rond, qui s'éteint en
    descendant : des nappes de plus en plus courtes, posées l'une sur l'autre."""
    c = [(ca + r * math.cos(math.radians(d)), cb + r * math.sin(math.radians(d)))
         for ca, cb, a, b in ((W - r, A + r, -45, 0), (W - r, W - r, 0, 90), (A + r, W - r, 90, 135)) for d in range(a, b + 1, 9)]
    return "".join(S.plan([(x, y, z) for x, y in c] + [(x, y, z - h * k / n) for x, y in reversed(c)], OMBRE, f' opacity="{op / n:.4f}"')
                   for k in range(1, n + 1))


def etage(z0, z1):
    """Un étage de murs miel, et l'ombre de la corniche qui le couvre. Un étage se dessine après ce qui
    le porte : le dessus d'une corniche qui dépasse passe derrière le mur suivant."""
    return volume(A, W, A, W, z0, z1, 0.3, MIEL) + ombre_tour(z1, 1.0, 0.2)


def corps():
    """Le rez-de-chaussée du studio, sur son soubassement de pierre."""
    return volume(A, W + 0.07, A, W + 0.07, ZT, 0.45, 0.34, PIERRE, roule=0.07, eclat=0.6) + etage(0.45, HS)


def bandeau(z0, z1, av, T=CREME, r=0.34):
    return volume(A, W + av, A, W + av, z0, z1, r, T, roule=min(0.13, (z1 - z0) / 2), eclat=0.6)


def porte(l=1.2, zh=4.75):
    """L'encadrement de la porte et l'entrée qu'on découvre en ouvrant."""
    k = 0.26
    def entree(e):
        return pan("g", XC - l, XC + l, 0, zh, e, 0.02, "#FBEBCB") + fondu("g", zh, zh - 1.4, OMBRE, 0.16, XC - l, XC + l, e + 0.01)
    return (vol("g", XC - l - k, XC + l + k, 0, 0.16, ZT, zh + k, 0.06, CREME, roule=0.08)
            + embrasure("g", XC - l, XC + l, 0, zh, 0.2, 0.18, PIERRE, entree, e=0.162))


def battants(l=1.2, zh=4.75):
    """Les deux battants roses : une vitre haute, un panneau bas, un bouton de chrome."""
    e = 0.02
    ident = S._id("battants")
    P.DEFS.append(f'<clipPath id="{ident}"><polygon points="{S.contour_ecran([pt("g", u, 0.162, z) for u, z in arrondi(XC - l, XC + l, 0, zh, 0.2)])}" /></clipPath>')
    out = []
    for a, b, bouton, classe in ((XC - l, XC - 0.02, XC - 0.2, "battant-g"), (XC + 0.02, XC + l, XC + 0.2, "battant-d")):
        bb = b
        g = [pan("g", a, b, -0.3, zh + 0.1, e, 0.02, ROSE["y"])]
        g.append(pan("g", a + 0.27, bb - 0.23, 2.25, zh - 0.42, e + 0.004, 0.13, melange(ROSE["y"], "#8E4A5E", 0.3)))
        g.append(pan("g", a + 0.32, bb - 0.23, 2.3, zh - 0.47, e + 0.006, 0.11, "#DDE6E3"))
        g.append(voile("g", a + 0.36, bb - 0.26, 2.36, zh - 0.52, e + 0.007, 3))
        g.append(pan("g", a + 0.27, bb - 0.23, 0.42, 1.8, e + 0.004, 0.13, melange(ROSE["y"], "#8E4A5E", 0.24)))
        g.append(pan("g", a + 0.32, bb - 0.23, 0.42, 1.75, e + 0.006, 0.11, melange(ROSE["y"], ROSE["reflet"], 0.22)))
        sx, sy = P.p(*pt("g", bouton, e + 0.05, 2.02))
        g.append(rond(sx, sy, 3.3, "#FFFFFF", "#9FA8B0"))
        if classe == "battant-g":  # le joint entre les deux battants part avec celui de gauche
            g.append(ligne([pt("g", XC, e + 0.01, -0.3), pt("g", XC, e + 0.01, zh)], "#9B566A", 1.6, 0.8))
        out.append(f'<g class="{classe}">' + "".join(g) + "</g>")
    # La joue droite n'est pas visible ; l'ombre du linteau tombe sur les battants
    return f'<g clip-path="url(#{ident})">' + "".join(out) + fondu("g", zh, zh - 0.7, OMBRE, 0.24, XC - l, XC + l, e + 0.02) + "</g>"


def marche(l=1.2):
    return volume(XC - l - 0.45, XC + l + 0.45, W, W + 0.8, ZT, 0.0, 0.16, CREME, roule=0.09, eclat=0.6)


def toit_plat(z, av=0.22, ep=0.75):
    """Une corniche crème et, derrière elle, la terrasse un peu creuse."""
    out = [bandeau(z, z + ep, av)]
    x0, x1, prof, zt = A + 0.35, W + av - 0.42, 0.42, z + ep
    ident = S._id("terrasse")
    bord = [(a, b, zt) for a, b in arrondi(x0, x1, x0, x1, 0.22)]
    P.DEFS.append(f'<clipPath id="{ident}"><polygon points="{S.contour_ecran(bord)}" /></clipPath>')
    out.append(f'<g clip-path="url(#{ident})">' + poly(bord, "#E9DCC5")
               + poly([(x0, x0, zt), (x1, x0, zt), (x1, x0, zt - prof), (x0, x0, zt - prof)], CREME["y"])
               + poly([(x0, x0, zt), (x0, x1, zt), (x0, x1, zt - prof), (x0, x0, zt - prof)], melange(CREME["x"], CREME["y"], 0.35))
               + f'<g filter="url(#{S.flou(5)})" opacity="0.13">' + poly([(x0, x0, zt - prof), (x1, x0, zt - prof), (x1, x0 + 0.5, zt - prof), (x0 + 0.5, x0 + 0.5, zt - prof), (x0 + 0.5, x1, zt - prof), (x0, x1, zt - prof)], OMBRE) + "</g></g>")
    return "".join(out)


def cheminee(x, y, z, h, pots=3, T=CREME):
    long = 0.5 + 0.42 * pots
    out = [volume(x, x + 0.95, y, y + long, z, z + h, 0.12, T), volume(x - 0.1, x + 1.05, y - 0.1, y + long + 0.1, z + h, z + h + 0.22, 0.14, PIERRE, roule=0.08)]
    for i in range(pots):
        yy = y + 0.46 + i * (long - 0.92) / max(1, pots - 1)
        out.append(volume(x + 0.3, x + 0.66, yy - 0.18, yy + 0.18, z + h + 0.22, z + h + 0.75, 0.18, POT, roule=0.05))
        out.append(poly([(a, b, z + h + 0.752) for a, b in arrondi(x + 0.38, x + 0.58, yy - 0.1, yy + 0.1, 0.1)], "#8F5B4A"))
    return "".join(out)


def verriere(x0, x1, y0, y1, z):
    """Une verrière basse au milieu de la terrasse : un cadre crème, le ciel dans quatre carreaux."""
    out = [f'<g filter="url(#{S.flou(4)})" opacity="0.18">' + poly([(x0, y0, z), (x1 + 0.1, y0, z), (x1 + 0.1, y1 + 0.35, z), (x0, y1 + 0.35, z)], OMBRE) + "</g>",
           volume(x0, x1, y0, y1, z, z + 0.42, 0.22, CREME, roule=0.1, eclat=0.6)]
    m, k = 0.24, 0.09
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    for a, b in ((x0 + m, xm - k), (xm + k, x1 - m)):
        for c, d in ((y0 + m, ym - k), (ym + k, y1 - m)):
            out.append(poly([(u, v, z + 0.421) for u, v in arrondi(a, b, c, d, 0.12)], "#CADDE4"))
    return "".join(out)


# ---------- Les trois façades ----------


def balcon(face, u0, u1, z, av=0.95, h=1.05):
    """Un balcon : sa dalle ronde, puis une barrière de fins barreaux gris zinc, du fond vers l'avant."""
    out = [fondu(face, z - 0.3, z - 0.9, OMBRE, 0.13, u0 + 0.1, u1 - 0.1), vol(face, u0, u1, 0, av, z - 0.3, z, 0.18, CREME, roule=0.09)]
    b = av - 0.12
    c = "#8C9BA6"
    n = round((u1 - u0) / 0.34)
    for i in range(1, 3):
        out.append(ligne([pt(face, u0 + 0.12, b * i / 3, z), pt(face, u0 + 0.12, b * i / 3, z + h)], c, 1.7))
    for i in range(1, 3):
        out.append(ligne([pt(face, u1 - 0.12, b * i / 3, z), pt(face, u1 - 0.12, b * i / 3, z + h)], c, 1.7))
    for i in range(n + 1):
        u = u0 + 0.12 + (u1 - u0 - 0.24) * i / n
        out.append(ligne([pt(face, u, b, z), pt(face, u, b, z + h)], c, 1.7))
    rampe = [pt(face, u0 + 0.12, 0, z + h), pt(face, u0 + 0.12, b, z + h), pt(face, u1 - 0.12, b, z + h), pt(face, u1 - 0.12, 0, z + h)]
    return "".join(out) + ligne(rampe, c, 4.2) + ligne([(x, y, zz + 0.03) for x, y, zz in rampe], "#D5DEE3", 1.4, 0.9)


def immeuble():
    z2 = 11.3
    murs = [corps(), porte(), fenetre("d", 2.3, 5.2, 1.9, 4.9), bandeau(HS, HS + 0.42, 0.2), etage(HS + 0.42, z2),
            fenetre("g", 2.65, 4.85, 8.55, 10.45, volets=False),
            fenetre("d", 2.65, 4.85, 7.62, 10.45, volets=True, appui=False, traverse=0.7), balcon("d", 1.35, 6.15, HS + 0.42)]
    return dict(sol=sol(), murs="".join(murs), battants=battants(),
                devant=marche() + arbuste(XC + 2.75, W + 0.75, ZT),
                toit=toit_plat(z2) + cheminee(1.9, 1.3, z2 + 0.33, 1.35, pots=2))


def lucarne(face, uc, demi, zb, rentre, haut):
    """Une lucarne posée sur la pente du zinc : sa joue, sa façade crème, sa petite fenêtre, son chapeau."""
    pente = lambda z: 0.16 - rentre * (z - zb) / haut
    z0, z1 = zb + 0.45, zb + 2.35
    a, b, ef = uc - demi, uc + demi, 0.02
    joue = ZINC["x"] if face == "g" else ZINC["y"]
    out = [f'<g filter="url(#{S.flou(3)})" opacity="0.2">' + poly([pt(face, a - 0.25, pente(z0), z0), pt(face, a, pente(z0), z0), pt(face, a, pente(z1), z1), pt(face, a - 0.25, pente(z1), z1)], "#3E4C58") + "</g>",
           poly([pt(face, b, ef, z0), pt(face, b, ef, z1), pt(face, b, pente(z1), z1), pt(face, b, pente(z0), z0)], melange(joue, "#FFFFFF", 0.12)),
           pan(face, a, b, z0, z1, ef, 0.05, ton(face, CREME)),
           embrasure(face, a + 0.2, b - 0.2, z0 + 0.2, z1 - 0.18, 0.12, 0.16, PIERRE, vitrage(face, a + 0.2, b - 0.2, z0 + 0.2, z1 - 0.18, 1, 0, rideaux=True), e=ef + 0.004),
           vol(face, a - 0.13, b + 0.13, pente(z1 + 0.25), ef + 0.16, z1, z1 + 0.25, 0.1, ZINC, roule=0.12, eclat=0.6)]
    return "".join(out)


def comble(z, rentre=1.35, haut=3.0):
    """Le toit à la parisienne : une pente de zinc aux joints debout, les lucarnes, un dessus presque plat."""
    out = [bandeau(z, z + 0.45, 0.3)]
    zb = z + 0.45
    m = 5
    def c(t):
        e = rentre * t
        return arrondi(A, W + 0.16 - e, A, W + 0.16 - e, 0.42, 9)
    for k in range(m):
        out.append(poly([(a, b, zb + haut * k / m) for a, b in c(k / m)], ZINC["haut"]))
    out.append(flanc(c(0), zb, c(1), zb + haut, ZINC))
    for face in ("g", "d"):
        for u in [A + 0.55 + 0.72 * i for i in range(10)]:
            if u < W - rentre - 0.1:
                out.append(ligne([pt(face, u, 0.17, zb + 0.05), pt(face, u, 0.17 - rentre, zb + haut)], ZINC["reflet"], 1.2, 0.45))
        for u in ((1.55, 5.0)):
            out.append(lucarne(face, u + 0.1, 0.85, zb, rentre, haut))
    e = W + 0.16 - rentre
    out.append(volume(A, e + 0.14, A, e + 0.14, zb + haut, zb + haut + 0.3, 0.42, ZINC, roule=0.2, eclat=0.7))
    out.append(cheminee(3.9, 0.4, zb + haut + 0.3, 1.0))
    return "".join(out)


def maison():
    murs = [corps(), porte(), fenetre("d", 2.35, 5.15, 2.2, 5.1, volets=True, appui=False), jardiniere("d", 2.1, 5.4, 2.16)]
    return dict(sol=sol(), murs="".join(murs), battants=battants(), devant=marche() + arbuste(XC + 2.75, W + 0.75, ZT), toit=comble(HS))


def choisie():
    return dict(maison(), murs=corps() + porte() + fenetre("d", 2.3, 5.2, 1.9, 4.9))


def guirlande(z=6.62, creux=0.34, festons=3):
    """La même guirlande que dans la pièce, le long des deux façades."""
    e = 0.14
    traj = []
    for face in ("g", "d"):
        for k in range(festons):
            def point(u, face=face, k=k):
                s = A + 0.45 + (W - A - 0.45 + e) * (k + u) / festons
                if face == "d":
                    s = W + e - (W - A - 0.45 + e) * (k + u) / festons
                return pt(face, s, e, z - creux * 4 * u * (1 - u))
            traj.append(point)
    fil = [P.p(*t(j / 16)) for i, t in enumerate(traj) for j in range(0 if i == 0 else 1, 17)]
    out = [f'<path d="M' + " L".join(f"{a:.1f} {b:.1f}" for a, b in fil) + f'" fill="none" stroke="{S.FIL}" stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round" />']
    papier = S.radial(((0, S.PAPIER_RIZ[0], 1), (0.62, S.PAPIER_RIZ[1], 1), (1, S.PAPIER_RIZ[2], 1)), 0.4, 0.36)
    r, d = 5.6, []
    for t in traj:
        for u in (0.125, 0.375, 0.625, 0.875):
            a, h = P.p(*t(u))
            b = h + 6.9
            out.append(f'<path d="M{a:.1f} {h:.1f} V{b - r + 0.6:.1f}" stroke="{S.FIL}" stroke-width="0.9" /><circle cx="{a:.1f}" cy="{b:.1f}" r="{r}" fill="{papier}" />')
            for k in (-0.62, -0.22, 0.2, 0.6):
                w, y = r * math.sqrt(1 - k * k) - 0.3, b + k * r
                d.append(f"M{a - w:.1f} {y:.1f} Q{a:.1f} {y + 1.6 + k:.1f} {a + w:.1f} {y:.1f}")
    return "".join(out) + f'<path d="{" ".join(d)}" fill="none" stroke="{S.CERCEAU}" stroke-width="0.5" opacity="0.75" />'


def studio():
    murs = [corps(), porte(), fenetre("d", 1.5, 6.1, 1.75, 5.35, montants=2, traverse=0.68), guirlande()]
    return dict(sol=sol(), murs="".join(murs), battants=battants(), devant=marche() + arbuste(XC + 2.75, W + 0.75, ZT), toit=toit_plat(HS) + verriere(2.1, 5.3, 2.1, 5.3, HS + 0.33))


FACADES = dict(immeuble=immeuble, maison=maison, studio=studio, choisie=choisie)
VIEWBOX = "145 -30 490 660"  # celui de la façade choisie
CLASSES = dict(sol="ext-sol", murs="ext-murs", battants="ext-battant", devant="ext-marche", toit="ext-toit")


def dessine(nom, viewbox):
    corps_svg = S.avec_defs(lambda: "".join(f'<g class="{CLASSES[k]}">{v}</g>' for k, v in FACADES[nom]().items()))
    # Des identifiants à soi : la façade se pose dans une copie de la pièce, qui a les siens
    corps_svg = re.sub(r'\bid="', 'id="ext-', corps_svg).replace("url(#", "url(#ext-")
    corps_svg = allege.allege(corps_svg)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}"><g class="ext" data-viewbox="{viewbox}">{corps_svg}</g></svg>'


if __name__ == "__main__":
    page = open(sys.argv[1], encoding="utf-8").read()
    debut, fin = "<!-- IMMEUBLE -->", "<!-- /IMMEUBLE -->"
    i, j = page.index(debut) + len(debut), page.index(fin)
    svg = dessine("choisie", VIEWBOX)
    open(sys.argv[1], "w", encoding="utf-8").write(page[:i] + '\n  <template id="immeuble">' + svg + "</template>\n  " + page[j:])
    print("façade insérée,", len(svg), "caractères")
