import re
# -*- coding: utf-8 -*-
"""Génère le site statique MH Event V2 (pages HTML à la racine du dépôt).
Lancer depuis la racine :  python3 _build/build.py"""
import os, re, json, html as H
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
IMG = "assets/img"
_dims = {}

def dims(name):
    if name not in _dims:
        p = f"{IMG}/{name}.webp"
        if not os.path.exists(p):
            raise SystemExit(f"Image manquante : {name}")
        _dims[name] = Image.open(p).size
    return _dims[name]

def sharp(sizes, w, h):
    """Une photo paysage recadrée dans un cadre vertical est affichée plus large que son cadre :
    on annonce sa vraie largeur au navigateur, sinon il charge la petite version (photo floue)."""
    if w <= h:
        return sizes
    if sizes == "100vw":  # photo plein écran
        return f"(max-aspect-ratio:3/2) {round(w / h * 100)}vh, 100vw"
    k = min(w / h / 0.75, 2)
    return re.sub(r"(\d+)vw", lambda m: f"{round(int(m.group(1)) * k)}vw", sizes)

def img(name, alt, sizes="100vw", eager=False, cls=""):
    w, h = dims(name)
    mw, mh = Image.open(f"{IMG}/{name}-m.webp").size
    load = 'fetchpriority="high" loading="eager"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    sizes = sharp(sizes, w, h)
    return (f'<img{c} src="{IMG}/{name}-m.webp" srcset="{IMG}/{name}-m.webp {mw}w, {IMG}/{name}.webp {w}w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{H.escape(alt)}" {load} decoding="async">')

def ph(name, alt, shape="p", sizes="(min-width:960px) 45vw, 100vw", eager=False, pos=None):
    st = f' style="--pos:{pos}"' if pos else ""
    i = img(name, alt, sizes, eager)
    if pos:
        i = i.replace("<img ", f'<img style="object-position:{pos}" ', 1)
    return f'<div class="ph {shape}">{i}</div>'

def duo(front, alt_f, back, alt_b, rev=False, cls=""):
    """Photo principale + seconde photo décalée derrière (en bas à gauche), illustrations Lottie du Sud en arrière-plan."""
    deco = ('<div class="sud sud-ol" data-lottie="olivier" aria-hidden="true"></div>'
            '<div class="sud sud-lav" data-lottie="lavande" aria-hidden="true"></div>')
    return (f'<div class="duo{" rev" if rev else ""}{" " + cls if cls else ""}">{deco}<div class="b">{img(back, alt_b, "(min-width:960px) 40vw, 85vw")}</div>'
            f'<div class="f">{img(front, alt_f, "(min-width:960px) 40vw, 85vw")}</div></div>')

def trio(items):
    """Trois photos : une paysage en haut, deux portraits dessous, avec les illustrations du Sud."""
    deco = ('<div class="sud sud-ol" data-lottie="olivier" aria-hidden="true"></div>'
            '<div class="sud sud-lav" data-lottie="lavande" aria-hidden="true"></div>')
    szs = ["(min-width:960px) 45vw, 100vw"] + ["(min-width:960px) 23vw, 50vw"] * 2
    return '<div class="duo trio">' + deco + "".join(f'<div class="t">{img(n, a, s)}</div>' for (n, a), s in zip(items, szs)) + "</div>"

def esc(s):
    return H.escape(s, quote=True)

SITE = "https://tpepin74-cpu.github.io/mh-event/"
AVIS = 46  # nombre d'avis Google (5,0), relevé le 23 décembre 2026
PHONE = "06 14 46 61 83"
TEL = "tel:+33614466183"
MAIL = "contact@mh-event.fr"

