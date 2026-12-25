"""Reglas del refugio: cola, filtro, decisiones del portero, regalos y noches. Sin red ni voz (fácil de probar)."""
import json, random, re, time, unicodedata, zlib
from dataclasses import dataclass, field
from pathlib import Path

AQUI = Path(__file__).parent
SPRITES = 12


def plano(t):
    """minúsculas sin acentos (conserva la ñ)"""
    t = t.lower().replace("ñ", "\0")
    t = "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))
    return t.replace("\0", "ñ")


ENTRAR = re.compile(
    r"^\W*(?:hola\W+)?(?:(?:yo )?(?:quiero|kiero|qiero|kero|quisiera|necesito) (?:entrar|pasar)|(?:dejame|dejadme|me dejas) (?:entrar|pasar))\b\W*"
    r"(?:(?:por ?que|porq|porke|xq|xk|pq|pk|x q|ya que|para|pa|pues|por)\b\W*)?")
ABREV = {"xq": "porque", "pq": "porque", "xk": "porque", "pk": "porque", "porq": "porque", "porke": "porque", "q": "que", "k": "que",
         "tb": "también", "tmb": "también", "d": "de", "kiero": "quiero", "qiero": "quiero", "kero": "quiero", "toy": "estoy", "tngo": "tengo", "x": "por", "xfa": "por favor", "porfa": "por favor", "pa": "para", "muxo": "mucho", "mxo": "mucho"}
# el portero repite la frase cambiando de persona: "tengo hambre" -> "¿Que tienes hambre?"
GIRO = {"tengo": "tienes", "soy": "eres", "estoy": "estás", "puedo": "puedes", "quiero": "quieres", "hago": "haces", "voy": "vas", "vengo": "vienes",
        "traigo": "traes", "llevo": "llevas", "he": "has", "mi": "tu", "mis": "tus", "me": "te", "yo": "tú", "mio": "tuyo", "mia": "tuya", "conmigo": "contigo",
        "necesito": "necesitas", "busco": "buscas", "vivo": "vives", "cocino": "cocinas", "conozco": "conoces", "odio": "odias", "amo": "amas", "perdi": "perdiste",
        "fui": "fuiste", "juego": "juegas", "corro": "corres", "canto": "cantas", "arreglo": "arreglas", "cultivo": "cultivas", "huyo": "huyes", "debo": "debes",
        "te": "me", "tu": "mi", "tus": "mis", "ti": "mí", "eres": "soy", "tienes": "tengo", "contigo": "conmigo", "estas": "estoy", "nos": "os", "nuestro": "vuestro", "nuestra": "vuestra",
        "somos": "sois", "tenemos": "tenéis", "estamos": "estáis", "podemos": "podéis", "hemos": "habéis", "vamos": "vais", "queremos": "queréis"}
EMOJI = re.compile("[\U0001F000-\U0001FFFF\u2190-\u2BFF\uFE0F\u200D\u20E3]")


def limpiar(t, maximo):
    """texto para mostrar y para leer"""
    t = EMOJI.sub("", t).replace("\n", " ")
    t = re.sub(r"(.)\1{2,}", r"\1\1", t)
    if sum(c.isupper() for c in t) > 6: t = t.lower()
    t = " ".join(ABREV.get(p.lower(), p) for p in t.split())
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > maximo: t = t[:maximo].rsplit(" ", 1)[0] + "…"
    return t[:1].upper() + t[1:]


def eco(motivo, para):
    """el motivo dicho por el portero, o '' si no queda natural"""
    m = re.sub(r"[.!?¡¿…,;:\s]+$", "", motivo.strip())
    if not m or len(m) > 46 or len(m.split()) > 9 or re.search(r"[.!?;]", m): return ""
    p = m.split(); s = []
    for i, w in enumerate(p):
        k = plano(w.strip(","))
        if k in ("se", "sé") and (i == 0 or plano(p[i - 1]) in ("no", "ya", "y", "que")) and (i + 1 < len(p) and (w == "sé" or re.search(r"[aei]r(l[oa]s?)?$", plano(p[i + 1])))): s.append("sabes"); continue
        if w.lower() == "sé": s.append("sabes"); continue
        if w == "él": s.append(w); continue
        s.append(GIRO.get(k, w))
    f = " ".join(s); f = f[:1].lower() + f[1:]
    return f"¿{'Para' if para else 'Que'} {f}?"


