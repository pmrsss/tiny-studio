"""Les meubles de Tiny Studio repensés d'après les sept photos d'appartements envoyées par Pauline le
21 décembre 2026, à valider un à un sur la planche meubles-inspirations.html avant d'entrer dans la pièce.

Ce que disent les photos : un appartement parisien des années 70 revisité. Du noyer pour les grands
rangements, bas et longs ; le chrome en tubes, en dômes et en boules ; des murs blanc chaud ; des
accents bordeaux et prune, un vert mousse ; des formes dodues aux pieds épais. Le noir des photos
(fauteuil Barcelona, cadre du miroir, pouf graphique) passe au chrome, au noyer ou au bordeaux : ni
sombre ni saturé. Les tableaux ne sont pas repris.

Le côté mignon reste celui du niveau 3 : des volumes trapus aux angles très ronds, trois tons par
volume, un trait de lumière. Chaque fonction garde le repère et l'emprise du meuble qu'elle remplace,
pour que la disposition B de piece_par_defaut la pose à sa place. V choisit la variante dessinée.
"""
import math

import famille
import piece_par_defaut as P

V = dict(dressing="noyer", biblio="casiers", deco="enfilade", coiffeuse="grand", tabouret="olive")

NOYER = P.NOYER_MOYEN
CREME = dict(haut="#FBF5EA", face="#EEE3CF", cote="#D5C5A7", fond="#A08C6A", reflet="#FFFFFF")
PRUNE = ("#B86A86", "#9C4F6C", "#7C3A54")  # le vase, des photos 1 et 2, adouci
OPALINE = ("#FBF4E8", "#EFE2CC", "#FFFFFF")  # la lampe globe de la photo 2


# ---------- Les petites pièces communes ----------

def creux_x(xf, ya, yb, z, bois):
    """Une poignée en creux sur une façade tournée vers +x : une gorge d'ombre et sa lèvre de lumière."""
    return (P.trait([(xf, ya, z), (xf, yb, z)], bois["fond"], 2.2, 0.5)
            + P.trait([(xf, ya, z - 0.04), (xf, yb, z - 0.04)], bois["reflet"], 1.0, 0.55))


def creux_y(yf, xa, xb, z, bois):
    """La même poignée en creux, sur une façade tournée vers +y."""
    return (P.trait([(xa, yf, z), (xb, yf, z)], bois["fond"], 2.2, 0.5)
            + P.trait([(xa, yf, z - 0.04), (xb, yf, z - 0.04)], bois["reflet"], 1.0, 0.45))


def barre_chrome_x(xf, ya, yb, z):
    return (P.trait([(xf, ya, z), (xf, yb, z)], P.CHROMES[0], 3.0, 1)
            + P.trait([(xf, ya + 0.02, z + 0.012), (xf, yb - 0.02, z + 0.012)], P.CHROMES[2], 1.1, 0.95))


def veinage_x(xf, ya, yb, za, zb, bois, graine):
    """Deux traits de veinage sur une façade de noyer tournée vers +x."""
    import random
    rng = random.Random(graine)
    out = []
    for k in range(2):
        z = za + (zb - za) * (0.3 + 0.4 * k) + rng.uniform(-0.04, 0.04)
        out.append(P.courbe((xf, ya + 0.12, z), (xf, yb - 0.12, z + rng.uniform(-0.05, 0.05)), rng.uniform(-2, 2), bois["grain"], 0.9, 0.28))
    return "".join(out)


def veinage_y(yf, xa, xb, za, zb, bois, graine):
    import random
    rng = random.Random(graine)
    out = []
    for k in range(2):
        z = za + (zb - za) * (0.3 + 0.4 * k) + rng.uniform(-0.04, 0.04)
        out.append(P.courbe((xa + 0.12, yf, z), (xb - 0.12, yf, z + rng.uniform(-0.05, 0.05)), rng.uniform(-2, 2), bois["grain"], 0.9, 0.25))
    return "".join(out)


