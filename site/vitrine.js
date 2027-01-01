// La vitrine de Tiny Studio (L4-15), validée par Pauline le 31 décembre 2026 et posée sur le site le 1er janvier 2027.
// Le studio est le lieu de la page : il remplit l'accueil, entre dans l'iPhone, en ressort pour recevoir la robe. Les
// écrans sont de vraies captures de l'application, avec nos propres articles (images : atelier/images_vitrine.py).
// Pour regarder un état : ?sortie, celui du jour de la sortie ; ?p=2.5, un instant figé ; ?vers=details, fin ou pied ;
// ?moment=jour, soir ou nuit, la lumière du dernier tableau ; ?accueil, la vitrine même avec des articles (index.html)

// La fiche de l'App Store : vide tant que l'application n'est pas publiée. La remplir suffit à passer à l'état du jour
// de la sortie, le badge d'Apple à la place du bouton (L4-14)
const APP_STORE = "";

const q = new URLSearchParams(location.search), avant = !APP_STORE && !q.has("sortie"), fige = q.has("p") || q.has("vers"), calme = matchMedia("(prefers-reduced-motion: reduce)").matches;
const $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
// Un seul bouton à la fois : essayer avant la sortie, le badge officiel d'Apple ensuite ; qui a déjà des articles rouvre son studio
const BADGE = "https://toolbox.marketingtools.apple.com/api/v2/badges/download-on-the-app-store/black/fr-fr", aDesArticles = window.aDesArticles;
const mot = aDesArticles ? ["Ouvrir ton studio", "Ouvrir", "studio"] : ["Essayer le studio", "Essayer", "studio?essai"];
$$("[data-actions]").forEach((e) => { e.innerHTML = avant || aDesArticles ? `<a class="pilule" href="${mot[2]}">${mot[0]}</a>${avant ? `<p class="bientot">Bientôt disponible sur l’iPhone</p>` : ""}` : `<a class="store" href="${APP_STORE || "#"}"><img src="${BADGE}" alt="Télécharger dans l’App Store"></a><p class="bientot">Gratuit sur l’iPhone</p>`; });
// Le badge ne se charge pas : un bouton ordinaire prend sa place
$$(".store img").forEach((i) => i.addEventListener("error", () => { i.parentNode.className = "pilule"; i.replaceWith("Télécharger dans l’App Store"); }));
$("[data-cta]").textContent = avant || aDesArticles ? mot[1] : "Télécharger"; $("[data-cta]").href = avant || aDesArticles ? mot[2] : APP_STORE || "#";

