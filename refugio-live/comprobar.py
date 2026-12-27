"""Comprueba que la instalación funciona: librerías, TikTok, voces y reglas."""
import sys, platform
print("Python", sys.version, platform.platform())
import aiohttp, TikTokLive.events, onnxruntime
print("aiohttp", aiohttp.__version__, "· onnxruntime", onnxruntime.__version__)
import voz
v = voz.Voz(); v.carga()
if not v.lista: sys.exit("Las voces no cargan")
for q in ("portero", "gente"): u, d, _ = v.crear("Quiero entrar porque sé cocinar.", q); print("voz", "nueva" if v.st else "de antes", q, round(d, 1), "s")
import refugio
try: import probar
except AssertionError as e: print("Aviso: una regla no sale como de fábrica (¿has añadido palabras a filtro.txt?):", str(e)[:200])      # no impide usarlo
assert refugio.Directo.persona(type("D", (), {"j": refugio.Juego(refugio.CFG), "gente": {}})(), "@pepa") == ("m:pepa", "pepa", ""), "botones del panel"
print("todo bien")
