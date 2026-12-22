"""Le style doux, essai du 21 décembre 2026 d'après l'image ChatGPT de l'enfilade validée comme référence
par Pauline : des volumes vraiment arrondis en 3D plutôt qu'arrondis à l'écran, de grands arrondis sur
les arêtes verticales, une arête du haut roulée qui accroche la lumière, des panneaux en creux aux
angles doux, des aplats calmes et presque aucun trait.

Ce qui faisait « géométrique » jusque-là : boite() arrondit le contour projeté, à l'écran, de quelques
pixels ; une arête restait une arête. Ici l'arrondi est dans le volume : le contour au sol est un
rectangle aux coins ronds, extrudé, et chaque bande de son flanc prend un ton entre la face au soleil et
la face à l'ombre selon son orientation. Le haut est roulé en quatre bandes qui montent vers le dessus.
"""
import math

import piece_par_defaut as P
import vues_douces


def hexa(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def melange(a, b, t):
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(hexa(a), hexa(b)))


def poly(pts, c, extra=""):
    """Un aplat net, sans tremblé, bordé de sa propre couleur pour que deux bandes voisines se touchent."""
    q = [P.p(*pt) for pt in pts]
    d = "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in q) + " Z"
    return f'<path d="{d}" fill="{c}" stroke="{c}" stroke-width="0.6" stroke-linejoin="round"{extra} />'


def contour_ecran(pts):
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in (P.p(*pt) for pt in pts))


def arrondi(a0, a1, b0, b1, r, n=10):
    """Le contour d'un rectangle aux coins ronds dans un plan, dans le sens trigonométrique."""
    r = max(0.005, min(r, (a1 - a0) / 2, (b1 - b0) / 2))
    out = []
    for (ca, cb, d0) in ((a1 - r, b0 + r, -90), (a1 - r, b1 - r, 0), (a0 + r, b1 - r, 90), (a0 + r, b0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(d0 + 90 * k / n)
            pt = (ca + r * math.cos(a), cb + r * math.sin(a))
            if not out or math.dist(pt, out[-1]) > 1e-6:
                out.append(pt)
    if math.dist(out[0], out[-1]) <= 1e-6:
        out.pop()
    return out


def ton_flanc(nx, ny, T):
    """Le ton d'une bande du flanc selon là où elle regarde : vers +x, le soleil ; vers +y, l'ombre."""
    t = max(0.0, min(1.0, math.atan2(ny, nx) / (math.pi / 2)))
    if P.ECHANGE[0]:
        t = 1 - t
    return melange(T["x"], T["y"], t)


DEGRADES = [0]  # le compteur des dégradés : un identifiant unique dans toute la page


def degrade(stops):
    """Un dégradé horizontal à l'écran, donné par (abscisse à l'écran, couleur). Sur un volume extrudé
    à la verticale, l'orientation du flanc ne dépend que de l'abscisse à l'écran : un seul dégradé suit
    exactement l'arrondi, sans facettes."""
    DEGRADES[0] += 1
    gid = f"doux-{DEGRADES[0]}"
    stops = sorted(stops)
    a, b = stops[0][0], stops[-1][0]
    b = max(b, a + 0.01)
    st = "".join(f'<stop offset="{(x - a) / (b - a):.4f}" stop-color="{c}" />' for x, c in stops)
    P.DEFS.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{a:.1f}" y1="0" x2="{b:.1f}" y2="0">{st}</linearGradient>')
    return f"url(#{gid})"


def ligne(pts, c, w, op=1.0):
    """Un trait net, sans tremblé, aux bouts ronds."""
    q = [P.p(*pt) for pt in pts]
    d = "M" + " L".join(f"{a:.2f} {b:.2f}" for a, b in q)
    return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{op}" />'


def flanc(c0, za, c1, zb, T, vers_haut=0.0, eclat=0.0):
    """La partie visible du flanc entre deux contours, d'un seul tenant, peinte d'un dégradé qui suit
    l'orientation de chaque point du contour (la moyenne des deux bandes qui s'y rejoignent)."""
    n = len(c0)

    def normale(i):
        a, b = c0[i], c0[(i + 1) % n]
        nx, ny = b[1] - a[1], -(b[0] - a[0])
        lg = math.hypot(nx, ny)
        return (nx / lg, ny / lg) if lg > 1e-9 else (0.0, 0.0)

    vis = {i for i in range(n) if sum(normale(i)) > 1e-6}
    if not vis:
        return ""
    debut = next(i for i in sorted(vis) if (i - 1) % n not in vis)
    suite, i = [], debut
    while i in vis and len(suite) < n:
        suite.append(i)
        i = (i + 1) % n
    sommets = suite + [(suite[-1] + 1) % n]
    stops = []
    for j in sommets:
        (ax, ay), (bx, by) = normale((j - 1) % n), normale(j % n)
        nx, ny = ax + bx, ay + by
        c = melange(melange(ton_flanc(nx, ny, T), T["haut"], vers_haut), T["reflet"], eclat)
        stops.append((P.p(c0[j][0], c0[j][1], za)[0], c))
    remplissage = degrade(stops)
    pts = [(c0[j][0], c0[j][1], za) for j in sommets] + [(c1[j][0], c1[j][1], zb) for j in reversed(sommets)]
    q = [P.p(*pt) for pt in pts]
    d = "M" + " L".join(f"{a:.2f} {b:.2f}" for a, b in q) + " Z"
    return f'<path d="{d}" fill="{remplissage}" stroke="{remplissage}" stroke-width="0.5" stroke-linejoin="round" />'


def volume(x0, x1, y0, y1, z0, z1, r, T, roule=0.0, n=16, eclat=0.55):
    """Un volume au contour arrondi au sol, extrudé de z0 à z1, l'arête du haut roulée sur `roule`.
    T : haut (le dessus), x (le flanc au soleil), y (le flanc à l'ombre), reflet (la lumière sur l'arête).
    eclat : la part de lumière que prend l'arête roulée ; plus bas, le passage du dessus à la face est plus doux."""
    out = []

    def bande(c0, za, c1, zb, vers_haut=0.0, eclat=0.0):
        out.append(flanc(c0, za, c1, zb, T, vers_haut, eclat))

    base = arrondi(x0, x1, y0, y1, r, n)
    zc = z1 - roule
    # Assez d'étages pour que l'épaule reste lisse vue de près : quatorze sur le grand plateau
    m = 0 if roule <= 0 else (14 if roule > 0.05 else 7)
    niveaux = [(base, zc)]
    for k in range(1, m + 1):
        th = math.pi / 2 * k / m
        e = roule * (1 - math.cos(th))
        niveaux.append((arrondi(x0 + e, x1 - e, y0 + e, y1 - e, r - e, n), zc + roule * math.sin(th)))
    # Sous tout le reste, chaque étage de l'arrondi peint en entier, de bas en haut, du ton du dessus :
    # à l'arrière, que les bandes visibles ne dessinent pas, le contour suit alors l'épaule arrondie au
    # lieu du dessus en retrait, et le haut du flanc ne dépasse plus en cran (retour de Pauline, 21 décembre).
    for cont, z in niveaux[:-1] if m else []:
        out.append(poly([(a, b, z) for a, b in cont], T["haut"]))
    bande(base, z0, base, zc)
    prec, zp = base, zc
    for k in range(1, m + 1):
        tm = math.pi / 2 * (k - 0.5) / m
        cont, z = niveaux[k]
        bande(prec, zp, cont, z, tm / (math.pi / 2), eclat * math.sin(2 * tm))
        prec, zp = cont, z
    out.append(poly([(a, b, z1) for a, b in prec], T["haut"]))
    return "".join(out)


def panneau_y(yf, xa, xb, za, zb, r, n=6):
    """Un rectangle aux coins ronds posé sur une façade tournée vers +y."""
    return [(u, yf, v) for u, v in arrondi(xa, xb, za, zb, r, n)]


# ---------- Les couleurs ----------

NOYER_DOUX = dict(haut="#B57C55", x="#A56B46", y="#93603F", reflet="#D6A47A",
                  creux="#6E4129", sol="#8E5837", paroi="#7D4C30", joint="#7A492D", tiroir="#99643F", gorge="#6A3E26")
CHROME_DOUX = dict(haut="#E3E7EB", x="#D2D8DE", y="#8E959D", reflet="#FFFFFF")  # le pied de la lampe
SOCLE = dict(haut="#7D4C30", x="#86522F", y="#704229", reflet="#8E5B3A")
CREME_LIVRE = dict(haut="#F6EBDC", x="#EEDFCB", y="#E4D2BB", reflet="#FFFFFF")
ROSE_LIVRE = dict(haut="#E2B9BA", x="#D6A6A9", y="#C9969A", reflet="#F2D3D3")
COUVERTURES = [("#F4E7D6", "#EADAC4", "#F1E2CE"), ("#E8CDB8", "#DDBBA3", "#E6C7B0"), ("#C99299", "#B97F87", "#C48B93"),
               ("#8E8A5A", "#7F7B4D", "#8A8656"), ("#A8636F", "#985562", "#A35E6B"), ("#EAD3C4", "#DFC2B0", "#E8CFBF")]
NICHES = [0]


# ---------- Les éléments de l'enfilade ----------

def niche_y(yf, na, nb, za, zb, prof, K, contenu):
    """Une niche creusée dans une façade tournée vers +y : on voit son fond, son sol et sa paroi de
    gauche, et ce qu'elle contient, découpés à l'ouverture."""
    NICHES[0] += 1
    ident = f"niche-douce-{NICHES[0]}"
    # Le chanfrein autour de l'ouverture : un cadre un ton plus clair, aux angles concentriques
    cadre = poly(panneau_y(yf, na - 0.035, nb + 0.035, za - 0.035, zb + 0.035, 0.115, 14), melange(K["y"], K["reflet"], 0.22))
    ouverture = panneau_y(yf + 0.001, na, nb, za, zb, 0.08, 14)
    P.DEFS.append(f'<clipPath id="{ident}"><polygon points="{contour_ecran(ouverture)}" /></clipPath>')
    dedans = [poly(ouverture, K["creux"]),
              poly([(na, yf, za), (nb, yf, za), (nb, yf - prof, za), (na, yf - prof, za)], K["sol"]),
              poly([(na, yf, za), (na, yf - prof, za), (na, yf - prof, zb), (na, yf, zb)], K["paroi"]),
              contenu]
    return cadre + f'<g clip-path="url(#{ident})">' + "".join(dedans) + "</g>"


def livres_niche(na, nb, y_dos, prof, z, haut, graine):
    """Des livres debout, serrés, le dos tourné vers +y, de largeurs et de hauteurs variées."""
    import random
    rng = random.Random(graine)
    out, u = [], na + 0.03
    while u < nb - 0.1:
        w = rng.uniform(0.07, 0.11)
        c = rng.choice(COUVERTURES)
        h = haut * rng.uniform(0.82, 1.0)
        out.append(poly([(u, y_dos, z), (u + w, y_dos, z), (u + w, y_dos, z + h), (u, y_dos, z + h)], c[0]))
        out.append(poly([(u + w, y_dos, z), (u + w, y_dos - prof, z), (u + w, y_dos - prof, z + h), (u + w, y_dos, z + h)], c[1]))
        out.append(poly([(u, y_dos, z + h), (u + w, y_dos, z + h), (u + w, y_dos - prof, z + h), (u, y_dos - prof, z + h)], c[2]))
        # Les dos restent lisses, sans filets (retour de Pauline, 21 décembre 2026). Le tirage est gardé
        # pour que la suite des livres, leurs couleurs et leurs hauteurs, ne bouge pas.
        rng.random()
        u += w + 0.004
    return "".join(out)


def tiroir_y(yf, xa, xb, za, zb, K):
    """Un tiroir : un joint sombre tout autour, la façade aux angles ronds, une gorge en creux qui se
    creuse au milieu, comme sur la référence, avec sa lèvre de lumière."""
    out = [poly(panneau_y(yf, xa - 0.025, xb + 0.025, za - 0.025, zb + 0.025, 0.105, 14), K["joint"]),
           poly(panneau_y(yf + 0.003, xa, xb, za, zb, 0.08, 14), K["tiroir"])]
    ga, gb, zh = xa + 0.2, xb - 0.2, zb - 0.12
    # La gorge : un trait épais et droit aux bouts ronds, parallèle au bord du tiroir, sans creux au milieu
    # (retour de Pauline, 21 décembre 2026 : l'encoche courbe partait trop en biais) ; sa lèvre de lumière dessous
    out.append(ligne([(ga, yf + 0.005, zh), (gb, yf + 0.005, zh)], K["gorge"], 1.9))
    out.append(ligne([(ga + 0.03, yf + 0.005, zh - 0.045), (gb - 0.03, yf + 0.005, zh - 0.045)], K["reflet"], 0.9, 0.45))
    out.append(ligne([(xa + 0.08, yf + 0.004, zb - 0.012), (xb - 0.08, yf + 0.004, zb - 0.012)], K["reflet"], 1.0, 0.3))
    return "".join(out)


def globe(cx, cy, z, r=0.32):
    """La lampe globe en opaline sur son pied chromé : une boule, son ombre propre, un grand reflet."""
    out = [volume(cx - 0.15, cx + 0.15, cy - 0.15, cy + 0.15, z, z + 0.2, 0.15, CHROME_DOUX, roule=0.03, n=12)]
    # Le reflet du chrome : une fine bande claire verticale sur le flanc au soleil
    out.append(ligne([(cx + 0.135, cy + 0.065, z + 0.03), (cx + 0.135, cy + 0.065, z + 0.15)], "#FFFFFF", 1.3, 0.85))
    sx, sy = P.p(cx, cy, z + 0.17 + r)
    R = r * P.S
    out.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{R:.1f}" fill="#EBD8C0" />'
               f'<circle cx="{sx + R * 0.1:.1f}" cy="{sy - R * 0.09:.1f}" r="{R * 0.88:.1f}" fill="#F8EBDA" />'
               f'<ellipse cx="{sx + R * 0.32:.1f}" cy="{sy - R * 0.42:.1f}" rx="{R * 0.3:.1f}" ry="{R * 0.2:.1f}" fill="#FFFFFF" opacity="0.8" '
               f'transform="rotate(-35 {sx + R * 0.32:.1f} {sy - R * 0.42:.1f})" />')
    return "".join(out)


def bol_chrome(cx, cy, z):
    """La coupe chromée de l'ancienne version (inspirations.py), basse et bombée, vue par le dessus :
    Pauline la préfère à la coupe creuse (21 décembre 2026)."""
    sx, sy = P.p(cx, cy, z)
    return (f'<path d="M{sx - 11:.1f} {sy - 6:.1f} Q{sx - 10:.1f} {sy + 3:.1f} {sx:.1f} {sy + 3:.1f} Q{sx + 10:.1f} {sy + 3:.1f} {sx + 11:.1f} {sy - 6:.1f} Z" fill="{P.CHROME}" />'
            + INTERIEURS[CHOIX_BOL[0]](sx, sy - 6)
            + reflet_bord(sx, sy - 6, 11, 4))


def interieur_plat(cx, cy):
    """L'intérieur en un seul aplat gris foncé."""
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="11" ry="4" fill="{P.CHROMES[0]}" />'


def interieur_croissant(cx, cy):
    """A. Le creux à l'ombre sous le bord de droite, du côté de la fenêtre : l'intérieur peint d'un gris
    plus sombre, puis la partie éclairée, un ovale décalé vers la gauche, laisse un croissant d'ombre."""
    return (f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="11" ry="4" fill="#757C85" />'
            f'<ellipse cx="{cx - 2:.1f}" cy="{cy - 0.4:.1f}" rx="8.8" ry="3.3" fill="{P.CHROMES[0]}" />')


def interieur_fond(cx, cy):
    """B. Le fond du bol, un petit ovale un ton plus clair au milieu de l'intérieur gris foncé."""
    return (f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="11" ry="4" fill="{P.CHROMES[0]}" />'
            f'<ellipse cx="{cx + 0.4:.1f}" cy="{cy + 0.4:.1f}" rx="5" ry="1.8" fill="#A7AEB6" />')


INTERIEURS = dict(plat=interieur_plat, croissant=interieur_croissant, fond=interieur_fond)
CHOIX_BOL = ["plat"]  # l'intérieur dessiné ; la planche du style compare les variantes


def reflet_bord(cx, cy, rx, ry):
    """Le reflet du chrome : un trait blanc sur la panse gris clair, parallèle à la séparation avec
    l'intérieur gris foncé, c'est-à-dire le même ovale descendu de 1,8 px, sur le devant à droite, du
    côté de la lumière (retours de Pauline, 21 décembre 2026)."""
    pts = [(cx + rx * math.cos(math.radians(a)), cy + 1.8 + ry * math.sin(math.radians(a))) for a in range(52, 86, 2)]
    d = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts)
    return f'<path d="{d}" stroke="#FFFFFF" stroke-width="1.2" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0.9" />'


