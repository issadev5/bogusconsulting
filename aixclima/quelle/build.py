#!/usr/bin/env python3
"""Baut die Website nach ../public. Aufruf: python3 build.py   (ENTWURF=0 fuer den Livegang: indexierbar)"""
import json, os, re, html, hashlib
from pathlib import Path
from daten import *
HIER = Path(__file__).parent; OUT = HIER.parent / "public"; ENTWURF = os.environ.get("ENTWURF", "1") == "1"
e = html.escape
LOGO = re.search(r'<path.*</svg>', (HIER / "gen/logo.svg").read_text(), re.S).group(0)[:-6]
def logo(k=""): return f'<svg class="logo {k}" viewBox="0 0 526 138" role="img" aria-label="Aix Clima International"><use href="#logo"/></svg>'
SPRITE = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="logo" viewBox="0 0 526 138">{LOGO}</symbol></svg>'
def v(p): return f"/assets/{p}?v=" + hashlib.md5((OUT / "assets" / p).read_bytes()).hexdigest()[:8]
NAV = [("/klimaanlagen/", "Klimaanlagen"), ("/service/", "Leistungen"), ("/galerie/", "Referenzen"), ("/ueber-uns/", "Über uns"), ("/faqs-haeufige-kundenfragen/", "Fragen")]
WA = "https://wa.me/491739225342"

FIRMA = {"@type": "HVACBusiness", "@id": BASIS + "/#firma", "name": "Aix Clima International", "url": BASIS + "/", "logo": BASIS + "/assets/img/logo.svg", "image": BASIS + "/assets/img/vorschau.jpg",
  "telephone": TEL_L, "email": MAIL, "address": {"@type": "PostalAddress", "streetAddress": STR, "postalCode": PLZ, "addressLocality": ORT, "addressRegion": "NRW", "addressCountry": "DE"},
  "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "07:00", "closes": "17:00"}, {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "07:00", "closes": "14:00"}],
  "areaServed": [{"@type": "City", "name": o[0]} for o in ORTE],
  "contactPoint": {"@type": "ContactPoint", "contactType": "emergency", "telephone": MOB_L, "availableLanguage": "de"},
  "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Leistungen", "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": l["name"], "url": f"{BASIS}/{l['slug']}/"}} for l in LEISTUNGEN]}}
def krumen(pfad): return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": BASIS + u} for i, (u, n) in enumerate(pfad)]}
def faqld(l): return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in l]}

def seite(url, titel, desc, inhalt, ld=(), klasse="", kopf="", skripte=""):
    graph = json.dumps({"@context": "https://schema.org", "@graph": [FIRMA, {"@type": "WebSite", "@id": BASIS + "/#website", "url": BASIS + "/", "name": "Aix Clima International", "inLanguage": "de-DE", "publisher": {"@id": BASIS + "/#firma"}}, *ld]}, ensure_ascii=False, separators=(",", ":"))
    nav = "".join(f'<a href="{u}"{" aria-current=page" if u == url else ""}>{n}</a>' for u, n in NAV)
    t = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(titel)}</title>
