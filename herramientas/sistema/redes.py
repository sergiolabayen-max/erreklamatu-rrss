#!/usr/bin/env python3
"""Enseña fotogramas de un vídeo vertical con la interfaz REAL de cada red encima (recortada de las capturas de Sergio, 7/12/2026).
Uso: CAPTURAS=carpeta python3 redes.py salida.png f1.png,f2.png [corto|alto|lleno]
  corto  iPhone 16:9 (750 x 1334): la captura tal cual.
  alto   móvil alargado 19,5:9 (786 x 1704): la misma interfaz anclada arriba, abajo y a la derecha; el vídeo llena hasta la barra de pestañas (recorta 49 px por lado).
  lleno  el peor caso: el vídeo llena toda la pantalla (recorta 97 px por lado).
Las capturas no se suben al repositorio público. X cuenta «al tocar» (limpio): no condiciona el diseño (Sergio, 7/12/2026)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
A = os.environ.get("CAPTURAS", "/mnt/user-data/attachments/4d7bb409-ad4d-5f66-a8cc-cb3a86eb47c8/")
# nombre, captura, (escala, x0, y0), corte inferior, cajas enteras, cajas por brillo
R = [('TikTok','de2c56af',(750/1080,0,0),1211,[(25,958,518,1072),(634,350,732,476),(638,1107,728,1197),(0,1211,750,1334)],[(0,0,750,140),(605,500,750,1065),(20,1085,600,1205)]),
('Instagram','fc240569',(750/1080,0,0),1236,[(0,1236,750,1334)],[(0,0,750,45),(44,65,76,112),(664,65,712,112),(30,1152,106,1205),(50,1038,148,1128),(655,650,725,1200),(110,1165,340,1215)]),
('Facebook','5e267b22',(750/1080,0,-88),1246,[(26,1064,102,1118),(0,1246,750,1334)],[(0,0,750,50),(30,66,62,112),(585,60,735,122),(650,690,730,1118),(110,1060,370,1118)]),
('YouTube','a00e7bcb',(696/1080,26,0),1238,[(30,1084,98,1152),(0,1232,750,1334),(652,1132,720,1200)],[(0,0,750,45),(38,66,68,112),(470,62,525,112),(570,62,620,112),(670,78,710,98),(622,515,750,1105),(105,1100,365,1140),(30,1168,615,1206)]),
('X','5c403c25',(750/1080,0,-49),1236,[(0,1236,750,1334)],[(0,0,750,45)])]
def comp(r, f, modo):
    n, c, (k, x, y), cut, full, br = r; cap = Image.open(A + c + '-image.png').convert('RGB'); v = Image.open(f).convert('RGB')
    W, H = (750, 1334) if modo == 'corto' else (786, 1704); dx, arr, aba = W - 750, 0 if modo == 'corto' else 78, H - 1334 - (0 if modo == 'corto' else 68)
    if modo != 'corto':
        cut = cut + aba; k = max(W / 1080, (cut if modo == 'alto' else H) / 1920); x = round((W - 1080 * k) / 2); y = 0
    b = Image.new('RGB', (W, H)); b.paste(v.resize((round(1080 * k), round(1920 * k)), Image.LANCZOS), (x, y)); ImageDraw.Draw(b).rectangle((0, cut, W, H), fill=0)
    def pos(q): return (q[0] + (dx if q[0] > 375 else 0), q[1] + (arr if 45 <= q[1] < 200 or q[3] == 140 else 0 if q[1] < 45 else aba))
    for q in full: b.paste(cap.crop(q), pos(q))
    for q in br:
        z = cap.crop(q); g = np.asarray(z).astype(float).min(2); b.paste(z, pos(q), Image.fromarray((np.clip((g - 120) / 90, 0, 1) * 255).astype('uint8')))
    return b
if __name__ == '__main__':
    fs = sys.argv[2].split(','); modo = sys.argv[3] if len(sys.argv) > 3 else 'corto'; G = 40; t = [[comp(r, f, modo) for r in R] for f in fs]; w, h = t[0][0].size
    o = Image.new('RGB', (len(R) * (w + G) + G, len(fs) * (h + G) + 120), '#e9edf3'); d = ImageDraw.Draw(o); ft = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', 54)
    for i, r in enumerate(R):
        d.text((G + i * (w + G), 24), r[0], font=ft, fill='#003378')
        for j in range(len(fs)): o.paste(t[j][i], (G + i * (w + G), 120 + j * (h + G)))
    o.resize((o.width // 2, o.height // 2), Image.LANCZOS).save(sys.argv[1])
