// La page des proches (L2-04 et L2-05), choix de Pauline : « La vitrine ». /l/{lien} montre une liste, /l/annuler/{code}
// annule une réservation. Les données viennent du serveur de Tiny Studio par une liaison entre les deux (SERVEUR) :
// son adresse ne se voit jamais. Les règles sont dans serveur/PARTAGE.md
const CHEMIN = /^\/l\/(annuler\/)?([A-Za-z0-9_-]{22})(\/donnees|\/envies\/[0-9a-f-]{36}(?:\/photo)?)?$/;
const ENTETES = {
  "cache-control": "no-store", "x-robots-tag": "noindex, nofollow", "referrer-policy": "no-referrer", "x-content-type-options": "nosniff",
  "content-security-policy": "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
};
const html = (t) => String(t).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

function page(donnees, { code = 200, titre = "Une liste d’envies", origine }) {
  // Le mot de la liste, sinon l'accroche : le même texte dans l'aperçu du lien et sur la page
  const resume = donnees.message?.replace(/\s+/g, " ").trim() || "Choisis sa prochaine surprise.";
  return new Response(`<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>${html(titre)}</title>
<meta name="robots" content="noindex, nofollow">
<meta name="description" content="${html(resume)}">
<meta property="og:title" content="${html(titre)}">
<meta property="og:description" content="${html(resume)}">
<meta property="og:image" content="${html(origine)}/liste/studio-jour.jpg">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#FAF3E8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#262120" media="(prefers-color-scheme: dark)">
<link rel="icon" type="image/png" sizes="32x32" href="/partage/favicon-32.png">
<link rel="icon" type="image/svg+xml" sizes="any" href="/partage/favicon.svg">
<link rel="apple-touch-icon" href="/partage/apple-touch-icon.png">
<link rel="stylesheet" href="/liste/liste.css">
</head>
<body>
<main id="page"></main>
<footer><a href="/confidentialite#proches">Confidentialité</a><a href="/aide#annuler">Aide</a></footer>
<noscript>Active JavaScript pour voir cette liste.</noscript>
<script type="application/json" id="donnees">${JSON.stringify(donnees).replace(/</g, "\\u003c")}</script>
<script type="module" src="/liste/liste.js"></script>
</body>
</html>`, { status: code, headers: { ...ENTETES, "content-type": "text/html; charset=utf-8" } });
}

const refus = (code, erreur) => Response.json({ erreur }, { status: code, headers: ENTETES });

export async function onRequest({ request, env }) {
  const { pathname, origin: origine } = new URL(request.url), { method } = request;
  const [, annuler, code, suite] = pathname.replace(/\/$/, "").match(CHEMIN) || [], lit = method === "GET" || method === "HEAD";
  const fermee = () => page({ page: "fermee" }, { code: 404, origine });
  if (!code || (annuler && suite)) return lit ? fermee() : refus(404, "liste-fermee");
  // Réserver et annuler ne partent que de notre page, jamais d'un autre site
  if (!lit && request.headers.get("sec-fetch-site") !== "same-origin" && request.headers.get("origin") !== origine) return refus(403, "autre-site");

  const demander = (chemin) => env.SERVEUR.fetch(new Request(`https://serveur${chemin}`, { method: lit ? "GET" : method, headers: { cookie: request.headers.get("cookie") || "" } }));
  const dePage = lit && !suite;
  try {
    const reponse = await demander(annuler ? `/annulation/${code}` : `/liste/${code}${suite === "/donnees" ? "" : suite || ""}`);
    if (!dePage) {
      if (reponse.status >= 500) return refus(503, "panne");
      const r = new Response(reponse.body, reponse);
      for (const [nom, valeur] of Object.entries(ENTETES)) if (nom !== "cache-control") r.headers.set(nom, valeur);
      return r;
    }
    if (reponse.status === 404) return annuler ? page({ page: "annulation", valable: false }, { code: 404, titre: "Annuler ma réservation", origine }) : fermee();
    if (!reponse.ok) throw new Error(`le serveur répond ${reponse.status}`);
    if (annuler) return page({ page: "annulation", valable: true, envie: (await reponse.json()).titre }, { titre: "Annuler ma réservation", origine });
    const liste = await reponse.json();
    return page({ page: "liste", ...liste }, { titre: liste.titre, origine });
  } catch (e) {
    console.error("page des proches", e && e.message);
    return dePage ? page({ page: "panne" }, { code: 503, origine }) : refus(503, "panne");
  }
}
