"""Les meubles de Tiny Studio redessinés comme une famille (proposition du 20 décembre 2026, à valider par
Pauline). Chaque meuble à caisson suit les mêmes règles, dans l'esprit du niveau 3 « plus mignon » du
16 octobre 2026 :
- un corps laqué, aux angles très ronds : la laque claire de la palette, ou son accent pour la commode ;
- un plateau de bois épais qui déborde un peu, le même bois que les tablettes de la bibliothèque ;
- des pieds en galette, dans ce bois ; la coiffeuse, qui doit laisser passer les genoux, a des pieds bobine ;
- un bouton rond chromé par tiroir ou abattant, le seul métal avec la tringle et le cercle du miroir.
Un clin d'œil aux tendances par meuble, à la demande de Pauline : la commode cannelée, les pieds bobine
de la coiffeuse, le tapis damier ; les tubes chromés, la lampe champignon et le tabouret dodu y étaient déjà.
Les formes des photos de Pauline restent : la commode à quatre abattants, le dressing ouvert à tringle
murale et commode à six tiroirs, la console à deux tiroirs et son miroir rond, la malle, le tabouret.

Les couleurs sont lues au moment du dessin dans piece_par_defaut : BEIGE (la laque claire), PISTACHE
(l'accent de la commode), MOBILIER (le bois). planche_proposition.py les règle pour chaque direction.
"""
import math
import random

import piece_par_defaut as P


def galettes(points, bois, haut=0.22):
    return "".join(P.pied(x, y, haut, bois) for (x, y) in points)


def bouton_rond(x, y, z, r=2.8):
    bx, by = P.p(x, y, z)
    return (f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{r}" fill="{P.CHROME}" stroke="{P.CHROMES[0]}" stroke-width="0.8" />'
            f'<circle cx="{bx - 0.7:.1f}" cy="{by - 0.8:.1f}" r="0.9" fill="{P.CHROMES[2]}" />')


def plateau(x0, x1, y0, y1, z, bois, ep=0.16, deborde=0.06):
    """Le plateau de bois commun à tous les meubles, avec ses deux reflets d'arête. Renvoie (dessin, dessus)."""
    d = deborde
    s = P.boite(x0 - d, x1 + d, y0 - d, y1 + d, z, z + ep, P.tons(bois), r=P.N["rp"] + 3, bombe=P.N["bombe"])
    s += P.trait([(x0 + 0.15, y1 + d + 0.005, z + ep - 0.02), (x1 - 0.15, y1 + d + 0.005, z + ep - 0.02)], bois["reflet"], 2.0, 0.8)
    s += P.trait([(x1 + d + 0.005, y0 + 0.12, z + ep - 0.02), (x1 + d + 0.005, y1 - 0.12, z + ep - 0.02)], bois["reflet"], 2.0, 0.85)
    return s, z + ep


def jambe_bobine(px, py, z1, bois, r=0.085, pas=0.17):
    """Un pied tourné en bobine, la tendance du mobilier « bobbin » : une pile de perles de bois, de la
    plus basse à la plus haute, chacune avec son reflet du côté de la fenêtre."""
    out = []
    z = pas / 2
    rx = 1.2247 * r * P.S
    while z < z1:
        bx, by = P.p(px, py, z)
        out.append(f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{rx:.1f}" ry="{pas * P.S * 0.62:.1f}" fill="{bois["cote"]}" />'
                   f'<ellipse cx="{bx + rx * 0.25:.1f}" cy="{by - 0.6:.1f}" rx="{rx * 0.62:.1f}" ry="{pas * P.S * 0.5:.1f}" fill="{bois["face"]}" />'
                   f'<ellipse cx="{bx + rx * 0.45:.1f}" cy="{by - 1.2:.1f}" rx="{rx * 0.18:.1f}" ry="{pas * P.S * 0.28:.1f}" fill="{bois["reflet"]}" opacity="0.7" />')
        z += pas
    return "".join(out)