# ---------- L'enfilade ----------

def enfilade_douce(meuble, badge):
    """L'enfilade de la référence ChatGPT, en isométrie : un corps de noyer aux arêtes verticales très
    rondes et à l'arête du haut roulée, sur un socle en retrait ; une niche de livres à chaque bout, deux
    tiroirs à gorge au milieu ; dessus, la lampe globe au pied chromé, et deux livres.
    La façade, tournée vers +y, est à l'ombre ; le côté, vers la fenêtre, au soleil."""
    K = NOYER_DOUX
    x0, x1, y0, y1 = 2.6, 5.4, 0.15, 1.05
    zs, zt = 0.16, 1.4
    out = [P.ombre_portee(x0, x1, y0, y1, 1.6, 0.18)]
    out.append(volume(x0 + 0.16, x1 - 0.16, y0 + 0.1, y1 - 0.16, 0, zs + 0.04, 0.16, SOCLE, n=8))
    # L'arête roulée ne prend qu'un peu de lumière : le plateau passe à la façade sans liseré clair
    out.append(volume(x0, x1, y0, y1, zs, zt, 0.24, K, roule=0.11, eclat=0.12))
    yf = y1 + 0.004
    za, zb = zs + 0.15, zt - 0.18
    for (na, nb, g) in ((x0 + 0.26, x0 + 0.86, 81), (x1 - 0.86, x1 - 0.26, 82)):
        livres = livres_niche(na, nb, y1 - 0.07, 0.22, za, (zb - za) * 0.86, g)
        out.append(niche_y(yf, na, nb, za, zb, 0.3, K, livres))
    xa, xb = x0 + 0.98, x1 - 0.98
    zm = (za + zb) / 2
    out.append(tiroir_y(yf, xa, xb, zm + 0.03, zb, K))
    out.append(tiroir_y(yf, xa, xb, za, zm - 0.03, K))
    # Ce qui est posé dessus
    out.append(globe(x0 + 0.5, y0 + 0.45, zt))
    out.append(volume(3.75, 4.35, 0.32, 0.82, zt, zt + 0.1, 0.03, ROSE_LIVRE, roule=0.02, n=4))
    out.append(volume(3.8, 4.32, 0.36, 0.78, zt + 0.1, zt + 0.2, 0.03, CREME_LIVRE, roule=0.02, n=4))
    # Pas de vase non plus : la pastille cachait les fleurs, les tulipes sont passées sur la coiffeuse (Pauline)
    # Pas de bol sur l'enfilade : Pauline valide le meuble sans (21 décembre 2026)
    out.append(badge("deco", (x0 + x1) / 2, (y0 + y1) / 2, zt + 1.65))
    return meuble("deco", "".join(out))


# ---------- Les vêtements du dressing ----------

# La garde-robe choisie par Pauline le 21 décembre 2026, dans son ordre, de l'avant vers le fond : la robe
# noire, le t-shirt blanc, la veste coupe perfecto en jean bleu, le gilet beige, le pull marron, le trench.
# La liste va du fond vers l'avant, l'ordre où on les peint. Le noir est adouci en anthracite.
VETEMENTS_DOUX = [("trench", 2.3, ("#EFDDBF", "#DEC59E", "#C2A57B")),
                  ("pull", 1.25, ("#BE927A", "#9F735A", "#7E5843")),
                  ("gilet", 1.45, ("#F3E9D8", "#E4D6BE", "#C9B89A")),
                  ("cuir", 1.15, ("#AFC2DA", "#869FC0", "#667EA1")),
                  ("tshirt", 1.05, ("#FFFFFF", "#EFEBE4", "#C9C1B4")),
                  ("robe", 2.05, ("#66616A", "#45424A", "#2F2D33"))]
BOIS_CINTRE = ("#E9C9A0", "#C79A6B")


def trace(y, xm, hw, zh, cmds):
    """Un chemin dans le plan du vêtement (y fixe), donné en coordonnées locales : s de -1 à 1 sur la
    largeur, t en descendant depuis les épaules. Le plan est projeté sans déformer les courbes."""
    d = []
    for c in cmds:
        lettre, pts = c[0], c[1:]
        q = [P.p(xm + a * hw, y, zh - b) for a, b in pts]
        d.append(lettre + " ".join(f"{x:.2f} {z:.2f}" for x, z in q))
    return " ".join(d)


def cintre_doux(y, xm, zh):
    """Le cintre en bois clair, glissé dans le vêtement : on n'en voit que le milieu, à l'encolure,
    le reste est sous le tissu. Peint après le vêtement."""
    hw = 0.46
    pts = [(s_, 0.012 + 0.035 * s_ * s_ / 0.04) for s_ in [-0.2 + 0.4 * k / 8 for k in range(9)]]
    arc = [(xm + a * hw, y, zh - b) for a, b in pts]
    return (ligne(arc, BOIS_CINTRE[1], 2.6) + ligne([(x, yy, z + 0.018) for x, yy, z in arc[2:-2]], BOIS_CINTRE[0], 0.9, 0.9))


def crochet_doux(y, xm, zr, zh):
    """Le crochet chromé : il monte du cintre et s'enroule par-dessus la tringle, la boucle ouverte
    vers le mur. Rend (derrière, devant) : la pointe qui redescend côté mur se peint avant la tringle,
    qui la cache ; le reste après."""
    # La tige monte droite, à l'aplomb du cintre (Pauline), puis s'arrondit vers l'avant de la tringle
    pts = [(xm, y, zh - 0.01)]
    for k in range(5):
        a = -math.pi / 2 + (math.pi / 2) * k / 4
        rr = 0.1 - 0.03 * k / 4
        pts.append((xm + rr * math.cos(a), y, zr + rr * math.sin(a)))
    for k in range(1, 9):
        a = math.pi * k / 8
        pts.append((xm + 0.07 * math.cos(a), y, zr + 0.07 * math.sin(a)))
    pts.append((xm - 0.07, y, zr - 0.05))
    devant, derriere = pts[:11], pts[10:]
    return (ligne(derriere, "#9AA1A9", 1.3),
            ligne(devant, "#9AA1A9", 1.3) + ligne(pts[6:11], "#F4F6F8", 0.5, 0.9))


IDS = [0]


def _id(nom):
    IDS[0] += 1
    return f"{nom}-{IDS[0]}"


def flou(force):
    """Un filtre de flou, pour des plis et des ombres estompés plutôt que tracés."""
    fid = _id("flou")
    P.DEFS.append(f'<filter id="{fid}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{force}" /></filter>')
    return fid


def ondes(s0, s1, t, n, creux):
    """Un ourlet qui ondule : n plis qui descendent de `creux` entre s0 et s1."""
    pas = (s1 - s0) / n
    return [("Q", (s0 + pas * (i + 0.5), t + creux), (s0 + pas * (i + 1), t)) for i in range(n)]


def coupe(sorte, L):
    """La silhouette du corps, ses manches, et les plis : (corps, manches, creux, crêtes, ourlet).
    s va de -1 (côté mur, à l'ombre) à 1 (côté fenêtre), t descend depuis l'encolure."""
    if sorte == "robe":
        corps = ([("M", (-0.22, 0.0)), ("L", (-0.56, 0.05)), ("Q", (-0.66, 0.22), (-0.56, 0.4)), ("Q", (-0.47, 0.6), (-0.49, 0.8)),
                  ("C", (-0.6, 1.1), (-0.92, L * 0.72), (-1.04, L))]
                 + ondes(-1.04, 1.04, L, 6, 0.11)
                 + [("C", (0.92, L * 0.72), (0.6, 1.1), (0.49, 0.8)), ("Q", (0.47, 0.6), (0.56, 0.4)), ("Q", (0.66, 0.22), (0.56, 0.05)),
                    ("L", (0.22, 0.0)), ("Q", (0, 0.28), (-0.22, 0.0))])
        pas = 2.08 / 6
        creux = [((-1.04 + pas * i) * 0.42, 0.86, -1.04 + pas * i, L) for i in range(1, 6)]
        cretes = [((-1.04 + pas * (i + 0.5)) * 0.42, 0.9, -1.04 + pas * (i + 0.5), L + 0.06) for i in range(6)]
        return corps, None, creux, cretes, 0.8
    if sorte in ("manteau", "trench"):
        corps = ([("M", (-0.17, 0.0)), ("Q", (-0.62, 0.03), (-0.88, 0.12)), ("Q", (-1.0, 0.18), (-0.99, 0.36)), ("L", (-1.04, L))]
                 + ondes(-1.04, 1.04, L, 4, 0.05)
                 + [("L", (0.99, 0.36)), ("Q", (1.0, 0.18), (0.88, 0.12)), ("Q", (0.62, 0.03), (0.17, 0.0)), ("Q", (0, 0.06), (-0.17, 0.0))])
        creux = [(a * 0.8, 1.15, a, L) for a in (-0.52, 0.0, 0.52)]
        cretes = [(a * 0.8, 1.15, a, L + 0.03) for a in (-0.78, -0.26, 0.26, 0.78)]
        return corps, (0.92, 1.38, 0.4), creux, cretes, None
    if sorte == "chemise":
        corps = [("M", (-0.2, 0.0)), ("Q", (-0.6, 0.03), (-0.8, 0.1)), ("Q", (-0.9, 0.15), (-0.88, 0.32)), ("L", (-0.85, L - 0.2)),
                 ("Q", (-0.72, L + 0.02), (-0.36, L - 0.04)), ("Q", (0, L + 0.08), (0.36, L - 0.04)), ("Q", (0.72, L + 0.02), (0.85, L - 0.2)),
                 ("L", (0.88, 0.32)), ("Q", (0.9, 0.15), (0.8, 0.1)), ("Q", (0.6, 0.03), (0.2, 0.0)), ("Q", (0, 0.1), (-0.2, 0.0))]
        creux = [(-0.5, 0.45, -0.46, L - 0.08), (0.42, 0.5, 0.5, L - 0.06)]
        cretes = [(-0.25, 0.5, -0.2, L), (0.66, 0.5, 0.7, L - 0.12)]
        return corps, (0.84, 1.12, 0.32), creux, cretes, None
    if sorte == "gilet":
        corps = [("M", (-0.2, 0.0)), ("Q", (-0.66, 0.04), (-0.84, 0.16)), ("Q", (-0.94, 0.28), (-0.92, 0.5)), ("L", (-0.9, L)),
                 ("Q", (0, L + 0.04), (0.9, L)), ("L", (0.92, 0.5)), ("Q", (0.94, 0.28), (0.84, 0.16)), ("Q", (0.66, 0.04), (0.2, 0.0)),
                 ("Q", (0, 0.1), (-0.2, 0.0))]
        creux = [(-0.45, 0.5, -0.5, L - 0.14), (0.45, 0.55, 0.5, L - 0.14)]
        cretes = [(-0.22, 0.7, -0.25, L - 0.14), (0.7, 0.5, 0.72, L - 0.16)]
        return corps, (0.86, 1.1, 0.34), creux, cretes, None
    if sorte in ("veste", "cuir"):
        corps = [("M", (-0.2, 0.0)), ("Q", (-0.62, 0.03), (-0.86, 0.1)), ("Q", (-0.96, 0.16), (-0.94, 0.32)), ("L", (-0.92, L)),
                 ("L", (0.92, L)), ("L", (0.94, 0.32)), ("Q", (0.96, 0.16), (0.86, 0.1)), ("Q", (0.62, 0.03), (0.2, 0.0)),
                 ("Q", (0, 0.08), (-0.2, 0.0))]
        creux = [(-0.4, 0.66, -0.44, L - 0.14), (0.44, 0.66, 0.46, L - 0.14)]
        cretes = [(0.7, 0.4, 0.72, L - 0.16)]
        return corps, (0.9, 1.12, 0.36), creux, cretes, None
    if sorte == "tshirt":
        corps = [("M", (-0.18, 0.0)), ("Q", (-0.56, 0.03), (-0.8, 0.1)), ("Q", (-0.9, 0.15), (-0.86, 0.3)), ("L", (-0.84, L)),
                 ("Q", (0, L + 0.03), (0.84, L)), ("L", (0.86, 0.3)), ("Q", (0.9, 0.15), (0.8, 0.1)), ("Q", (0.56, 0.03), (0.18, 0.0)),
                 ("Q", (0, 0.12), (-0.18, 0.0))]
        creux = [(-0.35, 0.4, -0.42, L - 0.04), (0.3, 0.45, 0.36, L - 0.04)]
        cretes = [(0.66, 0.4, 0.68, L - 0.05)]
        return corps, (0.82, 0.4, 0.3), creux, cretes, None
    # le pull : maille souple, un peu blousante au-dessus des côtes
    corps = [("M", (-0.22, 0.0)), ("Q", (-0.7, 0.04), (-0.86, 0.17)), ("Q", (-0.97, 0.3), (-0.94, 0.52)), ("Q", (-0.98, L - 0.3), (-0.9, L - 0.16)),
             ("L", (-0.84, L)), ("Q", (0, L + 0.04), (0.84, L)), ("L", (0.9, L - 0.16)), ("Q", (0.98, L - 0.3), (0.94, 0.52)),
             ("Q", (0.97, 0.3), (0.86, 0.17)), ("Q", (0.7, 0.04), (0.22, 0.0)), ("Q", (0, 0.13), (-0.22, 0.0))]
    creux = [(-0.4, 0.4, -0.5, L - 0.18), (0.3, 0.42, 0.38, L - 0.18)]
    cretes = [(-0.05, 0.45, -0.05, L - 0.18), (0.7, 0.45, 0.72, L - 0.2)]
    return corps, (0.88, 1.0, 0.34), creux, cretes, None