def lampe_globe(cx, cy, z, r=0.3):
    """La lampe globe en opaline de la photo 2, sur un petit socle de noyer."""
    out = [P.cylindre(cx, cy, z, z + 0.1, 0.13, P.tons(NOYER))]
    sx, sy = P.p(cx, cy, z + 0.08 + r)
    R = r * P.S
    out.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{R:.1f}" fill="{OPALINE[1]}" />'
               f'<circle cx="{sx + R * 0.12:.1f}" cy="{sy - R * 0.1:.1f}" r="{R * 0.84:.1f}" fill="{OPALINE[0]}" />'
               f'<path d="M{sx + R * 0.2:.1f} {sy - R * 0.62:.1f} Q{sx + R * 0.58:.1f} {sy - R * 0.5:.1f} {sx + R * 0.66:.1f} {sy - R * 0.12:.1f}" '
               f'stroke="#FFFFFF" stroke-width="2.2" fill="none" stroke-linecap="round" opacity="0.9" />')
    return "".join(out)


def vase_prune(cx, cy, z, fleurs=True):
    """Le vase à étages de la photo 2, en prune adoucie, et un bouquet de gypsophile."""
    out = []
    for (h0, h1, r) in ((0, 0.16, 0.13), (0.16, 0.34, 0.15), (0.34, 0.5, 0.1)):
        out.append(P.cylindre(cx, cy, z + h0, z + h1, r, PRUNE))
    if fleurs:
        a = P.p(cx, cy, z + 0.48)
        for (dx, dy, n) in ((-9, -26, 5), (2, -32, 6), (10, -22, 5)):
            out.append(f'<path d="M{a[0]:.1f} {a[1]:.1f} Q{a[0] + dx * 0.4:.1f} {a[1] + dy * 0.6:.1f} {a[0] + dx:.1f} {a[1] + dy:.1f}" stroke="#8E9A6A" stroke-width="1.1" fill="none" />')
            for k in range(n):
                ang = 2 * math.pi * k / n
                out.append(f'<circle cx="{a[0] + dx + 4 * math.cos(ang):.1f}" cy="{a[1] + dy + 3 * math.sin(ang):.1f}" r="1.8" fill="#FFFFFF" />')
    return "".join(out)


def boule_ceramique(cx, cy, z, r=0.17):
    sx, sy = P.p(cx, cy, z + r)
    R = r * P.S
    return (f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{R:.1f}" fill="#E2D5BF" />'
            f'<circle cx="{sx + R * 0.14:.1f}" cy="{sy - R * 0.12:.1f}" r="{R * 0.8:.1f}" fill="#F4ECDF" />')


def coupe_chrome(cx, cy, z):
    """La coupe chromée de la photo 2, basse et bombée."""
    sx, sy = P.p(cx, cy, z)
    return (f'<path d="M{sx - 11:.1f} {sy - 6:.1f} Q{sx - 10:.1f} {sy + 3:.1f} {sx:.1f} {sy + 3:.1f} Q{sx + 10:.1f} {sy + 3:.1f} {sx + 11:.1f} {sy - 6:.1f} Z" fill="{P.CHROME}" />'
            f'<ellipse cx="{sx:.1f}" cy="{sy - 6:.1f}" rx="11" ry="4" fill="{P.CHROMES[0]}" />'
            f'<path d="M{sx + 3:.1f} {sy - 1:.1f} Q{sx + 7:.1f} {sy:.1f} {sx + 9:.1f} {sy - 4:.1f}" stroke="#FFFFFF" stroke-width="1.4" fill="none" stroke-linecap="round" />')


def pile_livres(x0, x1, y0, y1, z, couleurs):
    out = []
    for k, c in enumerate(couleurs):
        out.append(P.boite(x0 + k * 0.03, x1 - k * 0.02, y0 + k * 0.02, y1 - k * 0.03, z, z + 0.12, c, r=3))
        z += 0.12
    return "".join(out), z


# ---------- Le dressing : la tringle chromée au mur, une commode basse dessous ----------

