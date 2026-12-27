"""Directo «Refugio 24»: lee el chat de TikTok, pone las voces en local y manda la escena al navegador / OBS.
   python refugio.py          directo real (usuario en config.json)
   python refugio.py --demo   chat y regalos simulados"""
import asyncio, html, http.client, json, os, random, re, socket, subprocess, sys, time, traceback, urllib.request, webbrowser
from pathlib import Path
from aiohttp import web, WSMsgType
from cerebro import Cerebro
from juego import CLIMAS, SORPRESAS, TEMAS, Juego, AQUI, vale, CONTROL
from lector import Lector
from voz import Voz, descarga, faltan

try: CFG = json.loads((AQUI / "config.json").read_text("utf-8-sig"))
except ValueError as e: sys.exit(f"config.json tiene un error de escritura (línea {getattr(e, 'lineno', '?')}): revisa comillas y comas.")
if CFG.get("precios") != 8:                    # configuración anterior: pone los precios nuevos sin tocar lo demás
    if CFG.get("precios") not in (4, 5, 6, 7): CFG["regalos"].update(primero=100); CFG["likes_por_caja"] = 3000
    if CFG.get("precios") != 7: CFG["regalos"].pop("top10", None); CFG["regalos"].update(grande=10, puestos_grande=20, turnos_de_jefe=5, horda=1000)
    CFG["regalos"].pop("suministros", None); CFG["regalos"].update(jefe=200, zombis=300); CFG["precios"] = 8
    (AQUI / "config.json").write_text(json.dumps(CFG, ensure_ascii=False, indent=2), "utf-8"); print("Precios actualizados: 200 = ser el jefe 5 turnos, Corgi (299) = horda gigante que arrasa la cola.")
CFG["max_cola"] = max(500, CFG.get("max_cola", 0))      # cuentan todos los comentarios: que no se llene
DEMO = "--demo" in sys.argv
NOMBRE = str(CFG.get("nombre") or "Refugio 24"); JUEGOS = [q for q in CFG.get("juegos") or TEMAS if q in TEMAS] or list(TEMAS)      # una instalación aparte (el barco pirata suelto) lleva su nombre, su puerto y solo su juego
if CFG.get("tema") not in JUEGOS: CFG["tema"] = JUEGOS[0]      # el juego: «zombi», «nuclear» o «pirata». Se cambia con un botón del panel
MIME = {".webp": "image/webp", ".ogg": "audio/ogg", ".woff2": "font/woff2", ".js": "text/javascript", ".json": "application/json", ".css": "text/css", ".html": "text/html"}


class Saltado(Exception):
    """se ha pulsado «Cortar ya» (emergencia)"""


VERSION = "27-dic-5"
ICONO = "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/"
ROTULOS = [      # clave del precio, texto, regalos de TikTok preferidos (id), nombre e icono si no se puede leer la lista
    ("puesto", "+1\npuesto", [5655], "Rosa", ICONO + "eba3a9bb85c33e017f3648eaf88d7189~tplv-obj.webp"),
    ("grande", "+20\npuestos", [8913], "Rosa grande", ICONO + "eb77ead5c3abb6da6034d3cf6cfeb438~tplv-obj.webp"),
    ("primero", "Pasas el\nprimero", [5585, 5660, 5924], "Confeti", ICONO + "cb4e11b3834e149f08e1cdcc93870b26~tplv-obj.webp"),
    ("jefe", "Eres el\njefe", [17962, 56589, 12333, 13737, 1462842], "Genio mágico", "https://p16-webcast.tiktokcdn.com/img/alisg/webcast-sg/resource/3d306be32f7d6d52c4e74df15a063d45.png~tplv-obj.webp"),
    ("zombis", "Arrasa\nla cola", [6267], "Corgi", ICONO + "148eef0884fdb12058d1c6897d1e02b9~tplv-obj.webp"),
    ("horda", "Llega el\nejército", [11046], "Galaxia", ICONO + "resource/79a02148079526539f7599150da9fd28.png~tplv-obj.webp")]


def rotulos(datos=None):
    """regalo de TikTok que vale justo cada precio. Con datos, elige entre los que hay en el menú de regalos de tu país"""
    menu = {g["id"] for p in (datos or {}).get("pages") or [] for g in p.get("gifts") or []}; out = []
    G = [g for g in (datos or {}).get("gifts") or [] if g["id"] in menu]
    for k, texto, ids, nombre, icono in ROTULOS:
        p = 1 if k == "puesto" else CFG["regalos"][k]; iconos = [icono]; mio = str(CFG.get("rotulos", {}).get(k, "")).strip().lower()
        if G:
            C = [g for g in G if g.get("diamond_count") == p or k == "zombis" and vale(g.get("diamond_count") or 0) == p]
            C.sort(key=lambda g: (g["name"].strip().lower() != mio, ids.index(g["id"]) if g["id"] in ids else 99, not g.get("is_global_gift")))
            nombre = C[0]["name"].strip() if C else ""; nombre = "Rosa grande" if C and C[0]["id"] == 8913 else nombre; iconos = [u for u in ((C[0].get("icon") or C[0].get("image") or {}).get("url_list") or []) if u.startswith("https://")] if C else []
            p = C[0]["diamond_count"] if C else p
        elif k == "zombis" and p == 300: p = 299                       # el Corgi cuesta 299 y cuenta como 300
        out.append({"monedas": p, "clave": k, "texto": texto, "regalo": nombre, "iconos": iconos})
    return out


async def lee_rotulos(d):
    """lista oficial de regalos, en español (gratis, una lectura al arrancar)"""
    from TikTokLive import TikTokLiveClient
    w = TikTokLiveClient(unique_id="@tiktok").web; w.params.update(app_language="es", webcast_language="es", browser_language="es-ES", priority_region="ES", region="ES", tz_name="Europe/Madrid")
    try: d.rotulos = rotulos(await asyncio.wait_for(w.fetch_gift_list(), 15)); await d.manda({"t": "rotulos", "L": d.rotula()}); print("Regalos de los rótulos:", ", ".join(f"{r['monedas']} {r['regalo'] or '(ninguno)'}" for r in d.rotulos))
    except Exception as e: print("No he podido leer la lista de regalos de TikTok; uso los habituales.", type(e).__name__)
    finally: await w.close()


async def voces_nuevas(d):
    """la primera vez baja la voz nueva mientras el directo sigue con la de antes, y la cambia sola"""
    while faltan():
        d.voz.baja = True
        try: await descarga(d.nota)
        except Exception as e: d.nota(f"[voz] No se han podido bajar las voces nuevas ({type(e).__name__} {str(e)[:80]}). Lo intento otra vez en 2 minutos; el directo sigue igual."); await asyncio.sleep(120); continue
        d.nota("[voz] Voces nuevas listas: ya hablan ellas." if await asyncio.to_thread(d.voz.carga) and d.voz.st else "[voz] Las voces nuevas están bajadas pero no arrancan; siguen las de antes.")
    d.voz.baja = False


DICE = {"puesto": "pregunta su puesto: sale en pantalla", "cola": "a la cola", "pase": "a la cola, con pase", "orden": "orden del jefe", "a destiempo": "orden del jefe, pero ahora no se le está preguntando", "otro": "orden de un jefe que ya ha acabado", "cambia": "ya en la cola: se queda con este mensaje", "tuyo": "es tu cuenta: no cuenta", "filtrado": "no pasa: habla de hacerse daño", "llena": "la cola está llena", "vetado": "expulsado por ti"}      # lo que sale en el panel