def vetement_doux(y, xm, zh, sorte, L, c):
    """Un vêtement pendu, en volume : une épaisseur dont le flanc côté fenêtre prend la lumière, un
    modelé de cylindre sur la face, des plis estompés qui s'évasent vers un ourlet ondulé, des manches
    détachées du corps, et l'ombre douce qu'il pose sur le vêtement de derrière."""
    hw = 0.46
    ep = {"manteau": 0.075, "trench": 0.07, "pull": 0.065, "gilet": 0.055, "veste": 0.07, "cuir": 0.07, "chemise": 0.04, "tshirt": 0.035, "robe": 0.05}[sorte]
    T = lambda cmds, yy=y: trace(yy, xm, hw, zh, cmds)
    sx = lambda s_: P.p(xm + s_ * hw, y, zh)[0]
    clair, moyen, sombre = c
    corps, manches, creux, cretes, taille = coupe(sorte, L)
    f_pli, f_ombre = flou(1.1), flou(2.6)
    out = []

    def modele(a, b, lum):
        """Le modelé d'un cylindre de tissu entre s=a et s=b : sombre côté mur, clair vers la fenêtre,
        un peu moins clair au ras du bord, qui tourne."""
        return degrade([(sx(a), melange(moyen, sombre, 0.55)), (sx(a + (b - a) * 0.3), moyen),
                        (sx(a + (b - a) * 0.72), melange(moyen, clair, lum)), (sx(b), melange(moyen, clair, lum * 0.55))])

    def remplis(cmds, fond, yy=y, op=1.0, filtre=None):
        f = f' filter="url(#{filtre})"' if filtre else ""
        out.append(f'<path d="{T(cmds, yy)} Z" fill="{fond}" opacity="{op}"{f} />')

    def trait(cmds, coul, w, op):
        out.append(f'<path d="{T(cmds)}" fill="none" stroke="{coul}" stroke-width="{w}" stroke-linecap="round" opacity="{op}" filter="url(#{f_pli})" />')

    def manches_cmds(e, haut, bas, large):
        return [("M", (e * haut, 0.1)), ("Q", (e * (haut + 0.2), 0.2), (e * (haut + 0.19), 0.5)),
                ("Q", (e * (haut + 0.17), bas * 0.8), (e * (haut + 0.12), bas)), ("Q", (e * (haut + 0.02), bas + 0.05), (e * (haut - large + 0.12), bas)),
                ("Q", (e * (haut - large + 0.06), bas * 0.7), (e * (haut - 0.1), 0.44))]

    # L'ombre douce posée sur le vêtement de derrière et sur le mur
    remplis(corps, "#5A4436", y - 0.04, 0.2, f_ombre)
    # L'épaisseur : le corps répété vers le fond, son flanc côté fenêtre et ses épaules dans la lumière
    flanc_c = melange(moyen, clair, 0.6)
    for k in range(18):
        remplis(corps, flanc_c, y - ep * (1 - k / 17))
    # La face, modelée comme un cylindre
    remplis(corps, modele(-1.05, 1.05, 0.7))
    # Les plis, dans la silhouette seulement
    cid = _id("coupe")
    P.DEFS.append(f'<clipPath id="{cid}"><path d="{T(corps)} Z" /></clipPath>')
    out.append(f'<g clip-path="url(#{cid})">')
    for a0, t0, a1, t1 in creux:
        trait([("M", (a0, t0)), ("Q", ((a0 + a1) / 2 - 0.02, (t0 + t1) / 2), (a1, t1))], sombre, 4.2, 0.5)
    for a0, t0, a1, t1 in cretes:
        trait([("M", (a0, t0)), ("Q", ((a0 + a1) / 2 + 0.02, (t0 + t1) / 2), (a1, t1))], clair, 3.0, 0.55)
    # Les épaules qui prennent la lumière, l'ombre sous les bras
    trait([("M", (-0.5, 0.06)), ("Q", (0, 0.0), (0.62, 0.08))], clair, 3.2, 0.45)
    for e in (-1, 1):
        trait([("M", (e * 0.62, 0.36)), ("Q", (e * 0.5, 0.5), (e * 0.56, 0.7))], sombre, 3.5, 0.35)
    if taille:
        trait([("M", (-0.5, taille)), ("Q", (0, taille + 0.05), (0.5, taille))], sombre, 2.6, 0.45)
    out.append("</g>")

    # Les détails, par sorte
    def net(cmds, coul, w, op=1.0):
        out.append(f'<path d="{T(cmds)}" fill="none" stroke="{coul}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}" />')

    def plein(cmds, fond, op=1.0):
        out.append(f'<path d="{T(cmds)} Z" fill="{fond}" opacity="{op}" />')

    def bouton(s_, t_, r_, coul, reflet=True):
        bx, by = P.p(xm + s_ * hw, y, zh - t_)
        out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{r_}" fill="{coul}" />')
        if reflet:
            out.append(f'<circle cx="{bx + 0.3:.1f}" cy="{by - 0.35:.1f}" r="{r_ * 0.4:.2f}" fill="#FFFFFF" opacity="0.55" />')

    if sorte == "robe":
        plein([("M", (-0.22, 0.0)), ("Q", (0, 0.28), (0.22, 0.0)), ("Q", (0, 0.12), (-0.22, 0.0))], sombre, 0.75)
    elif sorte in ("manteau", "trench"):
        if sorte == "trench":
            for e in (-1, 1):
                net([("M", (e * 0.5, 0.06)), ("L", (e * 0.86, 0.13))], melange(moyen, sombre, 0.4), 2.4, 0.8)
                net([("M", (e * 0.5, 0.045)), ("L", (e * 0.86, 0.115))], clair, 0.7, 0.7)
            plein([("M", (0.2, 0.16)), ("L", (0.62, 0.2)), ("L", (0.6, 0.5)), ("Q", (0.4, 0.46), (0.2, 0.42))], sombre, 0.14)
        plein([("M", (-0.17, 0.0)), ("L", (0, 0.56)), ("L", (0.17, 0.0)), ("Q", (0, 0.06), (-0.17, 0.0))], sombre, 0.8)
        for e in (-1, 1):
            plein([("M", (e * 0.17, 0.0)), ("Q", (e * 0.42, 0.06), (e * 0.48, 0.14)), ("L", (e * 0.12, 0.66)), ("L", (e * 0.02, 0.56))],
                  melange(moyen, clair, 0.45 if e > 0 else 0.1))
            net([("M", (e * 0.48, 0.14)), ("L", (e * 0.12, 0.66))], sombre, 0.7, 0.5)
        net([("M", (0.03, 0.62)), ("L", (0.03, L - 0.02))], sombre, 0.9, 0.45)
        zc = 1.05
        plein([("M", (-1.0, zc - 0.06)), ("Q", (0, zc - 0.02), (1.0, zc - 0.06)), ("L", (1.0, zc + 0.06)), ("Q", (0, zc + 0.1), (-1.0, zc + 0.06))],
              melange(moyen, sombre, 0.35))
        net([("M", (-1.0, zc - 0.05)), ("Q", (0, zc - 0.01), (1.0, zc - 0.05))], clair, 0.8, 0.6)
        for d_ in ((0.24, 0.5), (0.12, 0.42)):
            plein([("M", (0.18, zc)), ("Q", (d_[0] + 0.08, zc + d_[1] * 0.5), (d_[0], zc + d_[1])), ("L", (d_[0] - 0.07, zc + d_[1] - 0.02)),
                   ("Q", (d_[0], zc + d_[1] * 0.5), (0.12, zc + 0.02))], melange(moyen, sombre, 0.35))
        for t_ in (0.74, 0.9, 1.3, 1.48):
            for s_ in (-0.16, 0.22):
                if sorte == "trench":
                    bouton(s_, t_, 0.95, melange(sombre, "#5A4436", 0.25), reflet=False)
                else:
                    bouton(s_, t_, 1.4, melange(sombre, "#5A4436", 0.3))
        if sorte == "trench":
            bx, by = P.p(xm + 0.55 * hw, y, zh - 1.05)
            out.append(f'<rect x="{bx - 2.2:.1f}" y="{by - 1.9:.1f}" width="4.4" height="3.8" rx="0.8" fill="none" stroke="{melange(sombre, "#5A4436", 0.4)}" stroke-width="0.9" />')
    elif sorte == "chemise":
        plein([("M", (-0.2, 0.0)), ("Q", (0, 0.1), (0.2, 0.0)), ("Q", (0, 0.04), (-0.2, 0.0))], sombre, 0.6)
        for e in (-1, 1):
            plein([("M", (e * 0.23, -0.02)), ("Q", (e * 0.12, 0.06), (e * 0.02, 0.08)), ("L", (e * 0.12, 0.27)), ("Q", (e * 0.2, 0.14), (e * 0.23, -0.02))],
                  melange(clair, "#FFFFFF", 0.3) if e > 0 else clair)
        net([("M", (0.03, 0.1)), ("L", (0.03, L - 0.04))], sombre, 0.7, 0.4)
        for t_ in (0.32, 0.6, 0.88, 1.16):
            if t_ < L - 0.12:
                bouton(0.03, t_, 0.9, sombre)
        plein([("M", (-0.52, 0.36)), ("L", (-0.24, 0.36)), ("L", (-0.24, 0.6)), ("Q", (-0.38, 0.66), (-0.52, 0.6))], sombre, 0.2)
    elif sorte == "gilet":
        plein([("M", (-0.2, 0.0)), ("L", (-0.01, 0.62)), ("L", (0.2, 0.0)), ("Q", (0, 0.1), (-0.2, 0.0))], sombre, 0.7)
        bord = melange(moyen, clair, 0.35)
        for e in (-1, 1):
            net([("M", (e * 0.21, 0.0)), ("L", (e * 0.03 - 0.01, 0.64))], bord, 2.4)
        net([("M", (0.02, 0.64)), ("L", (0.02, L - 0.02))], bord, 2.6)
        net([("M", (-0.02, 0.66)), ("L", (-0.02, L - 0.02))], sombre, 0.6, 0.45)
        for t_ in (0.72, 0.9, 1.08, 1.26):
            bouton(0.02, t_, 1.0, melange(sombre, "#5A4436", 0.2))
        plein([("M", (-0.9, L - 0.14)), ("L", (0.9, L - 0.14)), ("L", (0.9, L)), ("Q", (0, L + 0.04), (-0.9, L))], sombre, 0.22)
        for k in range(-8, 9, 2):
            net([("M", (k / 10 * 0.88, L - 0.12)), ("L", (k / 10 * 0.88, L - 0.01))], sombre, 0.5, 0.35)
    elif sorte == "veste":
        surpiqure = "#D9A36C"
        for e in (-1, 1):
            plein([("M", (e * 0.26, -0.03)), ("Q", (e * 0.14, 0.07), (e * 0.02, 0.1)), ("L", (e * 0.17, 0.36)), ("Q", (e * 0.34, 0.2), (e * 0.26, -0.03))],
                  melange(moyen, clair, 0.4 if e > 0 else 0.05))
            a_, b_ = sorted((e * 0.24, e * 0.62))
            plein([("M", (a_, 0.4)), ("L", (b_, 0.4)), ("L", (b_, 0.66)), ("Q", ((a_ + b_) / 2, 0.7), (a_, 0.66))], sombre, 0.18)
            plein([("M", (a_, 0.38)), ("L", (b_, 0.38)), ("L", (b_, 0.47)), ("L", ((a_ + b_) / 2, 0.52)), ("L", (a_, 0.47))], melange(moyen, sombre, 0.25))
            net([("M", (a_ + 0.03, 0.46)), ("L", ((a_ + b_) / 2, 0.5)), ("L", (b_ - 0.03, 0.46))], surpiqure, 0.6, 0.75)
            bouton((a_ + b_) / 2, 0.47, 1.0, "#B8875A")
        net([("M", (-0.92, 0.32)), ("Q", (-0.5, 0.3), (-0.1, 0.34))], surpiqure, 0.6, 0.6)
        net([("M", (0.1, 0.34)), ("Q", (0.5, 0.3), (0.92, 0.32))], surpiqure, 0.6, 0.6)
        net([("M", (0.04, 0.1)), ("L", (0.04, L - 0.02))], sombre, 0.8, 0.5)
        net([("M", (0.09, 0.12)), ("L", (0.09, L - 0.14))], surpiqure, 0.55, 0.6)
        for t_ in (0.3, 0.55, 0.8, L - 0.07):
            bouton(0.06, t_, 1.1, "#B8875A")
        plein([("M", (-0.92, L - 0.14)), ("L", (0.92, L - 0.14)), ("L", (0.92, L)), ("L", (-0.92, L))], sombre, 0.2)
        net([("M", (-0.9, L - 0.12)), ("L", (0.9, L - 0.12))], surpiqure, 0.55, 0.6)
    elif sorte == "cuir":
        # Le cuir : un grand col à revers, une fermeture éclair chromée, deux poches zippées en biais,
        # une ceinture à boucle, et le lustré du cuir en traits de lumière nets
        acier = "#C9CED4"
        for e in (-1, 1):
            plein([("M", (e * 0.24, -0.02)), ("Q", (e * 0.5, 0.06), (e * 0.62, 0.16)), ("L", (e * 0.34, 0.5)), ("L", (e * 0.14, 0.4)),
                   ("L", (e * 0.2, 0.32)), ("L", (e * 0.03, 0.16)), ("Q", (e * 0.12, 0.04), (e * 0.24, -0.02))],
                  melange(moyen, clair, 0.35 if e > 0 else 0.0))
            net([("M", (e * 0.62, 0.16)), ("L", (e * 0.34, 0.5)), ("L", (e * 0.14, 0.4))], sombre, 0.7, 0.7)
            net([("M", (e * 0.26, 0.0)), ("Q", (e * 0.5, 0.07), (e * 0.6, 0.15))], clair, 0.6, 0.55)
        plein([("M", (-0.03, 0.16)), ("L", (0.03, 0.16)), ("L", (0.14, 0.4)), ("L", (0.12, L - 0.14)), ("L", (0.0, L - 0.14)), ("L", (-0.14, 0.4))], sombre, 0.55)
        net([("M", (0.1, 0.44)), ("L", (0.1, L - 0.02))], acier, 1.1, 0.9)
        net([("M", (0.1, 0.44)), ("L", (0.1, L - 0.02))], "#FFFFFF", 0.35, 0.6)
        for e in (-1, 1):
            a_, b_ = (e * 0.35, e * 0.7) if e > 0 else (e * 0.7, e * 0.35)
            net([("M", (a_, 0.78 if e > 0 else 0.62)), ("L", (b_, 0.62 if e > 0 else 0.78))], acier, 0.9, 0.85)
        plein([("M", (-0.92, L - 0.14)), ("L", (0.92, L - 0.14)), ("L", (0.92, L)), ("L", (-0.92, L))], sombre, 0.4)
        bx, by = P.p(xm + 0.55 * hw, y, zh - (L - 0.07))
        out.append(f'<rect x="{bx - 2.0:.1f}" y="{by - 1.6:.1f}" width="4.0" height="3.2" rx="0.6" fill="none" stroke="{acier}" stroke-width="0.9" />')
        for a0, t0, a1, t1 in ((0.68, 0.22, 0.74, 0.85), (0.4, 0.55, 0.44, 0.95)):
            net([("M", (a0, t0)), ("Q", ((a0 + a1) / 2 + 0.04, (t0 + t1) / 2), (a1, t1))], clair, 0.9, 0.45)
    elif sorte == "tshirt":
        plein([("M", (-0.18, 0.0)), ("Q", (0, 0.12), (0.18, 0.0)), ("Q", (0, 0.05), (-0.18, 0.0))], sombre, 0.55)
        net([("M", (-0.18, 0.0)), ("Q", (0, 0.15), (0.18, 0.0))], sombre, 1.6, 0.45)
        net([("M", (-0.82, L - 0.07)), ("Q", (0, L - 0.04), (0.82, L - 0.07))], sombre, 0.5, 0.5)
    else:
        net([("M", (-0.22, 0.0)), ("Q", (0, 0.16), (0.22, 0.0))], sombre, 2.2, 0.55)
        plein([("M", (-0.9, L - 0.16)), ("L", (0.9, L - 0.16)), ("L", (0.84, L)), ("Q", (0, L + 0.04), (-0.84, L))], sombre, 0.25)
        for k in range(-8, 9, 2):
            net([("M", (k / 10 * 0.86, L - 0.14)), ("L", (k / 10 * 0.84, L - 0.01))], sombre, 0.5, 0.4)

    # Les manches, détachées du corps, avec leur épaisseur et leur modelé
    if manches:
        haut, bas, large = manches
        for e in (-1, 1):
            courte = bas < 0.6
            m = (manches_cmds(e, haut, bas, large) if not courte else
                 [("M", (e * haut, 0.08)), ("Q", (e * (haut + 0.17), 0.13), (e * (haut + 0.22), 0.28)), ("L", (e * (haut + 0.21), bas)),
                  ("Q", (e * (haut + 0.06), bas + 0.04), (e * (haut - large + 0.12), bas - 0.03)), ("L", (e * (haut - 0.08), 0.3))])
            remplis(m, "#5A4436", y - 0.03, 0.16, f_ombre)
            for k in range(8):
                remplis(m, melange(moyen, clair, 0.5 if e > 0 else 0.15), y - 0.025 * (1 - k / 7) + 0.01)
            a, b = sorted((e * (haut - large + 0.12), e * (haut + 0.2)))
            remplis(m, modele(a, b, 0.75 if e > 0 else 0.35), y + 0.012)
            if courte:
                net([("M", (e * (haut + 0.2), bas - 0.06)), ("Q", (e * (haut + 0.04), bas - 0.03), (e * (haut - large + 0.13), bas - 0.09))], sombre, 0.5, 0.5)
                continue
            trait([("M", (e * (haut + 0.04), 0.5)), ("Q", (e * (haut - 0.02), bas * 0.75), (e * (haut + 0.02), bas - 0.1))], sombre, 2.6, 0.35)
            trait([("M", (e * (haut + 0.13), 0.35)), ("Q", (e * (haut + 0.14), bas * 0.7), (e * (haut + 0.09), bas - 0.08))], clair, 2.0, 0.5)
            poignet = [("M", (e * (haut + 0.14), bas - 0.12)), ("L", (e * (haut + 0.12), bas)), ("Q", (e * (haut + 0.02), bas + 0.05), (e * (haut - large + 0.12), bas)),
                       ("L", (e * (haut - large + 0.11), bas - 0.12)), ("Q", (e * (haut - large / 2 + 0.12), bas - 0.09), (e * (haut + 0.14), bas - 0.12))]
            out.append(f'<path d="{T(poignet, y + 0.014)} Z" fill="{sombre}" opacity="0.3" />')
    return "".join(out)