ICONS = {
 "hotels": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 17h16M5.5 17a6.5 6.5 0 0 1 13 0M12 10.5V8.8M10.4 8.6h3.2M3 20h18"/></svg>',
 "entreprises": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="7.5" width="17" height="12"/><path d="M9 7.5V5h6v2.5M3.5 12.5h17"/></svg>',
 "particuliers": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9.2" cy="13.6" r="5.4"/><circle cx="14.8" cy="13.6" r="5.4"/><path d="M8 5.6l1.2-1.6 1.2 1.6"/></svg>',
 "realisations": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5l7 8.5-7 8.5-7-8.5z"/><path d="M12 8.2l3.9 3.8-3.9 3.8-3.9-3.8z"/></svg>',
}
SOC = {
 "instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1" fill="currentColor" stroke="none"/></svg>',
 "linkedin": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.5h4v11H3zM9.5 9.5h3.8v1.6h.06c.53-1 1.83-2 3.77-2 4.03 0 4.77 2.65 4.77 6.1v5.3h-4v-4.7c0-1.12-.02-2.56-1.56-2.56-1.56 0-1.8 1.22-1.8 2.48v4.78h-4z"/></svg>',
 "facebook": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-7.5H16l.4-3h-2.9V8.6c0-.87.25-1.46 1.5-1.46h1.6V4.46A21 21 0 0 0 14.27 4.3c-2.3 0-3.87 1.4-3.87 3.98v2.22H7.8v3h2.6V21z"/></svg>',
}
CLOSE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg>'
DOWN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2" aria-hidden="true"><path d="M12 4v15M6 13l6 6 6-6"/></svg>'

# ---------------------------------------------------------------- gabarit commun
DOMAIN = "https://mh-event.fr/"

# Anciennes adresses (fichiers .html) -> nouvelles adresses en dossiers
ROUTES = {
 "index.html": "", "entreprises.html": "entreprises/", "entreprises-team-building.html": "entreprises/team-building/",
 "entreprises-hotes-hotesses.html": "entreprises/hotes-hotesses/", "hotels.html": "hotels/", "hotels-team-building.html": "hotels/team-building/",
 "hotels-hotes-hotesses.html": "hotels/hotes-hotesses/", "particuliers.html": "particuliers/", "particuliers-mariages.html": "particuliers/mariage/",
 "particuliers-hotes-hotesses.html": "particuliers/hotes-hotesses/", "realisations.html": "realisations/", "agence-mathilde-heyral.html": "agence/",
 "blog.html": "blog/", "faq.html": "faq/", "contact.html": "contact/", "devis.html": "devis/", "mentions-legales.html": "mentions-legales/",
 "blog-soirees-dynamisation-hotel.html": "blog/soirees-dynamisation-hotel/", "blog-team-building-nimes.html": "blog/programme-groupe-nimes/",
 "blog-seminaire-pont-du-gard.html": "blog/seminaire-pont-du-gard/",
 "team-building.html": "entreprises/team-building/", "hotesses-angelines.html": "entreprises/hotes-hotesses/",
 "mariages-evenements-prives.html": "particuliers/mariage/", "journal.html": "blog/",
 "journal-soirees-dynamisation-hotel.html": "blog/soirees-dynamisation-hotel/", "journal-team-building-nimes.html": "blog/programme-groupe-nimes/",
 "journal-seminaire-pont-du-gard.html": "blog/seminaire-pont-du-gard/",
 "realisation-anniversaire-30-ans-mer.html": "realisations/anniversaire-30-ans-bateau-marseille/",
 "realisation-bal-masque-h9ritage.html": "realisations/bal-masque-h9ritage-valmousse/",
 "realisation-conference-afterwork-wiko.html": "realisations/conference-afterwork-wiko-aix/",
 "realisation-conference-michel-biet.html": "realisations/conference-michel-biet-avignon/",
 "realisation-dejeuner-odalys-aix.html": "realisations/dejeuner-corporate-odalys-aix/",
 "realisation-escale-mediterraneenne.html": "realisations/escale-mediterraneenne-golden-tulip/",
 "realisation-fin-annee-alcrys.html": "realisations/soiree-fin-annee-alcrys/",
 "realisation-gala-pasino-aix.html": "realisations/diner-gala-pasino-aix-en-provence/",
 "realisation-gepa-aix.html": "realisations/evenement-gepa-aix-en-provence/",
 "realisation-golden-night.html": "realisations/golden-night-golden-tulip-marseille/",
 "realisation-golden-plus.html": "realisations/golden-plus-concept/",
 "realisation-golden-tulip-festival.html": "realisations/golden-tulip-festival/",
 "realisation-inauguration-maison-elise-p.html": "realisations/inauguration-maison-elise-p-cabries/",
 "realisation-inauguration-pulse-entent.html": "realisations/inauguration-pulse-entent/",
 "realisation-li-rescountre-d-aqui-arles.html": "realisations/salon-li-rescountre-d-aqui-arles/",
 "realisation-mariage-domaine-aix.html": "realisations/mariage-domaine-aix-en-provence/",
 "realisation-mariage-gruissan.html": "realisations/mariage-gruissan/",
 "realisation-o-delice-ligue-football.html": "realisations/soiree-o-delice-ligue-football/",
 "realisation-odalys-euromed.html": "realisations/odalys-euromed-marseille/",
 "realisation-rencontres-nautisme-saint-tropez.html": "realisations/rencontres-economiques-nautisme-saint-tropez/",
 "realisation-salon-gastronomie-chateauneuf.html": "realisations/salon-gastronomie-chateauneuf/",
 "realisation-soiree-feria-sowell.html": "realisations/soiree-feria-sowell-nimes/",
 "realisation-soiree-reseau-entreprendre.html": "realisations/soiree-reseau-entreprendre-marseille/",
}

