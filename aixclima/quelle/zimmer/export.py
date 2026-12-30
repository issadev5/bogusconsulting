"""Mischt und schreibt die Webbilder. Aufruf: export.py <ordner> (gross oder out)"""
import subprocess, sys, re, os
from pathlib import Path
from PIL import Image
o = sys.argv[1]; V = sys.executable; Z = Path(__file__).resolve().parents[2] / 'public/assets'; B = {}
R = [('raum', 'v'), ('hoch', 'h')] + ([('ohne', 'o')] if os.path.exists(f'{o}/ohne-fuell.exr') else [])
ps = [subprocess.Popen([V, 'mischen.py', '--raum', f'{o}/{r}', '--drau', f'{o}/draussen', '--ziel', f'{o}/{z}'], stdout=subprocess.PIPE, text=True) for r, z in R]
for p, z in zip(ps, 'vho'): t = p.communicate()[0]; B[z] = [int(x) for x in re.search(r'kasten (\d+) (\d+) (\d+) (\d+)', t).groups()]
css = {}
for z, end in (('v', ''), ('h', '-hoch')):
    k = Image.open(f'{o}/{z}-kuehl-frei.png'); h = Image.open(f'{o}/{z}-heiss-frei.png'); a = Image.open(f'{o}/{z}-aussen.png').convert('RGB'); W, H = k.size; b = B[z]
    k.save(Z / f'img/zimmer{end}.webp', quality=84, alpha_quality=80, method=6); h.save(Z / f'img/zimmer-heiss{end}.webp', quality=78, alpha_quality=80, method=6); a.crop(b).save(Z / f'img/aussen{end}.webp', quality=82, method=6)
    css[z] = f'--ax:{b[0] / W * 100:.3f}%;--ay:{b[1] / H * 100:.3f}%;--aw:{(b[2] - b[0]) / W * 100:.3f}%;--ah:{(b[3] - b[1]) / H * 100:.3f}%'
v = Image.open(f'{o}/' + ('o' if len(R) > 2 else 'v') + '-kuehl.png').convert('RGB'); W, H = v.size; q = v.crop((0, int(H * .08), W, int(H * .08) + W // 2)).resize((2200, 1100), Image.LANCZOS); q.save(Z / 'img/zimmer-breit.webp', quality=82, method=6)
P = Z / 'css/stil.css'; s = P.read_text(); s = re.sub(r'\n/\* Fensterkasten \*/.*?/\* Ende \*/', '', s, flags=re.S)
s = s.replace('\n/* Vorstellung und Ablauf */', f'\n/* Fensterkasten */\n.szene{{{css["v"]}}}@media(max-aspect-ratio:4/5){{.szene{{{css["h"]}}}}}\n/* Ende */\n/* Vorstellung und Ablauf */', 1); P.write_text(s)
for n in ('zimmer', 'zimmer-heiss', 'aussen', 'zimmer-hoch', 'zimmer-heiss-hoch', 'aussen-hoch', 'zimmer-breit'): print(n, os.path.getsize(Z / f'img/{n}.webp') // 1024, 'KB')
