# BogusConsulting – Website

Statische Website (HTML, CSS, JavaScript) mit GSAP-Animationen. Kein Build-Schritt nötig.

- `index.html` – Startseite
- `impressum.html`, `datenschutz.html` – Rechtstexte (vor dem Launch prüfen)
- `assets/css/style.css` – Design (nur Schwarz/Weiß, Schrift Archivo, selbst gehostet)
- `assets/js/main.js` – Animationen (GSAP 3.15.1 + ScrollTrigger, lokal unter `assets/js/vendor/`)

## Deployment mit Vercel
Repo in Vercel importieren → Framework „Other“ → kein Build-Befehl → Deploy.

## Vor dem offiziellen Launch
- In allen HTML-Dateien `<meta name="robots" content="noindex, nofollow">` entfernen.
- Impressum und Datenschutz prüfen (ab 01.01.2027 entfällt der Hinweis auf § 19 UStG).
