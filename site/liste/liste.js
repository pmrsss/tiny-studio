// La page des proches : la liste, une envie de près, réserver, annuler (L2-04 et L2-05). La page arrive avec ses
// données ; tout texte est posé comme du texte, jamais comme du code
const donnees = JSON.parse(document.getElementById("donnees").textContent);
const lieu = document.getElementById("page"), ici = location.pathname.replace(/\/$/, "");

function el(balise, attributs = {}, ...enfants) {
  const e = document.createElement(balise);
  for (const [nom, valeur] of Object.entries(attributs)) {
    if (valeur === undefined || valeur === false) continue;
    if (nom.startsWith("on")) e.addEventListener(nom.slice(2), valeur); else e.setAttribute(nom, valeur === true ? "" : valeur);
  }
  e.append(...enfants.flat().filter((x) => x !== undefined && x !== null && x !== false && x !== ""));
  return e;
}
function dessin(taille, trait) {
  const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"), p = document.createElementNS(s.namespaceURI, "path");
  for (const [n, v] of Object.entries({ width: taille, height: taille, viewBox: "0 0 16 16", fill: "none", stroke: "currentColor", "stroke-width": 2.7, "stroke-linecap": "round", "stroke-linejoin": "round", "aria-hidden": "true" })) s.setAttribute(n, v);
  p.setAttribute("d", trait); s.append(p); return s;
}
const COCHE = "m3 8.6 3.3 3.3L13 4.8", CROIX = "m3 3 10 10M13 3 3 13";

// MARK: Le prix, la boutique : les mêmes règles que sur l'iPhone (Envie.swift, Prix.swift)

const ecrire = (montant, devise) => {
  const n = Math.round(Number(montant) * 100) / 100;
  return `${n.toLocaleString("fr-FR", { minimumFractionDigits: n % 1 ? 2 : 0, maximumFractionDigits: 2 }).replace(/\u202f/g, "\u00a0")}\u00a0${devise === "EUR" ? "€" : devise}`;
};
function prixDe(e) {
  const ajout = e.prixMontant ? ecrire(e.prixMontant, e.prixDevise) : e.prixTexte || "";
  const relu = e.prixVerifieMontant && Number(e.prixVerifieLe || 0) >= Number(e.prixCaptureLe || 0) ? ecrire(e.prixVerifieMontant, e.prixVerifieDevise) : "";
  const euros = relu ? (e.prixVerifieDevise === "EUR" ? e.prixVerifieMontant : 0) : e.prixDevise === "EUR" ? e.prixMontant : 0;
  // Le prix barré va avec le prix de l'ajout : il ne vaut plus rien après un changement
  const barre = relu && ajout && relu !== ajout ? "" : e.prixBarreMontant ? ecrire(e.prixBarreMontant, e.prixDevise) : e.prixBarreTexte || "";
  return { texte: relu || ajout, barre, euros: Number(euros) || 0, vuLe: Number(relu ? e.prixVerifieLe : e.prixCaptureLe) || 0 };
}
function quand(ms) {
  const d = new Date(ms), jour = (x) => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime(), ecart = Math.round((jour(new Date()) - jour(d)) / 86400000);
  if (ecart <= 0) return "aujourd’hui";
  if (ecart === 1) return "hier";
  return `le ${d.toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: d.getFullYear() === new Date().getFullYear() || ecart < 300 ? undefined : "numeric" }).replace(/^1 /, "1er ")}`;
}
const boutiqueDe = (e) => { if (!e.lien) return ""; try { return e.boutique || e.marque || new URL(e.lien).hostname.replace(/^www\./, ""); } catch { return ""; } };
// Un nombre ne se sépare pas de son unité en fin de ligne
const coller = (texte) => texte.replace(/(\d) (?=(g|kg|mg|ml|cl|l|mm|cm|m|cm2|m2|pouces|€|%)(?![\p{L}\d]))/giu, "$1\u00a0");
const nomDe = (e) => coller(e.titre || boutiqueDe(e) || "Sans nom");
const RESEAUX = /^(tiktok|instagram|pinterest|facebook|threads|youtube|snapchat|x)$/i;
const versBoutique = (e, verbe, classe) => e.lien && el("a", { class: classe, href: e.lien, target: "_blank", rel: "noopener noreferrer" }, `${verbe} ${RESEAUX.test(boutiqueDe(e)) ? "sur" : "chez"} ${boutiqueDe(e)}`);
const ligne = (e) => { const p = prixDe(e); return p.texte && el("p", { class: "prix" }, p.texte, p.barre && el("s", { "aria-label": `au lieu de ${p.barre}` }, p.barre)); };

