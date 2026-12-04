"""Lote 2 de vídeos de sentencias (04/12/2026): D23 Air France, D24 Delta, D26 Transavia, D29 Brussels, D30 Qatar.
Locuciones ya generadas en Magnific (Ana Beltrán, ElevenLabs v3): /home/claude/lote2/loc.json."""
import json
L = json.load(open("/home/claude/lote2/loc.json"))
base = json.load(open("specs/D22-lufthansa-munich.json"))
CIERRE, MUSICA = base["cierre"], base["musica"]

def v(carpeta, k): return f"../../../recursos/voces/{carpeta}/{k}.mp3"

def gancho(carpeta, k, subs, planos):
    return {"tipo": "gancho", "subtitulos": subs, "locucion": L[k[:2]][int(k[3]) - 1], "voz": v(carpeta, k),
            "modo": "lleno", "stock": planos[0]["stock"], "planos": planos}

def doc(carpeta, k, pag, sub, margen, cita, subs, planos):
    return {"tipo": "doc", "pagina_num": pag, "subrayar": sub, "margen": margen, "cita": cita, "subtitulos": subs,
            "locucion": L[k[:2]][int(k[3]) - 1], "voz": v(carpeta, k), "doc_entra": 0.0, "extra": 0.6,
            "modo": "lleno", "stock": planos[0]["stock"], "planos": planos}

def lista(carpeta, k, cab, total, items, stock, desde=1):
    return {"tipo": "lista", "subtitulos": [], "locucion": L[k[:2]][int(k[3]) - 1], "voz": v(carpeta, k), "cabecera": cab,
            "total": total, "extra": 2.0, "items": items, "modo": "lleno", "stock": stock, "desde": desde}

def consejo(carpeta, k, subs, grande, pequeno, norma, stock, desde=1):
    return {"tipo": "consejo", "subtitulos": subs, "locucion": L[k[:2]][int(k[3]) - 1], "voz": v(carpeta, k),
            "grande": grande, "pequeno": pequeno, "norma": norma, "modo": "marco", "stock": stock, "desde": desde}

def spec(id_, pdf, rotulo, titulo, dato, pstock, pdesde, tramos, legal):
    c = dict(CIERRE); c["legal"] = legal
    return {"id": id_, "diseno": "zonas", "categoria": "UN CASO REAL", "pdf": pdf, "rotulo": rotulo,
            "cita_etiqueta": "Texto literal de la sentencia", "portada_pie": "Caso real de ERREKLAMATU",
            "titulo": titulo, "titulo_tam": 72, "portada_dato": dato, "portada_stock": pstock, "portada_desde": pdesde,
            "portada_foto_y": 50, "cierre": c, "musica": MUSICA, "tramos": tramos}

