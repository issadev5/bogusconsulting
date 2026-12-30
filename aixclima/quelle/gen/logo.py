import numpy as np, potrace
from PIL import Image
im=Image.open('../site/img/2023_05_logo-small-clear.png').convert('RGBA'); k=6; A=np.asarray(im.split()[3].resize((im.width*k,im.height*k),Image.LANCZOS))>118
pl=potrace.Bitmap(A).trace(turdsize=20,alphamax=1.05,opttolerance=.6); d=[]
f=lambda p:f'{p.x/k:.2f} {p.y/k:.2f}'
paths=[]
for c in list(pl)[1:]:
    s=f'M{f(c.start_point)}'
    for g in c.segments: s+= f'L{f(g.c)}L{f(g.end_point)}' if g.is_corner else f'C{f(g.c1)} {f(g.c2)} {f(g.end_point)}'
    paths.append(s+'Z')
open('gen/logo.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {im.width} {im.height}" fill="#1c5aa6"><path fill-rule="evenodd" d="{"".join(paths)}"/></svg>'); print(len(''.join(paths)),len(paths))