class Directo:
    def __init__(self):
        self.j = Juego(CFG, AQUI / ("estado-demo.json" if DEMO else "estado.json")); self.voz = Voz(); self.voz.conf = CFG.get("voz") or self.voz.conf; self.ws = set()
        self.pausa = False; self.salta = asyncio.Event(); self.con = "demo" if DEMO else "desconectado"; self.log = []
        self.regalos, self.otros, self.vistos, self.avances, self.arrasan = [], [], set(), {}, []; self.rotulos = rotulos(); self.gustan = {}; self.lector = Lector(self); self.hambre = self.alerta = False
        self.gente = {}; self.notas = []; self.pulso = None; self.vivo = self.nace = time.time(); self.reconecta = False; self.t_rec = self.t_voz = 0.0; self.dice = (0.0, ""); self.panel = False; self.tarea = None; self.forzado = False; self.t_sor = time.time() + random.uniform(80, 130); self.pide_sor = self.sor = None; self.dicho_clima = self.j.r.get("clima", "")
        if DEMO: self.j.cola, self.j.saldo, self.j.likes, self.j.turnos = [], {}, 0, 0; self.j.pagados = set()
        self.voz.aviso = self.nota; self.voz.carga(); self.pinta = None; self.preguntan = {}; self.ia = Cerebro(self.nota, CFG["puerto"] + 100); self.ia.tema = self.j.tema; self.pide_tema = None; self.otra = ""

    def nota(self, t):
        """lo que pasa por dentro (fallos, reconexiones): ventana negra, informe del panel y registro.txt"""
        print(t); self.notas = self.notas[-59:] + [time.strftime("%H:%M:%S ") + t]
        try:
            f = AQUI / "registro.txt"
            if f.exists() and f.stat().st_size > 300_000: f.replace(AQUI / "registro-anterior.txt")
            with f.open("a", encoding="utf-8") as g: g.write(time.strftime("%d/%m %H:%M:%S ") + t + "\n")
        except OSError: pass

    async def manda(self, m):
        s = json.dumps(m, ensure_ascii=False)
        if m["t"] not in ("estado", "rotulos", "mini", "puesto"): self.vivo = time.time(); self.forzado = False
        async def una(w):
            try: await asyncio.wait_for(w.send_str(s), 2)
            except Exception: self.ws.discard(w); asyncio.ensure_future(cierra(w))      # al cerrarla, la página se vuelve a conectar sola; si no, se quedaría congelada
        await asyncio.gather(*(una(w) for w in list(self.ws)))

    async def estado(self): await self.manda({**self.j.estado(), "con": self.con, "pausa": self.pausa, "menu": CFG.get("menu_tiktok", False)})

    def rotula(self):
        """los rótulos de los precios, con los textos del juego que está puesto"""
        T = self.j.T["rotulos"]; return [{**r, "texto": T.get(r["clave"], r["texto"])} for r in self.rotulos]

    @property
    def expres(self): return bool(CFG.get("expres"))      # botón del panel: turnos más cortos

    def piensa(self, x, prisa=False):
        """pone al portero a pensar la respuesta mientras esa persona todavía espera en la cola"""
        if x.idea is None and self.ia.lista and (n := self.j.notas(x, prisa)): x.idea = asyncio.create_task(self.ia.piensa("Comenta: " + x.motivo if x.libre else x.motivo if not x.para else "quiero " + x.motivo, *n, self.j.sucio))

    async def resuelve(self, x, prisa, hecho, limite, **k):
        """decide y prepara la voz. Espera a la IA hasta «limite»; si no llega, contestan las frases de siempre"""
        self.piensa(x, prisa); idea = None
        if x.idea:
            try: idea = await asyncio.wait_for(asyncio.shield(x.idea), max(.05, limite - time.time()))
            except asyncio.TimeoutError: x.idea.cancel(); x.idea = None                   # llega tarde: que deje libre el motor para la siguiente persona
        antes = dict(self.j.r); d = self.j.decidir(x, breve=prisa, ia=idea, **k); hecho["suma"] = {q: self.j.r[q] - antes[q] for q in ("gente", "comida", "defensa")}; self.ia.pensado = f"{idea['idea']}" if idea else ""
        return d, await self.di(d["frase"], prisa=prisa)

    async def di(self, texto, quien="portero", uid="", prisa=False):
        try: u, d, tono = await asyncio.wait_for(asyncio.to_thread(self.voz.crear, texto, quien, uid, prisa), 9); self.voz.mal = 0
        except Exception as e:                                         # si la voz falla o se cuelga, el turno sigue con el texto en pantalla
            u, d, tono = self.voz.muda(texto); self.voz.mal += 1; self.nota(f"[voz] ha fallado ({type(e).__name__} {str(e)[:80]}): sigo sin sonido")
            if self.voz.mal >= 3 and time.time() - self.t_voz > 120: self.t_voz = time.time(); self.nota("[voz] vuelvo a cargar las voces"); asyncio.ensure_future(asyncio.to_thread(self.voz.carga))
        return {"texto": texto, "audio": u, "dur": round(d, 2), "tono": tono}

    # ---------- entradas (TikTok, demo o panel) ----------
    async def comentario(self, uid, user, foto, texto):
        self.conoce(uid, user, foto); s = self.j.saldo.get(uid, 0); r = self.j.comentario(uid, user, foto, texto); self.log = self.log[-40:] + [f"@{user}: {texto[:90]}  → {DICE.get(r, r)}"]
        if r == "pase" and s < CFG["regalos"]["primero"]: self.avance(uid, user, foto, tipo="usa_pase", sub="Usa su pase y adelanta")
        elif r == "pase": self.apunta("vip_entra", "¡VIP!", "¡Ya está aquí! Pasa el primero", self.j.nombre(user), foto)
        if r in ("cola", "pase", "cambia"):
            for q in self.j.cola[:2]: self.piensa(q, self.expres)      # cuanto antes empiece, antes contesta
            if not self.pinta or self.pinta.done(): self.pinta = asyncio.create_task(self.pinta_luego())
        if r not in ("vetado", "tuyo", "filtrado", "llena") and self.j.pregunta(texto): await self.di_puesto(uid, user)
        return r

    async def di_puesto(self, uid, user):
        """«¿en qué puesto voy?»: sale un momento en pantalla, sin voz y sin parar la conversación"""
        n = self.j.sitio(uid); ahora = time.time()
        if n is None or ahora - self.preguntan.get(uid, 0) < 6: return      # si insiste, no se amontona
        self.preguntan[uid] = ahora
        if len(self.preguntan) > 500: self.preguntan = {k: t for k, t in self.preguntan.items() if ahora - t < 6}
        await self.manda({"t": "puesto", "user": self.j.nombre(user), "n": n})

    async def pinta_luego(self):
        """con muchos comentarios a la vez, la cola se pinta como mucho cinco veces por segundo, y leer el chat nunca espera a la pantalla"""
        await asyncio.sleep(.2); await self.estado()

    def conoce(self, uid, user, foto):
        """recuerda quién es cada @ para poder arreglarle algo desde el panel"""
        k = user.lower()
        if not k: return
        self.gente.pop(k, None); self.gente[k] = (uid, user, foto); self.j.adopta(uid, user)
        if len(self.gente) > 5000:
            for q in list(self.gente)[:1000]: del self.gente[q]

    # Nada interrumpe una conversación: todo se apunta aquí y se anuncia al acabar el turno (da_avisos).
    async def regalo(self, uid, user, foto, nombre, monedas, unidad=None):
        self.conoce(uid, user, foto); self.log = self.log[-40:] + [f"🎁 @{user}: {nombre} ({monedas})"]
        if monedas < 1: return
        self.j.paga(uid)                                                     # vale desde ya, aunque el aviso salga después
        g = next((g for g in self.regalos if g["uid"] == uid and vale(max(g["monedas"], monedas)) < CFG["regalos"]["jefe"]), None)      # rosas sueltas: se suman
        if g: g["monedas"] += monedas; g["unidad"] = max(g["unidad"], monedas if unidad is None else unidad)
        elif vale(monedas) < CFG["regalos"]["primero"]:                      # regalo pequeño: avanza al momento; el portero lo dice al acabar la conversación
            a = self.j.regalo(uid, user, foto, nombre, monedas)
            if a: self.avance(uid, user, foto, a.get("n", 0), a["tipo"], "Tiene pase: escribe lo que quieras" if a["tipo"] == "pase" else "¡Gracias! " + a["sub"]); await self.estado()
        else: self.regalos.append({"uid": uid, "user": user, "foto": foto, "regalo": nombre, "monedas": monedas, "unidad": monedas if unidad is None else unidad})

    def avance(self, uid, user, foto, n=0, tipo="", sub=""):
        a = self.avances.setdefault(uid, {"user": user, "foto": foto, "n": 0}); a["n"] += n
        a["tipo"] = "avanza" if a["n"] else tipo; a["sub"] = f"Avanza {a['n']} puesto{'s' * (a['n'] != 1)}" if a["n"] else sub

    async def di_avances(self):
        """avances de puesto: aviso pequeño + frase corta del portero. Si son más de dos, una sola frase para todos"""
        L = list(self.avances.values()); self.avances = {}; j = self.j
        m = 1 if self.expres else 2                                    # en exprés, en cuanto hay más de uno se agradecen juntos
        for a in L if len(L) <= m else L[:1]:
            f = j.frase_aviso("avanzan", j.nombre(a["user"]), len(L) - 1) if len(L) > m else j.frase_aviso(a["tipo"], j.nombre(a["user"]), a["n"])
            v = await self.di(f, prisa=self.expres); await self.mini("avanza", a["sub"], a["user"], a["foto"], v)
            if len(L) > m:
                for b in L[1:]: await self.mini("avanza", b["sub"], b["user"], b["foto"])
            await self.espera(v["dur"] + .3)

    def apunta(self, tipo, titulo, sub="", user="", foto=""): self.otros.append({"tipo": tipo, "titulo": titulo, "sub": sub, "user": user, "foto": foto})

    async def like(self, n, uid="", user="", foto=""):
        a = self.j.like(n)
        if a: self.otros.append(a)
        if uid:                                                        # a quien da muchos likes: a los 100, 500, 1000, 2000...
            t = self.gustan.get(uid, 0); self.gustan[uid] = t + n; m = max([k for k in (100, 500, *range(1000, t + n + 1, 1000)) if t < k <= t + n], default=0)
            if m: await self.mini("gustos", f"¡{m} likes!", user, foto)      # solo el aviso pequeño: el portero no dice nada

    async def sigue(self, uid, user, foto):
        if uid not in self.vistos: self.vistos.add(uid); await self.mini("sigue", "Nuevo seguidor", user, foto)

    async def comparte(self, uid, user, foto):
        if ("c", uid) not in self.vistos: self.vistos.add(("c", uid)); await self.mini("comparte", "Ha compartido", user, foto)

    async def mini(self, tipo, sub, user, foto, voz=None):      # aviso pequeño abajo a la izquierda: no espera ni frena la cola
        await self.manda({"t": "mini", "tipo": tipo, "sub": sub, "user": self.j.nombre(user), "foto": foto if CFG["mostrar_fotos"] else "", "voz": voz})

    async def anuncia(self, a, frase):
        v = await self.di(frase); await self.manda({"t": "aviso", **a, "foto": a.get("foto", "") if CFG["mostrar_fotos"] else "", "voz": v}); await self.estado()
        await self.espera(max(3.6 if a["tipo"].startswith("vip") or a["tipo"] == "jefe" else 2.3, v["dur"] + .5))

    def suceso(self, a):
        """un Corgi o una Galaxia: su animación sale en cuanto termina el aviso"""
        if a and a["tipo"] in ("galaxia", "zombis"): self.arrasan.append((a["tipo"], a["user"]))

    async def da_avisos(self):
        j = self.j; n = 0
        if self.avances: await self.di_avances()
        while self.regalos and n < 4:                                  # los regalos, uno a uno y de mayor a menor
            g = max(self.regalos, key=lambda g: g["monedas"]); self.regalos.remove(g); a = j.regalo(**g); n += 1
            self.suceso(a)
            if a: await self.anuncia(a, j.frase_aviso(a["tipo"], a["user"]))
            if self.arrasan: return                                    # la horda o el ejército entran ya; lo demás sale después
        if self.regalos:                                               # lluvia de regalos: el resto cuenta igual, en un solo aviso
            L = [a for g in sorted(self.regalos, key=lambda g: -g["monedas"]) if (a := j.regalo(**g))]; self.regalos = []; [self.suceso(a) for a in L]; U = list(dict.fromkeys(a["user"] for a in L))
            if L: await self.anuncia({"tipo": "varios", "titulo": f"¡{len(L)} REGALO{'S' * (len(L) != 1)} MÁS!", "sub": ", ".join("@" + u for u in U[:4]) + (f" y {len(U) - 4} más" if len(U) > 4 else ""), "user": ""}, j.frase_aviso("varios"))
        if j.r["comida"] >= 25: self.hambre = False
        elif j.r["comida"] < 12 and not self.hambre: self.hambre = True; self.apunta("comida", "¡SIN COMIDA!", "Hacen falta cocineros o la caja de los likes")
        if j.turnos == CFG["turnos_por_noche"] - 1 and not self.alerta: self.alerta = True; self.apunta("horda", j.T["horda"][0], j.T["horda"][1].replace("{n}", str(j.r["defensa"])))
        if j.turnos == 0: self.alerta = False
        self.otros.sort(key=lambda a: a["tipo"] != "horda")
        for _ in range(2):                                             # el resto, dos por descanso para no frenar la cola
            if self.otros and self.otros[0]["tipo"] == "prueba": self.otros.pop(0); v = await self.di("Probando, probando. Uno, dos. Se me oye."); await self.manda({"t": "llamada", "voz": v}); await self.espera(v["dur"] + .8); continue
            if self.otros:
                a = self.otros.pop(0); f = a["tipo"]
                if f == "fin_jefe":                                    # se mira ahora: mientras tanto puede haber llegado otro jefe, o haber vuelto a pagar
                    if any(q["user"] == a["user"] for q in j.r["jefes"]): continue
                    solo = (j.r["ayudante"] or {}).get("user") == a["user"]; f += "_sigue" * bool(j.r["jefes"]); a["sub"] = "Se queda de ayudante" if solo else ""
                await self.anuncia(a, j.frase_aviso(f, a.get("user", "")))
        del self.otros[8:]

    def corte(self):
        if self.salta.is_set(): raise Saltado

    async def espera(self, s):
        try: await asyncio.wait_for(self.salta.wait(), s)
        except asyncio.TimeoutError: pass
        self.corte()

    # ---------- bucle del juego ----------
    async def prepara(self, x):
        x.fijo = True                                                  # ya se está preparando: si escribe otra cosa, no cambia
        if x.audio is None:
            t = "Para " * x.para + x.motivo if self.expres and len(x.motivo) > 3 else x.texto      # en exprés no se lee «quiero entrar porque»; en pantalla sale entero
            for q in (x, *self.j.cola[:2]): self.piensa(q, self.expres)
            x.audio = {**await self.di(t[:1].upper() + t[1:], "gente", x.sprite, self.expres), "texto": x.texto}
        return x.audio

    async def turno(self):
        j = self.j; x = j.siguiente(); antes = dict(j.r); hecho = {"dicho": False, "suma": {}}
        try: await self.turno_de(x, antes, hecho)
        except Saltado:
            if hecho.get("t"): hecho["t"].cancel()
            if not hecho["dicho"]:                 # se saltó antes del veredicto: no cuenta y puede volver a escribir
                for k, n in hecho["suma"].items(): j.r[k] = max(0, j.r[k] - n)
                j.atendido(False); j.r["dentro"] = [q for q in j.r["dentro"] if q[0] != x.uid]
            raise
        except BaseException as e:                 # un fallo del programa no deja a nadie sin respuesta: vuelve a ser el primero (una vez)
            if not hecho["dicho"]:
                for k, n in hecho["suma"].items(): j.r[k] = max(0, j.r[k] - n)
                j.atendido(False)
                if not x.vecino and not x.intentos and not any(q.uid == x.uid for q in j.cola): x.intentos = 1; x.audio = None; j.cola.insert(0, x)
            raise e

    async def turno_de(self, x, antes, hecho):
        j = self.j; prisa = self.expres; voz = await self.prepara(x); llega = .45 if prisa else .75
        await self.manda({"t": "turno", "p": {**x.ver(), "foto": x.foto, "vecino": x.vecino}, "voz": voz, "llega": llega}); await self.estado()
        orden = None; jefe = j.manda(); j.pide = ""                  # si hay jefe, decide siempre: también sobre quien ha pagado y sobre los personajes de relleno
        fin = time.time() + llega + voz["dur"] + .15; ms = self.voz.ms[-6:]; tarda = min(2.5, max(ms, default=600) / 1000 + .1); t = None if jefe else asyncio.create_task(self.resuelve(x, prisa, hecho, fin - tarda)); d = g = None; hecho["t"] = t      # si la IA no llega con tiempo para preparar la voz, frase de siempre: nunca hay pausa
        if jefe: await self.espera(llega + min(1, voz["dur"] / 2)); j.orden = None; j.pide = jefe["uid"]      # lo que llega antes era para la persona anterior: TikTok va con retraso
        await self.espera(max(0, fin - time.time()))
        if t:
            d, g = await t; self.corte()
        if d and d["v"] in "FM" and j.ha_pagado(x):                  # ha pagado mientras hablaba: cambia el veredicto
            antes = dict(j.r); d = j.decidir(x, avisa=True, breve=prisa); hecho["suma"] = {k: j.r[k] - antes[k] for k in ("gente", "comida", "defensa")}; g = asyncio.create_task(self.di(d["frase"], prisa=prisa))
        if jefe:
            seg = CFG.get("espera_jefe_seg", 15); u = jefe["user"]; sigue = lambda: any(q is jefe for q in j.r["jefes"]); v = None if j.orden else await self.di(j.frase_aviso("decide_pago" if j.ha_pagado(x) else "decide", u))
            if v: await self.manda({"t": "espera_jefe", "quien": f"@{u}", "seg": seg, "pago": j.ha_pagado(x), "voz": v})
            habla = time.time() + (v["dur"] + .2 if v else 0); fin = habla + seg      # los 15 segundos empiezan cuando el portero acaba de preguntar
            mitad = fin - seg / 2; dicho = False; ya = lambda: j.orden and (dicho or j.orden != "F" or not j.ha_pagado(x))      # un NO a quien ha pagado no vale: se le explica y se le vuelve a dar su tiempo
            while time.time() < fin and sigue() and not (ya() and time.time() > habla) and not self.salta.is_set():      # solo se acaba antes si contesta (o si lo quitas desde el panel)
                await asyncio.sleep(.1)
                if j.orden and not ya() and time.time() > habla:
                    dicho = True; j.orden = None; v = await self.di(j.frase_aviso("no_vale", u))
                    if not j.orden and not self.salta.is_set(): await self.manda({"t": "espera_jefe", "quien": f"@{u}", "seg": seg, "pago": True, "voz": v}); habla = time.time() + v["dur"] + .2; fin = habla + seg; mitad = fin - seg / 2
                if not j.orden and time.time() > max(mitad, habla):      # a mitad de la espera, el portero le mete prisa (una vez)
                    mitad = float("inf"); v = await self.di(j.frase_aviso("prisa", u), prisa=True)
                    if not j.orden and not self.salta.is_set(): habla = time.time() + v["dur"] + .2; await self.manda({"t": "prisa", "voz": v})
            self.corte()
            orden = j.orden if sigue() else None; j.pide = ""; pago = j.ha_pagado(x); no = pago and orden == "F"      # quien ha pagado entra aunque el jefe diga que no; ese turno no se le gasta
            hecho["jefe"] = None if no else jefe; orden = None if no else orden
            d = j.decidir(x, orden, not orden and not pago and sigue(), "no" if no else pago and not orden, prisa, x.idea.result() if x.idea and x.idea.done() and not x.idea.cancelled() else None); g = asyncio.create_task(self.di(d["frase"], "gente" if orden else "portero", jefe["uid"], prisa))      # el jefe lo dice con su propia voz
        g = await g if asyncio.isfuture(g) else g; self.corte(); hecho["dicho"] = True; j.atendido(d["pago"]); await self.manda({"t": "veredicto", "id": x.id, **d, "voz": g, "jefe": jefe["user"] if orden else ""}); pre = asyncio.create_task(self.prepara(j.proximo()))
        try: await self.espera(g["dur"] + .1)
        finally:                                                       # el turno se le gasta al acabar la frase: en su última decisión sigue en la garita hasta el final
            if hecho.get("jefe") and j.gasta_turno(jefe): self.apunta("fin_jefe", "FIN DEL MANDATO", "", jefe["user"], jefe.get("foto", ""))
        await self.estado(); await self.espera(max(.95 if prisa else 1.9, d.get("dura", 0) - .55)); await pre      # el siguiente echa a andar justo cuando acaba la escena

    async def rescate(self, quien):
        """Galaxia: la horda rodea el refugio, llega el ejército, se gana la partida y empieza otra"""
        n = self.j.rescate(quien); a, b, c = [await self.di(n[k]) for k in ("aviso", "final", "otra")]; lucha = max(7.4, a["dur"] + 2.6); fiesta = max(4.6, b["dur"] + 1)
        await self.manda({"t": "rescate", **n, "voz": a, "voz2": b, "voz3": c, "lucha": lucha, "fiesta": fiesta}); await self.espera(lucha + fiesta); await self.estado(); await self.espera(c["dur"] + .9)

    async def arrasa(self, quien):
        """Corgi: una horda gigante cruza la entrada y se lleva por delante a toda la cola"""
        n = self.j.arrasa(quien); a, b = [await self.di(n[k]) for k in ("aviso", "final")]; paso = max(7.2, a["dur"] + 4)
        await self.manda({"t": "arrasa", **n, "voz": a, "voz2": b, "paso": paso}); await self.espera(paso + .9); await self.estado(); await self.espera(max(2.6, b["dur"] + .3))

    async def noche(self):
        n = self.j.noche(); a = await self.di(n["aviso"]); b = await self.di(n["final"])
        await self.manda({"t": "noche", **n, "voz": a, "voz2": b}); await self.espera(max(5.2, a["dur"] + 2.2)); await self.estado(); await self.espera(b["dur"] + 1.2)
        if n["record"]: self.apunta("record", "¡NUEVO RÉCORD!", f"Llegamos al día {n['dia']}")

    async def monta(self, n=""):
        s = self.j.sorpresa(n); ini, seg, resto = SORPRESAS[s["n"]]; a = await self.di(s["frase"], *(("gente", "vendedor") if s["n"] == "vendedor" else ())); b = await self.di(s["frase2"]); seg = max(seg, ini + a["dur"] + .25); dura = max(seg + resto, seg + b["dur"] + .35)
        return {"t": "sorpresa", **s, "voz": a, "voz2": b, "t1": ini, "t2": round(seg, 2), "dura": round(dura, 2)}

    async def sorpresa(self, m):
        """suceso sorpresa entre turnos: unos segundos, con dos frases"""
        self.sor = None; self.t_sor = time.time() + m["dura"] + random.uniform(.8, 1.25) * CFG.get("sorpresas_cada_min", 3) * 60 * (2 if self.expres else 1)
        self.j.sumar(**m["suma"]); await self.manda(m); await self.espera(m["dura"]); await self.estado()

    def toca_sorpresa(self):
        """las voces se preparan durante un turno y el suceso sale después: así no hay silencio antes. Nunca en el turno previo a la horda"""
        if not CFG.get("sorpresas", True) or time.time() < self.t_sor or self.regalos or self.j.turnos >= CFG["turnos_por_noche"] - 1: return None
        if self.sor and self.sor.done():
            m = None if self.sor.cancelled() or self.sor.exception() else self.sor.result()
            if m and (m["n"] != "apagon" or self.j.hora() in ("tarde", "noche")): return m
            self.sor = None                                            # ya ha amanecido: el apagón no pega, se prepara otro
        if not self.sor: self.sor = asyncio.create_task(self.monta())
        return None

    async def tiempo(self):
        """el portero comenta el tiempo del día nuevo (los días despejados y en exprés, no)"""
        self.dicho_clima = c = self.j.r.get("clima", ""); F = self.j.F["clima"].get(c)
        if F and not self.expres: v = await self.di(self.j.saca("cl" + c, F)); await self.manda({"t": "tiempo", "voz": v}); await self.espera(v["dur"] + .5)

    async def cambia_juego(self):
        """entre turno y turno: mismo directo y misma cola, otro juego. La escena se vuelve a cargar sola en la misma ventana"""
        q, self.pide_tema = self.pide_tema, None
        if not self.j.cambia(q): return
        CFG["tema"] = q
        try: (AQUI / "config.json").write_text(json.dumps(CFG, ensure_ascii=False, indent=2), "utf-8")
        except OSError as e: self.nota(f"[programa] No he podido apuntar el juego en config.json ({e})")      # el cambio vale igual hasta que cierres
        self.ia.cambia(q); self.alerta = False; self.dicho_clima = self.j.r.get("clima", "")
        if self.sor: self.sor.cancel(); self.sor = None                  # llevaba preparada una frase del otro juego
        self.pide_sor = None; self.t_sor = time.time() + random.uniform(80, 130); self.otros = [a for a in self.otros if a["tipo"] != "horda"]
        for x in self.j.cola:
            if x.idea: x.idea.cancel(); x.idea = None
        self.nota(f"[programa] Juego: {self.j.T['nombre']}"); antes = set(self.ws)
        if antes:
            await self.manda({"t": "recarga"}); fin = time.time() + 15
            while time.time() < fin and not self.ws - antes: await asyncio.sleep(.1)      # a que la página nueva esté lista
        await self.estado()

    async def bucle(self):
        solos = 0
        while True:
            try:
                if self.pide_tema: await self.cambia_juego(); continue
                if self.pausa or not self.ws: await asyncio.sleep(.3); continue
                self.salta.clear(); await self.da_avisos()
                if self.arrasan: k, u = self.arrasan.pop(0); await (self.rescate if k == "galaxia" else self.arrasa)(u); continue
                if self.j.toca_noche(): await self.noche(); continue
                if self.pide_sor is not None: n, self.pide_sor = self.pide_sor, None; await self.sorpresa(await self.monta(n)); continue
                if self.dicho_clima != self.j.r.get("clima", ""): await self.tiempo(); continue
                if m := self.toca_sorpresa(): await self.sorpresa(m); continue
                if self.j.cola: solos = 0
                else:
                    solos += 1
                    if solos % 3 == 0:
                        v = await self.di(self.j.elige("llamada", self.j.F["llamada"])); await self.manda({"t": "llamada", "voz": v}); await self.espera(v["dur"] + .8)
                        if self.j.cola: continue
                await self.turno(); self.j.guardar()
            except Saltado: await self.manda({"t": "corta"}); await self.estado(); await asyncio.sleep(.45)
            except asyncio.CancelledError: raise
            except Exception as e: self.nota(f"[juego] {type(e).__name__} {str(e)[:120]} · {traceback.extract_tb(e.__traceback__)[-1].name}"); await self.manda({"t": "corta"}); await asyncio.sleep(1)

    async def vigila(self):
        """cada 5 s: guarda la cola y, si el juego lleva demasiado rato parado, lo desatasca solo"""
        antes = None
        while True:
            await asyncio.sleep(5); ahora = time.time(); q = (len(self.j.cola), self.j.cola[0].id if self.j.cola else "", self.j.n, sum(self.j.saldo.values()), len(self.j.pagados), self.j.likes)
            if q != antes and self.j.guardar(): antes = q
            if self.pausa or not self.ws: self.vivo = ahora; continue
            if ahora - self.vivo > 60: self.nota("[juego] seguía parado: lo arranco de nuevo"); self.arranca_juego()
            elif ahora - self.vivo > 40 and not self.forzado: self.forzado = True; self.nota("[juego] llevaba 40 s parado: paso al siguiente"); self.salta.set()

    def arranca_juego(self):
        if self.tarea: self.tarea.cancel()
        self.vivo = time.time(); self.forzado = False; self.salta.clear(); self.tarea = asyncio.ensure_future(self.bucle())

    async def siempre(self, f):
        """si una parte del programa se cae, se vuelve a levantar sin tocar las demás"""
        while True:
            try: return await f(self) if f is demo else await f()
            except asyncio.CancelledError: raise
            except Exception as e: self.nota(f"[programa] {f.__name__}: {type(e).__name__} {str(e)[:120]}. Lo vuelvo a arrancar"); await asyncio.sleep(3)

    # ---------- TikTok ----------
    async def tiktok(self):
        from TikTokLive import TikTokLiveClient
        from TikTokLive.client.errors import AgeRestrictedError, SignatureRateLimitError, UserNotFoundError, UserOfflineError
        espera = 15; yo = CFG["usuario_tiktok"]
        while True:
            fijo = 0; c = TikTokLiveClient(unique_id=yo); escuchar(c, self); t0 = time.time(); lec = self.lector
            try:
                self.con = "buscando el directo"; await self.estado(); self.reconecta = False; t = await asyncio.wait_for(c.start(), 45); lec.empieza(); d_sala(self, c.room_id); await self.estado(); cambio, pausa = time.time(), 60
                while not (await asyncio.wait([t], timeout=1))[0]:
                    lec.previos = True; mano = self.reconecta; self.reconecta = False
                    if not mano and (not (lec.muerto() or lec.mudo()) or time.time() - cambio < pausa): continue
                    # conexión colgada o sin comentarios: se abre otra y, cuando funciona, se cierra la vieja (así no se pierde ningún regalo)
                    self.nota("[tiktok] " + ("Reconexión pedida desde el panel" if mano else f"TikTok no manda {'nada' if lec.muerto() else 'comentarios'} desde hace un rato: abro otra conexión")); cambio = time.time(); pausa = min(900, pausa * 2); c2 = TikTokLiveClient(unique_id=yo); escuchar(c2, self)
                    try: t2 = await asyncio.wait_for(c2.start(room_id=c.room_id, fetch_live_check=False), 25); await asyncio.sleep(2); vieja, c, t = c, c2, t2; lec.ultimo = time.monotonic(); self.avisa("Reconectado con TikTok" if mano else ""); await asyncio.wait_for(vieja.disconnect(), 5); await vieja.web.close()
                    except Exception as e: lec.fallo("No he podido abrir otra conexión", e); await c2.web.close() if c is not c2 else None
                await t
                motivo = "se cortó la conexión"
            except asyncio.TimeoutError: motivo = "TikTok no responde"
            except UserOfflineError: motivo = f"{yo} no está en directo todavía. Me conecto solo cuando empieces"; fijo = 20
            except UserNotFoundError: motivo = f"TikTok no encuentra ningún directo de {yo}. Revisa que el usuario esté bien escrito (se cambia en config.json)"; fijo = 20
            except AgeRestrictedError: motivo = "el directo está marcado para mayores de 18 y no puedo leer el chat. Quita esa opción en LIVE Studio"
            except SignatureRateLimitError: motivo = "límite gratuito de conexiones, espero"; espera = max(espera, 120)
            except asyncio.CancelledError: raise
            except Exception as e: motivo = f"No consigo leer el directo ({type(e).__name__})"; self.nota("[tiktok] detalle: " + str(e)[:200])
            finally:
                try: await asyncio.wait_for(c.disconnect(), 5); await c.web.close()
                except Exception: pass
            espera = fijo or (15 if time.time() - t0 > 120 else min(300, espera * 1.5))
            self.con = f"{motivo} (reintento en {int(espera)} s)"; (print if fijo else self.nota)("[tiktok] " + self.con); await self.estado(); hasta = time.time() + espera
            while time.time() < hasta and not self.reconecta: await asyncio.sleep(.3)      # el botón «Reconectar» se salta la espera

    # ---------- panel ----------
    def avisa(self, t):
        if t: self.dice = (time.time(), t)

    def salud(self):
        """semáforo del panel: [clave, 0 bien · 1 atención · 2 fallo, texto]"""
        L = self.lector.resumen(); n = L["n"]; ahora = time.time(); p = self.pulso; viejo = ahora - p["hora"] if p else 0; S = []; con = self.con == "conectado"
        S.append(["tiktok", 0 if con or DEMO else 1, "Demo: todo el chat es inventado. Para el directo abre iniciar-con-ventana.bat" if DEMO else f"Conectado · {n['regalos']} regalos · {n['likes']} avisos de likes · {n['entradas']} entradas" if con else self.con[:1].upper() + self.con[1:]])
        if not DEMO: S.append(["chat", 2 if con and L["mudo"] else 0, "Sin conexión todavía" if not con else f"TikTok manda likes o regalos, pero ningún comentario desde hace {L['hace']} s. Pruebo otra conexión yo solo. En LIVE Studio, en la rueda del chat, desactiva «Ocultar comentarios que puedan ser spam u ofensivos»" if L["mudo"] else f"{n['comentarios']} comentarios · el último hace {L['hace']} s" if n["comentarios"] else "Aún no ha llegado ninguno"])
        S.append(["escena", 2, "Cerrada: en el directo no se mueve nada"] if not self.ws else ["escena", 2, f"No responde desde hace {viejo:.0f} s: la imagen puede estar congelada"] if p and viejo > 12 else ["escena", 1, f"Abierta {len(self.ws)} veces: se oye doble. Cierra las que sobren"] if len(self.ws) > 1 else ["escena", 2, "Minimizada o tapada: en el directo se ve congelada. Vuelve a ponerla en pantalla"] if p and (p["oculta"] or p["fps"] < 3) else ["escena", 1, f"Va lenta ({p['fps']:.0f} imágenes por segundo). Cierra programas que no uses"] if p and p["fps"] < 15 else ["escena", 0, f"Bien · {p['fps']:.0f} imágenes por segundo" if p else "Abierta"])
        ms = sum(self.voz.ms) / len(self.voz.ms) if self.voz.ms else 0
        S.append(["voz", 2, "Las voces no cargan" if not self.voz.baja else "Descargando las voces"] if not self.voz.lista else ["voz", 2, "Bloqueado por el navegador: haz un clic dentro de la ventana de la escena"] if self.ws and p and viejo <= 12 and p["audio"] != "running" else ["voz", 1, "La voz está fallando"] if self.voz.mal else ["voz", 1, f"Voces lentas ({ms:.0f} ms)"] if ms > 2500 else ["voz", 0, f"Bien · {ms:.0f} ms por frase"])
        ms = sorted(self.ia.ms)[len(self.ia.ms) // 2] / 1000 if self.ia.ms else 0
        S.append(["ia", 0, f"Pensando · {ms:.1f} s por respuesta" + (f" · lo último: {self.ia.pensado}" if self.ia.pensado else "")] if self.ia.lista else ["ia", 1 if CFG.get("ia", True) else 0, "Apagada: contestan las frases de siempre" if not CFG.get("ia", True) else f"Espera a que cierres {self.otra}: dos a la vez no caben en la tarjeta gráfica" if self.otra else self.ia.estado])
        q = ahora - self.vivo; S.append(["juego", 1, "En pausa"] if self.pausa else ["juego", 1, "Esperando a que se abra la escena"] if not self.ws else ["juego", 2 if q > 40 else 1, f"Parado desde hace {q:.0f} s"] if q > 25 else ["juego", 0, f"Bien · turno {self.j.turnos} de esta noche"])
        return S

    def persona(self, nombre):
        """@ escrito en el panel -> (id, usuario, foto). Si aún no ha escrito ni regalado, se crea con su nombre"""
        n = CONTROL.sub("", str(nombre)).strip().lstrip("@").strip()[:40]
        if not n: return None
        x = self.j.busca("", n); return self.gente.get(n.lower()) or (x and (x.uid, x.user, x.foto)) or ("m:" + n.lower(), n, "")

    async def arregla(self, k, c):
        """botones de arreglo. Devuelve lo que ha pasado, para decirlo en el panel"""
        j = self.j
        if k == "reconectar":
            if DEMO: return "En la demo no hay conexión con TikTok"
            falta = 20 - (time.time() - self.t_rec)
            if falta > 0: return f"Espera {falta:.0f} s: TikTok limita las reconexiones"
            self.t_rec = time.time(); self.reconecta = True; return "Reconectando con TikTok… La cola no se toca"
        if k == "recargar":
            if not self.ws: return "La escena está cerrada: usa «Abrir la escena»"
            await self.manda({"t": "recarga"}); return "Escena recargada"
        if k == "abrir":
            if self.ws and self.pulso and time.time() - self.pulso["hora"] < 12: return "La escena ya está abierta y responde"
            abre_escena(); return f"Abriendo la escena. Si LIVE Studio no la coge, vuelve a elegir la ventana «{NOMBRE}»"
        if k == "voces": self.voz.sin = False; ok = await asyncio.to_thread(self.voz.carga); return "Voces cargadas de nuevo" if ok else "Las voces no cargan: ejecuta instalar.bat"
        if k == "probar_voz": self.otros.insert(0, {"tipo": "prueba"}); return "El portero lo dirá al acabar la conversación. Se oye en el directo"
        if k == "vaciar": n = len(j.cola); j.cola.clear(); j.guardar(); return f"Cola vaciada ({n}). Quien tenía pase lo conserva"
        if k == "quitar_jefe":
            if not j.r["jefes"] and (h := j.r.get("ayudante")): j.r["ayudante"] = None; j.guardar(); return f"@{h['user']} ya no es ayudante"
            if not j.r["jefes"]: return "No hay ningún jefe"
            q = j.r["jefes"].pop(0); j.guardar(); return f"@{q['user']} ya no es el jefe"
        if k == "ia":
            CFG["ia"] = not CFG.get("ia", True); (AQUI / "config.json").write_text(json.dumps(CFG, ensure_ascii=False, indent=2), "utf-8"); return "IA activada: el portero piensa cada respuesta" if CFG["ia"] else "IA apagada: contestan las frases de siempre"
        if k == "expres":
            CFG["expres"] = not self.expres; (AQUI / "config.json").write_text(json.dumps(CFG, ensure_ascii=False, indent=2), "utf-8"); return "Modo exprés activado: se nota desde el próximo turno" if self.expres else "Modo exprés desactivado: vuelven los turnos normales"
        if k == "juego":
            q = str(c.get("que", ""))
            if q not in JUEGOS: return "Ese juego no está en esta carpeta"
            if q == j.tema: self.pide_tema = None; return f"Ya está puesto: {TEMAS[q]['nombre']}"
            self.pide_tema = q; return f"{TEMAS[q]['nombre']}: cambia en cuanto acabe este turno. La cola y los jefes siguen"
        if k == "sorpresa":
            n = str(c.get("que", "")); self.pide_sor = n if n in SORPRESAS else ""; return "Suceso sorpresa en cuanto acabe el turno"
        if k == "sorpresas":
            CFG["sorpresas"] = not CFG.get("sorpresas", True); (AQUI / "config.json").write_text(json.dumps(CFG, ensure_ascii=False, indent=2), "utf-8"); return "Sucesos sorpresa activados: uno cada pocos minutos" if CFG["sorpresas"] else "Sucesos sorpresa desactivados"
        if k == "clima":
            n = str(c.get("que", "")); j.r["clima"] = n if n in CLIMAS else "despejado"; self.dicho_clima = j.r["clima"]; j.guardar(); await self.estado(); return "Tiempo cambiado. Con el próximo día vuelve a cambiar solo"
        if k == "despensa": j.r.update(comida=max(80, j.r["comida"]), defensa=max(80, j.r["defensa"])); j.guardar(); return "Comida y defensa al 80 % o más"
        if k == "callar_avisos": n = len(self.otros) + len(self.avances); self.otros.clear(); self.avances.clear(); return f"{n} avisos borrados. Los regalos grandes siguen pendientes"
        if k == "perdonar": n = len(j.r["vetados"]); j.r["vetados"] = []; j.guardar(); return f"{n} personas pueden volver a entrar"
        if k == "reiniciar":
            for g in self.regalos: self.suceso(j.regalo(**g))
            for t, u in self.arrasan: (j.rescate if t == "galaxia" else j.arrasa)(u)      # no se ve la animación, pero cuenta
            self.regalos = []; j.guardar(); self.nota("[programa] Reinicio pedido desde el panel")
            if os.environ.get("REFUGIO_BUCLE"): asyncio.get_running_loop().call_later(.4, os._exit, 75)
            elif os.name != "nt": os.environ["REFUGIO_OTRA"] = "1"; asyncio.get_running_loop().call_later(.4, os.execv, sys.executable, [sys.executable] + sys.argv)
            else: return "Este botón solo funciona si abres el programa con iniciar-con-ventana.bat"
            return "Reiniciando… Vuelve en unos segundos, con la misma cola"
        # ----- a una persona -----
        z = self.persona(c.get("user", ""))
        if not z: return "Escribe primero el @ de la persona"
        uid, user, foto = z; x = j.busca(uid, user)
        if k == "meter" or k == "primero" and not x:
            if x: return f"@{user} ya está en la cola, en el puesto {j.cola.index(x) + 1}"
            t = str(c.get("texto", "")).strip()[:200] or "quiero entrar"; r = await self.comentario(uid, user, foto, t if "quiero" in t.lower() else "quiero entrar porque " + t); x = j.busca(uid, user)
            if not x: return f"No ha entrado: {DICE.get(r, r)}"
            if k == "meter": return f"@{user} está en la cola, en el puesto {j.cola.index(x) + 1}"
        if k == "primero": j.cola.remove(x); j.cola.insert(0, x); await self.estado(); return f"@{user} es la siguiente persona"
        if k == "dar":
            try: m = int(c.get("monedas", 0))
            except (TypeError, ValueError): m = 0
            if not 0 < m <= 50000: return "Elige cuántas monedas"
            await self.regalo(uid, user, foto, "a mano", m); return f"Regalo de {m} apuntado a @{user}"
        if k == "sacar":
            if not x: return f"@{user} no está en la cola"
            j.cola.remove(x); j.guardar(); return f"@{user} fuera de la cola. Puede volver a escribir"
        if k == "vetar":
            if uid not in j.r["vetados"]: j.r["vetados"].append(uid); j.r["dentro"] = [q for q in j.r["dentro"] if q[0] != uid]
            if x: j.cola.remove(x)
            j.r["jefes"] = [q for q in j.r["jefes"] if q["uid"] != uid]; j.r["ayudante"] = None if (j.r.get("ayudante") or {}).get("uid") == uid else j.r.get("ayudante"); j.guardar(); return f"@{user} expulsado: no volverá a entrar"
        return ""

    def informe(self):
        """texto para pedir ayuda: lo copia el botón del panel"""
        h = int(time.time() - self.nace); L = self.lector.resumen()
        return "\n".join([f"INFORME DE {NOMBRE.upper()} · versión {VERSION} · {time.strftime('%d/%m/%Y %H:%M:%S')}", f"{sys.platform} · Python {sys.version.split()[0]} · abierto desde hace {h // 3600} h {h % 3600 // 60} min · {'demo' if DEMO else 'directo'}", "",
            *(f"{('BIEN', 'OJO', 'FALLO')[n]} · {k}: {t}" for k, n, t in self.salud()), f"recibido: {L['n']} · último comentario hace {L['hace']} s", f"cola {len(self.j.cola)} · pases {len(self.j.saldo)} · jefes {len(self.j.r['jefes'])} · avisos pendientes {len(self.regalos) + len(self.otros) + len(self.avances)} · pantalla {self.pulso and {q: v for q, v in self.pulso.items() if q != 'hora'}}", "", "LO QUE HA PASADO:", *(self.notas[-40:] or ["nada raro"]), "", "ÚLTIMOS MENSAJES:", *self.log[-15:]])


def d_sala(d, sala): d.con = "conectado"; d.j.nueva_sala(sala); d.nota("[tiktok] conectado al directo. Ya puedes probar el chat y los regalos.")


async def cierra(w):
    try: await asyncio.wait_for(w.close(), 3)
    except Exception: pass


def quien(u):
    f = getattr(u, "avatar_thumb", None); L = list(getattr(f, "url_list", None) or [])
    return str(u.id), u.unique_id or u.nickname or "", next((x for x in L if x.startswith("https://")), "")


def escuchar(c, d):
    from TikTokLive.events import CommentEvent, FollowEvent, GiftEvent, LikeEvent, ShareEvent
    async def com(e):
        if e.user: await d.comentario(*quien(e.user), e.comment)
    async def reg(e):
        if e.user and e.gift and not e.streaking: await d.regalo(*quien(e.user), e.gift.name or "regalo", int(e.gift.diamond_count or 0) * max(1, int(e.repeat_count or 1)), int(e.gift.diamond_count or 0))
    async def lik(e): await d.like(int(e.count or 0), *(quien(e.user) if e.user else ()))
    async def seg(e):
        if e.user: await d.sigue(*quien(e.user))
    async def sha(e):
        if e.user: await d.comparte(*quien(e.user))
    d.lector.engancha(c)      # los comentarios los lee lector.py; «com» queda de reserva
    for ev, f in ((CommentEvent, com), (GiftEvent, reg), (LikeEvent, lik), (FollowEvent, seg), (ShareEvent, sha)): c.add_listener(ev, f)


async def demo(d):
    """chat inventado para probar: todos los nombres empiezan por demo_"""
    M = ["quiero entrar porque sé cocinar paella", "Quiero entrar porque tengo mucha hambre", "quiero entrar xq mi perro tiene miedo", "Quiero entrar porque soy enfermera y tengo vendas", "quiero entrar pq juego al fortnite todo el dia",
         "quiero entrar porque arreglo motores", "QUIERO ENTRAR PORQUE ME PERSIGUE MI SUEGRA", "quiero entrar", "quiero entrar porque te quiero", "quiero entrar para usar el wifi", "quiero entrar porque me han mordido un poquito", "Quiero entrar porque necesito ir al baño",
         "quiero entrar porque tengo un unicornio en casa", "quiero entrar porque he perdido el autobús", "Quiero entrar porque mañana tengo examen", "en qué puesto voy?", "cuánto me falta", "hola que tal", "en que puesto voy", "jajajaja", "qué hay que hacer aquí?", "saludos desde Murcia", "quiero entrar porque puedo pelear con zombis", "quiero entrar porque llevo un tractor lleno de tomates"]
    N = ["demo_lucia", "demo_marcos7", "demo_vane", "demo_iker", "demo_abuela", "demo_pixel", "demo_noa", "demo_toni", "demo_kiwi", "demo_rayo", "demo_sara", "demo_leo"]
    G = [("Rosa", 1), ("Rosa", 5), ("Rosa grande", 10), ("Rosa grande", 10), ("Confeti", 100), ("Genio mágico", 200), ("Corgi", 299)]; n = 0; d.j.nueva_sala(f"demo{time.time()}")
    while True:
        await asyncio.sleep(random.uniform(2.5, 6)); n += 1; u = random.choice(N)
        await d.comentario(u, u, "", random.choice(M)); await d.like(random.randint(5, 60), u, u)
        if n % 5 == 0: u = random.choice(d.j.cola).uid if d.j.cola and random.random() < .7 else random.choice(N); g = random.choices(G, [5, 4, 3, 3, 2, 2, 1])[0]; await d.regalo(u, u, "", *g)
        if d.j.r["jefes"] and n % 2: q = d.j.r["jefes"][0]; await d.comentario(q["uid"], q["user"], "", random.choice(("sí", "no", "curra")))      # el jefe de mentira también contesta
        if n % 7 == 0: u = f"demo_{random.choice(N)[5:]}{n}"; await d.sigue(u, u, "")
        if n % 11 == 0: u = f"demo_{random.choice(N)[5:]}{n}"; await d.comparte(u, u, "")


ARREGLOS = {"juego", "sorpresa", "sorpresas", "clima", "expres", "ia", "reconectar", "recargar", "abrir", "voces", "probar_voz", "vaciar", "quitar_jefe", "despensa", "callar_avisos", "perdonar", "reiniciar", "meter", "primero", "dar", "sacar", "vetar"}


def app(d):
    a = web.Application(); ok = {f"http://{h}:{CFG['puerto']}" for h in ("127.0.0.1", "localhost")}; d.ventana = False

    async def ws(q):
        if q.headers.get("Origin") not in ok: raise web.HTTPForbidden()      # solo páginas de este mismo PC
        w = web.WebSocketResponse(heartbeat=20); await w.prepare(q); panel = "panel" in q.query
        d.panel |= panel
        if not panel: d.ws.add(w); d.pulso = None; d.ventana |= "ventana" in q.query; await d.estado()
        try:
            async for m in w:
                if m.type != WSMsgType.TEXT: continue
                try: c = json.loads(m.data); k = c.get("c")
                except (ValueError, AttributeError): continue
                if not panel:                                                # latido de la escena, cada 2 s
                    if k == "latido" and w in d.ws: d.pulso = {"hora": time.time(), "fps": float(c.get("fps") or 0), "audio": str(c.get("audio"))[:20], "oculta": bool(c.get("oculta")), "fallos": str(c.get("fallos") or "")[:200]}
                    continue
                if k == "pausa": d.pausa = not d.pausa
                elif k == "saltar": d.salta.set()
                elif k == "menu": CFG["menu_tiktok"] = not CFG.get("menu_tiktok", False); (AQUI / "config.json").write_text(json.dumps(CFG, ensure_ascii=False, indent=2), "utf-8")
                elif k == "comentario": await d.comentario("panel_" + c["user"], c["user"], "", c["texto"])
                elif k == "regalo":
                    u = "panel_" + c["user"]
                    await d.comentario(u, c["user"], "", c["texto"])      # primero se pone a la cola, como haría un espectador
                    await d.regalo(u, c["user"], "", "prueba", int(c["monedas"]))
                elif k == "sigue": d.vistos.discard("panel"); await d.sigue("panel", c["user"], "")
                elif k == "comparte": d.vistos.discard(("c", "panel")); await d.comparte("panel", c["user"], "")
                elif k == "likes": await d.like(CFG["likes_por_caja"])
                elif k == "gustos": d.gustan.pop("panel", 0); await d.like(100, "panel", c["user"])
                elif k == "noche": d.j.turnos = 999
                elif k in ARREGLOS:
                    try: d.avisa(await d.arregla(k, c))
                    except Exception as e: d.nota(f"[panel] {k}: {type(e).__name__} {str(e)[:120]}"); d.avisa("No ha funcionado. Copia el informe y mándamelo")
                if k != "ver": await d.estado()
                await w.send_json({**d.j.estado(), "con": d.con, "pausa": d.pausa, "log": d.log[-14:], "lista": [x.user for x in d.j.cola[:30]], "ms": round(sum(d.voz.ms) / len(d.voz.ms)) if d.voz.ms else 0, "version": VERSION, "pide_tema": d.pide_tema, "juegos": JUEGOS, "salud": d.salud(), "dice": d.dice[1] if time.time() - d.dice[0] < 7 else "", "vetados": len(d.j.r["vetados"]), "jefes": [q["user"] for q in d.j.r["jefes"]], "menu": CFG.get("menu_tiktok", False), "expres": d.expres, "sorpresas": CFG.get("sorpresas", True), "ia": CFG.get("ia", True), "pantallas": len(d.ws), "avisos": len(d.regalos) + len(d.otros) + len(d.avances)})
        finally: d.ws.discard(w)
        return w

    async def voz(q):
        b = d.voz.audios.get(int(q.match_info["n"]))
        if not b: raise web.HTTPNotFound()
        return web.Response(body=b, content_type="audio/wav")

    async def fich(q):
        n = q.match_info["f"] or d.j.T["pagina"]; f = (AQUI / "web" / n).resolve()
        if (AQUI / "web").resolve() not in f.parents or not f.is_file(): raise web.HTTPNotFound()
        b = f.read_bytes(); b = b.replace(b"Refugio 24", html.escape(NOMBRE).encode()) if f.suffix == ".html" else b      # el título es también el nombre de la ventana que captura LIVE Studio
        return web.Response(body=b, content_type=MIME.get(f.suffix, "application/octet-stream"), charset="utf-8" if f.suffix in (".html", ".js", ".css", ".json") else None, headers={"Cache-Control": "no-cache"})

    async def pub(q): return web.json_response(d.rotula())

    async def inf(q): return web.Response(text=d.informe(), headers={"Cache-Control": "no-store"})

    async def cerrar(q):                                                   # lo pide otra copia que se acaba de abrir
        if q.headers.get("X-Refugio") != "1": raise web.HTTPForbidden()
        d.j.guardar(); print("\nHas abierto el programa otra vez: esta copia se cierra."); asyncio.get_running_loop().call_later(.3, os._exit, 0); return web.Response(text="ok")

    a.add_routes([web.post("/cerrar", cerrar), web.get("/informe", inf), web.get("/config-publica", pub), web.get("/ws", ws), web.get(r"/voz/{n:\d+}.wav", voz), web.get("/{f:.*}", fich)]); return a


def pide(puerto, ruta="/", **k):
    q = urllib.request.Request(f"http://127.0.0.1:{puerto}{ruta}", **k)
    try: return urllib.request.build_opener(urllib.request.ProxyHandler({})).open(q, timeout=2).read().decode("utf-8", "replace")
    except (OSError, ValueError, http.client.HTTPException): return ""


def libre(puerto):
    with socket.socket() as s:
        if os.name != "nt": s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try: s.bind(("127.0.0.1", puerto)); return True
        except OSError: return False


def otra(yo):
    """nombre del otro juego, si tienes abiertas a la vez dos instalaciones distintas (el refugio y el barco pirata suelto)"""
    for b in (8024, 8064):
        for p in range(b, b + 6):
            if p != yo and not libre(p) and (m := re.search(r"<title>Panel · ([^<]+)</title>", pide(p, "/panel.html"))): return html.unescape(m[1])
    return ""


def puerto():
    """deja libre el puerto: cierra la copia que ya estuviera abierta; si lo usa otro programa o Windows, coge otro"""
    p = CFG["puerto"]
    if os.environ.get("REFUGIO_OTRA"):                                     # reinicio desde el panel: la ventana de la escena espera en el mismo puerto
        for _ in range(60):
            if libre(p): return p
            time.sleep(.2)
    if libre(p): return p
    if f"<title>{html.escape(NOMBRE)}</title>" in pide(p):
        print("El programa ya estaba abierto (quizá la demo): cierro esa copia y sigo con esta.")
        if not pide(p, "/cerrar", data=b"", headers={"X-Refugio": "1"}) and os.name == "nt":      # copia de una versión anterior
            t = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True, errors="replace").stdout
            n = re.search(rf"127\.0\.0\.1:{p}\s+0\.0\.0\.0:0\s+\S+\s+(\d+)", t)
            if n: subprocess.run(["taskkill", "/F", "/PID", n[1]], capture_output=True)
        for _ in range(40):
            if libre(p): return p
            time.sleep(.2)
        sys.exit(f"No he podido cerrar la otra copia. Cierra todas las ventanas negras de {NOMBRE} y abre el programa otra vez.")
    n = next((n for n in (*range(p + 1, p + 6), 18024, 28024, 38024) if libre(n)), None)
    if not n: sys.exit("No encuentro ningún puerto libre. Reinicia el PC y prueba otra vez.")
    print(f"El puerto {p} lo usa otro programa: uso el {n}."); return n