S = {}
# ---------------- D23 Air France Saigón ----------------
c = "airfrance-saigon"
S["D23-airfrance-saigon"] = spec("D23-airfrance-saigon", "sentencia-D23.pdf",
    "Sentencia del Juzgado de Primera Instancia n.º 1 de Bilbo · 17 de mayo de 2025",
    ["Un retraso de dos horas en Saigón acabó en 19 horas al llegar a Bilbo", "Y Air France *ni se presentó* al juicio"],
    ["4.800 €", "para 8 pasajeros: 600 € a cada uno"], "saigon-ho-chi-minh-aerea_3333951.mp4", 3, [
    gancho(c, "AS-1", ["Un retraso de dos horas en Saigón", "acabó siendo de 19 horas al llegar a Bilbo.", "Air France ni siquiera se presentó al juicio.",
                       "La jueza le obliga a pagar 600 € a cada uno de estos 8 pasajeros."],
           [{"stock": "saigon-ho-chi-minh-aerea_3333951.mp4", "desde": 1, "dur": 6}, {"stock": "panel-llegadas_3055336.mp4", "desde": 2}]),
    doc(c, "AS-2", 4, ["Saigon-París, Vuelo AF253 de 2 horas y 7 minutos perdiendo el vuelo de",
                       "enlace París-Bilbao, Vuelo AF1376, siendo reubicados en el vuelo del 25"], [60, 60],
        "«… *Saigon-París, Vuelo AF253 de 2 horas y 7 minutos perdiendo el vuelo de enlace París-Bilbao, Vuelo AF1376*…»",
        ["Su vuelo de Saigón a París, el AF253,", "salió con 2 horas y 7 minutos de retraso.", "Perdieron la conexión a Bilbo, el AF1376,",
         "y Air France los recolocó en otro vuelo, el 25 de marzo."],
        [{"stock": "avion-despegando-frontal_3007629.mp4", "desde": 2, "dur": 6}, {"stock": "mano-reloj-macro_2362760.mp4", "desde": 1}]),
    doc(c, "AS-3", 3, ["vuelos, una pérdida de tiempo igual o superior a tres horas, es decir",
                       "cuando llegan a su destino tres horas o más después de la hora de llegada"], [60, 60],
        "«… *una pérdida de tiempo igual o superior a tres horas, es decir cuando llegan a su destino tres horas o más después de la hora de llegada* inicialmente prevista por el transportista aéreo.»",
        ["Lo que cuenta no es el retraso del primer vuelo,", "sino la hora a la que llegas a tu destino final.", "Con 3 horas o más, hay compensación."],
        [{"stock": "panel-llegadas_3055336.mp4", "desde": 10}]),
    lista(c, "AS-4", "Lo que Air France tendrá que pagarles", ["En total, para los 8:", "4.800 €"], [
        {"t": "600 € a cada uno", "d": "de compensación por llegar 19 horas tarde", "palabra": "seiscientos"},
        {"t": "Los intereses y las costas", "d": "del juicio", "palabra": "intereses"}], "avion-silueta-cielo-dorado_3035784.mp4"),
    consejo(c, "AS-5", ["Si un pequeño retraso te hace perder la conexión, no lo des por perdido:", "cuenta la llegada a tu destino final.",
                        "Guarda las tarjetas de embarque de todos los vuelos. Tienes 5 años para reclamar."],
            "¿Conexión perdida? *Cuenta la llegada al destino final*", "Guarda las tarjetas de embarque de todos los vuelos. Tienes 5 años.",
            "Reglamento (CE) 261/2004, art. 7 · TJUE, asuntos C-402/07 y C-581/10", "tarjeta-embarque-pasaporte_9692863.mp4", 0)],
    "Reglamento (CE) 261/2004, art. 7. Imágenes de archivo. Cada caso se estudia de forma individual.")