<meta name="description" content="{e(desc)}">
{'<meta name="robots" content="noindex, nofollow">' if ENTWURF else '<meta name="robots" content="index, follow, max-image-preview:large">'}
<link rel="canonical" href="{BASIS}{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="de_DE"><meta property="og:site_name" content="Aix Clima International">
<meta property="og:title" content="{e(titel)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{'https://aixclima.vercel.app' if ENTWURF else BASIS}/assets/img/vorschau.jpg"><meta property="og:url" content="{BASIS}{url}">
<meta name="theme-color" content="{'#8fb1cd' if klasse == 'start' else '#04202f'}">
<link rel="icon" href="/assets/img/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/img/icon-180.png">
<link rel="preload" href="/assets/fonts/mona-sans.woff2" as="font" type="font/woff2" crossorigin>
{kopf}<link rel="stylesheet" href="{v('css/stil.css')}">
<script>document.documentElement.classList.add('js')</script>
<script type="application/ld+json">{graph}</script>
</head>
<body class="{klasse}">
{SPRITE}
<a class="sprung" href="#inhalt">Zum Inhalt springen</a>
<header class="kopf" data-ton="{'hell' if klasse == 'start' else 'dunkel'}">
<a class="kopf-logo" href="/" aria-label="Aix Clima International, Startseite">{logo()}</a>
<nav class="kopf-nav" id="menue" aria-label="Hauptmenü">{nav}<div class="menue-kontakt"><a href="tel:{TEL_L}">{TEL}</a><a href="mailto:{MAIL}">{MAIL}</a><span>{STR}, {PLZ} {ORT}</span></div></nav>
<a class="kopf-tel" href="tel:{TEL_L}">{TEL}</a>
<a class="knopf rot klein" href="/kontakt/">Termin anfragen</a>
<button class="burger" aria-expanded="false" aria-controls="menue"><span class="nur-sr">Menü</span><i></i><i></i></button>
</header>
<main id="inhalt">
{inhalt}
</main>
<footer class="fuss">
<div class="fuss-innen">
<div class="fuss-marke">{logo()}<p>Kälte-, Klima- und Lüftungstechnik für Privat, Gewerbe und Industrie.</p></div>
<div><h2>Leistungen</h2>{''.join(f'<a href="/{l["slug"]}/">{l["name"]}</a>' for l in LEISTUNGEN)}<a href="/klimaanlage-aachen/">Klimaanlage in Aachen</a></div>
<div><h2>Unternehmen</h2><a href="/ueber-uns/">Über uns</a><a href="/galerie/">Referenzen</a><a href="/faqs-haeufige-kundenfragen/">Häufige Fragen</a><a href="/kontakt/">Kontakt</a></div>
<address><h2>Aix Clima International</h2><span>{STR}</span><span>{PLZ} {ORT}</span><a href="tel:{TEL_L}">{TEL}</a><a href="tel:{MOB_L}">{MOB}</a><a href="mailto:{MAIL}">{MAIL}</a></address>
</div>
<div class="fuss-recht"><a href="/impressum/">Impressum</a><a href="/datenschutzerklaerung/">Datenschutz</a><span class="entwurf">Gestaltungsentwurf von Bogus Consulting</span></div>
</footer>
<div class="daumen"><a href="tel:{TEL_L}">Anrufen</a><a href="{WA}" rel="noopener">WhatsApp</a><a class="rot" href="/kontakt/">Termin</a></div>
<script src="/assets/vendor/gsap.min.js" defer></script><script src="/assets/vendor/ScrollTrigger.min.js" defer></script>{skripte}
<script src="{v('js/seite.js')}" defer></script>
</body>
</html>
"""
    ziel = OUT / (url.strip("/") + "/index.html" if url not in ("/", "/404.html") else ("index.html" if url == "/" else "404.html")); ziel.parent.mkdir(parents=True, exist_ok=True); ziel.write_text(t)
    SEITEN.append(url); META.append((url, titel, desc))
SEITEN, META = [], []
def bild(p, alt, w, h, k="", lazy=True): return f'<img src="/assets/img/{p}" alt="{e(alt)}" width="{w}" height="{h}"{" loading=lazy decoding=async" if lazy else " fetchpriority=high"}{f" class={k}" if k else ""}>'
GAL = {g[0]: g for g in GALERIE}
def gal(n, k="", lazy=True): _, a, w, h = GAL[n]; return bild(f"galerie/{n}.webp", a, w, h, k, lazy)
def fragen(l): return '<div class="fragen">' + "".join(f"<details><summary>{e(q)}</summary><div><p>{e(a)}</p></div></details>" for q, a in l) + "</div>"
def formular():
    return f"""<form class="anfrage" id="anfrage" novalidate>
<fieldset><legend>Wo soll es kühler werden?</legend><div class="wahl">{''.join(f'<label><input type="radio" name="ort" value="{o}"{" checked" if i == 0 else ""}><span>{o}</span></label>' for i, o in enumerate(["Wohnung", "Haus", "Büro oder Praxis", "Betrieb oder Halle"]))}</div></fieldset>
<fieldset><legend>Worum geht es?</legend><div class="wahl">{''.join(f'<label><input type="radio" name="thema" value="{o}"{" checked" if i == 0 else ""}><span>{o}</span></label>' for i, o in enumerate(["Neue Klimaanlage", "Wartung", "Reparatur", "Kälte oder Lüftung"]))}</div></fieldset>
<div class="felder"><label>Name<input name="name" autocomplete="name" required></label><label>Telefon<input name="telefon" type="tel" autocomplete="tel" inputmode="tel" required></label><label>PLZ oder Ort<input name="plz" autocomplete="postal-code"></label></div>
<label>Was sollen wir wissen? <small>freiwillig</small><textarea name="text" rows="3"></textarea></label>
<p class="meldung" role="alert" hidden></p>
<div class="reihe"><button class="knopf rot" type="submit" data-weg="wa">Per WhatsApp senden</button><button class="knopf linie" type="submit" data-weg="mail">Per E-Mail senden</button></div>
<p class="klein-text">Der Knopf öffnet WhatsApp oder Ihr E-Mail-Programm mit der fertigen Nachricht. Auf dieser Seite wird nichts gespeichert.</p>
</form>"""
def kontakt_band(h="Wie warm ist es bei Ihnen?", p="Erzählen Sie uns kurz, worum es geht. Wir melden uns und vereinbaren einen Termin vor Ort, kostenlos und unverbindlich."):
    return f"""<section class="abend weit" data-ton="dunkel" id="kontakt">
