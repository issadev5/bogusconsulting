#!/usr/bin/env python3
"""Baut die Website nach ../public. Aufruf: python3 build.py   (ENTWURF=0 fuer den Livegang: indexierbar)"""
import json, os, re, html, hashlib
from pathlib import Path
from daten import *
from orte import ORTSSEITEN, AUFTRAEGE, IMMER
HIER = Path(__file__).parent; OUT = HIER.parent / "public"; ENTWURF = os.environ.get("ENTWURF", "1") == "1"
e = html.escape
LOGO = re.search(r'<path.*</svg>', (HIER / "gen/logo.svg").read_text(), re.S).group(0)[:-6]
def logo(k=""): return f'<svg class="logo {k}" viewBox="0 0 526 138" role="img" aria-label="Aix Clima International"><use href="#logo"/></svg>'
SPRITE = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="logo" viewBox="0 0 526 138">{LOGO}</symbol></svg>'
def v(p): return f"/assets/{p}?v=" + hashlib.md5((OUT / "assets" / p).read_bytes()).hexdigest()[:8]
NAV = [("/klimaanlagen/", "Klimaanlagen"), ("/service/", "Leistungen"), ("/galerie/", "Referenzen"), ("/ueber-uns/", "Über uns"), ("/faqs-haeufige-kundenfragen/", "Fragen")]
WA = "https://wa.me/491739225342"
# Leiste ganz oben. Vor dem Livegang Zahl und Note mit dem Profil abgleichen (Stand 30.12.2026: 4,7 bei 12 Bewertungen)
LOB = dict(note="4,7", anteil=94, zahl=12, wo="MyHammer", url="https://www.my-hammer.de/auftragnehmer/aix-clima-international-gmbh/bewertungen")
def sterne(p=100): return f'<span class="sterne" style="--s:{p}%" aria-hidden="true"></span>'
LEISTE = f"""<div class="leiste"><a href="{LOB['url']}" target="_blank" rel="noopener nofollow">{sterne(LOB['anteil'])}<span><b>{LOB['note']} von 5</b><i> bei {LOB['wo']}, {LOB['zahl']} Bewertungen</i></span></a><span>Über 350 Kunden</span><span class="ab-m">Beratung bei Ihnen vor Ort kostenlos</span><a class="ab-l rechts" href="tel:{MOB_L}">Notfall: {MOB}</a></div>"""
LADER = '<div class="lader" aria-hidden="true"><div><svg viewBox="0 0 526 138"><use href="#logo"/></svg><svg class="kalt" viewBox="0 0 526 138"><use href="#logo"/></svg></div></div>'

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
<meta name="theme-color" content="{'#d9e4e9' if klasse == 'start' else '#e8f1f5'}">
<link rel="icon" href="/assets/img/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/img/icon-180.png">
<link rel="preload" href="/assets/fonts/mona-sans.woff2" as="font" type="font/woff2" crossorigin>
{kopf}<link rel="stylesheet" href="{v('css/stil.css')}">
<script>(function(r){{r.add('js');try{{if(sessionStorage.wechsel){{r.add('wechsel');sessionStorage.removeItem('wechsel')}}}}catch(e){{}}}})(document.documentElement.classList)</script>
<script type="speculationrules">{{"prefetch":[{{"where":{{"href_matches":"/*"}},"eagerness":"moderate"}}]}}</script>
<script type="application/ld+json">{graph}</script>
</head>
<body class="{klasse}">
{SPRITE}
{LADER}
<a class="sprung" href="#inhalt">Zum Inhalt springen</a>
{LEISTE}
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
<div><h2>Leistungen</h2>{''.join(f'<a href="/{l["slug"]}/">{l["name"]}</a>' for l in LEISTUNGEN)}</div>
<div><h2>Unternehmen</h2><a href="/ueber-uns/">Über uns</a><a href="/galerie/">Referenzen</a><a href="/faqs-haeufige-kundenfragen/">Häufige Fragen</a><a href="/kontakt/">Kontakt</a></div>
<address><h2>Aix Clima International</h2><span>{STR}</span><span>{PLZ} {ORT}</span><a href="tel:{TEL_L}">{TEL}</a><a href="tel:{MOB_L}">{MOB}</a><a href="mailto:{MAIL}">{MAIL}</a></address>
</div>
<nav class="fuss-orte" aria-label="Klimaanlagen nach Ort"><span>Klimaanlage in</span>{''.join(f'<a href="{u}">{n}</a>' for n, u in ORT_URL.items())}</nav>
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
def bild(p, alt, w, h, k="", lazy=True): return f'<img src="/assets/img/{p}" alt="{e(alt)}" width="{w}" height="{h}"{" loading=lazy decoding=async fetchpriority=low" if lazy else " fetchpriority=high"}{f" class={k}" if k else ""}>'
GAL = {g[0]: g for g in GALERIE}
def gal(n, k="", lazy=True): _, a, w, h = GAL[n]; return bild(f"galerie/{n}.webp", a, w, h, k, lazy)
# Ortsseiten: beim Livegang nur mit echtem Auftrag, siehe orte.py
ORTE_AN = [o for o in ORTSSEITEN if ENTWURF or o["slug"] in AUFTRAEGE or o["slug"] in IMMER]
ORT_URL = {o["name"]: f"/klimaanlage-{o['slug']}/" for o in ORTE_AN}
def ortlink(n): return f'<a href="{ORT_URL[n]}">{n}</a>' if n in ORT_URL else n
def fragen(l): return '<div class="fragen">' + "".join(f"<details><summary>{e(q)}</summary><div><p>{e(a)}</p></div></details>" for q, a in l) + "</div>"
def formular(ort=""):
    return f"""<form class="anfrage" id="anfrage" novalidate>
<fieldset><legend>Wo soll es kühler werden?</legend><div class="wahl">{''.join(f'<label><input type="radio" name="ort" value="{o}"{" checked" if i == 0 else ""}><span>{o}</span></label>' for i, o in enumerate(["Wohnung", "Haus", "Büro oder Praxis", "Betrieb oder Halle"]))}</div></fieldset>
<fieldset><legend>Worum geht es?</legend><div class="wahl">{''.join(f'<label><input type="radio" name="thema" value="{o}"{" checked" if i == 0 else ""}><span>{o}</span></label>' for i, o in enumerate(["Neue Klimaanlage", "Wartung", "Reparatur", "Kälte oder Lüftung"]))}</div></fieldset>
<div class="felder"><label>Name<input name="name" autocomplete="name" required></label><label>Telefon<input name="telefon" type="tel" autocomplete="tel" inputmode="tel" required></label><label>PLZ oder Ort<input name="plz" autocomplete="postal-code"{f' value="{ort}"' if ort else ""}></label></div>
<label>Was sollen wir wissen? <small>freiwillig</small><textarea name="text" rows="3"></textarea></label>
<p class="meldung" role="alert" hidden></p>
<div class="reihe"><button class="knopf rot" type="submit" data-weg="wa">Per WhatsApp senden</button><button class="knopf linie" type="submit" data-weg="mail">Per E-Mail senden</button></div>
<p class="klein-text">Der Knopf öffnet WhatsApp oder Ihr E-Mail-Programm mit der fertigen Nachricht. Auf dieser Seite wird nichts gespeichert.</p>
</form>"""
def kontakt_band(h="Zu warm bei Ihnen?", p="Schreiben Sie uns kurz oder rufen Sie an. Wir kommen vorbei und sehen uns alles an. In unserer Region ist das kostenlos und unverbindlich.", ort=""):
    return f"""<section class="abend weit" data-ton="dunkel" id="kontakt">
<div class="abend-bild"><picture><source media="(min-width:2700px)" srcset="/assets/img/abend-weit.webp" width="3840" height="960">{bild('abend.webp', 'Eisberg im letzten Abendlicht', 2400, 1350)}</picture></div>
<div class="abend-innen"><h2 class="abend-kopf">{h}</h2><div class="abend-text"><p>{p}</p>
<dl class="direkt"><div><dt>Telefon</dt><dd><a href="tel:{TEL_L}">{TEL}</a></dd></div><div><dt>Notfall und WhatsApp</dt><dd><a href="tel:{MOB_L}">{MOB}</a></dd></div><div><dt>E-Mail</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd></div><div><dt>Geöffnet</dt><dd>Mo bis Fr 7 bis 17 Uhr, Sa 7 bis 14 Uhr</dd></div></dl></div>{formular(ort)}</div></section>"""

