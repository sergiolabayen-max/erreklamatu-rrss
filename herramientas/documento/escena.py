"""Diseño «escena» (7-8/12/2026): PLANTILLA FIJA de los vídeos verticales (alertas, sentencias y clips de televisión).

La imagen va nítida desde justo detrás del titular hasta abajo y se prolonga hacia arriba con su propio reflejo desenfocado: se ve imagen en
toda la pantalla, no hay bloques de azul liso y las caras quedan entre el titular y los subtítulos. Una sola tarjeta de texto a la vez.

Medidas (vídeo de 1080 x 1920). Salen de las capturas de Sergio en iPhone 16:9 y del cálculo para móviles alargados (ver redes.py):
  TOP 300       nada nuestro por encima: en móviles con muesca el buscador o las pestañas llegan a 250-305
  BASE 1375     los subtítulos acaban aquí: TikTok pone los suyos automáticos en 1382-1540 y su texto desde 1577
  ancho 860     titular (110-970): los móviles alargados recortan hasta 97 px por lado
  ancho 640     por debajo de 620 px (220-860): ahí están los botones de la derecha
"""
import html
from pathlib import Path
W, H = 1080, 1920
TOP, BASE = 300, 1375
IY = 430                       # donde empieza la imagen nítida (se funde en FE píxeles)
FE = 170
NAVY, VERDE, OSC = "#003378", "#00E887", "0,24,60"
SUB = 56                       # cuerpo de los subtítulos

CSS = f"""*{{box-sizing:border-box}} .e{{position:absolute;left:110px;width:860px;text-align:center;color:#fff;font-family:Poppins,sans-serif}}
.ep{{display:inline-block;font:700 28px/1 Poppins;letter-spacing:.16em;text-transform:uppercase;color:{NAVY};background:{VERDE};padding:11px 18px 8px 22px;border-radius:4px}}
.et{{font-weight:700;letter-spacing:-.012em;line-height:1.09;text-wrap:balance;text-shadow:0 2px 5px rgba({OSC},.55),0 4px 26px rgba({OSC},.6)}} .et b{{color:{VERDE};font-weight:700}}
.velo{{position:absolute;inset:0;background:linear-gradient(rgba({OSC},.70),rgba({OSC},.64) 380px,rgba({OSC},.52) 500px,rgba({OSC},.34) 600px,rgba({OSC},.16) 700px,rgba({OSC},.05) 790px,rgba({OSC},0) 870px,rgba({OSC},0) 1380px,rgba({OSC},.30) 1920px)}}
.out{{animation:out .35s ease-in forwards}} @keyframes out{{to{{opacity:0;transform:translateY(-30px)}}}}
.carta{{position:absolute;background:#fff;box-shadow:0 22px 60px rgba(0,12,34,.55);border-radius:6px;overflow:hidden}}
.bar{{position:absolute;background:rgba(0,232,135,.5);transform-origin:left;transform:scaleX(0);animation:s .45s ease-out forwards;mix-blend-mode:multiply}} @keyframes s{{to{{transform:scaleX(1)}}}}"""

# En TikTok la foto de perfil y los botones empiezan en x = 913, y = 504: cualquier renglón que baje de ahí tiene que acabar antes de 905. Se encoge solo.
BOTONES = """<script>window.addEventListener('load',()=>{document.querySelectorAll('[data-bot]').forEach(el=>{
 let k=parseFloat(getComputedStyle(el).fontSize);const mal=()=>{const r=document.createRange();r.selectNodeContents(el);return [...r.getClientRects()].some(q=>q.bottom-k*.35>492&&q.right>905)};
 while(mal()&&k>40){k-=1;el.style.fontSize=k+'px'}});
 // titular de tres renglones: el velo baja con él, para que el verde se lea también sobre fondos claros
 setTimeout(()=>{const b=Math.max(0,...[...document.querySelectorAll('.cab')].map(e=>e.getBoundingClientRect().bottom));if(b>505){const v=document.createElement('div');
 v.style.cssText=`position:absolute;left:0;right:0;top:${b-330}px;height:530px;background:linear-gradient(rgba(0,24,60,0),rgba(0,24,60,.50) 38%,rgba(0,24,60,.50) 60%,rgba(0,24,60,.22) 80%,rgba(0,24,60,0))`;const h=document.querySelector('.cab');h.parentNode.insertBefore(v,h)}},60)})</script>"""