<div class="abend-bild">{bild('abend.webp', 'Eisberg im letzten Abendlicht', 2400, 1350)}</div>
<div class="abend-innen"><h2 class="abend-kopf">{h}</h2><div class="abend-text"><p>{p}</p>
<dl class="direkt"><div><dt>Telefon</dt><dd><a href="tel:{TEL_L}">{TEL}</a></dd></div><div><dt>Notfall und WhatsApp</dt><dd><a href="tel:{MOB_L}">{MOB}</a></dd></div><div><dt>E-Mail</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd></div><div><dt>Geöffnet</dt><dd>Mo bis Fr 7 bis 17 Uhr, Sa 7 bis 14 Uhr</dd></div></dl></div>{formular()}</div></section>"""

# ---------------------------------------------------------------- Startseite
KANTE = (HIER / "gen/kante.svg").read_text()
K = json.loads((HIER / "gen/karte.json").read_text())
def karte():
    pts = ""
    for n, (x, y) in K["punkte"].items():
        haupt = n in ("Herzogenrath", "Aachen"); links = n in ("Aachen",)
        pts += f'<g class="ort{" haupt" if haupt else ""}" transform="translate({x} {y})"><circle r="{9 if haupt else 5}"/><text x="{-20 if links else (20 if haupt else 14)}" y="{-14 if n == 'Alsdorf' else 9 if haupt else 7}"{" text-anchor=end" if links else ""}>{n}</text></g>'
    return f'<svg class="karte" viewBox="0 0 1200 900" role="img" aria-label="Karte des Einsatzgebiets: {", ".join(o[0] for o in ORTE)}">{K["pfade"]}{pts}</svg>'
SCHOLLEN = "".join(f"""<a class="scholle s{i+1}" href="/{l['slug']}/">{bild(f'scholle-{i+1}.webp', '', 1400, 1015)}<span class="scholle-text"><strong>{l['name']}</strong><span>{l['kurz']}</span><em>Mehr zu {['Klimaanlagen', 'Kältetechnik', 'Lüftung', 'Wartung'][i]}</em></span></a>""" for i, l in enumerate(LEISTUNGEN))
P0 = PRODUKTE[0]
start = f"""
<div class="tauchgang" data-ton="hell">
<div class="buehne"><picture class="standbild"><source media="(max-width:760px)" srcset="/assets/img/hero-mobil.webp" width="780" height="1688"><img src="/assets/img/hero.webp" alt="Eisberg mit Eistor im Südpolarmeer, dahinter eine große Temperaturanzeige aus Eis" width="1920" height="1080" fetchpriority="high"></picture><canvas id="eis" aria-hidden="true"></canvas></div>
<section class="oben">
<div class="oben-titel"><h1><span class="gross">Draußen Hochsommer.<br>Drinnen Antarktis.</span> <span class="unter">Klimaanlagen und Kältetechnik für Aachen, Herzogenrath und Umgebung</span></h1>
<div class="reihe"><a class="knopf rot" href="#kontakt">Termin anfragen</a><a class="knopf tinte" href="tel:{TEL_L}">{TEL}</a></div></div>
<div class="regler"><label for="grad">Stellen Sie Ihre Temperatur ein</label><div class="regler-zeile"><button type="button" data-schritt="-1" aria-label="Kälter">&minus;</button><input id="grad" type="range" min="16" max="35" step="1" value="21" aria-valuetext="21 Grad"><button type="button" data-schritt="1" aria-label="Wärmer">+</button><output for="grad">21 °C</output></div></div>
</section>
<section class="unten" aria-labelledby="spitze">
<div class="tief t0"><h2 id="spitze">Das Gerät an der Wand ist nur die Spitze.</h2><p>Ob es im Sommer kühl und leise wird, entscheidet alles, was Sie später nicht mehr sehen.</p></div>
<ol class="tiefen">
<li class="tief"><h3>Termin vor Ort</h3><p>Wir sehen uns Ihre Räume an, bevor wir etwas empfehlen. In unserer Region ist das kostenlos und unverbindlich.</p></li>
<li class="tief"><h3>Planung</h3><p>Raumgröße, Sonnenseite, Leitungsweg, Platz für das Außengerät. Daraus ergibt sich, wie stark die Anlage sein muss.</p></li>
<li class="tief"><h3>Einbau</h3><p>Eine einfache Split-Anlage steht nach ein bis zwei Tagen. Kernbohrung und Kältemittelleitung sind dabei.</p></li>
<li class="tief"><h3>Wartung</h3><p>Einmal im Jahr reinigen, desinfizieren und prüfen wir die Anlage. So bleibt sie sparsam und riecht nicht.</p></li>
</ol></section>
</div>
<section class="see" data-ton="dunkel" aria-labelledby="see-h"><div class="see-kopf"><h2 id="see-h">Vier Fachgebiete, ein Ansprechpartner.</h2><p>Beratung, Planung, Einbau und Wartung kommen bei uns aus einer Hand.</p></div>
<div class="schollen">{SCHOLLEN}{''.join(f'<img class="treib k{i}" src="/assets/img/scholle-{5 + i % 2}.webp" alt="" width="900" height="652" loading="lazy">' for i in range(1, 17))}</div>{KANTE}</section>
<section class="still" data-ton="hell" aria-labelledby="still-h">
<div class="still-geraet">{bild('geraete/shorai-frei.webp', 'Schwarzes Wandgerät Toshiba Shorai Edge', 1458, 446)}<canvas id="luft" aria-hidden="true"></canvas></div>
<div class="still-innen"><div class="still-text"><h2 id="still-h">19 Dezibel. Leiser als raschelndes Laub.</h2><p>Die Shorai Edge von Toshiba kühlt mit 2,0 kW, erreicht A+++ und verteilt die Luft so, dass kein Zug entsteht. Bei uns bekommen Sie sie inklusive Montage.</p><a class="knopf linie" href="/{P0['slug']}/">Shorai Edge ansehen</a></div>
<ul class="pegel" aria-label="Lautstärke im Vergleich, Angaben von Toshiba"><li style="--p:19" class="an"><span>Shorai Edge im Leisebetrieb</span><b>19 dB(A)</b><svg viewBox="0 0 600 60" preserveAspectRatio="none" aria-hidden="true"><path/></svg></li><li style="--p:20"><span>Blätterrauschen</span><b>20 dB(A)</b><svg viewBox="0 0 600 60" preserveAspectRatio="none" aria-hidden="true"><path/></svg></li><li style="--p:30"><span>Leises Flüstern</span><b>30 dB(A)</b><svg viewBox="0 0 600 60" preserveAspectRatio="none" aria-hidden="true"><path/></svg></li><li style="--p:40"><span>Vogelzwitschern</span><b>40 dB(A)</b><svg viewBox="0 0 600 60" preserveAspectRatio="none" aria-hidden="true"><path/></svg></li></ul></div>
<div class="weitere"><h3>Weitere Geräte in unserem Programm</h3><ul>{''.join(f'<li><a href="/{p["slug"]}/"><strong>{p["name"]}</strong><span>{p["kurz"]}</span></a></li>' for p in PRODUKTE[1:])}</ul></div>
</section>
<section class="preise" data-ton="hell" aria-labelledby="preis-h"><div class="preise-bild">{bild("wand.webp", "", 1800, 1500)}</div><div class="preise-innen"><div class="preise-kopf"><h2 id="preis-h">Was eine Klimaanlage kostet</h2><p>Das sind Schätzpreise aus unserer Erfahrung. Den festen Preis bekommen Sie nach dem Termin vor Ort.</p></div>
<table><thead class="nur-sr"><tr><th>Art</th><th>Preis</th><th>Dauer</th></tr></thead><tbody>
<tr><th scope="row">Ein Raum<small>Split-Anlage mit Montage</small></th><td class="preis">2.500 bis 4.000 €</td><td>1 bis 2 Tage</td></tr>
<tr><th scope="row">Mehrere Räume<small>Multi-Split mit Montage</small></th><td class="preis">4.000 bis 8.000 €</td><td>3 bis 5 Tage</td></tr>
<tr><th scope="row">Wartung<small>klein, oder groß mit Prüfung</small></th><td class="preis">120 bis 300 €</td><td>einmal im Jahr</td></tr></tbody></table></div></section>
<section class="auftraege" data-ton="hell" aria-labelledby="auf-h"><div class="auf-kopf"><h2 id="auf-h">Aus unseren Aufträgen</h2><a class="textlink" href="/galerie/">Alle Bilder ansehen</a></div>
<div class="strecke" tabindex="0" role="region" aria-label="Bilder aus unseren Aufträgen">{''.join(f'<figure class="f{i % 4}">{gal(n)}<figcaption>{GAL[n][1]}</figcaption></figure>' for i, n in enumerate(['dach', 'flachdach', 'saal', 'lokal', 'backstein', 'tuerkis', 'ziegel', 'fassade']))}</div></section>
<section class="leute" data-ton="hell" aria-labelledby="leute-h"><div class="leute-bild">{gal('bus')}</div><div class="leute-text"><h2 id="leute-h">Sie erkennen uns am roten Bus.</h2><p>Aix Clima International ist der Fachbetrieb von A. Ghattas in Herzogenrath. Mit über zehn Mitarbeitern haben wir mehr als 500 Einsätze für über 350 Kunden erledigt, vom Schlafzimmer bis zur Produktionshalle.</p><a class="textlink" href="/ueber-uns/">Das Team kennenlernen</a></div>
<div class="stimmen"><blockquote class="gross"><p>{STIMMEN[0][0]}</p><footer>{STIMMEN[0][1]}, {STIMMEN[0][2]}</footer></blockquote>{''.join(f'<blockquote><p>{t}</p><footer>{n}, {d}</footer></blockquote>' for t, n, d in STIMMEN[1:])}</div></section>
<section class="gebiet" data-ton="hell" aria-labelledby="geb-h"><div class="gebiet-text"><h2 id="geb-h">Von Herzogenrath aus in die ganze Städteregion</h2><p>Wir sind in {', '.join(o[0] for o in ORTE[:-1])} und {ORTE[-1][0]} unterwegs. Ihr Ort fehlt? Fragen Sie einfach nach.</p><a class="textlink" href="/klimaanlage-aachen/">Klimaanlagen in Aachen</a></div>{karte()}</section>
<section class="faq" data-ton="hell" aria-labelledby="faq-h"><h2 id="faq-h">Häufige Fragen</h2><div>{fragen([FAQ[0], FAQ[1], FAQ[5], FAQ[6], FAQ[2]])}<a class="textlink" href="/faqs-haeufige-kundenfragen/">Alle Fragen und Antworten</a></div></section>
{kontakt_band()}
"""
def kopfbild(h1, lead, b="wand", krume=None): 
    k = "".join(f'<a href="{u}">{n}</a>' for u, n in (krume or [("/", "Startseite")]))
    return f'<header class="titel" data-ton="dunkel"><div class="titel-bild">{bild(b + ".webp", "", 2200, 1100, lazy=False)}</div><div class="titel-text"><nav class="krumen" aria-label="Sie sind hier">{k}</nav><h1>{h1}</h1><p>{lead}</p></div></header>'

def bauen():
    seite("/", "Klimaanlagen Aachen & Herzogenrath | Aix Clima International", "Klimaanlage für Wohnung, Büro oder Betrieb: Beratung vor Ort, Einbau in 1 bis 2 Tagen, Wartung ab 120 €. Aix Clima aus Herzogenrath, auch im Notfall da.", start, [faqld([FAQ[0], FAQ[1], FAQ[5], FAQ[6], FAQ[2]])], "start",
      '<link rel="preload" as="image" href="/assets/img/hero.webp" media="(min-width:761px)"><link rel="preload" as="image" href="/assets/img/hero-mobil.webp" media="(max-width:760px)">\n',
      f'<script src="/assets/vendor/SplitText.min.js" defer></script><script src="{v("js/ice.js")}" defer></script>')
    for i, l in enumerate(LEISTUNGEN):
        u = f"/{l['slug']}/"; fq = {0: [FAQ[0], FAQ[1], FAQ[5], FAQ[6]], 1: [], 2: [], 3: [FAQ[2], FAQ[3], FAQ[7]]}[i]
        foto = [["dach", "backstein"], ["flachdach", "waermepumpe"], ["saal", "lokal"], ["wand", "zweige"]][i]
        inh = kopfbild(l["h1"], l["lead"], "wand" if i % 2 == 0 else "pano", [("/", "Startseite"), ("/service/", "Leistungen")])
        inh += '<div class="artikel" data-ton="hell"><div class="artikel-text">' + "".join(f"<section><h2>{a}</h2>{b}</section>" for a, b in l["abs"]) + '<p class="reihe"><a class="knopf rot" href="#kontakt">Termin anfragen</a></p></div>'
        inh += f'<aside class="artikel-bilder">{"".join(f"<figure>{gal(n)}<figcaption>{GAL[n][1]}</figcaption></figure>" for n in foto)}</aside></div>'
        if fq: inh += f'<section class="faq" data-ton="hell"><h2>Fragen dazu</h2>{fragen(fq)}</section>'
        seite(u, l["titel"], l["desc"], inh + kontakt_band(), [krumen([("/", "Startseite"), ("/service/", "Leistungen"), (u, l["name"])]), {"@type": "Service", "name": l["h1"], "serviceType": l["name"], "description": l["desc"], "url": BASIS + u, "provider": {"@id": BASIS + "/#firma"}, "areaServed": [o[0] for o in ORTE]}] + ([faqld(fq)] if fq else []))
    inh = kopfbild("Leistungen rund um Klima, Kälte und Lüftung", "Ein Team plant, baut ein und wartet. Sie haben für alles denselben Ansprechpartner.", "pano") + f'<section class="see flach" data-ton="dunkel"><div class="schollen">{SCHOLLEN}</div></section>'
    seite("/service/", "Klima-, Kälte- und Lüftungstechnik in Aachen | Aix Clima", "Klimaanlagen, Kältetechnik, Lüftung und Wartung aus einer Hand. Für Privat, Gewerbe und Industrie in Aachen, Herzogenrath und Umgebung.", inh + kontakt_band(), [krumen([("/", "Startseite"), ("/service/", "Leistungen")])])
    for i, p in enumerate(PRODUKTE):
        u = f"/{p['slug']}/"; andere = [q for q in PRODUKTE if q is not p][:5]
        inh = f"""<div class="geraet" data-ton="hell"><nav class="krumen" aria-label="Sie sind hier"><a href="/">Startseite</a><a href="/klimaanlagen/">Klimaanlagen</a></nav><div class="geraet-kopf"><div class="geraet-bild">{bild(f'geraete/{p["bilder"][0]}.webp', p['name'], 800, 800, lazy=False)}</div><div><h1>{p['name']}</h1><p class="lead">{p['kurz']}</p><ul>{''.join(f'<li>{x}</li>' for x in p['punkte'])}</ul><p class="lief">{p['lief']} Preis auf Anfrage.</p><div class="reihe"><a class="knopf rot" href="#kontakt">Preis anfragen</a><a class="knopf linie" href="tel:{TEL_L}">{TEL}</a></div></div></div>