SVC = {  # services par type de client : (adresse, libellé court)
 "entreprises": [("entreprises/seminaire/", "Séminaires & conventions"), ("entreprises/soiree-entreprise/", "Soirées & galas"),
                 ("entreprises/christmas-party/", "Christmas party"), ("entreprises/inauguration/", "Inaugurations & lancements"),
                 ("entreprises/journee-bien-etre/", "Journées bien-être"), ("entreprises/conference-salon-afterwork/", "Conférences, salons & afterworks"),
                 ("entreprises/team-building/", "Team building"), ("entreprises/hotes-hotesses/", "Hôtes & hôtesses")],
 "hotels": [("hotels/animation-dynamisation/", "Animation & dynamisation"), ("hotels/soirees-seminaires/", "Soirées séminaires"),
            ("hotels/dejeuner-corpo/", "Déjeuner Corpo"), ("hotels/seminaires-decouverte/", "Séminaires découverte"),
            ("hotels/team-building/", "Team building"), ("hotels/hotes-hotesses/", "Hôtes & hôtesses")],
 "particuliers": [("particuliers/mariage/", "Wedding planner"), ("particuliers/coordination-jour-j/", "Coordination du jour J"),
                  ("particuliers/anniversaire-fete-privee/", "Anniversaires & fêtes"), ("particuliers/hotes-hotesses/", "Hôtes & hôtesses")],
}
TB_CITIES = [("entreprises/team-building/nimes/", "Team building à Nîmes"), ("entreprises/team-building/aix-en-provence/", "Team building à Aix-en-Provence"),
             ("entreprises/team-building/pont-du-gard/", "Team building au Pont du Gard"), ("entreprises/team-building/camargue/", "Team building en Camargue")]

VILLES = [("agence-evenementielle-nimes/", "Nîmes"), ("agence-evenementielle-aix-en-provence/", "Aix-en-Provence"), ("agence-evenementielle-marseille/", "Marseille"),
          ("agence-evenementielle-saint-tropez/", "Saint-Tropez"), ("agence-evenementielle-montpellier/", "Montpellier"), ("agence-evenementielle-avignon/", "Avignon"), ("agence-evenementielle-arles/", "Arles")]

NAV = [
 ("", "Accueil", []),
 ("entreprises/", "Entreprises", SVC["entreprises"]),
 ("hotels/", "Hôtels", SVC["hotels"]),
 ("particuliers/", "Particuliers", SVC["particuliers"]),
 ("realisations/", "Réalisations", []),
 ("agence/", "L'agence", []),
 ("blog/", "Blog", []),
 ("contact/", "Contact", []),
]
TABS = [("hotels", "hotels/", "Hôtels"), ("entreprises", "entreprises/", "Entreprise"),
        ("particuliers", "particuliers/", "Particulier"), ("realisations", "realisations/", "Réalisations")]

import hashlib
def _v(path):
    return hashlib.md5(open(path, "rb").read()).hexdigest()[:8]

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "</script>"

AGENCY = {
 "@context": "https://schema.org", "@type": "ProfessionalService", "@id": DOMAIN + "#agence", "name": "MH Event",
 "description": "Agence événementielle haut de gamme : séminaires, team building, soirées d'entreprise, animation d'hôtels, hôtes et hôtesses, mariages.",
 "url": DOMAIN, "telephone": "+33614466183", "email": "contact@mh-event.fr", "image": DOMAIN + "assets/img/og.jpg", "logo": DOMAIN + "assets/img/logo-bordeaux.webp",
 "founder": {"@type": "Person", "name": "Mathilde Heyral"}, "foundingDate": "2023-11-28",
 "openingHoursSpecification": {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "18:00"},
 "address": {"@type": "PostalAddress", "streetAddress": "7 rue Tédenat", "postalCode": "30900", "addressLocality": "Nîmes", "addressRegion": "Occitanie", "addressCountry": "FR"},
 "areaServed": ["Nîmes", "Aix-en-Provence", "Marseille", "Saint-Tropez", "Montpellier", "Avignon", "Arles", "Gard", "Provence-Alpes-Côte d'Azur"],
 "sameAs": ["https://www.instagram.com/mathilde_heyral_event/", "https://www.linkedin.com/company/mh-event-mathildeheyral/", "https://www.facebook.com/mh.event.contact", "https://nimes-tourisme.com/sejourner/commerces/commerce/mh-event/", "https://share.google/i5QVzxkjr3eyGyZ6x"],
}

