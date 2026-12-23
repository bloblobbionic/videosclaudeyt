"""Comprueba que la instalación funciona: librerías, TikTok, voces y reglas."""
import sys, platform
print("Python", sys.version, platform.platform())
import aiohttp, TikTokLive.events, onnxruntime
print("aiohttp", aiohttp.__version__, "· onnxruntime", onnxruntime.__version__)
import refugio
v = refugio.Voz()
if not v.v: sys.exit("Las voces no cargan")
for q in ("portero", "gente"): u, d, _ = v.crear("Quiero entrar porque sé cocinar.", q); print("voz", q, round(d, 1), "s")
import probar