# ---------- Le dressing ----------

CREME_DOUX = dict(haut="#FAF3E6", x="#F2E8D6", y="#DDCFB6", reflet="#FFFFFF",
                  joint="#D9CAAE", tiroir="#F6EEE0", gorge="#BCA886")
SOCLE_CREME = dict(haut="#D8C9AE", x="#D3C3A6", y="#BCAB8D", reflet="#E6DAC4")


def panneau_x(xf, ya, yb, za, zb, r, n=6):
    """Un rectangle aux coins ronds posé sur une façade tournée vers +x."""
    return [(xf, u, v) for u, v in arrondi(ya, yb, za, zb, r, n)]


def tiroir_x(xf, ya, yb, za, zb, K):
    """Le tiroir de l'enfilade, sur une façade tournée vers +x : le joint, la façade aux angles ronds,
    une gorge droite parallèle au bord et sa lèvre de lumière."""
    out = [poly(panneau_x(xf, ya - 0.025, yb + 0.025, za - 0.025, zb + 0.025, 0.105, 14), K["joint"]),
           poly(panneau_x(xf + 0.003, ya, yb, za, zb, 0.08, 14), K["tiroir"])]
    ga, gb, zh = ya + 0.22, yb - 0.22, zb - 0.12
    out.append(ligne([(xf + 0.005, ga, zh), (xf + 0.005, gb, zh)], K["gorge"], 1.9))
    out.append(ligne([(xf + 0.005, ga + 0.03, zh - 0.045), (xf + 0.005, gb - 0.03, zh - 0.045)], K["reflet"], 0.9, 0.6))
    return "".join(out)


def dressing_doux(meuble, badge):
    """Le dressing de la variante A de la planche des inspirations, choisie par Pauline le 21 décembre
    2026, en crème plutôt qu'en noyer : la tringle chromée fixée au mur par deux bras recourbés, et
    dessous une commode basse à six tiroirs à gorge, aux arêtes rondes et à l'arête du haut roulée,
    sur un socle en retrait. Même emprise que le dressing de la pièce, contre le mur de gauche."""
    K = CREME_DOUX
    dep, y0, y1 = 1.2, 0.8, 3.5
    zs, zt = 0.16, 1.55
    zr, xm = 4.17, 0.56  # la penderie abaissée vers la commode (Pauline) : le trench finit juste au-dessus
    ya, yb = y0 + 0.12, y1 - 0.12
    out = [P.ombre_portee(0, dep, y0, y1, 1.6), P.ombre_mur(yb + 0.06, zt + 0.25, 0.7, 0.06)]

    def bras(y):
        arc = [(0.12 + (xm - 0.12) * math.sin(a), y, zr + 0.2 * math.cos(a)) for a in [math.pi / 2 * i / 16 for i in range(17)]]
        return (volume(0.0, 0.12, y - 0.06, y + 0.06, zr + 0.12, zr + 0.28, 0.04, CHROME_DOUX, n=4)
                + ligne(arc, "#8E959D", 3.4) + ligne(arc[:11], "#F4F6F8", 1.2, 0.9))

    out.append(bras(ya))
    out.append(volume(0, dep - 0.14, y0 + 0.12, y1 - 0.12, 0, zs + 0.04, 0.16, SOCLE_CREME, n=8))
    out.append(volume(0, dep, y0, y1, zs, zt, 0.24, K, roule=0.11, eclat=0.12))
    xf = dep + 0.004
    fa, fb = y0 + 0.26, y1 - 0.26
    za, zb = zs + 0.13, zt - 0.17
    ym = (fa + fb) / 2
    for r_ in range(3):
        a = za + (zb - za) * r_ / 3 + (0.03 if r_ else 0)
        b = za + (zb - za) * (r_ + 1) / 3 - (0.03 if r_ < 2 else 0)
        out.append(tiroir_x(xf, fa, ym - 0.03, a, b, K))
        out.append(tiroir_x(xf, ym + 0.03, fb, a, b, K))
    n = len(VETEMENTS_DOUX)
    crochets, pointes = [], []
    for k, (sorte, longueur, c) in enumerate(VETEMENTS_DOUX):
        y = y0 + 0.35 + k * ((y1 - y0 - 0.7) / (n - 1))
        z_epaule = zr - 0.22  # la tige du crochet courte et droite (Pauline) : les cintres remontent vers la tringle
        out.append(vetement_doux(y, xm, z_epaule, sorte, longueur, c))
        out.append(cintre_doux(y, xm, z_epaule))
        derriere, devant = crochet_doux(y, xm, zr, z_epaule)
        pointes.append(derriere)
        crochets.append(devant)
    out.extend(pointes)
    out.append(ligne([(xm, ya - 0.08, zr), (xm, yb + 0.08, zr)], "#8E959D", 3.4))
    out.append(ligne([(xm, ya - 0.08, zr + 0.03), (xm, yb + 0.08, zr + 0.03)], "#F4F6F8", 1.2, 0.9))
    out.extend(crochets)
    out.append(bras(yb))
    out.append(badge("dressing", 0.65, (y0 + y1) / 2, zr + 1.0))
    return meuble("dressing", "".join(out))


# ---------- La bibliothèque ----------

def porte_x(xf, ya, yb, za, zb, K, poignee):
    """Une porte sur une façade tournée vers +x : le joint, la façade aux angles ronds, et une gorge
    verticale droite près du bord qui s'ouvre, avec sa lèvre de lumière."""
    out = [poly(panneau_x(xf, ya - 0.025, yb + 0.025, za - 0.025, zb + 0.025, 0.105, 14), K["joint"]),
           poly(panneau_x(xf + 0.003, ya, yb, za, zb, 0.08, 14), K["tiroir"])]
    yg = poignee
    za_, zb_ = zb - 0.5, zb - 0.15
    out.append(ligne([(xf + 0.005, yg, za_), (xf + 0.005, yg, zb_)], K["gorge"], 1.9))
    out.append(ligne([(xf + 0.005, yg + 0.035, za_ + 0.03), (xf + 0.005, yg + 0.035, zb_ - 0.03)], K["reflet"], 0.9, 0.45))
    out.append(ligne([(xf + 0.004, ya + 0.08, zb - 0.012), (xf + 0.004, yb - 0.08, zb - 0.012)], K["reflet"], 1.0, 0.3))
    return "".join(out)


def _couverture(c):
    """Le dos, le flanc à l'ombre, le dessus d'un livre, d'après la couleur de son dos."""
    return (c, melange(c, "#4A3426", 0.14), melange(c, "#4A3426", 0.06))


# Trois palettes de dos pour la bibliothèque, à départager par Pauline : des tons qui se détachent des
# tablettes claires, ni rose pâle ni crème, ni menthe, ni doré, ni sombre
PALETTES_LIVRES = dict(
    appartement=["#A3AD84", "#8E8A5A", "#A56B46", "#8C4A5D", "#C9B08C", "#B8735A"],
    bleus=["#94A9C6", "#7F93A8", "#B8735A", "#D2B48C", "#8C4A5D", "#A9B7C9"],
    prune=["#8C4A5D", "#A8636F", "#B97F87", "#6F4A5A", "#9A8478", "#B79A8A"],
)
CHOIX_LIVRES = ["appartement"]


def livres_x(ya, yb, x_dos, prof, z, haut, graine):
    """Des livres debout sur une tablette, le dos tourné vers +x (au soleil), serrés le long de y."""
    import random
    rng = random.Random(graine)
    out, u = [], ya
    while u < yb - 0.07:
        w = rng.uniform(0.07, 0.11)
        c = _couverture(rng.choice(PALETTES_LIVRES[CHOIX_LIVRES[0]]))
        rng.random()  # tous à la même hauteur (Pauline) ; le tirage reste, pour garder la suite des couleurs
        h = haut
        x1, x0 = x_dos, x_dos - prof
        out.append(poly([(x1, u, z), (x1, u + w, z), (x1, u + w, z + h), (x1, u, z + h)], c[0]))
        out.append(poly([(x0, u + w, z), (x1, u + w, z), (x1, u + w, z + h), (x0, u + w, z + h)], c[1]))
        out.append(poly([(x0, u, z + h), (x1, u, z + h), (x1, u + w, z + h), (x0, u + w, z + h)], c[2]))
        u += w + 0.004
    return "".join(out)


# Les tablettes, d'un crème plus clair que le mur (#F5EFE6) pour s'en détacher (Pauline, 21 décembre 2026)
CREME_CLAIR = dict(haut="#FFFDF8", x="#FFFAF2", y="#ECE2D0", reflet="#FFFFFF")


def ovale_x(xf, cy, cz, ry, rz, n=20):
    """Un ovale dessiné à plat sur une face tournée vers +x, pour qu'il suive la perspective."""
    return [(xf, cy + ry * math.cos(2 * math.pi * k / n), cz + rz * math.sin(2 * math.pi * k / n)) for k in range(n)]


# Le corps de la machine, en chrome (Pauline, 21 décembre 2026, à la place du beurre) : un ton sous le chrome
# de la grille et du porte-filtre, pour que les deux s'en détachent
CHROME_MACHINE = dict(haut="#E6EAED", x="#C6CDD4", y="#959DA6", reflet="#FFFFFF")
TASSE = dict(haut="#FFFFFF", x="#FBF8F2", y="#E3DCCF", reflet="#FFFFFF")