# ---------------------------------------------------------------- Startseite
K = json.loads((HIER / "gen/karte.json").read_text())
def karte(ziel=""):
    pts = ""; hx, hy = K["punkte"]["Herzogenrath"]
    for n, (x, y) in K["punkte"].items():
        haupt = n in ("Herzogenrath", ziel or "Aachen"); links = n in ("Aachen", "Herzogenrath") or (n == "Würselen" and ziel == "Stolberg")
        pts += f'<g class="ort{" haupt" if haupt else ""}" transform="translate({x} {y})"><circle r="{9 if haupt else 5}"/><text x="{-20 if links else (20 if haupt else 14)}" y="{-14 if n == 'Alsdorf' else 9 if haupt else 7}"{" text-anchor=end" if links else ""}>{n}</text></g>'
        if n in ORT_URL and n != ziel: pts = re.sub(r'(<g class="ort[^>]*>(?:(?!<g).)*</g>)$', lambda m: f'<a href="{ORT_URL[n]}">{m.group(1)}</a>', pts)
    if ziel and ziel != "Herzogenrath":  # Weg vom Betrieb zum Ort, leicht gebogen
        zx, zy = K["punkte"][ziel]; dx, dy = zx - hx, zy - hy; pts = f'<path class="weg" pathLength="1" d="M{hx} {hy}Q{hx + dx / 2 + dy * .16:.0f} {hy + dy / 2 - dx * .16:.0f} {zx} {zy}"/>' + pts
    return f'<svg class="karte" viewBox="0 0 1200 900" role="group" aria-label="Karte des Einsatzgebiets: {", ".join(o[0] for o in ORTE)}">{K["pfade"]}{pts}</svg>'