def abre_escena():
    """la escena en una ventana de Edge que no se duerme al taparla"""
    u = f"http://127.0.0.1:{CFG['puerto']}/"; edge = next((p for v in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA") if (p := Path(os.environ.get(v, "")) / "Microsoft/Edge/Application/msedge.exe").is_file()), None)
    if edge: subprocess.Popen([str(edge), f"--user-data-dir={Path(os.environ['LOCALAPPDATA']) / (re.sub(r'[^a-z0-9]', '', NOMBRE.lower()) or 'refugio24')}", f"--app={u}?ventana", "--window-size=560,1000", "--window-position=20,0", "--disable-features=CalculateNativeWinOcclusion", "--no-first-run", "--autoplay-policy=no-user-gesture-required", "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding", "--disable-background-timer-throttling"])
    else: webbrowser.open(u)


async def abrir(d):
    """abre el panel y, si se pide, la escena"""
    if "--ventana" in sys.argv:
        for _ in range(16):                                                # si la ventana de antes sigue abierta se reutiliza (LIVE Studio no pierde la captura)
            if d.ventana: break
            await asyncio.sleep(.2)
    if "--ventana" in sys.argv and not d.ventana: abre_escena()
    if not (os.environ.get("REFUGIO_OTRA") and d.panel): webbrowser.open(f"http://127.0.0.1:{CFG['puerto']}/panel.html")      # al reiniciar, el panel que ya estaba abierto sigue valiendo


async def espera_a_la_otra(d):
    """dos cerebros no caben en la tarjeta gráfica: el del segundo que se abre espera a que cierres el primero"""
    while d.otra:
        await asyncio.sleep(5); d.otra = await asyncio.to_thread(otra, CFG["puerto"])
        if not d.otra: d.nota("[programa] Ya solo queda abierto este juego")


async def main():
    libre_ = puerto()
    if not DEMO and CFG["usuario_tiktok"] in ("", "@TU_CUENTA"):
        u = input("Escribe tu usuario de TikTok (por ejemplo @micuenta) y pulsa Intro: ").strip().strip("/").split("/")[-1].split("?")[0].lstrip("@")
        if not re.fullmatch(r"[\w.]{2,30}", u): sys.exit("Ese usuario no parece válido. Vuelve a abrir el programa y prueba otra vez.")
        CFG["usuario_tiktok"] = "@" + u; (AQUI / "config.json").write_text(json.dumps(CFG, ensure_ascii=False, indent=2), "utf-8"); print("Guardado: @" + u)
    CFG["puerto"] = libre_
    d = Directo(); d.otra = otra(libre_); r = web.AppRunner(app(d), access_log=None); await r.setup(); 
    try: await web.TCPSite(r, "127.0.0.1", CFG["puerto"]).start()
    except OSError: sys.exit(f"El puerto {CFG['puerto']} se ha ocupado justo ahora. Abre el programa otra vez.")
    print(f"\n  {NOMBRE}, versión {VERSION}\n  Escena:  http://127.0.0.1:{CFG['puerto']}/\n  Panel:   http://127.0.0.1:{CFG['puerto']}/panel.html\n\n  No cierres esta ventana negra mientras emites. Para apagar el programa, ciérrala.\n")
    if "--abrir" in sys.argv: await abrir(d)
    if d.j.cola: d.nota(f"[programa] Recuperada la cola: {len(d.j.cola)} personas")
    if d.otra: d.nota(f"[programa] También tienes abierto {d.otra}: se oirán los dos. Para emitir, deja solo uno")
    d.arranca_juego(); await asyncio.gather(lee_rotulos(d), voces_nuevas(d), espera_a_la_otra(d), d.ia.vigila(lambda: CFG.get("ia", True) and not d.otra, lambda: not d.voz.baja and d.con != "conectado"), d.siempre(d.vigila), d.siempre(demo if DEMO else d.tiktok))

if __name__ == "__main__":
    nace = time.time()
    try: asyncio.run(main())
    except KeyboardInterrupt: pass
    except Exception:
        t = traceback.format_exc(); print(t); (AQUI / "registro.txt").open("a", encoding="utf-8").write(t)
        if os.environ.get("REFUGIO_BUCLE") and time.time() - nace > 60: os._exit(75)      # iniciar.bat lo vuelve a abrir solo
        sys.exit(1)