const scene = $(".scene"), colle = $(".colle"), barre = $(".barre"), iphone = $(".iphone"), ecran = $(".ecran"), textes = $$(".texte").map((e) => ({ e, de: +e.dataset.de, a: +e.dataset.a }));
const E = Object.fromEntries($$("[data-e]").map((e) => [e.dataset.e, e])), A = Object.fromEntries($$("[data-m]").map((e) => [e.dataset.m, e])), G = Object.fromEntries($$("[data-g]").map((e) => [e.dataset.g, e]));
const feuille = $(".feuille"), touche = $(".touche"), menu = $(".menu"), etiquette = $(".reserve"), voile = $(".voile"), tiroir = $(".tiroir"), vole = $(".vole"), grande = $(".grande"), choix = $(".choix"), etoiles = $(".etoiles"), nuages = $$(".colle .nuages svg");
// Les pastilles de l'application : le nombre d'articles, crème quand le meuble est vide, un « % » quand un article est en promotion
const forme = (fond, bord) => `<g fill="${fond}" stroke="${bord}" stroke-width="2.5" stroke-linejoin="round"><path d="M11 23h12l-6 7z"/><rect width="34" height="25" rx="12.5"/></g>`;
$(".pastilles").innerHTML = [["dressing", 168.6, 108.5, 4], ["commode", 292.5, 192, 3], ["bibliotheque", 370.5, 171, 2], ["coiffeuse", 41.8, 125.9, 0], ["coffre", 234.1, 362.2, 0]].map(([nom, x, y, n]) => `<g transform="translate(${x} ${y})"><g class="saute" data-n="${nom}"><g opacity=".28" transform="translate(0 3)">${forme("#4A3328", "#4A3328")}</g>${forme(n ? "#C9557C" : "#EAD8C6", "#fff")}<text x="17" y="17.4" fill="${n ? "#fff" : "#85674F"}">${n}</text>${nom === "dressing" ? `<g class="promo" opacity="0"><circle cx="33" cy="1" r="8.5" fill="#F3D27A" stroke="#fff" stroke-width="2"/><text x="33" y="4.7" fill="#7A5A1A">%</text></g>` : ""}</g></g>`).join("");
const pastille = $("[data-n=dressing]"), nombre = pastille.querySelector("text"), promo = pastille.querySelector(".promo");
// Les toits de la fenêtre du studio, prolongés sur toute la largeur : le même dessin, trois lumières ; les étoiles, jamais derrière un texte
(() => {
  const TONS = { jour: { mur: ["#F6E7D3", "#F1DDCB", "#F9EEDF"], toit: ["#A9BECC", "#9DB3C4", "#B6C8D3"], vitre: "#C4DCE8", chem: "#D9A490", lit: 0 }, soir: { mur: ["#E9C3B8", "#DDB4B6", "#F0CDBB"], toit: ["#9C8FB4", "#8F84AC", "#AA9BBC"], vitre: "#C9A3B4", chem: "#B97F86", lit: .35 }, nuit: { mur: ["#5A639C", "#525A93", "#656DA6"], toit: ["#3B447C", "#353D73", "#434C86"], vitre: "#454D85", chem: "#4B4F88", lit: .62 } };
  let g = 7; const h = () => (g = (g * 16807) % 2147483647) / 2147483647, L = 1800, H = 300, P = [];
  for (let x = -30, i = 0; x < L; i++) { const l = 120 + Math.round(h() * 90), m = 92 + Math.round(h() * 86); P.push({ x, l, m, i, t: 44 + Math.round(h() * 22), c: h(), f: Array.from({ length: 24 }, h) }); x += l + 2; }
  const dessin = (n) => { const T = TONS[n]; return `<svg data-t="${n}" viewBox="0 0 ${L} ${H}" preserveAspectRatio="xMidYMax slice">` + P.map((b) => { const y = H - b.m, k = b.i % 3, n = Math.max(2, Math.round(b.l / 46)), e = b.l / n; let s = `<rect x="${b.x + b.l * (.2 + b.c * .4)}" y="${y - b.t - 20}" width="18" height="30" rx="3" fill="${T.chem}"/><path d="M${b.x} ${y}l13 ${-b.t + 5}q2 -5 8 -5h${b.l - 42}q6 0 8 5l13 ${b.t - 5}z" fill="${T.toit[k]}"/><rect x="${b.x}" y="${y}" width="${b.l}" height="${b.m}" fill="${T.mur[k]}"/><rect x="${b.x - 2}" y="${y - 3}" width="${b.l + 4}" height="7" rx="3" fill="${T.mur[(k + 1) % 3]}"/>`;
    for (let r = 0; r < 4; r++) for (let j = 0; j < n; j++) { const a = b.f[(r * n + j) % 24] < T.lit, fx = b.x + e * j + e / 2 - 9, fy = y + 20 + r * 46; s += `<rect x="${fx}" y="${fy}" width="18" height="27" rx="3" fill="${a ? "#FFE3A6" : T.vitre}"/>`; } return s; }).join("") + "</svg>"; };
  $(".toits").innerHTML = dessin("jour") + dessin("soir") + dessin("nuit");
  const seme = (n) => Array.from({ length: n }, () => [h() * 100, h() * 66]).filter(([x, y]) => innerWidth >= 900 ? !(x > 9 && x < 50 && y > 28) : !(y < 44 && x > 5 && x < 95));
  $(".etoiles").innerHTML = `<svg>${seme(80).map(([x, y]) => `<circle cx="${x}%" cy="${y}%" r="${(.8 + h() * 1.2).toFixed(1)}"/>`).join("")}</svg>` + seme(16).map(([x, y]) => `<i style="left:${x}%;top:${y}%;width:3.4px;height:3.4px;--d:${(h() * 4).toFixed(1)}"></i>`).join("");
})();
const [, toitsSoir, toitsNuit] = $$(".toits svg"), toits = $(".toits"), soleil = $(".soleil"), lune = $(".lune"), chiffres = $$(".heure b");
const FIN = 7.6, ARRETS = [0, 1.68, 2.36, 3.88, 4.88, 6.25, FIN];
const borne = (x) => Math.min(1, Math.max(0, x)), doux = (x) => x * x * (3 - 2 * x), sortie = (x) => 1 - (1 - x) ** 3, melange = (a, b, t) => a + (b - a) * t;
let M;
// Les quatre places de la pièce : l'accueil, l'écran de l'iPhone, le gros plan sur le dressing, le dernier tableau
function mesurer() {
  const l = innerWidth, h = $(".vue").offsetHeight, large = l >= 900, R = 496 / 458, e = ecran.offsetWidth, eh = ecran.offsetHeight, basDe = (x) => x.offsetTop + x.offsetHeight, [accueil, etape] = textes.map((x) => x.e), fin = textes.at(-1).e;
  const X = iphone.offsetLeft + ecran.offsetLeft, Y = iphone.offsetTop + ecran.offsetTop, milieu = X + e / 2;
  const libre = h - basDe(accueil) - 48, wa = large ? Math.min(l * .46, (h - 170) / R, 680) : Math.min(l * .9, libre / R), xa = large ? l - Math.max(32, l / 2 - 620, (l * .46 - wa) * .8) - wa : (l - wa) / 2, ya = large ? h / 2 + 32 - wa * R / 2 : basDe(accueil) + 24 + (libre - wa * R) / 2;
  const wp = large ? Math.min(l * .66, h * 1.04) : Math.min(l * 1.9, h * 1.06), xp = large ? etape.offsetLeft + 424 : l / 2 - wp * .38, yp = large ? h * .54 - wp * R * .42 : basDe(etape) + 4;
  // Le dernier tableau : la pièce à droite du texte sur ordinateur, dessous sur téléphone, toujours au-dessus du bouton
  const hn = large ? 96 : basDe(fin) + 16, dn = choix.offsetTop - (large ? 20 : 16) - hn, wn = Math.min(l * (large ? .46 : .94), dn / R, 680), xn = large ? Math.min(l * .52, l / 2 + 70) : (l - wn) / 2, W = Math.max(wa, wp);
  grande.style.setProperty("--W", W + "px");
  M = { l, h, large, e, eh, X, Y, W, R, sombre: h - iphone.offsetTop + 40, lune: Math.max(h * .4, basDe(fin) + 60), accueil: [xa, ya, wa / W], ecran: [X + e * .02985, Y + eh * .21396, e * .9403 / W], pres: [xp, yp, wp / W], nuit: [xn, hn + (dn - wn * R) / 2, wn / W] };
}
// La lumière du dernier tableau, choisie au doigt
const HEURES = { jour: 10, soir: 19, nuit: 23 }; let voulue = 23, glisse = 0;
function eclairer(m, vite) {
  const i = Object.keys(HEURES).indexOf(m), de = voulue, t0 = performance.now(), duree = 700 + Math.abs(HEURES[m] - de) * 100; choix.style.setProperty("--i", i); choix.querySelectorAll("input")[i].checked = true; cancelAnimationFrame(glisse);
  const pas = (la) => { const x = vite ? 1 : borne((la - t0) / duree); voulue = melange(de, HEURES[m], doux(x)); if (M) dessiner(p); if (x < 1) glisse = requestAnimationFrame(pas); }; pas(t0);
}
choix.addEventListener("change", (e) => eclairer(e.target.value, calme));
// Les bandes de Safari prennent la couleur du ciel
const BAS = { "#C6E0EE": "#FBF1E4", "#A8D3EA": "#F4E3D0", "#C3A0CB": "#FBCBA2", "#6468A6": "#B98F9F", "#2C3564": "#565E97" }; // le haut du ciel, puis le bas de la page
let bas = $(".bas"); const theme = $("[name=theme-color]"); let teinte = ""; const teinter = (ciel) => { const c = scrollY > scene.offsetHeight - innerHeight * .4 ? "#FCFAF7" : ciel; if (c === teinte) return; teinte = c; theme.content = document.documentElement.style.backgroundColor = c;
  const neuf = bas.cloneNode(); neuf.style.backgroundColor = BAS[c] || ""; neuf.hidden = !BAS[c]; bas.replaceWith(neuf); bas = neuf; /* remplacé et non repeint : Safari ne relit pas un élément déjà vu */ };
