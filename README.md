# BogusConsulting – Website

Statische Website (HTML, CSS, JavaScript) – kein Build-Schritt für das Hosting nötig. Dazu kommt eine Vercel-Funktion, die Anfragen aus dem Formular per E-Mail zustellt.
Positionierung: Agentur für Handwerk, Bau und Industrie – „Qualifizierte Fachkräfte und lukrative Aufträge aus Ihrer Region.“ Drei Säulen: neue Aufträge, Fachkräfte, digitale Abläufe. KI wird nur kurz erwähnt (Abschnitt „So funktioniert’s“), ohne die Systeme zu erklären – im Vordergrund stehen die Ergebnisse. Module für Mitarbeitergewinnung, Neukundengewinnung, Websites & digitale Abläufe sowie Social Media. Farben: Weiß, Schwarz und Dunkelblau.
Animationen mit GSAP (ScrollTrigger, SplitText, ScrollSmoother).

## Struktur
- `index.html` – Startseite (Hero mit drei Nutzenpunkten und Posteingang-Animation, Branchen, Probleme, Module als Kartenstapel, Vorgehen in vier Phasen, Vergleichstabelle, Ablauf, Anfrage-Funnel, FAQ)
- `impressum.html`, `datenschutz.html`, `agb.html`, `404.html` – Unterseiten (erzeugt mit `python3 tools/build-pages.py`; die AGB stammen aus `content/agb.md`)
- `assets/css/main.css` – Design-System (Weiß, Schwarz und Dunkelblau, Schrift Geist, Balken + blauer Signal-Punkt als Markenelemente)
- `assets/js/main.js` – Interaktionen und GSAP-Animationen
- `api/contact.js` – Vercel-Funktion: prüft Anfragen aus dem Funnel und schickt sie per E-Mail (Paket `nodemailer`, siehe `package.json`)
- `assets/js/vendor/` – GSAP 3.15.1 (lokal, keine CDN-Abhängigkeit)
- `assets/fonts/geist.woff2` – Schrift (selbst gehostet, keine Daten an Google)
- `brand/` – Logo-Dateien (SVG/PNG), 3D-Render und Markenübersicht

## Deployment mit Vercel
Repository in Vercel importieren → Framework „Other“ → kein Build-Befehl → Deploy.
Jeder Push auf `main` wird danach automatisch veröffentlicht.

## Kunden-Login
Der Knopf „Login“ führt über `/login` auf `/app/`. Unter `/app/` reicht `vercel.json` (`rewrites`) alles an das Kundenportal weiter.
Zieht das Portal um, nur dort die Adresse ändern. Auf dieser Website keine fremden Skripte (Pixel, Tracking) einbauen: Sie hätten
Zugriff auf angemeldete Portal-Sitzungen.

## Anfrageformular einrichten
Das Formular schickt Anfragen an `/api/contact`. Die Funktion sendet sie per SMTP an das eigene Postfach. Damit das klappt, einmalig:
1. Im Google-Konto die Bestätigung in zwei Schritten aktivieren und unter https://myaccount.google.com/apppasswords ein App-Passwort erstellen (Name z. B. „BogusConsulting Website“).
2. In Vercel unter Project → Settings → Environment Variables eintragen:
   - `SMTP_USER` = Gmail-Adresse
   - `SMTP_PASS` = App-Passwort (ohne Leerzeichen)
3. Unter Deployments das letzte Deployment neu starten („Redeploy“), damit die Variablen greifen.
4. Eine Testanfrage über das Formular schicken.

Optional: `MAIL_TO` (anderer Empfänger), `SMTP_HOST` und `SMTP_PORT` (anderer E-Mail-Anbieter, Standard `smtp.gmail.com` und `465`).
Ohne diese Variablen zeigt das Formular eine Fehlermeldung mit Ausweichweg (E-Mail oder Telefon).

## Werkzeuge (nur bei Änderungen nötig)
Die Skripte in `tools/` brauchen Node.js und diese npm-Pakete in einem Ordner: `opentype.js`, `geist`, `lucide-static`, `three`, `esbuild`.
- Logo neu erzeugen: `node tools/build-brand.js <node_modules>`
- Icons neu erzeugen: `node tools/build-icons.js <node_modules>`
- Unterseiten neu erzeugen: `python3 tools/build-pages.py`
- Icon-/Logo-Sprite in alle Seiten einbetten: `node tools/build-html.js`
- 3D-Logo für Markenbilder neu bündeln (nicht Teil der Website): `node tools/build-js.js <node_modules>`

## Vor dem offiziellen Launch
- In allen HTML-Dateien `<meta name="robots" content="noindex, nofollow">` entfernen.
- Impressum, Datenschutz und AGB rechtlich prüfen lassen.
- Anfrageformular einrichten (siehe oben) und einmal testen.
- Vorschaubild für Link-Vorschauen (`assets/img/og.png`) stammt aus `tools/og.html` (Sprite einbetten, im Browser mit 1200×630 abfotografieren).
