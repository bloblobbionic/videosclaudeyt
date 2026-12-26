"""Las voces: Supertonic 3 en la CPU, sin internet ni coste. Si aún no se ha descargado o el PC no puede con ella, habla Piper (la de antes)."""
import hashlib, io, json, os, re, time, wave, zlib
from unicodedata import normalize
import numpy as np
from juego import AQUI, CONTROL

NUEVA = AQUI / "voces" / "supertonic3"
WEB = "https://huggingface.co/Supertone/supertonic-3/resolve/3cadd1ee6394adea1bd021217a0e650ede09a323/"
FICHEROS = {      # nombre: tamaño, sha256
    "onnx/duration_predictor.onnx": (3700147, "c3eb91414d5ff8a7a239b7fe9e34e7e2bf8a8140d8375ffb14718b1c639325db"),
    "onnx/text_encoder.onnx": (36416150, "c7befd5ea8c3119769e8a6c1486c4edc6a3bc8365c67621c881bbb774b9902ff"),
    "onnx/tts.json": (8253, "42078d3aef1cd43ab43021f3c54f47d2d75ceb4e75f627f118890128b06a0d09"),
    "onnx/unicode_indexer.json": (277676, "9bf7346e43883a81f8645c81224f786d43c5b57f3641f6e7671a7d6c493cb24f"),
    "onnx/vector_estimator.onnx": (256534781, "883ac868ea0275ef0e991524dc64f16b3c0376efd7c320af6b53f5b780d7c61c"),
    "onnx/vocoder.onnx": (101424195, "085de76dd8e8d5836d6ca66826601f615939218f90e519f70ee8a36ed2a4c4ba"),
    "voice_styles/F1.json": (292046, "bbdec6ee00231c2c742ad05483df5334cab3b52fda3ba38e6a07059c4563dbc2"),
    "voice_styles/F2.json": (292423, "7c722c6a72707b1a77f035d67f0d1351ba187738e06f7683e8c72b1df3477fc6"),
    "voice_styles/F3.json": (290794, "12f6ef2573baa2defa1128069cb59f203e3ab67c92af77b42df8a0e3a2f7c6ab"),
    "voice_styles/F5.json": (291479, "45966e73316415626cf41a7d1c6f3b4c70dbc1ba2bee5c1978ef0ce33244fc8d"),
    "voice_styles/M1.json": (291748, "e35604687f5d23694b8e91593a93eec0e4eca6c0b02bb8ed69139ab2ea6b0a5b"),
    "voice_styles/M2.json": (292055, "b76cbf62bac707c710cf0ae5aba5e31eea1a6339a9734bfae33ab98499534a50"),
    "voice_styles/M3.json": (290198, "ea1ac35ccb91b0d7ecad533a2fbd0eec10c91513d8951e3b25fbba99954e159b"),
    "voice_styles/M4.json": (291522, "ca8eefad4fcd989c9379032ff3e50738adc547eeb5e221b82593a6d7b3bac303"),
    "voice_styles/M5.json": (291469, "dd22b92740314321f8ae11c5e87f8dd60d060f15dd3a632b5adf77f471f77af2"),
}
# cada personaje tiene su voz: mezcla de estilos y velocidad. F2 es la que pronuncia la ce y la zeta como en España
VOCES = {"portero": ({"M2": .7, "F2": .3}, 1.0)}
GRAVE, GRUNE = .92, .2      # portero: cuánto se baja la voz (1 = nada) y cuánto raspa (0 = nada)
GENTE = [({"M1": .7, "F2": .3}, 1.04),                 # 0 mochilero
         ({"F3": .5, "F2": .5}, 0.93),                 # 1 abuela
         ({"M3": .5, "F2": .3, "M1": .2}, 1.08),      # 2 punki
         ({"M4": .6, "F2": .4}, 0.97),                # 3 oficinista
         ({"M5": .5, "F2": .3, "M1": .2}, 0.96),      # 4 granjero
         ({"F1": 1}, 1.02),                           # 5 doctora
         ({"F2": 1}, 1.06),                           # 6 chica de la coleta
         ({"M3": .6, "F1": .2, "F2": .2}, 0.98),      # 7 el de la máscara
         ({"M5": .35, "M1": .35, "F2": .3}, 1.04),     # 8 cocinero
         ({"M1": 1}, 1.09),                           # 9 chaval de la gorra
         ({"M3": .35, "M4": .35, "F2": .3}, 1.00),    # 10 obrero
         ({"F5": .4, "F2": .4, "F1": .2}, 1.04)]       # 11 chica del vestido rosa