# ---------------- D24 Delta San Francisco ----------------
c = "delta-sanfrancisco"
S["D24-delta-sanfrancisco"] = spec("D24-delta-sanfrancisco", "sentencia-D24.pdf",
    "Sentencia del Juzgado de Primera Instancia n.º 10 de Bilbo · 2 de mayo de 2025",
    ["Volaron de Bilbo a San Francisco con Delta y les pasó de todo", "Conexión perdida, maletas que no llegaron y *un día de retraso* a la vuelta"],
    ["5.850 €", "para 3 pasajeros: 1.950 € a cada uno"], "golden-gate-aerea.mp4", 4, [
    gancho(c, "DE-1", ["3 pasajeros volaron de Bilbo a San Francisco con Delta,", "y les pasó de todo: conexión perdida, maletas que no llegaron,",
                       "otra conexión perdida a la vuelta y un día entero de retraso.", "La jueza obliga a Delta a pagarles 5.850 €."],
           [{"stock": "golden-gate-aerea.mp4", "desde": 2, "dur": 6}, {"stock": "cinta-equipajes-vacia_7283089.mp4", "desde": 0, "dur": 5},
            {"stock": "pasajeros-durmiendo-terminal_7640560.mp4", "desde": 2}]),
    doc(c, "DE-2", 3, ["El retraso de 7 horas respecto a la hora prevista de llegada queda",
                       "indemnización de 600 euros por pasajero resulta conforme con los"], [60, 60],
        "«*El retraso de 7 horas respecto a la hora prevista de llegada queda acreditado* […] *la indemnización de 600 euros por pasajero resulta conforme*…»",
        ["A la ida, el retraso del vuelo de Bilbo a París", "les hizo perder la conexión, y llegaron a San Francisco 7 horas tarde.",
         "600 € a cada uno, por el reglamento europeo."],
        [{"stock": "avion-despegando-frontal_3007629.mp4", "desde": 8, "dur": 6}, {"stock": "golden-gate-aerea.mp4", "desde": 14}]),
    doc(c, "DE-3", 4, ["En el presente caso, la indemnización de 1.200 euros por pasajero,",
                       "que respeta el límite de 4.150 DEG por pasajero, se considera adecuada,"], [60, 60],
        "«*En el presente caso, la indemnización de 1.200 euros por pasajero, que respeta el límite de 4.150 DEG por pasajero, se considera adecuada*…»",
        ["A la vuelta, desde Phoenix, el reglamento europeo no se aplicaba.", "Pero la jueza aplicó el Convenio de Montreal:",
         "24 horas de retraso y dos conexiones perdidas", "merecen otros 1.200 € por persona."],
        [{"stock": "pasajeros-durmiendo-terminal_7640560.mp4", "desde": 8, "dur": 7}, {"stock": "mano-reloj-macro_2362760.mp4", "desde": 6}]),
    lista(c, "DE-4", "Lo que Delta tendrá que pagarles", ["En total, para los 3:", "5.850 €"], [
        {"t": "600 € a cada uno", "d": "por la ida (Reglamento europeo)", "palabra": "seiscientos"},
        {"t": "1.200 € a cada uno", "d": "por la vuelta (Convenio de Montreal)", "palabra": "mil doscientos"},
        {"t": "150 € a cada uno", "d": "por las maletas, que llegaron 2 días tarde", "palabra": "ciento cincuenta"},
        {"t": "Los intereses y las costas", "d": "del juicio", "palabra": "intereses"}], "pasajeros-recogiendo-maletas-cinta_5321253.mp4", 2),
    consejo(c, "DE-5", ["Un detalle: 38 € de compras no se los dieron,", "porque los tiques estaban en inglés, sin traducir, y no se veía qué habían comprado.",
                        "Guarda los tiques y, si están en otro idioma, tradúcelos al reclamar."],
            "¿Tiques en otro idioma? *Tradúcelos al reclamar*", "Y que se vea qué compraste: ropa, aseo… lo que te faltó por no tener la maleta.",
            "Convenio de Montreal de 1999, arts. 19 y 22", "ticket-impresora_7668855.mp4", 0)],
    "Reglamento (CE) 261/2004 y Convenio de Montreal de 1999. Imágenes de archivo. Cada caso se estudia de forma individual.")

# ---------------- D26 Transavia París ----------------
c = "transavia-paris"
S["D26-transavia-paris"] = spec("D26-transavia-paris", "sentencia-D26.pdf",
    "Sentencia del Juzgado de Primera Instancia n.º 2 de Bilbo · 25 de abril de 2025",
    ["Transavia culpó a la huelga de controladores", "Pero su propio correo decía *«causas operacionales»*"],
    ["2.485,44 €", "para 6 pasajeros"], "paris-torre-eiffel-aerea.mp4", 1, [
    gancho(c, "TV-1", ["Había huelga de controladores en Francia,", "y Transavia se agarró a ella para no pagar.",
                       "Pero su propio correo decía otra cosa: causas operacionales.", "La jueza le obliga a pagar casi 2.500 € a estos 6 pasajeros."],
           [{"stock": "paris-torre-eiffel-aerea.mp4", "desde": 0, "dur": 6}, {"stock": "panel-salidas-cancelados-rojo_7578445.mp4", "desde": 2}]),
    doc(c, "TV-2", 4, ["estos se hizo constar que la misma se debía a causas operacionales."], [60, 60],
        "«… en el correo electrónico remitido a *estos se hizo constar que la misma se debía a causas operacionales.*»",
        ["Su vuelo de París a Bilbo, el V4646, se canceló dos días antes.", "Y el correo que recibieron hablaba de causas operacionales,", "no de la huelga."],
        [{"stock": "pareja-preocupada-movil-papeles_9218505.mp4", "desde": 3}]),
    doc(c, "TV-3", 4, ["circunstancia extraordinaria en la fecha del vuelo (huelga de",
                       "controladores aéreos), no se ha probado que esta fuera la causa de la"], [60, 60],
        "«… aun cuando se acredita la existencia de una *circunstancia extraordinaria en la fecha del vuelo (huelga de controladores aéreos), no se ha probado que esta fuera la causa de la cancelación*…»",
        ["Para la jueza, que hubiera huelga ese día no basta:", "Transavia tenía que probar que la huelga", "fue la causa de su cancelación. Y no lo probó."],
        [{"stock": "aviones-rodando-pista_831579.mp4", "desde": 4}]),
    lista(c, "TV-4", "Lo que Transavia tendrá que pagarles", ["En total, para los 6:", "2.485,44 €"], [
        {"t": "250 € a cada uno", "d": "de compensación por la cancelación", "palabra": "doscientos"},
        {"t": "164,24 € a cada uno", "d": "de hotel y parking", "palabra": "ciento sesenta"},
        {"t": "Los intereses y las costas", "d": "del juicio", "palabra": "intereses"}], "hotel-recepcion-timbre_2800396.mp4"),
    consejo(c, "TV-5", ["Si te cancelan el vuelo en un día de huelga, guarda el correo de la aerolínea:", "lo que diga sobre la causa importa.",
                        "Tienes 5 años para reclamar."],
            "¿Cancelación en día de huelga? *Guarda el correo de la aerolínea*", "Lo que diga sobre la causa importa. Tienes 5 años para reclamar.",
            "Reglamento (CE) 261/2004, arts. 5 y 7", "hombre-billete-movil_8620745.mp4", 1)],
    "Reglamento (CE) 261/2004, arts. 5 y 7. Imágenes de archivo. Cada caso se estudia de forma individual.")

