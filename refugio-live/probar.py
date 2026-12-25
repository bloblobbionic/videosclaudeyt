"""python probar.py: comprueba reglas, filtro, regalos y equilibrio (sin red ni voz)"""
import json, statistics
from juego import Juego, AQUI, eco
C = json.loads((AQUI / "config.json").read_text("utf-8")); n = 0
def ok(c, m):
    global n; n += 1; assert c, m
def j(**k): return Juego({**C, **k}, semilla=1)
g = j()
for t in ("quiero entrar porque tengo hambre", "Quiero entrar xq sí", "hola, quiero entrar pq me aburro", "déjame entrar porque llueve", "QUIERO ENTRAR", "kiero entrar porque si 😭"): ok(j().comentario("a", "a", "", t) == "cola", t)
for t in ("hola", "yo no quiero entrar porque huele", "quien quiere entrar", "porque quiero entrar"): ok(j().comentario("a", "a", "", t) == "otro", t)
for t in ("soy puto", "soy p.u.t.a", "soy h1jo de put4", "llamame al 612 345 678", "mira www.x.com", "me quiero suicidar", "sois unos nazis", "hay porn"): ok(j().comentario("a", "a", "", "quiero entrar porque " + t) == "filtrado", t)
for t in ("disputa con mi vecino", "calculo integrales", "soy computadora", "vengo de Moscú", "me gusta el cine", "tengo 30 años"): ok(j().comentario("a", "a", "", "quiero entrar porque " + t) == "cola", t)
ok(g.nombre("puta_123") == "superviviente" and g.nombre("lucia.89") == "lucia.89", "nombre")
ok(eco("tengo mi perro", 0) == "¿Que tienes tu perro?", "eco"); ok(eco("se me rompió la casa", 0) == "¿Que se te rompió la casa?", eco("se me rompió la casa", 0)); ok(eco("sé cocinar", 0) == "¿Que sabes cocinar?", "sé")
for i in range(6): g.comentario(f"a{i}", f"a{i}", "", "quiero entrar porque sí")
U = lambda: [x.uid for x in g.cola]
ok(g.comentario("a1", "a1", "", "quiero entrar porque sí") == "ya en cola", "doble")
g.regalo("a4", "a4", "", "Rosa", 2); ok(U() == ["a0", "a1", "a4", "a2", "a3", "a5"], U())
g.regalo("a5", "a5", "", "x", 100); g.regalo("a3", "a3", "", "x", 100); ok(U()[:2] == ["a5", "a3"], U())
ok(g.regalo("z", "z", "", "x", 100)["tipo"] == "vip", "vip sin estar en la cola"); g.comentario("z", "z", "", "quiero entrar porque sí"); ok(U()[:3] == ["a5", "a3", "z"], U())
ok(g.regalo("a0", "a0", "", "x", 298)["tipo"] == "caja" and not g.r["jefes"], "298 no llega a jefe")
for m, t in ((99, "vip"), (199, "caja"), (299, "jefe")): k = j(); [k.comentario(u, u, "", "quiero entrar porque sí") for u in "abc"]; ok(k.regalo("c", "c", "", "x", m)["tipo"] == t and (t == "jefe" or k.cola[0].uid == "c"), f"{m} cuenta como {m + 1}")
k = j(); k.regalo("s", "s", "", "x", 200); k.comentario("a", "a", "", "quiero entrar porque sí"); k.comentario("s", "s", "", "quiero entrar porque sí"); ok(k.cola[0].uid == "s", "200 = caja y primero")
from juego import orden_de
for t, v in (("Sí", "E"), ("SIIII", "E"), ("si!!", "E"), ("que entre", "E"), ("NOOO", "F"), ("no", "F"), ("fuera de aquí", "F"), ("curra", "T"), ("que curre", "T"), ("CURRO", "T"), ("a trabajar", "T"), ("👍", "E"), ("❌", "F"), ("@portero sí", "E"), ("jajaja", None), ("hola buenas", None), ("cuánto cuesta ser jefe en este directo tan divertido no", None)): ok(orden_de(t) == v, (t, orden_de(t)))
k = j(); k.regalo("7", "Ana.X", "", "x", 300); ok(k.comentario("otro_id", "ana.x", "", "sí") == "orden", "se reconoce al jefe por su usuario"); ok(k.comentario("7", "Ana.X", "", "quiero entrar porque no tengo casa") == "cola", "el jefe también puede pedir entrar")
g.nueva_sala("1"); ok(g.regalo("a0", "a0", "", "x", 299)["tipo"] == "jefe" and g.comentario("a0", "a0", "", "no") == "orden" and g.orden == "F", "jefe")
P = lambda u: type("P", (), {"uid": u}); g.regalo("b0", "b0", "", "x", 300); q = g.manda(P("q")); ok(q["uid"] == "a0" and g.manda(P("a0"))["uid"] == "b0", "por orden y no sobre sí mismo")
q["callado"] = 2; ok(g.manda(P("q"))["uid"] == "b0", "al callado no se le espera"); g.comentario("a0", "a0", "", "hola"); ok(g.manda(P("q"))["uid"] == "a0", "vuelve")
ok([g.gasta_turno(q) for _ in range(3)] == [False, False, True] and g.manda(P("q"))["uid"] == "b0", "tres turnos y pasa al siguiente")
g.regalo("b0", "b0", "", "x", 300); ok(g.manda(P("q"))["turnos"] == 6, "pagar otra vez suma"); g.nueva_sala("1"); ok(g.r["jefes"], "un corte no quita al jefe"); g.nueva_sala("2"); ok(not g.r["jefes"] and g.manda(P("q")) is None, "directo nuevo")
k = j(); k.regalo("a", "a", "", "x", 300); k.regalo("b", "b", "", "x", 300); k.pide = "a"; k.orden = None
ok(k.comentario("b", "b", "", "sí") != "orden" and k.orden is None, "no le toca a b"); ok(k.comentario("a", "a", "", "no") == "orden" and k.orden == "F", "le toca a a")
for _ in range(200): ok(g.decidir(g.siguiente(), "F")["v"] == "F", "orden")
k = j(); [k.comentario(u, u, "", "quiero entrar porque sí") for u in "abc"]; ok(k.regalo("a", "a", "", "x", 100)["tipo"] == "vip", "vip aunque ya fuera el primero")
v = k.regalo("c", "c", "", "x", 99); ok(v["tipo"] == "vip" and [q.uid for q in k.cola] == ["a", "c", "b"] and "puesto 2" in v["sub"], v)
ok(k.hablado("marta_la_del_quinto") == "marta" and k.hablado("ana_rosa") == "ana rosa", k.hablado("marta_la_del_quinto"))
k = j(); k.comentario("a", "a", "", "quiero entrar porque sí"); k.r.update(dia=7, gente=30, record=9); k.regalo("b", "b", "", "x", 300)
for m, un, t in ((1000, 1000, "galaxia"), (999, 999, "galaxia"), (2000, 1000, "galaxia"), (34999, 34999, "galaxia"), (1000, 500, "jefe"), (1500, 1, "jefe")): ok(k.regalo("c", "c", "", "x", m, un)["tipo"] == t, (m, un, t))
v = k.arrasa("c"); ok(v["caido"] and (k.r["dia"], k.r["gente"], k.r["record"], len(k.cola)) == (1, 6, 9, 1) and k.r["jefes"], "galaxia: día 1; siguen la cola, el récord y los jefes")
k = j(espera_repetir_seg=60); pide = lambda u="a": k.comentario(u, u, "", "quiero entrar porque sí")
for v in ("F", "E", "T", "M", None):
    k.ultimo.clear(); k.saldo.clear(); ok(pide() == "cola" and pide() == "ya en cola", "una sola vez en la cola"); x = k.siguiente(); k.saldo["a"] = 5; ok(pide() == "ya en cola", "ni mientras le atienden, aunque tenga pase"); k.saldo.clear()
    k.atendido(x, v); ok(pide() == ("espera" if v in ("E", "T") else "cola"), v); ok(v in ("E", "T") or pide() == "ya en cola", "vuelve una vez"); k.cola.clear()
