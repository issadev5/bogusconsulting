# Aix Clima International, Website-Entwurf

Statische Seite, gebaut mit einem kleinen Python-Skript. `public/` ist fertig und kann direkt ausgeliefert werden.

- Inhalte: `quelle/daten.py`
- Seitenaufbau, Metadaten, Sitemap, Weiterleitungen: `quelle/build.py`
- Bauen: `cd quelle && python3 build.py`
- Livegang (indexierbar, ohne noindex): `ENTWURF=0 python3 build.py`
- Auftakt und Bewegungen: `public/assets/js/seite.js` (GSAP). Das Zimmer gibt es zweimal, heiß und kühl; der Schalter blendet um.
- Leiste ganz oben, Zitat im Auftakt und Belege darunter: `LOB`, `LEISTE` und `.belege` in `quelle/build.py`. Bewertung vor dem Livegang noch einmal mit dem Profil abgleichen.
- Logo beim Laden und beim Seitenwechsel: `.lader` in `stil.css`, Ablauf am Anfang von `seite.js`. Ohne JavaScript oder bei reduzierter Bewegung erscheint es nicht.
- Zimmer und Blick aus dem Fenster sind selbst gerendert (Blender): `quelle/zimmer/`. Drei Formate: quer (16:9), hoch (Handy), weit (4:1, für breite Bildschirme).
  1. `draussen.py`, dann `raum.py` je einmal ohne Option, mit `--hoch`, `--weit`, `--ohne` und `--weit --ohne`
  2. `export.py <ordner> raum,hoch,ohne,weit,weitohne`
  3. Figur im Sessel: `raum.py --mensch name=haltung,… --rand x0,x1,y0,y1` (Haltungen in `mensch.py`), dann `figur.py <ordner> <ordner der haltungen>`. Das ergibt die Bilderbögen `mensch-*.webp`. Kein Bild von einer echten Person.
  4. Zerlegtes Gerät: `schnitt.py`, ergibt `geraete/teil-*.webp`
- Die Eisbilder kommen aus `quelle/ice/`.

Eigenes Vercel-Projekt `aixclima`, getrennt von der Agenturseite in diesem Repo.