def juntos(t):
    """La cifra y su unidad («4.443 €», «15 horas») no se separan nunca al final de un renglón."""
    import re
    t = re.sub(r"(?<=\w)-(?=(in|out|go)\b)", "\u2060-\u2060", t)      # «check-in» tampoco se parte
    return re.sub(r"(\d) (?=(€|h\b|horas?\b|días?\b|años?\b|minutos?\b|semanas?\b|noches?\b|nudos?|pasajer))", "\\1\u00a0", t)

def cab(pill, tit, tam=88, peq="", lim=660):
    return f"""<div class="e cab" style="top:{TOP}px" data-max="{lim}">{f'<span class="ep">{pill}</span>' if pill else ''}
<div class="et" style="font-size:{tam}px;margin-top:9px" data-bot>{juntos(tit).replace("|", "<br>")}</div>{f'<div data-bot style="margin-top:12px;font:600 40px/1.25 Poppins;text-shadow:0 2px 10px rgba({OSC},.8);text-wrap:balance">{html.escape(peq)}</div>' if peq else ''}</div>{BOTONES}"""

def titular(doc, pill, tit, tam, peq="", extra=""): return doc(f'<div class="velo"></div>{cab(pill, tit, tam, peq)}{extra}', CSS)

def portada(doc, pill, tit, tam, img, dato):
    ex = f"""<div class="e" style="left:170px;width:740px;top:1190px"><div style="display:inline-block;background:{VERDE};color:{NAVY};padding:14px 34px 8px;border-radius:6px;font:700 100px/1.1 Poppins;letter-spacing:-.01em">{html.escape(dato[0])}</div>
<div style="font:700 46px/1.22 Poppins;margin-top:16px;text-wrap:balance;text-shadow:0 2px 8px rgba({OSC},.9),0 0 26px rgba({OSC},.8)">{html.escape(dato[1])}</div></div>""" if dato else ""
    return doc(f'<img src="{Path(img).resolve().as_uri()}" style="position:absolute;inset:0;width:{W}px;height:{H}px"><div class="velo"></div>{cab(pill, tit, tam)}{ex}', CSS)

def documento(doc, pill, rot, frag, marcas, size, t0, t1, cita, etiqueta):
    """Dos tiempos, nunca dos tarjetas a la vez: de t0 a t1 el papel de la sentencia con el subrayado; desde t1 la cita en grande."""
    aw = 1020; pad = 26; k = (aw - 2 * 14) / size[0]; h = round(size[1] * k) + 2 * pad; y = max(490, round(840 - h / 2))
    bar = "".join(f'<div class="bar" style="left:{(b[0]-6)*k:.1f}px;top:{(b[1]-3)*k:.1f}px;height:{(b[3]-b[1]+9)*k:.1f}px;width:{(b[2]-b[0]+12)*k:.1f}px;animation-delay:{t0+.35+.2*i:.2f}s"></div>' for i, b in enumerate(marcas))
    return doc(f"""<div class="velo"></div><div class="fi" style="position:absolute;inset:0;background:linear-gradient(rgba({OSC},.35),rgba({OSC},.6) 480px,rgba({OSC},.55) 1250px,rgba({OSC},.1) 1600px,rgba({OSC},0));animation-delay:{max(0,t0-.2):.2f}s"></div>
<div class="e" style="top:{TOP}px"><span class="ep">{pill}</span><div style="font:600 {min(34, 34 * 94 // max(1, len(rot)))}px/1.28 Poppins;margin:16px -90px 0;text-wrap:balance;text-shadow:0 2px 10px rgba({OSC},.8)">{html.escape(rot)}</div></div>
<div class="out" style="position:absolute;inset:0;animation-delay:{t1-.3:.2f}s"><div class="an" style="position:absolute;inset:0;animation-delay:{t0:.2f}s"><div class="carta" style="left:30px;width:{aw}px;padding:{pad}px 14px;top:{y}px;height:{h}px"><img src="{Path(frag).resolve().as_uri()}" style="width:100%;display:block"><div style="position:absolute;left:14px;top:{pad}px">{bar}</div></div></div></div>
<div class="an carta" data-max="1205" style="left:170px;width:740px;top:490px;padding:32px 56px 24px 32px;border-left:14px solid {VERDE};overflow:visible;animation-delay:{t1:.2f}s">
<div style="font:500 54px/1.27 Lora,serif;color:{NAVY}">{cita}</div><div style="font:700 22px Poppins;letter-spacing:.14em;text-transform:uppercase;margin-top:16px;color:#5a6b8c">{html.escape(etiqueta)}</div></div>""", CSS)

