# -*- coding: utf-8 -*-
"""Pages d'atterrissage « Agence événementielle à … » : une par ville.
Règles : aucun texte repris d'une ville à l'autre ni d'une page de service ; seules des références réelles sont citées ;
chaque ville a son angle, ses prix, ses questions et son ordre de sections."""
from build import *
from events import EVENTS, vignette
from villes_plus import PLUS

EV = {e["slug"]: e for e in EVENTS}
VILLES = [("nimes", "Nîmes"), ("aix-en-provence", "Aix-en-Provence"), ("marseille", "Marseille"), ("saint-tropez", "Saint-Tropez"),
          ("montpellier", "Montpellier"), ("avignon", "Avignon"), ("arles", "Arles")]

GAVIS = "https://share.google/i5QVzxkjr3eyGyZ6x"

def url(slug):
    return f"agence-evenementielle-{slug}/"

def og_image(slug, photo, cy=.5):
    """Image de partage 1200 x 630 propre à la page."""
    os.makedirs(f"{IMG}/og", exist_ok=True)
    out = f"{IMG}/og/{slug}.jpg"
    if not os.path.exists(out):
        im = Image.open(f"{IMG}/{photo}.webp").convert("RGB")
        w, h = im.size
        nh = min(h, round(w * 630 / 1200)); nw = round(nh * 1200 / 630)
        x = (w - nw) // 2; y = round((h - nh) * cy)
        im.crop((x, y, x + nw, y + nh)).resize((1200, 630), Image.LANCZOS).save(out, quality=84)
    return out

def hero_ville(slug, photo, alt, pos):
    """Photo d'ouverture recadrée : verticale et légère sur mobile, paysage sur ordinateur."""
    os.makedirs(f"{IMG}/villes", exist_ok=True)
    px, py = [float(v.strip("%")) / 100 for v in pos.split()]
    src = Image.open(f"{IMG}/{photo}.webp").convert("RGB"); w, h = src.size; f = {}
    for k, (tw, th, q) in {"mobile": (640, 1130, 42), "ordinateur": (1920, 1100, 64)}.items():
        out = f"{IMG}/villes/{slug}-{k}.webp"
        r = min(w / tw, h / th); cw, ch = round(tw * r), round(th * r)
        if not os.path.exists(out):
            x, y = round((w - cw) * px), round((h - ch) * py); z = min(1, r)
            src.crop((x, y, x + cw, y + ch)).resize((round(tw * z), round(th * z)), Image.LANCZOS).save(out, quality=q, method=6)
        f[k] = (out, *Image.open(out).size)
    m, d = f["mobile"], f["ordinateur"]
    return (f'<picture><source media="(max-width:760px)" srcset="{m[0]}" width="{m[1]}" height="{m[2]}">'
            f'<img src="{d[0]}" width="{d[1]}" height="{d[2]}" alt="{esc(alt)}" fetchpriority="high" loading="eager" decoding="async"></picture>',
            f'<link rel="preload" as="image" href="{m[0]}" media="(max-width:760px)" fetchpriority="high"><link rel="preload" as="image" href="{d[0]}" media="(min-width:761px)" fetchpriority="high">')


def estimation(E, a):
    act = "".join(f'<label class="opt"><input type="radio" name="e-act" value="{esc(n)}" data-p="{p}" data-u="{u}" data-min="{lo}" data-max="{hi}"{" checked" if i == 0 else ""}><span>{n} · {"dès " if u == "p" else ""}{f"{p:,}".replace(",", " ")} €{" / pers." if u == "p" else ""}</span></label>' for i, (n, p, u, lo, hi) in enumerate(E["act"]))
    opt = "".join(f'<label class="opt"><input type="checkbox" name="e-opt" value="{esc(n)}" data-p="{p}" data-u="{u}"><span>{n} · {p} €{" / pers." if u == "p" else ""}</span></label>' for n, p, u in E["opt"])
    return f'''<section class="sec bg-blanc" id="budget" hidden><div class="wrap two">
 <div class="stack"><p class="label fade">Estimation immédiate</p><h2 class="t-h2 fade">{E["h"]}</h2><p class="fade">{E["p"]}</p></div>
 <form class="est" id="estim">
  <fieldset class="fs"><legend>Votre formule</legend><div class="opts">{act}</div></fieldset>
  <div class="field"><label for="e-nb">Nombre de participants</label><input class="input" id="e-nb" name="e-nb" type="number" inputmode="numeric" min="1" max="500" value="{E["nb"]}"></div>
  <p class="est-j" data-jauge role="status"></p>
  <fieldset class="fs"><legend>En option</legend><div class="opts">{opt}</div></fieldset>
  <div class="est-t" aria-live="polite"><b data-total></b><span data-detail></span><span>Prix indicatifs hors taxes, hors lieu et déplacement. Seul le devis fait foi.</span></div>
  <button class="btn" type="button" data-add>Joindre à ma demande</button>
 </form>
</div></section>'''

def titre(k, t, mb="clamp(36px,4vw,64px)"):
    return f'<div class="stack" style="margin-bottom:{mb}"><p class="label fade">{k}</p><h2 class="t-h2 fade">{t}</h2></div>'

