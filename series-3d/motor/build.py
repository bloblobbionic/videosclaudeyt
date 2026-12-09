#!/usr/bin/env python3
"""Construye un episodio: python3 build.py <carpeta_episodio>
La carpeta tiene lines.json, vo/*.mp3+json (voces.py), ep.py (planos, efectos, voto) y escena.glsl.
Sale <carpeta>/<file>.html autónomo (motor + shader + audio + fuente embebidos)."""
import json, sys, os, re, base64, subprocess, importlib.util, unicodedata
import numpy as np

SR = 44100
MOTOR = os.path.dirname(os.path.abspath(__file__))
ep_dir = os.path.abspath(sys.argv[1])
spec = importlib.util.spec_from_file_location("ep", os.path.join(ep_dir, "ep.py")); E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
EP = E.EP
lines = json.load(open(os.path.join(ep_dir, "lines.json")))

def load_mp3(path):
    raw = subprocess.run(["ffmpeg", "-v", "0", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")

# ---------- voz: tiempos ----------
CO = EP.get("cold_open", 6.5)          # duración del arranque de planos cortos
GAP = EP.get("gap", .35)
pausas = EP.get("pausas", {})
L = []; t = CO
for lid, say, sub in lines:
    al = json.load(open(f"{ep_dir}/vo/{lid}.json"))
    ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    inb = False; keep = []
    for i, c in enumerate(ch):
        if c == "[": inb = True
        if not inb and c.strip(): keep.append(i)
        if c == "]": inb = False
    s0, s1 = st[keep[0]], en[keep[-1]]
    if lid == "c0": start = EP.get("c0_at", .15)
    else: start = t + pausas.get(lid, 0)
    audio = load_mp3(f"{ep_dir}/vo/{lid}.mp3")
    # palabras del subtítulo con tiempo
    spoken = re.sub(r"\[[^\]]*\]\s*", "", say)
    subw = sub.split()
    words = []
    if norm(re.sub(r"[«»\"]", "", sub)) == norm(spoken):
        # alineación real: recorrer caracteres hablados
        txt = "".join(ch); pos = 0
        for w in subw:
            core = re.sub(r"[«»\"]", "", w); j = txt.find(core, pos)
            if j < 0: words = []; break
            words.append({"w": w, "s": start + st[j] - s0 * 0, "e": start + en[j + len(core) - 1]}); pos = j + len(core)
    if not words:
        tot = sum(len(w) + 1 for w in subw); acc = 0
        for w in subw:
            a = start + s0 + (s1 - s0) * acc / tot; acc += len(w) + 1
            words.append({"w": w, "s": a, "e": start + s0 + (s1 - s0) * acc / tot})
    # palabras clave en color: marcadas en ep.py
    for w in words:
        if norm(re.sub(r"[^\w\-:]", "", w["w"])) in [norm(k) for k in EP.get("keywords", [])]: w["k"] = 1
    # trozos de 2-4 palabras (cortar en puntuación)
    chunks = []; cs = 0
    for i, w in enumerate(words):
        n = i - cs + 1
        if n >= 4 or re.search(r"[.,:;!?…»]$", w["w"]) or i == len(words) - 1:
            chunks.append([cs, i]); cs = i + 1
    L.append({"id": lid, "s": start + s0, "e": start + s1, "a0": start, "audio": audio, "words": words, "chunks": chunks,
              "txt": "".join(ch), "st": st, "en": en, "nosub": lid in EP.get("nosub", [])})
    if lid != "c0": t = start + len(audio) / SR + GAP
TOTAL = L[-1]["a0"] + len(L[-1]["audio"]) / SR + EP.get("tail", 2.5)

def T(ref):
    """'@3.2' absoluto | 'l4' inicio de línea | 'l4+0.5' | 'l4:clac' palabra | 'l4:clac+0.2' | 'l4$' fin de línea"""
    if isinstance(ref, (int, float)): return float(ref)
    if ref.startswith("@"): return float(ref[1:])
    m = re.match(r"^(\w+?)(\$)?(?::([^+\-]+))?([+\-][\d.]+)?$", ref)
    lid, fin, word, off = m.groups(); ln = next(x for x in L if x["id"] == lid)
    if fin: base = ln["e"]
    elif word:
        j = norm(ln["txt"]).find(norm(word)); assert j >= 0, (ref, ln["txt"]); base = ln["a0"] + ln["st"][j]
    else: base = ln["s"]
    return base + (float(off) if off else 0)

# ---------- planos ----------
shots = []
for s in EP["shots"]:
    s = dict(s); s["t"] = T(s.pop("at")); shots.append(s)
shots.sort(key=lambda x: x["t"])
fx = [dict(f, t=T(f["at"])) for f in EP.get("fx", [])]
for f in fx: f.pop("at")
vote = EP["vote"]; vline = next(x for x in L if x["id"] == "v1"); v2 = next(x for x in L if x["id"] == "v2")
vote_js = {"a": vote["a"], "b": vote["b"], "s": vline["s"] - .1, "ta": T(vote.get("ta", "v1:A:")), "tb": T(vote.get("tb", "v1:B:")), "tc": v2["s"]}
hook = {"text": EP["hook"], "s": EP.get("hook_s", CO - 1.6), "e": EP.get("hook_e", CO + .1)}

# ---------- audio ----------
rng = np.random.default_rng(7)
N = int(TOTAL * SR) + SR; mix = np.zeros(N, np.float32); voice = np.zeros(N, np.float32)
for ln in L:
    a = ln["audio"]; a = a / (np.abs(a).max() + 1e-6) * .85 * EP.get("vol", {}).get(ln["id"], 1.)
    i = int(ln["a0"] * SR); voice[i:i + len(a)] += a[:N - i]
def env(n, a=.01, r=.2):
    e = np.ones(n, np.float32); na = max(1, int(a * SR)); nr = max(1, int(r * SR)); e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def lp(x, k):  # paso bajo simple
    k = max(1, int(k)); c = np.cumsum(np.concatenate([np.zeros(k), x])); return ((c[k:] - c[:-k]) / k).astype(np.float32)
def tt(d): return np.arange(int(d * SR)) / SR
def put(sig, t0, g=1.):
    i = int(t0 * SR); n = min(len(sig), N - i)
    if n > 0 and i >= 0: mix[i:i + n] += sig[:n] * g
S = {}
S["whoosh"] = lambda d=.45: lp(rng.standard_normal(int(d * SR)), 18) * np.sin(np.linspace(0, np.pi, int(d * SR))) ** 2 * 1.6
S["hit"] = lambda d=1.6: (np.sin(2 * np.pi * 48 * tt(d) * (1 - tt(d) * .25)) * np.exp(-tt(d) * 3) + lp(rng.standard_normal(int(d * SR)), 6) * np.exp(-tt(d) * 9) * .8) * .9
S["clac"] = lambda d=.5: (np.where(tt(d) < .012, rng.standard_normal(int(d * SR)) * .9, 0) + np.sign(np.sin(2 * np.pi * 100 * tt(d))) * .12 * np.exp(-tt(d) * 14)).astype(np.float32)
S["knock"] = lambda d=.9: sum(np.pad(lp(rng.standard_normal(int(.07 * SR)), 4) * np.exp(-np.arange(int(.07 * SR)) / SR * 60) * 1.4 + np.sin(2 * np.pi * 180 * tt(.07)) * np.exp(-tt(.07) * 50), (int(k * SR), int(d * SR) - int(k * SR) - int(.07 * SR))) for k in (0, .28))
S["ring"] = lambda d=2.: (np.sin(2 * np.pi * 440 * tt(d)) + np.sin(2 * np.pi * 480 * tt(d))) * (np.sin(2 * np.pi * 20 * tt(d)) > 0) * ((tt(d) % 1.6) < 1.) * .18
S["vibra"] = lambda d=1.6: np.sign(np.sin(2 * np.pi * 150 * tt(d))) * ((tt(d) % .8) < .45) * .08
S["beep"] = lambda d=.25: np.sin(2 * np.pi * 1200 * tt(d)) * ((tt(d) % .12) < .06) * .2
S["sting"] = lambda d=2.5: sum(np.sin(2 * np.pi * f * tt(d)) for f in (233, 247, 370, 523)) * np.minimum(1, tt(d) / .05) * np.exp(-tt(d) * 1.4) * .12
S["heart"] = lambda d=.9: sum(np.pad(np.sin(2 * np.pi * 55 * tt(.12)) * np.exp(-tt(.12) * 30), (int(k * SR), int(d * SR) - int(k * SR) - int(.12 * SR))) for k in (0, .22)) * 1.2
S["steps"] = lambda d=2.: sum(np.pad(lp(rng.standard_normal(int(.06 * SR)), 10) * np.exp(-tt(.06) * 60) * 2, (int(k * SR), int(d * SR) - int(k * SR) - int(.06 * SR))) for k in np.arange(0, d - .1, .28))
S["drum"] = lambda d=4.: sum(np.pad((np.sin(2 * np.pi * 90 * tt(.3) * (1 - tt(.3))) * np.exp(-tt(.3) * 14) + lp(rng.standard_normal(int(.3 * SR)), 3) * np.exp(-tt(.3) * 40) * .4) * (1. if i % 4 == 0 else .6), (int(k * SR), int(d * SR) - int(k * SR) - int(.3 * SR))) for i, k in enumerate(np.arange(0, d - .35, .42)))
S["gaita"] = lambda d=4.: lp(sum(((tt(d) * f * (1 + .004 * np.sin(2 * np.pi * 5 * tt(d)))) % 1 - .5) for f in (147, 220)) * .14, 6) * env(int(d * SR), .3, .5)
S["buzz"] = lambda d=4.: (np.sign(np.sin(2 * np.pi * 100 * tt(d))) * .02 + np.sin(2 * np.pi * 200 * tt(d)) * .02) * env(int(d * SR), .2, .2)
S["car"] = lambda d=3.: lp(rng.standard_normal(int(d * SR)), 30) * np.sin(np.linspace(0, np.pi, int(d * SR))) ** 3 * 1.2
S["scream_fx"] = lambda d=1.2: lp(rng.standard_normal(int(d * SR)), 2) * np.exp(-tt(d) * 3) * .3
for f in EP.get("sfx", []):
    kind, at = f[0], f[1]; g = f[2] if len(f) > 2 else 1.; args = f[3] if len(f) > 3 else {}
    put(np.asarray(S[kind](**args), np.float32), T(at), g)
# whoosh automático en los cortes del arranque
for s in shots:
    if s.get("co") and s["t"] > .05: put(S["whoosh"](.35), s["t"] - .12, .5)
# música de fondo: dron grave + notas sueltas
tm = np.arange(N) / SR; key = EP.get("music_root", 55.)
drone = (np.sin(2 * np.pi * key * tm) * .5 + np.sin(2 * np.pi * key * 1.5 * tm + np.sin(tm * .3)) * .25 + np.sin(2 * np.pi * key * 2.01 * tm) * .18) * (.7 + .3 * np.sin(2 * np.pi * tm / 9))
drone += lp(rng.standard_normal(N), 60) * 2.5
for k in np.arange(3, TOTAL, EP.get("ping_every", 5.5)):
    f = key * 8 * [1, 1.2, 1.5, 1.335, 1.06][int(k) % 5]
    put(np.sin(2 * np.pi * f * tt(2.5)) * np.exp(-tt(2.5) * 2) * .05, k)
mix += drone.astype(np.float32) * EP.get("music_gain", .055)
# atenuar efectos/música bajo la voz (ducking suave)
venv = lp(np.abs(voice), 2000); duck = 1 - np.clip(venv * 3, 0, .45)
final = voice + mix * duck
final = np.tanh(final * 1.1) * .95
wav = os.path.join(ep_dir, "pista.wav")
import wave
with wave.open(wav, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((final[:int(TOTAL * SR)] * 32767).astype(np.int16).tobytes())
mp3 = os.path.join(ep_dir, "pista.mp3")
subprocess.run(["ffmpeg", "-y", "-v", "0", "-i", wav, "-b:a", "160k", mp3], check=True)

# ---------- HTML ----------
lines_js = [{"id": x["id"], "s": x["s"], "e": x["e"], "words": x["words"], "chunks": x["chunks"], "nosub": x["nosub"]} for x in L]
data = {"series": EP["series"], "part": EP["part"], "accent": EP.get("accent", "#ffd23f"), "file": EP["file"], "total": TOTAL,
        "shots": shots, "lines": lines_js, "fx": fx, "vote": vote_js, "hook": hook, "subY": EP.get("subY", 560)}
glsl_c = open(os.path.join(MOTOR, "common.glsl")).read(); glsl_e = open(os.path.join(ep_dir, "escena.glsl")).read()
cards = open(os.path.join(ep_dir, "cards.js")).read() if os.path.exists(os.path.join(ep_dir, "cards.js")) else ""
b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
fonts = "".join(f"@font-face{{font-family:Inter;font-weight:{w};src:url(data:font/otf;base64,{b64('/usr/share/fonts/opentype/inter/Inter-' + n + '.otf')})}}" for w, n in ((600, "SemiBold"), (700, "Bold"), (800, "ExtraBold"), (900, "Black")))
html = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>{EP['series']} · Parte {EP['part']}</title>
<meta name="claude:search" content="Episodio vertical de una serie de terror interactiva para TikTok, animado en 3D low poly calculado en un shader. Se reproduce con voz, subtítulos y efectos, y termina con un voto A o B. Tiene botón para grabar el vídeo y selector de calidad.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>{fonts}
html,body{{margin:0;background:#000;color:#fff;font-family:Inter,sans-serif;height:100%;overflow:hidden}}
#wrap{{display:flex;flex-direction:column;align-items:center;justify-content:center;height:100%}}
#out{{height:calc(100vh - 64px);aspect-ratio:9/16;background:#000;display:block}}
#ui{{height:56px;display:flex;gap:10px;align-items:center;font-size:14px}}
#ui button,#ui select{{background:#222;color:#fff;border:1px solid #444;border-radius:8px;padding:8px 14px;font:600 14px Inter,sans-serif;cursor:pointer}}
#bar{{width:200px}} #st{{position:fixed;top:12px;left:50%;transform:translateX(-50%);background:rgba(0,0,0,.8);border:1px solid #444;border-radius:10px;padding:10px 16px;font:600 14px Inter,sans-serif;z-index:5;max-width:90vw;text-align:center}} body.rec #ui{{opacity:.15}} body.rec #brec{{background:#b00}}
</style></head><body><div id="wrap"><canvas id="out" width="1080" height="1920"></canvas>
<div id="st">Cargando el 3D… puede tardar unos segundos la primera vez.</div>
<div id="ui"><button id="bplay">▶ Reproducir</button><button id="bmp4">⬇ Renderizar MP4</button><button id="brec">● Grabar en directo</button>
<select id="bres" title="Calidad del render 3D"><option value="0.33">Rápida</option><option value="0.5">Normal</option><option value="0.75">Alta</option><option value="1">Máxima</option></select>
<input id="bar" type="range" min="0" max="1000" value="0"><span id="tc"></span></div></div>
<audio id="aud" src="data:audio/mpeg;base64,{b64(mp3)}" preload="auto"></audio>
<script>const EP={json.dumps(data, ensure_ascii=False)};
const GLSL_COMMON={json.dumps(glsl_c)};const GLSL_EP={json.dumps(glsl_e)};
{cards}
</script><script>{open(os.path.join(MOTOR, 'mp4-muxer.js')).read()}</script><script>setTimeout(() => {{
{open(os.path.join(MOTOR, 'engine.js')).read()}
}}, 80);</script></body></html>"""
outp = os.path.join(ep_dir, EP["file"] + ".html"); open(outp, "w").write(html)
print("ok", outp, f"{TOTAL:.1f}s", f"{os.path.getsize(outp)/1e6:.1f}MB")
json.dump({"total": TOTAL, "shots": [(s["t"], s.get("scene")) for s in shots], "lines": [(x["id"], round(x["s"], 2), round(x["e"], 2)) for x in L]}, open(os.path.join(ep_dir, "timeline.json"), "w"))
