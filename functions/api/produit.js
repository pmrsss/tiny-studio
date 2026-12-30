// La fonction du lien collé (issue n° 9, contrat docs/api.md) : GET /api/produit?lien=…
// Elle télécharge la page du produit avec ses garde-fous, la passe au moteur commun (site/moteur.js,
// le même que celui du favori) et rend la fiche en JSON. Elle ne stocke rien et n'utilise aucune clé.
import "../../site/moteur.js";

// Le service dit qui il est et où le trouver, à la suite d'un nom de navigateur : seul, son nom fait refuser
// quelques boutiques (mesuré sur 85 le 30 décembre 2026)
const UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15 TinyStudio/1.0 (+https://tiny-studio.app)";
const DELAI_MS = 8000;
const TAILLE_MAX = 2 * 1024 * 1024;
// Un lien raccourci d'application en demande plus qu'une boutique : zara.app.link en passe plusieurs avant l'article
const REDIRECTIONS_MAX = 5;
const DEMANDES_PAR_MINUTE = 30;

// Les pages où une boutique envoie un robot
const REFUS = /\/[^/]*(error-?_?(403|429)|captcha|blocked|access-?denied|forbidden|challenge)[^/]*(\/|$)/i;

const MESSAGES = {
  "lien-invalide": "Ce lien ne fonctionne pas : il doit commencer par https://",
  "rien-trouve": "Je n'ai pas trouvé d'informations sur cette page. Remplis l'article à la main.",
  "trop-de-demandes": "Trop de demandes d'un coup. Réessaie dans une minute.",
  "site-refuse": "Ce site ne se laisse pas lire. Remplis l'article à la main.",
  "site-occupe": "Cette boutique reçoit trop de demandes en ce moment. Réessaie dans une minute, ou remplis l'article à la main.",
  "article-disparu": "La boutique ne montre plus cet article : il n'est peut-être plus en vente. Le lien est gardé : remplis le reste à la main.",
  "publication": "C'est une publication, pas un article. Colle plutôt le lien de la page de la boutique.",
  "boutique-retiree": "Cette boutique ne permet pas la lecture. Remplis l'article à la main.",
  "delai-depasse": "Ce site met trop de temps à répondre. Remplis l'article à la main."
};

function reponse(corps, code) {
  return new Response(JSON.stringify(corps), {
    status: code || 200,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", "x-content-type-options": "nosniff" }
  });
}

// Une lecture qui échoue rend quand même ce que le lien dit à lui seul : l'envie s'enregistre avec lui,
// et rien n'est deviné (L1-05, 23 décembre 2026)
function erreur(code, nom, lien, arrivee) {
  const corps = { erreur: nom, message: MESSAGES[nom] || "" };
  if (lien) {
    const { site, article } = destination(lien, arrivee, nom);
    corps.fiche = Object.assign({ lien, lienCanonique: globalThis.TinyMoteur.nettoyerLien(article) }, enseigne(site));
  }
  return reponse(corps, code);
}

// Où un lien raccourci a mené, même quand la page refuse : le site, et l'article si c'en est un. L'accueil
// d'une boutique (« /fr/fr/ ») ou une page de connexion n'en est pas un : deux envies s'y confondraient. Le
// magasin d'applications ne dit rien. Tout autre lien reste ce qu'il est, où que la boutique l'envoie
function destination(lien, arrivee, nom) {
  const recu = { site: lien, article: lien };
  if (!arrivee || !raccourci(lien) || raccourci(arrivee)) return recu;
  const a = new URL(arrivee);
  if (REFUS.test(a.pathname) || /^((apps|itunes)\.apple|play\.google)\.com$/.test(a.hostname)) return recu;
  const article = nom !== "article-disparu" && !/^(\/[a-z]{2}([-_][a-z]{2})?)*\/?$/i.test(a.pathname)
    && !/\/(log-?in|sign-?in|connexion|identification|auth)(\/|\.|$)/i.test(a.pathname);
  return { site: arrivee, article: article ? arrivee : lien };
}

// Les boutiques dont l'adresse seule n'écrit pas bien le nom
const NOMS = { zarahome: "Zara Home", leroymerlin: "Leroy Merlin", "net-a-porter": "Net-a-Porter" };

// Les liens raccourcis que les applications partagent (L1-16b, 24 décembre 2026). Leur adresse n'est pas
// une marque (« PIN », « AMZN ») : elle dit le site, ou rien quand tout le monde s'en sert
const RACCOURCIS = {
  "amzn.eu": "Amazon", "amzn.to": "Amazon", "a.co": "Amazon",
  "etsy.me": "Etsy", "ebay.us": "eBay", "t.co": "", "app.link": "", "onelink.me": "", "page.link": "", "bit.ly": "", "lnk.to": "", "linktr.ee": ""
};
function raccourci(lien) {
  const hote = new URL(lien).hostname.toLowerCase();
  return Object.keys(RACCOURCIS).find((h) => hote === h || hote.endsWith("." + h));
}

// La boutique d'après son adresse. Sur le site d'une marque, c'est aussi la marque : l'envie affiche
// « ZARA », comme quand la page se lit (Pauline, 23 décembre 2026). Un site qui vend plusieurs marques
// ou un réseau social ne dit rien de la marque, qui reste vide
function enseigne(lien) {
  const moteur = globalThis.TinyMoteur;
  const reseau = moteur.nomDuReseau(lien);
  if (reseau) return { boutique: reseau, marque: "" };
  const court = raccourci(lien);
  if (court) return { boutique: RACCOURCIS[court], marque: "" };
  const site = moteur.nomBoutique("", lien).toLowerCase();
  const boutique = NOMS[site] || site.split("-").map((mot) => mot.charAt(0).toUpperCase() + mot.slice(1)).join(" ");
  const sansMarque = moteur.PLATEFORMES.includes(site) || /^(co|com)$/.test(site);
  return { boutique, marque: sansMarque ? "" : boutique };
}

// Le nombre de demandes par adresse, compté dans la mémoire de l'instance : une approximation, chaque
// instance de Cloudflare tenant son propre compte (un compteur partagé demanderait un stockage)
const demandes = new Map();
function tropDeDemandes(ip) {
  const maintenant = Date.now();
  const recentes = (demandes.get(ip) || []).filter((t) => maintenant - t < 60000);
  recentes.push(maintenant);
  demandes.set(ip, recentes);
  if (demandes.size > 5000) demandes.clear();
  return recentes.length > DEMANDES_PAR_MINUTE;
}

// Les adresses interdites : une fonction qui lit l'adresse qu'on lui donne ne doit viser ni le réseau
// interne ni une adresse écrite en chiffres (contrat, « Sécurité »)
function adresseAutorisee(texte) {
  let url;
  try { url = new URL(texte); } catch (e) { return null; }
  if (url.protocol !== "https:" && url.protocol !== "http:") return null;
  if (url.username || url.password) return null;
  // Un nom peut finir par un point (« localhost. ») : il désigne la même machine
  const hote = url.hostname.toLowerCase().replace(/\.+$/, "");
  if (!hote || hote === "localhost" || hote.endsWith(".localhost") || hote.endsWith(".local") || hote.endsWith(".internal") || hote.endsWith(".lan") || hote.endsWith(".home.arpa")) return null;
  if (/^[\d.]+$/.test(hote) || hote.includes(":") || hote.startsWith("[")) return null;
  if (!hote.includes(".")) return null;
  if (url.port && url.port !== "80" && url.port !== "443") return null;
  return url;
}

// Lit au plus 2 Mo de la page, et s'arrête là
// Les vieilles boutiques n'écrivent pas toutes en UTF-8 : l'encodage est dans la réponse ou en tête de page
function texteDe(octets, type) {
  const utf8 = new TextDecoder("utf-8").decode(octets);
  const nom = ((type || "").match(/charset=["']?([\w-]+)/i) || utf8.slice(0, 2048).match(/<meta[^>]+charset=["']?([\w-]+)/i) || [])[1];
  if (!nom || /^utf-?8$/i.test(nom)) return utf8;
  try { return new TextDecoder(nom).decode(octets); } catch (e) { return utf8; }
}

async function lireCorps(r) {
  const lecteur = r.body.getReader();
  const morceaux = [];
  let taille = 0;
  while (taille < TAILLE_MAX) {
    const { done, value } = await lecteur.read();
    if (done) break;
    morceaux.push(value);
    taille += value.byteLength;
  }
  try { await lecteur.cancel(); } catch (e) { /* déjà fermé */ }
  const tout = new Uint8Array(Math.min(taille, TAILLE_MAX));
  let position = 0;
  for (const m of morceaux) {
    const reste = tout.length - position;
    if (reste <= 0) break;
    tout.set(m.subarray(0, reste), position);
    position += Math.min(m.byteLength, reste);
  }
  return texteDe(tout, r.headers.get("content-type"));
}

// Va chercher une page en suivant elle-même les redirections, cinq au plus, chacune revérifiée. Rend
// l'adresse d'arrivée, ou null quand une redirection mène où il ne faut pas. Une boutique qui a demandé à ne
// plus être lue n'est pas appelée, même au bout d'un lien raccourci : la réponse n'a alors pas de « r »
async function chercher(depart, signal) {
  let cible = depart;
  for (let saut = 0; ; saut++) {
    if (globalThis.TinyMoteur.boutiqueRetiree(cible.toString())) return { cible };
    const r = await fetch(cible.toString(), {
      redirect: "manual",
      signal,
      // Les boutiques Shopify choisissent la devise d'après le pays du serveur : on demande l'euro et la France
      headers: { "user-agent": UA, accept: "text/html,application/xhtml+xml", "accept-language": "fr-FR,fr;q=0.9,en;q=0.5", cookie: "cart_currency=EUR; localization=FR" }
    });
    if (r.status < 300 || r.status >= 400) return { r, cible };
    const suite = r.headers.get("location");
    if (!suite || saut >= REDIRECTIONS_MAX) return null;
    cible = adresseAutorisee(new URL(suite, cible).toString());
    if (!cible) return null;
  }
}

export async function onRequestGet({ request }) {
  const ip = request.headers.get("cf-connecting-ip") || "inconnue";
  if (tropDeDemandes(ip)) return erreur(429, "trop-de-demandes");

  const lien = new URL(request.url).searchParams.get("lien") || "";
  if (!lien || lien.length > 2048) return erreur(400, "lien-invalide");
  let cible = adresseAutorisee(lien.trim());
  if (!cible) return erreur(400, "lien-invalide");
  const moteur = globalThis.TinyMoteur;
  const recu = cible.toString();
  if (moteur.nomDuReseau(recu)) return erreur(422, "publication", recu);

  const controle = new AbortController();
  const minuterie = setTimeout(() => controle.abort(), DELAI_MS);
  let code = 0;
  const echec = (numero, nom) => { code = numero; return erreur(numero, nom, recu, cible && cible.toString()); };
  try {
    const page = await chercher(cible, controle.signal);
    if (!page) return echec(502, "site-refuse");
    const r = page.r;
    cible = page.cible;
    if (!r) return echec(422, "boutique-retiree");
    code = r.status;
    if (moteur.nomDuReseau(cible.toString())) return echec(422, "publication");
    // La boutique est là, l'article non
    if (r.status === 404 || r.status === 410) return echec(422, "article-disparu");
    // « Trop de demandes » avec un délai à attendre passe tout seul ; sans délai, c'est un écran anti-robot
    if (r.status === 429 && r.headers.get("retry-after")) return echec(503, "site-occupe");
    if (r.status >= 400) return echec(502, "site-refuse");
    // Un refus déguisé en redirection : Joybuy envoie le serveur vers « /error403 » (23 décembre 2026)
    if (REFUS.test(cible.pathname) && !REFUS.test(new URL(recu).pathname)) return echec(502, "site-refuse");
    if (moteur.articleDisparu(recu, cible.toString())) return echec(422, "article-disparu");
    const type = r.headers.get("content-type") || "";
    if (!/text\/html|application\/xhtml/i.test(type)) return echec(422, "rien-trouve");
    const html = await lireCorps(r);
    let fiche = moteur.lireProduit(html, recu, cible.toString());
    // Une boutique Shopify qui répond quand même en dollars : une seconde lecture, en demandant l'euro
    // dans l'adresse (relevé du 19 novembre 2026 : Aest Studios, Caintè, Justine Clenquet)
    if (fiche && fiche.prix && !/€$/.test(fiche.prix) && /\/cdn\/shop\/|cdn\.shopify\.com/.test(html)) {
      try {
        const enEuros = new URL(cible.toString());
        enEuros.searchParams.set("currency", "EUR");
        enEuros.searchParams.set("country", "FR");
        const seconde = await chercher(enEuros, controle.signal);
        if (seconde && seconde.r && seconde.r.ok) {
          const lue = moteur.lireProduit(await lireCorps(seconde.r), recu, seconde.cible.toString());
          if (lue && /€$/.test(lue.prix)) { lue.lienCanonique = fiche.lienCanonique; fiche = lue; }
        }
      } catch (e) {
        if (e && e.name === "AbortError") throw e;
      }
    }
    if (!fiche) {
      // Une page minuscule sans produit est presque toujours un écran anti-robot
      return html.length < 6000 ? echec(502, "site-refuse") : echec(422, "rien-trouve");
    }
    return reponse(fiche);
  } catch (e) {
    if (e && e.name === "AbortError") return echec(504, "delai-depasse");
    return echec(502, "site-refuse");
  } finally {
    clearTimeout(minuterie);
    // Le nom du site et le code de réponse, jamais l'adresse complète ni celle du visiteur
    console.log(JSON.stringify({ site: cible ? cible.hostname : "", code }));
  }
}

export async function onRequest({ request }) {
  if (request.method === "GET" || request.method === "HEAD") return erreur(400, "lien-invalide");
  return reponse({ erreur: "methode-non-permise" }, 405);
}