def dressing(meuble, badge):
    """Photo 5 : la tringle chromée fixée au mur, et dessous une commode basse à six tiroirs. En noyer à
    poignées en creux, ou laquée crème à barres chromées comme sur la photo. Un socle en retrait la
    décolle du sol ; rien dessus, les vêtements tombent jusqu'au plateau."""
    noyer = V["dressing"] == "noyer"
    K = NOYER if noyer else CREME
    T = P.tons(K)
    dep, y0, y1 = 1.2, 0.8, 3.5
    zs, zt = 0.16, 1.55
    zr, xm = 4.6, 0.66
    ya, yb = y0 + 0.12, y1 - 0.12
    out = [P.ombre_portee(0, dep, y0, y1, 1.6), P.ombre_mur(yb + 0.06, zt + 0.25, 0.7, 0.06)]

    def bras(y):
        arc = [(0.12 + (xm - 0.12) * math.sin(a), y, zr + 0.5 * math.cos(a)) for a in [math.pi / 2 * i / 12 for i in range(13)]]
        return (P.boite(0.0, 0.12, y - 0.06, y + 0.06, zr + 0.42, zr + 0.58, (P.CHROMES[2], P.CHROME, P.CHROMES[0]), r=1)
                + P.trait(arc, "#8E959D", 3.4, 1) + P.trait(arc[:9], P.CHROMES[2], 1.2, 0.9))

    out.append(bras(ya))
    socle = (K["face"], K["cote"], K["fond"])
    out.append(P.boite(0, dep - 0.14, y0 + 0.14, y1 - 0.14, 0, zs + 0.02, socle, r=2))
    out.append(P.boite(0, dep, y0, y1, zs, zt, T, r=P.N["r"], bombe=P.N["bombe"]))
    out.append(P.trait([(dep + 0.004, y0 + 0.12, zt - 0.02), (dep + 0.004, y1 - 0.12, zt - 0.02)], K["reflet"], 1.8, 0.8))
    xf = dep + 0.006
    for r_ in range(1, 3):
        zc = zs + (zt - zs) * r_ / 3
        out.append(famille.joints([(xf, y0 + 0.06, zc), (xf, y1 - 0.06, zc)]))
    yc = (y0 + y1) / 2
    out.append(famille.joints([(xf, yc, zs + 0.06), (xf, yc, zt - 0.04)]))
    for r_ in range(3):
        za, zb = zs + (zt - zs) * r_ / 3, zs + (zt - zs) * (r_ + 1) / 3
        for (a, b) in ((y0, yc), (yc, y1)):
            if noyer:
                out.append(veinage_x(xf, a, b, za, zb, K, int(a * 10 + r_)))
                out.append(creux_x(xf, a + 0.2, b - 0.2, zb - 0.09, K))
            else:
                m = (a + b) / 2
                out.append(barre_chrome_x(xf + 0.004, m - 0.22, m + 0.22, zb - 0.16))
    n = len(P.VETEMENTS)
    crochets = []
    for k, (sorte, longueur, c) in enumerate(P.VETEMENTS):
        y = y0 + 0.35 + k * ((y1 - y0 - 0.7) / (n - 1))
        z_epaule = zr - 0.42
        out.append(P.cintre(y, xm, z_epaule))
        crochets.append(P.crochet(y, xm, zr, z_epaule))
        out.append(P.vetement(y, xm - 0.46, xm + 0.46, z_epaule, sorte, longueur, c))
    out.append(P.trait([(xm, ya - 0.08, zr), (xm, yb + 0.08, zr)], "#8E959D", 3.4, 1))
    out.append(P.trait([(xm, ya - 0.08, zr + 0.03), (xm, yb + 0.08, zr + 0.03)], P.CHROMES[2], 1.2, 0.9))
    out.extend(crochets)
    out.append(bras(yb))
    out.append(badge("dressing", 0.65, (y0 + y1) / 2, zr + 1.0))
    return meuble("dressing", "".join(out))


# ---------- La bibliothèque ----------

COUVERTURES = [P.LIVRES[i] for i in (0, 1, 4, 5, 0, 2, 1, 4)] + [PRUNE]  # sans le cobalt, qui criait sur le noyer


