"""Reglas del refugio: cola, filtro, decisiones del portero, regalos y noches. Sin red ni voz (fácil de probar)."""
import json, random, re, time, unicodedata, zlib
from dataclasses import dataclass, field
from pathlib import Path

AQUI = Path(__file__).parent
SPRITES = 12
GUARDA = ("uid", "user", "foto", "texto", "motivo", "para", "sprite", "vip", "sube")


def plano(t):
    """minúsculas sin acentos (conserva la ñ)"""
    t = unicodedata.normalize("NFKC", t).lower().replace("ñ", "\0")      # NFKC: las letras decoradas (𝐪𝐮𝐢𝐞𝐫𝐨) pasan a normales
    t = "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))
    return t.replace("\0", "ñ")


def llano(t):
    """como plano, pero letra a letra: las posiciones coinciden con las del texto original"""
    o = []
    for c in t:
        d = "ñ" if c in "ñÑ" else "".join(x for x in unicodedata.normalize("NFKD", c.lower()) if not unicodedata.combining(x)); o.append(d if len(d) == 1 else c)
    return "".join(o)


Q = r"(?:qu+i+e+r+o+|quiro|quieo|quieri|qyiero|wuiero|k+i+e+r+o+|q+i+e+r+o+|qu+e+r+o+|k+e+r+o+)"      # quiero, QUIEROOO, kiero, qiero, quero, kero
QUIERO = re.compile(r"[qk]u*i+e+r+o+|\b" + Q + r"\b")                       # basta con que aparezca en cualquier parte del comentario
ENTRADA = (rf"(?:(?:yo )?(?:{Q}|quisiera|necesito)\W*(?:e+n+t+r+a+r+|pa+sa+r+)|(?:dejame|dejadme|me dejas) (?:entrar|pasar))\b\W*"
    r"(?:(?:al? refugio|ahi|aqui|dentro|ya|tio|portero|señor|por favor)\W+(?=(?:por ?que|porq|xq|pq|ya que)\b))*"
    r"(?:(?:por ?que|porq|porke|xq|xk|pq|pk|x q|ya que|para|pa|pues|por(?! favor))\b\W*)?")
PIDE = re.compile(ENTRADA); ENTRAR = re.compile(r"^\W*(?:hola\W+)?" + ENTRADA)


def motivo_de(t):
    """-> (motivo, si es «para…»). «quiero entrar porque llueve» -> llueve; «tengo hambre quiero entrar» -> tengo hambre; «quiero croquetas» -> entero"""
    p = llano(t); m = PIDE.search(p)
    if not m or re.search(r"\b(?:no|ni|nunca)\W*$", p[:m.start()]): return t, False
    d = m.end() + re.match(r"(?:\W*(?:ya|yaa|ahora|ahora mismo|aqui|ahi|al? refugio|dentro|tio|bro|portero|señor|jaja\w*|y|que|pues)\b(?! (?:se|me|te|no) )\W*)*", p[m.end():]).end()      # relleno: «quiero entrar ya»
    if re.search(r"\w", p[d:]): return motivo_de(t[d:].strip()) if ENTRAR.match(p[d:]) else (t[d:].strip(), bool(re.search(r"\bpara?\W*$", m[0])))
    a = p[:m.start()]; i = re.match(r"(?:\W*(?:hola|holi|buenas|hey|oye|ey|portero|señor)\b\W*)*", a).end(); f = re.search(r"(?:\W*\b(?:y|porque|pues|asi que|por eso|entonces|pero)\b)*\W*$", a).start()
    return t[i:f].strip() if f > i else "", False


ABREV = {"xq": "porque", "pq": "porque", "xk": "porque", "pk": "porque", "porq": "porque", "porke": "porque", "q": "que", "k": "que",
         "tb": "también", "tmb": "también", "d": "de", "kiero": "quiero", "qiero": "quiero", "kero": "quiero", "toy": "estoy", "tngo": "tengo", "x": "por", "xfa": "por favor", "porfa": "por favor", "pa": "para", "muxo": "mucho", "mxo": "mucho"}
