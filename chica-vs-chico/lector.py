"""Lectura de los mensajes de TikTok, a prueba de cambios: de cada comentario se lee solo quién, foto y texto, sin
depender del resto de campos (una insignia o una etiqueta nueva hacían que la librería tirase el comentario entero)."""
import time
from collections import Counter

NOMBRE = {"WebcastChatMessage": "comentarios", "WebcastGiftMessage": "regalos", "WebcastLikeMessage": "likes", "WebcastMemberMessage": "entradas", "WebcastSocialMessage": "seguidores y compartidos"}


def campos(b):
    """campos de un mensaje protobuf, sin esquema: {número: [valores]}. Si el final está mal, devuelve lo leído hasta ahí"""
    i = 0; o = {}
    def num():
        nonlocal i; r = s = 0
        while True:
            c = b[i]; i += 1; r |= (c & 127) << s; s += 7
            if c < 128: return r
    try:
        while i < len(b):
            k = num(); t = k & 7
            if t == 0: v = num()
            elif t == 2: n = num(); v = b[i:i + n]; i += n
            elif t in (1, 5): n = 8 if t == 1 else 4; v = b[i:i + n]; i += n
            else: break
            o.setdefault(k >> 3, []).append(v)
    except IndexError: pass
    return o


def texto(v): return v.decode("utf-8", "ignore").strip() if isinstance(v, bytes) else ""


def comentario(b):
    """-> (id de usuario, @, foto, texto) o None si no trae texto"""
    c = campos(b); t = texto(c.get(3, [b""])[0]); q = c.get(2, [b""])[0]; u = campos(q) if isinstance(q, bytes) else {}
    if not t: return None
    uid = u.get(1, [0])[0]; arroba = texto(u.get(38, [b""])[0]); f = u.get(9, [b""])[0]
    if not uid:                                                          # sin datos de usuario: el id viene repetido en una etiqueta
        uid = next((campos(e).get(2, [0])[0] for e in c.get(19, []) if isinstance(e, bytes) and campos(e).get(1) == [b"commentator_id"]), 0)
    foto = next((x for x in map(texto, campos(f).get(1, []) if isinstance(f, bytes) else []) if x.startswith("https://")), "")
    nombre = arroba or texto(u.get(3, [b""])[0]) or "espectador"
    return str(uid) if isinstance(uid, int) and uid else "n:" + nombre + ("" if nombre != "espectador" else str(hash(t))), nombre, foto, t


class Lector:
    """vigila lo que llega y se engancha al cliente de TikTokLive"""
    def __init__(self, d): self.d = d; self.n = Counter(); self.vistos = {}; self.previos = False; self.fallos = set(); self.empieza()

    def empieza(self): self.ultimo = self.chat = time.monotonic(); self.sin_chat = 0

    def nuevo(self, m):
        i = m.msg_id
        if not i: return True
        if i in self.vistos: return False
        self.vistos[i] = 1
        if len(self.vistos) > 6000:
            for k in list(self.vistos)[:2000]: del self.vistos[k]
        return True

    def fallo(self, que, e):
        t = f"⚠ {que}: {type(e).__name__} {str(e)[:90]}"
        if t not in self.fallos and len(self.fallos) < 30: self.fallos.add(t); self.d.nota("[tiktok] " + t); self.d.log = self.d.log[-40:] + [t]

    def engancha(self, c):
        leer = c._parse_webcast_response_message

        async def mira(webcast_response, webcast_response_message):
            m = webcast_response_message
            if m is None: return []
            de_antes = webcast_response.is_first
            if de_antes and (m.method != "WebcastChatMessage" or not self.previos): return []      # resumen previo a la conexión: solo interesa al reconectar, para recuperar comentarios
            if not self.nuevo(m): return []                              # repetido (pasa al reconectar): ni comentarios ni regalos cuentan dos veces
            self.ultimo = time.monotonic()
            if m.method != "WebcastChatMessage":
                self.n[NOMBRE.get(m.method, "otros")] += 1; self.sin_chat += m.method in NOMBRE
                try: return await leer(webcast_response=webcast_response, webcast_response_message=m)
                except Exception as e: self.fallo("No he entendido un mensaje " + m.method, e); return []
            self.chat = self.ultimo; self.sin_chat = 0; self.n["comentarios"] += 1
            try:
                x = comentario(m.payload)
                if x: await self.d.comentario(*x)
            except Exception as e: self.fallo("No he podido leer un comentario", e)
            return []
        c._parse_webcast_response_message = mira

    def mudo(self):
        """hay gente haciendo cosas (likes, regalos, entradas), pero no llega ningún comentario"""
        return self.sin_chat >= 12 and time.monotonic() - self.chat > 90

    def muerto(self): return time.monotonic() - self.ultimo > 60          # ni likes ni entradas ni nada: conexión colgada

    def resumen(self): return {"n": {k: self.n[k] for k in ("comentarios", "regalos", "likes", "entradas")}, "hace": round(time.monotonic() - self.chat), "mudo": self.mudo()}
