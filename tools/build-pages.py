# Erzeugt Impressum, Datenschutz, AGB (aus content/agb.md) und 404 im gemeinsamen Layout (Navigation + Footer wie auf der Startseite).
# Aufruf: python3 tools/build-pages.py && node tools/build-html.js
import pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent

def head(title, desc):
    return f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} – BogusConsulting</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="preload" href="assets/fonts/geist.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/main.css">
</head>
'''

NAV = '''<!--ICON-SPRITE-->
<a class="skip" href="#main">Zum Inhalt springen</a>
<header class="nav">
  <a class="nav__logo" href="index.html" aria-label="BogusConsulting – zur Startseite">
    <svg class="logo" viewBox="0 0 884.44 105.95" aria-hidden="true"><use href="#logo-full"/></svg>
  </a>
  <nav class="nav__links" aria-label="Hauptnavigation">
    <a href="index.html#module">Module</a>
    <a href="index.html#system">So funktioniert's</a>
    <a href="index.html#vergleich">Warum wir</a>
    <a href="index.html#faq">FAQ</a>
  </nav>
  <a class="btn btn--soft btn--sm nav__login" href="/login">Login</a>
  <a class="btn btn--dark btn--sm nav__cta" href="index.html#kontakt">Erstgespräch vereinbaren</a>
  <button class="nav__toggle" type="button" aria-expanded="false" aria-controls="menu" aria-label="Menü öffnen">
    <span class="nav__toggle-lines" aria-hidden="true"><i></i><i></i></span>
  </button>
</header>
<div class="menu" id="menu" hidden>
  <nav class="menu__links" aria-label="Mobile Navigation">
    <a href="index.html#module">Module</a>
    <a href="index.html#system">So funktioniert's</a>
    <a href="index.html#vergleich">Warum wir</a>
    <a href="index.html#faq">FAQ</a>
  </nav>
  <div class="menu__foot">
    <a class="btn btn--dark" href="index.html#kontakt">Kostenloses Erstgespräch</a>
    <a class="btn btn--soft" href="/login">Kunden-Login</a>
    <p><a href="tel:+4915170651866">+49 1517 0651866</a><br><a href="mailto:info@bogus-consulting.de">info@bogus-consulting.de</a></p>
  </div>
</div>
'''

FOOTER = '''<footer class="footer">
  <div class="wrap">
    <div class="footer__grid">
      <div class="footer__brand">
        <svg class="logo" viewBox="0 0 884.44 105.95" aria-label="BogusConsulting" role="img"><use href="#logo-full"/></svg>
        <p>Ihre Agentur für Handwerk, Bau und Industrie – für qualifizierte Fachkräfte, lukrative Aufträge und digitale Abläufe.</p>
      </div>
      <nav class="footer__col" aria-label="Module">
        <p class="footer__head">Module</p>
        <a href="index.html#modul-mitarbeiter">Mitarbeitergewinnung</a>
        <a href="index.html#modul-kunden">Neukundengewinnung</a>
        <a href="index.html#modul-websites">Websites &amp; digitale Abläufe</a>
        <a href="index.html#modul-social">Social Media &amp; Content</a>
      </nav>
      <div class="footer__col">
        <p class="footer__head">Kontakt</p>
        <a href="mailto:info@bogus-consulting.de"><svg aria-hidden="true"><use href="#i-mail"/></svg>info@bogus-consulting.de</a>
        <a href="tel:+4915170651866"><svg aria-hidden="true"><use href="#i-phone"/></svg>+49 1517 0651866</a>
        <a href="index.html#kontakt">Kostenloses Erstgespräch</a>
      </div>
    </div>
    <div class="footer__bottom">
      <p>© 2026 BogusConsulting. Alle Rechte vorbehalten.</p>
      <nav aria-label="Rechtliches"><a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a><a href="agb.html">AGB</a></nav>
    </div>
  </div>
</footer>
<script src="assets/js/page.js"></script>
</body>
</html>
'''

def legal(fname, title, desc, body):
    html = head(title, desc) + '<body>\n' + NAV + f'''<main id="main" class="legal">
  <div class="wrap">
    <div class="legal__inner">
      <h1 class="display">{title}</h1>
{body}
      <p class="legal__back"><a class="btn btn--dark" href="index.html">Zur Startseite</a></p>
    </div>
  </div>