def head(title, desc, canon, extra="", og="assets/img/og.jpg"):
    return f'''<!DOCTYPE html>
<html lang="fr" data-root="@">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex, nofollow">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{DOMAIN}{canon}">
<meta name="theme-color" content="#F6F1E8">
<meta property="og:type" content="website"><meta property="og:locale" content="fr_FR"><meta property="og:site_name" content="MH Event"><meta property="og:url" content="{DOMAIN}{canon}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{DOMAIN}{og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/img/favicon-48.png" type="image/png"><link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="manifest" href="manifest.webmanifest">
<link rel="preload" href="assets/fonts/ibarra-real-nova-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/img/logo-bordeaux.webp" as="image">
<link rel="stylesheet" href="assets/css/mh.css?v={_v("assets/css/mh.css")}">
<script>window.__mhT0=Date.now();(function(h){{h.classList.add("js");try{{if(!sessionStorage.getItem("mh-v")){{h.classList.add("ld-first");sessionStorage.setItem("mh-v","1")}}}}catch(e){{h.classList.add("ld-first")}}}})(document.documentElement)</script>
{extra}</head>'''

def header(light=False):
    return f'''<div class="loader" aria-hidden="true"><img src="assets/img/logo-bordeaux.webp" width="1000" height="626" alt=""></div>
<a class="skip" href="#main">Aller au contenu</a>
<header class="hdr{" light" if light else ""}">
 <div class="hdr-in">
  <button class="menu-btn" type="button" data-menu aria-controls="menu" aria-label="Ouvrir le menu"><i></i><b>Menu</b></button>
  <a class="logo" href="index.html" aria-label="MH Event, accueil"><img class="lw" src="assets/img/logo-pierre.webp" width="1000" height="626" alt="MH Event"><img class="lb" src="assets/img/logo-bordeaux.webp" width="1000" height="626" alt=""></a>
  <div class="hdr-r"><a href="contact/">Contact</a><a class="btn" href="devis/">Devis</a></div>
 </div>
</header>'''

def menu(cur):
    items = []
    for href, label, subs in NAV:
        ac = ' aria-current="page"' if href == cur or (href and cur.startswith(href)) else ""
        items.append(f'<li><a href="{href or "index.html"}"{ac}>{label}</a></li>')  # sans sous-menus
    return f'''<div class="menu" id="menu" role="dialog" aria-modal="true" aria-label="Menu" aria-hidden="true">
 <div class="m-media"><video muted loop playsinline preload="none" data-poster="assets/img/hero-poster.jpg" aria-hidden="true">{video_src("hero", mobile=False)}</video><img class="m-logo" src="assets/img/logo-pierre.webp" width="1000" height="626" alt=""></div>
 <div class="m-panel">
  <div class="m-top"><span class="label">MH Event · Nîmes, Aix, Marseille</span><button class="m-close" type="button" data-menu-close aria-label="Fermer le menu">{CLOSE}</button></div>
  <ul class="m-nav">{"".join(items)}</ul>
  <div class="m-foot"><a class="btn" href="devis/">Demander un devis</a><a href="{TEL}">{PHONE}</a><a href="mailto:{MAIL}">{MAIL}</a></div>
 </div>
</div>'''

def tabbar(active):
    out = []
    for key, href, label in TABS:
        ac = ' aria-current="page"' if key == active else ""
        out.append(f'<a href="{href}"{ac}><span class="ic">{ICONS[key]}</span><span class="t">{label}</span></a>')
    return f'<nav class="tabbar" aria-label="Accès rapide">{"".join(out)}</nav>'

