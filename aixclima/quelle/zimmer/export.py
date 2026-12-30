"""Mischt die Lichtdurchgänge und schreibt die Webbilder samt Fensterlage im CSS.
Aufruf: export.py <ordner> [formate], Formate: raum,hoch,ohne,weit,weitohne (ohne Angabe alle)"""
import subprocess, sys, re, os
from pathlib import Path
from PIL import Image
o = sys.argv[1]; F = sys.argv[2].split(',') if len(sys.argv) > 2 else ['raum', 'hoch', 'ohne', 'weit', 'weitohne']
Z = Path(__file__).resolve().parents[2] / 'public/assets'; MEDIEN = {'raum': '', 'hoch': '(max-aspect-ratio:1/1)', 'weit': '(min-aspect-ratio:15/8)'}; ENDE = {'raum': '', 'hoch': '-hoch', 'weit': '-weit'}
def schreib(im, n, q, **k): im.save(Z / f'img/{n}.webp', quality=q, method=6, **k); print(n, im.size, os.path.getsize(Z / f'img/{n}.webp') // 1024, 'KB')
ps = {f: subprocess.Popen([sys.executable, 'mischen.py', '--raum', f'{o}/{f}', '--drau', f'{o}/draussen', '--ziel', f'{o}/m-{f}'], stdout=subprocess.PIPE, text=True) for f in F}
for f, p in ps.items():
    b = [int(x) for x in re.search(r'kasten (\d+) (\d+) (\d+) (\d+)', p.communicate()[0]).groups()]; ganz = Image.open(f'{o}/m-{f}-kuehl.png').convert('RGB'); W, H = ganz.size
    if f == 'ohne': schreib(ganz.crop((0, int(H * .08), W, int(H * .08) + W // 2)).resize((2200, 1100), Image.LANCZOS), 'zimmer-breit', 82); continue
    if f == 'weitohne': schreib(ganz, 'zimmer-titel-weit', 80); continue
    schreib(Image.open(f'{o}/m-{f}-kuehl-frei.png'), 'zimmer' + ENDE[f], 84, alpha_quality=80); schreib(Image.open(f'{o}/m-{f}-heiss-frei.png'), 'zimmer-heiss' + ENDE[f], 78, alpha_quality=80)
    if f != 'weit': schreib(Image.open(f'{o}/m-{f}-aussen.png').convert('RGB').crop(b), 'aussen' + ENDE[f], 82)  # weit nutzt den Ausblick von raum
    r = f'.szene{{--ax:{b[0] / W * 100:.3f}%;--ay:{b[1] / H * 100:.3f}%;--aw:{(b[2] - b[0]) / W * 100:.3f}%;--ah:{(b[3] - b[1]) / H * 100:.3f}%}}'; r = f'/* {f} */' + (f'@media{MEDIEN[f]}{{{r}}}' if MEDIEN[f] else r)
    P = Z / 'css/stil.css'; s = P.read_text(); s, n = re.subn(rf'(?m)^/\* {f} \*/.*$', lambda _: r, s); assert n == 1, f; P.write_text(s)