def tapis_damier(x0, x1, y0, y1, clair, fonce, bord, n=(6, 6)):
    """Le grand tapis damier, la tendance des tapis tuftés et le tapis que Pauline avait retenu en octobre :
    une bordure, des carreaux alternés, l'épaisseur du tapis sur les deux tranches visibles."""
    e, m = 0.07, 0.22
    out = [P.disque([(x0 + 0.12, y0 + 0.2, 0), (x1 + 0.12, y0 + 0.2, 0), (x1 + 0.12, y1 + 0.2, 0), (x0 + 0.12, y1 + 0.2, 0)], P.OMBRE, ' opacity="0.1"')]
    out.append(P.boite(x0, x1, y0, y1, 0, e, (bord, bord, bord), r=4))
    nx, ny = n
    w, h = (x1 - x0 - 2 * m) / nx, (y1 - y0 - 2 * m) / ny
    for i in range(nx):
        for j in range(ny):
            a, b = x0 + m + i * w, y0 + m + j * h
            out.append(P.face([(a, b, e), (a + w, b, e), (a + w, b + h, e), (a, b + h, e)], clair if (i + j) % 2 == 0 else fonce))
    out.append(P.trait([(x0 + 0.1, y1 + 0.003, e - 0.01), (x1 - 0.1, y1 + 0.003, e - 0.01)], "#FFFFFF", 1.6, 0.35))
    return "".join(out)


def joints(points, couleur=None):
    return P.trait(points, couleur or P.OMBRE, 1.3, 0.28)


# ---------- La commode de la déco ----------

def commode_famille(meuble, badge):
    """La commode de la déco : un caisson laqué dans l'accent de la palette, quatre abattants cannelés
    marqués par leurs joints, un bouton rond chacun, le plateau de bois, les galettes. Dessus, les objets
    de la photo."""
    A = P.PISTACHE
    bois = P.M("droite")
    x0, x1, y0, y1 = 2.85, 5.15, 0.16, 1.12
    zp, zt = 0.22, 1.82
    xm, zm = (x0 + x1) / 2, (zp + zt) / 2
    out = [P.ombre_portee(x0, x1, y0, y1, 2.0, 0.2)]
    out.append(galettes([(x0 + 0.22, y0 + 0.2), (x1 - 0.22, y0 + 0.2), (x0 + 0.22, y1 - 0.2), (x1 - 0.22, y1 - 0.2)], bois))
    out.append(P.boite(x0, x1, y0, y1, zp, zt, A, r=P.N["r"], bombe=P.N["bombe"]))
    yf = y1 + 0.006
    # La façade cannelée, la tendance des meubles laqués : de fines cannelures verticales sur chaque
    # abattant, une ombre et un trait de lumière, interrompues au joint du milieu
    pas = 0.1
    for (a, b) in ((x0 + 0.1, xm - 0.05), (xm + 0.05, x1 - 0.1)):
        x = a + pas / 2
        while x < b:
            for (za, zb) in ((zp + 0.1, zm - 0.05), (zm + 0.05, zt - 0.08)):
                out.append(P.trait([(x, yf, za), (x, yf, zb)], P.OMBRE, 1.1, 0.16))
                out.append(P.trait([(x + 0.035, yf, za), (x + 0.035, yf, zb)], "#FFFFFF", 0.9, 0.22))
            x += pas
    out.append(joints([(xm, yf, zp + 0.06), (xm, yf, zt - 0.04)]))
    out.append(joints([(x0 + 0.06, yf, zm), (x1 - 0.06, yf, zm)]))
    out.append(joints([(x1 + 0.006, y0 + 0.06, zm), (x1 + 0.006, y1 - 0.06, zm)]))
    for xc in ((x0 + xm) / 2, (xm + x1) / 2):
        for zh_ in (zm, zt):
            out.append(bouton_rond(xc, yf + 0.004, zh_ - 0.2))
    s, zh = plateau(x0, x1, y0, y1, zt, bois)
    out.append(s)
    out.append(P.lampe_champignon(x0 + 0.45, y0 + 0.5, zh))
    out.append(P.tasse(x0 + 1.0, y0 + 0.58, zh, P.TASSE_BEIGE))
    out.append(P.tasse(x0 + 1.35, y0 + 0.8, zh, P.TASSE_BLEUE))
    out.append(P.bouilloire(x1 - 0.3, y0 + 0.42, zh))
    out.append(badge("deco", xm, (y0 + y1) / 2, zh + 2.0))
    return meuble("deco", "".join(out))


# ---------- Le dressing ----------

