"""Comprueba que la instalación funciona: librerías, TikTok, voces y reglas."""
import sys, platform
print("Python", sys.version, platform.platform())
import aiohttp, TikTokLive.events, onnxruntime
print("aiohttp", aiohttp.__version__, "· onnxruntime", onnxruntime.__version__)
import voz
v = voz.Voz(); v.carga()
if not v.lista: sys.exit("Las voces no cargan")
for q in ("portero", "gente"): u, d, _ = v.crear("Quiero entrar porque sé cocinar.", q); print("voz", "nueva" if v.st else "de antes", q, round(d, 1), "s")
import refugio, probar
assert refugio.Directo.persona(type("D", (), {"j": probar.j(), "gente": {}})(), "@pepa") == ("m:pepa", "pepa", ""), "botones del panel"
print("todo bien")