def livres_fins(a, b, d0, d1, z, haut, graine, long_x=False):
    """Une rangée de livres fins et serrés, de hauteurs variées : le long du mur de gauche (le dos tourné
    vers +x), ou le long de x (le dos tourné vers +y) pour un meuble du mur de droite."""
    import random
    rng = random.Random(graine)
    out, u = [], a
    while u < b - 0.08:
        w = min(rng.uniform(0.09, 0.15), b - u)
        c = rng.choice(COUVERTURES)
        h = haut * rng.uniform(0.78, 1.0)
        if long_x:
            out.append(P.boite(u, u + w, d0, d1, z, z + h, (c[0], c[1], c[1]), r=1.5))
        else:
            out.append(P.boite(d0, d1, u, u + w, z, z + h, (c[0], c[1], c[2]), r=1.5))
        u += w
    return "".join(out)


def casier(x0, x1, ya, yb, z, haut, k):
    """Ce qui se range dans une case de la bibliothèque, selon son rang."""
    if k == 0:
        return livres_fins(ya + 0.04, yb - 0.04, x0 + 0.2, x1 - 0.06, z, haut * 0.82, 50)
    if k == 1:
        s, _ = pile_livres(x0 + 0.2, x1 - 0.08, yb - 0.6, yb - 0.08, z, (COUVERTURES[0], COUVERTURES[2], COUVERTURES[1]))
        return livres_fins(ya + 0.04, ya + 0.6, x0 + 0.2, x1 - 0.06, z, haut * 0.8, 51) + s
    if k == 2:
        return vase_prune(x0 + 0.45, ya + 0.3, z, fleurs=False) + livres_fins(ya + 0.62, yb - 0.04, x0 + 0.2, x1 - 0.06, z, haut * 0.78, 52)
    return livres_fins(ya + 0.04, ya + 0.7, x0 + 0.2, x1 - 0.06, z, haut * 0.8, 53) + boule_ceramique(x0 + 0.45, yb - 0.3, z, 0.15)


def biblio_casiers():
    """Photos 3 et 4 : une colonne de quatre casiers en noyer, un cadre épais aux angles ronds. Des livres
    fins serrés, une pile couchée, le vase prune, une boule de céramique."""
    K = NOYER
    T = P.tons(K)
    x0, x1, y0, y1 = 0.05, 0.85, 4.0, 5.4
    ep, zb, zt = 0.14, 0.22, 4.9
    niveaux = [zb + (zt - zb) * k / 4 for k in range(5)]
    out = [P.ombre_portee(x0, x1 + 0.1, y0, y1, 4.0, 0.14), P.ombre_mur(y1, 4.6, 0.8, 0.05)]
    # Le fond des cases, le côté droit, puis les cases de bas en haut
    out.append(P.face([(x0, y0, zb), (x0, y1, zb), (x0, y1, zt), (x0, y0, zt)], K["face"]))
    out.append(P.face([(x0, y0, zb), (x0, y1, zb), (x0, y1, zt), (x0, y0, zt)], P.OMBRE, extra=' opacity="0.14"'))
    out.append(P.boite(x0, x1, y0, y0 + ep, 0.0, zt, T, r=2))
    for r_ in range(4):
        out.append(P.boite(x0, x1, y0 + ep - 0.01, y1 - ep + 0.01, niveaux[r_] - ep, niveaux[r_], T, r=1))
        out.append(P.trait([(x1 + 0.004, y0 + ep, niveaux[r_] - 0.01), (x1 + 0.004, y1 - ep, niveaux[r_] - 0.01)], K["reflet"], 1.2, 0.6))
        out.append(casier(x0, x1, y0 + ep, y1 - ep, niveaux[r_], niveaux[r_ + 1] - niveaux[r_] - ep, r_))
    # Le côté gauche et le dessus, le socle
    out.append(P.boite(x0, x1, y1 - ep, y1, 0.0, zt, T, r=2))
    out.append(P.boite(x0, x1, y0, y1, zt, zt + ep + 0.04, T, r=P.N["rp"] + 3, bombe=P.N["bombe"]))
    out.append(P.trait([(x1 + 0.004, y0 + 0.1, zt + ep), (x1 + 0.004, y1 - 0.1, zt + ep)], K["reflet"], 1.8, 0.8))
    out.append(P.boite(x0, x1 - 0.06, y0 + 0.05, y1 - 0.05, 0.0, zb - ep, (K["face"], K["cote"], K["fond"]), r=2))
    return "".join(out), zt + ep + 0.04