@dataclass
class Persona:
    id: str; uid: str; user: str; foto: str; texto: str; motivo: str; para: bool; sprite: int
    vip: bool = False; top: bool = False; vecino: bool = False; audio: object = None

    def ver(self): return {"id": self.id, "user": self.user, "sprite": self.sprite, "vip": self.vip}


ORDENES = (("E", "👍✅", r"si+|entra|entre|adentro|dentro|pasa|pase|vale|ok|okey|adelante"), ("F", "👎❌🚫", r"no+|nop|nope|fuera|largo|vete"), ("T", "🔨🛠", r"curr[aeo]|currar|trabaj[aeo]|trabajar|cocina|cocinar"))


def orden_de(texto):
    """lo que manda el jefe: 'sí', 'NOOO', 'que curre', 'yo digo que no', 👍... La primera palabra que valga; None si no es una orden"""
    p = plano(texto).split(); p = [re.sub(r"\W+", "", w) for w in p if not w.startswith("@")]
    if len(p) <= 7:
        for w in p:
            for v, _, r in ORDENES:
                if re.fullmatch(r, w): return v
    return next((v for v, e, _ in ORDENES if any(c in texto for c in e)), None)


def vale(monedas): return monedas + 1 if monedas % 100 == 99 else monedas      # muchos regalos cuestan 99, 199 o 299: cuentan como 100, 200 y 300