def lista(doc, pill, t, pre):
    fl = "".join(f"""<div class="an fila" style="{'border-left-color:#c9d6f2;' if it.get('no') else ''}animation-delay:{pre+it.get('en',0):.2f}s"><div class="ico"{' style="background:#c9d6f2"' if it.get('no') else ''}>{'✕' if it.get('no') else html.escape(t.get('icono','✓'))}</div><div><div style="font:700 50px/1.1 Poppins;letter-spacing:-.01em">{html.escape(juntos(it['t']))}</div>
<div style="font:500 35px/1.25 Poppins;color:#e4ecff;margin-top:6px">{html.escape(juntos(it['d']))}</div></div></div>""" for it in t["items"])
    ult = pre + max(it.get("en", 0) for it in t["items"]) + .6
    tot = f"""<div class="an" style="background:{VERDE};color:{NAVY};border-radius:6px;padding:15px 28px 9px;animation-delay:{ult:.2f}s"><div style="font:600 34px/1.2 Poppins">{html.escape(t['total'][0])}</div><div style="font:700 88px/1.08 Poppins;letter-spacing:-.015em">{html.escape(t['total'][1])}</div></div>""" if t.get("total") else ""
    return doc(f"""<div class="velo"></div><div style="position:absolute;inset:0;background:linear-gradient(rgba({OSC},.1),rgba({OSC},.35) 560px,rgba({OSC},.35) 1350px,rgba({OSC},0) 1650px)"></div>
<div class="e" style="left:210px;width:660px;top:{TOP}px;display:flex;flex-direction:column;gap:15px" data-max="1375"><div><span class="ep">{pill}</span><div class="et" style="font-size:74px;margin:10px -100px 8px" data-bot>{html.escape(t['cabecera'])}</div></div>{fl}{tot}</div>{BOTONES}""",
    CSS + f""".fila{{display:flex;gap:24px;align-items:center;text-align:left;background:rgba({OSC},.80);border-left:10px solid {VERDE};border-radius:6px;padding:19px 20px}} .ico{{flex:none;width:72px;height:72px;border-radius:50%;background:{VERDE};color:{NAVY};font:700 46px/74px Poppins;text-align:center}}""")

def cierre(doc, c, logo, img=None):
    """Cortinilla: va sobre la última imagen, desenfocada y oscurecida (modo «velado» del fondo), no sobre azul liso."""
    return doc(f"""{f'<img src="{Path(img).resolve().as_uri()}" style="position:absolute;inset:0;width:{W}px;height:{H}px">' if img else ''}<div style="position:absolute;inset:0;background:rgba(0,40,98,.70)"></div><div class="e" style="left:190px;width:700px;top:{TOP+60}px" data-max="1375">
<div class="et" style="font-size:88px;color:{VERDE}">{html.escape(c.get('titulo','¿Te ha pasado?'))}</div><div style="font:600 44px/1.28 Poppins;margin-top:18px;text-wrap:balance">{html.escape(c.get('texto',''))}</div>
<div style="font:700 112px/1 Poppins;letter-spacing:-.02em;margin-top:74px;white-space:nowrap">944 027 596</div><div style="font:600 46px/1.2 Poppins;color:{VERDE};margin-top:16px">erreklamatu.com</div>
<div style="display:inline-block;margin-top:56px;background:{VERDE};color:{NAVY};font:700 36px/1.3 Poppins;padding:16px 30px 13px;border-radius:6px">{'<br>'.join(c.get('lineas') or ['Consulta gratuita', 'Solo cobramos si ganamos'])}</div><div style="margin-top:64px">{logo}</div></div>
<div class="e" style="left:190px;width:640px;margin-left:30px;top:1405px;color:#c9d6f2;font:400 22px/1.35 Poppins">{html.escape(c.get('legal',''))}</div>""", CSS)