// MARK: La photo, cadrée comme sur l'iPhone (CadragePhoto, Vignettes.swift)

// Le fond, la couleur que partagent au moins cinq des huit points du bord, et le contour du produit. Rien si le fond n'est pas uni
function analyser(img) {
  const k = Math.min(1, 160 / Math.max(img.naturalWidth, img.naturalHeight)), w = Math.max(8, Math.round(img.naturalWidth * k)), h = Math.max(8, Math.round(img.naturalHeight * k));
  const ctx = Object.assign(document.createElement("canvas"), { width: w, height: h }).getContext("2d", { willReadFrequently: true });
  ctx.drawImage(img, 0, 0, w, h);
  const d = ctx.getImageData(0, 0, w, h).data, pixel = (x, y) => { const i = (y * w + x) * 4; return [d[i], d[i + 1], d[i + 2]]; };
  const ecart = (p, q) => Math.max(Math.abs(p[0] - q[0]), Math.abs(p[1] - q[1]), Math.abs(p[2] - q[2]));
  const xs = [1, w >> 1, w - 2], ys = [1, h >> 1, h - 2], points = xs.flatMap((x, i) => ys.filter((_, j) => i !== 1 || j !== 1).map((y) => pixel(x, y)));
  const groupe = points.map((p) => points.filter((q) => ecart(p, q) <= 16)).reduce((a, g) => g.length > a.length ? g : a);
  if (groupe.length < 5) return null;
  const fond = [0, 1, 2].map((i) => Math.round(groupe.reduce((s, p) => s + p[i], 0) / groupe.length)), clarte = (p) => (p[0] + p[1] + p[2]) / 3;
  const ombre = (p) => { const a = clarte(fond) - clarte(p); return a > 0 && a < 70 && Math.max(...p) - Math.min(...p) < 20; };
  let x0 = w, y0 = h, x1 = -1, y1 = -1;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const p = pixel(x, y); if (ecart(p, fond) > 28 && !ombre(p)) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } }
  const bords = [x0 <= w * .03, y0 <= h * .03, x1 >= w * .97 - 1, y1 >= h * .97 - 1].filter(Boolean).length;
  return { fond, contour: x1 < 0 || bords >= 2 ? null : { x: x0 / w, y: y0 / h, l: (x1 + 1 - x0) / w, h: (y1 + 1 - y0) / h } };
}
function cadrer(img, cadrage, rapport) {
  const L = img.naturalWidth, H = img.naturalHeight, entier = { x: 0, y: 0, l: 1, h: 1 }, lu = cadrage ? null : analyser(img);
  let place;
  const poser = (c, part) => { const k = part * Math.min(rapport / (c.l * L), 1 / (c.h * H)), l = L * k / rapport, h = H * k; return { x: .5 - (c.x + c.l / 2) * l, y: .5 - (c.y + c.h / 2) * h, l, h }; };
  if (cadrage === "livre") place = poser(entier, .84);
  else if (lu && (lu.contour || L >= H)) { img.parentElement.style.backgroundColor = `rgb(${lu.fond})`; place = poser(lu.contour || entier, .8); }
  else { const k = Math.max(rapport / L, 1 / H), l = L * k / rapport, h = H * k; place = { x: (1 - l) / 2, y: H > L && !cadrage ? 0 : (1 - h) / 2, l, h }; }
  for (const [cote, v] of [["left", place.x], ["top", place.y], ["width", place.l], ["height", place.h]]) img.style[cote] = `${v * 100}%`;
  img.classList.add("prete");
}
function photo(e, classe, pastille) {
  const cadre = el("span", { class: `photo ${classe}` });
  const sans = () => cadre.replaceChildren(el("img", { class: "sans", src: "/liste/sans-photo.svg", alt: "" }), ...(pastille ? [pastille] : []));
  if (!e.photo) sans(); else {
    const img = el("img", { alt: "", decoding: "async", loading: classe === "case" ? "lazy" : "eager", onerror: sans, onload: () => { const r = cadre.getBoundingClientRect(); cadrer(img, e.cadrage, r.width && r.height ? r.width / r.height : 1); } });
    cadre.append(img, ...(pastille ? [pastille] : [])); img.src = `${ici}/envies/${e.id}/photo`;
  }
  return cadre;
}

