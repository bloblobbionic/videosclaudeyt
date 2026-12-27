"""Reglas del refugio: cola, filtro, decisiones del portero, regalos y noches. Sin red ni voz (fácil de probar)."""
import json, random, re, time, unicodedata, zlib
from dataclasses import dataclass, field
from pathlib import Path

AQUI = Path(__file__).parent
SPRITES = 12
GUARDA = ("uid", "user", "foto", "texto", "motivo", "para", "sprite", "vip", "sube", "libre")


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
ENTRADA = (rf"(?:(?:yo )?(?:{Q}|quisiera|necesito)\W*(?:e+n+t+r+a+r+|pa+sa+r+|(?:subir(?:me)?|embarcar(?:me)?)(?=\W+(?:a bordo|al barco|por ?que|porq|xq|pq|ya)\b|\W*$))|(?:dejame|dejadme|me dejas) (?:entrar|pasar|subir))\b\W*"
    r"(?:(?:al? (?:refugio|bunker|barco)|a bordo|ahi|aqui|dentro|ya|tio|portero|sargento|capitan|señor|por favor)\W+(?=(?:por ?que|porq|xq|pq|ya que)\b))*"
    r"(?:(?:por ?que|porq|porke|xq|xk|pq|pk|x q|ya que|para|pa|pues|por(?! favor))\b\W*)?")
PIDE = re.compile(ENTRADA); ENTRAR = re.compile(r"^\W*(?:hola\W+)?" + ENTRADA)


def motivo_de(t):
    """-> (motivo, si es «para…»). «quiero entrar porque llueve» -> llueve; «tengo hambre quiero entrar» -> tengo hambre; «quiero croquetas» -> entero"""
    p = llano(t); m = PIDE.search(p)
    if not m or re.search(r"\b(?:no|ni|nunca)\W*$", p[:m.start()]): return t, False
    d = m.end() + re.match(r"(?:\W*(?:ya|yaa|ahora|ahora mismo|aqui|ahi|al? (?:refugio|bunker|barco)|a bordo|dentro|tio|bro|portero|sargento|capitan|señor|jaja\w*|y|que|pues)\b(?! (?:se|me|te|no) )\W*)*", p[m.end():]).end()      # relleno: «quiero entrar ya»
    if re.search(r"\w", p[d:]): return motivo_de(t[d:].strip()) if ENTRAR.match(p[d:]) else (t[d:].strip(), bool(re.search(r"\bpara?\W*$", m[0])))
    a = p[:m.start()]; i = re.match(r"(?:\W*(?:hola|holi|buenas|hey|oye|ey|portero|sargento|capitan|señor)\b\W*)*", a).end(); f = re.search(r"(?:\W*\b(?:y|porque|pues|asi que|por eso|entonces|pero)\b)*\W*$", a).start()
    return t[i:f].strip() if f > i else "", False


ABREV = {"xq": "porque", "pq": "porque", "xk": "porque", "pk": "porque", "porq": "porque", "porke": "porque", "q": "que", "k": "que",
         "tb": "también", "tmb": "también", "d": "de", "kiero": "quiero", "qiero": "quiero", "kero": "quiero", "toy": "estoy", "tngo": "tengo", "x": "por", "xfa": "por favor", "porfa": "por favor", "pa": "para", "muxo": "mucho", "mxo": "mucho"}
# el portero repite la frase cambiando de persona: "tengo hambre" -> "¿Que tienes hambre?"
GIRO = {"tengo": "tienes", "soy": "eres", "estoy": "estás", "puedo": "puedes", "quiero": "quieres", "hago": "haces", "voy": "vas", "vengo": "vienes",
        "traigo": "traes", "llevo": "llevas", "he": "has", "mi": "tu", "mis": "tus", "me": "te", "yo": "tú", "mio": "tuyo", "mia": "tuya", "conmigo": "contigo",
        "necesito": "necesitas", "busco": "buscas", "vivo": "vives", "cocino": "cocinas", "conozco": "conoces", "odio": "odias", "amo": "amas", "perdi": "perdiste",
        "fui": "fuiste", "juego": "juegas", "corro": "corres", "canto": "cantas", "arreglo": "arreglas", "cultivo": "cultivas", "huyo": "huyes", "debo": "debes",
        "te": "me", "tu": "mi", "tus": "mis", "ti": "mí", "eres": "soy", "tienes": "tengo", "contigo": "conmigo", "estas": "estoy", "nos": "os", "nuestro": "vuestro", "nuestra": "vuestra",
        "somos": "sois", "tenemos": "tenéis", "estamos": "estáis", "podemos": "podéis", "hemos": "habéis", "vamos": "vais", "queremos": "queréis",
        "doy": "das", "vendo": "vendes", "hablo": "hablas", "toco": "tocas", "pesco": "pescas", "coso": "coses", "programo": "programas", "duermo": "duermes", "pinto": "pintas", "bailo": "bailas", "invito": "invitas"}
RARAS = re.compile("[\U0001D400-\U0001D7FF\uFF01-\uFF5E\u24B6-\u24E9\U0001F130-\U0001F149]+")      # letras decoradas
CRISIS = re.compile(r"\bsuicid|\b(?:matarme|cortarme|ahorcarme|quitarme la vida)\b|(?<!no )quiero morir(?:me)?\b(?! de)")      # con esto no se bromea: no pasa por el portero
SANO = re.compile(r"\b(?:quieren?|van? a|viene a|vienen a|intentan?|pueden?|podrian?|sin|antes de|para|iban?a?) (?:matarme|cortarme)\b|\b(?:morirme|matarme) de \w+")      # «los zombis quieren matarme», «morirme de hambre»
ANUNCIO = re.compile(r"https?:|www\.|\w\.(?:com|net|org|ly)\b|\b(?:t|wa)\.me\b|telegram|whats?app|onlyfans|(?:\d[\s().+-]*){7,}")      # cuentas de spam: enlaces y teléfonos. Entran en la cola, pero ni se muestran ni se leen
CONTROL = re.compile("[\x00-\x1f\x7f-\x9f\u200b\u200c\u200e\u200f\u202a-\u202e\u2060-\u206f\ufeff]")      # caracteres invisibles: rompen la voz o le dan la vuelta al texto
EMOJI = re.compile("[\U0001F000-\U0001FFFF\u2190-\u2BFF\uFE0F\u200D\u20E3]")