def biblio_tablettes():
    """Photo 6 : de grosses tablettes crème qui sortent du mur, sans montant, au-dessus d'un bas de noyer à
    deux portes."""
    K, C = NOYER, CREME
    x0, x1, y0, y1 = 0.0, 0.92, 4.0, 5.4
    zt = 1.45
    out = [P.ombre_portee(x0, x1, y0, y1, 1.5, 0.2), P.ombre_mur(y1, 1.8, 0.7, 0.06)]
    out.append(P.boite(x0, x1 - 0.1, y0 + 0.08, y1 - 0.08, 0, 0.16, (K["face"], K["cote"], K["fond"]), r=2))
    out.append(P.boite(x0, x1, y0, y1, 0.14, zt, P.tons(K), r=P.N["r"], bombe=P.N["bombe"]))
    xf = x1 + 0.006
    ym = (y0 + y1) / 2
    out.append(famille.joints([(xf, ym, 0.2), (xf, ym, zt - 0.04)]))
    for (a, b) in ((y0, ym), (ym, y1)):
        out.append(veinage_x(xf, a, b, 0.2, zt, K, int(a * 10)))
    out.append(P.trait([(xf, ym - 0.1, zt - 0.2), (xf, ym - 0.1, zt - 0.6)], K["fond"], 2.2, 0.5))
    out.append(P.trait([(xf, ym + 0.1, zt - 0.2), (xf, ym + 0.1, zt - 0.6)], K["fond"], 2.2, 0.5))
    out.append(P.trait([(xf, y0 + 0.12, zt - 0.02), (xf, y1 - 0.12, zt - 0.02)], K["reflet"], 1.8, 0.8))
    out.append(lampe_globe(0.48, y0 + 0.45, zt, 0.26))
    s, _ = pile_livres(0.2, 0.75, y1 - 0.7, y1 - 0.15, zt, (P.LIVRES[1], P.LIVRES[0]))
    out.append(s)
    ep, xt = 0.2, 0.78
    for k, z in enumerate((2.35, 3.35, 4.35)):
        out.append(P.boite(0.0, xt, y0 - 0.05, y1 + 0.05, z, z + ep, P.tons(C), r=P.N["rp"] + 3, bombe=P.N["bombe"]))
        out.append(P.trait([(xt + 0.004, y0 + 0.08, z + ep - 0.02), (xt + 0.004, y1 - 0.08, z + ep - 0.02)], "#FFFFFF", 1.8, 0.9))
        zz = z + ep
        if k == 0:
            out.append(livres_fins(y0 + 0.05, y0 + 0.95, 0.22, xt - 0.04, zz, 0.7, 61))
            out.append(boule_ceramique(0.4, y1 - 0.22, zz))
        elif k == 1:
            out.append(vase_prune(0.4, y0 + 0.3, zz))
            out.append(livres_fins(y0 + 0.62, y1 - 0.05, 0.22, xt - 0.04, zz, 0.68, 62))
        else:
            out.append(livres_fins(y0 + 0.3, y1 - 0.3, 0.22, xt - 0.04, zz, 0.62, 63))
    return "".join(out), 4.35 + ep


def bibliotheque(meuble, badge):
    if V["biblio"] == "chrome":
        return P._biblio_colonne(meuble, badge)
    s, zh = biblio_casiers() if V["biblio"] == "casiers" else biblio_tablettes()
    return meuble("bibliotheque", s + badge("bibliotheque", 0.45, 4.7, zh + 0.9))


# ---------- La commode de la déco, sous la fenêtre ----------

NICHES = [0]  # le compteur des découpes de niche : un identifiant unique dans toute la page