// MARK: La liste

let choix = "tout", ouverte = null;
const pastille = (e) => e.etat === "mienne" ? el("span", { class: "etat toi" }, dessin(13, COCHE), "Réservé par toi") : e.etat === "reservee" ? el("span", { class: "etat" }, "Déjà réservé") : null;
const FILTRES = [["tout", "Tout", () => true], ["libres", "Disponibles", (e) => e.etat !== "reservee"], ["petit", "Moins de 30 €", (e, p) => p > 0 && p < 30], ["moyen", "30 à 100 €", (e, p) => p >= 30 && p <= 100], ["grand", "Plus de 100 €", (e, p) => p > 100]];
const trier = (cle) => { const garde = FILTRES.find((f) => f[0] === cle)[2]; return donnees.envies.filter((e) => garde(e, prixDe(e).euros)); };

// L'accroche, choix de Pauline, tant que la liste n'a pas son propre mot. Un long mot se replie sur deux lignes
const ACCROCHE = "Choisis sa prochaine surprise.";
let deplie = false;
const enTete = () => el("header", { class: "haut" }, el("div", {}, el("h1", {}, donnees.titre), el("p", { class: "mot" }, donnees.message || ACCROCHE)), studio());
function replier() {
  const mot = lieu.querySelector(".haut .mot"); if (deplie) return;
  mot.classList.add("court"); if (mot.scrollHeight <= mot.clientHeight + 1) return mot.classList.remove("court");
  const suite = el("button", { class: "suite", onclick: () => { deplie = true; mot.classList.remove("court"); suite.remove(); mot.tabIndex = -1; mot.focus(); } }, "Lire la suite"); mot.after(suite);
}
const studio = () => el("picture", { class: "studio" }, el("source", { srcset: "/liste/studio-nuit.jpg", media: "(prefers-color-scheme: dark)" }), el("img", { src: "/liste/studio-jour.jpg", alt: "", width: 600, height: 600 }));
const seule = (titre, texte, ...suite) => lieu.replaceChildren(el("div", { class: "seule" }, studio(), el("h1", { tabindex: -1 }, titre), texte && el("p", { class: "mot" }, texte), ...suite));
// Après un geste, VoiceOver et le clavier vont à ce qui vient de changer
const dire = (...quoi) => { seule(...quoi); lieu.querySelector("h1").focus(); };

function carte(e) {
  return el("li", {}, el("button", { class: `carte ${e.etat}`, "data-id": e.id, onclick: () => ouvrir(e.id) },
    photo(e, "case", pastille(e)), e.marque && el("span", { class: "marque" }, e.marque), el("span", { class: "nom" }, nomDe(e)), ligne(e)));
}
function montrer() {
  if (donnees.page === "fermee") return seule("Cette liste n’est plus ouverte", "Demande un nouveau lien à la personne qui te l’a envoyé.");
  if (donnees.page === "panne") return seule("La liste ne s’ouvre pas", "Réessaie dans un moment.", el("button", { class: "rose", onclick: () => location.reload() }, "Réessayer"));
  if (donnees.page === "annulation") return montrerAnnulation();
  const parties = donnees.parties > 0 && el("p", { class: "note" }, donnees.parties > 1 ? `${donnees.parties} envies que tu avais réservées ne sont plus dans la liste.` : "Une envie que tu avais réservée n’est plus dans la liste.");
  if (!donnees.envies.length) return seule(donnees.titre, "La liste est vide pour l’instant.", parties);
  // Un filtre ne se montre que s'il sert : une longue liste, et des envies des deux côtés
  const utiles = donnees.envies.length < 6 ? [] : FILTRES.filter(([cle]) => { const n = trier(cle).length; return cle === "tout" || cle === choix || (n > 0 && n < donnees.envies.length); });
  if (utiles.length < 2) choix = "tout";
  const place = lieu.querySelector(".filtres")?.scrollLeft;
  lieu.replaceChildren(enTete(), parties || "",
    utiles.length > 1 ? el("div", { class: "filtres", role: "group", "aria-label": "Filtrer" }, utiles.map(([cle, nom]) => el("button", { class: "puce", "aria-pressed": String(cle === choix), "data-filtre": cle, onclick: () => { choix = cle; montrer(); lieu.querySelector(`[data-filtre="${cle}"]`).focus(); } }, nom))) : "",
    trier(choix).length ? el("ul", { class: "grille" }, trier(choix).map(carte)) : el("p", { class: "mot rien" }, "Rien avec ce filtre pour l’instant."));
  replier();
  if (place) lieu.querySelector(".filtres").scrollLeft = place;
}