SCHOLLEN = "".join(f"""<a class="scholle s{i+1}" href="/{l['slug']}/">{bild(f'scholle-{i+1}.webp', '', 1400, 1015)}<span class="scholle-text"><strong>{l['name']}</strong><span>{l['kurz']}</span><em>Mehr zu {['Klimaanlagen', 'Kältetechnik', 'Lüftung', 'Wartung'][i]}</em></span></a>""" for i, l in enumerate(LEISTUNGEN))
P0 = PRODUKTE[0]
TEILE = "".join(f'<li style="--i:{i}"><img src="/assets/img/geraete/teil-{b}.webp" alt="{a}" width="1120" height="794" loading="lazy" decoding="async"><h3>{h}</h3><p>{t}</p></li>' for i, (b, a, h, t) in enumerate([
  ("front", "Front mit Luftklappe", "Kein kalter Zug", "Die Klappe lenkt die kühle Luft über Sie hinweg. Es wird frisch, ohne dass es Ihnen in den Nacken bläst."),
  ("filter", "Filter", "Saubere Luft", "Die Filter fangen Staub auf. In der Shorai Edge halten sie auch Feinstaub zurück."),
  ("tauscher", "Wärmetauscher", "Kühlt und heizt", "Im Sommer holt das Gerät die Wärme aus dem Raum. Im Winter heizt es, auch bei minus 15 Grad draußen."),
  ("luefter", "Lüfterwalze", "Leise und sparsam", "Der Lüfter dreht nur so schnell wie nötig. Die Shorai Edge schafft so A+++."),
  ("wand", "Rückwand mit Steuerung", "Per App steuern", "Auf dem Heimweg einschalten, und zu Hause ist es schon kühl. Das geht bei allen Geräten mit WLAN.")]))
