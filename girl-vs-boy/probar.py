"""Comprueba las reglas: a quién vota cada comentario y que las rachas de regalos no se cuentan dos veces.   python probar.py"""
import asyncio, directo
from directo import Directo, equipo
for t, e in {"girl": 0, "BOY": 1, "Girlllll": 0, "boyyyy": 1, "GIRLS!!": 0, "boys 💙": 1, "go girl": 0, "team boy": 1, "g": 0, "B": 1, "G G": 0, "👧": 0, "💙": 1, "gril": 0, "gurl": 0, "grl": 0, "girll": 0, "girlgirlgirl": 0, "hirl": 0, "bou": 1, "biy": 1, "boi": 1, "byo": 1, "boyboy": 1, "b0y": 1, "buy": 1, "women": 0, "queen": 0, "team pink": 0, "blue": 1, "man this is crazy": None, "the king is back": None, "gg": None, "@anna_b g": 0, "@boyfan girl": 0, "@boy_99": None, "Gırl": 0, "b9y": 1, "men": 1, "chica": 0, "chico": 1, "女の子": 0, "бой": 1, "girl or boy": None, "man and woman": None, "where can I buy this": None, "a": None, "o": None, "hello": None, "this is so good": None, "great game": None, "grill": None, "big": None, "ok": None, "goal": None, "bye": None, "girl girl boy": 0, "": None}.items():
    assert equipo(t) == e, (t, equipo(t), e)
async def reglas():
    d = Directo(); d.guardar = lambda: None; d.r.update(puntos=[0, 0], monedas=[{}, {}], vetados=["feo"]); S = []
    async def manda(m): S.append(m)
    d.manda = manda; R = lambda: [m for m in S if m["t"] == "regalo"]
    assert [d.nuevos("u", 5655, 1, n, True) for n in (1, 3, 7, 5, 7)] == [1, 2, 4, 0, 0] and d.nuevos("u", 5655, 2, 5, True) == 5 and [d.nuevos("u", 11046, 0, 1, False) for _ in "ab"] == [1, 1]
    await d.regalo("u", "Ana", "", 5655, "Rosa", "", 1, 3); assert (R()[-1]["e"], R()[-1]["n"], R()[-1]["oro"]) == (0, 3, False)
    await d.regalo("v", "Leo", "", 9947, "Collar", "", 10, 2); assert (R()[-1]["e"], R()[-1]["n"], R()[-1]["oro"]) == (1, 22, True)
    await d.comentario("w", "Pi", "", "boy"); await d.regalo("w", "Pi", "", 1, "Otro", "", 100, 1); assert (R()[-1]["e"], R()[-1]["n"]) == (1, 110)
    d.meta = .2; await d.regalo("z", "Zoe", "", 2, "Otro", "", 5, 1); assert R()[-1]["e"] == 0 and not R()[-1]["oro"]      # no ha votado: ayuda a quien va perdiendo
    assert d.top(0)["nombre"] == "Zoe" and d.top(1)["nombre"] == "Pi"; await d.regalo("q", "Feo", "http", 5655, "Rosa", "", 1, 99); assert R()[-1]["nombre"] == "anonymous" and d.top(0)["nombre"] == "Zoe"
    d.r["sala"] = "1"; d.r["puntos"] = [4, 2]; d.nueva_sala(1); assert d.r["puntos"] == [4, 2]; d.nueva_sala(2); assert d.r["puntos"] == [0, 0]
asyncio.run(reglas()); print("todas las reglas bien")