def dressing_famille(meuble, badge):
    """Le dressing ouvert : la tringle chromée fixée au mur par deux bras recourbés (Pauline), et dessous la
    commode de la famille, laque claire, six tiroirs à bouton rond, plateau de bois, galettes."""
    K = P.BEIGE
    T = P.tons(K)
    bois = P.M("gauche")
    dep, y0, y1 = 1.25, 0.8, 3.5
    zp, zt = 0.22, 1.5
    zr, xm = 4.6, 0.66
    ya, yb = y0 + 0.12, y1 - 0.12
    out = [P.ombre_portee(0, dep, y0, y1, 1.6), P.ombre_mur(yb + 0.06, zt + 0.25, 0.7, 0.06)]

    def bras(y):
        arc = [(0.12 + (xm - 0.12) * math.sin(a), y, zr + 0.5 * math.cos(a)) for a in [math.pi / 2 * i / 12 for i in range(13)]]
        return (P.boite(0.0, 0.12, y - 0.06, y + 0.06, zr + 0.42, zr + 0.58, (P.CHROMES[2], P.CHROME, P.CHROMES[0]), r=1)
                + P.trait(arc, "#8E959D", 3.4, 1) + P.trait(arc[:9], P.CHROMES[2], 1.2, 0.9))

    out.append(bras(ya))
    out.append(galettes([(0.2, y0 + 0.22), (0.2, y1 - 0.22), (dep - 0.2, y0 + 0.22), (dep - 0.2, y1 - 0.22)], bois))
    out.append(P.boite(0, dep, y0, y1, zp, zt, T, r=P.N["r"], bombe=P.N["bombe"]))
    xf = dep + 0.006
    cols, rangs = 2, 3
    for c in range(1, cols):
        yc = y0 + (y1 - y0) * c / cols
        out.append(joints([(xf, yc, zp + 0.06), (xf, yc, zt - 0.04)]))
    for r_ in range(1, rangs):
        zc = zp + (zt - zp) * r_ / rangs
        out.append(joints([(xf, y0 + 0.06, zc), (xf, y1 - 0.06, zc)]))
    for r_ in range(rangs):
        zc = zp + (zt - zp) * (r_ + 1) / rangs
        for c in range(cols):
            yc = y0 + (y1 - y0) * (c + 0.5) / cols
            out.append(bouton_rond(xf + 0.004, yc, zc - 0.17, 2.4))
    s, zh = plateau(0, dep, y0, y1, zt, bois)
    out.append(s)
    out.append(P.boite_a_chapeau(0.62, y1 - 0.55, zh, 0.85))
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


# ---------- La coiffeuse ----------