def machine_cafe(ym, zt):
    """La machine à expresso et sa tasse, choisies par Pauline le 21 décembre 2026 à la place de la lampe
    globe, déjà sur l'enfilade : un corps chromé aux angles ronds, le porte-filtre chromé tourné vers la
    pièce, un manomètre rond, la grille d'égouttage chromée, et une petite tasse blanche dessous. Centrée
    sur le meuble. Retouches de Pauline : le porte-filtre enclenché, qui dépasse à peine ; son manche dans
    le sens de la grille, vers la pièce ; la grille fixée dans la machine, qui en cache le fond ; un corps
    moins profond, du mur à la façade, sans changer sa largeur."""
    ya, yb = ym - 0.28, ym + 0.28
    xa, xb = 0.1, 0.44  # le dos et la façade : 0,34 de profondeur, près du mur (Pauline)
    out = [volume(xa, xb, ya, yb, zt, zt + 0.7, 0.1, CHROME_MACHINE, roule=0.05, eclat=0.45)]
    xf = xb + 0.004
    # Les reflets du chrome : une bande claire sur chaque face, droite comme elle et arrêtée avant les bords
    for bande in ([(xf, yb - 0.055, zt + 0.12), (xf, yb - 0.055, zt + 0.48)], [((xa + xb) / 2 - 0.02, yb + 0.004, zt + 0.1), ((xa + xb) / 2 - 0.02, yb + 0.004, zt + 0.58)]):
        out.append(ligne(bande, "#FFFFFF", 1.2, 0.6))
    # La niche sous la tête : un creux plus sombre où l'on glisse la tasse
    out.append(poly(panneau_x(xf, ym - 0.17, ym + 0.17, zt + 0.06, zt + 0.42, 0.06, 8), "#7F878F"))
    # La grille d'égouttage, fixée dans la machine : elle ne sort qu'à partir de la façade, et une ombre
    # marque l'endroit où elle y entre
    out.append(volume(xb, xb + 0.24, ym - 0.17, ym + 0.17, zt, zt + 0.05, 0.04, CHROME_DOUX, roule=0.02, n=6))
    out.append(ligne([(xb + 0.005, ym - 0.16, zt + 0.054), (xb + 0.005, ym + 0.16, zt + 0.054)], "#7E858D", 1.0, 0.7))
    for k in range(3):
        u = xb + 0.06 + 0.06 * k
        out.append(ligne([(u, ym - 0.13, zt + 0.052), (u, ym + 0.13, zt + 0.052)], "#A9B0B7", 0.6, 0.8))
    cx, cy, zc = xb + 0.12, ym, zt + 0.05
    out.append(volume(cx - 0.08, cx + 0.08, cy - 0.08, cy + 0.08, zc, zc + 0.13, 0.08, TASSE, roule=0.02, n=12))
    sx, sy = P.p(cx, cy, zc + 0.13)
    out.append(f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{0.075 * P.S * 0.87:.1f}" ry="{0.075 * P.S * 0.5:.1f}" fill="#8A5A3E" />'
               f'<ellipse cx="{sx + 0.4:.1f}" cy="{sy - 0.2:.1f}" rx="{0.06 * P.S * 0.87:.1f}" ry="{0.06 * P.S * 0.5:.1f}" fill="#A9744F" />')
    hx, hy = P.p(cx, cy + 0.08, zc + 0.065)
    out.append(f'<path d="M{hx - 0.5:.1f} {hy - 2.2:.1f} Q{hx - 4.2:.1f} {hy - 1.2:.1f} {hx - 3.2:.1f} {hy + 1.6:.1f} Q{hx - 1.8:.1f} {hy + 2.6:.1f} {hx:.1f} {hy + 1.8:.1f}" '
               f'fill="none" stroke="#E3DCCF" stroke-width="1.3" stroke-linecap="round" />')
    # Le porte-filtre, enclenché sous la tête : il dépasse à peine de la façade ; son manche part dans le
    # sens de la grille, droit vers la pièce
    out.append(volume(xb, xb + 0.035, ym - 0.07, ym + 0.07, zt + 0.4, zt + 0.46, 0.035, CHROME_DOUX, n=6))
    out.append(ligne([(xb + 0.03, ym, zt + 0.43), (xb + 0.28, ym, zt + 0.41)], "#5E4A3C", 2.8))
    out.append(ligne([(xb + 0.05, ym, zt + 0.445), (xb + 0.26, ym, zt + 0.425)], "#8A7462", 0.8, 0.8))
    # Le manomètre et deux boutons, sur la façade
    out.append(poly(ovale_x(xf + 0.002, ym - 0.08, zt + 0.58, 0.07, 0.07), "#7F878F"))
    out.append(poly(ovale_x(xf + 0.003, ym - 0.08, zt + 0.58, 0.055, 0.055), "#FFFFFF"))
    out.append(ligne([(xf + 0.004, ym - 0.08, zt + 0.58), (xf + 0.004, ym - 0.05, zt + 0.61)], "#B5584E", 0.7))
    for dy in (0.07, 0.14):
        out.append(poly(ovale_x(xf + 0.002, ym + dy, zt + 0.58, 0.025, 0.025), "#7F878F"))
    out.append(ligne([(xb + 0.005, ya + 0.08, zt + 0.66), (xb + 0.005, yb - 0.08, zt + 0.66)], "#FFFFFF", 1.0, 0.5))
    return "".join(out)


def cadre_teckel(ya, yb, za, h, xc):
    """L'easter egg demandé par Pauline (21 décembre 2026) : un petit cadre en chrome, debout au milieu
    de la tablette, tenu par un pied au dos, à côté des livres ; dedans, un teckel caramel photographié dehors,
    sur l'herbe, sous le ciel. Le cadre penche en arrière, comme posé sur son pied."""
    zb = za + h
    ym_ = (ya + yb) / 2
    xf = xc + 0.02
    # Le cadre penche en arrière, vers le mur, comme un cadre posé sur son pied (Pauline) : chaque point
    # de la façade recule à mesure qu'il monte
    t, ep = 0.22, 0.035
    def F(dx, y, z):
        return (xf + dx - t * (z - za), y, z)
    # Le pied au dos, qui part du haut du dos du cadre et s'appuie sur la tablette, vers le mur
    haut_pied, bas_pied = F(-ep, ym_, zb - 0.14), (xf - ep - 0.24, ym_, za + 0.005)
    out = [ligne([haut_pied, bas_pied], "#8E959D", 1.6), ligne([haut_pied, bas_pied], "#E3E7EB", 0.6, 0.8)]
    # Le cadre en chrome : la tranche à l'ombre, le dessus, la façade
    out.append(poly([F(-ep, yb, za), F(0, yb, za), F(0, yb, zb), F(-ep, yb, zb)], CHROME_DOUX["y"]))
    out.append(poly([F(-ep, ya, zb), F(-ep, yb, zb), F(0, yb, zb), F(0, ya, zb)], CHROME_DOUX["haut"]))
    out.append(poly([F(0, ya, za), F(0, yb, za), F(0, yb, zb), F(0, ya, zb)], CHROME_DOUX["x"]))
    m = 0.045
    cid = _id("tableau")
    # La photo : un simple rectangle, sans arche (Pauline)
    fen = [F(0.003, ya + m, za + m), F(0.003, yb - m, za + m), F(0.003, yb - m, zb - m), F(0.003, ya + m, zb - m)]
    # Le bord intérieur du cadre, un ton plus sombre, qui donne l'épaisseur du chrome
    q = 0.012
    out.append(poly([F(0.002, ya + m - q, za + m - q), F(0.002, yb - m + q, za + m - q),
                     F(0.002, yb - m + q, zb - m + q), F(0.002, ya + m - q, zb - m + q)], "#A9B0B7"))
    P.DEFS.append(f'<clipPath id="{cid}"><polygon points="{contour_ecran(fen)}" /></clipPath>')
    out.append(poly(fen, "#C9DBEA"))  # une photo prise dehors (Pauline) : le ciel
    out.append(f'<g clip-path="url(#{cid})">')
    # Le teckel, dessiné en courbes lisses dans le plan de la photo : une silhouette d'un seul tenant,
    # projetée sur la façade penchée par une transformation affine
    W, H = yb - ya - 2 * m, h - 2 * m
    u_ = W / 112  # une unité du dessin, qui fait 112 de large
    yc, zg = (ya + yb) / 2, za + m + 0.24 * H
    out.append(poly([F(0.004, ya, za), F(0.004, yb, za), F(0.004, yb, zg), F(0.004, ya, zg)], "#AEB98A"))  # l'herbe
    # La transformation se déduit de trois points projetés : le teckel reste dans la photo quel que soit le
    # mur qui porte la bibliothèque
    y_o, z_o = yc - 54 * u_, zg - 10 * u_
    ex, ey = P.p(*F(0.004, y_o, z_o))
    ax, ay = P.p(*F(0.004, y_o + u_, z_o))
    bx, by = P.p(*F(0.004, y_o, z_o + u_))
    mat = f"matrix({ax - ex:.4f} {ay - ey:.4f} {bx - ex:.4f} {by - ey:.4f} {ex:.2f} {ey:.2f})"
    chien, loin, oreille, truffe = "#B9835C", "#9C6A47", "#835537", "#3E2C22"
    out.append(f'<g transform="{mat}">'
               # l'ombre au sol, les pattes du côté opposé
               # un nuage, une colline au loin, l'ombre dans l'herbe
               f'<ellipse cx="28" cy="96" rx="13" ry="4.2" fill="#F4F8FB" />'
               f'<ellipse cx="36" cy="99" rx="8" ry="4.6" fill="#F4F8FB" />'
               f'<path d="M-12 10 C10 22 34 26 58 21 C78 17 96 13 126 19 L126 10 Z" fill="#C3CBA4" />'
               f'<ellipse cx="52" cy="10" rx="34" ry="2.6" fill="#939F72" />'
               f'<path d="M34 24 L34 12.5 Q34 10 36.5 10 L39 10 Q40 10 40 11.5 L40 24 Z" fill="{loin}" />'
               f'<path d="M64 24 L64 12.5 Q64 10 66.5 10 L69 10 Q70 10 70 11.5 L70 24 Z" fill="{loin}" />'
               # la queue
               f'<path d="M21 36.5 C14 39 10 44.5 7.6 50.6 C7 52.2 9 53 9.8 51.6 C12 46.5 15.6 42 22 39.2 Z" fill="{chien}" />'
               # le corps, le cou, la tête et le long museau, les pattes du devant, d'un seul tracé
               f'<path d="M18 36 C24 42 40 43.5 56 42.5 C64 42 70 44 73.5 48.5 C76 54 80 58.5 86 58.5 '
               f'C90 58.5 92.5 56.5 94.5 54 C97.5 52 100 50.5 101.5 48.4 C102.6 46.6 100.6 45.2 98.4 45.2 '
               f'L89 44.6 C84.6 44.4 80.6 42.2 78.6 38.4 C77 34.6 76.6 30 76.6 26 '
               f'L77.4 12.5 Q77.6 10 75 10 L72.6 10 Q71.2 10 71.1 11.6 L70.6 22.6 '
               f'C60 21.4 42 21.4 30.6 22.4 L30.4 12.5 Q30.4 10 27.8 10 L25.4 10 Q24 10 23.9 11.6 L22.6 24.6 '
               f'C18.4 26.4 16 31.6 18 36 Z" fill="{chien}" />'
               # l'oreille qui tombe, l'œil, la truffe
               f'<path d="M83 56.6 C79.4 55.6 77.4 49 79.2 43.4 C80.6 40.6 84.2 41.6 85.4 46 C86.4 50.6 86 55.4 83 56.6 Z" fill="{oreille}" />'
               f'<circle cx="90.6" cy="52.4" r="1.7" fill="{truffe}" />'
               f'<circle cx="100.6" cy="47" r="2" fill="{truffe}" />'
               '</g>')
    out.append("</g>")
    out.append(ligne([F(0.005, ya + 0.02, zb - 0.015), F(0.005, yb - 0.02, zb - 0.015)], "#FFFFFF", 0.9, 0.85))
    out.append(ligne([F(0.005, ya + 0.015, za + 0.03), F(0.005, ya + 0.015, zb - 0.03)], "#FFFFFF", 0.8, 0.7))
    return "".join(out)


def tablette(x1, y0, y1, z, ep):
    """Une tablette crème qui sort du mur, épaisse, l'arête roulée, et son ombre douce sur le mur."""
    f = flou(2.2)
    ombre = poly([(0.004, y0 + 0.02, z + 0.02), (0.004, y1 - 0.02, z + 0.02), (0.004, y1 + 0.12, z - 0.16), (0.004, y0 + 0.12, z - 0.16)],
                 P.OMBRE, f' opacity="0.16" filter="url(#{f})"')
    return ombre + volume(0.0, x1, y0, y1, z, z + ep, 0.1, CREME_CLAIR, roule=0.06, eclat=0.2)


def bibliotheque_douce(meuble, badge):
    """La variante B de la planche des inspirations (photo 6), choisie par Pauline le 21 décembre 2026 :
    deux tablettes d'un crème clair (trois jusqu'au 21 décembre), épaisses, qui sortent du mur, sans montant, au-dessus d'un bas de noyer
    à deux portes. Dessus, la machine à café et sa tasse, et rien d'autre ; sur les tablettes, que des livres
    debout (Pauline). Contre le mur de gauche, à la place de la bibliothèque."""
    K = NOYER_DOUX
    x0, x1, y0, y1 = 0.0, 0.92, 4.0, 5.4
    zs, zt = 0.16, 1.45
    out = [P.ombre_portee(x0, x1, y0, y1, 1.5, 0.2), P.ombre_mur(y1, 1.8, 0.7, 0.06)]
    out.append(volume(x0, x1 - 0.14, y0 + 0.12, y1 - 0.12, 0, zs + 0.04, 0.16, SOCLE, n=8))
    out.append(volume(x0, x1, y0, y1, zs, zt, 0.24, K, roule=0.11, eclat=0.12))
    xf = x1 + 0.004
    ym = (y0 + y1) / 2
    za, zb = zs + 0.14, zt - 0.17
    out.append(porte_x(xf, y0 + 0.2, ym - 0.03, za, zb, K, ym - 0.15))
    out.append(porte_x(xf, ym + 0.03, y1 - 0.2, za, zb, K, ym + 0.15))
    out.append(machine_cafe((y0 + y1) / 2 - 0.08, zt))  # un peu à droite du milieu du meuble (Pauline)
    ep, xt = 0.2, 0.78
    # Deux tablettes : la plus basse, la plus proche de la machine à café, retirée (Pauline, 21 décembre 2026)
    # puis les deux autres baissées de 0,45 vers la machine
    for k, z in ((1, 3.15), (2, 4.0)):
        out.append(tablette(xt, y0 - 0.05, y1 + 0.05, z, ep))
        zz = z + ep
        # Que des livres debout (Pauline, 21 décembre 2026)
        for (a_, b_, h_, g_) in (((y0 + 0.08, y1 - 0.1, 0.5, 61),), ((y0 + 0.08, y0 + 0.82, 0.5, 62), (y0 + 0.96, y1 - 0.1, 0.5, 65)),
                                 ((y0 + 0.08, y0 + 0.9, 0.5, 63),))[k]:
            out.append(livres_x(a_, b_, xt - 0.08, 0.38, zz, h_, g_))
        if k == 2:
            out.append(cadre_teckel(y1 - 0.42, y1 - 0.08, zz, 0.42, xt / 2 + 0.12))
    out.append(badge("bibliotheque", 0.45, (y0 + y1) / 2, 4.0 + ep + 0.9))
    return meuble("bibliotheque", "".join(out))


# ---------- La coiffeuse ----------

# La chenille du tabouret : un rouge adouci, essayé à la demande de Pauline pour qu'on le voie mieux (21 décembre 2026)
ROUGE_DOUX = dict(haut="#D06A5C", x="#C25647", y="#A34437", reflet="#E59A8C")
# L'olive d'avant : haut="#A3A262", x="#949354", y="#7E7D44", reflet="#BDBC84"
VASE_BLANC = dict(haut="#FFFFFF", x="#FBF7F0", y="#E6DED1", reflet="#FFFFFF")


def miroir_debout(ga, gb, za, zb):
    """Le grand miroir debout contre le mur, aux angles ronds : une tranche de chrome qui lui donne son
    épaisseur, un cadre chromé, la glace, et deux reflets courts en biais qui restent dans la glace."""
    R = 0.34
    out = [poly(panneau_y(0.02, ga, gb, za, zb, R, 14), "#B3BAC1")]  # la tranche, en retrait
    out.append(poly(panneau_y(0.08, ga, gb, za, zb, R, 14), CHROME_DOUX["x"]))
    e = 0.07
    out.append(poly(panneau_y(0.082, ga + e - 0.015, gb - e + 0.015, za + e - 0.015, zb - e + 0.015, R - e + 0.015, 14), "#A9B0B7"))
    out.append(poly(panneau_y(0.084, ga + e, gb - e, za + e, zb - e, R - e, 14), P.VERRE))
    # Un voile plus clair en haut de la glace, côté fenêtre
    out.append(poly(panneau_y(0.086, ga + 0.2, gb - 0.2, zb - 1.9, zb - 0.2, 0.2, 10), "#E9F0F2", ' opacity="0.7"'))
    for (u0, v0, u1, v1, w) in ((0.35, -0.75, 0.75, -1.35, 2.2), (0.5, -1.5, 0.7, -1.8, 1.3)):
        out.append(ligne([(ga + u0, 0.088, zb + v0), (ga + u1, 0.088, zb + v1)], "#FFFFFF", w, 0.75))
    # La lumière sur le haut du cadre
    out.append(ligne([(ga + R, 0.088, zb - 0.02), (gb - R, 0.088, zb - 0.02)], "#FFFFFF", 1.0, 0.8))
    return "".join(out)