SIGNOS = (("&", " y "), ("€", " euros"), ("$", " dólares"), ("%", " por ciento"), ("+", " más "), ("=", " igual a "), ("@", " "), ("/", " "), ("|", " "))
RISA = re.compile(r"\b(?:j+[aeiou]+){3,}j*\b|\b(?:h+a+){3,}h*\b", re.I)


def para_leer(t):
    """lo que se ve en pantalla -> lo que se pronuncia"""
    t = CONTROL.sub(" ", re.sub(r"[«»“”\"*_#~^<>{}\[\]]", " ", t)).replace("…", ". ")
    for a, b in SIGNOS: t = t.replace(a, b)
    t = RISA.sub("ja, ja, ja", t); t = re.sub(r"\.{2,}", ".", t); t = re.sub(r"([!?.,;:])\1+", r"\1", t); t = re.sub(r"\s+([,.;:!?])", r"\1", t)
    t = re.sub(r"\b([A-ZÁÉÍÓÚÑ]{4,})\b", lambda m: m[1].lower(), t)      # en mayúsculas lo deletrea
    return re.sub(r"\s+", " ", t).strip()


def faltan(): return [n for n, (tam, _) in FICHEROS.items() if not (f := NUEVA / n).is_file() or f.stat().st_size != tam]


async def descarga(avisa):
    """baja la voz nueva (unos 400 MB, una sola vez). True si está completa"""
    import aiohttp
    F = faltan(); total = sum(FICHEROS[n][0] for n in F); hecho = 0; dicho = -1
    if not F: return True
    avisa(f"[voz] Descargando las voces nuevas ({total / 1e6:.0f} MB, solo esta vez). Mientras tanto hablan las de antes.")
    async with aiohttp.ClientSession(trust_env=True, timeout=aiohttp.ClientTimeout(total=None, sock_connect=20, sock_read=60)) as s:
        for n in F:
            f = NUEVA / n; f.parent.mkdir(parents=True, exist_ok=True); p = f.with_name(f.name + ".parte"); h = hashlib.sha256()
            async with s.get(WEB + n) as r:
                r.raise_for_status()
                with p.open("wb") as g:
                    async for b in r.content.iter_chunked(1 << 18):
                        g.write(b); h.update(b); hecho += len(b)
                        if (c := int(hecho / total * 10)) > dicho: dicho = c; avisa(f"[voz] Voces nuevas: {c * 10} %")
            if h.hexdigest() != FICHEROS[n][1]: p.unlink(missing_ok=True); raise ValueError(f"{n} ha llegado dañado")
            os.replace(p, f)
    return True


