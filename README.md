# BogusConsulting – Website

Statische Website (HTML, CSS, JavaScript) – kein Build-Schritt für das Hosting nötig.
Animationen mit GSAP (ScrollTrigger, SplitText, ScrollSmoother), 3D-Logo im Hero mit Three.js.

## Struktur
- `index.html` – Startseite (Hero, Problem, Leistungen, System, Vergleich, Ablauf, Über uns, FAQ, Anfrage-Funnel)
- `impressum.html`, `datenschutz.html`, `404.html` – Unterseiten
- `assets/css/main.css` – Design-System (Schwarz/Weiß, Schrift Geist, Balken + Signal-Punkt als Markenelemente)
- `assets/js/main.js` – Interaktionen und GSAP-Animationen
- `assets/js/hero3d.js` – gebündeltes 3D-Modul (Quelle: `tools/hero3d.src.js`)
- `assets/js/vendor/` – GSAP 3.15.1 (lokal, keine CDN-Abhängigkeit)
- `assets/fonts/geist.woff2` – Schrift (selbst gehostet, keine Daten an Google)
- `brand/` – Logo-Dateien (SVG/PNG), 3D-Render und Markenübersicht

## Deployment mit Vercel
Repository in Vercel importieren → Framework „Other“ → kein Build-Befehl → Deploy.
Jeder Push auf `main` wird danach automatisch veröffentlicht.

## Werkzeuge (nur bei Änderungen nötig)
Die Skripte in `tools/` brauchen Node.js und diese npm-Pakete in einem Ordner: `opentype.js`, `geist`, `lucide-static`, `three`, `esbuild`.
- Logo neu erzeugen: `node tools/build-brand.js <node_modules>`
- Icons neu erzeugen: `node tools/build-icons.js <node_modules>`
- Unterseiten neu erzeugen: `python3 tools/build-pages.py`
- Icon-/Logo-Sprite in alle Seiten einbetten: `node tools/build-html.js`
- 3D-Modul neu bündeln: `node tools/build-js.js <node_modules>`

## Vor dem offiziellen Launch
- In allen HTML-Dateien `<meta name="robots" content="noindex, nofollow">` entfernen.
- Impressum und Datenschutz prüfen (ab 01.01.2027 entfällt der Hinweis auf § 19 UStG).
- Für Anfragen ohne E-Mail-Programm einen Formular-Dienst anbinden (aktuell öffnet der Funnel eine vorbereitete E-Mail).