# el portero repite la frase cambiando de persona: "tengo hambre" -> "¿Que tienes hambre?"
GIRO = {"tengo": "tienes", "soy": "eres", "estoy": "estás", "puedo": "puedes", "quiero": "quieres", "hago": "haces", "voy": "vas", "vengo": "vienes",
        "traigo": "traes", "llevo": "llevas", "he": "has", "mi": "tu", "mis": "tus", "me": "te", "yo": "tú", "mio": "tuyo", "mia": "tuya", "conmigo": "contigo",
        "necesito": "necesitas", "busco": "buscas", "vivo": "vives", "cocino": "cocinas", "conozco": "conoces", "odio": "odias", "amo": "amas", "perdi": "perdiste",
        "fui": "fuiste", "juego": "juegas", "corro": "corres", "canto": "cantas", "arreglo": "arreglas", "cultivo": "cultivas", "huyo": "huyes", "debo": "debes",
        "te": "me", "tu": "mi", "tus": "mis", "ti": "mí", "eres": "soy", "tienes": "tengo", "contigo": "conmigo", "estas": "estoy", "nos": "os", "nuestro": "vuestro", "nuestra": "vuestra",
        "somos": "sois", "tenemos": "tenéis", "estamos": "estáis", "podemos": "podéis", "hemos": "habéis", "vamos": "vais", "queremos": "queréis"}
RARAS = re.compile("[\U0001D400-\U0001D7FF\uFF01-\uFF5E\u24B6-\u24E9\U0001F130-\U0001F149]+")      # letras decoradas
CRISIS = re.compile(r"\bsuicid|\b(?:matarme|cortarme|ahorcarme|quitarme la vida)\b|(?<!no )quiero morir(?:me)?\b(?! de)")      # con esto no se bromea: no pasa por el portero
SANO = re.compile(r"\b(?:quieren?|van? a|viene a|vienen a|intentan?|pueden?|podrian?|sin|antes de|para|iban?a?) (?:matarme|cortarme)\b|\b(?:morirme|matarme) de \w+")      # «los zombis quieren matarme», «morirme de hambre»
CONTROL = re.compile("[\x00-\x1f\x7f-\x9f\u200b\u200c\u200e\u200f\u202a-\u202e\u2060-\u206f\ufeff]")      # caracteres invisibles: rompen la voz o le dan la vuelta al texto
EMOJI = re.compile("[\U0001F000-\U0001FFFF\u2190-\u2BFF\uFE0F\u200D\u20E3]")


def limpiar(t, maximo):
    """texto para mostrar y para leer"""
    t = CONTROL.sub(" ", t); t = EMOJI.sub("", RARAS.sub(lambda m: unicodedata.normalize("NFKC", m[0]), unicodedata.normalize("NFC", t))).replace("\n", " ")
    t = re.sub(r"^\W*(?:@[\w.]+\s*)+", "", re.sub(r"(\D)\1{2,}", r"\1\1", t)) or t
    if sum(c.isupper() for c in t) > 6: t = t.lower()
    t = " ".join(ABREV.get(p.lower(), p) for p in t.split())
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > maximo: t = t[:maximo].rsplit(" ", 1)[0] + "…"
    return t[:1].upper() + t[1:]