def ville_page(slug, V):
    path, nom = url(slug), dict(VILLES)[slug]
    X = PLUS[slug]; V["faq"] = V["faq"] + X["faq"]
    act = f'<div class="actions hero-act"><a class="btn" href="#demande">Demander un devis</a><a class="btn line" href="{TEL}">Appeler Mathilde</a></div>'
    hero = hero_photo(V["hero"][0], V["hero"][1], V["kicker"], f'Agence événementielle <em class="nb">{V["a"]}</em>', V["lead"], actions=act + f'<p class="hero-avis"><a href="{GAVIS}" target="_blank" rel="noopener">5,0 sur {AVIS} avis Google</a></p>')
    hero = hero.replace('class="hero short"', 'class="hero short hero-ville"', 1)
    pic, preload = hero_ville(slug, *V["hero"])
    hero = re.sub(r'(<div class="hero-media">).*?(</div>)', lambda m: m.group(1) + pic + m.group(2), hero, count=1, flags=re.S)
    B = {}
    B["intro"] = f'''<section class="sec" id="suite"><div class="wrap intro">
 <div class="txt">{head_block(V["k"], V["h2"], V["intro"])}<ul class="incl fade">{"".join(f"<li>{x}</li>" for x in V["incl"])}</ul></div>
 {duo(*V["duo"])}
</div></section>'''
    B["bref"] = f'''<section class="sec"><div class="wrap">{titre("En bref", X["br_h"])}{rows(X["bref"], nums=False)}</div></section>'''
    B["budget"] = estimation(X["est"], V["a"])
    B["avis"] = f'''<section class="sec"><div class="wrap"><figure class="quote fade"><div class="rule" aria-hidden="true"><i></i></div><blockquote>« {X["avis"][0]} »</blockquote>
 <figcaption class="who">{X["avis"][1]} · <a href="{GAVIS}" target="_blank" rel="noopener" style="color:var(--bordeaux);border-bottom:1px solid">avis Google</a></figcaption></figure></div></section>'''
    B["offre"] = f'''<section class="sec flush"><div class="wrap">{titre(V["of_k"], V["of_h"])}{rows(V["offre"], nums=False)}<p class="small fade" style="margin-top:24px">{V["of_n"]}</p></div></section>'''
    c = V["cas"]
    figs = f'<ul class="figs fade" style="margin-bottom:0">{"".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in c["figs"])}</ul>' if c.get("figs") else ""
    lk = f'<div class="actions fade"><a class="link" href="{c["link"][0]}">{c["link"][1]}</a></div>'
    B["cas"] = f'''<section class="sec bg-blanc"><div class="wrap"><div class="intro rev">
 <div class="txt"><div class="stack"><p class="label fade">{c["k"]}</p><h2 class="t-h2 fade">{c["h"]}</h2><div class="rule fade" aria-hidden="true"><i></i></div>{"".join(f'<p class="fade">{p}</p>' for p in c["p"])}</div>{lk}</div>
 {ph(c["ph"][0], c["ph"][1], "p", pos=c["ph"][2] if len(c["ph"]) > 2 else None)}
</div>{figs}</div></section>'''
    cls = "four" if len(V["real"]) % 4 == 0 else "three"
    B["real"] = f'''<section class="sec bg-pierre"><div class="wrap">{titre(V["re_k"], V["re_h"])}
 <div class="vign {cls}">{"".join(vignette(EV[x]) for x in V["real"])}</div>
 <div class="actions fade" style="margin-top:40px"><a class="link" href="realisations/">Voir tous nos événements</a></div></div></section>'''
    B["local"] = f'''<section class="sec"><div class="wrap">{titre(V["lo_k"], V["lo_h"])}{rows(V["local"], nums=False)}</div></section>'''
    B["band"] = cta_band(V["band"], "#demande", V["btn"])
    B["logos"] = f'<section class="sec tight"><div class="wrap"><p class="label center fade" style="margin-bottom:40px">{V["logos"][0]}</p>{logos(V["logos"][1])}</div></section>' if V.get("logos") else ""
    B["faq"] = f'''<section class="sec"><div class="wrap two">
 <div class="stack"><p class="label fade">Vos questions</p><h2 class="t-h2 fade">{V["fq_h"]}</h2></div>
 {faq(V["faq"])}
</div></section>'''
    form = f'''<section class="sec bg-pierre" id="demande"><div class="wrap two">
 <div class="stack"><p class="label fade">Devis gratuit</p><h2 class="t-h2 fade">{V["fo_h"]}</h2><div class="rule fade" aria-hidden="true"><i></i></div><p class="lead fade">{V["fo_p"]}</p>
  <div class="inv-a fade"><a class="inv-tel" href="{TEL}"><i>{PHONE_IC}</i><span>Appelez Mathilde<b>{PHONE}</b></span></a></div></div>
 <div>
  <form class="form" id="contact-form" novalidate>
   <input type="hidden" name="sujet" value="Événement {V["a"]}">
   <div class="grid2"><div class="field"><label for="v-nom">Nom et prénom *</label><input class="input" id="v-nom" name="nom" autocomplete="name" required></div>
   <div class="field"><label for="v-tel">Téléphone *</label><input class="input" id="v-tel" name="tel" type="tel" autocomplete="tel" required></div></div>
   <div class="field"><label for="v-mail">E-mail *</label><input class="input" id="v-mail" name="email" type="email" autocomplete="email" required></div>
   <div class="field"><label for="v-msg">Votre événement *</label><textarea class="input" id="v-msg" name="message" required placeholder="{esc(V["fo_ex"])}"></textarea></div>
   <label class="check"><input type="checkbox" name="consent" required> <span>J'accepte que mes données soient utilisées pour me recontacter. <a href="mentions-legales/#donnees" style="border-bottom:1px solid">Confidentialité</a>.</span></label>
   <div><button class="btn" type="submit">Préparer ma demande</button></div>
  </form>
  <div class="done" hidden><p class="label">Demande prête</p><h2 class="t-h3">Plus qu'un clic</h2><p>Envoyez-la depuis votre messagerie : Mathilde vous répond sous 24 à 48 h.</p><div class="actions"><a class="btn" data-mailto href="mailto:{MAIL}">Envoyer par e-mail</a></div></div>
 </div>
</div></section>'''
    autres = f'<section class="sec tight"><div class="wrap autres">{links_row(V["related"])}{links_row([(url(s), n) for s, n in VILLES if s != slug], "L’agence dans le Sud")}</div></section>'
    body = hero + B["intro"] + "".join(B[x] for x in X["ordre"]) + form + autres
    body = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "\u00a0", body)
    body = re.sub(r"(?<=\d) (?=[€%])", "\u00a0", body)
    og = og_image(slug, V["hero"][0], V.get("og", .5))
    svc = {"@context": "https://schema.org", "@type": "Service", "@id": DOMAIN + path + "#service", "name": f'Agence événementielle {V["a"]}', "serviceType": "Agence événementielle",
           "description": V["desc"], "url": DOMAIN + path, "image": DOMAIN + og, "provider": {"@id": DOMAIN + "#agence"},
           "areaServed": [{"@type": "City", "name": nom}] + [{"@type": "Place", "name": x} for x in V["area"]],
           "hasOfferCatalog": {"@type": "OfferCatalog", "name": f'Prestations {V["a"]}', "itemListElement": [
               {"@type": "Offer", "itemOffered": {"@type": "Service", "name": re.sub("<[^>]+>", "", o[0])}} for o in V["offre"]]}}
    wp = {"@context": "https://schema.org", "@type": "WebPage", "url": DOMAIN + path, "name": V["title"], "description": V["desc"], "inLanguage": "fr-FR", "datePublished": "2026-12-23", "dateModified": "2026-12-23",
          "about": {"@id": DOMAIN + path + "#service"}, "primaryImageOfPage": DOMAIN + og}
    page(path, V["title"], V["desc"], body, crumbs=[(path, f'Agence événementielle {V["a"]}')], tone="light", og=og, extra_head=preload, jsonld=[AGENCY, wp, svc, faq_ld(V["faq"])])