# «¿en qué puesto voy?», «cuánto me falta», «cuándo me toca», «cuántos hay delante»… No es un motivo para entrar: se le enseña su puesto en pantalla
_Q = r"(?:que|q|qe|k|ke|cual|enque|enq)"; _L = r"(?:pue?sto+s?|pueto|po[sc]i[sc]ion|posi|pos|lugar|sitio|numero|num|turno)"; _V = r"(?:vo+y+|boy|soy|estoy|toy|ando|sigo|quedo|quede|me quedo|me he quedado|he quedado|me encuentro|me toca|iba|estaba)"; _C = r"(?: (?:de|en) (?:la )?(?:cola|fila|lista))"
_FIN = r"(?=\W*(?:$|[?!]|(?:yo|a mi|portero|señor|ya|en la (?:cola|fila|lista)|de la (?:cola|fila|lista)|por ?favor|porfa|xfa|tio|bro|jefe|entrar|pasar|gracias|pls|plis|jaja\w*)\b))"
_MI = r"(?: (?:para|pa|a|hasta) (?:mi(?: turno)?|que me toque|que entre|entrar|que sea mi turno|llegar)\b| (?:por )?delante\b| de (?:cola|fila|espera)\b)"
SITIO = re.compile(r"(?:\b(?:y|pero|oye|a ver|hola|dime|quiero saber|kiero saber|quisiera saber|me dices|sabes|alguien sabe) )*(?:" + "|".join((
    rf"\b(?:(?:en|por|a|x|de) )?{_Q} {_L}{_C}? {_V}\b{_C}?", rf"\b{_Q} {_L} (?:tengo|ocupo|llevo|me queda){_C}?{_FIN}", rf"\b(?:en|por|x) {_Q} {_L}{_C}?{_FIN}", rf"\b{_L} (?:en|por) (?:el |la )?{_Q} {_V}\b",
    rf"\bpor ?donde (?:voy|ando|vamos)\b", rf"\bdonde (?:voy|estoy|ando){_C}", rf"\ben (?:cual|cuanto) (?:voy|estoy)\b",
    rf"\b(?:cual (?:es|era|sera) mi|(?:dime|di|saber|ver|decir|decirme|mirar|quiero) mi) {_L}\b{_C}?(?! de )", rf"^\W*(?:mi |el )?(?:puesto+|pueto|po[sc]i[sc]ion){_C}?\W*$", rf"^\W*mi {_L}{_C}?\W*$",
    rf"\bcuant[oa]s? (?:me |nos )?(?:falta|queda)n?(?:{_MI}|{_FIN})", rf"\bcuant[oa]s? (?:personas?|gente|puestos?|turnos?|numeros?|tiempo|rato) (?:me |nos )?(?:falta|queda|va|hay|tengo)n?(?:{_MI}|{_FIN})", r"\bcuant[oa]s?(?: \w+)? (?:hay|tengo|quedan?|van?|estan?)(?: \w+)? (?:por )?(?:delante|antes)(?: de mi| mia| mio)?\b",
    rf"\bcuando (?:me toca(?:ra|ria)?|me va a tocar|me llega|entro|paso|es mi turno|sera mi turno|llega mi turno|voy yo){_FIN}", rf"^\W*(?:ya )?me (?:va a )?toca(?:r)?(?: ya)?(?: a mi)?\W*\?*\W*$", rf"^\W*(?:me )?(?:falta|queda) mucho(?:{_MI})?\W*$", rf"^\W*(?:ya )?soy (?:yo )?el siguiente\W*$", rf"^\W*{_Q} {_L}\W*$", r"^\W*(?:ya )?estoy (?:ya )?en (?:la )?(?:cola|fila|lista)\W*$")) + ")")


def limpiar(t, maximo):
    """texto para mostrar y para leer"""
    t = re.sub(r"\[[A-Za-z_ ]{2,24}\]", " ", CONTROL.sub(" ", t)); t = EMOJI.sub("", RARAS.sub(lambda m: unicodedata.normalize("NFKC", m[0]), unicodedata.normalize("NFC", t))).replace("\n", " ")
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
    if len(p) < 2 and plano(p[0]) in ("quiero", "soy", "tengo") or "te llamas" in plano(m): return ""
    if plano(p[0]) == "te" and (len(p) < 2 or plano(p[1]) not in GIRO): return ""
    for i, w in enumerate(p):
        k = plano(w)
        if k in ("se", "sé") or i and k not in GIRO and plano(p[i - 1]) in ("y", "que", "no", "pero", "porque", "si", "cuando", "me") and re.search(r"[oéí]$|[aei]do$", w): return ""      # un verbo que no sé conjugar
        s.append(GIRO.get(k, w))
    if plano(p[0]) == "quiero" and (re.search(r"\bque\b", plano(m)) or re.search(r"[aei]r(?:te|me|se|nos|os|te\w+|me\w+)\b", plano(m))): return ""      # «quiero que me abras», «quiero verte»
    f = " ".join(s); return f"¿Que {f[:1].lower() + f[1:]}?"


@dataclass
class Persona:
    id: str; uid: str; user: str; foto: str; texto: str; motivo: str; para: bool; sprite: int
    vip: bool = False; vecino: bool = False; audio: object = None; idea: object = None; fijo: bool = False; libre: bool = False; intentos: int = 0
    sube: int = 0                                                # puestos que ha adelantado con regalos

    def ver(self): return {"id": self.id, "user": self.user, "sprite": self.sprite, "vip": self.vip, "sube": self.sube}


# temas delicados: contestan siempre las frases escritas a mano, nunca la IA
DELICADO = {"censura", "duelo", "respeto", "sano", "embarazo", "bebe", "hijos", "edad", "dolor", "religion", "politico", "nacion", "origen", "vejez", "orgullo", "mordisco", "historia"}
# escenas de salida: cómo se va quien no entra y cuántos segundos dura (los dibuja web/juego.js). En exprés, solo las rápidas
IDAS = {"F": {"muelle": 1.25, "trampilla": 1.45, "bota": 1.9, "guante": 2.1, "ovni": 2.6, "perro": 2.2, "globos": 2.7, "bola": 2.4, "nube": 2.6, "zombis": 2.4},
        "M": {"jaula": 2.5, "paseo": 2.4, "bota": 1.9, "trampilla": 1.45, "muelle": 1.25}}
