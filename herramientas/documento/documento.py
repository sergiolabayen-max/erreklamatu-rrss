#!/usr/bin/env python3
"""«El documento, subrayado» (29/10/2026): vídeo vertical con un fragmento real de una sentencia del despacho,
anonimizado, con la frase clave subrayada en verde, la explicación y el cierre de marca.

Uso:
  python3 documento.py ocr pagina.png                   -> pagina.tsv (tesseract, castellano)
  python3 documento.py recorte spec.json carpeta        -> fragmento anonimizado + vista previa con el subrayado
  python3 documento.py todo spec.json carpeta           -> voz + recorte + vídeo 1080 × 1920
  python3 documento.py video spec.json carpeta          -> solo el montaje del vídeo

Spec (JSON):
{
 "id": "D1-athletic", "categoria": "UN CASO REAL", "juzgado": "Juzgado de Primera Instancia n.º 9 de Bilbao",
 "pagina": "/ruta/LOCAL/a/la/pagina.png",       # NUNCA en el repositorio: las sentencias tienen datos personales
 "subrayar": ["con mas claridad en el caso de los billetes perdidos", "procede estimar la plena compatibilidad ..."],
 "ocultar": [],   # palabras que se tapan siempre; los nombres de clientes van en sentencias/<pdf>.ocultar.txt (solo en el Mac) (además de fechas, DNI, CSV, NIG…)
 "margen": [260, 240],                          # píxeles por encima y por debajo de lo subrayado
 "gancho": ["Perdieron el partido del Athletic.", "El juez les devolvió las entradas."],
 "tramos": [ {"tipo": "doc", "subrayado": false, "voz": "...mp3", "subtitulos": [...]},
             {"tipo": "doc", "subrayado": true, ...},
             {"tipo": "texto", "grande": "250 € + entradas + taxi", "pequeno": "...", "voz": ..., "subtitulos": [...]} ],
 "cierre": {...como en comic.py...}, "musica": "../../../recursos/musica/musica-lofi-100bpm.mp3"
}
La imagen del documento sale ya anonimizada del paso «recorte»; el vídeo nunca usa la página original.
"""
import json, os, re, sys, subprocess, unicodedata, html
from pathlib import Path
from difflib import SequenceMatcher
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "comics"))
import comic
from comic import run, dur, css, logo_caja, cierre_html, subtitulo_html, Navegador, NAVY, VERDE, VW, VH

TESS = os.environ.get("TESSDATA", "/tmp/tess" if os.path.isdir("/tmp/tess") else "/usr/share/tesseract-ocr/5/tessdata")
SENSIBLE = [r"^\d{1,2}/\d{1,2}/\d{2,4}$", r"\d{6,}", r"^[XYZ]?-?\d{7,8}-?[A-Z]$", r"CSV", r"NIG", r"^(1\.9|2\.0)\d{2}[,.]?$"]  # fechas, números largos, DNI/NIE, años (también «2.021»)