class Juego:
    def __init__(self, cfg, archivo=None, semilla=None):
        self.cfg = cfg; self.rg = random.Random(semilla); self.archivo = archivo
        self.F = json.loads((AQUI / "frases.json").read_text("utf-8-sig"))
        for c in self.F["categorias"]: c["re"] = re.compile(c["si"])
        self.filtro = [re.compile(l.strip()) for l in (AQUI / "filtro.txt").read_text("utf-8-sig").splitlines() if l.strip() and l[0] != "#"]
        self.actual = ""                                         # a quién está atendiendo el portero
        self.cola, self.vecinos, self.ultimo, self.saldo, self.usadas = [], [], {}, {}, []
        self.n = 0; self.orden = self.pide = None; self.turnos = 0; self.likes = 0
        self.r = {"dia": 1, "gente": 6, "comida": 55, "defensa": 45, "record": 1, "vetados": [], "jefes": [], "sala": ""}      # jefes: mandan unos turnos, dentro del mismo directo (sala)
        if archivo and archivo.exists():
            try: self.r.update(json.loads(archivo.read_text("utf-8")))
            except ValueError: pass
        self.rellenar()

    # ---------- entrada del chat ----------
    def sucio(self, t):
        p = plano(t); pega = re.sub(r"[\s._\-*]+", "", p); leet = p.translate(str.maketrans("013457@$", "oieastas"))
        if len(re.sub(r"\D", "", t)) >= 7: return True
        sueltas = re.sub(r"\b(\w)[\s._\-*]+(?=\w\b)", r"\1", p)          # "p u t a"
        return any(f.search(x) for f in self.filtro for x in (p, leet, sueltas)) or len(p.split()) == 1 and any(f.search(pega) for f in self.filtro)

    def nombre(self, user):
        return "superviviente" if not user or self.sucio(user) or self.sucio(re.sub(r"[\W_\d]+", " ", user)) else user[:22]

    def hablado(self, user):
        """el @ como lo diría una persona: lucia_89 -> lucia"""
        p = [w for w in re.split(r"[\W_\d]+", EMOJI.sub("", user)) if len(w) > 2 and re.search(r"[aeiouyáéíóú]", w.lower())]
        p = p[:2]
        if len(p) > 1 and p[1].lower() in ("del", "las", "los", "the", "por", "con", "que"): p.pop()      # marta_del_quinto -> marta
        return " ".join(p)[:18] or "alguien"

    def frase_aviso(self, tipo, user="", n=0):
        u = self.hablado(user) if user else "alguien"; f = self.elige("a", self.F["avisos"][tipo]).replace("{u}", u).replace("{n}", str(n) if tipo == "avanzan" else "un puesto" if n == 1 else f"{n} puestos")
        return re.sub(r"^(\W*)(\w)", lambda m: m[1] + m[2].upper(), f)

    def nuevo_id(self): self.n += 1; return f"p{self.n}"

    def comentario(self, uid, user, foto, texto):
        """devuelve 'cola', 'orden' o el motivo por el que se ignora"""
        if uid in self.r["vetados"]: return "vetado"
        p = plano(texto).strip()
        jefe = next((q for q in self.r["jefes"] if q["uid"] == uid or q.get("arroba") == user.lower()), None); m = ENTRAR.match(p)
        if jefe:
            jefe["callado"] = 0; o = None if m else orden_de(texto)
            if o and self.pide not in (None, jefe["uid"]): return "manda otro jefe"
            if o: self.orden = o; return "orden"
        if not m: return "otro"
        if self.sucio(texto): return "filtrado"
        if uid == self.actual or any(x.uid == uid for x in self.cola): return "ya en cola"
        if time.time() - self.ultimo.get(uid, 0) < self.cfg["espera_repetir_seg"] and not self.saldo.get(uid): return "espera"
        if len(self.cola) >= self.cfg["max_cola"]: return "llena"
        t = limpiar(texto, self.cfg["max_letras"]); m2 = ENTRAR.match(plano(t)); motivo = t[m2.end():] if m2 else ""
        x = Persona(self.nuevo_id(), uid, self.nombre(user), foto if self.cfg["mostrar_fotos"] else "", t, motivo.strip(), bool(m2 and re.search(r"\bpara\W*$", m2[0])), zlib.crc32(uid.encode()) % SPRITES)
        self.cola.append(x); s = self.saldo.pop(uid, 0)
        if s: self.adelantar(x, s); return "pase"
        return "cola"

    def manda(self, x):
        """el jefe que decide sobre x (None si no hay). Van por orden de llegada; si uno deja pasar dos turnos sin contestar no se le espera, ni gasta turnos, hasta que vuelva a escribir"""
        return next((q for q in self.r["jefes"] if q["uid"] != x.uid and q["callado"] < 2), None)

    def gasta_turno(self, q):
        """el jefe ya ha decidido una vez. Devuelve True si se le acaba el mandato"""
        q["turnos"] = q.get("turnos", self.cfg["regalos"]["turnos_de_jefe"]) - 1
        if q["turnos"] <= 0: self.r["jefes"].remove(q)
        self.guardar(); return q["turnos"] <= 0

    def nueva_sala(self, sala):
        """al empezar otro directo se acaban los mandatos; si solo se ha cortado la conexión, siguen"""
        if str(sala) != self.r["sala"]: self.r.update(sala=str(sala), jefes=[]); self.guardar()

    def adelantar(self, x, monedas):
        C = self.cola; i = C.index(x); R = self.cfg["regalos"]; x.top |= monedas >= R["top10"]
        delante = sum(q.vip for q in C[:i])                       # quien pagó por ser el primero conserva su sitio
        j = 0 if monedas >= R["primero"] else i - monedas * R["puestos_por_moneda"]
        if monedas >= R["top10"]: j = min(j, 9)
        C.insert(min(i, max(j, delante)), C.pop(i)); x.vip |= monedas >= R["primero"]
        while True:                                               # quien pagó el top 10 no se cae de él mientras quede sitio
            p = next((k for k in range(10, len(C)) if C[k].top), 0); L = [k for k in range(min(9, len(C) - 1), 0, -1) if not C[k].top]
            if not p or not L: break
            C.insert(p, C.pop(next((k for k in L if C[k] is not x), L[0])))
        return i - C.index(x)

    def regalo(self, uid, user, foto, regalo, monedas, unidad=None):
        """aplica el regalo y devuelve el aviso para pantalla. Nunca cambia la decisión del portero."""
        R = self.cfg["regalos"]; n = self.nombre(user); a = {"user": n, "foto": foto if self.cfg["mostrar_fotos"] else "", "regalo": regalo, "monedas": monedas}
        if uid in self.r["vetados"] or monedas < 1: return None
        x = next((q for q in self.cola if q.uid == uid), None)
        real, monedas = monedas, vale(monedas); jefe = next((q for q in self.r["jefes"] if q["uid"] == uid), None)
        if vale(monedas if unidad is None else unidad) >= R["horda"]:      # un solo regalo de 1000 o más (Galaxia); una racha de regalos pequeños no borra los días
            return {**a, "tipo": "galaxia", "titulo": "¡GALAXIA!", "sub": "¡Viene la horda gigante! El refugio vuelve al día 1"}
        if monedas >= R["jefe"]:
            t = R["turnos_de_jefe"] * (monedas // R["jefe"])
            if jefe: jefe["turnos"] = jefe.get("turnos", 0) + t; jefe["callado"] = 0
            else: self.r["jefes"].append({"uid": uid, "arroba": user.lower(), "user": n, "callado": 0, "turnos": t})
            self.guardar(); return {**a, "tipo": "jefe", "titulo": f"¡{t} TURNOS MÁS!" if jefe else "¡NUEVO JEFE!", "sub": f"Decides {t} turnos: escribe SÍ, NO o CURRA"}
        if monedas >= R["suministros"]:                          # comida y defensa para todos, y quien la manda pasa el primero
            self.sumar(25, 25)
            if x: self.adelantar(x, R["primero"])
            else: self.saldo[uid] = R["primero"]
            return {**a, "tipo": "caja", "titulo": "¡CAJA DE SUMINISTROS!", "sub": "¡Y pasa el primero!" if x else "Escribe «quiero entrar porque…» y pasas el primero"}
        if monedas >= R["primero"]:                              # el VIP: pasa el primero, y si aún no está en la cola entra el primero
            if x: self.adelantar(x, monedas)
            else: self.saldo[uid] = self.saldo.get(uid, 0) + monedas
            return {**a, "tipo": "vip", "titulo": "¡VIP!", "sub": ("¡Pasa el primero!" if x is self.cola[0] else f"¡Pasa al puesto {self.cola.index(x) + 1}!") if x else "Escribe «quiero entrar porque…» y pasas el primero"}
        if x:
            p = self.adelantar(x, monedas); k = self.cola.index(x) + 1
            return {**a, "tipo": "avanza" if p > 0 else "siguiente", "n": max(p, 0), "puesto": k, "top": k <= 10 < k + p, "titulo": f"¡AVANZA {p} PUESTO{'S' * (p != 1)}!" if p > 0 else "¡GRACIAS!", "sub": f"Regala {real} moneda{'s' * (real != 1)}" if p > 0 else "Ya te toca" if k == 1 else f"Eres el número {k} de la cola"}
        self.saldo[uid] = self.saldo.get(uid, 0) + monedas
        return {**a, "tipo": "pase", "titulo": "¡TIENE PASE!", "sub": "Escribe «quiero entrar porque…» y " + ("pasas delante" if (s := self.saldo[uid]) >= R["primero"] else "entras en el top 10" if s >= R["top10"] else f"avanzas {s * R['puestos_por_moneda']}")}

    def like(self, n):
        self.likes += n; m = self.cfg["likes_por_caja"]
        if self.likes >= m: self.likes %= m; self.sumar(15, 15); return {"tipo": "likes", "titulo": "¡CAJA DE LOS LIKES!", "sub": "Comida y defensa gracias al chat", "user": "", "foto": ""}

    def sumar(self, comida=0, defensa=0):
        for k, v in (("comida", comida), ("defensa", defensa)): self.r[k] = max(0, min(100, self.r[k] + v))

    # ---------- turnos ----------
    def rellenar(self):
        """gente anónima (sin @) para que la cola nunca se vea vacía"""
        while len(self.vecinos) < 9:
            t = self.elige("vecinos", self.F["vecinos"]); m = ENTRAR.match(plano(t)); self.r["vecino"] = self.r.get("vecino", 100) + 1
            self.vecinos.append(Persona(self.nuevo_id(), "", f"Superviviente nº {self.r['vecino']}", "", t, t[m.end():], False, self.rg.randrange(SPRITES), vecino=True))

    def visibles(self): return [x.ver() if not x.vecino else {**x.ver(), "user": ""} for x in (self.cola + self.vecinos)[:9]]

    def proximo(self): return self.cola[0] if self.cola else self.vecinos[0]

    def siguiente(self):
        if self.cola: x = self.cola.pop(0); self.ultimo[x.uid] = time.time()
        else: x = self.vecinos.pop(0); self.rellenar()
        self.actual = x.uid; self.turnos += 1; return x

    def atendido(self, x, v=None):
        """el portero ya ha contestado. Al rechazado o mordido (o a quien se le cortó el turno) no se le hace esperar: puede volver a la cola al instante"""
        self.actual = ""
        if v not in ("E", "T"): self.ultimo.pop(x.uid, None)

    def elige(self, clave, ops):
        """evita repetir frases recientes"""
        L = [o for o in ops if o not in self.usadas] or ops; f = self.rg.choice(L); self.usadas.append(f)
        if len(self.usadas) > 60: self.usadas.pop(0)
        return f

    def decidir(self, x, orden=None):
        rg, F = self.rg, self.F; m = plano(x.motivo); cat = None
        if m:
            cat = next((q for q in F["categorias"] if q["re"].search(m)), None)      # las más concretas van primero en frases.json
        of, ef = (cat or {}).get("oficio"), (cat or {}).get("efecto")
        if not of: of, ef = rg.choice(F["generico"]["oficios"])
        if orden: v, L = orden, F["jefe"][orden]
        elif not (cat and cat["id"] == "mordisco") and rg.random() < self.cfg["probabilidad_mordido"]: v, L = "M", F["mordido"]
        elif not m: v = rg.choice("ETFF"); L = F["sin_motivo"][v]
        else:
            pesos = [40, 25, 35] if not (cat and cat.get("oficio")) else [15, 65, 20]
            if self.r["comida"] < 12 and not (cat and cat.get("efecto")): pesos = [10, 15, 75]
            v = rg.choices("ETF", pesos)[0]; L = (cat or {}).get(v) or []
            if v == "F" and self.r["comida"] < 12 and rg.random() < .6: L = F["sin_comida"]
            if len(L) < 2 or rg.random() < .15: L = L + F["generico"][v]
        q = eco(x.motivo, x.para); L2 = [l for l in L if q or not l.startswith("{q}")] or [l.replace("{q} ", "") for l in L]
        f = self.elige("f", L2)
        if "|" in f: f, of, ef = f.split("|")              # frase con puesto propio
        f = f.replace("{q}", q).replace("{o}", of).strip(); f = f[:1].upper() + f[1:]
        # efecto en el refugio
        if v in "ET": self.r["gente"] += 1
        if v == "T": self.sumar(**{"comida": {"comida": 9}, "defensa": {"defensa": 8}, "ambos": {"comida": 5, "defensa": 4}}[ef])
        self.orden = None
        return {"v": v, "frase": f, "oficio": of if v == "T" else ""}

    def toca_noche(self): return self.turnos >= self.cfg["turnos_por_noche"]

    def noche(self):
        r, F = self.r, self.F; self.turnos = 0; fuerza = 20 + r["dia"] * 5 + self.rg.randint(-12, 12); bien = r["defensa"] >= fuerza
        def0 = r["defensa"]; perd = 0 if bien else min(r["gente"], 3 + (fuerza - r["defensa"]) // 4 + r["gente"] // 5); r["gente"] -= perd
        if r["comida"] < 1: h = max(1, r["gente"] // 4); r["gente"] = max(0, r["gente"] - h); perd += h      # sin comida, la gente se va
        self.sumar(-min(22, 8 + r["gente"] // 5), -18 if bien else -6); r["dia"] += 1; caido = r["gente"] <= 0 or fuerza - def0 > 42
        nuevo = not caido and r["dia"] > max(3, r["record"]); r["record"] = max(r["record"], 0 if caido else r["dia"])
        out = {"fuerza": fuerza, "bien": bien, "perdidos": perd, "caido": caido, "record": nuevo, "aviso": self.elige("n", F["noche"]), "final": self.elige("n", F["caido"] if caido else F["noche_bien" if bien else "noche_mal"])}
        if caido: r.update(dia=1, gente=6, comida=55, defensa=45)
        out["dia"] = r["dia"]; self.guardar(); return out

    def arrasa(self, user):
        """horda gigante de una Galaxia: el refugio cae siempre y se vuelve al día 1. La cola, los pases, los jefes y el récord se quedan"""
        r = self.r; perd = r["gente"]; self.turnos = 0; r.update(dia=1, gente=6, comida=55, defensa=45); self.guardar()
        return {"total": True, "quien": user, "bien": False, "perdidos": perd, "caido": True, "record": False, "dia": 1, "aviso": self.frase_aviso("gigante", user), "final": self.frase_aviso("arrasa", user)}

    def estado(self):
        r = self.r
        return {"t": "estado", "dia": r["dia"], "record": r["record"], "gente": r["gente"], "comida": r["comida"], "defensa": r["defensa"], "cola": self.visibles(), "total": len(self.cola),
                "jefes": [[q["user"], q.get("turnos", self.cfg["regalos"]["turnos_de_jefe"])] for q in self.r["jefes"]], "likes": self.likes, "meta": self.cfg["likes_por_caja"], "noche": max(0, self.cfg["turnos_por_noche"] - self.turnos)}

    def guardar(self):
        if self.archivo: t = self.archivo.with_suffix(".tmp"); t.write_text(json.dumps(self.r, ensure_ascii=False), "utf-8"); t.replace(self.archivo)
