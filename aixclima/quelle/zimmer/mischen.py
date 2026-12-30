"""Lichtdurchgänge mischen: heiß (Anlage aus) und kühl (Anlage an), draußen bleibt heiß."""
import numpy as np, sys, argparse
from PIL import Image, ImageFilter
import bpy
P = argparse.ArgumentParser(); P.add_argument('--raum', default='out/raum'); P.add_argument('--drau', default='out/draussen'); P.add_argument('--ziel', default='out/v'); P.add_argument('--fenster', default=None); a = P.parse_args()
def exr(p):
    i = bpy.data.images.load(p); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; x = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(x); return x.reshape(h, w, 4)[::-1].copy()
def ton(x, sat=1.0, kontrast=1.0):
    x = np.maximum(x, 0); l = (x @ np.array([.2126, .7152, .0722], np.float32))[..., None]; x = np.maximum(l + (x - l) * sat, 0); A, B, C, DD, E = 2.51, .03, 2.43, .59, .14; y = np.clip((x * (A * x + B)) / (x * (C * x + DD) + E), 0, 1); y = y ** (1 / 2.2); return np.clip(.5 + (y - .5) * kontrast, 0, 1)
import os; ab = os.path.abspath
S, H, F = [exr(ab(f'{a.raum}-{n}.exr')) for n in ('sonne', 'himmel', 'fuell')]; al = 1 - np.clip(S[..., 3:], 0, 1); S, H, F = S[..., :3], H[..., :3], F[..., :3]
print('Mittel', S.mean(), H.mean(), F.mean(), 'Wand', S[100, 300], H[100, 300], F[100, 300]); EV = 1.0
f3 = lambda *c: np.array(c, np.float32)
kuehl = S * f3(1.0, .95, .84) * .72 + H * f3(.72, .95, 1.10) * 1.05 + F * f3(.735, .925, 1.05) * 2.1
heiss = S * f3(1.0, .62, .25) * 1.6 + H * f3(1.0, .56, .20) * 1.8 + F * f3(1.0, .555, .205) * 1.2
def ton2(x):  # weiche Schulter, helle Wände bleiben hell
    x = np.maximum(x, 0); y = np.where(x < .55, x, .55 + .45 * (1 - np.exp(-(x - .55) / .45))); return np.clip(y, 0, 1) ** (1 / 2.2)
def glut(y, licht, r, st, farbe):  # Licht blutet vom Fenster ins Zimmer
    g = Image.fromarray((np.clip(licht, 0, 1) * 255).astype(np.uint8)); o = np.zeros(y.shape[:2], np.float32)
    for k, q in ((1, .5), (3, .32), (8, .3)): o += np.asarray(g.filter(ImageFilter.GaussianBlur(float(r) * k)), np.float32) / 255 * q
    return 1 - (1 - y) * (1 - np.clip(o[..., None] * st * farbe, 0, 1))
d = ton(exr(ab(a.drau + '.exr'))[..., :3] * 1.0, 1.12, 1.05); D = Image.fromarray((d * 255).astype(np.uint8)); D.save(a.drau + '-ton.png')
ys, xs = np.where(al[..., 0] > .5); x0, x1, y0, y1 = [int(v) for v in (xs.min(), xs.max(), ys.min(), ys.max())]; print('fenster', x0, y0, x1, y1, al.shape)
W, h = x1 - x0 + 1, y1 - y0 + 1; m = int(W * .06); g = max(W + 2 * m, h + 2 * m); q = D.resize((int(g * D.width / D.height), g), Image.LANCZOS); cx = q.width // 2; q = q.crop((cx - (W + 2 * m) // 2, 0, cx - (W + 2 * m) // 2 + W + 2 * m, h + 2 * m)).filter(ImageFilter.GaussianBlur(float(W) / 420))
hg = np.zeros((*al.shape[:2], 3), np.float32); oy, ox = max(0, y0 - m), max(0, x0 - m); qq = np.asarray(q, np.float32) / 255; hh = min(qq.shape[0], hg.shape[0] - oy); ww = min(qq.shape[1], hg.shape[1] - ox); hg[oy:oy + hh, ox:ox + ww] = qq[:hh, :ww]
r = min(al.shape[1], al.shape[0] * 16 / 9) / 260
korn = np.random.default_rng(1).normal(0, .0042, (*al.shape[:2], 1)).astype(np.float32)
for n, x, st, fa in (('kuehl', kuehl, .34, f3(1, .93, .80)), ('heiss', heiss, .95, f3(1, .74, .36))):
    t = glut(ton2(x), al[..., 0], r, st, fa) + korn; y = t * (1 - al) + hg * al
    Image.fromarray((np.clip(y, 0, 1) * 255).astype(np.uint8)).save(f'{a.ziel}-{n}.png'); Image.fromarray((np.clip(np.concatenate([t, 1 - al], -1), 0, 1) * 255).astype(np.uint8), 'RGBA').save(f'{a.ziel}-{n}-frei.png')
Image.fromarray((hg * 255).astype(np.uint8)).save(f'{a.ziel}-aussen.png'); print('kasten', ox, oy, ox + ww, oy + hh)