</main>
''' + FOOTER
    (root / fname).write_text(html, encoding='utf-8')

legal('impressum.html', 'Impressum', 'Impressum von BogusConsulting, Mönchengladbach.', '''      <h2>Angaben gemäß § 5 DDG</h2>
      <p>Issa Bogus<br>BogusConsulting (Einzelunternehmen)<br>Ritterstr. 148<br>41238 Mönchengladbach</p>
      <h2>Kontakt</h2>
      <p>Telefon: <a href="tel:+4915170651866">+49 1517 0651866</a><br>E-Mail: <a href="mailto:info@bogus-consulting.de">info@bogus-consulting.de</a></p>
      <h2>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2>
      <p>Issa Bogus, Anschrift wie oben</p>
      <h2>Verbraucherstreitbeilegung</h2>
      <p>Wir sind nicht bereit oder verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p>
      <h2>Bildnachweise</h2>
      <p>Icons: Lucide (ISC-Lizenz) und Simple Icons (CC0).</p>''')

legal('datenschutz.html', 'Datenschutz', 'Datenschutzerklärung von BogusConsulting.', '''      <h2>Verantwortlicher</h2>
      <p>Issa Bogus, BogusConsulting, Ritterstr. 148, 41238 Mönchengladbach<br>E-Mail: <a href="mailto:info@bogus-consulting.de">info@bogus-consulting.de</a>, Telefon: <a href="tel:+4915170651866">+49 1517 0651866</a></p>
      <h2>Hosting</h2>
      <p>Diese Website wird bei Vercel Inc. gehostet. Beim Aufruf der Website verarbeitet der Hoster technisch notwendige Daten (zum Beispiel IP-Adresse, Datum und Uhrzeit des Abrufs, aufgerufene Seite, Browsertyp) in Server-Logfiles. Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO; unser berechtigtes Interesse liegt im sicheren und stabilen Betrieb der Website.</p>
      <h2>Keine Cookies, kein Tracking</h2>
      <p>Diese Website setzt keine Cookies, speichert keine Informationen auf Ihrem Gerät und verwendet keine Analyse- oder Marketing-Tools. Schriften, Skripte und Grafiken werden vom Server dieser Website geladen; dabei werden keine Daten an Dritte übertragen.</p>
      <h2>Anfrageformular</h2>
      <p>Wenn Sie das Formular „Erstgespräch anfragen“ absenden, werden Ihre Angaben (Anliegen, Beschreibung, Ort, Name sowie Telefonnummer oder E-Mail-Adresse) über unseren Hosting-Anbieter Vercel per E-Mail an unser Postfach bei Google (Gmail) übermittelt. Auf der Website selbst werden sie nicht gespeichert. Wir nutzen die Angaben nur, um Ihre Anfrage zu bearbeiten und Sie zu kontaktieren. Rechtsgrundlage ist Art. 6 Abs. 1 lit. b DSGVO. Die E-Mail löschen wir, sobald sie dafür nicht mehr erforderlich ist und keine gesetzlichen Aufbewahrungspflichten bestehen.</p>
      <h2>Kontaktaufnahme</h2>
      <p>Wenn Sie uns per E-Mail oder Telefon kontaktieren, verarbeiten wir Ihre Angaben, um Ihre Anfrage zu bearbeiten (Art. 6 Abs. 1 lit. b DSGVO). Die Daten werden gelöscht, sobald sie dafür nicht mehr erforderlich sind und keine gesetzlichen Aufbewahrungspflichten bestehen.</p>
      <h2>Ihre Rechte</h2>
      <ul>
        <li>Auskunft über Ihre gespeicherten Daten (Art. 15 DSGVO)</li>
        <li>Berichtigung und Löschung (Art. 16 und 17 DSGVO)</li>
        <li>Einschränkung der Verarbeitung (Art. 18 DSGVO)</li>
        <li>Datenübertragbarkeit (Art. 20 DSGVO)</li>
        <li>Widerspruch gegen die Verarbeitung (Art. 21 DSGVO)</li>
        <li>Beschwerde bei einer Datenschutz-Aufsichtsbehörde (Art. 77 DSGVO), zum Beispiel bei der Landesbeauftragten für Datenschutz und Informationsfreiheit Nordrhein-Westfalen</li>
      </ul>''')

import html as _html
def md_to_html(md):
    def inline(t):
        t = _html.escape(t, quote=False)
        return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    out, para, items = [], [], []
    def flush():
        if para:
            out.append('      <p>' + inline(' '.join(para)) + '</p>'); para.clear()
        if items:
            out.append('      <ul>\n' + '\n'.join('        <li>' + inline(i) + '</li>' for i in items) + '\n      </ul>'); items.clear()
    for line in md.splitlines():
        t = line.strip()
        if not t:
            flush(); continue
        if t.startswith('# '):
            flush(); continue  # Seitentitel kommt aus legal()
        if t.startswith('## '):
            flush(); out.append('      <h2>' + inline(t[3:]) + '</h2>'); continue
        if t.startswith(('- ', '* ')):
            if para: flush()
            items.append(t[2:]); continue
        if items: flush()
        para.append(t)
    flush()
    return '\n'.join(out)

legal('agb.html', 'Allgemeine Geschäftsbedingungen', 'Allgemeine Geschäftsbedingungen (AGB) von BogusConsulting.',
      md_to_html((root / 'content' / 'agb.md').read_text(encoding='utf-8')))

notfound = head('Seite nicht gefunden', 'Diese Seite gibt es nicht.') + '<body>\n' + NAV + '''<main id="main" class="notfound">
  <div>
    <svg class="mark" viewBox="12 12 69 76" aria-hidden="true"><use href="#logo-mark"/></svg>
    <h1 class="display">Diese Seite gibt es nicht.</h1>
    <p class="lead">Vielleicht wurde sie verschoben. Auf der Startseite finden Sie alles über unsere Leistungen.</p>
    <a class="btn btn--dark" href="index.html">Zur Startseite</a>
  </div>
</main>
''' + FOOTER
(root / '404.html').write_text(notfound, encoding='utf-8')
print('ok')