<div class="geraet-daten"><table><caption>Technische Daten</caption><tr><th scope="row">Bauart</th><td>{p['typ']}</td></tr><tr><th scope="row">Innengerät</th><td>{p['innen']}</td></tr><tr><th scope="row">Außengerät</th><td>{p['aussen']}</td></tr><tr><th scope="row">Kältemittel</th><td>R32</td></tr></table><div class="geraet-zusatz">{''.join(bild(f'geraete/{b}.webp', f'{p["name"]}: {a}', 800, 800) for b, a in zip(p['bilder'][1:], ['Außengerät', 'Fernbedienung']))}</div></div>
<div class="weitere"><h2>Andere Geräte</h2><ul>{''.join(f'<li><a href="/{q["slug"]}/"><strong>{q["name"]}</strong><span>{q["kurz"]}</span></a></li>' for q in andere)}</ul></div></div>"""
        t = f"{p['name']} mit Montage in Aachen | Aix Clima"
        seite(u, t, f"{p['name']}: {p['kurz']} Beratung und Einbau durch Aix Clima in Aachen, Herzogenrath und Umgebung."[:158], inh + kontakt_band("Passt das Gerät zu Ihrem Raum?", "Schreiben Sie uns kurz, wie groß der Raum ist. Wir sagen Ihnen, ob die Leistung reicht und was der Einbau kostet."), [krumen([("/", "Startseite"), ("/klimaanlagen/", "Klimaanlagen"), (u, p["name"])])], "hell")
    inh = kopfbild("Klimaanlage in Aachen einbauen lassen", "Kessellage, dichte Altbauten, warme Dachgeschosse: In Aachen staut sich die Hitze. Wir kommen aus Herzogenrath und sind schnell bei Ihnen.", "pano", [("/", "Startseite"), ("/klimaanlagen/", "Klimaanlagen")])
    aq = [("Darf ich in einem Aachener Altbau eine Klimaanlage einbauen?", "Oft ja. Wichtig ist, wo das Außengerät hängt. An denkmalgeschützten Fassaden und in Eigentümergemeinschaften braucht es vorher eine Zustimmung. Wir suchen beim Termin nach einem Platz, der möglichst wenig stört, zum Beispiel im Hof oder auf dem Dach."), ("Was kostet eine Klimaanlage in Aachen?", FAQ[0][1]), ("Wie schnell ist die Anlage eingebaut?", FAQ[1][1])]
    inh += f"""<div class="artikel" data-ton="hell"><div class="artikel-text"><section><h2>Warum es in Aachen oft wärmer bleibt</h2><p>Die Innenstadt liegt in einem Talkessel. An windstillen Sommertagen zieht die Wärme dort nachts nur langsam ab, und Dachgeschosse kühlen kaum aus. Eine Split-Anlage hält Schlafzimmer und Büro trotzdem auf der Temperatur, die Sie einstellen.</p></section>