def enfilade(meuble, badge):
    """Photo 2 : une enfilade basse en noyer sur un socle en retrait. Une niche de livres debout à chaque
    bout, deux tiroirs à poignée en creux au milieu. Dessus, la lampe globe, une pile de livres, le vase
    prune et sa gypsophile, la coupe chromée. La façade, tournée vers +y, est à l'ombre."""
    K = NOYER
    T = P.tons(K)
    x0, x1, y0, y1 = 2.85, 5.15, 0.14, 1.1
    zs, zt = 0.16, 1.6
    out = [P.ombre_portee(x0, x1, y0, y1, 1.6, 0.2)]
    out.append(P.boite(x0 + 0.14, x1 - 0.14, y0, y1 - 0.14, 0, zs + 0.02, (K["face"], K["cote"], K["fond"]), r=2))
    out.append(P.boite(x0, x1, y0, y1, zs, zt, T, r=P.N["r"], bombe=P.N["bombe"]))
    yf = y1 + 0.006
    a, b = x0 + 0.72, x1 - 0.72
    # Les deux niches : le creux dans l'ombre, la tablette éclairée, les livres
    for (na, nb, g) in ((x0 + 0.1, a - 0.05, 71), (b + 0.05, x1 - 0.1, 72)):
        za, zb = zs + 0.1, zt - 0.1
        out.append(P.face([(na, yf, za), (nb, yf, za), (nb, yf, zb), (na, yf, zb)], K["fond"], r=4, extra=' opacity="0.75"'))
        # Les livres, découpés à l'ouverture de la niche : on ne les voit que par elle
        NICHES[0] += 1
        ident = f"niche-{NICHES[0]}"
        ouverture = " ".join(f"{u:.1f},{v:.1f}" for u, v in (P.p(na, yf, za), P.p(nb, yf, za), P.p(nb, yf, zb), P.p(na, yf, zb)))
        P.DEFS.append(f'<clipPath id="{ident}"><polygon points="{ouverture}" /></clipPath>')
        out.append(f'<g clip-path="url(#{ident})">' + livres_fins(na + 0.03, nb - 0.02, y1 - 0.5, y1 - 0.1, za, (zb - za) * 0.86, g, long_x=True) + "</g>")
        out.append(P.trait([(na + 0.02, yf + 0.002, za), (nb - 0.02, yf + 0.002, za)], K["reflet"], 1.4, 0.5))
    # Les deux tiroirs du milieu
    zm = (zs + zt) / 2
    out.append(famille.joints([(a, yf, zs + 0.06), (a, yf, zt - 0.04)]))
    out.append(famille.joints([(b, yf, zs + 0.06), (b, yf, zt - 0.04)]))
    out.append(famille.joints([(a + 0.02, yf, zm), (b - 0.02, yf, zm)]))
    for (za, zb) in ((zs, zm), (zm, zt)):
        out.append(veinage_y(yf, a, b, za, zb, K, int(za * 10)))
        out.append(creux_y(yf, a + 0.15, b - 0.15, zb - 0.09, K))
    out.append(P.trait([(x0 + 0.12, yf, zt - 0.02), (x1 - 0.12, yf, zt - 0.02)], K["reflet"], 1.6, 0.6))
    out.append(P.trait([(x1 + 0.004, y0 + 0.1, zt - 0.02), (x1 + 0.004, y1 - 0.1, zt - 0.02)], K["reflet"], 1.8, 0.85))
    # Ce qui est posé dessus
    out.append(lampe_globe(x0 + 0.42, y0 + 0.5, zt))
    s, zp = pile_livres(x0 + 0.95, x0 + 1.55, y0 + 0.28, y0 + 0.78, zt, (P.LIVRES[1], P.LIVRES[0]))
    out.append(s)
    out.append(vase_prune(x0 + 1.25, y0 + 0.52, zp))
    out.append(coupe_chrome(x1 - 0.42, y0 + 0.6, zt))
    out.append(badge("deco", (x0 + x1) / 2, (y0 + y1) / 2, zt + 2.0))
    return meuble("deco", "".join(out))


def deco(meuble, badge):
    return enfilade(meuble, badge) if V["deco"] == "enfilade" else P._commode_metal(meuble, badge)


# ---------- La coiffeuse et son tabouret ----------

