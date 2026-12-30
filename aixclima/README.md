# Aix Clima International, Website-Entwurf

Statische Seite, gebaut mit einem kleinen Python-Skript. `public/` ist fertig und kann direkt ausgeliefert werden.

- Inhalte: `quelle/daten.py`
- Seitenaufbau, Metadaten, Sitemap, Weiterleitungen: `quelle/build.py`
- Bauen: `cd quelle && python3 build.py`
- Livegang (indexierbar, ohne noindex): `ENTWURF=0 python3 build.py`
- Auftakt und Bewegungen: `public/assets/js/seite.js` (GSAP). Das Zimmer gibt es zweimal, heiß und kühl; der Schalter blendet um.
- Zimmer und Blick aus dem Fenster sind selbst gerendert (Blender): `quelle/zimmer/`. Reihenfolge: `raum.py`, `raum.py --hoch`, `raum.py --ohne`, `draussen.py`, dann `export.py <ordner>`.
- Die Eisbilder kommen aus `quelle/ice/`.

Eigenes Vercel-Projekt `aixclima`, getrennt von der Agenturseite in diesem Repo.