def eco(motivo, para):
    """el motivo dicho por el portero («tengo hambre» -> «¿Que tienes hambre?»), o '' si no es seguro que quede natural"""
    m = re.sub(r"[.!?¡¿…,;:\s]+$", "", motivo.strip()); p = m.split(); s = []
    if para or not p or len(p) > 7 or len(m) > 42 or re.search(r"[.!?;,]", m) or plano(p[0]) not in GIRO or plano(p[0]) in ("me", "mi", "mis", "yo", "conmigo"): return ""
    for i, w in enumerate(p):
        k = plano(w)
        if k in ("se", "sé") or i and k not in GIRO and plano(p[i - 1]) in ("y", "que", "no", "pero", "porque", "si", "cuando", "me") and re.search(r"[oéí]$|[aei]do$", w): return ""      # un verbo que no sé conjugar
        s.append(GIRO.get(k, w))
    if plano(p[0]) == "quiero" and (re.search(r"\bque\b", plano(m)) or re.search(r"[aei]r(?:te|me|se|nos|os|te\w+|me\w+)\b", plano(m))): return ""      # «quiero que me abras», «quiero verte»
    f = " ".join(s); return f"¿Que {f[:1].lower() + f[1:]}?"


@dataclass
class Persona:
    id: str; uid: str; user: str; foto: str; texto: str; motivo: str; para: bool; sprite: int
    vip: bool = False; vecino: bool = False; audio: object = None; intentos: int = 0
    sube: int = 0                                                # puestos que ha adelantado con regalos

    def ver(self): return {"id": self.id, "user": self.user, "sprite": self.sprite, "vip": self.vip, "sube": self.sube}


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
        for c in self.F["categorias"]: c["re"] = re.compile(c["si"]); c["nom"] = re.compile(rf"\b(?:{c['n']})\b", re.I) if c.get("n") else None
        self.filtro = [re.compile(l.strip()) for l in (AQUI / "filtro.txt").read_text("utf-8-sig").splitlines() if l.strip() and l[0] != "#"]
        self.actual = ""                                         # a quién está atendiendo el portero
        self.cola, self.vecinos, self.saldo, self.usadas, self.visitas, self.dicho = [], [], {}, {}, {}, {}      # visitas y dicho: cuántas veces ha venido cada uno y con qué excusas
        self.pagados = set()                                     # quién ha regalado algo y todavía no ha usado su entrada segura
        self.n = 0; self.orden = self.pide = None; self.turnos = 0; self.likes = 0
        self.r = {"dia": 1, "gente": 6, "comida": 55, "defensa": 45, "record": 1, "vetados": [], "jefes": [], "sala": "", "victorias": 0}      # jefes: mandan unos turnos, dentro del mismo directo (sala)
        if archivo and archivo.exists():
            try: self.r.update(json.loads(archivo.read_text("utf-8")))
            except (ValueError, OSError): pass
        self.recupera(self.r.pop("espera", None))
        self.rellenar()

    # ---------- entrada del chat ----------
    def sucio(self, t):
        p = SANO.sub(" ", plano(t)); pega = re.sub(r"[\s._\-*]+", "", p); leet = p.translate(str.maketrans("013457@$", "oieastas"))
        if len(re.sub(r"\D", "", re.sub(r"\b\d{1,3}(?:[.,]?000)+\b|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b", "", t))) >= 7: return True
        sueltas = re.sub(r"\b(\w)[\s._\-*]+(?=\w\b)", r"\1", p)          # "p u t a"
        return any(f.search(x) for f in self.filtro for x in (p, leet, sueltas)) or len(p.split()) == 1 and any(f.search(pega) for f in self.filtro)

    def nombre(self, user):
        user = CONTROL.sub("", user or "").strip(); return "superviviente" if not user or self.sucio(user) or self.sucio(re.sub(r"[\W_\d]+", " ", user)) else user[:22]

    def hablado(self, user):
        """el @ como lo diría una persona: lucia_89 -> lucia"""
        p = [w for w in re.split(r"[\W_\d]+", EMOJI.sub("", user)) if len(w) > 2 and re.search(r"[aeiouyáéíóú]", w.lower())]
        p = p[:2]
        if len(p) > 1 and p[1].lower() in ("del", "las", "los", "the", "por", "con", "que"): p.pop()      # marta_del_quinto -> marta
        return " ".join(p)[:18] or "alguien"

    def frase_aviso(self, tipo, user="", n=0):
        L = [self.hablado(q) for q in user] if isinstance(user, list) else [self.hablado(user) if user else "alguien"]; u = ", ".join(L[:-1]) + " y " * (len(L) > 1) + L[-1]
        f = self.elige("a." + tipo, self.F["avisos"][tipo]).replace("{u}", u).replace("{n}", str(n) if tipo == "avanzan" else "un puesto" if n == 1 else f"{n} puestos")
        return re.sub(r"^(\W*)(\w)", lambda m: m[1] + m[2].upper(), f)

    def nuevo_id(self): self.n += 1; return f"p{self.n}"

    def comentario(self, uid, user, foto, texto):
        """devuelve 'cola', 'orden' o el motivo por el que se ignora"""
        if uid in self.r["vetados"]: return "vetado"
        p = plano(texto).strip()
        jefe = next((q for q in self.r["jefes"] if q["uid"] == uid or q.get("arroba") == user.lower()), None); m = PIDE.search(p) or QUIERO.search(p)
        if jefe:
            jefe["callado"] = 0; o = None if ENTRAR.match(p) else orden_de(texto)
            if o and self.pide not in (None, jefe["uid"]): return "manda otro jefe"
            if o: self.orden = o; return "orden"
        if not m: return "otro"
        if CRISIS.search(SANO.sub(" ", p)): return "filtrado"
        if uid == self.actual or any(x.uid == uid for x in self.cola): return "ya en cola"
        if len(self.cola) >= self.cfg["max_cola"]: return "llena"
        t = limpiar(texto, self.cfg["max_letras"]); motivo, para = motivo_de(t)
        if self.sucio(texto) or self.sucio(t): t, motivo, para = "Quiero… ¡piii!", "piii", False      # palabrotas, enlaces y teléfonos: entra en la cola, pero ni se muestra ni se lee
        x = Persona(self.nuevo_id(), uid, self.nombre(user), foto if self.cfg["mostrar_fotos"] else "", t, motivo, para, zlib.crc32(uid.encode()) % SPRITES)
        self.visitas[uid] = self.visitas.get(uid, 0) + 1; self.cola.append(x); s = self.saldo.pop(uid, 0)
        if s: self.pagados.add(uid); self.adelantar(x, s); return "pase"
        return "cola"

    def manda(self):
        """el jefe que está en la garita (None si no hay). Van por orden de llegada; si uno deja pasar dos turnos sin contestar no se le espera, ni gasta turnos, hasta que vuelva a escribir. Nadie decide sobre sí mismo"""
        return next((q for q in self.r["jefes"] if q["uid"] != self.actual and q["callado"] < 2), None)

    def gasta_turno(self, q):
        """el jefe ya ha decidido una vez. Devuelve True si se le acaba el mandato"""
        q["turnos"] = q.get("turnos", self.cfg["regalos"]["turnos_de_jefe"]) - 1
        if q["turnos"] <= 0: self.r["jefes"].remove(q)
        self.guardar(); return q["turnos"] <= 0

    def nueva_sala(self, sala):
        """al empezar otro directo se acaban los mandatos; si solo se ha cortado la conexión, siguen"""
        if str(sala) != self.r["sala"]: self.cola = [x for x in self.cola if x.id not in self.recuperados]; self.recuperados = set(); self.r.update(sala=str(sala), jefes=[]); self.guardar()

    def puestos(self, monedas):
        """1 moneda = 1 puesto; cada 10 (una Rosa grande) = 20 puestos"""
        R = self.cfg["regalos"]; return monedas // R["grande"] * R["puestos_grande"] + monedas % R["grande"]

    def adelantar(self, x, monedas):
        C = self.cola; i = C.index(x); vip = monedas >= self.cfg["regalos"]["primero"]
        tope = self.cfg["regalos"].get("tope", 4) - 1      # los regalos de menos de 100 no pasan del puesto 4: los tres primeros son para el VIP o para quien llega esperando
        j = max(0 if vip else max(tope, i - self.puestos(monedas)), sum(q.vip for q in C[:i]))      # quien pagó por ser el primero conserva su sitio
        C.insert(min(i, j), C.pop(i)); x.vip |= vip; n = i - C.index(x); x.sube += n; return n

    def paga(self, uid):
        """cualquier regalo asegura la entrada en su próximo turno (o en este, si el portero aún no ha contestado): ni fuera ni mordido"""
        if uid and uid not in self.r["vetados"]: self.pagados.add(uid)

    def ha_pagado(self, x): return x.vip or x.uid in self.pagados

    def regalo(self, uid, user, foto, regalo, monedas, unidad=None):
        """aplica el regalo y devuelve el aviso para pantalla. Nunca cambia la decisión del portero."""
        R = self.cfg["regalos"]; n = self.nombre(user); a = {"user": n, "foto": foto if self.cfg["mostrar_fotos"] else "", "regalo": regalo, "monedas": monedas}
        if uid in self.r["vetados"] or monedas < 1: return None
        self.paga(uid)
        x = next((q for q in self.cola if q.uid == uid), None)
        real, monedas = monedas, vale(monedas); jefe = next((q for q in self.r["jefes"] if q["uid"] == uid), None)
        if vale(monedas if unidad is None else unidad) >= R["horda"]:      # un solo regalo de 1000 o más (Galaxia); una racha de regalos pequeños no llama al ejército
            return {**a, "tipo": "galaxia", "titulo": "¡GALAXIA!", "sub": "¡Llega el ejército a salvar el refugio!"}
        if vale(monedas if unidad is None else unidad) >= R["zombis"]:     # un solo regalo de 300 o más (Corgi): la horda que arrasa la cola; varios regalos sumados son mandato de jefe
            return {**a, "tipo": "zombis", "titulo": "¡HORDA GIGANTE!", "sub": "¡Va directa a por la cola!"}
        if monedas >= R["jefe"]:
            t = R["turnos_de_jefe"] * (monedas // R["jefe"])
            if jefe: jefe["turnos"] = jefe.get("turnos", 0) + t; jefe["callado"] = 0
            else: self.r["jefes"].append({"uid": uid, "arroba": user.lower(), "user": n, "callado": 0, "turnos": t, "foto": a["foto"], "sprite": zlib.crc32(uid.encode()) % SPRITES})
            self.guardar(); return {**a, "tipo": "jefe", "titulo": f"¡{t} TURNOS MÁS!" if jefe else "¡NUEVO JEFE!", "sub": f"Decides {t} turnos: escribe SÍ, NO o CURRA"}
        if monedas >= R["primero"]:                              # el VIP: pasa el primero, y si aún no está en la cola entra el primero
            if x: self.adelantar(x, monedas)
            else: self.saldo[uid] = self.saldo.get(uid, 0) + monedas
            return {**a, "tipo": "vip", "titulo": "¡VIP!", "sub": ("¡Pasa el primero!" if x is self.cola[0] else f"¡Pasa al puesto {self.cola.index(x) + 1}!") if x else "Escribe «quiero entrar porque…» y pasas el primero"}
        if x:
            p = self.adelantar(x, monedas); k = self.cola.index(x) + 1
            return {**a, "tipo": "avanza" if p > 0 else "siguiente", "n": max(p, 0), "puesto": k, "titulo": f"¡AVANZA {p} PUESTO{'S' * (p != 1)}!" if p > 0 else "¡GRACIAS!", "sub": f"Regala {real} moneda{'s' * (real != 1)}" if p > 0 else "Ya te toca" if k == 1 else f"Con {R['primero']} vas el primero"}
        self.saldo[uid] = self.saldo.get(uid, 0) + monedas
        return {**a, "tipo": "pase", "titulo": "¡TIENE PASE!", "sub": "Escribe «quiero entrar porque…» y " + ("pasas delante" if (s := self.saldo[uid]) >= R["primero"] else f"avanzas hasta {self.puestos(s)}")}

    def like(self, n):
        self.likes += n; m = self.cfg["likes_por_caja"]
        if self.likes >= m: self.likes %= m; self.sumar(15, 15); return {"tipo": "likes", "titulo": "¡CAJA DE LOS LIKES!", "sub": "Comida y defensa gracias al chat", "user": "", "foto": ""}

    def sumar(self, comida=0, defensa=0):
        for k, v in (("comida", comida), ("defensa", defensa)): self.r[k] = max(0, min(100, self.r[k] + v))

    # ---------- turnos ----------
    def rellenar(self):
        """gente anónima (sin @) para que la cola nunca se vea vacía"""
        while len(self.vecinos) < 9:
            t = self.elige("vecinos", self.F["vecinos"]); self.r["vecino"] = self.r.get("vecino", 100) + 1
            self.vecinos.append(Persona(self.nuevo_id(), "", f"Superviviente nº {self.r['vecino']}", "", t, motivo_de(t)[0], False, self.rg.randrange(SPRITES), vecino=True))

    def visibles(self): return [x.ver() if not x.vecino else {**x.ver(), "user": ""} for x in (self.cola + self.vecinos)[:9]]

    def proximo(self): return self.cola[0] if self.cola else self.vecinos[0]

    def siguiente(self):
        if self.cola: x = self.cola.pop(0)
        else: x = self.vecinos.pop(0); self.rellenar()
        self.actual = x.uid; self.turnos += 1; return x

    def atendido(self, contestado=True):
        """el portero ya ha contestado: esa persona, entre o no, puede volver a escribir al instante. Si no llegó a contestarle, conserva su entrada segura"""
        if contestado: self.pagados.discard(self.actual)
        self.actual = ""

    def elige(self, clave, ops):
        """al azar, sin repetir hasta haber gastado tres cuartas partes de la lista"""
        u = self.usadas.setdefault(clave, []); f = self.rg.choice([o for o in ops if o not in u] or ops); u.append(f); del u[:-max(1, len(ops) * 3 // 4)]
        return f

    def decidir(self, x, orden=None, calla=False, avisa=False):
        """veredicto y frase. orden: lo que ha escrito el jefe; calla: había jefe, pero no ha contestado; avisa: decir que entra por su regalo. Quien ha pagado entra siempre (E o T)"""
        pago = self.ha_pagado(x); orden = None if pago and orden == "F" else orden
        rg, F, r = self.rg, self.F, self.r; m = plano(x.motivo); cat = next((q for q in F["categorias"] if q["re"].search(m)), None) if m else None      # las más concretas van primero en frases.json
        c = cat or {}; of, ef = c.get("oficio"), c.get("efecto"); g = F["generico"]; dicho = self.dicho.setdefault(x.uid, set()) if x.uid else set()
        if not of: of, ef = self.elige("oficios", g["oficios"])
        if orden: v, k, L = orden, "jefe." + orden, F["jefe"][orden]
        elif not pago and c.get("id") != "mordisco" and rg.random() < self.cfg["probabilidad_mordido"]: v, k, L = "M", "mordido", F["mordido"]
        elif not m: v = rg.choice("ET" if pago else "ETFF"); k, L = "sin." + v, F["sin_motivo"][v]
        else:
            pesos = [15, 65, 20] if c.get("oficio") else [40, 25, 35]
            if r["comida"] < 12 and not c.get("efecto"): pesos = [10, 15, 75]
            if c.get("id") == "censura": pesos = [0, 35, 65]
            if pago: pesos[2] = 0
            v = rg.choices("ETF", pesos)[0]; k, L = f"{c.get('id')}.{v}", c.get(v)
            if v == "F" and m in dicho and rg.random() < .6: k, L = "misma", F["misma"]
            elif v == "F" and r["comida"] < 12 and rg.random() < .6: k, L = "sin_comida", F["sin_comida"]
            elif not L or rg.random() < .12: k, L = "generico." + v, g[v]
        dicho.add(m); f = self.elige(k, L)
        if "|" in f: f, of, ef = f.split("|")              # frase con puesto propio
        f = f.replace("{o}", of); f = re.sub(r"\ba el\b", "al", f)
        if v != "M" and not orden:                          # apertura + broma + cierre
            fin = "" if re.search(F["ya_cierra"][v], plano(f)) else " " + self.elige("cierra." + v, F["cierra"][v]); ini = ""; n = self.visitas.get(x.uid, 1); nom = c["nom"].search(x.motivo) if c.get("nom") else None; preg = f.startswith("¿"); q = "" if preg else eco(x.motivo, x.para)
            if avisa or pago and not calla and rg.random() < .4: ini = self.elige("pagado", F["pagado"])
            elif calla: ini = self.elige("calla", F["jefe_calla"])
            elif k == "misma": pass
            elif n > 1 and x.uid and rg.random() < .5: ini = self.elige("vuelve", F["vuelve"])
            elif nom and not preg and rg.random() < .5: ini = f"¿{nom[0][:1].upper() + nom[0][1:]}?"
            elif q and rg.random() < .35: ini = q
            elif rg.random() < .2: ini = self.elige("abre", F["abre"])
            elif x.uid and rg.random() < .2: ini = self.elige("abre_nombre", F["abre_nombre"])
            ini = ini.replace("{u}", self.hablado(x.user)).replace("{n}", str(n))
            if len(ini) + len(f) + len(fin) > 108 and not calla and not avisa: ini = ""
            f = f"{ini} {f}{fin}".strip()
        f = re.sub(r"^(\W*)(\w)", lambda a: a[1] + a[2].upper(), f)
        # efecto en el refugio
        if v in "ET": r["gente"] += 1
        if v == "T": self.sumar(**{"comida": {"comida": 9}, "defensa": {"defensa": 8}, "ambos": {"comida": 5, "defensa": 4}}[ef])
        self.orden = None
        return {"v": v, "frase": f, "oficio": of if v == "T" else "", "pago": pago}

    def toca_noche(self): return self.turnos >= self.cfg["turnos_por_noche"]

    def noche(self):
        r, F = self.r, self.F; self.turnos = 0; fuerza = 20 + r["dia"] * 5 + self.rg.randint(-12, 12); bien = r["defensa"] >= fuerza
        def0 = r["defensa"]; perd = 0 if bien else min(r["gente"], 3 + (fuerza - r["defensa"]) // 4 + r["gente"] // 5); r["gente"] -= perd
        if r["comida"] < 1: h = max(1, r["gente"] // 4); r["gente"] = max(0, r["gente"] - h); perd += h      # sin comida, la gente se va
        self.sumar(-min(22, 8 + r["gente"] // 5), -18 if bien else -6); r["dia"] += 1; caido = r["gente"] <= 0 or fuerza - def0 > 42
        nuevo = not caido and r["dia"] > max(3, r["record"]); r["record"] = max(r["record"], 0 if caido else r["dia"])
        out = {"fuerza": fuerza, "bien": bien, "perdidos": perd, "caido": caido, "record": nuevo, "aviso": self.elige("noche", F["noche"]), "final": self.elige(k := "caido" if caido else "noche_bien" if bien else "noche_mal", F[k])}
        if caido: r.update(dia=1, gente=6, comida=55, defensa=45)
        out["dia"] = r["dia"]; self.guardar(); return out

    def rescate(self, user):
        """una Galaxia trae al ejército: esta partida se gana y empieza otra en el día 1. La cola, los pases, los jefes y el récord se quedan"""
        r = self.r; out = {"quien": user, "dia": r["dia"], "salvados": r["gente"], "aviso": self.frase_aviso("ejercito", user), "final": self.frase_aviso("victoria", user), "otra": self.frase_aviso("otra", user)}
        r["record"] = max(r["record"], r["dia"]); r["victorias"] = out["victorias"] = r.get("victorias", 0) + 1; self.turnos = 0; r.update(dia=1, gente=6, comida=55, defensa=45); self.guardar(); return out

    def arrasa(self, user):
        """un Corgi suelta la horda gigante: no queda nadie en la cola, tampoco quien había pagado por adelantar. Todos pueden volver a escribir al instante; los pases sin usar, los jefes, el día y la despensa siguen"""
        n = len(self.cola); self.cola.clear(); self.vecinos.clear(); self.rellenar(); self.guardar()
        return {"quien": user, "n": n, "aviso": self.frase_aviso("arrasa", user), "final": self.frase_aviso("arrasada", user)}

    def estado(self):
        r = self.r
        return {"t": "estado", "dia": r["dia"], "record": r["record"], "gente": r["gente"], "comida": r["comida"], "defensa": r["defensa"], "cola": self.visibles(), "total": len(self.cola),
                "jefe": {"user": j["user"], "turnos": j.get("turnos", 1), "foto": j.get("foto", ""), "sprite": j.get("sprite", 0), "mas": len(r["jefes"]) - 1} if (j := self.manda()) else None, "victorias": r.get("victorias", 0), "likes": self.likes, "meta": self.cfg["likes_por_caja"], "noche": max(0, self.cfg["turnos_por_noche"] - self.turnos)}

    def guardar(self):
        """estado del refugio y cola, por si hay que reiniciar en pleno directo. Si el disco está ocupado (antivirus) no pasa nada: se guarda en la siguiente"""
        if not self.archivo: return True
        e = {"hora": time.time(), "cola": [[getattr(x, k) for k in GUARDA] for x in self.cola], "saldo": self.saldo, "pagados": list(self.pagados), "likes": self.likes, "turnos": self.turnos}
        try: t = self.archivo.with_suffix(".tmp"); t.write_text(json.dumps({**self.r, "espera": e}, ensure_ascii=False), "utf-8"); t.replace(self.archivo); return True
        except OSError: return False

    def recupera(self, e):
        """quien estaba esperando hace menos de media hora sigue en su sitio, con sus pases"""
        self.recuperados = set()
        if not isinstance(e, dict) or time.time() - e.get("hora", 0) > 1800: return
        try: C = [Persona(id=self.nuevo_id(), **dict(zip(GUARDA, q))) for q in e["cola"]]; s = {str(k): int(v) for k, v in e["saldo"].items()}; pagados = {str(k) for k in e.get("pagados", [])}
        except (KeyError, TypeError, ValueError, AttributeError): return
        self.cola, self.saldo, self.pagados, self.recuperados = C, s, pagados, {x.id for x in C}; self.likes = int(e.get("likes", 0)); self.turnos = int(e.get("turnos", 0))

    # ---------- arreglos a mano desde el panel ----------
    def busca(self, uid, user): return next((x for x in self.cola if x.uid == uid), None) or next((x for x in self.cola if x.user.lower() == user.lower()), None)

    def adopta(self, uid, user):
        """alguien metido a mano por su nombre («m:nombre») escribe o regala de verdad: es la misma persona"""
        k = "m:" + user.lower()
        if k == uid: return
        for x in self.cola: x.uid = uid if x.uid == k else x.uid
        for q in self.r["jefes"]: q["uid"] = uid if q["uid"] == k else q["uid"]
        if self.actual == k: self.actual = uid
        if k in self.pagados: self.pagados.discard(k); self.pagados.add(uid)
        if k in self.saldo: self.saldo[uid] = self.saldo.get(uid, 0) + self.saldo.pop(k)
