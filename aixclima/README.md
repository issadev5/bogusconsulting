# Aix Clima International, Website-Entwurf

Statische Seite, gebaut mit einem kleinen Python-Skript. `public/` ist fertig und kann direkt ausgeliefert werden.

- Inhalte: `quelle/daten.py`
- Seitenaufbau, Metadaten, Sitemap, Weiterleitungen: `quelle/build.py`
- Bauen: `cd quelle && python3 build.py`
- Livegang (indexierbar, ohne noindex): `ENTWURF=0 python3 build.py`
- Eisberg-Szene: `public/assets/js/ice.js` (WebGL), Bewegungen: `public/assets/js/seite.js` (GSAP)
- Die Eisbilder sind selbst gerendert. Skripte dazu liegen in `quelle/ice/`.

Eigenes Vercel-Projekt `aixclima`, getrennt von der Agenturseite in diesem Repo.