# ---------- la hora, el tiempo y los sucesos sorpresa ----------
HORAS = ((.25, "amanecer"), (.66, "dia"), (.83, "tarde"), (1, "noche"))      # parte de los turnos hasta la horda: se hace de noche justo antes de que llegue
CLIMAS = ("despejado", "lluvia", "sol", "niebla", "nieve")                    # uno por día, sin repetir hasta que salen todos («sol» es otro día despejado)
SORPRESAS = {"apagon": (.95, 3.3, 2.1), "gallina": (.45, 3.0, 2.2), "paquete": (.5, 3.2, 1.9), "vendedor": (1.3, 2.6, 2.0), "bailon": (1.5, 3.6, 2.3)}      # cuándo empieza cada frase y cuánto queda después de la segunda
RAPIDAS = ("muelle", "trampilla", "bota"); DENTRO = 3.9      # lo que dura la escena de quien entra, contando la puerta
# ---------- los juegos: mismas reglas, cola y regalos; cambian la página, las frases y cómo se va la gente ----------
TEMAS = {
    "zombi": {"nombre": "Refugio zombi", "pagina": "index.html", "idas": IDAS, "rapidas": RAPIDAS, "dentro": DENTRO, "corto": 0,
        "galaxia": ("¡GALAXIA!", "¡Llega el ejército a salvar el refugio!"), "zombis": ("¡HORDA GIGANTE!", "¡Va directa a por la cola!"), "horda": ("¡HORDA EN 1 TURNO!", "Defensa al {n} %"),
        "malo": "El escáner dijo que tenía mordiscos.", "rota": "La muralla está medio rota", "vienen": "Los zombis llegan enseguida", "rotulos": {}, "llaman": ("portero", "refugio")},      # llaman: cómo les dice la gente al que decide y al sitio
    "nuclear": {"nombre": "Búnker nuclear", "pagina": "nuclear.html", "rapidas": ("trampilla", "guante", "muelle"), "dentro": 3.6, "corto": 1.9,      # corto: lo mismo en modo exprés, sin gente dentro
        "idas": {"F": {"andando": 2.25, "trampilla": 1.75, "guante": 1.8, "muelle": 1.55, "tubo": 2.2, "cucaracha": 2.7, "globos": 2.7, "ovni": 2.75, "gancho": 2.4}, "M": {"m_gancho": 2.9, "m_tubo": 2.7, "m_trampilla": 2.3, "m_corre": 2.6, "m_baila": 3.2}},      # los dibuja web/nuclear/juego.js
        "galaxia": ("¡GALAXIA!", "¡Llega el ejército a salvar el búnker!"), "zombis": ("¡BOMBA ATÓMICA!", "¡Va directa a por la cola!"), "horda": ("¡TORMENTA EN 1 TURNO!", "Puerta al {n} %"),
        "malo": "El contador de radiación dijo que era mutante.", "rota": "La puerta del búnker está medio rota", "vienen": "La tormenta radiactiva llega enseguida", "rotulos": {"zombis": "Bomba\natómica"}, "llaman": ("sargento", "bunker")},
    "pirata": {"nombre": "Barco pirata", "pagina": "pirata.html", "rapidas": ("patada", "barril", "red", "perro"), "dentro": 3.6, "corto": 1.7,
        "idas": {"F": {"tablon": 3.4, "tiburon": 3.4, "canon": 3.2, "patada": 2.1, "ola": 2.8, "pulpo": 3.0, "gaviotas": 3.0, "barril": 2.4, "ballena": 3.5, "red": 2.7}, "M": {"m_tablon": 4.0, "m_canon": 3.8, "m_huesos": 3.5, "m_perro": 3.4, "m_baila": 4.0}},      # los dibuja web/pirata/juego.js
        "galaxia": ("¡GALAXIA!", "¡Llega la flota de oro a salvar el barco!"), "zombis": ("¡EL KRAKORGI!", "¡Va directo a por la cola!"), "horda": ("¡ABORDAJE EN 1 TURNO!", "Casco al {n} %"),
        "malo": "La brújula dijo que tenía una maldición.", "rota": "El casco del barco está medio roto", "vienen": "Los esqueletos piratas llegan enseguida", "rotulos": {"zombis": "Kraken\ncorgi"}, "llaman": ("capitan", "barco|galeon")}}
MUNDO = {"dia": 1, "gente": 6, "comida": 55, "defensa": 45, "record": 1, "victorias": 0, "dentro": [], "clima": "despejado", "fuera": 0}      # lo que cada juego lleva por su cuenta


def frases(tema):
    """las frases del juego. Los otros parten de las del zombi y cambian lo que dice su archivo: frases-nuclear.json, frases-pirata.json"""
    F = json.loads((AQUI / "frases.json").read_text("utf-8-sig")); f = AQUI / f"frases-{tema}.json"
    if tema == "zombi" or not f.exists(): return F
    N = json.loads(f.read_text("utf-8-sig")); R = [(re.compile(a), b) for a, b in N["reglas"]]
    def otra(o):
        if isinstance(o, dict): return {k: v if k in ("id", "si", "n", "x", "p", "trae", "efecto") else otra(v) for k, v in o.items()}
        if isinstance(o, list): return [otra(v) for v in o]
        if not isinstance(o, str): return o
        if o in N["cambia"]: return N["cambia"][o]
        for a, b in R: o = a.sub(b, o)
        return o
    F = {**otra(F), **N["pone"]}; F["avisos"].update(N["avisos"])
    for k, v in N["suma"].items():
        if isinstance(v, list): F[k] += v
        else: [F[k][q].extend(L) for q, L in v.items()]
    quien, donde = TEMAS[tema]["llaman"]
    for c in F["categorias"]: c["si"] = c["si"].replace("portero", f"(?:portero|{quien})").replace("refugio", f"(?:refugio|{donde})")
    for antes, L in ("aspirante", N["nuevas"]), ("sabe", N.get("ultimas", [])):      # las nuevas, después de los temas delicados; las últimas, cuando no encaja nada más concreto
        i = next(i for i, c in enumerate(F["categorias"]) if c.get("id") == antes); F["categorias"][i:i] = L
    return F