<section><h2>Altbau, Neubau, Büro</h2><p>Im Altbau zählt vor allem der Leitungsweg. Wir führen Leitungen möglichst kurz und in weißen Kanälen, die zur Wand passen. Im Dachgeschoss sitzt das Innengerät meist am Giebel, das Außengerät auf dem Dach oder an der Hofseite. Für Büros und Praxen planen wir Multi-Split- oder VRV-Anlagen mit Kassetten in der Decke.</p></section>
<section><h2>Preise für Aachen</h2><table><caption>Schätzpreise aus unserer Erfahrung, inklusive Montage</caption><tr><th scope="row">Ein Raum</th><td>2.500 bis 4.000 €</td></tr><tr><th scope="row">Mehrere Räume</th><td>4.000 bis 8.000 €</td></tr><tr><th scope="row">Wartung</th><td>120 bis 300 €</td></tr></table></section>
<section><h2>Auch in der Nachbarschaft</h2><p>Wir arbeiten in allen Aachener Bezirken und in {', '.join(o[0] for o in ORTE if o[0] != 'Aachen')}.</p></section><p class="reihe"><a class="knopf rot" href="#kontakt">Termin in Aachen anfragen</a></p></div>
<aside class="artikel-bilder">{''.join(f'<figure>{gal(n)}<figcaption>{GAL[n][1]}</figcaption></figure>' for n in ('flachdach', 'dach'))}</aside></div><section class="faq" data-ton="hell"><h2>Fragen aus Aachen</h2>{fragen(aq)}</section>"""
    seite("/klimaanlage-aachen/", "Klimaanlage Aachen: Einbau, Preise, Beratung | Aix Clima", "Klimaanlage in Aachen einbauen lassen: ein Raum ab 2.500 € inkl. Montage, fertig in 1 bis 2 Tagen. Kostenloser Termin vor Ort mit Aix Clima.", inh + kontakt_band(), [krumen([("/", "Startseite"), ("/klimaanlagen/", "Klimaanlagen"), ("/klimaanlage-aachen/", "Klimaanlage Aachen")]), faqld(aq), {"@type": "Service", "name": "Klimaanlage in Aachen einbauen", "serviceType": "Klimaanlage", "provider": {"@id": BASIS + "/#firma"}, "areaServed": {"@type": "City", "name": "Aachen"}}])
    inh = kopfbild("Über Aix Clima", "Ein Fachbetrieb aus Herzogenrath für Kälte, Klima und Lüftung.", "pano") + f"""<div class="artikel ueber" data-ton="hell"><div class="artikel-text"><section><h2>Wer zu Ihnen kommt</h2><p>Hinter Aix Clima International stehen A. Ghattas und ein Team von über zehn Mitarbeitern. Wir haben vorher mehrere Kälte- und Klimafachbetriebe geführt und bringen diese Erfahrung in jeden Auftrag mit.</p></section><section><h2>Wie wir arbeiten</h2><p>Zuverlässigkeit und Vertrauen sind die Grundlage. Wir sagen Ihnen vorher, was sinnvoll ist und was es kostet, kommen pünktlich und räumen hinterher auf. Schmale Abläufe im Betrieb halten die Preise vernünftig.</p></section><section><h2>Welche Geräte wir einbauen</h2><p>Wir bieten nur Geräte bekannter Hersteller mit umfassender Gewährleistung an, zum Beispiel von Samsung und Toshiba. Von der Mono-Split-Anlage fürs Schlafzimmer bis zum VRV-System für ein ganzes Gebäude.</p></section></div>