def norm(w): return re.sub(r"[^a-z0-9€]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode())

def ocr(png):
    tsv = Path(png).with_suffix(".tsv")
    if not tsv.exists():
        run("tesseract", png, str(tsv)[:-4], "-l", "spa", "--tessdata-dir", TESS, "-c", "tessedit_create_tsv=1", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    words = []
    for ln in open(tsv, encoding="utf8").read().splitlines()[1:]:
        c = ln.split("\t")
        if len(c) < 12 or not c[11].strip(): continue
        words.append(dict(t=c[11], n=norm(c[11]), x=int(c[6]), y=int(c[7]), w=int(c[8]), h=int(c[9]), line=(c[2], c[3], c[4])))
    return words

def buscar(words, frase):
    """Secuencia de palabras que mejor casa con la frase (tolera errores del OCR). Devuelve sus índices."""
    obj = [norm(w) for w in frase.split() if norm(w)]
    best = (0, None)
    for i in range(len(words) - len(obj) + 1):
        cand = [words[i + k]["n"] for k in range(len(obj))]
        s = SequenceMatcher(None, " ".join(obj), " ".join(cand)).ratio()
        if s > best[0]: best = (s, list(range(i, i + len(obj))))
    if best[0] < 0.8: raise SystemExit(f"No encuentro «{frase}» (mejor parecido {best[0]:.2f})")
    return best[1]

def cajas_por_linea(words, idx):
    lines = {}
    for i in idx:
        w = words[i]; k = w["line"]
        a = lines.setdefault(k, [w["x"], w["y"], w["x"] + w["w"], w["y"] + w["h"]])
        a[0] = min(a[0], w["x"]); a[1] = min(a[1], w["y"]); a[2] = max(a[2], w["x"] + w["w"]); a[3] = max(a[3], w["y"] + w["h"])
    return sorted(lines.values(), key=lambda b: b[1])

def recortes(spec, out):
    """Versión 3 (30/10/2026): cada tramo «doc» puede llevar su propio fragmento (pagina_num, subrayar, cita, margen).
    Así el vídeo puede enseñar dos o tres pasajes de la sentencia, no uno solo."""
    hechos = 0
    for n, t in enumerate(spec["tramos"], 1):
        if t["tipo"] == "doc" and t.get("subrayar"):
            sub = dict(spec); sub.update({k: t[k] for k in ("pagina_num", "subrayar", "margen", "columna", "ocultar", "pdf") if k in t}); sub.pop("pagina", None)
            recorte(sub, out, f"-{n:02d}"); hechos += 1
    if not hechos and spec.get("pdf"): recorte(spec, out)   # sin sentencia (p. ej. alertas): no hay recorte

def recorte(spec, out, suf=""):
    from PIL import Image, ImageDraw
    pg = spec.get("pagina")
    if not pg or not os.path.exists(pg):          # se rasteriza desde el PDF de la carpeta «sentencias» del Mac (nunca se sube al repositorio)
        pdf = os.path.join(os.environ.get("SENTENCIAS", "/mnt/user-data/uploads/Magnific/sentencias"), spec["pdf"])
        pg = f"{out}/pagina{suf}"; run("pdftoppm", "-r", 200, "-png", "-f", spec["pagina_num"], "-l", spec["pagina_num"], "-singlefile", pdf, pg); pg += ".png"
    words = ocr(pg); im = Image.open(pg).convert("RGB")
    marcas = []
    for f in spec["subrayar"]: marcas += cajas_por_linea(words, buscar(words, f))
    top = min(b[1] for b in marcas) - spec.get("margen", [260, 240])[0]; bot = max(b[3] for b in marcas) + spec.get("margen", [260, 240])[1]
    X0, X1 = spec.get("columna", [245, 1565])                     # fuera queda el margen con firmas, CSV y sellos
    top = max(0, top); bot = min(im.height, bot)
    # se ajusta a líneas completas: ninguna línea cortada arriba o abajo
    X0_, X1_ = spec.get("columna", [245, 1565]); lineas = {}
    for w in words:
        if X0_ <= w["x"] <= X1_:
            l = lineas.setdefault(w["line"], [w["y"], w["y"] + w["h"]]); l[0] = min(l[0], w["y"]); l[1] = max(l[1], w["y"] + w["h"])
    dentro = [l for l in lineas.values() if l[0] >= top and l[1] <= bot]
    if dentro:
        t0 = min(l[0] for l in dentro); b0 = max(l[1] for l in dentro)
        arriba = [l[1] for l in lineas.values() if l[1] < t0]; abajo = [l[0] for l in lineas.values() if l[0] > b0]
        top = max(0, t0 - 14, (max(arriba) + 3) if arriba else 0)
        bot = min(im.height, b0 + 16, (min(abajo) - 3) if abajo else im.height)
    ws = [w for w in words if re.search(r"\w{2}", w["t"]) and X0_ <= w["x"] and w["x"] + w["w"] <= X1_ and top <= w["y"] and w["y"] + w["h"] <= bot]
    if ws:             # sin márgenes en blanco a los lados: la letra se ve más grande
        X0 = max(X0, min(w["x"] for w in ws) - 26); X1 = min(X1, max(w["x"] + w["w"] for w in ws) + 26)
    d = ImageDraw.Draw(im); tapadas = []
    ocultar = [norm(x) for x in spec.get("ocultar", [])]
    loc = os.path.join(os.environ.get("SENTENCIAS", "/mnt/user-data/uploads/Magnific/sentencias"), spec.get("pdf", "x").replace(".pdf", ".ocultar.txt"))
    if os.path.exists(loc): ocultar += [norm(x) for x in open(loc, encoding="utf8").read().split()]   # nombres de clientes: solo en el Mac, nunca en el repositorio
    # partículas de un apellido compuesto («De La») entre dos palabras tapadas: también se tapan (solo con mayúscula, para no tocar «de» en las fechas)
    tap = [w["n"] in ocultar or any(re.search(p, w["t"]) for p in SENSIBLE) for w in words]
    for i, w in enumerate(words):
        j = i
        while j < len(words) and words[j]["t"] in ("De", "Del", "La", "Las", "Los"): j += 1
        if j > i and i and tap[i - 1] and j < len(words) and tap[j]: tap[i:j] = [True] * (j - i)
    for w, tw in zip(words, tap):
        if not (top <= w["y"] <= bot): continue
        if tw:
            d.rectangle([w["x"] - 4, w["y"] - 4, w["x"] + w["w"] + 4, w["y"] + w["h"] + 4], fill=(20, 20, 20)); tapadas.append(w["t"])
    frag = im.crop((X0, top, X1, bot))
    frag.save(f"{out}/fragmento{suf}.png")
    rel = [[b[0] - X0, b[1] - top, b[2] - X0, b[3] - top] for b in marcas]
    json.dump(dict(size=frag.size, marcas=rel, tapadas=tapadas), open(f"{out}/fragmento{suf}.json", "w"), ensure_ascii=False)
    prev = frag.copy(); dp = ImageDraw.Draw(prev, "RGBA")
    for b in rel: dp.rectangle([b[0] - 6, b[1] - 2, b[2] + 6, b[3] + 6], fill=(62, 233, 140, 110))
    prev.save(f"{out}/fragmento{suf}-previa.png")
    print("fragmento" + suf, frag.size, "líneas subrayadas", len(rel), "tapadas", tapadas)

# ---------- vídeo (versión 2, 29/10/2026, tras las correcciones de Sergio a PUB-0520) ----------
# Cada tramo = fondo de vídeo de archivo (aeropuerto, avión…) + una capa HTML transparente animada encima.
#  - «gancho»: vídeo a pantalla completa con el titular descriptivo (se entiende solo, sin la voz).
#  - «doc»: primero el vídeo; la sentencia entra justo cuando se subraya («doc_entra», segundos desde que empieza la voz).
#  - «lista»: lo que concedió el juez, partida a partida, al ritmo de la voz («en»), y el total.
#  - «consejo»: vídeo enmarcado arriba y el consejo en grande debajo.
# El rótulo de la sentencia es «Sentencia del <juzgado> · <fecha>». Los vídeos de archivo están en la carpeta
# Magnific/stock del Mac (licencia de Magnific: no se suben al repositorio público); procedencia en recursos/stock/FUENTES.md.
DW = 1000   # ancho de la sentencia en el vídeo
STOCK = os.environ.get("STOCK", "/mnt/user-data/uploads/Magnific/stock")

def _cat(spec): return html.escape(spec.get("categoria", "UN CASO REAL"))

# Estilo (decidido con Sergio el 29/10/2026): el de la marca, igual que infografías, carruseles y clips.
#  - Titulares en Poppins Bold (700), nunca Black; colores de marca #003378 y #00E887.
#  - Etiquetas como el antetítulo de las infografías: mayúsculas, verde, espaciado .2em.
#  - ÚNICA excepción: la cita literal de la sentencia va en Lora redonda (serif), para separar la voz del juez de la nuestra.
#    La serif es SOLO para texto literal de sentencias; no se usa en ningún otro sitio.
FD = Path(__file__).resolve().parent / "fuentes"
ESTILO = f"""@font-face{{font-family:Lora;src:url({(FD/'Lora-Variable.ttf').as_uri()})}}
.tit{{font-family:Poppins,sans-serif;font-weight:700;letter-spacing:-.01em;line-height:1.1;text-shadow:0 4px 18px rgba(0,0,0,.35)}}
.pill{{font:700 32px Poppins;letter-spacing:.2em;text-transform:uppercase;color:{NAVY};background:{VERDE};padding:12px 20px 10px;border-radius:4px}}
.lbl{{font:700 24px Poppins;letter-spacing:.2em;text-transform:uppercase;color:{VERDE}}}"""

def _doc(cuerpo, extra_css=""):
    return f"""<!doctype html><meta charset="utf-8"><style>{css().replace('{W}', str(VW)).replace('{H}', str(VH))}
body{{background:transparent}}
.an{{opacity:0;animation:ap .45s ease-out forwards}} @keyframes ap{{from{{opacity:0;transform:translateY(40px)}}to{{opacity:1;transform:none}}}}
.fi{{opacity:0;animation:fi .5s ease-out forwards}} @keyframes fi{{to{{opacity:1}}}}
.pie{{position:absolute;left:0;right:0;bottom:0;height:560px;background:linear-gradient(rgba(11,31,68,0),rgba(11,31,68,.88) 45%)}}
.top{{position:absolute;left:60px;right:60px;top:120px;display:flex;justify-content:space-between;align-items:center}}
{ESTILO}
{extra_css}</style><body>{cuerpo}</body>"""

def capa_gancho(spec, fondo_img=None):
    """Titular del arranque. Con fondo_img es la portada (miniatura): foto a sangre y, abajo, el dato clave en una franja,
    para que no quede ningún hueco vacío (corrección de Sergio, 30/10/2026). «portada_foto_y» (0-100) encuadra la foto."""
    t = spec["titulo"]
    bg = (f'<img src="{Path(fondo_img).resolve().as_uri()}" style="position:absolute;inset:0;width:{VW}px;height:{VH}px;object-fit:cover;'
          f'object-position:{spec.get("portada_foto_x", 50)}% {spec.get("portada_foto_y", 50)}%">') if fondo_img else ""
    if fondo_img and spec.get("portada_modo") == "marco":   # foto apaisada entera en el centro, sobre una copia desenfocada (como el modo «marco» del vídeo)
        u = Path(fondo_img).resolve().as_uri()
        bg = (f'<img src="{u}" style="position:absolute;inset:0;width:{VW}px;height:{VH}px;object-fit:cover;filter:blur(30px) brightness(.7)">'
              f'<img src="{u}" style="position:absolute;left:0;top:{spec.get("portada_marco_y", 640)}px;width:{VW}px;height:{round(VW*9/16)}px;object-fit:cover">')
    dato = spec.get("portada_dato")
    franja = (f"""<div style="position:absolute;left:0;right:0;bottom:0;padding:70px 60px 120px;background:linear-gradient(rgba(11,31,68,0),rgba(11,31,68,.92) 30%);text-align:center">
<div style="display:inline-block;background:{VERDE};color:{NAVY};padding:18px 36px 14px;box-shadow:8px 8px 0 rgba(0,0,0,.35)"><div class="tit" style="font-size:104px;text-shadow:none">{html.escape(dato[0])}</div></div>
<div style="font:700 42px/1.25 Poppins,sans-serif;color:#fff;margin-top:26px">{html.escape(dato[1])}</div>
<div class="lbl" style="margin-top:22px;color:#cfe0ff">{html.escape(spec.get("portada_pie", "Sentencia real · Caso de ERREKLAMATU"))}</div></div>""") if (fondo_img and dato) else '<div class="pie"></div>'
    return _doc(f"""{bg}{franja}
<div style="position:absolute;left:0;right:0;top:0;padding:120px 60px 170px;background:linear-gradient(rgba(11,31,68,.95) 72%,rgba(11,31,68,0));display:flex;flex-direction:column;gap:34px">
<div style="display:flex;justify-content:space-between;align-items:center">{logo_caja(84)}<div class="pill">{_cat(spec)}</div></div>
<div class="tit" style="font-size:{spec.get('titulo_tam', 82)}px;color:#fff;margin-top:20px">{html.escape(t[0])}</div>
<div style="font:700 48px/1.25 Poppins,sans-serif;color:{VERDE}">{comic.marcado(t[1]).replace('<b>', '<b style="color:#fff">')}</div></div>""")

def capa_doc(spec, frag_png, marcas, size, t0, cita=None):
    """La sentencia entra en t0 (s); el subrayado empieza 0,5 s después y la cita literal, tras el subrayado."""
    k = DW / size[0]; h = round(size[1] * k); top = 440
    barras = "".join(f'<div class="bar" style="left:{(b[0]-6)*k}px;top:{(b[1]-2)*k}px;height:{(b[3]-b[1]+8)*k}px;width:{(b[2]-b[0]+12)*k}px;animation-delay:{t0+0.4+0.25*i:.2f}s"></div>' for i, b in enumerate(marcas))
    tc = t0 + 0.4 + 0.25 * len(marcas) + 0.2
    rot = spec.get("rotulo") or f"Sentencia del {spec.get('juzgado','')} · {spec.get('fecha','')}"   # «rotulo»: otro documento (p. ej. una demanda, 02/11/2026)
    cita = cita if cita is not None else spec.get("cita", "")
    return _doc(f"""<div class="fi" style="position:absolute;inset:0;background:rgba(11,31,68,.86);animation-delay:{t0-0.15:.2f}s"></div>
<div class="pie"></div>
<div class="top">{logo_caja(84)}<div class="pill">{_cat(spec)}</div></div>
<div class="an" style="position:absolute;left:60px;right:60px;top:300px;color:#fff;font:700 38px/1.3 Poppins;animation-delay:{t0:.2f}s">{html.escape(rot)}</div>
<div class="an card" style="top:{top}px;height:{h}px;animation-delay:{t0:.2f}s"><img src="{Path(frag_png).resolve().as_uri()}">{barras}</div>
<div class="an" style="position:absolute;left:50px;right:50px;top:{top + h + 50}px;background:#fff;border-left:16px solid {VERDE};padding:26px 32px;box-shadow:0 14px 34px rgba(0,0,0,.45);animation-delay:{tc:.2f}s">
<div style="font:500 44px/1.36 Lora,serif;color:{NAVY}">{comic.marcado(cita).replace('<b>','<b style="background:rgba(0,232,135,.55);color:#003378">')}</div>
<div class="lbl" style="margin-top:16px;color:#5a6b8c;font-size:22px">{html.escape(spec.get("cita_etiqueta", "Texto literal de la sentencia"))}</div></div>""",
f""".card{{position:absolute;left:{(VW-DW)//2}px;width:{DW}px;background:#fff;box-shadow:0 18px 40px rgba(0,0,0,.5)}} .card img{{width:100%;height:100%;display:block}}
.bar{{position:absolute;background:rgba(0,232,135,.5);transform-origin:left;transform:scaleX(0);animation:s .45s ease-out forwards;mix-blend-mode:multiply}}
@keyframes s{{to{{transform:scaleX(1)}}}}""")

def capa_lista(spec, t, pre):
    # Ajuste a la zona segura (3/11/2026, PUB-0520): con 5 partidas o una de dos líneas, el total
    # caía bajo la interfaz de las redes. Con muchas filas se compacta todo para que el total
    # termine por encima de y≈1480 (las plataformas tapan la franja inferior).
    n = len(t["items"])
    largo = sum(len(it['t']) > 22 for it in t["items"])
    denso = n >= 5 or (n == 4 and largo)
    ft, fd, pad, gap, ico, fc, ftot = (50, 31, 20, 20, 70, 54, 76) if denso else (62, 38, 34, 40, 90, 64, 88)
    filas = "".join(f"""<div class="an fila" style="animation-delay:{pre + it.get('en', 0):.2f}s"><div class="ico">{html.escape(t.get("icono", "✓"))}</div>
<div><div class="tit" style="font-size:{ft}px;color:#fff">{html.escape(it['t'])}</div><div style="font:600 {fd}px/1.25 Poppins;color:#dfe8ff;margin-top:4px">{html.escape(it['d'])}</div></div></div>""" for it in t["items"])
    ult = pre + max(it.get("en", 0) for it in t["items"]) + 0.6
    return _doc(f"""<div style="position:absolute;inset:0;background:rgba(11,31,68,.72)"></div><div class="pie"></div>
<div style="position:absolute;left:60px;right:60px;top:130px;display:flex;flex-direction:column;gap:{gap}px">
<div style="display:flex;justify-content:space-between;align-items:center">{logo_caja(84)}<div class="pill">{_cat(spec)}</div></div>
<div class="tit" style="font-size:{fc}px;color:#fff;margin:10px 0 4px">{html.escape(t['cabecera'])}</div>
{filas}
<div class="an" style="margin-top:8px;background:{VERDE};color:{NAVY};padding:20px 30px;box-shadow:8px 8px 0 rgba(0,0,0,.4);animation-delay:{ult:.2f}s">
<div style="font:600 32px Poppins">{html.escape(t['total'][0])}</div><div class="tit" style="font-size:{ftot}px;text-shadow:none">{html.escape(t['total'][1])}</div></div></div>""",
f""".fila{{display:flex;gap:26px;align-items:center;background:rgba(255,255,255,.10);border-left:10px solid {VERDE};padding:{pad}px 28px}}
.ico{{flex:none;width:{ico}px;height:{ico}px;border-radius:50%;background:{VERDE};color:{NAVY};font:700 {int(ico*.66)}px/{ico}px Poppins;text-align:center}}""")

def capa_consejo(spec, t):
    # «num» (opcional): etiqueta numerada encima del titular, para vídeos de consejos (p. ej. «ERROR 1 DE 5»)
    y = t.get('marco_y', MARCO_Y) + MARCO_H + 70
    return _doc(f"""<div class="pie"></div>
<div class="top">{logo_caja(84)}<div class="pill">{_cat(spec)}</div></div>
<div style="position:absolute;left:60px;right:60px;top:{y}px;text-align:center">
{f'<div style="display:inline-block;margin-bottom:26px;background:{VERDE};color:{NAVY};font:800 40px Poppins;letter-spacing:2px;padding:10px 28px 6px">{html.escape(t["num"])}</div>' if t.get('num') else ''}
<div class="tit" style="font-size:{t.get('tam', 92)}px;color:#fff">{comic.marcado(t['grande']).replace('<b>', f'<b style="color:{VERDE}">')}</div>
<div style="margin-top:26px;color:#fff;font:700 46px/1.3 Poppins">{html.escape(t.get('pequeno',''))}</div>
{f'<div style="display:inline-block;margin-top:30px;border:3px solid {VERDE};color:{VERDE};font:600 32px Poppins;padding:10px 24px">{html.escape(t["norma"])}</div>' if t.get('norma') else ''}</div>""")

def cierre_doc(spec):
    c = spec["cierre"]
    return _doc(f"""<div style="position:absolute;inset:0;background:{NAVY}"></div>
<div style="position:absolute;left:60px;right:60px;top:430px;text-align:center;color:#fff">
<div class="tit" style="font-size:96px;color:{VERDE}">{html.escape(c.get('titulo', '¿Te ha pasado?'))}</div>
<div style="font:600 42px/1.3 Poppins;margin-top:26px">{html.escape(c.get('texto', ''))}</div>
<div style="display:inline-block;margin-top:40px;background:{VERDE};color:{NAVY};font:700 30px Poppins;padding:14px 30px;border-radius:4px">Consulta gratuita · Solo cobramos si ganamos</div>
<div class="tit" style="font-size:112px;margin-top:56px">944 027 596</div>
<div style="font:500 34px Poppins;margin-top:14px">info@erreklamatu.com · erreklamatu.com</div>
<div style="margin-top:50px">{logo_caja(90)}</div></div>
<div style="position:absolute;left:60px;right:60px;bottom:440px;text-align:center;color:#9fb3dd;font:400 22px Poppins">{html.escape(c.get('legal', ''))}</div>""")


# ---------- Diseño «zonas» (4/12/2026, revisión con Sergio en las cinco redes) ----------
# Medido sobre capturas de TikTok, Instagram, X, YouTube y Facebook: lo que se ve en todas va de y=300 a y=1330 y de
# x=65 a x=900. Mismas zonas que los clips de TV: antetítulo y titular 290-470 (y siguientes), contenido hasta 1060,
# subtítulos 1085-1250, nada a la derecha de 885 y sin logo arriba (va en la cortinilla de cierre).
ZX0, ZX1 = 65, 885           # columna segura
ZTOP, ZMID, ZSUB0, ZSUB1 = 290, 1060, 1085, 1250
CENTRADO = False   # spec "centrado": true (Sergio, 7/12/2026, PUB-0708): columna simétrica 180-900 y textos centrados en el eje del vídeo
def centrar(si):
    global CENTRADO, ZX0, ZX1
    CENTRADO = bool(si); ZX0, ZX1 = (180, 900) if si else (65, 885)
ENCAJA = """<script>
// Encoge el texto de los bloques [data-max] hasta que su borde inferior quede por encima de data-max (px).
window.addEventListener('load',()=>{document.querySelectorAll('[data-max]').forEach(el=>{
 const lim=+el.dataset.max; let k=0; const fs=[...el.querySelectorAll('*'),el].filter(x=>getComputedStyle(x).fontSize);
 const base=fs.map(x=>parseFloat(getComputedStyle(x).fontSize));
 while(el.getBoundingClientRect().bottom>lim && k<40){k++; fs.forEach((x,i)=>x.style.fontSize=(base[i]*(1-0.025*k))+'px');}
 el.dataset.encogido=k;});});
</script>"""
def _zdoc(cuerpo, extra_css=""):
    return _doc(cuerpo + ENCAJA, extra_css + f"""
.zpie{{position:absolute;left:0;right:0;top:960px;height:960px;background:linear-gradient(rgba(11,31,68,0),rgba(11,31,68,.9) 22%,rgba(11,31,68,.9) 40%,rgba(11,31,68,.55) 60%,rgba(11,31,68,0))}}
.zcol{{position:absolute;left:{ZX0}px;width:{ZX1-ZX0}px{";text-align:center" if CENTRADO else ""}}}
.fila{{text-align:left}}""")

def z_gancho(spec, fondo_img=None):
    t = spec["titulo"]
    if spec.get("gancho_marco"):   # 7/12/2026 (NH1): titular arriba, imagen limpia en una banda (y, alto) y subtítulos debajo; nada tapa la imagen
        gy, gh = spec["gancho_marco"]; bg = ""; dato = spec.get("portada_dato"); franja = ""
        if fondo_img:
            u = Path(fondo_img).resolve().as_uri()
            bg = f'<div style="position:absolute;inset:0;background:{NAVY}"></div><img src="{u}" style="position:absolute;left:0;top:{gy}px;width:{VW}px;height:{gh}px;object-fit:cover">'
            if dato: franja = f"""<div class="zcol" style="top:{1110 if gh > 600 else gy+gh+40}px;text-align:center"><div style="display:inline-block;background:{VERDE};color:{NAVY};padding:14px 34px 10px"><div class="tit" style="font-size:92px;text-shadow:none">{html.escape(dato[0])}</div></div>
<div style="font:700 40px/1.25 Poppins,sans-serif;color:#fff;margin-top:16px">{html.escape(dato[1])}</div></div>"""
        capas = "" if fondo_img else f'<div style="position:absolute;left:0;right:0;top:0;height:{gy}px;background:{NAVY}"></div><div style="position:absolute;left:0;right:0;top:{gy+gh}px;bottom:0;background:{NAVY}"></div>'
        if gh > 600: capas += f'<div style="position:absolute;left:0;right:0;top:{gy+gh-290}px;height:292px;background:linear-gradient(rgba(0,51,120,0),{NAVY} 85%)"></div>'   # la imagen se funde con el azul donde van los subtítulos
        return _zdoc(f"""{bg}{capas}<div class="zcol" style="top:{spec.get('gancho_top', 230)}px;display:flex;flex-direction:column;gap:18px" data-max="{gy-24}">
<div><span class="pill" style="font-size:26px">{_cat(spec)}</span></div>
<div class="tit" style="font-size:{spec.get('titulo_tam', 70)}px;color:#fff">{html.escape(t[0])}</div></div>{franja}""")
    bg = ""
    if fondo_img:
        bg = (f'<img src="{Path(fondo_img).resolve().as_uri()}" style="position:absolute;inset:0;width:{VW}px;height:{VH}px;object-fit:cover;'
              f'object-position:{spec.get("portada_foto_x", 50)}% {spec.get("portada_foto_y", 50)}%">')
    dato = spec.get("portada_dato")
    franja = ""
    if fondo_img and dato:   # miniatura: el dato clave dentro de la franja segura, sin huecos
        franja = f"""<div class="zcol" style="top:{ZSUB0-160}px;text-align:center" data-max="{ZSUB1+60}">
<div style="display:inline-block;background:{VERDE};color:{NAVY};padding:16px 34px 12px;box-shadow:8px 8px 0 rgba(0,0,0,.35)"><div class="tit" style="font-size:96px;text-shadow:none">{html.escape(dato[0])}</div></div>
<div style="font:700 40px/1.25 Poppins,sans-serif;color:#fff;margin-top:20px;text-shadow:0 3px 10px rgba(0,0,0,.6)">{html.escape(dato[1])}</div></div>"""
    return _zdoc(f"""{bg}<div class="zpie"></div>
<div style="position:absolute;left:0;right:0;top:0;height:1000px;background:linear-gradient(rgba(11,31,68,.96) 62%,rgba(11,31,68,0))"></div>
<div class="zcol" style="top:{ZTOP}px;display:flex;flex-direction:column;gap:26px" data-max="{ZMID - 120}">
<div><span class="pill">{_cat(spec)}</span></div>
<div class="tit" style="font-size:{spec.get('titulo_tam', 76)}px;color:#fff">{html.escape(t[0])}</div>
<div style="font:700 50px/1.22 Poppins,sans-serif;color:{VERDE}">{comic.marcado(t[1]).replace('<b>', '<b style="color:#fff">')}</div></div>{franja}""")

def z_doc(spec, frag_png, marcas, size, t0, cita=None):
    W = ZX1 - ZX0; k = W / size[0]; h = round(size[1] * k); top = 420
    barras = "".join(f'<div class="bar" style="left:{(b[0]-6)*k}px;top:{(b[1]-2)*k}px;height:{(b[3]-b[1]+8)*k}px;width:{(b[2]-b[0]+12)*k}px;animation-delay:{t0+0.4+0.25*i:.2f}s"></div>' for i, b in enumerate(marcas))
    tc = t0 + 0.4 + 0.25 * len(marcas) + 0.2
    rot = spec.get("rotulo") or f"Sentencia del {spec.get('juzgado','')} · {spec.get('fecha','')}"
    cita = cita if cita is not None else spec.get("cita", "")
    return _zdoc(f"""<div class="fi" style="position:absolute;inset:0;background:linear-gradient(rgba(11,31,68,.9) 0,rgba(11,31,68,.88) 56%,rgba(11,31,68,.35) 74%,rgba(11,31,68,0) 88%);animation-delay:{t0-0.15:.2f}s"></div>
<div class="zpie"></div>
<div class="zcol an" style="top:{ZTOP}px;animation-delay:{t0:.2f}s"><span class="pill" style="font-size:26px">{_cat(spec)}</span>
<div style="color:#fff;font:700 30px/1.3 Poppins;margin-top:16px">{html.escape(rot)}</div></div>
<div class="zcol" style="top:{top + 30}px;display:flex;flex-direction:column;gap:34px" data-max="{ZMID}">
<div class="an card" style="height:{h}px;animation-delay:{t0:.2f}s"><img src="{Path(frag_png).resolve().as_uri()}">{barras}</div>
<div class="an" style="background:#fff;border-left:14px solid {VERDE};padding:22px 28px;box-shadow:0 14px 34px rgba(0,0,0,.45);animation-delay:{tc:.2f}s">
<div style="font:500 40px/1.34 Lora,serif;color:{NAVY}">{comic.marcado(cita).replace('<b>','<b style="background:rgba(0,232,135,.55);color:#003378">')}</div>
<div class="lbl" style="margin-top:14px;color:#5a6b8c;font-size:20px">{html.escape(spec.get("cita_etiqueta", "Texto literal de la sentencia"))}</div></div></div>""",
f""".card{{position:relative;width:100%;background:#fff;box-shadow:0 18px 40px rgba(0,0,0,.5);flex:none}} .card img{{width:100%;height:100%;display:block}}
.bar{{position:absolute;background:rgba(0,232,135,.5);transform-origin:left;transform:scaleX(0);animation:s .45s ease-out forwards;mix-blend-mode:multiply}}
@keyframes s{{to{{transform:scaleX(1)}}}}""")

def z_lista(spec, t, pre):
    filas = "".join(f"""<div class="an fila" style="animation-delay:{pre + it.get('en', 0):.2f}s"><div class="ico">{html.escape(t.get("icono", "✓"))}</div>
<div><div class="tit" style="font-size:54px;color:#fff">{html.escape(it['t'])}</div><div style="font:600 32px/1.25 Poppins;color:#dfe8ff;margin-top:4px">{html.escape(it['d'])}</div></div></div>""" for it in t["items"])
    ult = pre + max(it.get("en", 0) for it in t["items"]) + 0.6
    return _zdoc(f"""<div style="position:absolute;inset:0;background:linear-gradient(rgba(11,31,68,.84) 0,rgba(11,31,68,.8) 66%,rgba(11,31,68,.3) 80%,rgba(11,31,68,0) 92%)"></div>
<div class="zcol" style="top:{ZTOP}px;display:flex;flex-direction:column;gap:22px" data-max="{ZSUB1}">
<div><span class="pill" style="font-size:26px">{_cat(spec)}</span></div>
<div class="tit" style="font-size:58px;color:#fff;margin:4px 0">{html.escape(t['cabecera'])}</div>
{filas}
<div class="an" style="margin-top:6px;background:{VERDE};color:{NAVY};padding:18px 28px;box-shadow:8px 8px 0 rgba(0,0,0,.4);animation-delay:{ult:.2f}s">
<div style="font:600 32px Poppins">{html.escape(t['total'][0])}</div><div class="tit" style="font-size:84px;text-shadow:none">{html.escape(t['total'][1])}</div></div></div>""",
f""".fila{{display:flex;gap:24px;align-items:center;background:rgba(255,255,255,.10);border-left:10px solid {VERDE};padding:22px 24px}}
.ico{{flex:none;width:76px;height:76px;border-radius:50%;background:{VERDE};color:{NAVY};font:700 50px/76px Poppins;text-align:center}}""")

ZMARCO_Y, ZMARCO_H = 300, 470
def z_consejo(spec, t):
    y = t.get('marco_y', ZMARCO_Y) + t.get('marco_h', ZMARCO_H) + 40
    my = t.get('marco_y', ZMARCO_Y); mh = t.get('marco_h', ZMARCO_H)
    pie = (f'<div style="position:absolute;left:0;right:0;top:0;height:{my}px;background:{NAVY}"></div><div style="position:absolute;left:0;right:0;top:{my+mh}px;bottom:0;background:{NAVY}"></div>'
           if CENTRADO else '<div class="zpie"></div>')   # fondo azul de marca liso, como el arranque y el cierre
    return _zdoc(f"""{pie}
<div class="zcol" style="top:{y}px;text-align:{'center' if CENTRADO else 'left'}" data-max="{ZMID}">
{f'<div style="display:inline-block;margin-bottom:20px;background:{VERDE};color:{NAVY};font:800 34px Poppins;letter-spacing:2px;padding:8px 24px 4px">{html.escape(t["num"])}</div>' if t.get('num') else ''}
<div class="tit" style="font-size:{t.get('tam', 80)}px;color:#fff">{comic.marcado(t['grande']).replace('<b>', f'<b style="color:{VERDE}">')}</div>
<div style="margin-top:20px;color:#fff;font:700 40px/1.3 Poppins">{html.escape(t.get('pequeno',''))}</div>
{f'<div style="display:inline-block;margin-top:22px;border:3px solid {VERDE};color:{VERDE};font:600 28px Poppins;padding:8px 20px">{html.escape(t["norma"])}</div>' if t.get('norma') else ''}</div>""")

def z_cierre(spec):
    c = spec["cierre"]
    return _zdoc(f"""<div style="position:absolute;inset:0;background:{NAVY}"></div>
<div class="zcol" style="top:380px;text-align:center;color:#fff" data-max="{ZSUB1}">
<div class="tit" style="font-size:{84 if CENTRADO else 92}px;color:{VERDE}">{html.escape(c.get('titulo', '¿Te ha pasado?'))}</div>
<div style="font:600 40px/1.3 Poppins;margin-top:22px">{html.escape(c.get('texto', ''))}</div>
<div style="display:inline-block;margin-top:34px;background:{VERDE};color:{NAVY};font:700 28px Poppins;padding:12px 24px;border-radius:4px">Consulta gratuita · Solo cobramos si ganamos</div>
<div class="tit" style="font-size:108px;margin-top:44px">944 027 596</div>
<div style="font:500 32px Poppins;margin-top:12px">info@erreklamatu.com · erreklamatu.com</div>
<div style="margin-top:40px">{logo_caja(90)}</div></div>
<div class="zcol" style="top:{ZSUB1+40}px;text-align:center;color:#9fb3dd;font:400 22px Poppins">{html.escape(c.get('legal', ''))}</div>""")

# ---------- Diseño «amplio» (7/12/2026, PUB-0708: «mucha mancha azul y los subtítulos en el centro») ----------
# Publicación normal (no anuncio), medido en capturas de Sergio: TikTok tapa desde 1550, Instagram y Facebook desde 1650, YouTube desde
# 1690 y los botones desde x=914. X NO cuenta: su texto se quita solo o con un toque. El 35 % inferior de Meta es para anuncios.
# Móviles alargados: recortan unos 108 px por lado. Feed de Instagram 4:5 = 285-1635; cuadrícula 3:4 = 240-1680.
# TikTok puede poner además sus subtítulos automáticos (1382-1540, captura IMG_7589): los nuestros acaban en 1375.
AY, AH, ASUB = 500, 1140, 1250     # imagen 500-1640 fundida por arriba y por abajo; subtítulos 1250-1375
def a_base(pill, tit, tam, peq="", img="", extra=""):
    foto = f'<div style="position:absolute;inset:0;background:{NAVY}"></div><img src="{img}" style="position:absolute;left:0;top:{AY}px;width:{VW}px;height:{AH}px;object-fit:cover">' if img else ""
    return _zdoc(f"""{foto}<div style="position:absolute;left:0;right:0;top:0;height:{AY}px;background:{NAVY}"></div><div style="position:absolute;left:0;right:0;top:{AY+AH-1}px;bottom:0;background:{NAVY}"></div>
<div style="position:absolute;left:0;right:0;top:{AY-1}px;height:110px;background:linear-gradient({NAVY},rgba(0,51,120,0))"></div>
<div style="position:absolute;left:0;right:0;top:1080px;height:{AY+AH-1080}px;background:linear-gradient(rgba(0,25,62,0),rgba(0,25,62,.5) 32%,rgba(0,25,62,.5) 55%,rgba(0,51,120,.8) 85%,{NAVY})"></div>
<div style="position:absolute;left:110px;width:860px;top:236px;text-align:center" data-max="{AY+14}"><span class="pill" style="font-size:26px">{pill}</span>
<div class="tit" style="font-size:{tam}px;color:#fff;margin-top:22px;text-wrap:balance">{tit}</div>
{f'<div style="margin-top:14px;color:#fff;font:700 38px/1.25 Poppins">{html.escape(peq)}</div>' if peq else ''}</div>{extra}""")
def a_gancho(spec, fondo_img=None):
    d = spec.get("portada_dato"); ex = ""
    if fondo_img and d: ex = f"""<div style="position:absolute;left:110px;width:860px;top:1290px;text-align:center"><div style="display:inline-block;background:{VERDE};color:{NAVY};padding:14px 34px 10px"><div class="tit" style="font-size:96px;text-shadow:none">{html.escape(d[0])}</div></div>
<div style="font:700 42px/1.25 Poppins,sans-serif;color:#fff;margin-top:16px">{html.escape(d[1])}</div></div>"""
    return a_base(_cat(spec), html.escape(spec["titulo"][0]), spec.get("titulo_tam", 72), img=Path(fondo_img).resolve().as_uri() if fondo_img else "", extra=ex)
def a_consejo(spec, t):
    return a_base(html.escape(t.get("num") or spec.get("categoria", "")), comic.marcado(t["grande"]).replace("<b>", f'<b style="color:{VERDE}">'), t.get("tam", 76), t.get("pequeno", ""))
def a_lista(spec, t, pre):
    d = z_lista(spec, t, pre)
    for x, y in ((f'top:{ZTOP}px;display:flex;flex-direction:column;gap:22px" data-max="{ZSUB1}"', 'left:130px;width:820px;top:236px;display:flex;flex-direction:column;gap:30px" data-max="1510"'),
                 ("rgba(11,31,68,.84) 0,rgba(11,31,68,.8) 66%,rgba(11,31,68,.3) 80%,rgba(11,31,68,0) 92%", "rgba(0,51,120,.92) 0,rgba(0,51,120,.62) 30%,rgba(0,51,120,.5) 80%,rgba(0,51,120,.9)"),
                 ("padding:22px 24px}", "padding:30px 28px}"), ("rgba(255,255,255,.10)", "rgba(0,40,96,.72)"), ("font-size:58px;color:#fff;margin:4px 0", "font-size:72px;color:#fff;margin:0")):
        assert x in d, x; d = d.replace(x, y)
    return d
def a_subtitulo(t):
    return f"""<!doctype html><meta charset="utf-8"><style>body{{width:{VW}px;height:300px;background:transparent;margin:0}}</style><body>
<div style="position:absolute;left:170px;width:740px;top:20px;text-align:center;color:#fff;font:700 48px/1.25 Poppins,sans-serif;text-wrap:balance;text-shadow:0 3px 12px rgba(0,0,0,.75)">{html.escape(t)}</div></body>"""

def z_subtitulo(t):
    return f"""<!doctype html><meta charset="utf-8"><style>body{{width:{VW}px;height:300px;background:transparent;margin:0}}</style><body>
<div style="position:absolute;left:{ZX0 if CENTRADO else ZX0+25}px;width:{ZX1-ZX0 if CENTRADO else ZX1-ZX0-30}px;top:20px;text-align:center;color:#fff;font:700 {44 if CENTRADO else 48}px/1.28 Poppins,sans-serif;text-wrap:balance;text-shadow:0 3px 10px rgba(0,0,0,.6)">{html.escape(t)}</div></body>"""

import escena as esc   # diseño «escena»: la plantilla fija desde el 8/12/2026
def e_tit(x): return comic.marcado(x)
MARCO_Y, MARCO_H = 300, 608
def fondo(t, D, sal):
    """Fondo de vídeo de archivo de D segundos. modo «lleno»: a pantalla completa; «marco»: el vídeo apaisado en un recuadro
    sobre una copia desenfocada y oscurecida (así no se pierde nitidez al pasarlo a vertical)."""
    if t.get("planos"):
        # Varios planos en un tramo (06/11/2026, corrección de Sergio a PUB-0543/0552: un plano no debe alargarse tanto que
        # el vídeo se haga estático o inquietante). Cada plano: {"stock", "desde", "dur"}; el último se queda con lo que falte.
        partes = []; resto = D
        for i, p in enumerate(t["planos"]):
            d = round(resto if i == len(t["planos"]) - 1 else min(float(p["dur"]), resto), 3); resto -= d
            if d <= 0: break
            sub = Path(str(sal)).with_name(Path(str(sal)).stem + f"-p{i}.mp4")
            fondo({**t, **p, "planos": None}, d, sub); partes.append(sub)
        lista = Path(str(sal)).with_suffix(".txt"); lista.write_text("".join(f"file '{Path(x).resolve()}'\n" for x in partes))
        run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", 0, "-i", lista, "-c", "copy", sal); return
    src = t["stock"] if os.path.isabs(t["stock"]) else os.path.join(STOCK, t["stock"])
    ss = t.get("desde", 0); z = t.get("zoom", 0.06); MH = t.get("marco_h", MARCO_H)
    cover = f"scale={VW}:{VH}:force_original_aspect_ratio=increase,crop={VW}:{VH}"
    if t.get("modo") in ("escena", "velado"):
        # la toma se encaja a 1080 x 1490 (x, y en % y «escala» opcional para acercar) y se prolonga por arriba con su reflejo
        ss = float(ss); L = dur(src); ss = max(0, min(ss, L - D - 0.1)) if L > D + 0.1 else 0      # la toma no se repite a mitad de plano si da de sí
        h = VH - esc.IY; e = t.get("escala", 1); m = Path(str(sal)).with_suffix(".mask.png"); esc.mascara(m); zz = t.get("zoom", 0.05)
        pre = (f"[0:v]fps=30,scale={round(VW*e/2)*2}:{round(h*e/2)*2}:force_original_aspect_ratio=increase:flags=lanczos,crop={VW}:{h}:(iw-ow)*{t.get('x',50)/100}:(ih-oh)*{t.get('y',40)/100},"
               f"scale=w='trunc({VW}*(1+{zz}*t/{D})/2)*2':h=-2:eval=frame,crop={VW}:{h},setsar=1" + (f",eq={t['eq']}" if t.get("eq") else ""))
        pre += ",gblur=sigma=22[p];" if t["modo"] == "velado" else "[p];"
        run("ffmpeg", "-v", "error", "-y", "-stream_loop", -1, "-ss", ss, "-i", src, "-loop", 1, "-i", m, "-t", D, "-filter_complex", pre + esc.filtro("[p]", "[1:v]"), "-map", "[v]", "-an", "-r", 30, "-c:v", "libx264", "-preset", "ultrafast", "-crf", 9, sal); return
    if t.get("modo", "lleno") == "lleno":
        fl = f"[0:v]fps=30,{cover},scale=w='{VW}*(1+{z}*t/{D})':h=-1:eval=frame,crop={VW}:{VH},format=yuv420p[v]"
    else:
        fl = (f"[0:v]fps=30,split[a][b];[a]{cover},boxblur=30:2,eq=brightness={t.get('oscurecer', -0.25)}[bg];"
              f"[b]scale={VW}:{MH}:force_original_aspect_ratio=increase,crop={VW}:{MH},scale=w='{VW}*(1+{z}*t/{D})':h=-1:eval=frame,crop={VW}:{MH}[fg];[bg][fg]overlay=0:{t.get('marco_y', MARCO_Y)},format=yuv420p[v]")
    run("ffmpeg", "-v", "error", "-y", "-stream_loop", -1, "-ss", ss, "-i", src, "-t", D, "-filter_complex", fl, "-map", "[v]", "-an", "-r", 30, "-c:v", "libx264", "-crf", 18, sal)

def fotogramas(nav, doc, D, carpeta):
    """Graba la capa HTML (transparente) fotograma a fotograma, a 30 fps, controlando el reloj de las animaciones."""
    import tempfile
    pg = nav.b.new_page(viewport={"width": VW, "height": VH})
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf8") as f: f.write(doc)
    pg.goto(Path(f.name).as_uri()); pg.wait_for_timeout(400)
    pg.evaluate("document.getAnimations().forEach(a=>a.pause())")
    carpeta.mkdir(exist_ok=True)
    for p in carpeta.iterdir(): p.unlink()
    # solo se fotografían los fotogramas en los que algo se mueve; el resto son enlaces al anterior (8/12/2026: unas cinco veces más rápido, mismo resultado)
    act = pg.evaluate("document.getAnimations().map(a=>{const t=a.effect.getComputedTiming();return [t.delay,t.endTime]})"); previa = None
    for i in range(int(round(D * 30))):
        ms = i * 1000 / 30; fo = carpeta / f"{i:04d}.png"
        if previa is None or any(x - 40 <= ms <= y + 70 for x, y in act):
            pg.evaluate(f"document.getAnimations().forEach(a=>a.currentTime={ms})"); pg.screenshot(path=str(fo), omit_background=True); previa = fo
        else: os.link(previa, fo)
    pg.close(); os.unlink(f.name)

def video(spec, out, nav):
    tmp = Path(out) / "vtmp"; tmp.mkdir(exist_ok=True)
    def frag_de(n):
        f = f"{out}/fragmento-{n:02d}"
        if not os.path.exists(f + ".json"): f = f"{out}/fragmento"
        return f + ".png", json.load(open(f + ".json"))
    segs = []; PRE = comic.PRE; centrar(spec.get("centrado") or spec.get("diseno") == "amplio")
    tramos = spec["tramos"] + [dict(tipo="cierre", **spec["cierre"])]
    for n, t in enumerate(tramos, 1):
        a = f"{out}/voz/{n:02d}.wav"; va = dur(a) if os.path.exists(a) else 0
        D = round(PRE + va + comic.POST + float(t.get("extra", 0)), 3) if va else float(t.get("dur", 2.5))
        sal = tmp / f"f{n:02d}.mp4"
        if t["tipo"] == "lista" and va:      # el total se queda a la vista al menos 2,2 s
            lo = t.get("locucion", ""); ens = [max(0, va * lo.find(i["palabra"]) / len(lo) - 0.2) if i.get("palabra") and lo.find(i["palabra"]) >= 0 else i.get("en", 0) for i in t["items"]]
            D = round(max(D, PRE + max(ens) + 3.25), 3)
        A = spec.get("diseno") == "amplio"; Z = A or spec.get("diseno") == "zonas"; E = spec.get("diseno", "escena") == "escena"
        if E: t["modo"] = "escena"
        if A and t["tipo"] in ("gancho", "consejo"): t.update(modo="marco", marco_y=AY, marco_h=AH)
        if Z and t["tipo"] == "consejo": t.setdefault("marco_h", ZMARCO_H); t.setdefault("marco_y", ZMARCO_Y)
        frases = t.get("subtitulos") or []; frases = [x for f in frases for x in esc.partir(f, spec.get("sub_tope", 38))] if E else frases; tot = sum(len(f) for f in frases) or 1
        if (Z or E) and t["tipo"] == "cierre": frases = []   # en «zonas» el teléfono ya sale en grande en la cortinilla
        # 14/12/2026 (HN1, Sergio: «los subtítulos parpadean»): el reparto por caracteres cambiaba el subtítulo a destiempo de la voz y
        # dejaba trozos de menos de 1 s. Ahora cada cambio se engancha a la pausa real de la locución más cercana (silencedetect).
        lim = [0.0]; acc = 0
        for f in frases: acc += len(f); lim.append((va or D) * acc / tot)
        if va and E and len(frases) > 1:
            r = subprocess.run(["ffmpeg", "-hide_banner", "-i", a, "-af", "silencedetect=noise=-35dB:d=0.10", "-f", "null", "-"], capture_output=True, text=True).stderr
            import re as _re
            ss = [float(x) for x in _re.findall(r"silence_start: ([0-9.]+)", r)]; se = [float(x) for x in _re.findall(r"silence_end: ([0-9.]+)", r)]
            pausas = [(x + y) / 2 for x, y in zip(ss, se)]
            for i in range(1, len(lim) - 1):
                cand = [m for m in pausas if lim[i - 1] + 0.7 < m < lim[i + 1] - 0.5 and abs(m - lim[i]) < 0.9]
                if cand: lim[i] = min(cand, key=lambda m: abs(m - lim[i]))
        subs = []
        for j, f in enumerate(frases):
            sp = tmp / f"sub-{n}-{j}.png"
            # «~frase»: no se pinta si abre el plano (ya la dice el titular). A mitad de plano sí se pinta: si no, el subtítulo desaparece unos segundos (22/12/2026)
            if all(x.startswith("~") for x in frases[:j + 1]): continue
            f = f.lstrip("~")
            nav.png(esc.subtitulo(f) if E else a_subtitulo(f) if A else z_subtitulo(f) if Z else subtitulo_html(f), sp, VW, 300, transparente=True)
            # 22/12/2026: el primero entra con el plano y el último aguanta hasta el siguiente, sin huecos entre planos
            subs.append((sp, 0 if j == 0 else PRE + lim[j], D + 1 if j == len(frases) - 1 else PRE + lim[j + 1]))
        if t["tipo"] == "cierre" and E:
            ult = [x for x in spec["tramos"] if x.get("stock")][-1]; ult = {**ult, **(ult["planos"][-1] if ult.get("planos") else {}), "planos": None, "modo": "velado"}
            bg = tmp / "bgc.mp4"; fondo(ult, D, bg); p = tmp / "cierre.png"; nav.png(esc.cierre(_zdoc, spec["cierre"], logo_caja(84)), p, VW, VH, transparente=True)
            ins = ["-i", bg, "-loop", 1, "-t", D, "-i", p]; fl = ["[0:v][1:v]overlay=0:0[c0]"]; cur = "[c0]"
        elif t["tipo"] == "cierre":
            p = tmp / "cierre.png"; nav.png(z_cierre(spec) if Z else cierre_doc(spec), p, VW, VH)
            ins = ["-loop", 1, "-t", D, "-i", p]; fl = ["[0:v]fps=30,format=rgba[c0]"]; cur = "[c0]"
        else:
            bg = tmp / f"bg{n:02d}.mp4"; fondo(t, D, bg)
            if t["tipo"] == "gancho": doc = esc.titular(_zdoc, _cat(spec), e_tit(spec["titulo"][0]), spec.get("titulo_tam", 88)) if E else a_gancho(spec) if A else z_gancho(spec) if Z else capa_gancho(spec)
            elif t["tipo"] == "doc":
                frag, meta = frag_de(n); t0d = PRE + float(t.get("doc_entra", 0)); t1d = t0d + float(t.get("papel", max(2.4, min(3.4, D * .34))))
                cita = comic.marcado(t.get("cita") or spec.get("cita", "")).replace("<b>", '<b style="background:rgba(0,232,135,.5);font-weight:600">')
                doc = esc.documento(_zdoc, _cat(spec), t.get("rotulo") or spec.get("rotulo") or f"Sentencia del {spec.get('juzgado','')} · {spec.get('fecha','')}", frag, meta["marcas"], meta["size"], t0d, t1d, cita, spec.get("cita_etiqueta", "Texto literal de la sentencia")) if E else (z_doc if Z else capa_doc)(spec, frag, meta["marcas"], meta["size"], PRE + float(t.get("doc_entra", 0)), t.get("cita"))
            elif t["tipo"] == "lista":
                loc = t.get("locucion", "")
                for it in t["items"]:      # «palabra»: la partida entra cuando la voz la nombra (reparto por caracteres)
                    if it.get("palabra") and va and loc.find(it["palabra"]) >= 0:
                        it["en"] = round(max(0, va * loc.find(it["palabra"]) / len(loc) - 0.2), 2)
                doc = esc.lista(_zdoc, _cat(spec), t, PRE) if E else a_lista(spec, t, PRE) if A else z_lista(spec, t, PRE) if Z else capa_lista(spec, t, PRE)
            else: doc = esc.titular(_zdoc, html.escape(t["pill"] if "pill" in t else (t.get("num") or spec.get("categoria", ""))), e_tit(t["grande"]), t.get("tam", 88), t.get("pequeno", "")) if E else a_consejo(spec, t) if A else z_consejo(spec, t) if Z else capa_consejo(spec, t)
            fr = tmp / f"fr{n:02d}"; fotogramas(nav, doc, D, fr)
            ins = ["-i", bg, "-framerate", 30, "-i", fr / "%04d.png"]; fl = ["[0:v][1:v]overlay=0:0:format=auto[c0]"]; cur = "[c0]"
            if t["tipo"] == "gancho":     # portada del vídeo (miniatura): un fotograma del fondo con el titular
                fimg = tmp / "fondo-portada.jpg"; pf = spec.get("portada_stock", t["stock"]); pf = pf if os.path.isabs(pf) else os.path.join(STOCK, pf)
                run("ffmpeg", "-v", "error", "-y", "-ss", spec.get("portada_desde", t.get("desde", 0) + 1), "-i", pf, "-frames:v", 1, "-q:v", 2, fimg)
                if E:   # la portada usa el mismo encuadre «escena» que el vídeo
                    pt = {**t, **(t["planos"][0] if t.get("planos") else {}), "planos": None, "zoom": 0, "modo": "escena"}
                    if spec.get("portada_stock"): pt.update(stock=spec["portada_stock"], x=50, y=40, escala=1)
                    pt.update({k[8:]: spec[k] for k in ("portada_x", "portada_y", "portada_escala", "portada_desde", "portada_eq") if k in spec}); fondo(pt, 0.2, tmp / "portada.mp4"); run("ffmpeg", "-v", "error", "-y", "-i", tmp / "portada.mp4", "-frames:v", 1, "-q:v", 2, fimg)
                nav.png(esc.portada(_zdoc, _cat(spec), e_tit(spec["titulo"][0]), spec.get("titulo_tam", 88), fimg, spec.get("portada_dato")) if E else a_gancho(spec, fimg) if A else z_gancho(spec, fimg) if Z else capa_gancho(spec, fimg), tmp / "portada.png", VW, VH)
        k0 = 1 if t["tipo"] == "cierre" else 2
        for j, (sp, a0, a1) in enumerate(subs):
            ins += ["-loop", 1, "-framerate", 30, "-t", D, "-i", sp]   # 14/12/2026 (PUB-0721): a 3 fps el subtítulo se encendía y apagaba un fotograma en cada cambio
            y = esc.BASE - 240 if E else (ASUB - 20) if A else (ZSUB0 - 20) if Z else (1590 if t["tipo"] == "cierre" else 1500)
            fl.append(f"{cur}[{k0+j}:v]overlay=0:{y}:enable='gte(t,{a0:.3f})*lt(t,{a1:.3f})'[o{j}]"); cur = f"[o{j}]"
        fl.append(f"{cur}format=yuv420p[v]")
        run("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[v]", "-t", D, "-r", 30, "-c:v", "libx264", "-preset", "ultrafast", "-crf", 9, sal)
        segs.append((sal, a if va else None, D))
        print("tramo", n, t["tipo"], f"{D:.2f}s", __import__("time").strftime("%X"), flush=True)
    comic.mezclar_y_cerrar(spec, out, tmp, segs)
    if spec.get("diseno", "escena") == "escena":      # mismo volumen en todos los vídeos (-14 LUFS, el de las redes), medido en dos pasadas; 8/12/2026: salían entre -20 y -14
        for f in Path(out).glob(f"{spec['id']}-video*.mp4"): volumen(f)

def volumen(f, lufs=-14):
    r = subprocess.run(["ffmpeg", "-i", str(f), "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1]); t = Path(str(f) + ".tmp.mp4")
    run("ffmpeg", "-v", "error", "-y", "-i", f, "-c:v", "copy", "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}",
        "-ar", 48000, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", t); os.replace(t, f)

def sin_ruiditos(src, dst, umbral=-40, max_blip=0.14, hueco=0.15):
    """Quita ruidos sueltos (respiraciones, chasquidos) de una locución: tramos con sonido de menos de max_blip s rodeados
    de silencio de al menos hueco s a cada lado. Corrección de Sergio (30/10/2026): «un suspiro, un ruidito que se ha escapado»."""
    import numpy as np, wave
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-ac", "1", "-ar", "48000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.int16).copy(); w = 960; n = len(a) // w   # ventanas de 20 ms
    e = np.array([20 * np.log10(np.sqrt(np.mean((a[i*w:(i+1)*w] / 32768.0) ** 2)) + 1e-9) for i in range(n)])
    on = e > umbral; segs = []; s = None
    for i, v in enumerate(on):
        if v and s is None: s = i
        if not v and s is not None: segs.append([s, i]); s = None
    if s is not None: segs.append([s, n])
    quitados = []
    for k, (s0, s1) in enumerate(segs):
        antes = s0 - (segs[k-1][1] if k else 0); despues = (segs[k+1][0] if k + 1 < len(segs) else n) - s1
        if (s1 - s0) * 0.02 < max_blip and antes * 0.02 >= hueco and despues * 0.02 >= hueco:
            a[max(0, s0 - 2) * w:min(n, s1 + 2) * w] = 0; quitados.append(round(s0 * 0.02, 2))
    with wave.open(str(dst), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(48000); f.writeframes(a.tobytes())
    return quitados

def voz(spec, out):
    d = spec["_dir"]; os.makedirs(f"{out}/voz", exist_ok=True)
    tramos = spec["tramos"] + [spec["cierre"]]
    for n, t in enumerate(tramos, 1):
        if not t.get("voz"): continue
        limpio = f"{out}/voz/{n:02d}-limpio.wav"; q = sin_ruiditos(comic.ruta(d, t["voz"]), limpio)
        if q: print("voz", n, "ruiditos quitados en", q)
        run("ffmpeg", "-v", "error", "-y", "-i", limpio, "-af",
            "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,"
            "silenceremove=stop_periods=-1:stop_duration=0.42:stop_threshold=-42dB:stop_silence=0.42,aresample=48000", "-ac", "1", f"{out}/voz/{n:02d}.wav")

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "ocr": print(len(ocr(sys.argv[2])), "palabras"); sys.exit()
    spec = comic.cargar(sys.argv[2]); out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    if cmd in ("recorte", "todo"): recortes(spec, out)
    if cmd in ("todo", "video"): voz(spec, out)   # siempre: el 7/12/2026 (PUB-0708) «video» reutilizó la locución antigua tras cambiarla
    if cmd in ("todo", "video"):          # «video»: solo vuelve a montar (usa el recorte ya preparado)
        with Navegador() as nav: video(spec, out, nav)
