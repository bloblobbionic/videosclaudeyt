"""Comprueba las reglas: a quién vota cada comentario y que las rachas de regalos no se cuentan dos veces.   python probar.py"""
import asyncio, directo
from directo import Directo, equipo
for t, e in {"chica": 0, "CHICO": 1, "Chicaaaa": 0, "chicooo": 1, "girl": 0, "Boy": 1, "chicas!!": 0, "niño": 1, "niña": 0, "g": 0, "b": 1, "a": 0, "👧": 0, "💙": 1, "cica": 0, "chco": 1, "chiko": 1, "chika": 0, "chic@": None, "hola": None, "a mi me gusta": None, "vamos chicos": 1, "chica chica chica": 0, "girll": 0, "chica o chico": None, "": None, "o": 1, "gracias": None, "chile": None, "chino": None, "xika": 0, "shico": 1, "grl": 0, "coca": None, "chocho": None, "cosa": None, "chicoo": 1, "chicaa": 0, "Chicoo!!": 1, "chicaas": 0, "chicoos": 1, "chicass": 0, "chikoo": 1, "niñoo": 1, "niñaa": 0, "vamos chicoo": 1, "chicoo o chicaa": None, "gg": None, "aa": None, "oo": None, "boo": None}.items():
    assert equipo(t) == e, (t, equipo(t), e)
async def reglas():
    d = Directo(); d.guardar = lambda: None; d.r.update(puntos=[0, 0], monedas=[{}, {}], vetados=["feo"]); S = []
    async def manda(m): S.append(m)
    d.manda = manda; R = lambda: [m for m in S if m["t"] == "regalo"]
    assert [d.nuevos("u", 5655, 1, n, True) for n in (1, 3, 7, 5, 7)] == [1, 2, 4, 0, 0] and d.nuevos("u", 5655, 2, 5, True) == 5 and [d.nuevos("u", 11046, 0, 1, False) for _ in "ab"] == [1, 1]
    await d.regalo("u", "Ana", "", 5655, "Rosa", "", 1, 3); assert (R()[-1]["e"], R()[-1]["n"], R()[-1]["oro"]) == (0, 3, False)
    await d.regalo("v", "Leo", "", 9947, "Collar", "", 10, 2); assert (R()[-1]["e"], R()[-1]["n"], R()[-1]["oro"]) == (1, 22, True)
    await d.comentario("w", "Pi", "", "chico"); await d.regalo("w", "Pi", "", 1, "Otro", "", 100, 1); assert (R()[-1]["e"], R()[-1]["n"]) == (1, 110)
    d.meta = .2; await d.regalo("z", "Zoe", "", 2, "Otro", "", 5, 1); assert R()[-1]["e"] == 0 and not R()[-1]["oro"]      # no ha votado: ayuda a quien va perdiendo
    assert d.top(0)["nombre"] == "Zoe" and d.top(1)["nombre"] == "Pi"; await d.regalo("q", "Feo", "http", 5655, "Rosa", "", 1, 99); assert R()[-1]["nombre"] == "anónimo" and d.top(0)["nombre"] == "Zoe"
    d.r["sala"] = "1"; d.r["puntos"] = [4, 2]; d.nueva_sala(1); assert d.r["puntos"] == [4, 2]; d.nueva_sala(2); assert d.r["puntos"] == [0, 0]
asyncio.run(reglas()); print("todas las reglas bien")