SALAS = (("letrinas", r"letrin|retrete|bano|barr|freg|limpi|ropa|basura|cubo"), ("huerto", r"huert|gallin|plant|reg[ao]r|lechug|tomat|jardin|limoner"), ("salon", r"\banim|music|cant|bail|fiest|chist|guitarr"),
         ("cocina", r"cocin|sopa|cena|comida|patat|lata|atun|pan\b|servir|probar|desayun|croquet|gamba|pesc[ao]|coco|limon(?!er)|galleta"), ("taller", r"arregl|repar|clav|muralla|valla|verja|tapar|vigil|patrull|afil|nudos|zombi|apagar|guardia|casco|\bvela\b|\bremar|timon|canon|cofa|\bproa|\bancla|achicar|agujero|esqueleto|tiburon"))
ORDENES = (("E", "👍✅👌", r"s|si+|sip|sep|yes|entra+|entre|entrar|adentro|dentro|pasa+|pase|pasar|adelante|abre|abrele|abrid|abridle|bienvenid[oa]|admitid[oa]|aceptad[oa]|acepto"),
           ("F", "👎❌🚫", r"n|no+|nop|nope|nah|nunca|jamas|ni|fuera+|largo|largate|vete|echal[oa]|echadl[oa]|rechazad[oa]|rechazo|denegad[oa]"),
           ("T", "🔨🛠", r"curr[aeo]+|currar|currando|trabaj[aeo]+|trabajar|trabajando|tajo|cocin[aeo]|cocinar"))
FLOJAS = re.compile(r"vale|ok|okey|okay|oki|venga|dale|claro|bueno|perfecto")      # también es un sí, pero solo si no dice nada más claro: «vale, que curre», «claro que no»


def orden_de(texto):
    """lo que manda el jefe: 'sí', 'NOOO', 'que curre', 'yo digo que no', 👍... La primera palabra que valga; None si no es una orden"""
    p = re.findall(r"\w+", re.sub(r"@\S+|\b(?:a ver|como) si\b", " ", plano(texto)))
    if len(p) <= 7:
        L = [v for w in p for v, _, r in ORDENES if re.fullmatch(r, w)]
        if L: return "T" if L[0] == "E" and "T" in L and "F" not in L else L[0]      # «pasa a currar» es a currar
        if any(FLOJAS.fullmatch(w) for w in p): return "E"
    return next((v for v, e, _ in ORDENES if any(c in texto for c in e)), None)


def vale(monedas): return monedas + 1 if monedas % 100 == 99 else monedas      # muchos regalos cuestan 99, 199 o 299: cuentan como 100, 200 y 300