def tabouret_olive(px, py):
    """Le tabouret dodu en chenille vert olive, choisi par Pauline le 20 décembre 2026 : le vert mousse des photos."""
    C = P.CHENILLE
    out = [P.ombre_portee(px - 0.4, px + 0.4, py - 0.4, py + 0.4, 1.1, 0.15)]
    e = 0.16
    for (dx, dy) in ((-e, -e), (e, -e), (-e, e), (e, e)):
        out.append(P.cylindre(px + dx, py + dy, 0, 0.6, 0.13, C))
    out.append(P.cylindre(px, py, 0.55, 0.92, 0.42, C))
    out.append(P.cylindre(px, py, 0.92, 1.0, 0.38, (C[0], C[0], C[1])))
    sx, sy = P.p(px, py, 1.0)
    out.append(f'<path d="M{sx + 3:.1f} {sy - 5:.1f} Q{sx + 11:.1f} {sy - 4:.1f} {sx + 14:.1f} {sy + 1:.1f}" stroke="#FFFFFF" stroke-width="2" fill="none" stroke-linecap="round" opacity="0.5" />')
    return "".join(out)


def tabouret_graphique(px, py):
    """Photo 7 : le pouf cube au motif graphique, en bouclette crème et larges vagues bordeaux plutôt qu'en
    noir, aux angles très ronds comme un coussin."""
    d, h = 0.4, 0.95
    x0, x1, y0, y1 = px - d, px + d, py - d, py + d
    out = [P.ombre_portee(x0, x1, y0, y1, 1.0, 0.16)]
    out.append(P.boite(x0, x1, y0, y1, 0, h, ("#FBF4E8", "#F1E6D3", "#DDCFB6"), r=P.N["r"] + 4, bombe=0.03))
    encre = P.MALLE[1]
    # Des vagues verticales sur les deux faces visibles, puis deux sur le dessus
    n = 16
    for k in range(2):
        u = 0.26 + 0.3 * k
        vague_x = [(x1 + 0.006, y0 + u + 0.07 * math.sin(t / n * 2 * math.pi + k * 2), 0.1 + t * (h - 0.2) / n) for t in range(n + 1)]
        vague_y = [(x0 + u + 0.07 * math.sin(t / n * 2 * math.pi + k * 2 + 1), y1 + 0.006, 0.1 + t * (h - 0.2) / n) for t in range(n + 1)]
        out.append(P.trait(vague_x, encre, 6.5, 0.92))
        out.append(P.trait(vague_y, encre, 6.5, 0.88))
    out.append(P.trait([(x0 + 0.14 + t * 0.52 / n, y0 + 0.4 + 0.08 * math.sin(t / n * 2 * math.pi), h + 0.004) for t in range(n + 1)], encre, 6.0, 0.92))
    return "".join(out)