def auftakt(gross, unter, ort=""):
    a = f"-{ort}" if ort and ort != "aachen" else ""
    return f"""
<section class="zimmer" data-ton="hell">
<div class="szene" aria-hidden="true">
<div class="aussen"><picture><source media="(max-aspect-ratio:1/1)" srcset="/assets/img/aussen-hoch{a}.webp"><img src="/assets/img/aussen{a}.webp" alt="" width="1100" height="1180" fetchpriority="high"></picture><canvas id="hitze"></canvas></div>
<div class="heiss"><picture><source media="(max-aspect-ratio:1/1)" srcset="/assets/img/zimmer-heiss-hoch.webp" width="936" height="1890"><source media="(min-aspect-ratio:15/8)" srcset="/assets/img/zimmer-heiss-weit.webp" width="4320" height="1080"><img src="/assets/img/zimmer-heiss.webp" alt="" width="2240" height="1260"></picture><canvas class="mensch"></canvas></div>
<div class="kuehl"><picture><source media="(max-aspect-ratio:1/1)" srcset="/assets/img/zimmer-hoch.webp" width="936" height="1890"><source media="(min-aspect-ratio:15/8)" srcset="/assets/img/zimmer-weit.webp" width="4320" height="1080"><img src="/assets/img/zimmer.webp" alt="" width="2240" height="1260" fetchpriority="low"></picture><canvas class="mensch"></canvas></div>
<canvas id="brise"></canvas></div>
<div class="zimmer-text"><h1><span class="gross">{gross}</span> <span class="unter">{unter}</span></h1>
<div class="reihe"><a class="knopf rot" href="#kontakt">Termin anfragen</a><a class="knopf tinte" href="tel:{TEL_L}">{TEL}</a></div>
<blockquote class="lob">{sterne()}<p>Ein Fachmann, wie er im Buche steht.</p><footer>Roland über unsere Wartung</footer></blockquote></div>
<div class="schalter"><button type="button" role="switch" aria-checked="true" aria-labelledby="schalter-n"><i></i></button><span id="schalter-n">Klimaanlage</span><output>22 °C</output></div>
</section>"""
BELEGE = f"""<ul class="belege" aria-label="Aix Clima in Zahlen"><li><a href="{LOB['url']}" target="_blank" rel="noopener nofollow">{sterne(LOB['anteil'])}<b>{LOB['note']} von 5</b></a><span>aus {LOB['zahl']} Bewertungen bei {LOB['wo']}</span></li><li><b>Über 350 Kunden</b><span>und mehr als 500 Einsätze</span></li><li><b>Über zehn Leute</b><span>im Team, Sitz in Herzogenrath</span></li><li><b>Toshiba und Samsung</b><span>diese Geräte bauen wir ein</span></li></ul>"""
def preise(h="Was kostet eine Klimaanlage?"): return f"""<section class="preise" data-ton="hell" aria-labelledby="preis-h"><div class="preise-bild">{bild("wand.webp", "", 1800, 1500)}</div><div class="preise-innen"><div class="preise-kopf"><h2 id="preis-h">{h}</h2><p>Das sind Schätzpreise aus unserer Erfahrung, damit Sie planen können. Den genauen Preis bekommen Sie nach dem Termin bei Ihnen.</p></div>
<table><thead class="nur-sr"><tr><th>Art</th><th>Preis</th><th>Dauer</th></tr></thead><tbody>
<tr><th scope="row">Ein Raum<small>ein Gerät innen, eins außen, mit Einbau</small></th><td class="preis">2.500 bis 4.000 €</td><td>1 bis 2 Tage</td></tr>
<tr><th scope="row">Mehrere Räume<small>mehrere Geräte innen, eins außen, mit Einbau</small></th><td class="preis">4.000 bis 8.000 €</td><td>3 bis 5 Tage</td></tr>
<tr><th scope="row">Wartung<small>klein, oder groß mit Prüfung</small></th><td class="preis">120 bis 300 €</td><td>einmal im Jahr</td></tr></tbody></table></div></section>"""
start = f"""{auftakt("Draußen 34 Grad.<br>Drinnen schön kühl.", "Wir bauen Klimaanlagen in Aachen, Herzogenrath und Umgebung ein<i>. Für Wohnung, Büro und Betrieb</i>.")}
<section class="hallo" data-ton="hell" aria-labelledby="hallo-h">
{BELEGE}
<div class="hallo-kopf"><div><h2 id="hallo-h">Wir kümmern uns um die Kühle.</h2><p>Aix Clima ist ein Fachbetrieb aus Herzogenrath. Wir kommen zu Ihnen, sehen uns die Räume an und sagen Ihnen offen, was sinnvoll ist und was es kostet.</p></div>
<figure>{bild('team.webp', 'Drei Männer aus dem Team von Aix Clima', 665, 384)}</figure></div>
<ol class="ablauf"><li><h3>Termin bei Ihnen</h3><p>Wir schauen uns alles vor Ort an. In unserer Region ist das kostenlos und unverbindlich.</p></li><li><h3>Planung</h3><p>Wie groß ist der Raum, wo steht die Sonne, wo passt das Außengerät hin? Danach wissen Sie, welche Anlage Sie brauchen.</p></li><li><h3>Einbau</h3><p>Eine Anlage für einen Raum ist nach ein bis zwei Tagen fertig. Danach können Sie einschalten.</p></li><li><h3>Wartung</h3><p>Einmal im Jahr reinigen und prüfen wir das Gerät. So kühlt es gut und riecht nicht.</p></li></ol>
</section>
<section class="see" data-ton="hell" aria-labelledby="see-h"><div class="see-kopf"><h2 id="see-h">Das machen wir.</h2><p>Von der Beratung bis zur Wartung kommt alles aus einer Hand. Sie haben immer denselben Ansprechpartner.</p></div>
<div class="schollen">{SCHOLLEN}{''.join(f'<img class="treib k{i}" src="/assets/img/scholle-{5 + i % 2}.webp" alt="" width="900" height="652" loading="lazy">' for i in range(1, 17))}</div></section>
<section class="still" data-ton="hell" aria-labelledby="still-h">
<div class="still-geraet">{bild('geraete/shorai-frei.webp', 'Schwarzes Wandgerät Toshiba Shorai Edge', 1458, 446)}<canvas id="luft" aria-hidden="true"></canvas></div>
<div class="still-innen"><div class="still-text"><h2 id="still-h">So leise, dass Sie sie kaum hören.</h2><p>Im Leisebetrieb läuft die Shorai Edge von Toshiba mit 19 Dezibel. Das ist leiser als raschelndes Laub. Sie kühlt ohne Zugluft, braucht wenig Strom (A+++), und wir bauen sie Ihnen ein.</p><a class="knopf linie" href="/{P0['slug']}/">Shorai Edge ansehen</a></div>
<ul class="pegel" aria-label="Lautstärke im Vergleich, Angaben von Toshiba"><li style="--p:19" class="an"><span>Shorai Edge im Leisebetrieb</span><b>19 dB(A)</b><svg viewBox="0 0 600 60" preserveAspectRatio="none" aria-hidden="true"><path/></svg></li><li style="--p:20"><span>Blätterrauschen</span><b>20 dB(A)</b><svg viewBox="0 0 600 60" preserveAspectRatio="none" aria-hidden="true"><path/></svg></li><li style="--p:30"><span>Leises Flüstern</span><b>30 dB(A)</b><svg viewBox="0 0 600 60" preserveAspectRatio="none" aria-hidden="true"><path/></svg></li><li style="--p:40"><span>Vogelzwitschern</span><b>40 dB(A)</b><svg viewBox="0 0 600 60" preserveAspectRatio="none" aria-hidden="true"><path/></svg></li></ul></div>
<div class="darum"><div class="darum-kopf"><h2>Darum sind diese Geräte so gut.</h2><p>Wir bauen Klimaanlagen von Toshiba und Samsung ein. Das steckt drin, und das haben Sie davon.</p></div>
<ul class="teile">{TEILE}</ul><p class="klein-text">Vereinfachte Darstellung, Angaben der Hersteller. Welches Gerät was kann, steht auf der jeweiligen Geräteseite.</p></div>
<div class="weitere"><h3>Diese Geräte bauen wir auch ein</h3><ul>{''.join(f'<li><a href="/{p["slug"]}/"><strong>{p["name"]}</strong><span>{p["kurz"]}</span></a></li>' for p in PRODUKTE[1:])}</ul></div>
</section>
{preise()}
<section class="auftraege" data-ton="hell" aria-labelledby="auf-h"><div class="auf-kopf"><h2 id="auf-h">Hier ist es schon kühl.</h2><a class="textlink" href="/galerie/">Alle Bilder ansehen</a></div>
<div class="strecke" tabindex="0" role="region" aria-label="Bilder aus unseren Aufträgen">{''.join(f'<figure class="f{i % 4}">{gal(n)}<figcaption>{GAL[n][1]}</figcaption></figure>' for i, n in enumerate(['dach', 'flachdach', 'saal', 'lokal', 'backstein', 'tuerkis', 'ziegel', 'fassade']))}</div></section>
<section class="leute" data-ton="hell" aria-labelledby="leute-h"><div class="leute-bild">{gal('bus')}</div><div class="leute-text"><h2 id="leute-h">Sie erkennen uns am roten Bus.</h2><p>A. Ghattas führt den Betrieb in Herzogenrath, zum Team gehören über zehn Mitarbeiter. Zusammen waren wir schon bei mehr als 350 Kunden, vom Schlafzimmer bis zur Produktionshalle.</p><a class="textlink" href="/ueber-uns/">Das Team kennenlernen</a></div>
<div class="stimmen"><blockquote class="gross"><p>{STIMMEN[0][0]}</p><footer>{STIMMEN[0][1]}, {STIMMEN[0][2]}</footer></blockquote>{''.join(f'<blockquote><p>{t}</p><footer>{n}, {d}</footer></blockquote>' for t, n, d in STIMMEN[1:])}</div></section>
<section class="gebiet" data-ton="hell" aria-labelledby="geb-h"><div class="gebiet-text"><h2 id="geb-h">Wir sind ganz in Ihrer Nähe.</h2><p>Unser Betrieb sitzt in {ortlink('Herzogenrath')}. Von hier fahren wir nach {', '.join(ortlink(o[0]) for o in ORTE[:-1] if o[0] != 'Herzogenrath')} und {ortlink(ORTE[-1][0])}. Ihr Ort ist nicht dabei? Fragen Sie einfach nach.</p></div>{karte()}</section>
<section class="faq" data-ton="hell" aria-labelledby="faq-h"><h2 id="faq-h">Häufige Fragen</h2><div>{fragen([FAQ[0], FAQ[1], FAQ[5], FAQ[6], FAQ[2]])}<a class="textlink" href="/faqs-haeufige-kundenfragen/">Alle Fragen und Antworten</a></div></section>
{kontakt_band()}
"""
WEIT = '<picture><source media="(min-aspect-ratio:15/8)" srcset="/assets/img/zimmer-titel-weit.webp" width="2880" height="720">'