const poser = (e, o, t) => { e.style.opacity = o; if (t !== undefined) e.style.transform = t; };

// Un tap : le doigt se pose à l'endroit dit (en part de l'écran), s'enfonce, puis se relève
const TAPS = [[1.3, .283, .9337], [1.72, .66, .4732], [2.42, .828, .7335], [5.6, .734, .285]];
function taper(p, e, eh) {
  const [t0, x, y] = TAPS.reduce((a, b) => p >= b[0] ? b : a), u = (a, b) => doux(borne((p - t0 - a) / (b - a))), leve = u(.17, .28);
  poser(touche, u(0, .08) * (1 - leve), `translate3d(${x * e}px, ${y * eh}px, 0) scale(${1.3 - .3 * u(0, .08) - .14 * u(.08, .14) + .3 * leve})`);
}

// Tout l'écran se déduit d'un seul nombre, p : on peut remonter, s'arrêter au milieu, repartir
let heureVue = "";
function dessiner(p) {
  const s = (a, b, f = doux) => f(borne((p - a) / (b - a))), { e, eh, large, W, X, Y, l, h } = M;
  barre.classList.toggle("passe", p > .4);
  // Le ciel avance du jour au soir ; au dernier tableau, tout suit l'heure choisie
  const tard = s(6.45, 7), dernier = s(6.52, 7.1), H = melange(19, voulue, tard), c = (a, b) => doux(borne((H - a) / (b - a))), nuit = c(20.4, 22), couche = c(16.6, 18.6) * s(4.98, 5.53), sombre = H > 19.95;
  A.midi.style.opacity = p > 6 ? 1 : 0; A.soir.style.opacity = couche; A.crepuscule.style.opacity = c(19.15, 20.3); A.nuit.style.opacity = nuit; etoiles.style.opacity = c(21, 22.4) * dernier; G.soir.style.opacity = c(17.4, 18.4) * s(4.98, 5.53); G.nuit.style.opacity = c(20.6, 21.5); scene.classList.toggle("sombre", sombre);
  teinter(nuit > .5 ? "#2C3564" : sombre ? "#6468A6" : couche > .5 ? "#C3A0CB" : p > 6 ? "#A8D3EA" : "#C6E0EE");
  nuages.forEach((n, i) => { n.style.opacity = .85 * (1 - .3 * couche) * (1 - c(19.4, 21)); n.style.transform = `translate3d(${[-1, 1, 1][i] * p * (large ? 14 : 5)}px, ${p * [5, 4, 7][i]}px, 0)`; });
  toits.style.transform = `translate3d(0, ${(1 - dernier) * 101}%, 0)`; toitsSoir.style.opacity = c(17.4, 18.4); toitsNuit.style.opacity = c(20.6, 21.5);
  const f = (H - 10) / 9, g = c(20.2, 23), bas0 = Math.max(0, H - 19) * h * .32; poser(soleil, dernier * (1 - c(20, 20.8)), `translate3d(${l * melange(large ? .12 : .13, large ? .915 : .87, f)}px, ${(large ? h * .2 : M.lune + 12) - Math.sin(borne(f) * Math.PI) * h * .06 + bas0}px, 0)`); poser(lune, dernier * c(20.6, 21.6), `translate3d(${l * melange(large ? .3 : .7, large ? .4 : .86, g)}px, ${melange(h * .7, large ? h * .24 : M.lune, g)}px, 0) rotate(-14deg)`);
  const m = Math.floor(H * 60 + .01), t4 = String(Math.floor(m / 60)) + String(m % 60).padStart(2, "0"); if (t4 !== heureVue) { heureVue = t4; chiffres.forEach((x, i) => { if (x.textContent !== t4[i]) x.textContent = t4[i]; }); }
  // La pièce passe d'une place à l'autre
  const entre1 = s(.04, .84), sort = s(2.94, 3.5), rentre = s(4, 4.52), [a, b, t] = p < 2.4 ? [M.accueil, M.ecran, entre1] : p < 3.8 ? [M.ecran, M.pres, sort] : p < 5.38 ? [M.pres, M.ecran, rentre] : [M.nuit, M.nuit, 1];
  const monte = p < 5.38 ? 0 : (1 - dernier) * h * .55, dans = (p >= .92 && p < 2.88) || (p >= 4.6 && p < 5.38);
  grande.style.transform = `translate3d(${melange(a[0], b[0], t)}px, ${melange(a[1], b[1], t) + monte}px, 0) scale(${melange(a[2], b[2], t)})`; grande.style.zIndex = p >= 5.38 ? 1 : 3; grande.style.opacity = dans ? 0 : p >= 5.38 ? dernier : ""; // jamais cachée : la rallumer coûterait une image lente
  const seule = 1 - s(.12, .8) + s(3.04, 3.54) - s(3.94, 4.46) + s(6.45, 6.9); iphone.style.transform = `translate3d(0, ${seule * M.sombre}px, 0)`; iphone.style.visibility = seule > .995 ? "hidden" : "visible";
  poser(E.studio, p < 1 ? s(.84, .92) : 1 - s(2.86, 2.94)); poser(E.robe, s(4.52, 4.6)); taper(p, e, eh);
  // 1. L'article dans Safari, son menu, puis la feuille de partage
  const ouvre = s(.98, 1.24, sortie), ferme = s(2.68, 2.84); poser(E.boutique, s(.98, 1.08) * (1 - ferme), `translate3d(0, ${(1 - ouvre) * eh * .35}px, 0) scale(${melange(.9, 1, ouvre) - ferme * .08})`);
  const deplie = s(1.44, 1.62, sortie) - s(1.88, 1.98); poser(menu, borne(deplie * 2.5), `scale(${melange(.25, 1, deplie)})`);
  const haut = s(1.92, 2.22, sortie) - s(2.66, 2.84); poser(feuille, borne(haut * 4), `translate3d(0, ${(1 - haut) * eh * .5}px, 0)`);
  // 2. La pièce sort de l'iPhone et la robe rejoint le dressing
  const petit = e * .1595 / 100, x0 = X + e * .0915, y0 = Y + eh * .5625, P = M.pres[2] * W, k = P * .1 / 100, x1 = M.pres[0] + P * .335 - 50 * k, y1 = M.pres[1] + P * M.R * .435 - 50 * k, v = s(2.8, 3.68), arc = Math.sin(v * Math.PI);
  poser(vole, s(2.68, 2.74) - s(3.62, 3.72), `translate3d(${melange(x0, x1, v)}px, ${melange(y0, y1, v) - arc * h * .06}px, 0) scale(${melange(petit, k, v) + arc * .5})`);
  const rebond = Math.sin(borne((p - 3.66) / .22) * Math.PI), n = p < 3.68 ? "4" : "5"; if (nombre.textContent !== n) nombre.textContent = n; pastille.style.transform = rebond > 0 ? `scale(${1 + rebond * .35})` : ""; promo.style.opacity = s(3.68, 3.8);
  const dressing = s(4.6, 4.86, sortie); poser(tiroir, dressing > 0 ? 1 : 0, `translate3d(0, ${(1 - dressing) * eh * .95}px, 0)`); voile.style.opacity = dressing;
  // 3. La liste s'ouvre chez un proche, qui touche la robe : l'étiquette tombe dessus et se pose
  const liste = s(5.08, 5.38, sortie); poser(E.liste, s(5.08, 5.2), `translate3d(0, ${(1 - liste) * eh * .35}px, 0) scale(${melange(.9, 1, liste)})`);
  const chute = s(5.74, 5.94, (x) => x * x), pose = Math.sin(borne((p - 5.94) / .2) * Math.PI); poser(etiquette, s(5.74, 5.8), `translate3d(0, ${(chute - 1) * eh * .07}px, 0) scale(${1.45 - .45 * chute + .05 * pose}, ${1.45 - .45 * chute - .12 * pose})`);
  // 4. La lumière sous le doigt
  const main = s(7, 7.25); poser(choix, main); choix.style.visibility = main < .01 ? "hidden" : "visible";
  textes.forEach(({ e: x, de, a: fin }) => { const arrive = s(de, de + .2), o = arrive * (1 - s(fin, fin + .16)), dy = (1 - arrive) * 28 - s(fin, fin + .16) * (large ? 28 : 10); x.style.opacity = o; x.style.visibility = o < .01 ? "hidden" : "visible"; x.style.transform = `translate3d(0, ${dy}px, 0)${large ? " translateY(-50%)" : ""}`; });
}