# top 10
g = j(); [g.comentario(f"c{i}", f"c{i}", "", "quiero entrar porque sí") for i in range(40)]
a = g.regalo("c30", "c30", "", "x", 29); ok(U()[1] == "c30" and not g.cola[1].top, "29 monedas = 29 puestos, sin plaza fija en el top 10"); a = g.regalo("c39", "c39", "", "x", 30); ok(U()[9] == "c39" and a["top"], "30 monedas = puesto 10")
for u in ("c30", "c35", "c36", "c20"): g.regalo(u, u, "", "x", 30)
g.regalo("c25", "c25", "", "x", 100); g.regalo("c15", "c15", "", "x", 9); ok(U()[0] == "c25" and {"c30", "c35", "c36", "c20", "c39"} <= set(U()[:10]), U()[:12])
for i in range(3000):
    u = f"c{g.rg.randrange(40)}"; n0 = U().index(u); vip = [x.uid for x in g.cola if x.vip]; a = g.regalo(u, u, "", "x", g.rg.choice((1, 3, 10, 29, 30, 60, 100)) if i % 40 else 100); top = [x.uid for x in g.cola if x.top]
    ok(len(set(U())) == 40 and U().index(u) <= n0 and U()[:len(vip)] == vip, "nadie se pierde, nadie baja al pagar y los primeros siguen delante"); ok(len(top) > 10 or set(top) <= set(U()[:10]), "quien paga el top 10 sigue en él")
    if i % 10 == 9: x = g.siguiente(); g.atendido(x); g.comentario(x.uid, x.uid, "", "quiero entrar porque sí")
# los regalos no compran el veredicto: misma proporción con y sin VIP
def tasa(m):
    k = j(espera_repetir_seg=0); s = 0
    for i in range(3000):
        k.r["comida"] = 50; k.comentario(f"u{i}", "u", "", "quiero entrar porque me apetece mucho")
        if m: k.regalo(f"u{i}", "u", "", "x", m)
        s += k.decidir(k.siguiente())["v"] in "ET"
    return s / 3000
a, b = tasa(0), tasa(100); ok(abs(a - b) < .04, (a, b))
for k, L in g.F["avisos"].items():
    for _ in L: f = g.frase_aviso(k, "lucia_89", 2); ok("{" not in f and "89" not in f, f)
ok(g.hablado("xq_77") == "alguien" and g.hablado("Marta.lopez12") == "Marta lopez", "nombre hablado")
D = []; fr = set()
for s in range(30):
    k = Juego(C, semilla=s); ult = 0; t = 0
    for _ in range(100 * C["turnos_por_noche"]):
        d = k.decidir(k.siguiente()); fr.add(d["frase"]); ok("{" not in d["frase"] and "|" not in d["frase"] and len(d["frase"]) < 125, d["frase"])
        if k.toca_noche():
            t += 1
            if k.noche()["caido"]: D.append(t - ult); ult = t
ok(D and 12 <= statistics.mean(D) <= 28, "equilibrio")
print(f"{n} comprobaciones bien · entra el {a:.0%} · frases distintas {len(fr)} · el refugio cae cada {statistics.mean(D) if D else 0:.0f} noches (mín {min(D, default=0)}, máx {max(D, default=0)})")