def kopfbild(h1, lead, b="wand", krume=None): 
    k = "".join(f'<a href="{u}">{n}</a>' for u, n in (krume or [("/", "Startseite")]))
    return f'<header class="titel{" raum" if b == "zimmer-breit" else ""}" data-ton="{"hell" if b == "zimmer-breit" else "dunkel"}"><div class="titel-bild">{WEIT if b == "zimmer-breit" else ""}{bild(b + ".webp", "", 2200, 1100, lazy=False)}{"</picture>" if b == "zimmer-breit" else ""}</div><div class="titel-text"><nav class="krumen" aria-label="Sie sind hier">{k}</nav><h1>{h1}</h1><p>{lead}</p></div></header>'

VORAB = '<link rel="preload" as="image" href="/assets/img/zimmer-heiss.webp" fetchpriority="high" media="(min-aspect-ratio:10001/10000) and (max-aspect-ratio:18749/10000)"><link rel="preload" as="image" href="/assets/img/zimmer-heiss-weit.webp" fetchpriority="high" media="(min-aspect-ratio:15/8)"><link rel="preload" as="image" href="/assets/img/zimmer-heiss-hoch.webp" fetchpriority="high" media="(max-aspect-ratio:1/1)">\n'
SPLIT = '<script src="/assets/vendor/SplitText.min.js" defer></script>'
def auftrag(o):
    a = AUFTRAEGE.get(o["slug"])
    if not a and not ENTWURF: return ""
    if a: links, text, werte = bild(f"auftraege/{a['foto']}", a["alt"], a["breite"], a["hoehe"]), a["text"], (a["ortsteil"], a["geraet"], a["dauer"])
    else: links, text, werte = f'<div class="platz"><span>Foto aus {o["name"]}</span></div>', f"Hier zeigen wir einen echten Auftrag aus {o['name']}. Dafür brauchen wir vom Betrieb ein Foto und die drei Angaben darunter.", ("folgt", "folgt", "folgt")
    return f"""<section class="auftrag{'' if a else ' offen-platz'}" data-ton="hell" aria-labelledby="auftrag-h"><figure>{links}</figure><div><h2 id="auftrag-h">Bei Ihren Nachbarn ist es schon kühl.</h2><p>{text}</p><dl>{''.join(f'<div><dt>{n}</dt><dd>{w}</dd></div>' for n, w in zip(("Ortsteil", "Gerät", "Einbau"), werte))}</dl>{'' if a else '<p class="klein-text">Platzhalter im Entwurf. Ohne Auftrag geht diese Seite nicht online.</p>' if o['slug'] not in IMMER else '<p class="klein-text">Platzhalter im Entwurf.</p>'}</div></section>"""
