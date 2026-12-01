#!/usr/bin/env python3
"""Convierte un carrusel (láminas 1080x1350 hechas con carrusel.py y "video": true) en un vídeo vertical 1080x1920
con la sintonía de la marca. La portada sale de <id>-x.png (sin «Desliza»). Cada lámina dura según sus palabras (0,6 s + palabras/4,3).
Uso: python3 carrusel-a-video-generico.py spec.json carpeta_laminas salida.mp4   (la spec con un solo carrusel)
Copia generalizada de carrusel-a-video.py (PUB-0306), 1/12/2026."""
import json,re,subprocess,os,sys,tempfile
from PIL import Image
spec,carp,salida=sys.argv[1:4]
sp=json.load(open(spec))[0]; ID=sp['id']; aqui=os.path.dirname(os.path.abspath(__file__))
def palabras(s):
    t=" ".join(str(x) for k,v in s.items() if k not in("tipo","num","ref") for x in (v if isinstance(v,list) else [v]))
    return len(re.sub(r"[\*\[\]',]"," ",t).split())
tmp=tempfile.mkdtemp(); lst=[]; durs=[]
for i,s in enumerate(sp['slides'],1):
    im=Image.open(f'{carp}/{ID}-x.png' if i==1 else f'{carp}/{ID}-{i:02d}.png').convert('RGB'); bg=im.getpixel((5,5))
    E=0.82; im=im.resize((int(1080*E),int(1350*E)),Image.LANCZOS)  # deja libre la columna de iconos de TikTok/Shorts (x>~940) y el pie (y>~1550)
    C=Image.new('RGB',(1080,1920),bg); C.paste(im,(40,(1920-im.size[1])//2-20)); p=f'{tmp}/{i:02d}.png'; C.save(p)
    d=round(0.6+palabras(s)/4.3,2); durs.append(d); lst.append((p,d))
tot=round(sum(durs),2); print(durs,tot)
subprocess.run(['python3',os.path.join(aqui,'sintonia.py'),f'{tmp}/m.wav',str(tot),'viva',str(durs[-1])],check=True)
with open(f'{tmp}/l.txt','w') as F:
    for f,d in lst: F.write(f"file '{f}'\nduration {d}\n")
    F.write(f"file '{lst[-1][0]}'\n")
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{tmp}/l.txt','-i',f'{tmp}/m.wav','-vf','fps=30,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-b:a','128k','-t',str(tot),'-movflags','+faststart',salida],check=True)
print('ok',salida)