def footer():
    def col(title, hub, items):
        return (f'<div class="ftr-col"><p class="ftr-h"><a href="{hub}">{title}</a></p><ul>'
                + "".join(f'<li><a href="{h}">{l}</a></li>' for h, l in items) + "</ul></div>")
    cols = (col("Entreprises", "entreprises/", SVC["entreprises"])
            + col("Hôtels", "hotels/", SVC["hotels"])
            + col("Particuliers", "particuliers/", SVC["particuliers"])
            + col("Team building", "entreprises/team-building/", [(h, l.replace("Team building ", "").replace("à ", "").replace("au ", "").replace("en ", "")) for h, l in TB_CITIES])
            + col("Nos villes", "index.html#intervention", [(h, "Agence à " + l) for h, l in VILLES]))
    return f'''<footer class="ftr">
 <div class="wrap">
  <div class="ftr-grid">
   <div class="ftr-brand">
    <a class="ftr-logo" href="index.html" aria-label="MH Event, accueil"><img src="assets/img/logo-bordeaux.webp" width="1000" height="626" alt="MH Event" loading="lazy"></a>
    <address class="ftr-co"><a href="{TEL}">{PHONE}</a><a href="mailto:{MAIL}">{MAIL}</a><span>7 rue Tédenat, 30900 Nîmes</span></address>
    <div class="ftr-soc">
     <a href="https://www.instagram.com/mathilde_heyral_event/" target="_blank" rel="noopener" aria-label="Instagram MH Event">{SOC["instagram"]}</a>
     <a href="https://www.linkedin.com/company/mh-event-mathildeheyral/" target="_blank" rel="noopener" aria-label="LinkedIn MH Event">{SOC["linkedin"]}</a><a href="https://www.facebook.com/mh.event.contact" target="_blank" rel="noopener" aria-label="Facebook MH Event"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.6 21v-8.1h2.75l.45-3.25h-3.2V7.6c0-.95.28-1.6 1.63-1.6H17V3.1C16.68 3.06 15.6 3 14.35 3c-2.6 0-4.35 1.6-4.35 4.45v2.2H7.1v3.25H10V21z"/></svg></a>
    </div>
   </div>
   <nav class="ftr-svc" aria-label="Nos services">{cols}</nav>
  </div>
  <div class="ftr-bot">
   <span>© <span data-year>2026</span> MH Event · SAS HACHEVOT</span>
   <nav class="ftr-links" aria-label="Liens utiles"><a href="realisations/">Réalisations</a><a href="blog/">Blog</a><a href="faq/">FAQ</a><a href="mentions-legales/">Mentions légales</a></nav>
  </div>
 </div>
</footer>'''

CHAT = f'''<button class="chat-fab" type="button" data-chat aria-controls="chat">Concierge</button>
<div class="scrim" aria-hidden="true"></div>
<section class="chat" id="chat" role="dialog" aria-modal="false" aria-label="Concierge MH Event" aria-hidden="true">
 <div class="chat-head"><span class="av" aria-hidden="true"><img src="assets/img/sceau.webp" alt="" width="240" height="240"></span><div><b>Le concierge</b><span>répond à partir des contenus du site</span></div><button class="icon-btn" type="button" data-chat-close aria-label="Fermer le concierge">{CLOSE}</button></div>
 <div class="chat-log" aria-live="polite"></div>
 <div class="quick"></div>
 <form class="chat-form"><label class="sr" for="chat-in">Votre question</label><input class="input" id="chat-in" type="text" autocomplete="off" placeholder="Posez votre question…"><button class="btn" type="submit" aria-label="Envoyer"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button></form>
</section>'''

_ATTR = re.compile(r'(\s(?:href|src|poster|data-src|data-poster)=")([^"]*)(")')
_SRCSET = re.compile(r'(\ssrcset=")([^"]*)(")')

def _fix(url, prefix):
    if not url or url.startswith(("http:", "https:", "mailto:", "tel:", "#", "data:", "/", "javascript:")):
        return url
    path, sep, frag = url.partition("#")
    path, qs, q = path.partition("?")
    path = ROUTES.get(path, path)
    if path == "":
        path = "index.html" if prefix == "" else ""
    out = prefix + path
    if out == "":
        out = "./"
    return out + (qs + q if qs else "") + (sep + frag if sep else "")

def relink(html, prefix):
    html = _ATTR.sub(lambda m: m.group(1) + _fix(m.group(2), prefix) + m.group(3), html)
    html = _SRCSET.sub(lambda m: m.group(1) + ", ".join(_fix(x.strip().split(" ")[0], prefix) + " " + " ".join(x.strip().split(" ")[1:]) for x in m.group(2).split(",")) + m.group(3), html)
    return html.replace('data-root="@"', f'data-root="{prefix}"')

