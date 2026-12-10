# Pizzeria Pinocchio II – neue Website (Entwurf)

## Ansehen
`index.html` im Browser öffnen. Alles liegt lokal im Ordner (Schriften, GSAP),
es werden keine Google Fonts, kein Tracking und keine Cookies geladen.

Vorschau-Schalter für die Präsentation:
- `index.html?tag=do` zeigt die Seite wie an einem Donnerstag („Heute ist Dönnerstag“)
- `index.html?zeit=18:30` simuliert eine Uhrzeit (Live-Status „Jetzt geöffnet …“)

## Preise oder Gerichte ändern
1. `src/speisekarte.json` bearbeiten (Preise mit Punkt, z. B. `7.50`)
2. `python3 build.py` ausführen, das erzeugt `index.html` neu

Texte außerhalb der Speisekarte stehen in `src/template.html`.

## Aufbau
- `src/speisekarte.json` – alle 140 Gerichte, Angebote, Zusatzstoffe/Allergene (Quelle: Speisekarten-PDF der alten Seite, Stand August 2026)
- `src/template.html` – Seitengerüst
- `build.py` – baut `index.html`
- `assets/css/style.css`, `assets/js/main.js` – Gestaltung und Funktionen
- `assets/vendor/` – GSAP 3.15 (ScrollTrigger, ScrollTo, SplitText, DrawSVG)
- `assets/fonts/` – Bricolage Grotesque und Fraunces (SIL Open Font License)
- `impressum.html`, `datenschutz.html` – Platzhalter, müssen vor dem Livegang ausgefüllt werden

## Mit dem Inhaber zu klären
1. Impressum und Datenschutzerklärung fehlen auf der jetzigen Seite komplett.
2. Salate ab Nr. 207 haben zwei Preise (z. B. 7,50 / 4,50). Was bedeutet der zweite Preis (klein?).
3. Nr. 203 Insalata Mista: „Salten“ steht so in der Karte, vermutlich ein Tippfehler.
4. Die Bilder auf der alten Seite zeigen teils ältere Preise als das PDF (z. B. Nr. 606: 5,00 € im Bild, 6,30 € im PDF). Übernommen wurde das PDF.
5. Gelten die Lieferzeiten auch als Öffnungszeiten für Abholung? Feiertage erkennt der Live-Status nicht.
6. Mindestbestellwert, Liefergebiet und Liefergebühr stehen nirgends.
7. Facebook: bekannt ist nur der QR-Weiterleitungslink, die direkte Seiten-URL fehlt.
8. Das jetzige Logo zeigt eine Figur, die der Disney-Version von Pinocchio sehr ähnelt. Der Entwurf nutzt deshalb eine eigene Wortmarke.
9. Echte Fotos aus dem eigenen Steinofen würden die Seite weiter aufwerten.