class Juego:
    def __init__(self, cfg, archivo=None, semilla=None):
        self.cfg = cfg; self.rg = random.Random(semilla); self.archivo = archivo; self.viste("zombi")
        self.filtro = [re.compile(l.strip()) for l in (AQUI / "filtro.txt").read_text("utf-8-sig").splitlines() if l.strip() and l[0] != "#"]
        self.actual = ""                                         # a quién está atendiendo el portero
        self.cola, self.vecinos, self.saldo, self.visitas, self.dicho = [], [], {}, {}, {}; self.rs = random.Random(semilla)      # visitas y dicho: cuántas veces ha venido cada uno y con qué excusas
        self.fuera = 0; self.anterior = ""                       # cuántos seguidos se han quedado fuera; qué ha dicho la última persona
        self.memo = {}; self.previo = ("", "")                   # qué le contó cada uno la última vez y cómo acabó; de qué iba la persona anterior
        self.pagados = set()                                     # quién ha regalado algo y todavía no ha usado su entrada segura
        self.n = 0; self.orden = self.pide = None; self.turnos = 0; self.likes = 0
        self.r = {"dia": 1, "gente": 6, "comida": 55, "defensa": 45, "record": 1, "vetados": [], "jefes": [], "ayudante": None, "sala": "", "victorias": 0, "dentro": [], "clima": "despejado", "fuera": 0}      # jefes: mandan unos turnos, dentro del mismo directo (sala)
        if archivo and archivo.exists():
            try: self.r.update(json.loads(archivo.read_text("utf-8")))
            except (ValueError, OSError): pass
        self.viste(self.r.setdefault("tema", "zombi")); self.r.setdefault("fuera", 0)
        self.recupera(self.r.pop("espera", None))
        if (q := cfg.get("tema", "zombi")) in TEMAS and q != self.tema: self.cambia(q)
        self.rellenar()

    # ---------- los juegos ----------
    def viste(self, tema):
        self.tema = tema = tema if tema in TEMAS else "zombi"; self.T = TEMAS[tema]; self.F = frases(tema); self.usadas = {}
        for c in self.F["categorias"]: c["re"] = re.compile(c["si"]); c["nom"] = re.compile(rf"\b(?:{c['n']})\b", re.I) if c.get("n") else None; c["cap"] = re.compile(c["x"]) if c.get("x") else None

    def cambia(self, tema):
        """pasa al otro juego. La cola, los pases, los jefes y los likes siguen; el día, la gente y la despensa de cada juego se guardan aparte"""
        if tema not in TEMAS or tema == self.tema: return False
        r = self.r; M = r.setdefault("mundos", {}); M[self.tema] = {k: r.get(k, v) for k, v in MUNDO.items()}; r.update(json.loads(json.dumps(MUNDO)), **M.pop(tema, {})); r["tema"] = tema; self.viste(tema)
        self.turnos = 0; self.fuera = 0; self.previo = ("", ""); self.vecinos = []; self.rellenar(); self.guardar(); return True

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
        if user.lower() == self.cfg.get("usuario_tiktok", "").strip().lstrip("@").lower(): return "tuyo"
        p = plano(texto).strip()
        sitio = self.pregunta(texto); jefe = next((q for q in self.r["jefes"] if q["uid"] == uid or q.get("arroba") == user.lower()), None); m = PIDE.search(p) or QUIERO.search(p)
        if jefe:
            o = None if ENTRAR.match(p) or sitio else orden_de(texto)
            if o and self.pide not in (None, jefe["uid"]): return "manda otro jefe" if self.pide else "a destiempo"
            if o: self.orden = o; return "orden"
        if not m and not sitio and (self.r.get("ayudante") or {}).get("uid") == uid and orden_de(texto): return "otro"      # una orden del jefe que llega cuando ya ha acabado su mandato
        if CRISIS.search(SANO.sub(" ", p)): return "filtrado"
        anuncio = not m and ANUNCIO.search(re.sub(r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\b\d{1,3}(?:[.,]000)+\b", "", texto.lower()))
        x = next((x for x in self.cola if x.uid == uid), None)
        if sitio and not PIDE.search(p) and (x or uid == self.actual): return "puesto"      # ya está en la cola: se le contesta y conserva lo que había dicho
        if uid == self.actual or x and (x.fijo or not m and not x.libre): return "ya en cola"
        if not x and len(self.cola) >= self.cfg["max_cola"]: return "llena"
        t = limpiar(self.sin_pregunta(texto) if sitio else texto, self.cfg["max_letras"]); motivo, para = motivo_de(t)
        if anuncio or self.sucio(texto) or self.sucio(t): t, motivo, para = "Quiero… ¡piii!" if m else "¡Piii!", "piii", False      # palabrotas, enlaces y teléfonos: entra en la cola, pero ni se muestra ni se lee
        if sitio and not PIDE.search(p) and motivo != "piii": t, motivo, para, m = "Quiero entrar", "", False, None      # aún no estaba: se pone a la cola, y lo próximo que escriba será su motivo
        if not re.search(r"\w", t): t, motivo, para, m = "Quiero entrar", "", False, True      # solo emojis o signos
        if x:                                                    # ya espera: conserva su sitio y se queda con lo último que ha dicho
            if motivo in ("", "piii") or t == x.texto: return "ya en cola"
            if x.idea: x.idea.cancel()
            x.texto, x.motivo, x.para, x.libre, x.audio, x.idea = t, motivo, para, not m, None, None; return "cambia"
        x = Persona(self.nuevo_id(), uid, self.nombre(user), foto if self.cfg["mostrar_fotos"] else "", t, motivo, para, zlib.crc32(uid.encode()) % SPRITES, libre=not m)
        self.visitas[uid] = self.visitas.get(uid, 0) + 1; self.cola.append(x); s = self.saldo.pop(uid, 0)
        if s: self.pagados.add(uid); self.adelantar(x, s); return "pase"
        return "cola"

    def pregunta(self, texto): return bool(SITIO.search(llano(texto)))

    def sin_pregunta(self, texto):
        """«quiero entrar porque sé cocinar, ¿en qué puesto voy?» -> «quiero entrar porque sé cocinar»"""
        for a in reversed([*SITIO.finditer(llano(texto))]): texto = texto[:a.start()] + "\0" + texto[a.end():]
        return re.sub(r"^[\s,;:.¿?]+|[\s,;:.¿?]+$", "", re.sub(r"[\s¿,;]*\0[\s?,;.]*", " ", texto))

    def sitio(self, uid):
        """en qué puesto va: 1 es el siguiente, 0 le está tocando ahora, None no está en la cola"""
        return 0 if uid and uid == self.actual else next((i for i, x in enumerate(self.cola, 1) if x.uid == uid), None)

    def manda(self):
        """el jefe que está en la garita (None si no hay). Van por orden de llegada, y mientras haya uno se le pregunta por todo el mundo"""
        return next(iter(self.r["jefes"]), None)

    def gasta_turno(self, q):
        """el jefe ya ha tenido su tiempo con una persona, conteste o no. Devuelve True si se le acaba el mandato: se queda de ayudante del portero y releva al que hubiera"""
        if not any(k is q for k in self.r["jefes"]): return False      # lo han quitado desde el panel
        q["turnos"] = q.get("turnos", self.cfg["regalos"]["turnos_de_jefe"]) - 1
        if q["turnos"] <= 0:
            self.r["jefes"] = [k for k in self.r["jefes"] if k is not q]; self.r["ayudante"] = {k: q.get(k, "") for k in ("uid", "user", "sprite")}
        self.guardar(); return q["turnos"] <= 0

    def nueva_sala(self, sala):
        """al empezar otro directo se acaban los mandatos; si solo se ha cortado la conexión, siguen"""
        if str(sala) != self.r["sala"]: self.cola = [x for x in self.cola if x.id not in self.recuperados]; self.recuperados = set(); self.r.update(sala=str(sala), jefes=[], ayudante=None, dentro=[]); self.guardar()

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
            return {**a, "tipo": "galaxia", "titulo": self.T["galaxia"][0], "sub": self.T["galaxia"][1]}
        if vale(monedas if unidad is None else unidad) >= R["zombis"]:     # un solo regalo de 300 o más (Corgi): la horda que arrasa la cola; varios regalos sumados son mandato de jefe
            return {**a, "tipo": "zombis", "titulo": self.T["zombis"][0], "sub": self.T["zombis"][1]}
        if monedas >= R["jefe"]:
            t = R["turnos_de_jefe"] * (monedas // R["jefe"])
            if jefe: jefe["turnos"] = jefe.get("turnos", 0) + t
            else: self.r["jefes"].append({"uid": uid, "arroba": user.lower(), "user": n, "turnos": t, "foto": a["foto"], "sprite": zlib.crc32(uid.encode()) % SPRITES})
            if (self.r["ayudante"] or {}).get("uid") == uid: self.r["ayudante"] = None      # vuelve a mandar
            self.guardar(); return {**a, "tipo": "jefe", "titulo": f"¡{t} TURNOS MÁS!" if jefe else "¡NUEVO JEFE!", "sub": f"Decides {t} turnos: escribe SÍ, NO o CURRA"}
        if monedas >= R["primero"]:                              # el VIP: pasa el primero, y si aún no está en la cola entra el primero
            if x: self.adelantar(x, monedas)
            else: self.saldo[uid] = self.saldo.get(uid, 0) + monedas
            return {**a, "tipo": "vip", "titulo": "¡VIP!", "sub": ("¡Pasa el primero!" if x is self.cola[0] else f"¡Pasa al puesto {self.cola.index(x) + 1}!") if x else "Escribe lo que quieras y pasas el primero"}
        if x:
            p = self.adelantar(x, monedas); k = self.cola.index(x) + 1
            return {**a, "tipo": "avanza" if p > 0 else "siguiente", "n": max(p, 0), "puesto": k, "titulo": f"¡AVANZA {p} PUESTO{'S' * (p != 1)}!" if p > 0 else "¡GRACIAS!", "sub": f"Regala {real} moneda{'s' * (real != 1)}" if p > 0 else "Ya te toca" if k == 1 else f"Con {R['primero']} vas el primero"}
        self.saldo[uid] = self.saldo.get(uid, 0) + monedas
        return {**a, "tipo": "pase", "titulo": "¡TIENE PASE!", "sub": "Escribe lo que quieras y " + ("pasas delante" if (s := self.saldo[uid]) >= R["primero"] else f"avanzas hasta {self.puestos(s)}")}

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

    def entiende(self, motivo):
        """-> (de qué va, la palabra clave tal como la ha escrito). Las categorías más concretas van primero en frases.json"""
        m = plano(motivo); c = next((q for q in self.F["categorias"] if q["re"].search(m)), None) if m else None
        g = c["cap"].search(llano(motivo)) if c and c["cap"] else None; x = motivo[g.start(1):g.end(1)].lower() if g else ""
        return c or {}, " ".join(w[:1].upper() + w[1:] if w not in ("de", "la") else w for w in x.split()) if c and c["id"] == "origen" else x

    def hace_falta(self, ef):
        """-> (qué falta o sobra, cuánto pesa cada veredicto) según la despensa, la muralla y lo que queda para la horda"""
        r = self.r; k = ef if ef != "ambos" else "comida" if r["comida"] <= r["defensa"] else "defensa"; quedan = self.cfg["turnos_por_noche"] - self.turnos
        if r[k] < 30: return k, (1.1, 1.5, .25)
        if k == "defensa" and quedan <= 2 and r[k] < 70: return "noche", (1, 1.6, .3)
        return ("sobra_" + k, (1, .7, 1.6)) if r[k] > 82 else ("", (1, 1, 1))

    def notas(self, x, breve=False):
        """lo que el portero sabe al pensar la respuesta (cerebro.py): (notas, veredictos posibles), o None si no debe contestar la IA"""
        c, _ = self.entiende(x.motivo); r = self.r; m = plano(x.motivo); N = []
        if x.vecino or not re.search(r"\w{2}", m) or c.get("id") in DELICADO or m in ("piii", "quiero", "quiero entrar"): return None
        if a := self.memo.get(x.uid): N.append(f"La última vez te dijo: {a['dijo']}. " + {"E": "Le dejaste entrar.", "T": f"Le mandaste a {a['of']}.", "F": "Le dejaste fuera.", "M": self.T["malo"]}[a["v"]] if a.get("dijo") else "Ya ha venido antes.")
        if self.ha_pagado(x): N.append("Ha traído un regalo, así que entra o curra seguro")
        elif self.fuera >= 2: N.append("Has dejado fuera a los últimos que han venido: si dudas, sé blando")
        if self.anterior and self.rg.random() < .25: N.append(f"Justo antes ha venido otra persona que decía: {self.anterior}")
        if r["comida"] < 25: N.append("Queda poca comida")
        if r["defensa"] < 25: N.append(self.T["rota"])
        elif self.cfg["turnos_por_noche"] - self.turnos <= 2 and self.rg.random() < .3: N.append(self.T["vienen"])
        L = [f.split("|")[0] for v in "ETF" for f in c.get(v) or [] if "{" not in f] if c.get("p") else []
        if L: N.append("Así has contestado otras veces a cosas parecidas, coge el tono pero no lo copies: " + " / ".join(self.rg.sample(L, min(2, len(L)))))
        if breve: N.append("Hay mucha cola: contesta con diez palabras como mucho")
        return ". ".join(n.rstrip(".") for n in N), "ET" if self.ha_pagado(x) else "ETF"

    def decidir(self, x, orden=None, calla=False, avisa=False, breve=False, ia=None):
        """veredicto y frase. orden: lo que ha escrito el jefe; calla: había jefe, pero no ha contestado; avisa: decir que entra por su regalo («no»: aunque el jefe no quería); breve: modo exprés, frase corta y al grano; ia: lo que ha pensado el cerebro. Quien ha pagado entra siempre (E o T).
        Pesa lo que ofrece esa persona, lo que le falta al refugio, lo que contó la última vez y lo que ha dicho la anterior"""
        pago = self.ha_pagado(x); orden = None if pago and orden == "F" else orden
        rg, F, r = self.rg, self.F, self.r; m = plano(x.motivo); c, cosa = self.entiende(x.motivo); u = self.hablado(x.user); u = u[:1].upper() + u[1:]
        of, ef = c.get("oficio"), c.get("efecto"); g = F["generico"]; dicho = self.dicho.setdefault(x.uid, set()) if x.uid else set(); memo = self.memo.get(x.uid) if x.uid else None; ctx = ""
        torpe = bool(of) and bool(re.search(r"\bno (?:se|puedo|sirvo|soy)\b", m)); util = "" if torpe else c.get("trae") or ef
        if not of: of, ef = self.elige("oficios", g["oficios"])
        vale_ = lambda L: [f for f in L or [] if ("{x}" not in f or cosa) and ("{u}" not in f or u != "Alguien")]
        ia = None if orden or avisa or pago and ia and ia["v"] not in "ET" else ia
        if orden: v, k, L = orden, "jefe." + orden, F["jefe"][orden]
        elif not pago and c.get("id") not in ("mordisco", "sano", "embarazo", "duelo", "respeto", "historia") and rg.random() < self.cfg["probabilidad_mordido"]: v, k, L = "M", "mordido", F["mordido"]; ia = None
        elif ia: v, k, L = ia["v"], "ia", []
        elif not m: v = rg.choice("ET" if pago else "ETFF"); k, L = "sin." + v, F["sin_motivo"][v]
        else:
            pesos = [30, 35, 35] if torpe else c.get("p") or [40, 25, 35]
            if util: ctx, q = self.hace_falta(util); pesos = [a * b for a, b in zip(pesos, q)]
            elif r["comida"] < 12 and pesos[2]: pesos = [10, 15, 75]; ctx = "poca_comida_F"
            elif r["gente"] > 45: pesos = [pesos[0], pesos[1], pesos[2] * 1.3]; ctx = "lleno"
            if c.get("id") == "censura": pesos = [0, 35, 65]
            if pago: pesos = [pesos[0], pesos[1], 0]
            v = rg.choices("ETF", pesos)[0]; k, L = ("no_sabe." + v, F["no_sabe"][v]) if torpe else (f"{c.get('id')}.{v}", vale_(c.get(v)))
            if v == "F" and m in dicho and rg.random() < .6: k, L = "misma", F["misma"]
            elif v == "F" and r["comida"] < 12 and rg.random() < .6: k, L = "sin_comida", F["sin_comida"]
            elif not L or not c.get("p") and rg.random() < .08: k, L = "generico." + v, g[v]
        if breve and L: L = sorted(L, key=lambda o: len(o.split("|")[0]))[:max(3, len(L) // 2)]      # las más cortas de ese tema
        dicho.add(m); f = ia["frase"] if ia else self.elige(k, L).replace("{x}|", cosa[:26] + "|"); suyo = "{x}" in f
        if ia and v == "T": of, ef = ia["of"], ia["ef"]
        if "|" in f and not ia: f, of, ef = f.split("|")              # frase con puesto propio
        f = f.replace("{o}", of).replace("{x}", cosa).replace("{u}", u); f = re.sub(r"\ba el\b", "al", f); f = re.sub(r"^(\W*)(\w)", lambda a: a[1] + a[2].upper(), f)
        if ia: f = f"{self.elige('calla', F['jefe_calla'])} {f}" if calla else f
        elif v != "M" and not orden:                          # apertura + broma + cierre
            fin = "" if re.search(F["ya_cierra"][v], plano(f)) else " " + self.elige("cierra." + v, [q for q in F["cierra"][v] if not breve or len(q) < 13]); ini = ""; n = self.visitas.get(x.uid, 1); nom = c["nom"].search(x.motivo) if c.get("nom") else None; preg = suyo or f.startswith("¿"); q = "" if preg else eco(x.motivo, x.para); largo = 108
            if avisa == "no": ini = self.elige("pagado_no", F["pagado_no"])      # el jefe ha dicho que no a alguien que ha pagado
            elif avisa or pago and not calla and not breve and rg.random() < .4: ini = self.elige("pagado", F["pagado"])
            elif calla: ini = self.elige("calla", F["jefe_calla"])
            elif breve or k == "misma" or c.get("id") in ("duelo", "respeto"): pass      # con una pérdida o con cómo es alguien no se bromea
            elif memo and rg.random() < .75: ini = self.recuerda(memo, c, v); largo = 135
            elif c.get("id") == self.previo[0] and self.previo[1] not in ("", "alguien", self.hablado(x.user)) and c["id"] not in ("deseo", "censura") and rg.random() < .5: a = self.previo[1]; ini = self.elige("previo", F["previo"]).replace("{a}", a[:1].upper() + a[1:]); largo = 125
            elif ctx and (v == "F") == (ctx in ("poca_comida_F", "lleno") or ctx.startswith("sobra_")) and rg.random() < .6: ini = self.elige("ctx." + ctx, F["contexto"][ctx]); largo = 125
            elif n > 1 and x.uid and rg.random() < .5: ini = self.elige("vuelve", F["vuelve"])
            elif nom and not preg and rg.random() < .55: ini = f"¿{nom[0][:1].upper() + nom[0][1:]}?"
            elif q and rg.random() < .4: ini = q
            elif x.uid and rg.random() < .2: ini = self.elige("abre_nombre", F["abre_nombre"])
            elif rg.random() < .16: ini = self.elige("abre", F["abre"])
            ini = ini.replace("{u}", u).replace("{n}", str(n))
            if len(ini) + len(f) + len(fin) > largo and not calla and not avisa:
                if len(ini) + len(f) <= largo and largo > 108 and v != "T": fin = ""      # antes que perder el recuerdo, se queda sin coletilla
                else: ini = ""
            f = f"{ini} {f}{fin}".strip()
        f = re.sub(r"(^\W*|[.!?] [¿¡]?)(\w)", lambda a: a[1] + a[2].upper(), f)
        if x.uid:
            if len(self.memo) > 4000: self.memo = dict(list(self.memo.items())[-2000:])
            self.memo[x.uid] = {"v": v, "antes": "" if torpe else c.get("antes", ""), "of": of, "dijo": x.motivo[:60]}
        self.fuera = self.fuera + 1 if v in "FM" else 0; self.anterior = "" if c.get("id") in DELICADO or not x.uid else x.motivo[:60]
        self.previo = (c.get("id", "-"), self.hablado(x.user) if x.uid else "")
        # efecto en el refugio
        a = dict(r)
        if v in "ET": r["gente"] += 1
        else: r["fuera"] = r.get("fuera", 0) + 1
        if v == "T": self.sumar(**{"comida": {"comida": 9}, "defensa": {"defensa": 8}, "ambos": {"comida": 5, "defensa": 4}}[ef])
        elif v == "E" and c.get("trae"): self.sumar(**{"comida": {"comida": 5}, "defensa": {"defensa": 5}, "ambos": {"comida": 3, "defensa": 3}}[c["trae"]])      # entra con lo que trae
        self.orden = None
        return {"v": v, "frase": f, "oficio": of if v == "T" else "", "pago": pago, **self.escena(x, v, of, ef, breve and not pago), "suma": {k: r[k] - a[k] for k in ("gente", "comida", "defensa") if r[k] != a[k]}}

    def saca(self, clave, ops):
        """al azar y sin repetir hasta haber salido todas"""
        u = self.usadas.setdefault(clave, []); L = [o for o in ops if o not in u]
        if not L: L = [o for o in ops if o != u[-1]] or list(ops); u.clear()
        u.append(o := self.rs.choice(L)); return o

    def escena(self, x, v, of, ef, breve):
        """qué se ve después del veredicto: cómo se va quien no entra, o la habitación donde aparece quien entra, con gente que ha entrado antes"""
        I = self.T["idas"]
        if v in "FM": n = self.saca("ida" + v + "b" * breve, [q for q in I[v] if not breve or q.removeprefix("m_") in self.T["rapidas"]]); return {"escena": n, "dura": I[v][n], "sala": None}
        D = self.r["dentro"]; amigos = [{"user": u, "sprite": s} for i, u, s in self.rs.sample(D, min(3, len(D))) if i != x.uid]
        if x.uid: D[:] = [q for q in D if q[0] != x.uid] + [[x.uid, x.user, x.sprite]]; del D[:-14]
        if breve: return {"escena": "", "dura": self.T["corto"], "sala": None}
        p = plano(of); n = self.saca("salaE", ("comedor", "dormitorio", "salon")) if v == "E" else next((s for s, r in SALAS if re.search(r, p)), {"comida": "cocina", "defensa": "taller"}.get(ef, "comedor"))
        S = self.F["salas"]; return {"escena": "", "dura": self.T["dentro"], "sala": {"n": n, "user": x.user if x.uid else "", "sprite": x.sprite, "tit": "¡YA ESTÁ DENTRO!" if v == "E" else of.upper(), "sub": self.saca(f"sub{v}{n}", S[v].get(n) or S[v]["otras"]).replace("{n}", str(self.r["gente"])), "amigos": amigos}}

    def recuerda(self, memo, c, v):
        """lo que el portero recuerda de la última vez que habló con esa persona"""
        M = self.F["memoria"]; a, b = memo["antes"], c.get("antes")
        if a and b and a != b: return self.elige("m.cambia", M["cambia"]).replace("{a}", a)
        k = memo["v"] if memo["v"] != "F" or v != "F" else "F_F"; return self.elige("m." + k, M[k]).replace("{b}", memo["of"])

    def toca_noche(self): return self.turnos >= self.cfg["turnos_por_noche"]

    def noche(self):
        r, F = self.r, self.F; self.turnos = 0; fuerza = 20 + r["dia"] * 5 + self.rg.randint(-12, 12); bien = r["defensa"] >= fuerza
        def0 = r["defensa"]; perd = 0 if bien else min(r["gente"], 3 + (fuerza - r["defensa"]) // 4 + r["gente"] // 5); r["gente"] -= perd
        if r["comida"] < 1: h = max(1, r["gente"] // 4); r["gente"] = max(0, r["gente"] - h); perd += h      # sin comida, la gente se va
        self.sumar(-min(22, 8 + r["gente"] // 5), -18 if bien else -6); r["dia"] += 1; r["clima"] = self.saca("clima", CLIMAS); caido = r["gente"] <= 0 or fuerza - def0 > 42
        nuevo = not caido and r["dia"] > max(3, r["record"]); r["record"] = max(r["record"], 0 if caido else r["dia"])
        out = {"fuerza": fuerza, "bien": bien, "perdidos": perd, "caido": caido, "record": nuevo, "aviso": self.elige("noche", F["noche"]), "final": self.elige(k := "caido" if caido else "noche_bien" if bien else "noche_mal", F[k])}
        del r["dentro"][:perd]
        if caido: r.update(dia=1, gente=6, comida=55, defensa=45, dentro=[], fuera=0)
        out["dia"] = r["dia"]; self.guardar(); return out

    def rescate(self, user):
        """una Galaxia trae al ejército: esta partida se gana y empieza otra en el día 1. La cola, los pases, los jefes y el récord se quedan"""
        r = self.r; out = {"quien": user, "dia": r["dia"], "salvados": r["gente"], "aviso": self.frase_aviso("ejercito", user), "final": self.frase_aviso("victoria", user), "otra": self.frase_aviso("otra", user)}
        r["record"] = max(r["record"], r["dia"]); r["victorias"] = out["victorias"] = r.get("victorias", 0) + 1; self.turnos = 0; r.update(dia=1, gente=6, comida=55, defensa=45, dentro=[], fuera=0, clima=self.saca("clima", CLIMAS)); self.guardar(); return out

    def arrasa(self, user):
        """un Corgi suelta la horda gigante: no queda nadie en la cola, tampoco quien había pagado por adelantar. Todos pueden volver a escribir al instante; los pases sin usar, los jefes, el día y la despensa siguen"""
        n = len(self.cola); self.cola.clear(); self.vecinos.clear(); self.rellenar(); self.guardar()
        return {"quien": user, "n": n, "aviso": self.frase_aviso("arrasa", user), "final": self.frase_aviso("arrasada", user)}

    def hora(self): q = self.turnos / self.cfg["turnos_por_noche"]; return next((h for t, h in HORAS if q < t), "noche")

    def sorpresa(self, n=""):
        """un suceso entre turnos. El apagón solo sale cuando ya oscurece; en la gallina sale corriendo alguien que ha entrado antes"""
        if n not in SORPRESAS: n = self.saca("sorpresa", [q for q in SORPRESAS if q != "apagon" or self.hora() in ("tarde", "noche")])
        S = self.F["sorpresas"][n]; a, b, *s = S["frases"][self.saca("sor" + n, range(len(S["frases"])))]; D = self.r["dentro"]; q = self.rs.choice(D[-6:]) if D else ("", "", self.rs.randrange(12)); suma = s[0] if s else S.get("suma", {})
        return {"n": n, "titulo": S["titulo"], "frase": a, "frase2": b, "suma": suma, "user": q[1], "sprite": q[2]}

    def estado(self):
        r = self.r
        return {"t": "estado", "amb": [self.hora(), r.get("clima", "")], "dia": r["dia"], "record": r["record"], "tema": self.tema, "fuera": r.get("fuera", 0), "gente": r["gente"], "comida": r["comida"], "defensa": r["defensa"], "cola": self.visibles(), "lista": [{"user": x.user, "vip": x.vip, "sube": x.sube} for x in self.cola[:12]], "total": len(self.cola),
                "jefe": {"user": j["user"], "turnos": j.get("turnos", 1), "foto": j.get("foto", ""), "sprite": j.get("sprite", 0), "mas": len(r["jefes"]) - 1} if (j := self.manda()) else None, "ayudante": {"user": h["user"], "sprite": h.get("sprite") or 0} if (h := r.get("ayudante")) else None, "victorias": r.get("victorias", 0), "likes": self.likes, "meta": self.cfg["likes_por_caja"], "noche": max(0, self.cfg["turnos_por_noche"] - self.turnos)}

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
        if (h := self.r.get("ayudante")) and h["uid"] == k: h["uid"] = uid
        if self.actual == k: self.actual = uid
        if self.pide == k: self.pide = uid
        if k in self.pagados: self.pagados.discard(k); self.pagados.add(uid)
        if k in self.saldo: self.saldo[uid] = self.saldo.get(uid, 0) + self.saldo.pop(k)