def crumbs_html(crumbs, tone):
    items = [("index.html", "Accueil")] + crumbs
    parts = []
    for i, (h, l) in enumerate(items):
        if i == len(items) - 1:
            parts.append(f'<span aria-current="page">{l}</span>')
        else:
            parts.append(f'<a href="{h}">{l}</a>')
    return f'<nav class="bc bc-{tone}" aria-label="Fil d’Ariane">' + '<span class="sep" aria-hidden="true"></span>'.join(parts) + "</nav>"

def crumbs_ld(crumbs):
    items = [(DOMAIN, "Accueil")] + [(DOMAIN + (h if h != "index.html" else ""), l) for h, l in crumbs]
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i, "name": re.sub("<[^>]+>", "", l), "item": u} for i, (u, l) in enumerate(items, 1)]}

def faq_ld(qs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": re.sub("<[^>]+>", "", q), "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in qs]}

PHONE_IC = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6.2 3.5h3l1.5 4-2 1.5a12 12 0 0 0 6.3 6.3l1.5-2 4 1.5v3a2 2 0 0 1-2.2 2A17 17 0 0 1 4.2 5.7a2 2 0 0 1 2-2.2z"/></svg>'

RDV_BAND = ('<section class="rdv-band"><div class="wrap rdv-in"><p class="rdv-t">Un événement à organiser ? <em>Parlons-en</em></p>'
            '<div class="rdv-a"><a class="btn" href="contact/?sujet=rdv">Prendre rendez-vous</a><a class="btn line" href="devis/">Demander un devis</a>'
            f'<a class="inv-tel rdv-call" href="{TEL}"><i>{PHONE_IC}</i><span>Appelez-nous<b>{PHONE}</b></span></a></div></div></section>')
RDV_FAB = '<a class="rdv-fab" href="contact/?sujet=rdv"><span aria-hidden="true"></span>Prendre rendez-vous</a>'

def page(path, title, desc, body, crumbs=None, tab=None, light=False, bodycls="", extra_head="", after="", jsonld=None, tone="dark", og="assets/img/og.jpg"):
    """path : adresse en dossier ('' = accueil, 'entreprises/seminaire/')."""
    fname = path if path.endswith(".html") else (path + "index.html" if path else "index.html")
    depth = path.count("/")
    prefix = "../" * depth
    if fname == "404.html":
        prefix = "/mh-event/"
    lds = list(jsonld or [])
    bc = ""
    if crumbs:
        lds.append(crumbs_ld(crumbs))
        bc = crumbs_html(crumbs, tone)
    head_extra = extra_head + "".join(ld(o) for o in lds)
    cls = f' class="{bodycls}"' if bodycls else ""
    cur = path
    t0 = tab
    skip_rdv = path in ("contact/", "devis/", "mentions-legales/") or fname == "404.html"
    if not skip_rdv and path != "" and 'id="suite"' in body:
        i = body.index('id="suite"'); j = body.find("</section>", i)
        if j > 0:
            j += len("</section>")
            band = RDV_BAND
            if path == "entreprises/":  # page Entreprise : pas de bouton « Demander un devis » dans ce bandeau
                band = re.sub(r'<a class="btn line"[^>]*>Demander un devis</a>', "", band)
            body = body[:j] + band + body[j:]
    fab = "" if skip_rdv else RDV_FAB
    out = (head(title, desc, path, head_extra, og) + f"\n<body{cls}>\n" + header(light) + "\n" + after +
           f'<main id="main">\n{bc}{body}\n</main>\n' + footer() + "\n" + fab + menu(cur) + "\n" + CHAT +
           f'\n<script src="assets/js/mh.js?v={_v("assets/js/mh.js")}" defer></script>\n<script src="assets/js/chat.js?v={_v("assets/js/chat.js")}" defer></script>\n</body>\n</html>\n')
    out = out.replace('assets/img/hero-poster.jpg"', f'assets/img/hero-poster.jpg?v={_v("assets/img/hero-poster.jpg")}"')
    out = relink(out, prefix)
    out = re.sub(r">[^<>]+<", lambda m: re.sub(r" (?=[:;?!»€])", "\u00a0", m.group(0)).replace("« ", "«\u00a0"), out)  # espaces insécables
    if os.path.dirname(fname):
        os.makedirs(os.path.dirname(fname), exist_ok=True)
    open(fname, "w", encoding="utf-8").write(out)
    PAGES.append(path)