def tabouret_doux(px, py):
    """Le tabouret rond en chenille rouge, choisi par Pauline : une galette dodue, l'arête très roulée,
    sur quatre pieds courts et ronds."""
    out = [P.ombre_portee(px - 0.4, px + 0.4, py - 0.4, py + 0.4, 1.1, 0.15)]
    e = 0.17
    for (dx, dy) in sorted(((-e, -e), (e, -e), (-e, e), (e, e)), key=lambda d: d[0] + d[1]):
        out.append(volume(px + dx - 0.085, px + dx + 0.085, py + dy - 0.085, py + dy + 0.085, 0, 0.6, 0.085, ROUGE_DOUX, n=10))
    out.append(volume(px - 0.43, px + 0.43, py - 0.43, py + 0.43, 0.52, 0.98, 0.43, ROUGE_DOUX, roule=0.16, n=24, eclat=0.35))
    return "".join(out)


def tulipes_bordeaux(ax, ay):
    """Cinq tulipes bordeaux en bouquet court et serré au-dessus du vase, et trois feuilles souples (Pauline :
    moins longues et moins hautes que la première version, en rose)."""
    out = []
    for (bx, by, cx, large, c) in ((-11, -14, -7, 4, "#8E9A6E"), (10.5, -12, 7, 3.8, "#9CA67D"), (3, -15, 4, 3.4, "#A9B28B")):
        out.append(f'<path d="M{ax - 1:.1f} {ay:.1f} Q{ax + cx - large / 2:.1f} {ay + by * 0.45:.1f} {ax + bx:.1f} {ay + by:.1f} '
                   f'Q{ax + cx + large / 2:.1f} {ay + by * 0.3:.1f} {ax + 1:.1f} {ay:.1f} Z" fill="{c}" />')
    # (écart, hauteur, inclinaison, pétales du dehors, pétale du milieu), du fond vers l'avant
    tetes = ((-5.5, -25, -8, "#82364A", "#A34E63"), (6, -23.5, 9, "#82364A", "#A34E63"),
             (-11.5, -17, -22, "#8F3D51", "#AE5A6F"), (11.5, -15, 24, "#8F3D51", "#AE5A6F"), (0.3, -17, 1, "#9C4459", "#BC6A7E"))
    for dx, dy, _, _, _ in tetes:
        out.append(f'<path d="M{ax + dx * 0.08:.1f} {ay:.1f} Q{ax + dx * 0.3:.1f} {ay + dy * 0.55:.1f} {ax + dx:.1f} {ay + dy:.1f}" '
                   f'stroke="#7E8A55" stroke-width="1.4" fill="none" stroke-linecap="round" />')
    for dx, dy, penche, c, clair in tetes:
        out.append(f'<g transform="translate({ax + dx:.1f} {ay + dy:.1f}) rotate({penche})">'
                   f'<path d="M-4.9 -9.4 Q-6 -0.4 0 0.4 Q6 -0.4 4.9 -9.4 L2.4 -7.4 L0 -10.6 L-2.4 -7.4 Z" fill="{c}" stroke="{c}" stroke-width="0.8" stroke-linejoin="round" />'
                   f'<path d="M0 -10.6 Q3.4 -6.6 2.5 -2.6 Q1.6 -0.4 0 -0.3 Q-1.6 -0.4 -2.5 -2.6 Q-3.4 -6.6 0 -10.6 Z" fill="{clair}" /></g>')
    return "".join(out)