# ---------------- D29 Brussels Airlines tormenta ----------------
c = "brussels-tormenta"
S["D29-brussels-tormenta"] = spec("D29-brussels-tormenta", "sentencia-D29.pdf",
    "Sentencia del Juzgado de Primera Instancia n.º 9 de Bilbo · 14 de abril de 2025",
    ["Una tormenta les canceló el vuelo y no hubo compensación", "Aun así, Brussels Airlines *tuvo que pagar*"],
    ["2.864,80 €", "de hoteles, cena, parking y billetes sin usar"], "pista-noche-rayos.mp4", 2, [
    gancho(c, "BA-1", ["Una tormenta en Bruselas les canceló el vuelo desde Bilbo.", "No hubo compensación, porque fue una causa extraordinaria.",
                       "Pero Brussels Airlines ha tenido que pagarles casi 3.000 € igualmente."],
           [{"stock": "pista-noche-rayos.mp4", "desde": 1, "dur": 5}, {"stock": "bruselas-grand-place-aerea_9198535.mp4", "desde": 0}]),
    doc(c, "BA-2", 7, ["fuerza mayor de naturaleza metereológica que se ha demostrado"], [60, 60],
        "«… *fuerza mayor de naturaleza metereológica que se ha demostrado* concurrente en el caso de autos.»",
        ["La jueza dio por buena la tormenta:", "fue una circunstancia extraordinaria,", "así que no hay compensación de 400 €."],
        [{"stock": "pista-noche-rayos.mp4", "desde": 7}]),
    doc(c, "BA-3", 7, ["la espera y cena correspondiente siendo perfectamente compatible como",
                       "establece reiterada jurisprudencia la posibilidad de reclamar los mismos al",
                       "margen del meritado derecho o no de compensación"], [60, 60],
        "«… *siendo perfectamente compatible como establece reiterada jurisprudencia la posibilidad de reclamar los mismos al margen del meritado derecho o no de compensación*…»",
        ["Pero eso no libra a la aerolínea de lo demás:", "el hotel y la cena de la noche de espera,", "el hotel y el parking que ya tenían pagados en Alemania,",
         "y los billetes de vuelta que no pudieron usar."],
        [{"stock": "hotel-recepcion-timbre_2800396.mp4", "desde": 0, "dur": 7}, {"stock": "pareja-recepcion-hotel_2384284.mp4", "desde": 2}]),
    lista(c, "BA-4", "Lo que Brussels Airlines tendrá que pagarles", ["En total, para los 4:", "2.864,80 €"], [
        {"t": "1.482,24 €", "d": "de hoteles, cena y parking", "palabra": "cuatrocientos"},
        {"t": "1.382,56 €", "d": "de los billetes de vuelta que no pudieron usar", "palabra": "trescientos"},
        {"t": "Los intereses", "d": "(sin costas: la demanda se estimó en parte)", "palabra": "intereses"}], "pasajeros-durmiendo-terminal_7640560.mp4", 4),
    consejo(c, "BA-5", ["Aunque la causa sea extraordinaria, como una tormenta o una huelga,", "la aerolínea te debe la atención durante la espera",
                        "y el reembolso de lo que no uses.", "Guarda todas las facturas. Tienes 5 años para reclamar."],
            "¿Causa extraordinaria? *Los gastos se reclaman igual*", "Guarda todas las facturas. Tienes 5 años para reclamar.",
            "Reglamento (CE) 261/2004, arts. 8, 9 y 12", "pareja-preocupada-movil-papeles_9218505.mp4", 2)],
    "Reglamento (CE) 261/2004, arts. 8, 9 y 12. Imágenes de archivo. Cada caso se estudia de forma individual.")

