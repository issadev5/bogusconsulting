# Erzeugt Impressum, Datenschutz und 404 im gemeinsamen Layout (Navigation + Footer wie auf der Startseite).
# Aufruf: python3 tools/build-pages.py && node tools/build-html.js
import pathlib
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
<meta name="theme-color" content="#000000">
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
    <a href="index.html#leistungen">Leistungen</a>
    <a href="index.html#system">System</a>
    <a href="index.html#ablauf">Ablauf</a>
    <a href="index.html#ueber">Über uns</a>
    <a href="index.html#faq">FAQ</a>
  </nav>
  <a class="btn btn--light btn--sm nav__cta" href="index.html#kontakt"><span class="btn__dot" aria-hidden="true"></span>Erstgespräch</a>
  <button class="nav__toggle" type="button" aria-expanded="false" aria-controls="menu" aria-label="Menü öffnen">
    <span class="nav__toggle-lines" aria-hidden="true"><i></i><i></i></span>
  </button>
</header>
<div class="menu" id="menu" hidden>
  <nav class="menu__links" aria-label="Mobile Navigation">
    <a href="index.html#leistungen">Leistungen</a>
    <a href="index.html#system">System</a>
    <a href="index.html#ablauf">Ablauf</a>
    <a href="index.html#ueber">Über uns</a>
    <a href="index.html#faq">FAQ</a>
  </nav>
  <div class="menu__foot">
    <a class="btn btn--light" href="index.html#kontakt"><span class="btn__dot" aria-hidden="true"></span>Kostenloses Erstgespräch</a>
    <p><a href="tel:+4915170651866">+49 1517 0651866</a><br><a href="mailto:issabogus5@gmail.com">issabogus5@gmail.com</a></p>
  </div>
</div>
'''

FOOTER = '''<footer class="footer">
  <div class="wrap">
    <div class="footer__grid">
      <div class="footer__brand">
        <svg class="logo" viewBox="0 0 884.44 105.95" aria-label="BogusConsulting" role="img"><use href="#logo-full"/></svg>
        <p>Lokaler Partner für digitales Wachstum und Performance Marketing in Mönchengladbach.</p>
      </div>
      <nav class="footer__col" aria-label="Leistungen">
        <p class="footer__head">Leistungen</p>
        <a href="index.html#leistungen">Lead-Generierung</a>
        <a href="index.html#leistungen">Recruiting</a>
        <a href="index.html#leistungen">Meta Ads &amp; Google Ads</a>
        <a href="index.html#leistungen">Social Media</a>
        <a href="index.html#leistungen">Websites</a>
      </nav>
      <nav class="footer__col" aria-label="Unternehmen">
        <p class="footer__head">Unternehmen</p>
        <a href="index.html#system">Unser System</a>
        <a href="index.html#ablauf">Ablauf</a>
        <a href="index.html#ueber">Über uns</a>
        <a href="index.html#faq">FAQ</a>
      </nav>
      <div class="footer__col">
        <p class="footer__head">Kontakt</p>
        <a href="tel:+4915170651866">+49 1517 0651866</a>
        <a href="mailto:issabogus5@gmail.com">issabogus5@gmail.com</a>
        <span>41238 Mönchengladbach</span>
      </div>
    </div>
    <div class="footer__bottom">
      <p>© 2026 BogusConsulting</p>
      <nav aria-label="Rechtliches"><a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a></nav>
    </div>
  </div>
  <div class="footer__giant" aria-hidden="true">
    <svg viewBox="0 0 884.44 105.95"><use href="#logo-full"/></svg>
  </div>
</footer>
<script src="assets/js/page.js"></script>
</body>
</html>
'''

def legal(fname, title, desc, body):
    html = head(title, desc) + '<body class="legal-page">\n' + NAV + f'''<main id="main" class="legal">
  <div class="wrap">
    <div class="legal__inner">
      <h1 class="display">{title}</h1>
{body}
      <p class="legal__back"><a class="btn btn--dark" href="index.html"><span class="btn__dot" aria-hidden="true"></span>Zur Startseite</a></p>
    </div>
  </div>
</main>
''' + FOOTER
    (root / fname).write_text(html, encoding='utf-8')

legal('impressum.html', 'Impressum', 'Impressum von BogusConsulting, Mönchengladbach.', '''      <h2>Angaben gemäß § 5 DDG</h2>
      <p>Issa Bogus<br>BogusConsulting (Einzelunternehmen)<br>Ritterstr. 148<br>41238 Mönchengladbach</p>
      <h2>Kontakt</h2>
      <p>Telefon: <a href="tel:+4915170651866">+49 1517 0651866</a><br>E-Mail: <a href="mailto:issabogus5@gmail.com">issabogus5@gmail.com</a></p>
      <h2>Umsatzsteuer</h2>
      <p>Gemäß § 19 UStG wird keine Umsatzsteuer berechnet (Kleinunternehmerregelung).</p>
      <h2>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2>
      <p>Issa Bogus, Anschrift wie oben</p>
      <h2>Verbraucherstreitbeilegung</h2>
      <p>Wir sind nicht bereit oder verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p>''')

legal('datenschutz.html', 'Datenschutz', 'Datenschutzerklärung von BogusConsulting.', '''      <h2>Verantwortlicher</h2>
      <p>Issa Bogus, BogusConsulting, Ritterstr. 148, 41238 Mönchengladbach<br>E-Mail: <a href="mailto:issabogus5@gmail.com">issabogus5@gmail.com</a>, Telefon: <a href="tel:+4915170651866">+49 1517 0651866</a></p>
      <h2>Hosting</h2>
      <p>Diese Website wird bei Vercel Inc. gehostet. Beim Aufruf der Website verarbeitet der Hoster technisch notwendige Daten (zum Beispiel IP-Adresse, Datum und Uhrzeit des Abrufs, aufgerufene Seite, Browsertyp) in Server-Logfiles. Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO; unser berechtigtes Interesse liegt im sicheren und stabilen Betrieb der Website.</p>
      <h2>Keine Cookies, kein Tracking</h2>
      <p>Diese Website setzt keine Cookies, speichert keine Informationen auf Ihrem Gerät und verwendet keine Analyse- oder Marketing-Tools. Schriften, Skripte und Grafiken werden von unserem eigenen Server geladen; dabei werden keine Daten an Dritte übertragen.</p>
      <h2>Anfrageformular</h2>
      <p>Das Formular „Erstgespräch anfragen“ sendet keine Daten an unseren Server. Beim Absenden öffnet sich Ihr E-Mail-Programm mit einer vorbereiteten Nachricht. Ihre Angaben werden erst übertragen, wenn Sie diese E-Mail selbst abschicken.</p>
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

notfound = head('Seite nicht gefunden', 'Diese Seite gibt es nicht.') + '<body>\n' + NAV + '''<main id="main" class="notfound">
  <div>
    <svg class="mark" viewBox="12 12 69 76" aria-hidden="true"><use href="#logo-mark"/></svg>
    <h1 class="display">Diese Seite gibt es nicht.</h1>
    <p class="lead lead--dark">Vielleicht wurde sie verschoben. Auf der Startseite finden Sie alles über unsere Leistungen.</p>
    <a class="btn btn--light" href="index.html"><span class="btn__dot" aria-hidden="true"></span>Zur Startseite</a>
  </div>
</main>
''' + FOOTER
(root / '404.html').write_text(notfound, encoding='utf-8')
print('ok')