PAGES = []

# ---------------------------------------------------------------- blocs
def hero_photo(name, alt, label, title, lead="", crumbs=None, pos=None, short=True, actions="", seo="", hub=""):
    cr = ""
    i = img(name, alt, "100vw", eager=True)
    if pos:
        i = i.replace("<img ", f'<img style="object-position:{pos}" ', 1)
    ld = f'<p class="lead">{lead}</p>' if lead else ""
    # H1 : l'expression recherchée dans la petite ligne (seo) ou sous le grand titre (hub) ; le grand titre garde son dessin
    if seo:
        tete = f'<h1 class="label">{seo}</h1><p class="t-xl">{title}</p>'
    elif hub:
        tete = f'<h1 class="h1-hub"><span class="t-xl">{title}</span><span class="sr"> : </span><span class="hsub">{hub}</span></h1>'
    else:
        tete = (f'<p class="label">{label}</p>' if label else "") + f'<h1 class="t-xl">{title}</h1>'
    return f'''<section class="hero{" short" if short else ""}">
 <div class="hero-media">{i}</div>
 <div class="hero-body">{cr}{tete}{ld}{actions}</div>
 <a class="hero-down" href="#suite" aria-label="Découvrir la suite">{DOWN}</a>
</section>'''

def head_block(label, title, lead="", center=False, h="t-h2", tag="h2"):
    ld = f'<p class="lead fade">{lead}</p>' if lead else ""
    return f'<div class="stack{" center" if center else ""}"><p class="label fade">{label}</p><{tag} class="{h} fade">{title}</{tag}><div class="rule fade" aria-hidden="true"><i></i></div>{ld}</div>'

def rows(items, nums=True):
    out = []
    for i, it in enumerate(items, 1):
        t, p = it[0], it[1]
        pr = f'<span class="pr">{it[2]}</span>' if len(it) > 2 and it[2] else '<span></span>'
        n = f'<span class="n">{i:02d}</span>' if nums else ""
        out.append(f'<li class="fade">{n}<h3>{t}</h3><p>{p}</p>{pr}</li>')
    return f'<ol class="rows{"" if nums else " nonum"}">' + "".join(out) + "</ol>"

def doors(items, stag=True):
    out = []
    for i, (href, name, alt, title, p) in enumerate(items, 1):
        out.append(f'<a class="door" href="{href}">{ph(name, alt, "p", "(min-width:860px) 40vw, 100vw")}<div class="cap"><span class="n">{i:02d}</span><h3 class="t-h3">{title}</h3><p>{p}</p></div></a>')
    return f'<div class="doors{" stag" if stag else ""}" style="--n:{len(items)}">' + "".join(out) + "</div>"

def gallery(items):
    return '<div class="gal">' + "".join(ph(x[0], x[1], "", "(min-width:760px) 50vw, 100vw", pos=x[2] if len(x) > 2 else None) for x in items) + "</div>"

def bleed(name, alt, label="", title="", link=None, pos=None):
    i = img(name, alt, "100vw")
    if pos:
        i = i.replace("<img ", f'<img style="object-position:{pos}" ', 1)
    cap = ""
    if title:
        lk = f'<a class="link" href="{link[0]}">{link[1]}</a>' if link else ""
        cap = f'<div class="cap on-dark"><p class="label">{label}</p><h2 class="t-h2">{title}</h2>{lk}</div>'
    return f'<section class="bleed{" shade" if title else ""}">{i}{cap}</section>'


def cta(title="Et si on organisait <em>votre futur événement&nbsp;?</em>", lead="Confiez-nous vos envies&nbsp;: Mathilde leur donne vie, dans un événement qui vous ressemble.", dark=False, devis="devis.html", film=False):
    """Invitation finale : Mathilde en image (film=True : courte vidéo), titre, bouton et téléphone."""
    if film:
        media = f'<video class="lazy-v" muted loop playsinline preload="none" poster="{IMG}/mathilde-terrain-poster.webp" aria-label="Mathilde Heyral auprès d\'une mariée et de sa témoin">{video_src("mathilde-terrain")}</video>'
    else:
        media = img("mathilde-mathilde-heyral-protrait-pro-evenement", "Mathilde Heyral, fondatrice de MH Event", "(min-width:960px) 34vw, 90vw")
    return f'''<section class="sec inv{" bg-blanc" if dark else ""}"><div class="wrap inv-in">
 <div class="duo solo"><div class="sud sud-ol" data-lottie="olivier" aria-hidden="true"></div><div class="sud sud-lav" data-lottie="lavande" aria-hidden="true"></div><div class="f">{media}</div></div>
 <div class="inv-t"><h2 class="t-h2 fade">{title}</h2><div class="rule fade" aria-hidden="true"><i></i></div><p class="lead fade">{lead}</p>
 <div class="inv-a fade"><a class="btn" href="contact/">Nous contacter</a><a class="inv-tel" href="{TEL}"><i>{PHONE_IC}</i><span>Appelez Mathilde<b>{PHONE}</b></span></a></div>
 <p class="inv-m fade"><a href="mailto:{MAIL}">{MAIL}</a><span>7 rue Tédenat, Nîmes</span></p></div>
</div></section>'''