def subtitulo(t, color="#fff"):
    """Imagen de 1080 x 300 que se coloca en y = BASE - 240: el texto se apoya abajo, siempre a la misma altura."""
    s = SUB
    return f"""<!doctype html><meta charset="utf-8"><style>body{{width:{W}px;height:300px;background:transparent;margin:0}}</style><body>
<div id="s" style="position:absolute;left:220px;width:640px;bottom:60px;text-align:center;color:{color};font:700 {s}px/1.2 Poppins,sans-serif;letter-spacing:-.01em;text-wrap:balance;-webkit-text-stroke:9px rgba({OSC},.92);paint-order:stroke fill;filter:drop-shadow(0 0 14px rgba({OSC},.75)) drop-shadow(0 0 34px rgba({OSC},.6))">{html.escape(t)}</div>
<script>const e=document.getElementById('s');let k={s};window.addEventListener('load',()=>{{while(e.offsetHeight>{s}*2.5&&k>44)e.style.fontSize=(--k)+'px'}})</script></body>"""

def partir(f, tope=38):
    """Parte una frase larga en subtítulos de dos líneas a cuerpo completo (unos 38 caracteres), mejor tras una coma o antes de una conjunción."""
    if f.startswith("~"): return [f]
    f = juntos(f)
    import re
    fr = re.split(r"(?<=[.?!…:])\s+(?=[¿¡A-ZÁÉÍÓÚÑ«])", f)                # una frase nueva empieza siempre en un subtítulo nuevo, salvo que quepan juntas
    if len(fr) > 1 and len(f) > tope: return [x for q in fr for x in partir(q, tope)]
    if len(f) <= tope: return [f]
    p = f.split(" "); n = -(-len(f) // tope); obj = len(f) / n; mejor = None
    for k in range(1, len(p)):
        a = " ".join(p[:k]); c = abs(len(a) - obj) - (8 if a[-1] in ",;:." else 0) - (4 if p[k].lower() in ("que", "y", "o", "pero", "porque", "para", "en", "de", "con", "sin", "a", "hasta", "mientras") else 0)
        if p[k-1].lower() in ("de", "a", "el", "la", "los", "las", "un", "una", "en", "y", "o", "que", "con", "por", "para", "te", "se", "no", "le", "les", "lo", "al", "del", "tu", "su", "sus", "ni", "si", "más", "muy", "uno", "cada", "sin", "han", "ha", "había", "tiene", "tienes", "tendrá"): c += 8
        if len(a) <= tope and (mejor is None or c < mejor[0]): mejor = (c, k)
    k = mejor[1]; return [" ".join(p[:k])] + partir(" ".join(p[k:]), tope)

def mascara(ruta, y0=IY, y1=H, fe=FE):
    from PIL import Image
    m = Image.new("L", (1, y1 - y0), 255)
    for y in range(fe): m.putpixel((0, y), round(255 * (y / fe) ** 1.3))
    if y1 < H:
        for y in range(fe): m.putpixel((0, y1 - y0 - 1 - y), min(m.getpixel((0, y1 - y0 - 1 - y)), round(255 * y / fe)))
    m.resize((W, y1 - y0)).save(ruta)

def filtro(ent, mask, y0=IY, y1=H, sal="[v]"):
    """ent: etiqueta con el vídeo ya encajado a 1080 x (y1-y0). Devuelve el filtro que lo coloca y lo prolonga con su reflejo desenfocado."""
    h = y1 - y0; ab = H - y1
    g = f"{ent}split=3[e0][e1][e2];[e0]crop={W}:{y0}:0:0,vflip[er];[er][e1]vstack"
    if ab: g = f"{ent}split=4[e0][e1][e2][e3];[e0]crop={W}:{y0}:0:0,vflip[er];[e3]crop={W}:{ab}:0:{h-ab},vflip[eb];[er][e1][eb]vstack=3"
    return g + f",scale=135:240,gblur=sigma=6,scale={W}:{H}:flags=bicubic[ebg];[e2]format=yuva420p[ef];{mask}format=gray,scale={W}:{h}[em];[ef][em]alphamerge[ea];[ebg][ea]overlay=0:{y0}:shortest=1,format=yuv420p{sal}"