class Supertonic:
    def __init__(self, hilos):
        import onnxruntime as ort
        o = ort.SessionOptions(); o.intra_op_num_threads = hilos; o.inter_op_num_threads = 1; o.log_severity_level = 3
        o.add_session_config_entry("session.intra_op.allow_spinning", "0")      # entre frase y frase no gasta CPU: la necesita LIVE Studio
        self.dp, self.te, self.ve, self.vo = (ort.InferenceSession(str(NUEVA / "onnx" / f"{n}.onnx"), o, providers=["CPUExecutionProvider"]) for n in ("duration_predictor", "text_encoder", "vector_estimator", "vocoder"))
        self.idx = json.loads((NUEVA / "onnx/unicode_indexer.json").read_text("utf-8")); c = json.loads((NUEVA / "onnx/tts.json").read_text("utf-8"))
        k = c["ttl"]["chunk_compress_factor"]; self.hz = c["ae"]["sample_rate"]; self.trozo = c["ae"]["base_chunk_size"] * k; self.dim = c["ttl"]["latent_dim"] * k
        E = {}
        for n in ("F1", "F2", "F3", "F5", "M1", "M2", "M3", "M4", "M5"):
            j = json.loads((NUEVA / f"voice_styles/{n}.json").read_text("utf-8")); E[n] = [np.array(j[q]["data"], np.float32).reshape(j[q]["dims"]) for q in ("style_ttl", "style_dp")]
        self.voces = {k: ([sum(E[n][i] * np.float32(p) for n, p in m.items()) for i in (0, 1)], v) for k, (m, v) in [*VOCES.items(), *enumerate(GENTE)]}

    def di(self, t, voz, pasos, prisa=False):
        (ttl, dp), vel = self.voces[voz]; por = voz == "portero"; vel /= GRAVE if por else 1; t = normalize("NFKD", t); t += "" if re.search(r"[.!?;:,]$", t) else "."
        ids = [i for c in f"<es>{t}</es>" if ord(c) < len(self.idx) and (i := self.idx[ord(c)]) >= 0]; ids = np.array([ids], np.int64); tm = np.ones((1, 1, ids.shape[1]), np.float32)
        d = float(self.dp.run(None, {"text_ids": ids, "style_dp": dp, "text_mask": tm})[0].reshape(-1)[0]) / (vel * (1.1 if prisa else 1)); emb = self.te.run(None, {"text_ids": ids, "style_ttl": ttl, "text_mask": tm})[0]
        n = int(d * self.hz); L = -(-n // self.trozo); x = np.random.default_rng(zlib.crc32(t.encode())).standard_normal((1, self.dim, L)).astype(np.float32); lm = np.ones((1, 1, L), np.float32); tot = np.array([pasos], np.float32)
        for k in range(pasos): x = self.ve.run(None, {"noisy_latent": x, "text_emb": emb, "style_ttl": ttl, "text_mask": tm, "latent_mask": lm, "current_step": np.array([k], np.float32), "total_step": tot})[0]
        w = self.vo.run(None, {"latent": x})[0].reshape(-1)[:n]; return self.pule(self.grune(w) if por else w)

    def grune(self, w):
        """voz más grande y con carraspera: baja el tono y la garganta a la vez, y le añade un temblor ronco algo de cuerpo y brillo para que se entienda"""
        w = np.interp(np.arange(int(len(w) / GRAVE)) * GRAVE, np.arange(len(w)), w); N = len(w); f = np.fft.rfftfreq(N, 1 / self.hz)
        r = np.fft.rfft(np.random.default_rng(24).standard_normal(N)); r[(f < 28) | (f > 70)] = 0; r = np.fft.irfft(r, N); r /= r.std() + 1e-9
        w = np.tanh(w / (np.sqrt((w ** 2).mean()) + 1e-9) * .11 * (1 + GRUNE * np.clip(r, -2, 2)) * (.5 + 4 * GRUNE) + .08) - np.tanh(.08)
        return np.fft.irfft(np.fft.rfft(w) * (f > 55) * (1 + .4 * np.exp(-((f - 190) / 120) ** 2) + .5 * np.exp(-((f - 3200) / 1500) ** 2)) / (1 + (f / 14000) ** 4), N).astype(np.float32)

    def pule(self, w):
        """quita los silencios de los lados y deja todas las voces igual de altas"""
        m = self.hz // 100; r = np.sqrt((w[:len(w) // m * m].reshape(-1, m) ** 2).mean(1)); v = np.flatnonzero(r > max(r.max() * .02, 1e-4))
        if not len(v): raise ValueError("ha salido en silencio")
        w = w[max(0, v[0] - 4) * m:(v[-1] + 13) * m].copy(); alto = r[r > r.max() * .2]; w *= .11 / np.sqrt((alto ** 2).mean())
        a = np.abs(w); w = np.where(a > .7, np.sign(w) * (.7 + .28 * np.tanh((a - .7) / .28)), w); q = min(m, len(w) // 2); w[:q] *= np.linspace(0, 1, q); w[-q:] *= np.linspace(1, 0, q); return w


class Voz:
    def __init__(self):
        self.v = {}; self.st = None; self.audios = {}; self.n = 0; self.ms = []; self.mal = 0; self.pasos = 8; self.lento = []; self.aviso = print; self.conf = {"portero": "es_ES-davefx-medium", "gente": "es_ES-sharvard-medium"}; self.sin = self.baja = False      # mal: fallos seguidos

    @property
    def lista(self): return bool(self.st or self.v)

    def carga(self):
        self.mal = 0; self.lento = []
        if not faltan() and not self.sin:
            try: st = Supertonic(max(2, min(4, (os.cpu_count() or 4) // 2))); st.di("Hola.", "portero", 2); self.st = st; self.v = {}; self.pasos = 8; return True
            except Exception as e: self.st = None; self.aviso(f"[voz] La voz nueva no arranca ({type(e).__name__} {str(e)[:90]}): hablan las de antes")
        return self.vieja()

    def vieja(self):
        if self.v: return True
        try:
            from piper_tts import PiperVoice
            self.v = {k: PiperVoice.load(str(AQUI / "voces" / f"{n}.onnx")) for k, n in self.conf.items()}; return True
        except Exception as e:
            if not self.st: self.aviso(f"[voz] Sin voz de momento ({type(e).__name__} {str(e)[:90]})")
            return bool(self.st)

    @staticmethod
    def muda(texto): return "", max(1.2, len(texto) / 15), 1                  # sin sonido, pero con el tiempo justo para leerlo en pantalla

    def crear(self, texto, quien, uid="", prisa=False):
        """-> (url, segundos, tono)"""
        t = para_leer(texto)
        if not self.lista or not re.search(r"[^\W_]", t): return self.muda(texto)
        t0 = time.perf_counter(); g = (uid if isinstance(uid, int) else zlib.crc32(uid.encode())) % len(GENTE); por = quien == "portero"; tono = 1; b = io.BytesIO(); st, v = self.st, self.v      # g: su personaje
        if st:
            w = st.di(t, "portero" if por else g, self.pasos, prisa); d = len(w) / st.hz
            with wave.open(b, "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(st.hz); f.writeframes((w * 32767).astype("<i2").tobytes())
            if d > 2: self.mide((time.perf_counter() - t0) / d)      # las muy cortas no dicen nada del PC
        else:
            from piper_tts import SynthesisConfig
            tono = .86 if por else (.94, 1.0, 1.06, 1.12)[g % 4]; c = SynthesisConfig(speaker_id=None if por else int(g in (1, 5, 6, 11)), length_scale=(.84 if por else .95) * (.9 if prisa else 1))
            with wave.open(b, "wb") as f: v[quien].synthesize_wav(t, f, syn_config=c); d = f.getnframes() / f.getframerate()
        self.ms = self.ms[-99:] + [(time.perf_counter() - t0) * 1000]
        self.n += 1; n = self.n; self.audios[n] = b.getvalue(); self.audios.pop(n - 24, None)
        return f"/voz/{n}.wav", d / tono, tono

    def mide(self, r):
        """si el PC va justo, primero menos pasos (casi igual de bien) y, si ni así, la voz de antes, que es más ligera"""
        self.lento = self.lento[-7:] + [r]
        if len(self.lento) < 8 or sorted(self.lento)[4] < .5: return
        self.lento = []
        if self.pasos > 5: self.pasos = 5; self.aviso("[voz] El PC va justo: voz en modo ligero")
        elif self.vieja() and self.v: self.sin = True; self.st = None; self.aviso("[voz] El PC no llega con la voz nueva: vuelvo a la de antes")


if __name__ == "__main__":      # instalar.bat
    import asyncio
    try: asyncio.run(descarga(print))
    except Exception as e: print(f"No se han podido bajar ahora ({type(e).__name__}): el programa lo hará solo al abrirlo.")