// Ce qui a changé pendant que la page était ouverte
async function rafraichir() {
  try {
    const r = await fetch(`${ici}/donnees`, { cache: "no-store" });
    if (r.status === 404) Object.assign(donnees, { page: "fermee" }); else if (r.ok) Object.assign(donnees, { page: "liste" }, await r.json()); else return;
    if (donnees.page === "fermee") tiroir.close();
    const la = document.activeElement?.dataset?.id; montrer(); if (la) lieu.querySelector(`[data-id="${la}"]`)?.focus({ preventScroll: true });
  } catch { /* hors ligne, la page garde ce qu'elle montre */ }
}

// MARK: Une envie de près

const tiroir = el("dialog", { class: "tiroir", "aria-labelledby": "nom", onclick: (c) => { if (c.target === tiroir) tiroir.close(); }, onclose: () => { if (tiroir.open) return; const id = ouverte; ouverte = null; montrer(); lieu.querySelector(`[data-id="${id}"]`)?.focus({ preventScroll: true }); } });
document.body.append(tiroir);

function remplir(...contenu) {
  tiroir.replaceChildren(el("div", { class: "dedans" }, ...contenu, el("button", { class: "fermer", "aria-label": "Fermer", onclick: () => tiroir.close() }, dessin(16, CROIX))));
  tiroir.scrollTop = 0; tiroir.querySelector("#nom")?.focus({ preventScroll: true });
}
function ouvrir(id) { ouverte = id; if (!tiroir.open) tiroir.showModal(); decrire(); }

const laisser = (id) => { const e = donnees.envies.find((x) => x.id === id); return e ?? {}; };   // la liste a pu être relue entre-temps
function decrire(message) {
  const e = donnees.envies.find((x) => x.id === ouverte); if (!e) return tiroir.close();
  const p = prixDe(e), ancien = p.vuLe && Date.now() - p.vuLe > 30 * 86400000;
  const details = [e.variante, p.texte && p.vuLe && (ancien ? `Prix à revérifier, vu ${quand(p.vuLe)}` : `Prix vu ${quand(p.vuLe)}`)].filter(Boolean);
  const etat = { disparu: "La boutique ne montre plus cet article.", epuise: "Épuisé la dernière fois." }[e.disponibilite];
  remplir(photo(e, "pres", pastille(e)), e.marque && el("p", { class: "marque" }, e.marque), el("h2", { id: "nom", tabindex: -1 }, nomDe(e)), ligne(e),
    details.map((t) => el("p", { class: "date" }, t)), etat && el("p", { class: "date" }, etat), el("p", { class: "alerte", role: "alert" }, message || ""),
    e.etat === "libre" ? [el("button", { class: "rose", onclick: (c) => reserver(e, c.currentTarget) }, "Réserver"), el("p", { class: "date secret" }, "Ça reste une surprise."), versBoutique(e, "Voir", "clair")]
      : e.etat === "mienne" ? [versBoutique(e, "Acheter", "rose"), el("button", { class: "clair", onclick: (c) => annuler(e, c.currentTarget) }, "Annuler ma réservation"), e.annulation && garder(e)] : versBoutique(e, "Voir", "clair"));
}

const PANNE = "Ça n’a pas marché. Vérifie le réseau et réessaie.";
const attendre = (bouton) => { bouton.disabled = true; bouton.setAttribute("aria-busy", "true"); };
async function envoyer(methode, e) {
  const r = await fetch(`${ici}/envies/${e.id}`, { method: methode });
  return { bon: r.ok, ...await r.json().catch(() => ({ erreur: "panne" })) };
}