def coiffeuse_famille(meuble, badge):
    """La coiffeuse : une ceinture laquée à deux tiroirs et boutons ronds, sur quatre pieds tournés en bobine
    pour laisser passer les genoux, le plateau de bois ; au mur, le miroir rond cerclé de chrome ; le vase et
    ses hortensias à gauche, la coupelle ; devant, le tabouret dodu."""
    K = P.BEIGE
    T = P.tons(K)
    bois = P.M("gauche")
    x0, x1, y0, y1 = 8.95, 11.25, 0.1, 0.85
    zc, zt = 1.45, 1.95
    out = [P.ombre_portee(x0, x1, y0, y1, 2.2, 0.22)]
    for (px, py) in ((x0 + 0.16, y0 + 0.14), (x1 - 0.16, y0 + 0.14)):
        out.append(jambe_bobine(px, py, zc, bois))
    out.append(P.boite(x0 + 0.04, x1 - 0.04, y0, y1, zc, zt, T, r=P.N["rp"] + 3, bombe=P.N["bombe"]))
    yf = y1 + 0.006
    milieu = (x0 + x1) / 2
    out.append(joints([(milieu, yf, zc + 0.05), (milieu, yf, zt - 0.04)]))
    for xc in ((x0 + milieu) / 2, (milieu + x1) / 2):
        out.append(bouton_rond(xc, yf + 0.004, (zc + zt) / 2, 2.4))
    for (px, py) in ((x0 + 0.16, y1 - 0.14), (x1 - 0.16, y1 - 0.14)):
        out.append(jambe_bobine(px, py, zc, bois))
    s, zh = plateau(x0, x1, y0, y1, zt, bois)
    out.append(s)
    tourne = P.ECHANGE[0]
    xv = x1 - 0.42 if tourne else x0 + 0.42
    cm = x0 + 0.85 if tourne else x1 - 0.85
    sens = 1 if tourne else -1
    ym, rm = 0.02, 0.62
    zm = zh + 0.45 + rm
    out.append(P.disque(P.cercle_y(cm, ym, zm, rm + 0.06), "#8E959D"))
    out.append(P.disque(P.cercle_y(cm + 0.02, ym + 0.01, zm + 0.01, rm + 0.03), P.CHROME))
    out.append(P.disque(P.cercle_y(cm, ym + 0.02, zm, rm - 0.02), P.VERRE))
    for (u0, v0, u1, v1, larg) in ((0.12, 0.3, 0.38, 0.04, 3), (0.05, 0.04, 0.2, -0.11, 2)):
        a_, b_ = P.p(cm + u0, ym + 0.03, zm + v0), P.p(cm + u1, ym + 0.03, zm + v1)
        out.append(f'<path d="M{a_[0]:.1f} {a_[1]:.1f} L{b_[0]:.1f} {b_[1]:.1f}" stroke="#FFFFFF" stroke-width="{larg}" stroke-linecap="round" opacity="0.75" />')
    yv = 0.42
    out.append(P.cylindre(xv, yv, zh, zh + 0.72, 0.11, ("#FBF7F0", "#F2ECE2", "#DCD2C2")))
    for (dx, haut, graine) in ((sens * 0.36, 1.45, 41), (-sens * 0.14, 1.3, 42)):
        a, b = P.p(xv, yv, zh + 0.7), P.p(xv + dx, yv, zh + 0.7 + haut)
        sx = 1 if b[0] > a[0] else -1
        out.append(f'<path d="M{a[0]:.1f} {a[1]:.1f} Q{(a[0] + b[0]) / 2 + sx * 2:.1f} {(a[1] + b[1]) / 2:.1f} {b[0]:.1f} {b[1]:.1f}" stroke="#7E8A55" stroke-width="1.6" fill="none" stroke-linecap="round" />')
        out.append(f'<path d="M{b[0]:.1f} {b[1] + 10:.1f} q{6 * sx} -1 {9 * sx} 6 q-6 1 -9 -6 Z" fill="#A9895E" />')
        out.append(P.hortensia(b[0], b[1], graine))
    xc = cm + (0.55 if tourne else -0.55)
    out.append(P.disque([(xc + 0.17 * math.cos(a), 0.55 + 0.17 * math.sin(a), zh + 0.02) for a in [2 * math.pi * i / 24 for i in range(24)]], "#B23F3A"))
    out.append(P.disque([(xc + 0.01 + 0.11 * math.cos(a), 0.55 + 0.11 * math.sin(a), zh + 0.035) for a in [2 * math.pi * i / 24 for i in range(24)]], "#D9615A"))
    # Le tabouret dodu, dans le tissu de la palette
    C = P.CHENILLE
    px, py = (x0 + x1) / 2, 1.5
    out.append(P.ombre_portee(px - 0.4, px + 0.4, py - 0.4, py + 0.4, 1.1, 0.15))
    e = 0.16
    for (dx, dy) in ((-e, -e), (e, -e), (-e, e), (e, e)):
        out.append(P.cylindre(px + dx, py + dy, 0, 0.6, 0.13, C))
    out.append(P.cylindre(px, py, 0.55, 0.92, 0.42, C))
    out.append(P.cylindre(px, py, 0.92, 1.0, 0.38, (C[0], C[0], C[1])))
    sx, sy = P.p(px, py, 1.0)
    out.append(f'<path d="M{sx + 3:.1f} {sy - 5:.1f} Q{sx + 11:.1f} {sy - 4:.1f} {sx + 14:.1f} {sy + 1:.1f}" stroke="#FFFFFF" stroke-width="2" fill="none" stroke-linecap="round" opacity="0.5" />')
    out.append(badge("coiffeuse", cm, ym, zm + rm + 0.9))
    return meuble("coiffeuse", "".join(out))


def installe():
    """Met la famille à la place des meubles du générateur, le temps d'un dessin."""
    P.commode_metal = commode_famille
    P.dressing_ouvert = dressing_famille
    P.coiffeuse = coiffeuse_famille