def faq(qs):
    return '<div class="faq">' + "".join(f'<details><summary>{q}</summary><div class="ans"><p>{a}</p></div></details>' for q, a in qs) + "</div>"

def logos(names):
    lab = {"golden-tulip": "Golden Tulip", "pasino-grand": "Pasino Grand Aix-en-Provence", "odalys-city": "Odalys City", "odalys-euromed": "Odalys Euromed",
           "nimes-tourisme": "Nîmes Tourisme", "golfe-saint-tropez": "Golfe de Saint-Tropez", "reseau-entreprendre": "Réseau Entreprendre Provence",
           "cci-pays-arles": "CCI Pays d'Arles", "hotels-de-nimes": "Les Hôtels de Nîmes", "entent": "ENTENT", "gepa": "GEPA", "sowell": "SoWell",
           "alcrys": "Alcrys", "michel-biet": "Michel Biet", "festival-gastronomie": "Festival de la gastronomie", "cds-groupe": "CDS Groupe",
           "domaine-robert": "Domaine Robert", "exyte": "Exyte", "wiko": "Wiko", "ligue-mediterranee-football": "Ligue Méditerranée de Football", "stars-metiers": "Stars & Métiers"}
    out = []
    for n in names:
        w, h = Image.open(f"{IMG}/clients/{n}.webp").size
        out.append(f'<li><img src="{IMG}/clients/{n}.webp" width="{w}" height="{h}" alt="{esc(lab[n])}" loading="lazy" decoding="async"></li>')
    return '<ul class="logos fade">' + "".join(out) + "</ul>"

def hero_actions(devis):
    return f'<div class="actions hero-act"><a class="btn" href="{devis}">Demander un devis</a><a class="btn line" href="{TEL}">Appeler Mathilde</a></div>'

def cards(items, label=None):
    """items : (adresse, image, alt, titre, phrase)"""
    out = []
    for href, name, alt, title, p in items:
        out.append(f'<a class="card fade" href="{href}">{ph(name, alt, "s", "(min-width:960px) 30vw, (min-width:600px) 45vw, 100vw")}'
                   f'<h3 class="t-h3">{title}</h3><p>{p}</p><span class="more">Découvrir</span></a>')
    return '<div class="cards">' + "".join(out) + "</div>"

def video_src(name, lazy=True, mobile=True):
    """Sources d'une vidéo : WebM (AV1) puis MP4 (H.264), en trois tailles : ordinateur, tablette, mobile."""
    sizes = [("ordinateur", "(min-width:1200px)"), ("tablette", "(min-width:761px)"), ("mobile", "")]
    if not mobile:
        sizes = [sizes[0], ("tablette", "")]
    out = ""
    for size, mq in sizes:
        for ext, typ in (("webm", "video/webm; codecs=av01.0.08M.08"), ("mp4", "video/mp4")):
            out += f'<source {"data-src" if lazy else "src"}="assets/video/{name}-{size}.{ext}" type="{typ}"' + (f' media="{mq}"' if mq else "") + ">"
    return out

def cta_band(text, devis, btn="Parlons de votre projet"):
    return (f'<section class="cta-band"><div class="wrap"><p class="fade">{text}</p>'
            f'<div class="actions fade"><a class="btn" href="{devis}">{btn}</a><a class="inv-tel rdv-call" href="{TEL}"><i>{PHONE_IC}</i><span>Appelez Mathilde<b>{PHONE}</b></span></a></div></div></section>')

def links_row(items, label="À découvrir aussi"):
    return (f'<nav class="related fade" aria-label="{label}"><p class="label">{label}</p><ul>' +
            "".join(f'<li><a href="{h}">{l}</a></li>' for h, l in items) + "</ul></nav>")
