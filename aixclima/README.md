# Aix Clima International, Website-Entwurf

Statische Seite, gebaut mit einem kleinen Python-Skript. `public/` ist fertig und kann direkt ausgeliefert werden.

- Inhalte: `quelle/daten.py`
- Seitenaufbau, Metadaten, Sitemap, Weiterleitungen: `quelle/build.py`
- Bauen: `cd quelle && python3 build.py`
- Livegang (indexierbar, ohne noindex): `ENTWURF=0 python3 build.py`
- Auftakt und Bewegungen: `public/assets/js/seite.js` (GSAP). Das Zimmer gibt es zweimal, heiß und kühl; der Schalter blendet um.
- Privat und Gewerbe: `/` ist die Seite für Privatkunden, `/gewerbe/` die für Betriebe (`gewerbe()` in `build.py`). Umgeschaltet wird in der Leiste ganz oben (`leiste()`). Welche Seite zu wem gehört, steht als `fuer=` beim Aufruf von `seite()`.
- Kostenlose Beratung: `/kostenlose-beratung/` (`beratung()` in `build.py`, Fragen in `QUIZ` und `WO` in `daten.py`, Ablauf in `seite.js`). Vorauswahl über die Adresse: `?fuer=gewerbe`, `?ort=Alsdorf`, `?geraet=…`. Ohne JavaScript stehen alle Fragen untereinander.
- Die Beratungsseite und das Formular unter `/kontakt/` speichern und verschicken nichts selbst. Sie öffnen WhatsApp oder das E-Mail-Programm mit der fertigen Nachricht. Sollen Anfragen direkt im Postfach landen, braucht es vor dem Livegang einen Formulardienst und einen passenden Absatz im Datenschutz.
- Nutzen, Vergleich, Erfahrung und Ablauf: `NUTZEN`, `VERGLEICH`, `VERTRAUEN`, `ABLAUF` in `daten.py`. Die Angaben zur Erfahrung stammen von www.aixclima.de, genaue Jahreszahlen fehlen dort.
- Leiste ganz oben, Zitat im Auftakt und Belege darunter: `LOB`, `leiste()` und `.belege` in `quelle/build.py`. Bewertung vor dem Livegang noch einmal mit dem Profil abgleichen.
- Ortsseiten `/klimaanlage-<ort>/`: Texte, Ortsteile und Fragen in `quelle/orte.py`, Aufbau in `ortsseite()` in `build.py`. Jeder Ort bekommt eigenen Text. Seiten, die sich nur im Ortsnamen unterscheiden, wertet Google als Spam.
  - Auftrag eintragen: Foto nach `public/assets/img/auftraege/`, Angaben in `AUFTRAEGE` (Beispiel steht oben in `orte.py`). Nur mit Einverständnis des Kunden, ohne Name und Hausnummer.
  - Im Entwurf sind alle Orte zu sehen, ohne Auftrag mit Platzhalter. Beim Livegang baut und verlinkt `ENTWURF=0` nur Orte mit Auftrag. Aachen ist immer dabei.
  - Neuer Ort: Eintrag in `ORTSSEITEN`, dazu ein Ausblick aus dem Fenster (siehe unten).
- Logo beim Laden und beim Seitenwechsel: `.lader` in `stil.css`, Ablauf am Anfang von `seite.js`. Ohne JavaScript oder bei reduzierter Bewegung erscheint es nicht.
- Nachtbild, Zimmervergleich, Hausschnitte und Büro: `nacht.py`, `vergleich.py`, `haus.py` und `raum.py --buero` in `quelle/zimmer/`, Web-Fassungen schreibt `bilder.py`, ihre Größen stehen in `gen/masse.json`.
- Zimmer und Blick aus dem Fenster sind selbst gerendert (Blender): `quelle/zimmer/`. Drei Formate: quer (16:9), hoch (Handy), weit (4:1, für breite Bildschirme).
  1. `draussen.py`, dann `raum.py` je einmal ohne Option, mit `--hoch`, `--weit`, `--ohne` und `--weit --ohne`
  2. `export.py <ordner> raum,hoch,ohne,weit,weitohne`
  3. Figur im Sessel: `raum.py --mensch name=haltung,… --rand x0,x1,y0,y1` (Haltungen in `mensch.py`), dann `figur.py <ordner> <ordner der haltungen>`. Das ergibt die Bilderbögen `mensch-*.webp`. Kein Bild von einer echten Person.
  4. Ausblick je Ort: `draussen.py --ort <ort> --saat <zahl>` (Wahrzeichen für Aachen, Herzogenrath, Alsdorf und Stolberg, sonst nur Dächer), dann `ausblick.py <ordner mit raum- und hoch-exr> <ordner mit <ort>.exr> ort,ort,…`. Das ergibt `aussen-<ort>.webp` und `aussen-hoch-<ort>.webp`.
  5. Zerlegtes Gerät: `schnitt.py`, ergibt `geraete/teil-*.webp`
- Die Eisbilder kommen aus `quelle/ice/`.

Eigenes Vercel-Projekt `aixclima`, getrennt von der Agenturseite in diesem Repo.