def ortsseite(o):
    n, u = o["name"], f"/klimaanlage-{o['slug']}/"; andere = [x for x in ORT_URL if x != n]
    figur = lambda g: f"<figure>{gal(g)}<figcaption>{GAL[g][1]}</figcaption></figure>"
    inh = auftakt(f"Klimaanlage in<br>{n}", f"<i class=\"vorweg\">Draußen 34 Grad, drinnen schön kühl. </i>{o['unter']}", o["slug"])
    inh += f"""<section class="hallo vor-ort" data-ton="hell" aria-labelledby="hallo-h">
{BELEGE}<div class="hallo-kopf"><div><h2 id="hallo-h">{o['h2']}</h2><p>{o['lead']}</p></div>{figur(o['foto'])}</div></section>
<div class="artikel vor-ort" data-ton="hell"><div class="artikel-text">{''.join(f'<section><h2>{a}</h2><p>{b}</p></section>' for a, b in o['abs'])}</div><aside class="artikel-bilder" aria-label="Beispiele aus unserer Arbeit">{''.join(figur(g) for g in o['fotos'])}<p class="klein-text">Beispiele aus unserer Arbeit</p></aside></div>
{auftrag(o)}
{preise(f'Was kostet eine Klimaanlage in {n}?')}
<section class="gebiet" data-ton="hell" aria-labelledby="geb-h"><div class="gebiet-text"><h2 id="geb-h">{'Wir sind schon da.' if o['slug'] == 'herzogenrath' else f'So kommen wir nach {n}.'}</h2><p>{o['weg']} Wir sind in allen Stadtteilen unterwegs:</p><ul class="stadtteile">{''.join(f'<li>{x}</li>' for x in o['teile'])}</ul>{f'<p class="nachbarn">Auch in {" und ".join(filter(None, [", ".join(map(ortlink, andere[:-1])), ortlink(andere[-1])]))}.</p>' if andere else ''}</div>{karte(n)}</section>
<section class="faq" data-ton="hell" aria-labelledby="faq-h"><h2 id="faq-h">Gut zu wissen in {n}</h2><div>{fragen(o['faq'])}<a class="textlink" href="/faqs-haeufige-kundenfragen/">Alle Fragen und Antworten</a></div></section>
{kontakt_band(*o['kontakt'], ort=n)}"""
    seite(u, o["titel"], o["desc"], inh, [krumen([("/", "Startseite"), ("/klimaanlagen/", "Klimaanlagen"), (u, f"Klimaanlage {n}")]), faqld(o["faq"]), {"@type": "Service", "name": f"Klimaanlage in {n} einbauen", "serviceType": "Klimaanlage", "url": BASIS + u, "provider": {"@id": BASIS + "/#firma"}, "areaServed": {"@type": "City", "name": n}}], "start", VORAB, SPLIT)