<aside class="artikel-bilder"><figure>{bild('team.webp', 'Drei Männer aus dem Team von Aix Clima', 665, 384)}<figcaption>Das Team von Aix Clima</figcaption></figure><figure>{gal('bus')}<figcaption>{GAL['bus'][1]}</figcaption></figure></aside></div>
<section class="leute nur-stimmen" data-ton="hell"><div class="stimmen"><blockquote class="gross"><p>{STIMMEN[0][0]}</p><footer>{STIMMEN[0][1]}, {STIMMEN[0][2]}</footer></blockquote>{''.join(f'<blockquote><p>{t}</p><footer>{n}, {d}</footer></blockquote>' for t, n, d in STIMMEN[1:])}</div></section>"""
    seite("/ueber-uns/", "Über uns: Klima-Fachbetrieb aus Herzogenrath | Aix Clima", "Aix Clima International aus Herzogenrath: über zehn Mitarbeiter, mehr als 350 Kunden, über 500 Einsätze in Klima-, Kälte- und Lüftungstechnik.", inh + kontakt_band(), [krumen([("/", "Startseite"), ("/ueber-uns/", "Über uns")])])
    inh = kopfbild("Referenzen", "Anlagen, die wir in der Region eingebaut haben.", "wand") + '<div class="galerie" data-ton="hell">' + "".join(f"<figure>{gal(g[0])}<figcaption>{g[1]}</figcaption></figure>" for g in GALERIE) + "</div>"
    seite("/galerie/", "Referenzen: Klimaanlagen in Aachen & Umgebung | Aix Clima", "Bilder eingebauter Klimaanlagen aus der Region Aachen: Dachgeschoss, Büro, Lokal, Saal und Flachdach. Montiert von Aix Clima aus Herzogenrath.", inh + kontakt_band(), [krumen([("/", "Startseite"), ("/galerie/", "Referenzen")])])
    inh = kopfbild("Häufige Fragen zu Klimaanlagen", "Kosten, Dauer, Wartung und Genehmigung. Fehlt etwas, rufen Sie uns an.", "wand") + f'<section class="faq breit" data-ton="hell">{fragen(FAQ)}</section>'
    seite("/faqs-haeufige-kundenfragen/", "Klimaanlage: Kosten, Wartung, Genehmigung | Aix Clima", "Was kostet eine Klimaanlage mit Einbau? Wie oft warten? Braucht man eine Genehmigung? Antworten vom Fachbetrieb aus Herzogenrath.", inh + kontakt_band(), [krumen([("/", "Startseite"), ("/faqs-haeufige-kundenfragen/", "Häufige Fragen")]), faqld(FAQ)])
    inh = kontakt_band().replace('class="abend weit"', 'class="abend allein"').replace('<h2 class="abend-kopf">Wie warm ist es bei Ihnen?</h2>', '<h1 class="abend-kopf">Wie warm ist es bei Ihnen?</h1>').replace("loading=lazy decoding=async", "fetchpriority=high", 1).replace("</dl></div><form", f"<div><dt>Adresse</dt><dd>{STR}, {PLZ} {ORT}</dd></div></dl></div><form")
    seite("/kontakt/", "Kontakt und Notfallnummer | Aix Clima Herzogenrath", f"Aix Clima International, {STR}, {PLZ} {ORT}. Telefon {TEL}, Notfall und WhatsApp {MOB}. Mo bis Fr 7 bis 17, Sa 7 bis 14 Uhr.", inh, [krumen([("/", "Startseite"), ("/kontakt/", "Kontakt")])])
    inh = f"""<div class="recht" data-ton="hell"><h1>Impressum</h1><h2>Anbieter</h2><p>Aix Clima International<br>Geschäftsführer: A. Ghattas<br>{STR}<br>{PLZ} {ORT}</p><p>Telefon: <a href="tel:{TEL_L}">{TEL}</a><br>Mobil: <a href="tel:{MOB_L}">{MOB}</a><br>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p><p>USt-IdNr.: DE 358472184</p><p class="hinweis">Diese Seite ist ein Gestaltungsentwurf. Das vollständige Impressum wird vor der Veröffentlichung vom Betreiber geprüft und ergänzt, zum Beispiel um Rechtsform, Registereintrag und zuständige Kammer.</p></div>"""
    seite("/impressum/", "Impressum | Aix Clima International", "Impressum von Aix Clima International, Humboldtstraße 28, 52134 Herzogenrath.", inh, [], "hell")
    inh = f"""<div class="recht" data-ton="hell"><h1>Datenschutz</h1><p class="hinweis">Diese Seite ist ein Gestaltungsentwurf. Die endgültige Datenschutzerklärung wird vor der Veröffentlichung rechtlich geprüft.</p><h2>Was auf dieser Seite passiert</h2><p>Diese Website setzt keine Cookies und bindet keine Dienste zur Auswertung oder Werbung ein. Schriften und Skripte liegen auf dem eigenen Server.</p><h2>Hosting</h2><p>Der Entwurf wird bei Vercel gehostet. Beim Aufruf verarbeitet der Anbieter technisch nötige Daten wie IP-Adresse, Zeitpunkt und aufgerufene Seite.</p><h2>Anfragen</h2><p>Das Formular speichert nichts. Es öffnet WhatsApp oder Ihr E-Mail-Programm mit einer vorbereiteten Nachricht. Erst wenn Sie dort auf Senden tippen, erreicht sie Aix Clima. Für WhatsApp gelten die Datenschutzhinweise von WhatsApp.</p><h2>Verantwortlich</h2><p>Aix Clima International, {STR}, {PLZ} {ORT}, <a href="mailto:{MAIL}">{MAIL}</a></p></div>"""
    seite("/datenschutzerklaerung/", "Datenschutz | Aix Clima International", "Datenschutzhinweise von Aix Clima International. Diese Website verwendet keine Cookies.", inh, [], "hell")
    inh = kopfbild("Hier ist nur Schnee.", "Die Seite gibt es nicht oder nicht mehr.", "pano") + '<div class="recht" data-ton="hell"><p class="reihe"><a class="knopf rot" href="/">Zur Startseite</a><a class="knopf linie" href="/kontakt/">Kontakt</a></p></div>'
    seite("/404.html", "Seite nicht gefunden | Aix Clima International", "Diese Seite gibt es nicht.", inh)
    urls = [u for u in SEITEN if u not in ("/404.html", "/impressum/", "/datenschutzerklaerung/")]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASIS}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASIS}/sitemap.xml\n")
    WEG = [("/cookie-richtlinie-eu/", "/datenschutzerklaerung/"), ("/2023/:pfad*", "/"), ("/2022/:pfad*", "/"), ("/category/:pfad*", "/"), ("/author/:pfad*", "/ueber-uns/"), ("/wp-sitemap.xml", "/sitemap.xml")]
    kopf = [{"key": "X-Content-Type-Options", "value": "nosniff"}, {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"}] + ([{"key": "X-Robots-Tag", "value": "noindex, nofollow"}] if ENTWURF else [])
    (OUT / "vercel.json").write_text(json.dumps({"trailingSlash": True, "redirects": [{"source": a.rstrip("/") if ":" not in a else a, "destination": b, "permanent": not ENTWURF} for a, b in WEG], "headers": [{"source": "/(.*)", "headers": kopf}, {"source": "/assets/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=604800"}]}]}, indent=1))
    for u, t, d in META: print(f"{len(t):3} {len(d):3}  {u}" + ("   <-- Titel/Beschreibung zu lang" if len(t) > 62 or len(d) > 160 else ""))
if __name__ == "__main__": bauen()
