# Pizzeria Pinocchio II – Website-Entwurf

Design-Vorschau (noindex, mit Entwurf-Hinweis), statische Seite ohne Build-Schritt. Liegt im BogusConsulting-Repo unter `/pizzapinocchio/` und wird mit der Agentur-Website auf Vercel veröffentlicht. Alle Pfade sind absolut (`/pizzapinocchio/...`), weil Vercel die Seite auch ohne Schrägstrich am Ende ausliefert.

- Die Seite selbst: `index.html`, `impressum.html`, `datenschutz.html`, `assets/`
- Quelle der Speisekarte: `quelle/src/speisekarte.json`, Vorlage `quelle/src/template.html`
- Nach Änderungen an Preisen oder Gerichten: `python3 pizzapinocchio/quelle/build.py` (schreibt `index.html` neu), dann committen und pushen. Vercel veröffentlicht automatisch.
- Details und offene Punkte: `quelle/LIESMICH.md`