def bauen():
    seite("/", "Klimaanlagen Aachen & Herzogenrath | Aix Clima International", "Klimaanlage für Wohnung, Büro oder Betrieb: Beratung vor Ort, Einbau in 1 bis 2 Tagen, Wartung ab 120 €. Aix Clima aus Herzogenrath, auch im Notfall da.", start, [faqld([FAQ[0], FAQ[1], FAQ[5], FAQ[6], FAQ[2]])], "start",
      VORAB, SPLIT)
    for i, l in enumerate(LEISTUNGEN):
        u = f"/{l['slug']}/"; fq = {0: [FAQ[0], FAQ[1], FAQ[5], FAQ[6]], 1: [], 2: [], 3: [FAQ[2], FAQ[3], FAQ[7]]}[i]
        foto = [["dach", "backstein"], ["flachdach", "waermepumpe"], ["saal", "lokal"], ["wand", "zweige"]][i]
        inh = kopfbild(l["h1"], l["lead"], ["zimmer-breit", "wand", "pano", "zimmer-breit"][i], [("/", "Startseite"), ("/service/", "Leistungen")])
        inh += '<div class="artikel" data-ton="hell"><div class="artikel-text">' + "".join(f"<section><h2>{a}</h2>{b}</section>" for a, b in l["abs"]) + '<p class="reihe"><a class="knopf rot" href="#kontakt">Termin anfragen</a></p></div>'
        inh += f'<aside class="artikel-bilder">{"".join(f"<figure>{gal(n)}<figcaption>{GAL[n][1]}</figcaption></figure>" for n in foto)}</aside></div>'
        if fq: inh += f'<section class="faq" data-ton="hell"><h2>Fragen dazu</h2>{fragen(fq)}</section>'
        seite(u, l["titel"], l["desc"], inh + kontakt_band(), [krumen([("/", "Startseite"), ("/service/", "Leistungen"), (u, l["name"])]), {"@type": "Service", "name": l["h1"], "serviceType": l["name"], "description": l["desc"], "url": BASIS + u, "provider": {"@id": BASIS + "/#firma"}, "areaServed": [o[0] for o in ORTE]}] + ([faqld(fq)] if fq else []))
    inh = kopfbild("Leistungen rund um Klima, Kälte und Lüftung", "Wir planen, bauen ein und warten. Sie haben für alles denselben Ansprechpartner.", "pano") + f'<section class="see flach" data-ton="hell"><div class="schollen">{SCHOLLEN}</div></section>'
    seite("/service/", "Klima-, Kälte- und Lüftungstechnik in Aachen | Aix Clima", "Klimaanlagen, Kältetechnik, Lüftung und Wartung aus einer Hand. Für Privat, Gewerbe und Industrie in Aachen, Herzogenrath und Umgebung.", inh + kontakt_band(), [krumen([("/", "Startseite"), ("/service/", "Leistungen")])])
    for i, p in enumerate(PRODUKTE):
        u = f"/{p['slug']}/"; andere = [q for q in PRODUKTE if q is not p][:5]
        inh = f"""<div class="geraet" data-ton="hell"><nav class="krumen" aria-label="Sie sind hier"><a href="/">Startseite</a><a href="/klimaanlagen/">Klimaanlagen</a></nav><div class="geraet-kopf"><div class="geraet-bild">{bild(f'geraete/{p["bilder"][0]}.webp', p['name'], 800, 800, lazy=False)}</div><div><h1>{p['name']}</h1><p class="lead">{p['kurz']}</p><ul>{''.join(f'<li>{x}</li>' for x in p['punkte'])}</ul><p class="lief">{p['lief']} Preis auf Anfrage.</p><div class="reihe"><a class="knopf rot" href="#kontakt">Preis anfragen</a><a class="knopf linie" href="tel:{TEL_L}">{TEL}</a></div></div></div>
<div class="geraet-daten"><table><caption>Technische Daten</caption><tr><th scope="row">Bauart</th><td>{p['typ']}</td></tr><tr><th scope="row">Innengerät</th><td>{p['innen']}</td></tr><tr><th scope="row">Außengerät</th><td>{p['aussen']}</td></tr><tr><th scope="row">Kältemittel</th><td>R32</td></tr></table><div class="geraet-zusatz">{''.join(bild(f'geraete/{b}.webp', f'{p["name"]}: {a}', 800, 800) for b, a in zip(p['bilder'][1:], ['Außengerät', 'Fernbedienung']))}</div></div>
<div class="weitere"><h2>Andere Geräte</h2><ul>{''.join(f'<li><a href="/{q["slug"]}/"><strong>{q["name"]}</strong><span>{q["kurz"]}</span></a></li>' for q in andere)}</ul></div></div>"""
        t = f"{p['name']} mit Montage in Aachen | Aix Clima"
        seite(u, t, f"{p['name']}: {p['kurz']} Beratung und Einbau durch Aix Clima in Aachen, Herzogenrath und Umgebung."[:158], inh + kontakt_band("Passt das Gerät zu Ihrem Raum?", "Schreiben Sie uns kurz, wie groß der Raum ist. Wir sagen Ihnen, ob das Gerät reicht und was der Einbau kostet."), [krumen([("/", "Startseite"), ("/klimaanlagen/", "Klimaanlagen"), (u, p["name"])])], "hell")
    for o in ORTE_AN: ortsseite(o)
    for o in ORTSSEITEN:  # Entwurfsseite eines Ortes ohne Auftrag nicht mit veröffentlichen
        if o not in ORTE_AN: (OUT / f"klimaanlage-{o['slug']}/index.html").unlink(missing_ok=True)
    inh = kopfbild("Über Aix Clima", "Wir sind ein Fachbetrieb für Klima, Kälte und Lüftung aus Herzogenrath.", "zimmer-breit") + f"""<div class="artikel ueber" data-ton="hell"><div class="artikel-text"><section><h2>Wer zu Ihnen kommt</h2><p>Hinter Aix Clima International stehen A. Ghattas und ein Team von über zehn Mitarbeitern. Wir haben vorher mehrere Kälte- und Klimafachbetriebe geführt und bringen diese Erfahrung in jeden Auftrag mit.</p></section><section><h2>Wie wir arbeiten</h2><p>Uns ist wichtig, dass Sie sich auf uns verlassen können. Wir sagen Ihnen vorher, was sinnvoll ist und was es kostet, kommen pünktlich und räumen hinterher auf. Kurze Wege im Betrieb halten die Preise vernünftig.</p></section><section><h2>Welche Geräte wir einbauen</h2><p>Wir verbauen nur Geräte bekannter Hersteller mit umfassender Gewährleistung, zum Beispiel von Samsung und Toshiba. Das reicht vom einzelnen Gerät fürs Schlafzimmer bis zur Anlage für ein ganzes Gebäude.</p></section></div>
<aside class="artikel-bilder"><figure>{bild('team.webp', 'Drei Männer aus dem Team von Aix Clima', 665, 384)}<figcaption>Das Team von Aix Clima</figcaption></figure><figure>{gal('bus')}<figcaption>{GAL['bus'][1]}</figcaption></figure></aside></div>
<section class="leute nur-stimmen" data-ton="hell"><div class="stimmen"><blockquote class="gross"><p>{STIMMEN[0][0]}</p><footer>{STIMMEN[0][1]}, {STIMMEN[0][2]}</footer></blockquote>{''.join(f'<blockquote><p>{t}</p><footer>{n}, {d}</footer></blockquote>' for t, n, d in STIMMEN[1:])}</div></section>"""
    seite("/ueber-uns/", "Über uns: Klima-Fachbetrieb aus Herzogenrath | Aix Clima", "Aix Clima International aus Herzogenrath: über zehn Mitarbeiter, mehr als 350 Kunden, über 500 Einsätze in Klima-, Kälte- und Lüftungstechnik.", inh + kontakt_band(), [krumen([("/", "Startseite"), ("/ueber-uns/", "Über uns")])])
    inh = kopfbild("Referenzen", "Hier ist es schon kühl: Anlagen, die wir in der Region eingebaut haben.", "wand") + '<div class="galerie" data-ton="hell">' + "".join(f"<figure>{gal(g[0])}<figcaption>{g[1]}</figcaption></figure>" for g in GALERIE) + "</div>"
    seite("/galerie/", "Referenzen: Klimaanlagen in Aachen & Umgebung | Aix Clima", "Bilder eingebauter Klimaanlagen aus der Region Aachen: Dachgeschoss, Büro, Lokal, Saal und Flachdach. Montiert von Aix Clima aus Herzogenrath.", inh + kontakt_band(), [krumen([("/", "Startseite"), ("/galerie/", "Referenzen")])])
    inh = kopfbild("Häufige Fragen zu Klimaanlagen", "Was es kostet, wie lange es dauert und worauf Sie achten sollten. Ihre Frage fehlt? Rufen Sie uns an.", "zimmer-breit") + f'<section class="faq breit" data-ton="hell">{fragen(FAQ)}</section>'
    seite("/faqs-haeufige-kundenfragen/", "Klimaanlage: Kosten, Wartung, Genehmigung | Aix Clima", "Was kostet eine Klimaanlage mit Einbau? Wie oft warten? Braucht man eine Genehmigung? Antworten vom Fachbetrieb aus Herzogenrath.", inh + kontakt_band(), [krumen([("/", "Startseite"), ("/faqs-haeufige-kundenfragen/", "Häufige Fragen")]), faqld(FAQ)])
    inh = kontakt_band().replace('class="abend weit"', 'class="abend allein"').replace('<h2 class="abend-kopf">Zu warm bei Ihnen?</h2>', '<h1 class="abend-kopf">Zu warm bei Ihnen?</h1>').replace("loading=lazy decoding=async fetchpriority=low", "fetchpriority=high", 1).replace("</dl></div><form", f"<div><dt>Adresse</dt><dd>{STR}, {PLZ} {ORT}</dd></div></dl></div><form")
    seite("/kontakt/", "Kontakt und Notfallnummer | Aix Clima Herzogenrath", f"Aix Clima International, {STR}, {PLZ} {ORT}. Telefon {TEL}, Notfall und WhatsApp {MOB}. Mo bis Fr 7 bis 17, Sa 7 bis 14 Uhr.", inh, [krumen([("/", "Startseite"), ("/kontakt/", "Kontakt")])])
    inh = f"""<div class="recht" data-ton="hell"><h1>Impressum</h1><h2>Anbieter</h2><p>Aix Clima International<br>Geschäftsführer: A. Ghattas<br>{STR}<br>{PLZ} {ORT}</p><p>Telefon: <a href="tel:{TEL_L}">{TEL}</a><br>Mobil: <a href="tel:{MOB_L}">{MOB}</a><br>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p><p>USt-IdNr.: DE 358472184</p><p class="hinweis">Diese Seite ist ein Gestaltungsentwurf. Das vollständige Impressum wird vor der Veröffentlichung vom Betreiber geprüft und ergänzt, zum Beispiel um Rechtsform, Registereintrag und zuständige Kammer.</p></div>"""
    seite("/impressum/", "Impressum | Aix Clima International", "Impressum von Aix Clima International, Humboldtstraße 28, 52134 Herzogenrath.", inh, [], "hell")
    inh = f"""<div class="recht" data-ton="hell"><h1>Datenschutz</h1><p class="hinweis">Diese Seite ist ein Gestaltungsentwurf. Die endgültige Datenschutzerklärung wird vor der Veröffentlichung rechtlich geprüft.</p><h2>Was auf dieser Seite passiert</h2><p>Diese Website setzt keine Cookies und bindet keine Dienste zur Auswertung oder Werbung ein. Schriften und Skripte liegen auf dem eigenen Server.</p><h2>Hosting</h2><p>Der Entwurf wird bei Vercel gehostet. Beim Aufruf verarbeitet der Anbieter technisch nötige Daten wie IP-Adresse, Zeitpunkt und aufgerufene Seite.</p><h2>Anfragen</h2><p>Das Formular speichert nichts. Es öffnet WhatsApp oder Ihr E-Mail-Programm mit einer vorbereiteten Nachricht. Erst wenn Sie dort auf Senden tippen, erreicht sie Aix Clima. Für WhatsApp gelten die Datenschutzhinweise von WhatsApp.</p><h2>Verantwortlich</h2><p>Aix Clima International, {STR}, {PLZ} {ORT}, <a href="mailto:{MAIL}">{MAIL}</a></p></div>"""
    seite("/datenschutzerklaerung/", "Datenschutz | Aix Clima International", "Datenschutzhinweise von Aix Clima International. Diese Website verwendet keine Cookies.", inh, [], "hell")
    inh = kopfbild("Diese Seite gibt es nicht.", "Vielleicht wurde sie verschoben. Über die Startseite finden Sie alles wieder.", "zimmer-breit") + '<div class="recht" data-ton="hell"><p class="reihe"><a class="knopf rot" href="/">Zur Startseite</a><a class="knopf linie" href="/kontakt/">Kontakt</a></p></div>'
    seite("/404.html", "Seite nicht gefunden | Aix Clima International", "Diese Seite gibt es nicht.", inh)
    urls = [u for u in SEITEN if u not in ("/404.html", "/impressum/", "/datenschutzerklaerung/")]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASIS}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASIS}/sitemap.xml\n")
    # Vorlagenbeiträge, Kategorien und Autorenseite des alten WordPress bleiben bewusst 404
    WEG = [("/cookie-richtlinie-eu{/}?", "/datenschutzerklaerung/"), ("/wp-sitemap.xml", "/sitemap.xml")]
    kopf = [{"key": "X-Content-Type-Options", "value": "nosniff"}, {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"}] + ([{"key": "X-Robots-Tag", "value": "noindex, nofollow"}] if ENTWURF else [])
    (OUT / "vercel.json").write_text(json.dumps({"trailingSlash": True, "redirects": [{"source": a, "destination": b, "permanent": not ENTWURF} for a, b in WEG], "headers": [{"source": "/(.*)", "headers": kopf}, {"source": "/assets/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=604800"}]}]}, indent=1))
    for u, t, d in META: print(f"{len(t):3} {len(d):3}  {u}" + ("   <-- Titel/Beschreibung zu lang" if len(t) > 62 or len(d) > 160 else ""))
if __name__ == "__main__": bauen()