def coiffeuse(meuble, badge):
    """Photo 7 : une console en noyer fixée au mur, à deux tiroirs, sans pieds. Au-dessus, le grand miroir
    debout aux angles ronds, cerclé de chrome plutôt que de noir ; ou le miroir bombé chromé de la photo 2.
    Le vase d'hortensias à gauche, la coupelle ; devant, le tabouret."""
    K = NOYER
    T = P.tons(K)
    x0, x1, y0, y1 = 8.95, 11.25, 0.1, 0.85
    zc, zt = 1.5, 1.92
    tourne = P.ECHANGE[0]
    cm = (x0 + x1) / 2
    out = [P.ombre_portee(x0, x1, y0, y1, 1.0, 0.1)]
    grand = V["coiffeuse"] == "grand"
    if grand:
        ga, gb, za, zb = cm - 0.82, cm + 0.82, 0.3, 5.5
        for (e, c) in ((0.0, "#8E959D"), (0.03, P.CHROME), (0.08, P.VERRE)):
            out.append(P.face([(ga + e, 0.02 + e * 0.1, za + e), (gb - e, 0.02 + e * 0.1, za + e), (gb - e, 0.02 + e * 0.1, zb - e), (ga + e, 0.02 + e * 0.1, zb - e)], c, r=14))
        for (u0, v0, u1, v1, larg) in ((0.25, 4.4, 0.75, 3.6, 4), (0.45, 3.4, 0.7, 3.0, 2.4)):
            a_, b_ = P.p(ga + u0, 0.035, v0), P.p(ga + u1, 0.035, v1)
            out.append(f'<path d="M{a_[0]:.1f} {a_[1]:.1f} L{b_[0]:.1f} {b_[1]:.1f}" stroke="#FFFFFF" stroke-width="{larg}" stroke-linecap="round" opacity="0.7" />')
    # La console : une ombre douce sous elle sur le mur, puis le caisson
    out.append(P.face([(x0 + 0.1, 0.01, zc - 0.25), (x1 - 0.1, 0.01, zc - 0.25), (x1 - 0.1, 0.01, zc), (x0 + 0.1, 0.01, zc)], P.OMBRE, r=8, extra=' opacity="0.08"'))
    out.append(P.boite(x0, x1, y0, y1, zc, zt, T, r=P.N["rp"] + 4, bombe=P.N["bombe"]))
    yf = y1 + 0.006
    out.append(famille.joints([(cm, yf, zc + 0.05), (cm, yf, zt - 0.04)]))
    for (a, b) in ((x0, cm), (cm, x1)):
        out.append(veinage_y(yf, a, b, zc, zt, K, int(a * 10)))
        out.append(creux_y(yf, a + 0.2, b - 0.2, zc + 0.08, K))
    out.append(P.trait([(x0 + 0.12, yf, zt - 0.02), (x1 - 0.12, yf, zt - 0.02)], K["reflet"], 1.6, 0.7))
    zh = zt
    if not grand:
        ym, rm = 0.02, 0.6
        zm = zh + 0.5 + rm
        out.append(P.disque(P.cercle_y(cm, ym, zm, rm + 0.04), P.CHROMES[0]))
        out.append(P.disque(P.cercle_y(cm, ym + 0.01, zm, rm), P.CHROME))
        out.append(P.disque(P.cercle_y(cm + 0.1, ym + 0.02, zm + 0.08, rm * 0.62), "#DDE1E6"))
        out.append(P.disque(P.cercle_y(cm + 0.18, ym + 0.03, zm + 0.16, rm * 0.28), "#F4F6F8"))
        a_, b_ = P.p(cm - rm * 0.55, ym + 0.03, zm - rm * 0.3), P.p(cm - rm * 0.1, ym + 0.03, zm - rm * 0.72)
        out.append(f'<path d="M{a_[0]:.1f} {a_[1]:.1f} Q{(a_[0] + b_[0]) / 2 - 4:.1f} {(a_[1] + b_[1]) / 2 + 4:.1f} {b_[0]:.1f} {b_[1]:.1f}" stroke="#8E959D" stroke-width="3" fill="none" stroke-linecap="round" opacity="0.55" />')
    xv = x1 - 0.42 if tourne else x0 + 0.42
    sens = 1 if tourne else -1
    yv = 0.42
    out.append(P.cylindre(xv, yv, zh, zh + 0.72, 0.11, ("#FBF7F0", "#F2ECE2", "#DCD2C2")))
    for (dx, haut, graine) in ((sens * 0.36, 1.45, 41), (-sens * 0.14, 1.3, 42)):
        a, b = P.p(xv, yv, zh + 0.7), P.p(xv + dx, yv, zh + 0.7 + haut)
        sx = 1 if b[0] > a[0] else -1
        out.append(f'<path d="M{a[0]:.1f} {a[1]:.1f} Q{(a[0] + b[0]) / 2 + sx * 2:.1f} {(a[1] + b[1]) / 2:.1f} {b[0]:.1f} {b[1]:.1f}" stroke="#7E8A55" stroke-width="1.6" fill="none" stroke-linecap="round" />')
        out.append(P.hortensia(b[0], b[1], graine))
    xc = x0 + 0.7 if tourne else x1 - 0.7
    out.append(coupe_chrome(xc, 0.5, zh))
    px, py = cm, 1.5
    out.append(tabouret_olive(px, py) if V["tabouret"] == "olive" else tabouret_graphique(px, py))
    out.append(badge("coiffeuse", cm, 0.02, (5.5 if grand else zh + 2.2) + 0.9))
    return meuble("coiffeuse", "".join(out))


def installe():
    """Met ces meubles à la place de ceux du générateur, le temps d'un dessin. Les anciens restent
    appelables, pour la comparaison."""
    if not hasattr(P, "_biblio_colonne"):
        P._biblio_colonne, P._commode_metal = P.biblio_colonne, P.commode_metal
    P.dressing_ouvert, P.biblio_colonne, P.commode_metal, P.coiffeuse = dressing, bibliotheque, deco, coiffeuse
