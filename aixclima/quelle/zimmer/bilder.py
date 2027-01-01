"""Schreibt die Webbilder zu Nacht, Vergleich, Hausschnitten, Büro und Quiz und ihre Größen nach gen/masse.json.
Aufruf: bilder.py <ordner> [teile] [büroformate], Teile: schnitte,nacht,buero,quiz, Büroformate: raum,hoch,weit (ohne Angabe alle)
Erwartet im Ordner die Bilder aus vergleich.py, haus.py, nacht.py und unter b/ die Lichtdurchgänge aus raum.py --buero:
  raum.py --buero [--hoch|--weit] --mensch heiss=buero_heiss --out b/raum   ganzes Büro, Anlage aus
  raum.py --buero [--hoch|--weit] --mensch kuehl=buero_kuehl --rand …       nur der Ausschnitt mit der zweiten Haltung"""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image
O = sys.argv[1]; T = sys.argv[2].split(',') if len(sys.argv) > 2 else ['schnitte', 'nacht', 'buero', 'quiz']; HIER = Path(__file__).resolve().parent; Z = HIER.parents[1] / 'public/assets/img'
M = HIER.parent / 'gen/masse.json'; masse = json.loads(M.read_text()) if M.exists() else {}
def schreib(im, n, q=82, **k): im.save(Z / f'{n}.webp', quality=q, method=6, **k); print(n, im.size, os.path.getsize(Z / f'{n}.webp') // 1024, 'KB')
def gemeinsam(namen, praefix, hoehe):  # gleicher Ausschnitt in der Höhe, damit die Räume nebeneinander auf einer Linie stehen
    B = {n: Image.open(f'{O}/{n}.png').convert('RGBA') for n in namen}; K = {n: b.getbbox() for n, b in B.items()}; o, u = min(k[1] for k in K.values()), max(k[3] for k in K.values())
    for n, b in B.items():
        b = b.crop((K[n][0], o, K[n][2], u)); b = b.resize((round(b.width * hoehe / b.height), hoehe), Image.LANCZOS); schreib(b, praefix + n, 84, alpha_quality=90); masse[(praefix if praefix == 'haus-' else '') + n] = b.size
if 'schnitte' in T: gemeinsam(['ventilator', 'mobil', 'klima'], 'raum-', 860); gemeinsam(['split', 'multi'], 'haus-', 1000)
if 'nacht' in T:
    n = Image.open(f'{O}/nacht.png').convert('RGB'); W, H = n.size; schreib(n.resize((2880, round(2880 * H / W)), Image.LANCZOS), 'nacht', 80)
    b = round(H * 1.2 / .7); k = n.crop((W - b, 0, W, H)); schreib(k.resize((1200, round(1200 * H / b)), Image.LANCZOS), 'nacht-hoch', 78); masse['nacht'], masse['nacht-hoch'] = (2880, round(2880 * H / W)), (1200, round(1200 * H / b))
if 'buero' in T:
    import numpy as np, OpenEXR
    lies = lambda p: OpenEXR.File(p).channels()['RGBA'].pixels.astype(np.float32)
    def eins(f, x):
        L = ('sonne', 'himmel', 'fuell'); g, k = lies(f'{O}/b/{f}-heiss-himmel.exr'), lies(f'{O}/b/{f}-kuehl-himmel.exr'); H, W = g.shape[:2]; h, w = k.shape[:2]
        _, X, Y = min((np.abs(g[y:y + 40, X:X + w, :3] - k[:40, :, :3]).mean(), X, y) for X in range(max(0, int(x * W) - 2), min(W - w, int(x * W) + 2) + 1) for y in range(H - h - 1, H - h + 1)); print(f, 'Ausschnitt', X, Y, w, h, 'von', W, H)
        for n in L:
            b = lies(f'{O}/b/{f}-heiss-{n}.exr'); b[Y:Y + h, X:X + w] = lies(f'{O}/b/{f}-kuehl-{n}.exr'); OpenEXR.File({'compression': OpenEXR.ZIPS_COMPRESSION, 'type': OpenEXR.scanlineimage}, {'RGBA': b}).write(f'{O}/b/{f}-ganzkuehl-{n}.exr')
        for z in ('heiss', 'ganzkuehl'): subprocess.run([sys.executable, str(HIER / 'mischen.py'), '--raum', f'{O}/b/{f}-{z}', '--drau', f'{O}/b/draussen', '--ziel', f'{O}/b/m-{f}-{z}'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        e = '' if f == 'raum' else '-' + f; schreib(Image.open(f'{O}/b/m-{f}-ganzkuehl-kuehl-frei.png'), 'buero' + e, 84, alpha_quality=80); schreib(Image.open(f'{O}/b/m-{f}-heiss-heiss-frei.png'), 'buero-heiss' + e, 78, alpha_quality=80)
    for f, x in (('raum', .76), ('hoch', .36), ('weit', .70)):
        if (len(sys.argv) < 4 or f in sys.argv[3].split(',')) and Path(f'{O}/b/{f}-kuehl-fuell.exr').exists(): eins(f, x)
    b = Image.open(f'{O}/b/m-raum-ganzkuehl-kuehl.png').convert('RGB'); W, H = b.size; s = round(H * .86); schreib(b.crop((W - round(s * 4 / 3), H - s, W, H)).resize((1200, 900), Image.LANCZOS), 'buero-karte', 82)
if 'quiz' in T:
    G = {'wohnung': ('tuerkis', .18), 'haus': ('waermepumpe', .30), 'buero': ('fassade', .35), 'lokal': ('lokal', .46), 'saal': ('saal', .5), 'dach': ('flachdach', .52)}
    for n, (q, y) in G.items():  # Ausschnitt 4:3, y = Mitte in der Höhe
        b = Image.open(Z / f'galerie/{q}.webp').convert('RGB'); W, H = b.size; w = min(W, round(H * 4 / 3)); h = round(w * 3 / 4); o = min(max(0, round(H * y - h / 2)), H - h); l = (W - w) // 2; schreib(b.crop((l, o, l + w, o + h)).resize((640, 480), Image.LANCZOS), 'quiz-' + n, 76)
M.write_text(json.dumps(masse, indent=1) + '\n')