// Safari peut lancer la page avant de connaître sa hauteur : sans hauteur, on reste au début
// Le dernier tableau reste en place un tiers d'écran, le temps de toucher le bouton
const cible = () => { const d = scene.offsetHeight - innerHeight * 1.4; return d > 0 ? borne((scrollY - scene.offsetTop) / d) * FIN : 0; };
let p = 0, vu = 0, marche = false;
// Le mouvement rattrape le doigt en douceur ; rien ne tourne quand la page est immobile
function avancer(la) {
  const dt = Math.min(.05, (la - vu) / 1000 || .016), v = cible(), c = calme ? ARRETS.reduce((a, b) => Math.abs(b - v) < Math.abs(a - v) ? b : a) : v; vu = la;
  p += (c - p) * (calme ? 1 : 1 - Math.exp(-dt * 10)); if (Math.abs(c - p) < .0004) p = c;
  dessiner(p); if (p !== c) requestAnimationFrame(avancer); else marche = false;
}
const reveiller = () => { if (!marche) { marche = true; vu = performance.now(); requestAnimationFrame(avancer); } };

// L'accueil n'attend jamais plus de 0,6 seconde ; si les lettres arrivent après, on remesure
const pretes = Promise.all([document.fonts.load("600 40px Fredoka"), ...$$(fige ? "img:not(.store img)" : ".grande [data-g=jour]").map((i) => i.decode().catch(() => 0))]);
Promise.race([pretes, new Promise((f) => setTimeout(f, fige ? 4000 : 600))]).then(() => {
  mesurer(); if (q.has("moment")) eclairer(q.get("moment"), true);
  if (fige) { document.documentElement.classList.add("fige", "pret"); $$(".monte").forEach((e) => e.classList.add("vu")); if (/fin|pied/.test(q.get("vers"))) barre.classList.add("fini"); dessiner(Number(q.get("p") || FIN)); if (q.has("vers")) { scene.style.display = "none"; $(".suite").style.margin = 0; if (q.get("vers") === "fin") $(".details").style.display = "none"; if (q.get("vers") === "pied") scrollTo({ top: 1e6, behavior: "instant" }); } return; }
  document.documentElement.classList.add("pret"); setTimeout(() => document.documentElement.classList.add("pose"), 1500); p = cible(); dessiner(p);
  // Les images suivantes se préparent d'avance, une à une : aucune ne se décode en plein mouvement
  pretes.then(async () => { mesurer(); dessiner(p); for (const i of $$(".colle img:not(.store img)")) await i.decode().catch(() => 0); });
  addEventListener("scroll", reveiller, { passive: true });
  // La hauteur de la scène suit l'écran, pas la barre de Safari qui se replie
  new ResizeObserver(() => { mesurer(); p = cible(); dessiner(p); }).observe(scene);
  new IntersectionObserver(([o]) => barre.classList.toggle("fini", o.isIntersecting)).observe($(".fin .actions"));
  const guet = new IntersectionObserver((v) => v.forEach((o) => { if (o.isIntersecting) { o.target.classList.add("vu"); guet.unobserve(o.target); } }), { threshold: .15 }); $$(".monte").forEach((e) => guet.observe(e));
});