def villes():
    # ------------------------------------------------------------ NÎMES : le siège, l'ancrage
    ville_page("nimes", dict(
        a="à Nîmes", area=["Gard", "Pont du Gard", "Uzès"], kicker="Notre ville",
        title="Agence événementielle à Nîmes | MH Event",
        desc="MH Event, agence événementielle installée à Nîmes et partenaire de l'Office de Tourisme : séminaires, soirées, team building et mariages dans le Gard.",
        hero=("tb-team-building-arenes-nimes-mh-event", "Groupe réuni devant les Arènes de Nîmes", "50% 45%"),
        lead="Notre bureau est rue Tédenat. Les Arènes, les jardins et les musées sont nos voisins.",
        k="Une agence nîmoise", h2="Ici, on vous reçoit <em>chez nous</em>",
        intro="MH Event est une agence événementielle dont le siège se trouve à Nîmes, 7 rue Tédenat. Mathilde Heyral y prépare des événements pour les entreprises, les hôtels et les particuliers de la ville et du Gard, et peut vous rencontrer sur place dès le premier échange.",
        incl=["Rendez-vous à Nîmes ou dans vos locaux", "Repérage des lieux avec vous", "Artistes, traiteurs et guides du Gard", "Partenaire de Nîmes Tourisme depuis 2026"],
        duo=("tb-team-building-nimes-guide-arenes", "Guide et son groupe au pied de l'amphithéâtre romain", "tb-team-building-nimes-visite-musee", "Visite commentée devant une sculpture antique"),
        ordre=["offre", "cas", "band", "local", "real", "logos", "faq"],
        of_k="Dans la ville et le Gard", of_h="Vos événements <em>nîmois</em>",
        offre=[('<a href="entreprises/seminaire/">Séminaire et journée d\'étude</a>', "Une salle au calme le matin, un lieu patrimonial l'après-midi, et un car si le groupe loge hors du centre.", "sur devis"),
               ('<a href="entreprises/team-building/nimes/">Team building dans la cité romaine</a>', "Poésie, énigmes ou marche sensorielle : trois parcours écrits pour la ville.", "dès 39 € HT / pers."),
               ('<a href="entreprises/soiree-entreprise/">Soirée d\'entreprise</a>', "Dîner, artistes et décor accordés à l'esprit de votre maison.", "sur devis"),
               ('<a href="hotels/animation-dynamisation/">Soirée pour hôtel</a>', "Un rendez-vous ouvert aux Nîmois, comme la soirée feria imaginée pour le SoWell.", "sur devis"),
               ('<a href="particuliers/mariage/">Mariage dans le Gard</a>', "Du mas de garrigue au domaine viticole, l'organisation complète ou le jour J seul.", "dès 3 500 €")],
        of_n="Les visites de repérage à Nîmes se font avec Mathilde, avant toute signature.",
        cas=dict(k="En 2026", h="140 personnes, <em>une nuit à Nîmes</em>",
                 p=["Une fin d'année résidentielle pour environ 140 personnes : travail, fête et nuit sur place, sans que l'entreprise ait à gérer la logistique.",
                    "MH Event a privatisé les chambres, organisé un déjeuner debout puis un cocktail dînatoire, et affrété un car de 53 places pour les déplacements."],
                 ph=("tb-team-building-nimes-pause-gourmande", "Buffet et échanges pendant une pause à Nîmes"), link=("entreprises/christmas-party/", "Organiser une fin d'année d'entreprise"),
                 figs=[("≈ 140", "collaborateurs accueillis"), ("1 nuit", "chambres privatisées"), ("53", "places dans le car")]),
        re_k="Déjà vécu", re_h="De la feria <em>aux tables de fête</em>",
        real=["soiree-feria-sowell-nimes", "seminaire-hiver-christmas-party-exyte", "mariage-gruissan"],
        lo_k="Bien choisir", lo_h="Nîmes <em>côté pratique</em>",
        local=[("Les lieux", "Musée de la Romanité, Jardins de la Fontaine, hôtels du centre ou domaines de garrigue : MH Event vérifie disponibilités, jauges et contraintes techniques."),
               ("Le calendrier", "Les ferias de Pentecôte et des Vendanges remplissent les hôtels. Pour ces semaines, mieux vaut bloquer les chambres très tôt, ou en faire le thème de la soirée."),
               ("L'arrivée", "Deux gares desservent la ville : Nîmes Centre, à quelques minutes à pied des Arènes, et Nîmes Pont-du-Gard pour une partie des TGV."),
               ("L'escapade", 'Une demi-journée suffit pour ajouter le <a href="entreprises/team-building/pont-du-gard/">Pont du Gard</a> à votre programme.')],
        band="Un café à Nîmes pour en parler ?<span>Mathilde vous reçoit rue Tédenat ou vient visiter votre lieu.</span>", btn="Fixer un rendez-vous",
        logos=("Partenaires et clients à Nîmes", ["nimes-tourisme", "hotels-de-nimes", "sowell", "exyte"]),
        fq_h="Votre agence <em>à Nîmes</em>",
        faq=[("Où se trouve l'agence MH Event ?", "Au 7 rue Tédenat, 30900 Nîmes. Les rendez-vous se prennent au 06 14 46 61 83, du lundi au vendredi, de 9 h à 18 h."),
             ("Quel budget prévoir pour un événement à Nîmes ?", "Un parcours de team building démarre à 39 € HT par personne, une hôtesse à 26 € HT de l'heure et une organisation de mariage à 3 500 €. Un séminaire ou une soirée se chiffre selon le lieu et le nombre d'invités."),
             ("Peut-on privatiser un monument ou un musée nîmois ?", "Certains sites patrimoniaux accueillent des événements, sous conditions. MH Event se renseigne auprès du gestionnaire du lieu et vous présente ce qui est possible à votre date."),
             ("Travaillez-vous avec l'Office de Tourisme ?", "Oui. MH Event est partenaire de Nîmes Tourisme depuis 2026 et a conçu trois team buildings à sa demande.")],
        fo_h="Votre projet <em>à Nîmes</em>", fo_p="Quatre lignes suffisent. Vous pouvez aussi passer nous voir, sur rendez-vous.",
        fo_ex="Ex. : séminaire de 60 personnes à Nîmes en mai, avec visite du centre et dîner",
        related=[("entreprises/team-building/nimes/", "Team building à Nîmes"), ("blog/seminaire-pont-du-gard/", "Un séminaire au Pont du Gard"), ("agence/", "Rencontrer Mathilde")]))

    # ------------------------------------------------------------ AIX : réseaux d'affaires, galas, domaines
    ville_page("aix-en-provence", dict(
        a="à Aix-en-Provence", area=["Pays d'Aix", "Cabriès", "Lambesc", "Bouches-du-Rhône"], kicker="Pays d'Aix",
        title="Agence événementielle à Aix-en-Provence | MH Event",
        desc="Galas, conférences, inaugurations et mariages dans le Pays d'Aix : MH Event a travaillé au Pasino, avec le GEPA, Wiko et Odalys. Devis gratuit sous 48 h.",
        hero=("afterwork-evenement-gepa-aix-mars-2026-accueil", "Tapis rouge et entrée illuminée d'un événement d'entrepreneurs à Aix-en-Provence", "50% 50%"),
        lead="Galas, clubs d'entrepreneurs et mariages de domaine : l'art de recevoir à l'aixoise.",
        k="Un terrain familier", h2="Aix aime <em>les belles réceptions</em>",
        intro="À Aix-en-Provence, MH Event est l'agence événementielle des dîners où l'on se fait des relations et des fêtes dont on garde le souvenir. Mathilde y a d'abord travaillé côté accueil, au Pasino et au Grand Théâtre de Provence, avant d'y signer ses propres événements.",
        incl=["Dîners assis et ventes aux enchères", "Soirées de réseaux et de clubs", "Inaugurations de locaux", "Équipes d'accueil en tenue choisie", "Réceptions en bastide ou en domaine"],
        duo=("hotesses-hotesses-mh-event-pasino-aix-tenues-noires", "Trois hôtesses en tailleur noir au Pasino", "afterwork-soiree-entrepeneurs-encheres-pasino-aix", "Grande salle du Pasino pendant un dîner"),
        ordre=["cas", "offre", "real", "band", "local", "faq", "logos"],
        of_k="Du centre-ville aux Milles", of_h="Ce que l'on organise <em>dans le Pays d'Aix</em>",
        offre=[('<a href="entreprises/soiree-entreprise/">Gala et dîner de partenaires</a>', "Plan de table, accueil des personnalités, rythme du service et temps fort sur scène.", "sur devis"),
               ('<a href="entreprises/conference-salon-afterwork/">Conférence suivie d\'un afterwork</a>', "Un intervenant, une salle attentive, puis un verre où l'on échange vraiment ses cartes.", "sur devis"),
               ('<a href="hotels/dejeuner-corpo/">Déjeuner de présentation d\'hôtel</a>', "Patio, jeux de plein air et visite des salles pour une cinquantaine de décideurs locaux.", "2 400 à 3 900 € HT"),
               ('<a href="entreprises/team-building/aix-en-provence/">Défis d\'équipe en ville</a>', "Entre fontaines et gourmandises, à pied, au départ de votre hôtel.", "dès 50 € HT / pers."),
               ('<a href="particuliers/mariage/">Mariage en bastide</a>', "Cérémonie sous les arbres, tables dans la cour, brunch du lendemain.", "dès 3 500 €")],
        of_n="Hôtes et hôtesses en renfort : 26 € HT de l'heure, 32,50 € HT la nuit, quatre heures minimum.",
        cas=dict(k="Au Pasino", h="Un gala, puis <em>les enchères montent</em>",
                 p=["Des entrepreneurs attablés, une grande salle, une vente aux enchères en point d'orgue : le genre de soirée où l'accueil donne le ton dès la porte.",
                    "Les hôtesses MH Event, en noir, ont accueilli et placé les convives pendant que l'agence coordonnait le déroulé. La même exigence a servi le GEPA, le groupement des entrepreneurs du Pays d'Aix, en mars 2026."],
                 ph=("hotesses-hote-hotesse-evenement-gepa-aix-mars-2026", "Hôte et hôtesse à la table d'accueil du GEPA", "50% 30%"), link=("realisations/diner-gala-pasino-aix-en-provence/", "Revivre la soirée au Pasino")),
        re_k="Pays d'Aix", re_h="Ils ont reçu <em>avec nous</em>",
        real=["diner-gala-pasino-aix-en-provence", "conference-afterwork-wiko-aix", "inauguration-maison-elise-p-cabries", "mariage-domaine-aix-en-provence", "evenement-gepa-aix-en-provence", "dejeuner-corporate-odalys-aix", "bal-masque-h9ritage-valmousse", "inauguration-pulse-entent"],
        lo_k="Repères", lo_h="Recevoir à Aix <em>sans fausse note</em>",
        local=[("Centre ou périphérie", "Le centre historique se vit à pied mais se prête mal aux livraisons et aux cars. Pour un grand groupe, un hôtel de La Duranne ou des Milles, ou un domaine, simplifie tout."),
               ("Venir de loin", "La gare Aix-en-Provence TGV et l'aéroport Marseille Provence sont hors de la ville : prévoyez des navettes, que l'agence peut réserver."),
               ("La saison", "De mai à septembre, les domaines sont pris par les mariages, surtout le week-end. Un événement d'entreprise trouve plus facilement sa place du lundi au jeudi."),
               ("En juillet", "Le Festival d'Aix attire un public international : les chambres se réservent longtemps à l'avance.")],
        band="Un gala ou une conférence à Aix ?<span>Donnez-nous votre date : nous vous disons franchement ce qui est réalisable.</span>", btn="Vérifier ma date",
        logos=("Ils nous ont ouvert leurs portes en Pays d'Aix", ["pasino-grand", "gepa", "wiko", "odalys-city"]),
        fq_h="Recevoir <em>à Aix</em>",
        faq=[("Quels événements MH Event a-t-elle réalisés à Aix-en-Provence ?", "Un dîner de gala au Pasino, l'accueil d'un événement du GEPA, une conférence et un afterwork avec Wiko, un déjeuner d'affaires chez Odalys et un mariage dans un domaine en juillet 2025."),
             ("L'agence est à Nîmes : est-ce un frein pour un événement à Aix ?", "Non. Les deux villes sont à un peu plus d'une heure de route, et Mathilde se déplace pour les repérages comme pour le jour J. Les éventuels frais de déplacement figurent dans le devis."),
             ("Fournissez-vous seulement des hôtesses, sans l'organisation ?", "Oui. C'est ce que MH Event a fait pour le GEPA : accueil, émargement et orientation des invités."),
             ("Organisez-vous des mariages de couples étrangers en Provence ?", "Oui, les échanges, le devis et le planning peuvent se faire en anglais.")],
        fo_h="Parlez-nous de <em>votre réception</em>", fo_p="Dîner, conférence, inauguration ou mariage : Mathilde vous rappelle sous 24 à 48 h ouvrées.",
        fo_ex="Ex. : dîner de gala pour 150 invités à Aix, en semaine, avec hôtesses et animation",
        related=[("entreprises/team-building/aix-en-provence/", "Team building à Aix-en-Provence"), ("entreprises/inauguration/", "Inaugurer ses locaux"), ("particuliers/coordination-jour-j/", "Coordination de mariage")]))

    # ------------------------------------------------------------ MARSEILLE : hôtels, soirées, Euroméditerranée
    ville_page("marseille", dict(
        a="à Marseille", area=["Euroméditerranée", "Vitrolles", "Calanques", "Bouches-du-Rhône"], kicker="Entre port et calanques",
        title="Agence événementielle à Marseille | MH Event",
        desc="Soirées, spectacles, lancements et team building à Marseille : MH Event anime le Golden Tulip Euromed chaque mois. Prix affichés, devis gratuit sous 48 h.",
        hero=("hotel-soiree-live-painting-hotel-odalys-euromed-marseille", "Artiste peintre et saxophoniste devant le public dans un hôtel de Marseille", "50% 40%"),
        lead="Comedy club, jazz, opéra, enquête policière : chaque mois, nous faisons sortir les Marseillais.",
        k="La ville où l'on joue le plus", h2="Marseille veut <em>du spectacle</em>",
        intro="MH Event est une agence événementielle active toute l'année à Marseille, en particulier dans le quartier d'Euroméditerranée. Depuis janvier 2025, elle y a monté des soirées d'hôtel, des cocktails de partenaires et des lancements, avec des artistes choisis pour chaque public.",
        incl=["Artistes : humour, jazz, lyrique, mentalisme", "Régie et accueil du public", "Cocktails de clubs et de ligues", "Lancements sur site industriel", "Sorties d'équipe en bord de mer"],
        duo=("hotel-comedy-show-marseille-juin-2026", "Humoriste sur scène face à la salle", "jazz-saxophoniste-chanteuse-golden-tulip-marseille", "Duo de jazz au milieu des tables"),
        ordre=["real", "offre", "band", "cas", "logos", "local", "faq"],
        of_k="Prix indicatifs", of_h="À l'affiche <em>de votre soirée</em>",
        offre=[('<a href="hotels/soirees-seminaires/">Kermesse géante</a>', "Mölkky, chamboule-tout et Puissance 4 XXL pour briser la glace.", "1 590 € HT"),
               ('<a href="hotels/soirees-seminaires/">Opéra et champagne</a>', "Voix lyriques et piano à queue au milieu des convives.", "3 650 € HT"),
               ('<a href="entreprises/team-building/#cluedo">Enquête avec comédiens</a>', "Une scène jouée en direct, des indices, des équipes qui accusent.", "≈ 2 600 € HT"),
               ('<a href="entreprises/team-building/#atelier-culinaire">Cuisine à plusieurs mains</a>', "Un chef, une grande table et le menu que vous avez préparé.", "sur devis"),
               ('<a href="entreprises/inauguration/">Lancement ou inauguration</a>', "De l'atelier transformé en salle de réception au cadeau remis à la sortie.", "sur devis")],
        of_n='Vous dirigez un hôtel ? Découvrez la <a href="hotels/animation-dynamisation/" style="border-bottom:1px solid">programmation annuelle de soirées</a>.',
        cas=dict(k="Golden Tulip Marseille Euromed", h="Un hôtel devenu <em>lieu de sortie</em>",
                 p=["L'objectif de l'établissement : retrouver du passage et une clientèle de quartier. La Golden Night est née le 4 juin 2026, avec une soirée gratuite par mois, ouverte à tous.",
                    "Quatre humoristes pour la première, puis du jazz, une murder party, un blind test. Depuis décembre 2026, l'hôtel a sa propre marque de soirées, « Golden + concept »."],
                 ph=("hotel-applaudissement-rires-groupe-soiree-evenement", "Public hilare pendant une soirée d'humour"), link=("realisations/golden-night-golden-tulip-marseille/", "L'histoire de la Golden Night"),
                 figs=[("4 juin", "2026, première soirée"), ("4", "humoristes à l'ouverture"), ("1 / mois", "soirée ouverte au public")]),
        re_k="Sur scène", re_h="Nos soirées <em>marseillaises</em>",
        real=["golden-night-golden-tulip-marseille", "odalys-euromed-marseille", "soiree-o-delice-ligue-football", "soiree-cluedo-golden-tulip-marseille", "soiree-jazz-lounge-golden-tulip-marseille", "soiree-reseau-entreprendre-marseille", "live-painting-saxophone-odalys-euromed", "anniversaire-30-ans-bateau-marseille"],
        lo_k="Sur place", lo_h="Quel Marseille <em>pour vos invités ?</em>",
        local=[("Euroméditerranée et La Joliette", "Bureaux, hôtels récents et salles modulables : le plus simple pour une réunion prolongée par une soirée."),
               ("Le Vieux-Port et la mer", "Pour un anniversaire ou une sortie d'équipe, un bateau privatisé ou un départ vers les îles change l'ambiance. Le vent peut tout décaler : prévoyez une option à terre."),
               ("Les calanques", "Une marche parfumée face à la mer, à programmer hors été : l'accès aux massifs peut être restreint en période de risque d'incendie."),
               ("Autour de l'étang de Berre", "Vitrolles et ses sites industriels, tout près de l'aéroport, conviennent aux inaugurations de machines et aux visites d'usine.")],
        band="Quelle soirée pour vos invités à Marseille ?<span>Dites-nous qui vous recevez : nous vous proposons des artistes.</span>", btn="Recevoir des idées",
        logos=("Ils nous confient leurs soirées à Marseille", ["golden-tulip", "odalys-euromed", "reseau-entreprendre", "ligue-mediterranee-football"]),
        fq_h="Sortir <em>à Marseille</em>",
        faq=[("Combien coûte une soirée d'entreprise à Marseille ?", "Les animations démarrent à 1 590 € HT pour une kermesse et atteignent environ 5 000 € HT pour un dîner-spectacle années folles. Le lieu, le traiteur et la technique s'ajoutent selon le projet."),
             ("Avec quels hôtels marseillais avez-vous travaillé ?", "Le Golden Tulip Marseille Euromed, pour ses soirées mensuelles et ses déjeuners professionnels, et l'Odalys Euromed, depuis son inauguration en janvier 2025."),
             ("Pouvez-vous animer un cocktail pour un petit groupe ?", "Oui. La soirée du Club des partenaires de la Ligue Méditerranée de Football réunissait une quarantaine de convives autour d'une soprano et d'un pianiste."),
             ("Organisez-vous une fête sur un bateau ?", "Oui, l'agence a déjà privatisé un bateau pour un anniversaire de trente ans au large de Marseille."),
             ("Intervenez-vous à Vitrolles ou à Marignane ?", "Oui. En octobre 2026, MH Event a mis en scène l'inauguration de la machine PULSE dans l'atelier d'ENTENT, à Vitrolles.")],
        fo_h="Lever de rideau <em>à Marseille</em>", fo_p="Date, public, ambiance : avec ces trois éléments, Mathilde vous envoie de premières pistes.",
        fo_ex="Ex. : cocktail de 80 clients à La Joliette en juin, avec un groupe de jazz",
        related=[("hotels/animation-dynamisation/", "Animer un hôtel toute l'année"), ("hotels/soirees-seminaires/", "Le catalogue des soirées"), ("entreprises/hotes-hotesses/", "Réserver des hôtesses")]))

    # ------------------------------------------------------------ SAINT-TROPEZ : prestige, nautisme, saison
    ville_page("saint-tropez", dict(
        a="à Saint-Tropez", area=["Golfe de Saint-Tropez", "Grimaud", "Sainte-Maxime", "Var"], kicker="Golfe et presqu'île",
        title="Agence événementielle à Saint-Tropez | MH Event",
        desc="Événement professionnel ou réception privée dans le golfe de Saint-Tropez : scénographie, accueil et coordination par MH Event. Devis gratuit sous 48 h.",
        hero=("institution-discours-scene-scenographie-golfe-saint-tropez", "Scène éclairée et fauteuils design lors des Rencontres du nautisme", "50% 60%"),
        lead="Une scène, un ponton ou une villa : l'élégance du golfe, l'organisation en plus.",
        k="Le golfe, autrement", h2="L'exigence <em>dans chaque détail</em>",
        intro="Faire appel à une agence événementielle à Saint-Tropez, c'est d'abord acheter de la tranquillité : ici, tout le monde a déjà tout vu, et le moindre retard se remarque. MH Event prend en charge la mise en scène, les équipes d'accueil et le tempo, pour les entreprises, les institutions et les hôtes privés.",
        incl=["Décor de scène et mobilier", "Accueil des intervenants et des VIP", "Tenues créées pour l'événement", "Planning des arrivées et des livraisons"],
        duo=("hotesses-hotesses-marinieres-nautique-saint-tropez-rencontres-economiques", "Hôtesse en marinière et casquette remettant un document", "hotesses-hotesses-mh-event-tenue-marin", "L'équipe d'accueil en marinières devant le mur des partenaires"),
        ordre=["cas", "band", "offre", "local", "faq", "real"],
        of_k="Professionnel ou privé", of_h="Vos projets <em>dans le golfe</em>",
        offre=[('<a href="entreprises/conference-salon-afterwork/">Forum ou rencontre économique</a>', "Plateau, animation des tables rondes, accueil du public et des élus.", "sur devis"),
               ('<a href="entreprises/inauguration/">Présentation de marque</a>', "Boutique, bateau ou collection : un lieu, une liste d'invités, un moment à photographier.", "sur devis"),
               ('<a href="entreprises/hotes-hotesses/">Équipe d\'accueil</a>', "Hôtes et hôtesses formés, dont la tenue raconte votre événement.", "dès 26 € HT / h"),
               ('<a href="particuliers/anniversaire-fete-privee/">Réception en villa</a>', "Dîner, anniversaire ou fête à thème, avec service et bar.", "sur devis"),
               ('<a href="particuliers/mariage/">Mariage au bord de l\'eau</a>', "Souvent sur plusieurs jours, de l'arrivée des proches au brunch.", "dès 3 500 €")],
        of_n="Le déplacement des équipes jusqu'à la presqu'île apparaît sur une ligne séparée du devis.",
        cas=dict(k="Rencontres économiques du nautisme · 2025", h="Cinq heures de débats, <em>une équipe en marinière</em>",
                 p=["Le golfe de Saint-Tropez réunissait sa filière nautique pour une journée de débats. Seize intervenants se sont succédé sur scène, devant le public et les partenaires.",
                    "MH Event a imaginé le décor du plateau et habillé ses équipes en marinière, un clin d'œil au sujet du jour. Un événement institutionnel peut aussi avoir du caractère."],
                 ph=("hotesses-img-9066", "Hôtesse souriante en marinière et casquette"), link=("realisations/rencontres-economiques-nautisme-saint-tropez/", "Le récit des Rencontres"),
                 figs=[("16", "intervenants sur scène"), ("5 h", "de prises de parole"), ("2025", "dans le golfe")]),
        re_k="L'esprit du large", re_h="La mer, la scène, <em>la fête</em>",
        real=["rencontres-economiques-nautisme-saint-tropez", "anniversaire-30-ans-bateau-marseille", "bal-masque-h9ritage-valmousse"],
        lo_k="Ce qu'il faut anticiper", lo_h="La presqu'île <em>a ses règles</em>",
        local=[("La route", "Saint-Tropez n'a pas de gare et l'été, la route d'accès sature. Les invités arrivent par Saint-Raphaël, Les Arcs ou Toulon, puis en navette ou en bateau depuis Sainte-Maxime."),
               ("Les bonnes semaines", "Mai, juin et la fin septembre offrent la lumière sans la foule. Attention aux Voiles de Saint-Tropez, au tournant de l'automne : le port et les hôtels sont pris."),
               ("Le bruit et l'espace public", "Musique amplifiée, plage ou quai demandent des accords préalables. Ils se vérifient avant d'envoyer la moindre invitation."),
               ("Les communes voisines", "Grimaud, Cogolin, Gassin ou Ramatuelle offrent des domaines plus faciles d'accès, à budget souvent plus doux.")],
        band="Une date en tête dans le golfe ?<span>En haute saison, chaque semaine compte. Appelez, nous regardons tout de suite.</span>", btn="Exposer mon projet",
        fq_h="Avant de <em>jeter l'ancre</em>",
        faq=[("MH Event a-t-elle déjà travaillé dans le golfe de Saint-Tropez ?", "Oui, en 2025, pour les Rencontres économiques du nautisme : scénographie de la scène, hôtesses et accueil des intervenants et du public."),
             ("Combien de temps à l'avance faut-il réserver ?", "Pour une date entre juin et septembre, six mois sont une bonne base, davantage pour un mariage. Hors saison, trois mois suffisent souvent."),
             ("Pouvez-vous intervenir pour une réception privée et discrète ?", "Oui. Une seule interlocutrice et une équipe dimensionnée au plus juste. Précisez vos consignes de confidentialité dès le premier appel."),
             ("Peut-on vous confier uniquement l'accueil des invités ?", "Oui, avec un minimum de quatre heures par hôte ou hôtesse, à 26 € HT de l'heure en journée, déplacement en sus.")],
        fo_h="Confiez-nous <em>la manœuvre</em>", fo_p="Mathilde étudie personnellement chaque demande et vous rappelle sous 24 à 48 h ouvrées.",
        fo_ex="Ex. : présentation privée pour 40 clients à Saint-Tropez, fin mai, dans une villa",
        related=[("entreprises/hotes-hotesses/", "Les Angelines, nos hôtesses"), ("particuliers/anniversaire-fete-privee/", "Fêtes privées"), ("entreprises/conference-salon-afterwork/", "Conférences et rencontres")]))

    # ------------------------------------------------------------ MONTPELLIER : plein air, domaines, mariages
    ville_page("montpellier", dict(
        a="à Montpellier", area=["Hérault", "Pic Saint-Loup", "Gruissan"], kicker="Hérault et littoral", og=.62,
        title="Agence événementielle à Montpellier | MH Event",
        desc="Séminaire sous chapiteau, mariage en domaine, fête au vert : MH Event organise vos événements à Montpellier et dans l'Hérault. Devis gratuit sous 48 h.",
        hero=("seminaire-mh-event-organisation-seminaire-montpellier", "Chapiteau illuminé au milieu des arbres, près de Montpellier", "50% 68%"),
        lead="Un chapiteau sous les pins, une allée de domaine, une table face aux vignes : ici, on reçoit dehors.",
        k="À une cinquantaine de kilomètres de Nîmes", h2="Et si la salle, <em>c'était la nature ?</em>",
        intro="Voisine de Montpellier, MH Event est une agence événementielle qui aime les lieux à ciel ouvert. Elle y monte des séminaires sous toile et accompagne des mariages dans les domaines de l'Hérault, en s'occupant de ce que l'on ne voit pas : électricité, repli, sanitaires, parking.",
        incl=["Chapiteaux et tentes tendues", "Recherche de domaines viticoles", "Implantation et plan de repli", "Traiteur, mobilier et lumière", "Décoration florale et tables"],
        duo=("mariage-shooting-mariage-couple-sourire-domaine-montpellier", "Couple de mariés complice dans une allée bordée d'arbres", "mariage-bouquet-mariage-domaine-herault-montpellier", "Bouquet pastel au pied d'un vase Médicis"),
        ordre=["local", "offre", "band", "cas", "faq", "real"],
        of_k="Entreprise ou mariage", of_h="Nos formats <em>au grand air</em>",
        offre=[('<a href="entreprises/seminaire/">Réunion sous chapiteau</a>', "Plénière à l'ombre, ateliers dans l'herbe, dîner aux guirlandes sans changer de lieu.", "sur devis"),
               ('<a href="entreprises/journee-bien-etre/">Pause bien-être d\'équipe</a>', "Bols sonores, yoga ou respiration, de trois à quatre-vingts participants.", "dès 30 € HT / pers."),
               ('<a href="particuliers/mariage/">Mariage de A à Z</a>', "Choix du domaine, dégustations, budget suivi ligne à ligne.", "dès 3 500 €"),
               ('<a href="particuliers/coordination-jour-j/">Relais des derniers jours</a>', "Vous avez tout réservé : nous reprenons le planning et vos prestataires.", "sur devis"),
               ('<a href="particuliers/hotes-hotesses/">Service et bar</a>', "Barmans, serveurs et accueil pour que personne de la famille ne travaille.", "dès 26 € HT / h")],
        of_n="Pour toute installation en extérieur, le devis distingue la structure, l'énergie et la solution en cas de pluie.",
        cas=dict(k="Côté littoral", h="Dire oui <em>face à la mer</em>",
                 p=["En 2024, à Gruissan, un mariage s'est joué presque les pieds dans l'eau. Le vin d'honneur s'est tenu dehors, entre cyprès et ciel bleu.",
                    "MH Event a installé les tables, suivi le vin d'honneur et coordonné la journée jusqu'au dîner. À l'été 2026, l'agence a aussi coordonné un mariage près de Montpellier, orage compris."],
                 ph=("mariage-photo-maries-mariage-gruissan-2024", "Mariés enlacés au coucher du soleil"), link=("realisations/mariage-gruissan/", "Le mariage de Gruissan")),
        re_k="Dans la région", re_h="De Gruissan <em>à Nîmes</em>",
        real=["mariage-gruissan", "soiree-feria-sowell-nimes", "mariage-domaine-aix-en-provence"],
        lo_k="Choisir son décor", lo_h="Trois paysages <em>autour de la ville</em>",
        local=[("La garrigue et le Pic Saint-Loup", "Domaines viticoles et mas isolés, au nord de la ville. Idéal pour une journée coupée du bureau, à condition de prévoir un car."),
               ("Les folies et grands parcs", "Ces demeures du XVIIIe siècle offrent un cadre d'exception à quelques minutes du centre. Jauges et horaires de musique sont à vérifier pour chacune."),
               ("Les étangs et la plage", "Une soirée d'été au bord de l'eau séduit toujours. Vent et moustiques aussi : l'orientation des tables compte autant que le menu."),
               ("Pour s'y rendre", "TGV à Saint-Roch ou Sud de France, avion à Montpellier Méditerranée : les invités venus de loin sont vite sur place.")],
        band="Un coin de verdure en vue ?<span>Envoyez-nous l'adresse : nous vous disons si une tente peut y tenir.</span>", btn="Étudier mon lieu",
        fq_h="Recevoir <em>en plein air</em>",
        faq=[("Peut-on organiser un séminaire en extérieur près de Montpellier ?", "Oui. MH Event l'a fait sous un chapiteau installé parmi les arbres. Le printemps et le début de l'automne sont les périodes les plus confortables."),
             ("Que prévoyez-vous s'il pleut ?", "Une structure couverte dès le devis, ou une salle de repli sur le même site. La décision se prend avec vous, à une heure fixée d'avance."),
             ("Aidez-vous à trouver un domaine pour un mariage dans l'Hérault ?", "Oui : l'agence présélectionne des lieux selon votre date, votre nombre d'invités et votre budget, puis vous accompagne en visite."),
             ("Avez-vous un bureau à Montpellier ?", "Non, l'agence est à Nîmes, à une cinquantaine de kilomètres. Les rendez-vous se font chez vous, sur le lieu de l'événement ou en visio.")],
        fo_h="Un projet <em>en plein air ?</em>", fo_p="Lieu déjà trouvé ou page blanche, décrivez l'ambiance que vous avez en tête.",
        fo_ex="Ex. : mariage de 120 invités près de Montpellier, en septembre, domaine à trouver",
        related=[("particuliers/mariage/", "Wedding planner"), ("entreprises/seminaire/", "Séminaires d'entreprise"), ("entreprises/journee-bien-etre/", "Journées bien-être")]))

    # ------------------------------------------------------------ AVIGNON : parole, congrès, Luberon
    ville_page("avignon", dict(
        a="à Avignon", area=["Vaucluse", "Luberon", "Pont du Gard"], kicker="Vaucluse et Luberon", og=.12,
        title="Agence événementielle à Avignon | MH Event",
        desc="Conférence, convention ou réunion de réseau à Avignon et dans le Vaucluse : MH Event gère accueil, régie et soirée. Interlocutrice unique, devis sous 48 h.",
        hero=("seminaire-salle-pleniere-participants", "Auditoire attentif pendant une conférence", "50% 62%"),
        lead="La cité du théâtre sait ce que vaut une bonne entrée en scène. Vos orateurs aussi.",
        k="Prendre la parole", h2="Votre message <em>mérite une scène</em>",
        intro="À Avignon, MH Event accompagne notamment celles et ceux qui ont quelque chose à dire : dirigeants, conférenciers, réseaux professionnels. L'agence événementielle prépare la salle, reçoit le public, tient la régie, puis fait durer la rencontre autour d'un verre ou d'un dîner.",
        incl=["Conducteur minuté de la conférence", "Micros, écran et répétition", "Inscriptions et badges", "Accueil des orateurs en coulisses", "Cocktail ou dîner de clôture"],
        duo=("afterwork-conference-michel-biet-avignon", "Michel Biet en conférence à Avignon", "seminaire-participant-sourire-cocktail", "Invité souriant pendant le cocktail"),
        ordre=["offre", "cas", "local", "band", "real", "faq"],
        of_k="Avant, pendant, après", of_h="Une journée <em>en trois actes</em>",
        offre=[('<a href="entreprises/conference-salon-afterwork/">Le temps de parole</a>', "Keynote, table ronde ou assemblée générale, avec un déroulé à la minute.", "sur devis"),
               ('<a href="entreprises/team-building/#assemblage">Le temps partagé</a>', "Assembler sa propre cuvée avec un vigneron du Luberon, en une heure trente.", "sur devis"),
               ('<a href="entreprises/soiree-entreprise/">Le temps de la fête</a>', "Mentaliste, cabaret ou piano pour conclure sans discours supplémentaire.", "sur devis"),
               ('<a href="entreprises/team-building/pont-du-gard/">L\'option nature</a>', "Une marche des senteurs au Pont du Gard, à une demi-heure environ.", "dès 45 € HT / pers.")],
        of_n="Vous n'avez besoin que d'un seul acte ? Chaque prestation se réserve aussi séparément.",
        cas=dict(k="Notre rôle", h="Tout se joue <em>avant le premier mot</em>",
                 p=["Un son net, des images qui partent au bon moment, un public installé à l'heure : quand la préparation est bonne, on n'écoute plus que l'orateur.",
                    "C'est ce que MH Event a pris en charge à Avignon pour la conférence de Michel Biet : l'accueil des invités, puis la régie."],
                 ph=("seminaire-conference-intervenant-public", "Orateur face à un auditoire de professionnels"), link=("realisations/conference-michel-biet-avignon/", "La conférence Michel Biet")),
        re_k="Sur l'estrade", re_h="Ils ont pris <em>la parole</em>",
        real=["conference-michel-biet-avignon", "conference-afterwork-wiko-aix", "rencontres-economiques-nautisme-saint-tropez"],
        lo_k="Le bon moment, le bon endroit", lo_h="Avignon <em>mode d'emploi</em>",
        local=[("Éviter juillet, ou l'embrasser", "Pendant le Festival, salles et hôtels affichent complet. Certaines entreprises en profitent pour inviter leurs clients au théâtre : il faut alors s'y prendre dès l'hiver."),
               ("Une ville facile à rejoindre", "Avignon TGV relie directement Paris et Lyon. Pour un public national, une réunion sur une seule journée devient possible."),
               ("Intra-muros ou hors les murs", "Dans les remparts, tout se fait à pied entre l'hôtel, la salle et le dîner. À l'extérieur, on gagne en stationnement et en surface."),
               ("Prolonger dans le Luberon", "Mathilde y a été wedding planner, au Domaine du Grand Lauron, à Cadenet. Elle connaît bien les attentes des hôtes qui reçoivent dans la région.")],
        band="Qui sera sur scène ?<span>Confiez-nous l'orateur et le sujet, nous construisons le reste.</span>", btn="Préparer ma conférence",
        fq_h="Côté <em>coulisses</em>",
        faq=[("Pouvez-vous organiser une conférence complète à Avignon ?", "Oui : recherche de salle, invitations, accueil, régie et moment convivial. MH Event a notamment accompagné la conférence de Michel Biet."),
             ("Quel est le bon délai pour une convention ?", "Comptez quatre à six mois pour un grand groupe, afin de garder le choix de la salle et des chambres. Une conférence en soirée peut se monter plus vite."),
             ("Gérez-vous la technique ?", "Oui, MH Event coordonne le son, l'image et la lumière avec des techniciens, et organise une répétition avec vos intervenants."),
             ("Et pour un mariage dans le Vaucluse ?", 'C\'est possible, avec une organisation complète dès 3 500 €. Tout est expliqué sur la page <a href="particuliers/mariage/">wedding planner</a>.')],
        fo_h="Frappons <em>les trois coups</em>", fo_p="Sujet, nombre d'auditeurs, date envisagée : l'essentiel tient en quelques mots.",
        fo_ex="Ex. : conférence de 100 dirigeants à Avignon, un jeudi d'octobre, suivie d'un cocktail",
        related=[("entreprises/conference-salon-afterwork/", "Conférences, salons et afterworks"), ("entreprises/team-building/pont-du-gard/", "Marche au Pont du Gard"), ("faq/", "Comment nous travaillons")]))

    # ------------------------------------------------------------ ARLES : terroir, salons, Camargue
    ville_page("arles", dict(
        a="à Arles", area=["Pays d'Arles", "Camargue", "Alpilles"], kicker="Pays d'Arles et Camargue", og=.55,
        title="Agence événementielle à Arles | MH Event",
        desc="Salon professionnel, journée en Camargue, fête aux saveurs locales : MH Event organise vos événements à Arles, avec la CCI pour référence. Devis sous 48 h.",
        hero=("tb-team-building-manade-taureaux-camargue", "Taureaux noirs dans une manade de Camargue", "50% 82%"),
        lead="Producteurs, gardians, pierres romaines : un territoire qui se raconte et se goûte.",
        k="Un pays de caractère", h2="Le terroir <em>tient le premier rôle</em>",
        intro="Une agence événementielle à Arles doit savoir parler aux institutions le matin et aux manadiers l'après-midi. MH Event a organisé un salon du circuit court avec la CCI du Pays d'Arles et emmène des groupes d'entreprise en Camargue, à quelques kilomètres de là.",
        incl=["Salons, marchés et rencontres d'acheteurs", "Démonstrations culinaires", "Journées en manade", "Produits et artisans du pays", "Transport des groupes en car"],
        duo=("institution-salon-arles-atelier-culinaire", "Chef en démonstration devant les visiteurs du salon", "tb-team-building-balade-chevaux-equipe", "Balade à cheval en équipe"),
        ordre=["cas", "offre", "local", "real", "faq", "band"],
        of_k="Entre ville et marais", of_h="Rassembler <em>autour du pays</em>",
        offre=[('<a href="entreprises/conference-salon-afterwork/">Salon ou marché professionnel</a>', "Plan des stands, accueil des exposants, animations et communication sur place.", "sur devis"),
               ('<a href="entreprises/team-building/camargue/">Grande journée chez les gardians</a>', "Calèche, chevaux, travail du bétail : jusqu'à 240 collègues d'un coup.", "57 à 80 € HT / pers."),
               ("Table camarguaise", "Gardiane, riz et vins du pays, servis à la manade après la visite.", "dès 39 € HT / pers."),
               ("Guitares et flamenco", "Musiciens ou danseuses pour accompagner le repas.", "dès 800 € HT"),
               ('<a href="entreprises/hotes-hotesses/">Accueil des officiels</a>', "Émargement, orientation, remise de documents et de cadeaux.", "dès 26 € HT / h")],
        of_n="Le tarif des journées en manade comprend le car aller-retour sur une base de départ de Nîmes ; au départ d'Arles, le trajet est ajusté au devis.",
        cas=dict(k="Li Rescountre d'Aqui", h="Faire se rencontrer <em>champs et cuisines</em>",
                 p=["Le nom est provençal, l'idée très concrète : mettre face à face les producteurs du pays d'Arles et leurs acheteurs.",
                    "Aux côtés de la CCI, MH Event a organisé ce salon dédié au circuit court, reçu exposants et visiteurs, et installé un atelier culinaire au milieu des stands. La presse locale en a parlé."],
                 ph=("institution-evenement-institutionnel-salon-arles-li-rescountre-dacqui", "Producteurs et acheteurs en discussion autour des stands"), link=("realisations/salon-li-rescountre-d-aqui-arles/", "Dans les allées du salon")),
        re_k="Même esprit", re_h="Des fêtes <em>qui ont un accent</em>",
        real=["salon-li-rescountre-d-aqui-arles", "soiree-feria-sowell-nimes", "salon-gastronomie-chateauneuf"],
        lo_k="Composer avec le lieu", lo_h="Arles, <em>saison après saison</em>",
        local=[("Au printemps", "La feria de Pâques lance l'année. Les manades sont vertes et les températures douces : la meilleure période pour un groupe en plein air."),
               ("En été", "La photographie envahit la ville avec les Rencontres d'Arles. On privilégie les débuts de matinée et les dîners tardifs, à l'ombre."),
               ("En septembre", "La feria du Riz fête la récolte. Un thème tout trouvé pour une rentrée d'entreprise, avec un hébergement réservé d'avance."),
               ("En hiver", "Lumière rasante, flamants roses et salles disponibles : la Camargue calme convient aux petits comités de direction.")],
        band="Envie de Camargue pour vos équipes ?<span>Précisez l'effectif, nous réservons la manade et le car.</span>", btn="Organiser ma journée",
        fq_h="En pays <em>d'Arles</em>",
        faq=[("Qui est le client de MH Event à Arles ?", "La Chambre de commerce et d'industrie du Pays d'Arles, pour le salon Li Rescountre d'Aqui consacré au circuit court."),
             ("La manade est-elle loin d'Arles ?", "La Manade Aubanel se trouve à Saint-Gilles, à une vingtaine de kilomètres. L'agence organise le transport du groupe."),
             ("Peut-on combiner une réunion et une sortie en Camargue ?", "Oui : travail le matin en ville, déjeuner et découverte chez les gardians l'après-midi. C'est un format qui tient en une journée."),
             ("Travaillez-vous avec les collectivités et les organismes publics ?", "Oui. Mathilde connaît bien la commande publique : elle a formé des juristes aux marchés publics pendant trois ans.")],
        fo_h="Racontez-nous <em>votre pays</em>", fo_p="Salon, sortie ou repas de fête : dites-nous qui vous voulez réunir.",
        fo_ex="Ex. : journée en Camargue pour 90 salariés, départ d'Arles, avec repas et musique",
        related=[("entreprises/team-building/camargue/", "Immersion en manade"), ("entreprises/team-building/", "Toutes les activités d'équipe"), ("realisations/", "Nos événements")]))