def coiffeuse_douce(meuble, badge):
    """La coiffeuse en style doux, d'après la planche des inspirations (choix de Pauline, 21 décembre 2026) :
    une console en noyer fixée au mur, sans pieds, à deux tiroirs ; derrière, le grand miroir debout aux
    angles ronds, cerclé de chrome ; un vase blanc et ses tulipes bordeaux ; devant, le tabouret rouge.
    Dessinée contre le mur du fond, comme la pièce la dessine ; pose() la tourne vers le mur de gauche."""
    K = NOYER_DOUX
    x0, x1, y0, y1 = 8.95, 11.25, 0.1, 0.85
    zc, zt = 1.5, 1.92
    cm = (x0 + x1) / 2
    out = [P.ombre_portee(x0, x1, y0, y1, 1.0, 0.1)]
    out.append(miroir_debout(cm - 0.82, cm + 0.82, 0.05, 5.5))
    # La console : son ombre douce sur le mur, le corps aux arêtes rondes, deux tiroirs à gorge
    f = flou(2.4)
    out.append(poly([(x0 + 0.1, 0.004, zc - 0.02), (x1 - 0.1, 0.004, zc - 0.02), (x1 - 0.2, 0.004, zc - 0.34), (x0 + 0.2, 0.004, zc - 0.34)],
                    P.OMBRE, f' opacity="0.16" filter="url(#{f})"'))
    out.append(volume(x0, x1, y0, y1, zc, zt, 0.16, K, roule=0.08, eclat=0.12))
    yf = y1 + 0.004
    for (a, b) in ((x0 + 0.14, cm - 0.04), (cm + 0.04, x1 - 0.14)):
        out.append(tiroir_y(yf, a, b, zc + 0.08, zt - 0.09, K))
    # Le vase blanc et ses tulipes bordeaux, du côté de la pièce (à la place des hortensias, 21 décembre 2026)
    tourne = P.ECHANGE[0]
    xv = x1 - 0.42 if tourne else x0 + 0.42
    yv = 0.45
    out.append(volume(xv - 0.11, xv + 0.11, yv - 0.11, yv + 0.11, zt, zt + 0.7, 0.11, VASE_BLANC, roule=0.03, n=14))
    sx, sy = P.p(xv, yv, zt + 0.7)
    out.append(f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{0.08 * P.S * 0.87:.1f}" ry="{0.08 * P.S * 0.5:.1f}" fill="#D9CFBF" />')
    out.append(tulipes_bordeaux(sx, sy))
    out.append(tabouret_doux(cm, 1.5))
    out.append(badge("coiffeuse", cm, 0.02, 5.5 + 0.9))
    return meuble("coiffeuse", "".join(out))


# ---------- La malle ----------
# Pauline trouve la malle d'aujourd'hui trop massive (21 décembre 2026) : trois formes plus légères, qui
# reprennent les matières des autres meubles, à départager. Dessinées comme la pièce les dessine, la face
# avant tournée vers +x ; pose() les tourne vers le mur de droite.

BORDEAUX_DOUX = dict(haut="#AE5167", x="#9C4459", y="#82364A", reflet="#D08A9B")
SABLE_DOUX = dict(haut="#F1E4CC", x="#E8D8BC", y="#D2BF9F", reflet="#FFFFFF")
BOUCLETTE = dict(haut="#F8F1E6", x="#F0E6D6", y="#DBCDB8", reflet="#FFFFFF")
CUIR = "#B8875E"
CHOIX_MALLE = ["osier"]  # la malle en osier, choisie par Pauline le 21 décembre 2026


def fermoir_x(xf, yc, zc, w=0.07, h=0.12):
    """Un petit fermoir chromé sur la face avant, et sa lumière."""
    return (poly(panneau_x(xf, yc - w, yc + w, zc - h, zc + h, 0.03, 4), CHROME_DOUX["y"])
            + poly(panneau_x(xf + 0.002, yc - w + 0.015, yc + w - 0.015, zc - h + 0.015, zc + h - 0.015, 0.02, 4), CHROME_DOUX["x"]))


def poignee_x(xf, yc, z, demi=0.16, c=CUIR, w=2.2):
    """Une poignée en anse sur la face avant."""
    pts = [(xf + 0.004, yc - demi + 2 * demi * k / 10, z - 0.09 * math.sin(math.pi * k / 10)) for k in range(11)]
    return ligne(pts, c, w)


def joint_tour(x0, x1, y0, y1, z, c, w=1.0, op=0.8):
    """Le joint entre le corps et le couvercle, sur les deux faces visibles."""
    return (ligne([(x1 + 0.004, y0 + 0.08, z), (x1 + 0.004, y1 - 0.08, z)], c, w, op)
            + ligne([(x0 + 0.08, y1 + 0.004, z), (x1 - 0.08, y1 + 0.004, z)], c, w, op))


def malle_pieds():
    """A : la malle bordeaux, plus basse et moins profonde, levée sur quatre petits pieds ronds chromés,
    comme les boutons et la tringle ; un couvercle roulé, deux fermoirs chromés, une anse de cuir."""
    x0, x1, y0, y1 = 10.75, 11.6, 8.1, 9.5
    B = BORDEAUX_DOUX
    out = [P.ombre_portee(x0, x1, y0, y1, 0.9, 0.16)]
    e = 0.14
    for (px, py) in ((x0 + e, y0 + e), (x1 - e, y0 + e), (x0 + e, y1 - e), (x1 - e, y1 - e)):
        out.append(volume(px - 0.06, px + 0.06, py - 0.06, py + 0.06, 0, 0.2, 0.06, CHROME_DOUX, n=8))
    out.append(volume(x0, x1, y0, y1, 0.2, 0.72, 0.12, B, n=10))
    out.append(volume(x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, 0.72, 0.92, 0.13, B, roule=0.09, eclat=0.3, n=10))
    out.append(joint_tour(x0, x1, y0, y1, 0.72, "#6E2A3B", 1.2))
    for yc in (y0 + 0.3, y1 - 0.3):
        out.append(fermoir_x(x1 + 0.004, yc, 0.72))
    out.append(poignee_x(x1 + 0.004, (y0 + y1) / 2, 0.56))
    return "".join(out), (x0 + x1) / 2, (y0 + y1) / 2


def banc_coffre():
    """B : un banc-coffre bas en noyer, comme l'enfilade, sur un socle en retrait ; le dessus est un coussin
    en bouclette crème, qui se soulève ; deux panneaux en creux sur la face."""
    x0, x1, y0, y1 = 10.8, 11.6, 7.95, 9.65
    K = NOYER_DOUX
    out = [P.ombre_portee(x0, x1, y0, y1, 1.0, 0.18)]
    out.append(volume(x0 + 0.08, x1 - 0.1, y0 + 0.1, y1 - 0.1, 0, 0.14, 0.1, SOCLE, n=8))
    out.append(volume(x0, x1, y0, y1, 0.12, 0.74, 0.16, K, roule=0.05, eclat=0.12, n=10))
    xf = x1 + 0.004
    ym = (y0 + y1) / 2
    for (a, b) in ((y0 + 0.18, ym - 0.05), (ym + 0.05, y1 - 0.18)):
        out.append(poly(panneau_x(xf, a, b, 0.24, 0.62, 0.07, 8), K["joint"]))
        out.append(poly(panneau_x(xf + 0.002, a + 0.025, b - 0.025, 0.265, 0.595, 0.05, 8), K["tiroir"]))
    out.append(volume(x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, 0.74, 0.98, 0.15, BOUCLETTE, roule=0.11, eclat=0.35, n=10))
    return "".join(out), (x0 + x1) / 2, ym


def valise(x0, x1, y0, y1, z0, z1, T, joint):
    """Une valise couchée : un corps aux arêtes rondes, son joint, deux fermoirs et une anse en cuir."""
    zj = z0 + (z1 - z0) * 0.62
    out = [volume(x0, x1, y0, y1, z0, z1, 0.08, T, roule=0.06, eclat=0.3, n=8)]
    out.append(joint_tour(x0, x1, y0, y1, zj, joint, 1.1))
    for yc in (y0 + 0.22, y1 - 0.22):
        out.append(fermoir_x(x1 + 0.004, yc, zj, 0.05, 0.07))
    out.append(poignee_x(x1 + 0.004, (y0 + y1) / 2, zj + 0.02, 0.13, CUIR, 2.4))
    return "".join(out)


def valises():
    """C : deux valises anciennes empilées, la grande en bordeaux, la petite en sable, fermoirs chromés et
    anses de cuir caramel. Elles rangent autant qu'une malle et prennent moins de place à l'œil."""
    x0, x1, y0, y1 = 10.8, 11.6, 8.0, 9.6
    out = [P.ombre_portee(x0, x1, y0, y1, 0.8, 0.16)]
    out.append(valise(x0, x1, y0, y1, 0, 0.44, BORDEAUX_DOUX, "#6E2A3B"))
    out.append(valise(x0 + 0.06, x1 - 0.08, y0 + 0.16, y1 - 0.22, 0.44, 0.78, SABLE_DOUX, "#B9A27E"))
    return "".join(out), (x0 + x1) / 2, (y0 + y1) / 2


OSIER = dict(haut="#E4C796", x="#D9B783", y="#C09A67", reflet="#F4E1BE")
TRESSE, TRESSE_CLAIR = "#A97F4E", "#F1DBB2"


def tressage(face, a0, a1, z0, z1, pas_z=0.06, brin=0.085, jour=0.035):
    """Le tressage de l'osier sur une face : des rangs de brins courts, décalés d'un rang à l'autre,
    un trait sombre et un trait de lumière juste au-dessus. face(u, z) rend le point 3D."""
    out = []
    rang, z = 0, z0
    while z < z1:
        u = a0 + (brin + jour) / 2 * (rang % 2)
        while u + brin <= a1:
            out.append(ligne([face(u, z), face(u + brin, z)], TRESSE, 1.0, 0.36))
            out.append(ligne([face(u + 0.01, z + 0.016), face(u + brin - 0.01, z + 0.016)], TRESSE_CLAIR, 0.7, 0.45))
            u += brin + jour
        z += pas_z
        rang += 1
    return "".join(out)


def malle_osier():
    """D : la malle en osier, plus légère qu'une malle pleine : un corps tressé aux angles ronds, un
    couvercle roulé bordé de cuir, deux sangles de cuir caramel à boucle chromée."""
    x0, x1, y0, y1 = 10.8, 11.6, 8.05, 9.55
    zc, zl = 0.62, 0.84
    out = [P.ombre_portee(x0, x1, y0, y1, 0.9, 0.16)]
    out.append(volume(x0, x1, y0, y1, 0, zc, 0.12, OSIER, n=10))
    xf, yf = x1 + 0.004, y1 + 0.004
    out.append(tressage(lambda u, z: (xf, u, z), y0 + 0.1, y1 - 0.1, 0.07, zc - 0.05))
    out.append(tressage(lambda u, z: (u, yf, z), x0 + 0.1, x1 - 0.1, 0.07, zc - 0.05))
    # Le couvercle, tressé dessus, et son bord de cuir
    out.append(volume(x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, zc, zl, 0.13, OSIER, roule=0.08, eclat=0.3, n=10))
    for k in range(int((x1 - x0 - 0.3) / 0.075) + 1):
        xx = x0 + 0.15 + 0.075 * k
        out.append(ligne([(xx, y0 + 0.16, zl + 0.002), (xx, y1 - 0.16, zl + 0.002)], TRESSE, 0.7, 0.22))
    # Le bord de cuir s'arrête avant les angles ronds, pour ne pas en sortir
    out.append(ligne([(x1 + 0.024, y0 + 0.14, zc + 0.03), (x1 + 0.024, y1 - 0.14, zc + 0.03)], CUIR, 2.2))
    out.append(ligne([(x0 + 0.14, y1 + 0.024, zc + 0.03), (x1 - 0.14, y1 + 0.024, zc + 0.03)], CUIR, 2.2))
    # Les deux sangles : elles descendent sur la face avant et passent sur le couvercle
    for yc in (y0 + 0.36, y1 - 0.36):
        sangle = [(x0 + 0.14, yc, zl + 0.004), (x1 - 0.06, yc, zl + 0.004), (x1 + 0.0, yc, zl - 0.02),
                  (x1 + 0.024, yc, zl - 0.07), (xf + 0.003, yc, zc - 0.04), (xf + 0.003, yc, 0.3)]
        out.append(ligne(sangle, CUIR, 2.8))
        out.append(poly(panneau_x(xf + 0.004, yc - 0.045, yc + 0.045, 0.4, 0.5, 0.015, 3), CHROME_DOUX["x"]))
        out.append(poly(panneau_x(xf + 0.006, yc - 0.022, yc + 0.022, 0.42, 0.48, 0.01, 3), CUIR))
    # Pas d'anse sur le côté : Pauline la retire (21 décembre 2026)
    return "".join(out), (x0 + x1) / 2, (y0 + y1) / 2


MALLES = dict(pieds=malle_pieds, banc=banc_coffre, valises=valises, osier=malle_osier)


def malle_douce(meuble, badge):
    """La malle en style doux, dans la forme choisie (CHOIX_MALLE)."""
    svg, cx, cy = MALLES[CHOIX_MALLE[0]]()
    return meuble("coffre", svg + badge("coffre", cx, cy, 2.0))


# ---------- Le carton « À ranger » ----------

KRAFT = dict(haut="#E6BE84", x="#D6A465", y="#B8874C", reflet="#F6DDB0")  # le kraft d'aujourd'hui
KRAFT_FONCE, RUBAN = "#8E6634", ("#F7E9D0", "#E9D6B6")


def carton_doux(meuble, badge):
    """Le carton « À ranger », en style doux (kraft, choix de Pauline le 21 décembre 2026) : ce qui n'a pas
    encore de meuble. Un carton de déménagement aux angles à peine arrondis, l'arête du haut un peu
    roulée ; la jointure des rabats, le ruban crème qui la ferme et descend sur la face au soleil, une
    étiquette, une poignée découpée sur le côté. Il doit rester un carton qu'on reconnaît tout de suite."""
    x0, x1, y0, y1, h = 2.8, 4.1, 4.1, 5.2, 1.0
    ym, xm = (y0 + y1) / 2, (x0 + x1) / 2
    out = [P.ombre_portee(x0, x1, y0, y1, 1.1, 0.2)]
    out.append(volume(x0, x1, y0, y1, 0.0, h, 0.07, KRAFT, roule=0.03, eclat=0.3, n=6))
    # La jointure des deux rabats, le long de x, et un léger creux de part et d'autre
    out.append(ligne([(x0 + 0.06, ym, h + 0.002), (x1 - 0.05, ym, h + 0.002)], KRAFT_FONCE, 1.3, 0.6))
    # Le ruban : sur le dessus, puis il descend sur la face au soleil, ses bouts arrondis
    l = 0.16
    out.append(poly([(x0 + 0.04, ym - l, h + 0.004), (x1 - 0.02, ym - l, h + 0.004), (x1 - 0.02, ym + l, h + 0.004), (x0 + 0.04, ym + l, h + 0.004)], RUBAN[0], ' opacity="0.95"'))
    out.append(poly(panneau_x(x1 + 0.004, ym - l, ym + l, h - 0.42, h - 0.02, 0.02, 4), RUBAN[1], ' opacity="0.95"'))
    out.append(ligne([(x1 + 0.006, ym - l + 0.03, h - 0.04), (x1 + 0.006, ym + l - 0.03, h - 0.04)], "#FFFFFF", 1.0, 0.5))
    # L'étiquette, à côté du ruban, et deux lignes d'écriture
    ya, yb, za, zb = y0 + 0.12, ym - l - 0.1, 0.28, 0.6
    out.append(poly(panneau_x(x1 + 0.005, ya, yb, za, zb, 0.03, 4), "#FFFBF5"))
    for z, fin in ((0.5, 0.06), (0.39, 0.14)):
        out.append(ligne([(x1 + 0.006, ya + 0.06, z), (x1 + 0.006, yb - fin, z)], "#C9B79C", 1.2, 0.9))
    # La poignée découpée, sur la face à l'ombre
    zc = h * 0.66
    out.append(poly([(xm + 0.3 * math.cos(a), y1 + 0.004, zc + 0.085 * math.sin(a)) for a in [2 * math.pi * i / 28 for i in range(28)]], KRAFT_FONCE, ' opacity="0.75"'))
    # Un fin reflet sur l'arête verticale avant, côté lumière
    out.append(ligne([(x1 + 0.004, y1 - 0.02, 0.1), (x1 + 0.004, y1 - 0.02, h - 0.1)], KRAFT["reflet"], 1.0, 0.45))
    out.append(badge("ranger", xm, ym, h + 1.45))
    return meuble("ranger", "".join(out))



# ---------- La pièce en style doux ----------
# Le socle, l'épaisseur des murs, le parquet, la fenêtre et les plinthes, dessinés comme les meubles :
# des volumes au contour arrondi, l'arête du haut roulée, des aplats calmes et presque aucun trait
# (demande de Pauline, 21 décembre 2026). None : l'ancien dessin de la pièce.

PARQUET_CHENE = ("#E6CCA4", "#DFC398", "#ECD5B1", "#CDAC7E", "#D9BA8C")  # le parquet de la planche du style doux
SOCLE_CHENE = dict(x="#D7B88C", y="#C4A375", reflet="#EAD2AC")
CHENE_CLAIR = dict(haut="#E8CFA6", x="#DDC195", y="#C6A678", reflet="#F6E6C8")
TRANCHE = dict(haut="#FCF8F1", x="#F4ECE0", y="#E6DACA", reflet="#FFFFFF")
PLINTHE = dict(haut="#FFFFFF", x="#F8F3EA", y="#E8DFD1", reflet="#FFFFFF")
PIECE = [True]  # la pièce en style doux, chêne clair (choix de Pauline, 21 décembre 2026) ; faux : l'ancien dessin
SOCLE_DEBORD, SOCLE_RAYON, COIN_MUR, ROULE_MUR = 0.14, 0.75, 0.2, 0.12


def contour_ortho(sommets, rayons, retraits, n=10):
    """Le contour d'un polygone aux côtés droits et perpendiculaires, donné dans le sens trigonométrique,
    chaque coin arrondi de son rayon. Renvoie une fonction de e : le contour à l'étage où l'arête est
    roulée de e, les côtés marqués 1 dans `retraits` rentrant de e, les autres restant à l'aplomb."""
    k = len(sommets)

    def interieure(i):
        (ax, ay), (bx, by) = sommets[i], sommets[(i + 1) % k]
        lg = math.hypot(bx - ax, by - ay)
        return (-(by - ay) / lg, (bx - ax) / lg)

    N = [interieure(i) for i in range(k)]

    def convexe(i):
        (ax, ay), (bx, by), (cx, cy) = sommets[i - 1], sommets[i], sommets[(i + 1) % k]
        return (bx - ax) * (cy - by) - (by - ay) * (cx - bx) > 0

    def contour(e):
        out = []
        for i in range(k):
            (vx, vy), na, nb = sommets[i], N[i - 1], N[i]
            oa, ob = retraits[i - 1] * e, retraits[i] * e
            px, py = vx + na[0] * oa + nb[0] * ob, vy + na[1] * oa + nb[1] * ob
            if convexe(i):
                rho = max(0.004, rayons[i] - max(oa, ob))
                cx, cy, d0, d1 = px + (na[0] + nb[0]) * rho, py + (na[1] + nb[1]) * rho, (-na[0], -na[1]), (-nb[0], -nb[1])
            else:
                rho = rayons[i] + max(oa, ob)
                cx, cy, d0, d1 = px - (na[0] + nb[0]) * rho, py - (na[1] + nb[1]) * rho, na, nb
            a0, a1 = math.atan2(d0[1], d0[0]), math.atan2(d1[1], d1[0])
            ecart = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
            out += [(cx + rho * math.cos(a0 + ecart * j / n), cy + rho * math.sin(a0 + ecart * j / n)) for j in range(n + 1)]
        return out
    return contour


def volume_contour(contour, z0, z1, T, roule=0.0, eclat=0.55):
    """volume(), pour un contour quelconque : contour(e) donne le contour à l'étage roulé de e."""
    out, base, zc = [], contour(0.0), z1 - roule
    m = 0 if roule <= 0 else (14 if roule > 0.05 else 7)
    niveaux = [(base, zc)] + [(contour(roule * (1 - math.cos(math.pi / 2 * k / m))), zc + roule * math.sin(math.pi / 2 * k / m))
                              for k in range(1, m + 1)]
    for cont, z in niveaux[:-1] if m else []:
        out.append(poly([(a, b, z) for a, b in cont], T["haut"]))
    out.append(flanc(base, z0, base, zc, T))
    prec, zp = base, zc
    for k in range(1, m + 1):
        tm = math.pi / 2 * (k - 0.5) / m
        cont, z = niveaux[k]
        out.append(flanc(prec, zp, cont, z, T, tm / (math.pi / 2), eclat * math.sin(2 * tm)))
        prec, zp = cont, z
    out.append(poly([(a, b, z1) for a, b in prec], T["haut"]))
    return "".join(out)


def avec_defs(dessin):
    """Le dessin et ses dégradés et filtres, ensemble : ce qui est dessiné hors du mobilier ne passe
    pas par les définitions de la pièce."""
    n = len(P.DEFS)
    svg = dessin()
    defs = P.DEFS[n:]
    del P.DEFS[n:]
    return "<defs>" + "".join(defs) + "</defs>" + svg


def contour_socle():
    W, D, m = P.W, P.D, SOCLE_DEBORD
    # Le socle déborde de la pièce de l'arrondi de son arête : le parquet s'arrête là où elle commence
    # à tourner. Les coins de côté reprennent ceux des murs, le coin de devant est grand et doux.
    return contour_ortho([(-0.5, -0.5), (W + m, -0.5), (W + m, D + m), (-0.5, D + m)],
                         [0.05, COIN_MUR + m, SOCLE_RAYON, COIN_MUR + m], [0, 1, 1, 0])


def socle_doux():
    T = dict(SOCLE_CHENE, haut=PARQUET_CHENE[0])
    return avec_defs(lambda: volume_contour(contour_socle(), -0.7, 0.0, T, roule=SOCLE_DEBORD, eclat=0.3))


def murs_epaisseur():
    """L'épaisseur des deux murs, d'un seul tenant en L : le bout de chaque mur arrondi, le haut roulé,
    l'arête du côté de la pièce laissée nette pour que le papier peint monte jusqu'en haut."""
    W, D = P.W, P.D
    c = contour_ortho([(-0.5, -0.5), (W, -0.5), (W, 0), (0, 0), (0, D), (-0.5, D)],
                      [0.05, COIN_MUR, 0.03, 0.02, 0.03, COIN_MUR], [1, 1, 0, 0, 1, 1])
    return avec_defs(lambda: volume_contour(c, 0.0, P.H_MUR, TRANCHE, roule=ROULE_MUR, eclat=0.5))


def plan(pts, remplissage, extra=""):
    q = [P.p(*pt) for pt in pts]
    return '<path d="M' + " L".join(f"{a:.1f} {b:.1f}" for a, b in q) + f' Z" fill="{remplissage}"{extra} />'


def parquet_doux():
    """Le parquet en aplats calmes : de larges lames en quinconce, des tons proches, des joints à peine
    marqués, sans veinage ; découpé au contour du socle, au grand coin arrondi de devant."""
    import random
    tons = PARQUET_CHENE
    W, D = P.W, P.D
    haut = contour_socle()(SOCLE_DEBORD)
    ident = _id("parquet")
    out = [f'<clipPath id="{ident}"><polygon points="{contour_ecran([(a, b, 0) for a, b in haut])}" /></clipPath>',
           f'<g clip-path="url(#{ident})">', plan([(0, 0, 0), (W + 0.2, 0, 0), (W + 0.2, D + 0.2, 0), (0, D + 0.2, 0)], tons[0])]
    rng, largeur, rang, y = random.Random(12), 0.8, 0, 0.0
    joints = []
    while y < D - 0.01:
        y2 = min(y + largeur, D)
        x = -rng.uniform(0.5, 2.5) if rang % 2 else -rng.uniform(1.5, 3.0)
        while x < W:
            x2 = min(x + rng.uniform(2.8, 4.4), W)
            xa = max(x, 0)
            if x2 - xa > 0.05:
                out.append(plan([(xa, y, 0), (x2, y, 0), (x2, y2, 0), (xa, y2, 0)], rng.choice(tons[:3])))
                if x2 < W:
                    joints.append([(x2, y + 0.03, 0), (x2, y2 - 0.03, 0)])
            x = x2
        if y2 < D:
            joints.append([(0, y2, 0), (W, y2, 0)])
        y, rang = y2, rang + 1
    out += [ligne(j, tons[3], 0.7, 0.45) for j in joints]
    # L'ombre au pied des murs, estompée plutôt qu'en bandes
    fid = flou(5)
    out.append(f'<g filter="url(#{fid})" opacity="0.13">' + plan([(0, 0, 0), (W, 0, 0), (W, 0.3, 0), (0, 0.3, 0)], P.OMBRE)
               + plan([(0, 0, 0), (0.3, 0, 0), (0.3, D, 0), (0, D, 0)], P.OMBRE) + "</g>")
    return avec_defs(lambda: "".join(out) + "</g>")


def pois_doux_motif(pas=1.2, fond="#F7F0E6", pois=P.COULEUR_POIS):
    """Les gros pois roses, adoucis : un peu plus petits, sur un fond plus clair, sans le tissage de lin."""
    return f'<rect width="{pas}" height="{pas}" fill="{fond}" /><circle cx="{pas / 2:.3f}" cy="{pas / 2:.3f}" r="{pas * 0.4:.3f}" fill="{pois}" />'


def plinthes_douces():
    """Les plinthes, de fins volumes blancs au haut roulé, au pied des deux murs."""
    return (volume(0, P.W, 0, 0.07, 0, 0.34, 0.03, PLINTHE, roule=0.03, eclat=0.6)
            + volume(0, 0.07, 0, P.D, 0, 0.34, 0.03, PLINTHE, roule=0.03, eclat=0.6))


def murs_doux():
    defs = P.motif("l-pois-doux", "g", 1.2, 1.2, pois_doux_motif())
    out = P.pan_g(0, P.D, 0, P.H_MUR, "url(#l-pois-doux)") + P.pan_d(0, P.W, 0, P.H_MUR, "#FAF3E8")
    return defs, out + plinthes_douces()


# La couleur du voile : un ton qui détache les tablettes crème de la bibliothèque, juste à côté (Pauline)
VOILE = ("#EFE3CF", "#E4D4BA", "#D3C0A2")  # un lin naturel, choisi par Pauline (le rose poudré et l'olive écartés)
TRINGLE = dict(haut="#F6E6C8", x="#E8CFA6", y="#C6A678", reflet="#FFF6E6")  # le chêne clair du cadre


def pan_voile(g, d, yv, zh, zbas, plis, opacite):
    """Un pan de voile droit : des plis rendus par un dégradé qui ondule à l'écran, sans trait, un
    ourlet un peu plus dense en bas, une tête froncée sous la tringle."""
    stops = []
    for i in range(plis * 4 + 1):
        x = g + (d - g) * i / (plis * 4)
        clair, moyen, fonce = VOILE
        c = (clair, moyen, fonce, moyen)[i % 4]
        stops.append((P.p(x, yv, 0)[0], c))
    fond = degrade(stops)
    out = [poly([(g, yv, zh), (d, yv, zh), (d, yv, zbas), (g, yv, zbas)], fond, f' opacity="{opacite}"')]
    out.append(poly([(g, yv + 0.002, zbas + 0.12), (d, yv + 0.002, zbas + 0.12), (d, yv + 0.002, zbas), (g, yv + 0.002, zbas)], "#FFFFFF", ' opacity="0.35"'))
    out.append(poly([(g, yv + 0.002, zh), (d, yv + 0.002, zh), (d, yv + 0.002, zh - 0.14), (g, yv + 0.002, zh - 0.14)], "#FFFFFF", ' opacity="0.45"'))
    return "".join(out)


def voilage_doux(xa, xb, z_cadre):
    """Le voilage : une fine tringle de chêne clair au-dessus du cadre, sur deux supports, et deux pans de
    voile lin tirés de chaque côté, qui couvrent en transparence les montants du cadre et tombent jusqu'au
    sol, derrière les bouts de l'enfilade. Celui de droite borde les tablettes de la bibliothèque et les
    détache du mur (Pauline, 21 décembre 2026)."""
    m = 0.2  # le cadre
    yv, zt = 0.3, z_cadre + 0.32
    # Chaque pan couvre le montant du cadre de son côté, qu'on devine au travers du voile (Pauline)
    # Celui de gauche avance sur la vitre (Pauline) : les deux pans ont la même largeur
    g, d = xa + 0.4, xb - 0.04
    # La tringle est plus courte à gauche (Pauline)
    g0, d0 = xa - m - 0.4, xb + m + 0.76
    out = []
    for xs in (g0 + 0.08, d0 - 0.08):
        out.append(volume(xs - 0.03, xs + 0.03, 0.0, yv + 0.04, zt - 0.05, zt + 0.03, 0.02, TRINGLE))
    for a, b in ((g0 + 0.04, g), (d, d0 - 0.04)):
        out.append(pan_voile(a, b, yv, zt - 0.06, 0.1, round((b - a) / 0.137), 0.72))
    out.append(volume(g0, d0, yv - 0.035, yv + 0.035, zt - 0.035, zt + 0.035, 0.03, TRINGLE))
    for xs in (g0, d0):
        out.append(volume(xs - 0.06, xs + 0.06, yv - 0.06, yv + 0.06, zt - 0.06, zt + 0.06, 0.06, TRINGLE, roule=0.05))
    return "".join(out)


def fenetre_douce():
    """La fenêtre en volumes doux : un cadre aux montants arrondis et aux traverses roulées, des petits
    bois fins, l'ombre du cadre estompée sur le mur et sur la vitre, et le voilage devant."""
    def dessin():
        T = CHENE_CLAIR
        xa, xb, za, zb = P.FENETRE["xa"], P.FENETRE["xb"], P.FENETRE["za"], P.FENETRE["zb"]
        m, ep = 0.2, 0.16
        xm, zm = (xa + xb) / 2, (za + zb) / 2
        fid = flou(3)
        out = [f'<g filter="url(#{fid})" opacity="0.12">'
               + plan([(xa - m + 0.12, 0.003, za - 0.42), (xb + m + 0.2, 0.003, za - 0.42), (xb + m + 0.2, 0.003, zb + m - 0.14), (xa - m + 0.12, 0.003, zb + m - 0.14)], "#3B2418") + "</g>"]
        vitre = [P.p(xa, 0.01, za), P.p(xb, 0.01, za), P.p(xb, 0.01, zb), P.p(xa, 0.01, zb)]
        vid = _id("vitre")  # un identifiant à soi : sur une planche, chaque pièce a sa fenêtre
        out.append(f'<clipPath id="{vid}"><polygon points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in vitre) + '" /></clipPath>')
        fid2 = flou(2.5)
        out.append(f'<g clip-path="url(#{vid})">' + "".join(P.vues_fenetre(xa, xb, za, zb))
                   + f'<g filter="url(#{fid2})" opacity="0.14">' + plan([(xa - 0.2, 0.012, zb - 0.16), (xb + 0.2, 0.012, zb - 0.16), (xb + 0.2, 0.012, zb + 0.3), (xa - 0.2, 0.012, zb + 0.3)], "#3B2418")
                   + plan([(xa - 0.2, 0.012, za - 0.2), (xa + 0.12, 0.012, za - 0.2), (xa + 0.12, 0.012, zb + 0.3), (xa - 0.2, 0.012, zb + 0.3)], "#3B2418") + "</g></g>")
        # Le bois et le voile suivent le moment, comme les meubles (style.css) ; la vue a ses propres couleurs
        out.append('<g class="fenetre-bois">')
        out.append(volume(xa, xb, 0.0, 0.06, zm - 0.05, zm + 0.05, 0.025, T, roule=0.03, eclat=0.5))
        out.append(volume(xm - 0.05, xm + 0.05, 0.0, 0.06, za, zb, 0.025, T))
        out.append(volume(xa - m, xa, 0.0, ep, za, zb, 0.05, T))
        out.append(volume(xb, xb + m, 0.0, ep, za, zb, 0.05, T))
        out.append(volume(xa - m, xb + m, 0.0, ep, zb, zb + m, 0.06, T, roule=0.06, eclat=0.6))
        # Plus de rebord (Pauline, 21 décembre 2026) : une traverse basse ferme le cadre, comme celle du haut
        out.append(volume(xa - m, xb + m, 0.0, ep, za - m, za, 0.06, T, roule=0.05, eclat=0.5))
        out.append(voilage_doux(xa, xb, zb + m))
        out.append('</g>')
        return "".join(out)
    return avec_defs(dessin)


# La guirlande en haut des deux murs : de petites boules en papier de riz clair, toutes de la même teinte
# (choix de Pauline, 21 décembre 2026 ; les boules de coton de couleur, les ampoules et le fil de lumière écartés)
FIL = "#B89A74"  # un fil de lin, plus foncé que les murs crème pour qu'on le suive
PAPIER_RIZ = ("#FFFEFA", "#F8F2E6", "#DDD0B9")
CERCEAU = "#CFC0A5"  # les cerceaux de bambou sous le papier


def radial(stops, fx=0.5, fy=0.5):
    """Un dégradé rond, dans la boîte de la forme qu'il remplit."""
    gid = _id("rond")
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}" />' for o, c, op in stops)
    P.DEFS.append(f'<radialGradient id="{gid}" cx="0.5" cy="0.5" r="0.5" fx="{fx}" fy="{fy}">{st}</radialGradient>')
    return f"url(#{gid})"


def trajet_guirlande(z_clou, creux, festons, bout, e=0.09):
    """Le fil, d'un bout du mur de gauche à l'angle puis au bout du mur de droite : une fonction par
    feston, qui rend le point du fil pour u de 0 à 1. Un fil qui pend dessine une parabole."""
    pts = []
    for mur in ("g", "d"):
        for k in range(festons):
            def point(u, mur=mur, k=k):
                long = bout - e
                s = (bout - long * (k + u) / festons) if mur == "g" else (e + long * (k + u) / festons)
                z = z_clou - creux * 4 * u * (1 - u)
                return (e, s, z) if mur == "g" else (s, e, z)
            pts.append(point)
    return pts


def guirlande_douce():
    """La guirlande qui suit le haut des deux murs, d'un clou de chêne à l'autre.
    Le jour, elle est éteinte, du papier mat sans lueur ni ombre (Pauline) ; elle s'allume le
    soir et la nuit."""
    def dessin():
        festons = trajet_guirlande(6.76, 0.3, 3, P.W - 0.3)
        def fil(dx=0.0, dy=0.0):
            d = []
            for i, pt in enumerate(festons):
                for j in range(0 if i == 0 else 1, 17):
                    a, b = P.p(*pt(j / 16))
                    d.append(f'{"L" if d else "M"}{a + dx:.1f} {b + dy:.1f}')
            return " ".join(d)
        accroches = [P.p(*pt(u)) for pt in festons for u in (0.125, 0.375, 0.625, 0.875)]
        rayon, chute = 5.4, 6.7
        boules = [(a, b + chute) for a, b in accroches]
        out = []  # le jour, rien autour des boules, ni lueur ni ombre (Pauline)
        # Le soir et la nuit, les lueurs sur le mur, derrière les boules : elles respirent, les boules restent fixes
        for moment, r, c, op in (("soir", 15, "#FFCF8C", 0.65), ("nuit", 18, "#FFD48A", 0.7)):
            lueur = radial(((0, c, 0.9), (0.35, c, 0.45), (1, c, 0)))
            out.append(f'<g class="vue vue-{moment}" opacity="{op}">'
                       + "".join(f'<circle class="lueur" style="animation-delay:-{(i * 1.3) % 4:.1f}s" cx="{a:.1f}" cy="{b:.1f}" r="{r}" fill="{lueur}" />'
                                 for i, (a, b) in enumerate(boules)) + '</g>')
        out.append(f'<path d="{fil()}" fill="none" stroke="{FIL}" stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round" />')
        papier = radial(((0, PAPIER_RIZ[0], 1), (0.62, PAPIER_RIZ[1], 1), (1, PAPIER_RIZ[2], 1)), 0.4, 0.36)
        for (a, b), (_, haut) in zip(boules, accroches):
            # l'attache et le petit cercle du haut, puis la boule
            out.append(f'<path d="M{a:.1f} {haut:.1f} V{b - rayon + 0.6:.1f}" stroke="{FIL}" stroke-width="0.9" />'
                       f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{rayon}" fill="{papier}" />')
        # Allumées : le soir et la nuit, le papier de chaque boule s'éclaire de l'intérieur
        coeur = radial(((0, "#FFFDF0", 1), (0.5, "#FFF1C4", 0.85), (1, "#FFDF9A", 0.25)))
        for moment, op in (("soir", 0.45), ("nuit", 0.6)):
            out.append(f'<g class="vue vue-{moment}" opacity="{op}">'
                       + "".join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{rayon}" fill="{coeur}" />' for a, b in boules) + '</g>')
        # Les cerceaux : de fines courbes qui suivent la boule, plus creuses vers le bas
        d = []
        for a, b in boules:
            for k in (-0.62, -0.22, 0.2, 0.6):
                w, y = rayon * math.sqrt(1 - k * k) - 0.3, b + k * rayon
                d.append(f"M{a - w:.1f} {y:.1f} Q{a:.1f} {y + 1.6 + k:.1f} {a + w:.1f} {y:.1f}")
        out.append(f'<path d="{" ".join(d)}" fill="none" stroke="{CERCEAU}" stroke-width="0.5" opacity="0.75" />')
        # Les clous, en chêne clair comme la tringle
        for a, b in [P.p(*pt(0)) for pt in festons] + [P.p(*festons[-1](1))]:
            out.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="2.3" fill="{TRINGLE["y"]}" /><circle cx="{a - 0.5:.1f}" cy="{b - 0.6:.1f}" r="1.4" fill="{TRINGLE["haut"]}" />')
        return "".join(out)
    return avec_defs(dessin)


def halo_fenetre_doux():
    """Le jour, le mur s'éclaire autour de la fenêtre : une seule clarté estompée, sans cercle visible."""
    def dessin():
        xm, zm = (P.FENETRE["xa"] + P.FENETRE["xb"]) / 2, (P.FENETRE["za"] + P.FENETRE["zb"]) / 2
        pts = [(xm + 2.3 * math.cos(a), 0.003, zm + 2.0 * math.sin(a)) for a in [2 * math.pi * i / 48 for i in range(48)]]
        return f'<g class="vue vue-jour"><g filter="url(#{flou(12)})" opacity="0.4">' + plan(pts, "#FFFBF0") + "</g></g>"
    return avec_defs(dessin)


def lueurs_murs_douces():
    """La nuit, la guirlande n'éclaire qu'à peine le haut des murs (Pauline : c'était trop allumé)."""
    return "".join(pan(0, long, P.H_MUR - 0.2 * (k + 1), P.H_MUR - 0.2 * k, "#FFD98A", f' opacity="{0.035 * (1 - k / 10):.3f}"')
                   for k in range(10) for pan, long in ((P.pan_g, P.D), (P.pan_d, P.W)))


def contour_sol_doux():
    """Le parquet visible, au grand coin arrondi de devant : le voile du soir et de la nuit s'y arrête."""
    return [P.p(max(a, 0), max(b, 0), 0) for a, b in contour_socle()(SOCLE_DEBORD)]


def installe():
    """Les six meubles en style doux, validés par Pauline le 21 décembre 2026, et la pièce dessinée comme
    eux, à la place de ceux du générateur. genere_piece.py l'appelle à l'import : la pièce, le web et l'iPhone les dessinent."""
    P.dressing_ouvert, P.commode_metal, P.biblio_colonne = dressing_doux, enfilade_douce, bibliotheque_douce
    P.coiffeuse, P.coffre_malle, P.carton_a_ranger = coiffeuse_douce, malle_douce, carton_doux
    # La pièce elle-même : le parquet, les murs et la fenêtre ; l'ancien dessin reste là quand PIECE est faux
    if not hasattr(P, "_avant"):
        P._avant = dict(vues_fenetre=P.vues_fenetre, lueurs_nuit_murs=P.lueurs_nuit_murs, halo_fenetre=P.halo_fenetre, contour_sol=P.contour_sol, parquet=P.parquet, murs=P.murs, fenetre=P.fenetre)
    P.parquet = lambda: parquet_doux() if PIECE[0] else P._avant["parquet"]()
    P.murs = lambda: murs_doux() if PIECE[0] else P._avant["murs"]()
    P.fenetre = lambda: fenetre_douce() if PIECE[0] else P._avant["fenetre"]()
    P.guirlande = lambda: guirlande_douce() if PIECE[0] else ""
    P.vues_fenetre = lambda *f: vues_douces.vues_douces(*f) if PIECE[0] else P._avant["vues_fenetre"](*f)
    P.lueurs_nuit_murs = lambda: lueurs_murs_douces() if PIECE[0] else P._avant["lueurs_nuit_murs"]()
    P.halo_fenetre = lambda: halo_fenetre_doux() if PIECE[0] else P._avant["halo_fenetre"]()
    P.contour_sol = lambda: contour_sol_doux() if PIECE[0] else P._avant["contour_sol"]()
