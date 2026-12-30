"""Eigener Blick aus dem Fenster je Ort. Schreibt aussen-<ort>.webp und aussen-hoch-<ort>.webp, das Zimmer bleibt gleich.
Aufruf: ausblick.py <ordner mit raum-*.exr und hoch-*.exr> <ordner mit <ort>.exr aus draussen.py --ort> ort,ort,…"""
import subprocess, sys, re, os, tempfile
from pathlib import Path
from PIL import Image
raum, drau, orte = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
Z = Path(os.environ.get('ZIEL', Path(__file__).resolve().parents[2] / 'public/assets/img')); HIER = Path(__file__).parent
with tempfile.TemporaryDirectory() as t:
    for ort in orte:
        ps = {f: subprocess.Popen([sys.executable, str(HIER / 'mischen.py'), '--raum', f'{raum}/{f}', '--drau', f'{drau}/{ort}', '--ziel', f'{t}/{ort}-{f}'], stdout=subprocess.PIPE, text=True) for f in ('raum', 'hoch')}
        for f, p in ps.items():
            b = [int(x) for x in re.search(r'kasten (\d+) (\d+) (\d+) (\d+)', p.communicate()[0]).groups()]
            z = Z / f"aussen{'-hoch' if f == 'hoch' else ''}-{ort}.webp"; im = Image.open(f'{t}/{ort}-{f}-aussen.png').convert('RGB').crop(b); im.save(z, quality=82, method=6); print(z.name, im.size, os.path.getsize(z) // 1024, 'KB')