# ---------------- D30 Qatar Doha ----------------
c = "qatar-doha"
S["D30-qatar-doha"] = spec("D30-qatar-doha", "sentencia-D30.pdf",
    "Sentencia del Juzgado de Primera Instancia n.º 13 de Bilbo · 1 de septiembre de 2025",
    ["Qatar les exigía un papel para probar el overbooking", "La jueza le contestó con *una pregunta*"],
    ["1.217,46 €", "para 2 pasajeros: 608,73 € a cada uno"], "doha-skyline-atardecer.mp4", 3, [
    gancho(c, "QA-1", ["Qatar Airways les dejó en tierra en Doha por overbooking.", "Para no pagar, les pedía un certificado de denegación de embarque.",
                       "Pero la jueza le hizo una pregunta muy sencilla."],
           [{"stock": "doha-skyline-atardecer.mp4", "desde": 1, "dur": 5}, {"stock": "empleada-mostrador-pasajero_1833528.mp4", "desde": 3}]),
    doc(c, "QA-2", 2, ["puede ser exigido al pasajero que aporte lo que la demadada indica, un",
                       "certificado de denegacion de embarque, que ni siquiera consta que esta",
                       "concreta aerolínea expida"], [60, 60],
        "«… no *puede ser exigido al pasajero que aporte lo que la demadada indica, un certificado de denegacion de embarque, que ni siquiera consta que esta concreta aerolínea expida*…»",
        ["Pedía un papel que, según la jueza,", "ni siquiera consta que Qatar entregue.", "Y eso no se le puede exigir al pasajero."],
        [{"stock": "mujer-aeropuerto-movil-panel_4390693.mp4", "desde": 2}]),
    doc(c, "QA-3", 2, ["Lo relevante es que la propia demandada reubicó sin coste a los pasajeros",
                       "en otro vuelo, lo que claramente pone de manifiesto que no es que éstos",
                       "llegaran tarde o no se presentaran"], [60, 60],
        "«*Lo relevante es que la propia demandada reubicó sin coste a los pasajeros en otro vuelo, lo que claramente pone de manifiesto que no es que éstos llegaran tarde o no se presentaran*…»",
        ["Y la pregunta: si no hubo overbooking,", "¿por qué Qatar los recolocó gratis en otro vuelo?",
         "Si hubieran llegado tarde, no tendría sentido que les diera otro vuelo."],
        [{"stock": "manos-pasaporte-puerta-embarque_3297994.mp4", "desde": 1}]),
    lista(c, "QA-4", "Lo que Qatar tendrá que pagarles", ["En total, para los 2:", "1.217,46 €"], [
        {"t": "608,73 € a cada uno", "d": "por quedarse en tierra (Convenio de Montreal)", "palabra": "seiscientos"},
        {"t": "Los intereses y las costas", "d": "del juicio", "palabra": "intereses"}], "avion-despegando-atardecer_3036567.mp4", 0),
    consejo(c, "QA-5", ["Si te dejan en tierra por overbooking, pide por escrito el motivo,", "y guarda la tarjeta de embarque y el nuevo billete que te den:",
                        "demuestran lo que pasó."],
            "¿Overbooking? *Guarda la tarjeta y el billete nuevo*", "Pide por escrito el motivo: demuestran lo que pasó.",
            "Convenio de Montreal de 1999, art. 19", "tarjeta-embarque-pasaporte_9692863.mp4", 0)],
    "Convenio de Montreal de 1999. Imágenes de archivo. Cada caso se estudia de forma individual.")

for k, s in S.items():
    json.dump(s, open(f"specs/{k}.json", "w"), ensure_ascii=False, indent=1)
    print("ok", k)
