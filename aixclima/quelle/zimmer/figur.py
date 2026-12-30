"""Figur im Sessel: setzt die Haltungen ins fertige Zimmer, mischt heiß und kühl und legt je Licht einen Bilderbogen ab.
Aufruf: figur.py <ordner mit raum-*.exr, hoch-*.exr, draussen.exr> <ordner mit den Haltungen> [formate]
Die Haltungen kommen aus raum.py --mensch (h0 bis h3 Stirn wischen, w01 bis w13 zurücklehnen, k0 und k1 durchatmen)."""
import subprocess, sys, os, glob
import numpy as np, OpenEXR
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageFilter
O, Q = sys.argv[1:3]; F = sys.argv[3].split(',') if len(sys.argv) > 3 else ['raum', 'hoch']; HIER = Path(__file__).resolve().parent; Z = Path(os.environ.get('ZIEL', HIER.parents[1] / 'public/assets/img'))
ORT = {'raum': (.74, .53, ''), 'hoch': (.30, .38, '-hoch')}; GROESSE = {'raum': 1.0, 'hoch': .76}; REIHE = ['h3', 'h2', 'h1', 'h0'] + [f'w{i:02d}' for i in range(1, 14)] + ['k0', 'k1']; SP = 5
def lies(p): return OpenEXR.File(p).channels()['RGBA'].pixels.astype(np.float32)
def schreib(p, a): OpenEXR.File({'compression': OpenEXR.ZIPS_COMPRESSION, 'type': OpenEXR.scanlineimage}, {'RGBA': a.astype(np.float32)}).write(p)
def lage(gross, klein, x):  # Pixelversatz des Ausschnitts, am linken und oberen Rand abgeglichen
    H, W = gross.shape[:2]; h, w = klein.shape[:2]; best = min(((np.abs(gross[H - h + dy:H - h + dy + 40, X:X + w, :3] - klein[:40, :min(w, W - X), :3]).mean(), X, H - h + dy) for X in range(max(0, int(x * W) - 2), min(W - w, int(x * W) + 2) + 1) for dy in (-1, 0)), key=lambda q: q[0]); return best[1:]
for f in F:
    x, hoehe, ende = ORT[f]; basis = {n: lies(f'{O}/{f}-{n}.exr') for n in ('sonne', 'himmel', 'fuell')}; H, W = basis['sonne'].shape[:2]; probe = lies(f'{Q}/{f}-k0-himmel.exr'); h, w = probe.shape[:2]; X, Y = lage(basis['himmel'], probe, x); print(f, 'Ausschnitt', X, Y, w, h, 'von', W, H)
    def eins(k):  # k = None mischt das Zimmer ohne Figur, zum Vergleich
        z = f'{Q}/voll-{f}-{k}'
        for n in basis:
            b = basis[n].copy()
            if k: b[Y:Y + h, X:X + w] = lies(f'{Q}/{f}-{k}-{n}.exr')
            schreib(f'{z}-{n}.exr', b)
        subprocess.run([sys.executable, str(HIER / 'mischen.py'), '--raum', z, '--drau', f'{O}/draussen', '--ziel', z], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for n in basis: os.remove(f'{z}-{n}.exr')
        r = [Image.open(f'{z}-{l}-frei.png').crop((X, Y, X + w, Y + h)) for l in ('heiss', 'kuehl')]; [os.remove(q) for q in glob.glob(f'{z}-*.png')]; return r
    with ThreadPoolExecutor(3) as ex: leer, *B = list(ex.map(eins, [None] + REIHE))
    # Nur dort decken, wo sich in irgendeiner Haltung etwas ändert: so passt der Bogen auch auf das breite Zimmer mit anderer Randabdunklung
    flach = lambda im: np.asarray(Image.alpha_composite(Image.new('RGBA', im.size, (128, 128, 128, 255)), im).convert('RGB').filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32)
    grund = [flach(im) for im in leer]; anders = np.zeros((h, w), np.float32)
    for p in B:
        for i in (0, 1): anders = np.maximum(anders, np.abs(flach(p[i]) - grund[i]).max(-1))
    m = Image.fromarray(((anders > 13) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(29)).filter(ImageFilter.GaussianBlur(6)); sanft = np.asarray(m).astype(np.float32) / 255; r = 14; u = np.linspace(0, 1, r); sanft[:, :r] *= u; sanft[:r] *= u[:, None]; print('Deckung', round(float((sanft > .02).mean()), 2))
    bw, bh = round(w * GROESSE[f]), round(h * GROESSE[f])
    for i, l in enumerate(('heiss', 'kuehl')):
        bogen = Image.new('RGBA', (bw * SP, bh * -(-len(REIHE) // SP)))
        for j, p in enumerate(B):
            a = np.asarray(p[i]).astype(np.float32); a[..., 3] *= sanft; bogen.paste(Image.fromarray(a.astype(np.uint8), 'RGBA').resize((bw, bh), Image.LANCZOS), (j % SP * bw, j // SP * bh))
        q = Z / f'mensch-{l}{ende}.webp'; bogen.save(q, quality=60, alpha_quality=60, method=6); print(q.name, bogen.size, os.path.getsize(q) // 1024, 'KB')