async function reserver(e, bouton) {
  attendre(bouton);
  const r = await envoyer("POST", e).catch(() => ({ erreur: "panne" }));
  if (r.bon) { Object.assign(e, { etat: "mienne", annulation: r.annulation }); Object.assign(laisser(e.id), { etat: "mienne", annulation: r.annulation }); if (ouverte === e.id) confirmer(e); else montrer(); return; }
  if (r.erreur === "deja-reservee") laisser(e.id).etat = "reservee";
  if (r.erreur === "liste-fermee") { tiroir.close(); return rafraichir(); }
  if (r.erreur === "envie-partie") {
    if (ouverte === e.id) remplir(el("h2", { id: "nom", class: "titre", tabindex: -1 }, "Cette envie n’est plus dans la liste"), el("button", { class: "rose", onclick: () => tiroir.close() }, "Revenir à la liste"));
    return rafraichir();
  }
  if (ouverte === e.id) decrire({ "deja-reservee": "Quelqu’un vient de la réserver.", "trop-de-reservations": `Tu as déjà réservé ${r.plafond} envies ici.` }[r.erreur] || PANNE);
}
async function annuler(e, bouton) {
  attendre(bouton);
  const r = await envoyer("DELETE", e).catch(() => ({ erreur: "panne" }));
  if (r.bon) { laisser(e.id).etat = "libre"; if (ouverte === e.id) tiroir.close(); else montrer(); return; }
  if (r.erreur === "liste-fermee" || r.erreur === "pas-a-toi") { await rafraichir(); if (ouverte === e.id) decrire("Ta réservation avait déjà été annulée."); return; }
  if (ouverte === e.id) decrire(PANNE);
}

// Un autre navigateur ne reconnaît pas ce proche : seul ce lien lui permet d'y annuler
function garder(e) {
  const adresse = `${location.origin}/l/annuler/${e.annulation}`, dit = el("p", { class: "date", role: "status" }, "Pour annuler depuis un autre appareil.");
  // Le partage du téléphone, sinon une copie. Fermer le partage sans rien choisir n'est pas une erreur
  const envoi = async () => {
    try { if (navigator.share && matchMedia("(pointer: coarse)").matches) return await navigator.share({ title: `Annuler ma réservation\u00a0: ${e.titre || "une envie"}`, url: adresse }); } catch (x) { if (x.name === "AbortError") return; }
    try { await navigator.clipboard.writeText(adresse); dit.textContent = "Lien copié."; } catch { dit.replaceChildren(el("a", { href: adresse }, adresse)); }
  };
  return el("div", { class: "garder" }, el("button", { class: "clair", onclick: envoi }, "Garder le lien d’annulation"), dit);
}
function confirmer(e) {
  remplir(el("div", { class: "fait" }, photo(e, "petite"), el("span", { class: "coche" }, dessin(22, COCHE))), el("h2", { id: "nom", class: "titre", tabindex: -1 }, "C’est réservé\u00a0!"), el("p", { class: "mot" }, "Les autres proches ne verront pas ton nom."),
    versBoutique(e, "Acheter", "rose") || el("button", { class: "rose", onclick: () => tiroir.close() }, "Revenir à la liste"), garder(e));
}

// MARK: Le lien d'annulation. L'ouvrir ne suffit pas : une messagerie ouvre les liens toute seule

function montrerAnnulation() {
  if (!donnees.valable) return seule("Rien à annuler", "Cette réservation n’existe plus.");
  const alerte = el("p", { class: "alerte", role: "alert" });
  seule("Annuler ta réservation\u00a0?", donnees.envie ? `${coller(donnees.envie)}\nUn autre proche pourra l’offrir.` : "Un autre proche pourra offrir cette envie.", el("button", { class: "rose", onclick: async ({ currentTarget: b }) => {
    attendre(b); alerte.textContent = "";
    const r = await fetch(ici, { method: "DELETE" }).catch(() => null);
    if (r?.ok) { dire("C’est annulé", "L’envie est de nouveau disponible."); return; }
    if (r?.status === 404) { donnees.valable = false; montrer(); return lieu.querySelector("h1").focus(); }
    b.disabled = false; b.removeAttribute("aria-busy"); alerte.textContent = PANNE;
  } }, "Annuler ma réservation"), alerte);
}

montrer();
if (donnees.page === "liste") {
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && !tiroir.open) rafraichir(); });
  addEventListener("pageshow", (e) => { if (e.persisted) rafraichir(); });
}
