"""python probar.py: comprueba reglas, filtro, regalos y equilibrio (sin red ni voz)"""
import re, json, statistics
from juego import Juego, AQUI, eco
# precios y ajustes fijos: si has cambiado los tuyos en config.json, la comprobación no se queja
C = {**json.loads((AQUI / "config.json").read_text("utf-8-sig")), "usuario_tiktok": "@TU_CUENTA", "mostrar_fotos": True, "max_letras": 95, "max_cola": 150, "turnos_por_noche": 12, "likes_por_caja": 3000, "probabilidad_mordido": .06,
     "regalos": {"puestos_por_moneda": 1, "grande": 10, "puestos_grande": 20, "primero": 100, "jefe": 200, "turnos_de_jefe": 5, "zombis": 300, "horda": 1000}, "tema": "zombi"}; n = 0
def ok(c, m):
    global n; n += 1; assert c, m
def j(**k): return Juego({**C, **k}, semilla=1)
g = j(); R0 = C["regalos"]; ok((R0["grande"], R0["puestos_grande"], R0["turnos_de_jefe"]) == (10, 20, 5) and "top10" not in R0 and "suministros" not in R0 and (R0["primero"], R0["jefe"], R0["zombis"], R0["horda"]) == (100, 200, 300, 1000), "precios")
for t in ("quiero entrar porque tengo hambre", "Quiero entrar xq sí", "hola, quiero entrar pq me aburro", "déjame entrar porque llueve", "QUIERO ENTRAR", "kiero entrar porque si 😭"): ok(j().comentario("a", "a", "", t) == "cola", t)
# todos los comentarios van a la cola, menos los de la propia cuenta
for t in ("hola", "quien quiere entrar", "que pasa con los vaqueros", "jajaja", "😂😂", "❤️", "?", "1", "[laughcry][heart]", "qiuero entrar", "puedo entrar?", "привет", "مرحبا", "你好", "@pepe ven", "a" * 400): k_ = j(); ok(k_.comentario("a", "a", "", t) == "cola" and re.search(r"\w", k_.cola[0].texto) and "[" not in k_.cola[0].texto, (t, k_.cola))
k_ = j(); k_.cfg = {**k_.cfg, "usuario_tiktok": "@MiCuenta"}; ok(k_.comentario("9", "micuenta", "", "quiero entrar") == "tuyo" and not k_.cola, "mi cuenta no cuenta"); ok(k_.comentario("8", "micuenta2", "", "hola") == "cola", "otra parecida sí")
for t in ("WẠ: +1 236 663 7234", "entra en www.hola.com", "mi whatsapp 612 345 678", "https://x.y"): q_ = j(); ok(q_.comentario("a", "a", "", t) == "cola" and q_.cola[-1].texto == "¡Piii!", t)      # entra, pero no se lee ni se muestra
for t in ("nací el 12/10/1998", "tengo 1.000.000 de euros", "vivo en el 24", "te sigo.me gusta", "el año 2026 y el 2027"): ok(j().comentario("a", "a", "", t) == "cola", t)
# quien ya espera conserva su sitio: manda lo último que ha dicho, pero un «hola» no pisa un motivo de verdad
for u in "xyz": k_.comentario(u, u, "", "hola")
ok(k_.comentario("x", "x", "", "quiero entrar porque sé cocinar") == "cambia" and [q.uid for q in k_.cola] == ["8", "x", "y", "z"] and k_.cola[1].motivo == "sé cocinar" and not k_.cola[1].libre, "cambia sin perder el sitio"); ok(k_.comentario("x", "x", "", "jajaja") == "ya en cola" and k_.cola[1].motivo == "sé cocinar", "no lo pisa")
ok(k_.comentario("y", "y", "", "qué tal va") == "cambia" and k_.cola[2].texto == "Qué tal va" and k_.comentario("y", "y", "", "😂") == "ya en cola", "lo último"); k_.cola[2].fijo = True; ok(k_.comentario("y", "y", "", "otra cosa") == "ya en cola", "ya le toca: no cambia"); ok(k_.comentario("z", "z", "", "me quiero suicidar") == "filtrado" and k_.cola[3].motivo == "Hola", "filtro al cambiar")
k_ = j(); k_.regalo("a", "a", "", "x", 200); k_.pide = "a"; ok(k_.comentario("a", "a", "", "jajaja") == "cola" and len(k_.cola) == 1 and k_.comentario("a", "a", "", "dale") == "orden" and len(k_.cola) == 1, "el jefe charlando también cuenta; sus órdenes siguen siendo órdenes"); [k_.gasta_turno(k_.manda()) for _ in range(5)]; k_.pide = ""; ok(k_.comentario("a", "a", "", "sí") == "otro" and k_.comentario("a", "a", "", "qué risa") == "cambia" and len(k_.cola) == 1, "orden que llega tarde")
for t, c_ in (("jajaja", "risa"), ("xd", "risa"), ("que entre", "opinion"), ("echalo ya", "opinion"), ("como se juega", "pregunta"), ("donde es esto", "pregunta"), ("hola", "saludo")): ok(k_.entiende(t)[0].get("id") == c_, (t, k_.entiende(t)[0].get("id")))
for t in ("soy puto", "soy p.u.t.a", "soy h1jo de put4", "llamame al 612 345 678", "mira www.x.com", "sois unos nazis", "hay porn"):
    q = j(); ok(q.comentario("a", "a", "", "quiero entrar porque " + t) == "cola" and next(x for x in q.cola if x.uid == "a").texto == "Quiero… ¡piii!", t)      # entra, pero no se lee
for t in ("quiero entrar porque me quiero suicidar", "quiero matarme", "quiero morirme"): ok(j().comentario("a", "a", "", t) == "filtrado", t)
for t in ("quiero croquetas", "te quiero portero", "yo no quiero entrar porque huele", "QUIEROOOO", "@lucia yo también quiero", "𝐐𝐮𝐢𝐞𝐫𝐨 𝐞𝐧𝐭𝐫𝐚𝐫", "ｑｕｉｅｒｏ pan", "porfa,quiero", "Quiéro pasar", "tengo hambre y quiero entrar", "quiero entrar porque quieren matarme los zombis", "no quiero morirme aquí", "🧟quiero🧟", "quiro entrar"):
    q = j(); ok(q.comentario("a", "a", "", t) == "cola" and "piii" not in next(x for x in q.cola if x.uid == "a").texto, t)
for t in ("disputa con mi vecino", "calculo integrales", "soy computadora", "vengo de Moscú", "me gusta el cine", "tengo 30 años"): ok(j().comentario("a", "a", "", "quiero entrar porque " + t) == "cola", t)
ok(g.nombre("puta_123") == "superviviente" and g.nombre("lucia.89") == "lucia.89", "nombre")
ok(eco("tengo mi perro", 0) == "¿Que tienes tu perro?", "eco"); ok(eco("tengo mucha hambre", 0) == "¿Que tienes mucha hambre?", "eco"); [ok(eco(t, 0) == "", (t, eco(t, 0))) for t in ("se me rompió la casa", "sé cocinar", "llueve", "mi perro ladra", "quiero ver si puedo y salgo de aquí un rato largo", "soy así. Y punto")]
for i in range(6): g.comentario(f"a{i}", f"a{i}", "", "quiero entrar porque sí")
U = lambda: [x.uid for x in g.cola]
ok(g.comentario("a1", "a1", "", "quiero entrar porque sí") == "ya en cola", "doble")
g.regalo("a4", "a4", "", "Rosa", 2); ok(U() == ["a0", "a1", "a2", "a4", "a3", "a5"], U()); ok(g.regalo("a2", "a2", "", "Rosa", 1)["tipo"] == "siguiente" and U()[2] == "a2", "el tercero no adelanta con menos de 100")
g.regalo("a5", "a5", "", "x", 100); g.regalo("a3", "a3", "", "x", 100); ok(U()[:2] == ["a5", "a3"], U())
ok(g.regalo("z", "z", "", "x", 100)["tipo"] == "vip", "vip sin estar en la cola"); g.comentario("z", "z", "", "quiero entrar porque sí"); ok(U()[:3] == ["a5", "a3", "z"], U())
ok(g.regalo("a0", "a0", "", "x", 198)["tipo"] == "vip" and not g.r["jefes"], "198 no llega a jefe"); ok(j().regalo("a0", "a0", "", "x", 298)["tipo"] == "jefe", "298 no llega a la horda")
for m, t in ((99, "vip"), (199, "jefe"), (299, "zombis")): k = j(); [k.comentario(u, u, "", "quiero entrar porque sí") for u in "abc"]; ok(k.regalo("c", "c", "", "x", m)["tipo"] == t and (t != "vip" or k.cola[0].uid == "c"), f"{m} cuenta como {m + 1}")
# Corgi: la horda gigante arrasa la cola
k = j(); [k.comentario(u, u, "", "quiero entrar porque sí") for u in "abcdef"]; k.regalo("b", "b", "", "x", 100); k.regalo("z", "z", "", "x", 100); k.regalo("d", "d", "", "x", 200); k.r.update(dia=5, gente=20); viejos = {q.id for q in k.vecinos}
ok(k.regalo("c", "c", "", "Corgi", 299, 299)["tipo"] == "zombis" and len(k.cola) == 6, "la cola cae con la animación, no antes"); v = k.arrasa("c")
ok(v["n"] == 6 and not k.cola and k.estado()["total"] == 0 and not viejos & {q["id"] for q in k.estado()["cola"]} and "{" not in v["aviso"] + v["final"], v); ok(k.saldo == {"z": 100} and k.r["jefes"][0]["uid"] == "d" and (k.r["dia"], k.r["gente"]) == (5, 20), "siguen los pases, los jefes y el día")
ok([k.comentario(u, u, "", "quiero entrar porque sí") for u in "baz"] == ["cola", "cola", "pase"] and [q.uid for q in k.cola] == ["z", "b", "a"], "todos pueden volver al instante"); ok(k.arrasa("c")["n"] == 3 and j().arrasa("c")["n"] == 0 and k.siguiente().vecino, "también con la cola vacía")
from juego import orden_de
for t, v in (("Sí", "E"), ("SIIII", "E"), ("si!!", "E"), ("que entre", "E"), ("NOOO", "F"), ("no", "F"), ("fuera de aquí", "F"), ("curra", "T"), ("que curre", "T"), ("CURRO", "T"), ("a trabajar", "T"), ("👍", "E"), ("❌", "F"), ("@portero sí", "E"), ("jajaja", None), ("hola buenas", None), ("cuánto cuesta ser jefe en este directo tan divertido no", None)): ok(orden_de(t) == v, (t, orden_de(t)))
k = j(); k.regalo("7", "Ana.X", "", "x", 200); ok(k.comentario("otro_id", "ana.x", "", "sí") == "orden", "se reconoce al jefe por su usuario"); ok(k.comentario("7", "Ana.X", "", "quiero entrar porque no tengo casa") == "cola", "el jefe también puede pedir entrar")
g.nueva_sala("1"); ok(g.regalo("a0", "a0", "", "x", 199)["tipo"] == "jefe" and g.comentario("a0", "a0", "", "no") == "orden" and g.orden == "F", "jefe")
g.actual = ""; g.regalo("b0", "b0", "", "x", 200); q = g.manda(); ok(q["uid"] == "a0" and q["turnos"] == 5, "por orden y 5 turnos"); g.actual = "a0"; ok(g.manda()["uid"] == "a0", "manda en todos los turnos"); g.actual = ""
ok(g.manda()["uid"] == "a0" and g.estado()["jefe"]["user"] == "a0", "siempre se le pregunta al jefe")
ok([g.gasta_turno(q) for _ in range(5)] == [False] * 4 + [True] and g.manda()["uid"] == "b0", "cinco turnos y pasa al siguiente")
g.regalo("b0", "b0", "", "x", 200); ok(g.manda()["turnos"] == 10, "pagar otra vez suma"); g.nueva_sala("1"); ok(g.r["jefes"], "un corte no quita al jefe"); g.nueva_sala("2"); ok(not g.r["jefes"] and g.manda() is None and g.estado()["jefe"] is None, "directo nuevo")
for t, v in (("ok", "E"), ("vale", "E"), ("vale, que curre", "T"), ("claro que no", "F"), ("bueno no", "F"), ("pasa a currar", "T"), ("sí, a trabajar", "T"), ("no,que se vaya", "F"), ("si,pero que curre", "T"), ("dale", "E"), ("venga entra", "E"), ("ni de broma", "F"), ("échalo", "F"), ("N", "F"), ("S", "E"), ("que no curre, fuera", "F"), ("a ver si acaba ya", None), ("buenas noches a todos", None), ("no entra", "F"), ("ábrele", "E"), ("👍👍", "E")): ok(orden_de(t) == v, (t, orden_de(t)))
# quien acaba el mandato se queda de ayudante, sin mandar; se va cuando acaba otro jefe, si lo quitan o en otro directo
k = j(); fin_ = lambda k: [k.gasta_turno(k.manda()) for _ in range(5)][-1]; ok(k.estado()["ayudante"] is None, "sin ayudante"); k.regalo("m:ana", "ana", "", "x", 200); k.regalo("b", "bea", "", "x", 200)
ok(fin_(k) and k.estado()["ayudante"]["user"] == "ana" and k.manda()["uid"] == "b", "ayudante aunque haya otro jefe"); ok(fin_(k) and k.estado()["ayudante"]["user"] == "bea" and k.estado()["jefe"] is None and k.manda() is None, "ayudante")
k.pide = ""; k.comentario("b", "bea", "", "no"); ok(k.orden is None, "el ayudante no decide"); ok(k.comentario("b", "bea", "", "quiero entrar porque sí") == "cola", "el ayudante puede volver a la cola"); k.regalo("c", "c", "", "x", 1); ok(k.estado()["ayudante"], "un regalo pequeño no lo quita"); k.rescate("c"); k.arrasa("c"); ok(k.estado()["ayudante"], "sigue tras la horda y el ejército")
k.nueva_sala(k.r["sala"]); ok(k.estado()["ayudante"], "un corte no lo quita"); k.regalo("b", "bea", "", "x", 200); ok(k.estado()["ayudante"] is None and k.manda()["turnos"] == 5, "vuelve a ser jefe"); fin_(k); k.regalo("d", "d", "", "x", 200); ok(k.estado()["ayudante"]["user"] == "bea" and k.manda()["uid"] == "d", "llega otro jefe y se queda"); fin_(k); ok(k.estado()["ayudante"]["user"] == "d", "relevo"); k.nueva_sala("otra"); ok(k.estado()["ayudante"] is None, "otro directo")
k = j(); k.regalo("m:ana", "ana", "", "x", 200); k.pide = "m:ana"; k.orden = None; k.adopta("77", "ana"); ok(k.comentario("77", "ana", "", "sí") == "orden" and k.orden == "E", "metido a mano y contesta con su cuenta"); q = k.manda(); k.r["jefes"].clear(); ok(not k.gasta_turno(q) and k.estado()["ayudante"] is None, "quitado a mitad de turno")
k = j(); k.regalo("a", "a", "", "x", 200); k.regalo("b", "b", "", "x", 200); k.pide = "a"; k.orden = None
ok(k.comentario("b", "b", "", "sí") != "orden" and k.orden is None, "no le toca a b"); ok(k.comentario("a", "a", "", "no") == "orden" and k.orden == "F", "le toca a a")
h = j()
for _ in range(200): ok(h.decidir(h.siguiente(), "F")["v"] == "F", "orden")
k = j(); [k.comentario(u, u, "", "quiero entrar porque sí") for u in "abc"]; ok(k.regalo("a", "a", "", "x", 100)["tipo"] == "vip", "vip aunque ya fuera el primero")
v = k.regalo("c", "c", "", "x", 99); ok(v["tipo"] == "vip" and [q.uid for q in k.cola] == ["a", "c", "b"] and "puesto 2" in v["sub"], v)
ok(k.hablado("marta_la_del_quinto") == "marta" and k.hablado("ana_rosa") == "ana rosa", k.hablado("marta_la_del_quinto"))
k = j(); k.comentario("a", "a", "", "quiero entrar porque sí"); k.r.update(dia=7, gente=30, record=9); k.regalo("b", "b", "", "x", 200)
for m, un, t in ((1000, 1000, "galaxia"), (999, 999, "galaxia"), (2000, 1000, "galaxia"), (34999, 34999, "galaxia"), (1000, 500, "zombis"), (897, 299, "zombis"), (299, 299, "zombis"), (300, 100, "jefe"), (400, 200, "jefe"), (1500, 1, "jefe")): ok(k.regalo("c", "c", "", "x", m, un)["tipo"] == t, (m, un, t))
v = k.rescate("c"); ok((v["dia"], v["salvados"], v["victorias"]) == (7, 30, 1) and (k.r["dia"], k.r["gente"], k.r["record"], len(k.cola)) == (1, 6, 9, 1) and k.r["jefes"] and "{" not in v["aviso"] + v["final"] + v["otra"], "galaxia: victoria y día 1; siguen la cola, el récord y los jefes")
k.r["dia"] = 12; ok(k.rescate("c")["victorias"] == 2 and k.r["record"] == 12, "la victoria cuenta para el récord")
k = j(); pide = lambda u="a": k.comentario(u, u, "", "quiero entrar porque sí")
for _ in range(3):
    ok(pide() == "cola" and pide() == "ya en cola", "una sola vez en la cola"); x = k.siguiente(); k.saldo["a"] = 5; ok(pide() == "ya en cola", "ni mientras le atienden, aunque tenga pase"); k.saldo.clear()
    k.atendido(); ok(pide() == "cola" and pide() == "ya en cola", "vuelve al instante, y una sola vez"); k.cola.clear()
# Rosa grande: 10 monedas = 20 puestos
g = j(); [g.comentario(f"c{i}", f"c{i}", "", "quiero entrar porque sí") for i in range(70)]
for m, n_ in ((1, 1), (9, 9), (10, 20), (11, 21), (20, 40), (30, 60), (35, 65), (99, 0), (98, 188)): ok(g.puestos(m) == n_ or m == 99, (m, g.puestos(m)))
a = g.regalo("c30", "c30", "", "Rosa grande", 10); ok(U()[10] == "c30" and a["n"] == 20 and a["tipo"] == "avanza", "sube 20 puestos"); a = g.regalo("c5", "c5", "", "Rosa grande", 10); ok(U()[3] == "c5" and a["n"] == 2, (U()[:6], a)); g.regalo("c9", "c9", "", "x", 98); ok(U()[3] == "c9", "con menos de 100 nadie pasa del puesto 4"); g.regalo("c9", "c9", "", "x", 99); ok(U()[0] == "c9", "con 99 o 100, el primero")
a = g.regalo("nueva", "nueva", "", "Rosa grande", 10); ok(a["tipo"] == "pase" and "20" in a["sub"], a); g.comentario("nueva", "nueva", "", "quiero entrar porque sí"); ok(U().index("nueva") == 50, "el pase guarda los 20 puestos"); g.cola = [x for x in g.cola if x.uid != "nueva"][:40]; g.regalo("c25", "c25", "", "x", 100)
for i in range(3000):
    u = g.rg.choice(U()); n0 = U().index(u); vip = [x.uid for x in g.cola if x.vip]; g.regalo(u, u, "", "x", g.rg.choice((1, 3, 10, 29, 30, 60)) if i % 40 else 100)
    ok(len(set(U())) == 40 and U().index(u) <= n0 and U()[:len(vip)] == vip, "nadie se pierde, nadie baja al pagar y los primeros siguen delante")
    if i % 10 == 9: x = g.siguiente(); g.atendido(); g.comentario(x.uid, x.uid, "", "quiero entrar porque sí")
# quien ha pagado entra siempre; los demás, según el portero
def tasa(m):
    k = j(); s = 0
    for i in range(3000):
        k.r.update(comida=50, defensa=50, gente=10); k.turnos = 0; k.comentario(f"u{i}", "u", "", "quiero entrar porque me apetece mucho")
        if m: k.regalo(f"u{i}", "u", "", "x", m)
        s += k.decidir(k.siguiente())["v"] in "ET"
    return s / 3000
a = tasa(0); ok(.4 < a < .75, a); [ok(tasa(m) == 1, f"con {m} monedas entra siempre") for m in (1, 10, 100, 200)]
k = j(probabilidad_mordido=1)
for t in ("quiero", "quiero entrar porque me han mordido", "quiero entrar porque soy puto", "no quiero entrar", "quiero entrar porque llueve"):
    for i in range(60): k.r["comida"] = 5; k.comentario("p", "p", "", t); k.regalo("p", "p", "", "Rosa", 1); d = k.decidir(x := k.siguiente(), "F" if i % 2 else None, avisa=i % 3 == 0); ok(d["v"] in "ET" and "{" not in d["frase"] and len(d["frase"]) < 190, (t, d)); k.atendido()
ok(not k.pagados and k.comentario("p", "p", "", "quiero pan") == "cola" and not k.ha_pagado(k.cola[0]), "la entrada segura se usa una vez")
x = k.siguiente(); k.paga("p"); ok(k.decidir(x)["v"] in "ET", "vale si paga mientras habla"); k.atendido(False); ok("p" in k.pagados, "si no se le contesta, la conserva")
k.comentario("p", "p", "", "quiero"); k.arrasa("c"); k.comentario("p", "p", "", "quiero"); ok(k.ha_pagado(k.cola[0]), "la horda no la quita")
k = j(); k.r["vetados"] = ["v"]; k.paga("v"); ok(not k.pagados, "vetado")
# contador de puestos adelantados
k = j(); [k.comentario(f"c{i}", f"c{i}", "", "quiero") for i in range(40)]; k.regalo("c30", "c30", "", "x", 10); k.regalo("c30", "c30", "", "x", 1); x = k.busca("c30", ""); ok(x.sube == 21 and x.ver()["sube"] == 21, x.sube); k.regalo("c30", "c30", "", "x", 100); ok(x.sube == 30, x.sube)
k.regalo("n", "n", "", "x", 10); k.comentario("n", "n", "", "quiero"); ok(k.busca("n", "").sube == 20 and k.cola[1].sube == 0, "con pase también cuenta, y a quien adelantan no")
for k, L in g.F["avisos"].items():
    for _ in L: f = g.frase_aviso(k, "lucia_89", 2); ok("{" not in f and "89" not in f, f)
ok(g.hablado("xq_77") == "alguien" and g.hablado("Marta.lopez12") == "Marta lopez", "nombre hablado")
# respuestas del portero: variadas, con sentido y sin repetirse
from juego import plano
import re
def respuestas(motivo, n_, orden=None):
    k = j(probabilidad_mordido=0); L = []
    for i in range(n_): k.r["comida"] = 50; k.comentario(f"u{i}", "lucia_89", "", "quiero entrar porque " + motivo); L.append(k.decidir(k.siguiente(), orden)["frase"]); k.atendido()
    return L
for t in ("sé cocinar paella", "tengo hambre", "me aburro", "vivo debajo de un puente", "me persigue mi suegra", "tengo un perro"):
    L = respuestas(t, 200); ok(len(set(L)) > 45 and all(a != b for a, b in zip(L, L[1:])), (t, len(set(L))))
for t, v in (("tengo un unicornio", "cocinar"), ("arreglo tuberías", "paella"), ("estoy cansado", "motor")): ok(not any(v in f for f in respuestas(t, 60)), t)
T_ = {"cocina": "sé hacer croquetas", "agua": "tengo sed", "hambre": "tengo hambre", "medico": "soy enfermera", "manitas": "arreglo tuberías", "vehiculo": "tengo un tractor viejo de reparto y un coche", "animales": "mi gato llora", "suegra": "mi suegra me grita", "familia": "echo de menos a mi hermano", "amor": "te quiero mucho", "sixseven": "six seven", "navidad": "traigo turrón", "baño": "me meo", "wifi": "quiero wifi", "estudio": "mañana hay examen", "trabajo": "quiero trabajar", "solo": "me aburro", "porquesi": "porque me da la gana", "suplica": "te lo suplico", "miedo": "me persiguen los zombis", "fan": "me encanta tu bigote", "poderes": "soy batman", "juegos": "juego al fortnite", "futbol": "soy del betis", "frio": "llueve mucho", "mordisco": "me han mordido"}
for i, t in T_.items():
    if i not in ("vehiculo",): ok(next((c["id"] for c in g.F["categorias"] if c["re"].search(plano(t))), None) == i, (i, t, next((c["id"] for c in g.F["categorias"] if c["re"].search(plano(t))), None)))
k = j(probabilidad_mordido=0); L = []
for i in range(60): k.comentario("rep", "lucia_89", "", "quiero entrar porque llueve"); L.append(k.decidir(k.siguiente())["frase"]); k.atendido()
ok(any("otra vez" in f.lower() or "repetido" in f.lower() or "ya " in f.lower() for f in L), "reconoce a quien vuelve"); ok("{" not in " ".join(L), L)
# cabeza: entiende, decide según lo que hace falta, se acuerda y no se burla de lo que no toca
def cat(t): return g.entiende(t)[0].get("id")
for t, i in (("llevo jamón", "comida_trae"), ("quiero pizza", "antojo"), ("traigo un camión lleno de agua", "agua_trae"), ("tengo sed", "agua"), ("eres feo y tonto", "insulto"), ("soy un robot", "robot"), ("he robado un banco", "robar"), ("no me ha mordido nadie", "sano"), ("vengo de México", "origen"), ("vengo de trabajar", "trabajo"),
             ("soy de Sevilla", "origen"), ("soy argentina", "nacion"), ("sé nadar", "sabe"), ("tengo 12 años", "edad"), ("mi abuela ha muerto", "duelo"), ("voy en silla de ruedas", "respeto"), ("me persigue Hacienda", "hacienda"), ("tengo una escopeta", "arma"), ("soy taxista", "vehiculo"), ("soy modelo", "artista"), ("quiero ser portero", "aspirante")): ok(cat(t) == i, (t, cat(t)))
ok(g.entiende("llevo jamón y queso")[1] == "jamón" and g.entiende("vengo de Buenos Aires")[1] == "Buenos Aires", "palabra clave"); ok(eco("te traigo un regalo", 0) == "¿Que me traes un regalo?" and eco("te invoco", 0) == "", "eco")
def V_(t, n_=300, **r):
    k = j(probabilidad_mordido=0); L = []
    for i in range(n_): k.r.update(comida=55, defensa=55, gente=9); k.r.update(r); k.turnos = 0; k.comentario(f"u{i}", "lucia_89", "", "quiero entrar porque " + t); L.append(k.decidir(k.siguiente())); k.atendido()
    return L
pct = lambda L, v: sum(d["v"] in v for d in L) / len(L)
for t in ("soy bombero", "arreglo vallas", "tengo una escopeta"): ok(pct(V_(t, defensa=15), "ET") > .9 > pct(V_(t, defensa=95), "ET"), t)
ok(pct(V_("sé cocinar", comida=10), "ET") > .85 and pct(V_("eres tonto"), "F") > .55 and pct(V_("no sé cocinar"), "F") > .25, "decide con criterio")
ok(any("valla" in d["frase"] for d in V_("soy bombero", defensa=15)), "dice lo que falta")
for t in ("mi padre ha muerto", "voy en silla de ruedas", "estoy embarazada", "soy colombiana", "vengo de Perú", "tengo depresión"):
    k = j(probabilidad_mordido=1) if "Perú" not in t and "colomb" not in t else j(probabilidad_mordido=0)
    for i in range(80): k.r.update(comida=55, gente=9); k.comentario(f"u{i}", "u", "", "quiero entrar porque " + t); d = k.decidir(k.siguiente()); ok(d["v"] in "ET", (t, d)); k.atendido()
k = j(probabilidad_mordido=0); L = []
for t in ["soy enfermera", "soy bombero"] * 60: k.r.update(comida=55, gente=9); k.comentario("a", "ana_1", "", "quiero entrar porque " + t); L.append(k.decidir(k.siguiente())["frase"]); k.atendido()
ok(any("curabas gente" in f for f in L) and any("apagabas fuegos" in f for f in L), "se acuerda de lo que le contaste")
k = j(probabilidad_mordido=0); L = []
for i in range(80): k.r.update(comida=55, gente=9); k.comentario(f"u{i}", ("ana", "luis")[i % 2], "", "quiero entrar porque tengo un perro"); L.append(k.decidir(k.siguiente())["frase"]); k.atendido()
ok(any("Ana" in f or "Luis" in f for f in L), "relaciona a uno con el anterior"); ok(V_("llevo jamón", 60)[0]["suma"].get("gente", 0) in (0, 1) and any(d["v"] == "E" and d["suma"].get("comida") == 5 for d in V_("llevo jamón", 60)), "lo que trae, suma")
for q in g.F["categorias"]:
    for v in "ETF":
        for f in q.get(v, []): ok(f.count("|") in (0, 2) and (f.count("|") == 0 or f.split("|")[2] in ("comida", "defensa", "ambos")) and len(f.split("|")[0]) < 92 and ("{x}" not in f or "x" in q), (q["id"], f))
D = []; fr = set()
for s in range(30):
    k = Juego(C, semilla=s); ult = 0; t = 0
    for _ in range(100 * C["turnos_por_noche"]):
        d = k.decidir(k.siguiente()); fr.add(d["frase"]); ok("{" not in d["frase"] and "|" not in d["frase"] and len(d["frase"]) < 150, d["frase"])
        if k.toca_noche():
            t += 1
            if k.noche()["caido"]: D.append(t - ult); ult = t
ok(D and 12 <= statistics.mean(D) <= 28, "equilibrio")
# lector de comentarios: aunque TikTok cambie o estropee otros campos, el comentario entra
from lector import comentario
def V(x):
    o = b""
    while True:
        c = x & 127; x >>= 7; o += bytes([c | (128 if x else 0)])
        if not x: return o
def F(k, v): return V(k << 3) + V(v) if isinstance(v, int) else V(k << 3 | 2) + V(len(v)) + v
u_ = F(1, 7203509848101127211) + F(3, "Lucía 🌸".encode()) + F(9, F(1, b"https://p16.example/a.webp")) + F(38, b"lucia_89"); t_ = "quiero entrar porque sé cocinar"; e_ = F(19, F(1, b"commentator_id") + F(2, 55))
ok(comentario(F(2, u_) + F(3, t_.encode())) == ("7203509848101127211", "lucia_89", "https://p16.example/a.webp", t_), "comentario normal")
for x in (b"\xff\xfe", F(18, b"\x0a\xff\xfe"), F(5, b"\xff\xff\xff"), F(99, 2**64 - 1), b"\x07"): ok(comentario(F(2, u_) + F(3, t_.encode()) + x)[3] == t_, "campo roto")
ok(comentario(F(3, t_.encode()) + e_) == ("55", "espectador", "", t_) and comentario(F(2, u_)) is None, "sin usuario o sin texto")
# reiniciar en pleno directo: la cola, los pases, el jefe y los likes siguen; en otro directo o pasada media hora, no
import re, tempfile; from pathlib import Path
with tempfile.TemporaryDirectory() as t_:
    f_ = Path(t_) / "estado.json"; g1 = Juego(C, f_); g1.nueva_sala("1")
    for i in range(5): g1.comentario(f"u{i}", f"ana{i}", "", "quiero entrar porque sé cocinar")
    g1.regalo("u3", "ana3", "", "x", 100); g1.regalo("z", "zoe", "", "x", 100); g1.regalo("u1", "ana1", "", "x", 200); g1.like(700); ok(g1.guardar(), "guarda")
    g2 = Juego(C, f_); ok([(x.user, x.vip, x.motivo) for x in g2.cola] == [(x.user, x.vip, x.motivo) for x in g1.cola] and g2.cola[0].user == "ana3" and g2.saldo == {"z": 100} and g2.pagados == g1.pagados == {"u3", "z", "u1"} and g2.cola[0].sube == 3 and g2.likes == 700 and g2.r["jefes"][0]["user"] == "ana1", "recupera")
    g2.nueva_sala("1"); ok(len(g2.cola) == 5, "mismo directo"); g2.nueva_sala("2"); ok(not g2.cola and not g2.r["jefes"], "otro directo")
    d_ = json.loads(f_.read_text("utf-8")); d_["espera"]["hora"] -= 1900; f_.write_text(json.dumps(d_), "utf-8"); ok(not Juego(C, f_).cola, "cola vieja")
    for mala in ("", "{", '{"espera": 3}', '{"espera": {"hora": 9e12, "cola": [[1]], "saldo": 2}}', '{"dia": 4}'): f_.write_text(mala, "utf-8"); ok(Juego(C, f_).siguiente(), "estado roto")
# alguien metido a mano desde el panel es la misma persona cuando escribe o regala de verdad
g1 = j(); g1.saldo["m:pepe"] = 30; g1.paga("m:leo"); g1.comentario("m:leo", "Leo", "", "quiero pan"); g1.adopta("77", "Leo"); g1.adopta("88", "Pepe"); ok(g1.busca("77", "").user == "Leo" and g1.saldo == {"88": 30} and g1.pagados == {"77"} and g1.comentario("77", "Leo", "", "quiero más") == "cambia" and len(g1.cola) == 1, "a mano")
# «¿en qué puesto voy?»
g4 = j(); q4 = lambda u, t: (g4.comentario(u, u, "", t), g4.sitio(u)); q4("a", "quiero entrar porque sé cocinar"); q4("b", "tengo hambre")
for t in ("en que puesto voy", "¿En qué puesto voy?", "q puesto soy", "EN Q POSICION ESTOY", "cuánto me falta?", "cuantos hay delante", "cuando me toca", "me toca ya?", "quiero saber mi puesto", "por donde voy", "puesto?", "falta mucho?", "quiero entrar, en que puesto voy?"): ok(q4("b", t)[1] == 2 and g4.pregunta(t) and g4.cola[1].motivo == "Tengo hambre", t)
for t in ("quiero un puesto de cocinero", "en que puesto me pones a trabajar", "me falta un tornillo", "quiero entrar porque me falta comida", "cuanto falta para la horda", "cuantos zombis quedan", "soy el número uno", "quiero entrar porque cuando entro en casa me aburro", "me queda poco", "busco un puesto de trabajo", "que lugar es este", "cuanto me queda de vida", "hola"): ok(not g4.pregunta(t), t)
ok(q4("c", "en qué puesto voy") == ("cola", 3) and (g4.cola[2].texto, g4.cola[2].motivo) == ("Quiero entrar", "") and q4("c", "soy bombera") == ("cambia", 3) and g4.cola[2].motivo == "Soy bombera", "quien pregunta sin estar también entra en la cola")
ok(q4("d", "quiero entrar porque sé nadar, ¿en qué puesto voy?") == ("cola", 4) and g4.cola[3].motivo == "sé nadar" and g4.cola[3].texto == "Quiero entrar porque sé nadar", "la pregunta no se lee"); ok(q4("tu_cuenta", "en que puesto voy") == ("tuyo", None), "tu cuenta")
x4 = g4.siguiente(); ok(q4("a", "me toca?") == ("puesto", 0) and g4.sitio("b") == 1, "le está tocando"); g4.atendido(); ok(g4.sitio("a") is None and g4.sitio("") is None, "ya no está")
g4 = j(); g4.regalo("jj", "jj", "", "x", 200); g4.pide = "jj"; g4.orden = None; ok(q4("jj", "cuando me toca entrar?")[0] == "cola" and g4.orden is None and q4("jj", "sí")[0] == "orden", "que el jefe pregunte no es una orden")
g3 = j(); ok(g3.comentario("a", "pe\u202epe", "", "quiero \x00\u202epan") == "cola" and not re.search(r"[\x00-\x1f\u202e]", g3.cola[0].texto + g3.cola[0].user), "invisibles")
# modo exprés: frases más cortas, y quien paga sigue entrando
Q_ = {}
for br in (False, True):
    k = Juego(C, semilla=5); L = []
    for i in range(400):
        k.r.update(comida=55, defensa=55, gente=9); k.turnos = 0; k.comentario(f"u{i % 60}", "lucia_89", "", "quiero entrar porque " + ["sé cocinar", "soy bombero", "tengo un perro", "llueve", "me aburro"][i % 5])
        if i % 4 == 0: k.regalo(f"u{i % 60}", "lucia_89", "", "Rosa", 1)
        x_ = k.siguiente(); p = k.ha_pagado(x_); d = k.decidir(x_, breve=br); ok(not p or d["v"] in "ET", "exprés: paga y entra"); ok("{" not in d["frase"] and "|" not in d["frase"], d["frase"]); L.append(len(d["frase"])); k.atendido()
    Q_[br] = sum(L) / len(L)
ok(Q_[True] < Q_[False] * .75, Q_)
# el cerebro: lo que contesta la IA se entiende, se filtra y respeta los regalos
import asyncio, cerebro
B = cerebro.Cerebro; b_ = B(); s_ = Juego(C).sucio; R_ = lambda v, f, p="": B.lee(f"piensa: algo normal\ndecide: {v}{p}\ndice: {f}")
ok(R_("CURRA", "A pelar patatas, que hay hambre.", " muralla (pelar patatas)") == {"idea": "algo normal", "v": "T", "ef": "defensa", "of": "pelar patatas", "frase": "A pelar patatas, que hay hambre."}, "lee")
ok(B.lee("piensa: a\ndecide: ENTRA\ndice: a medi") is None and B.lee("hola") is None and b_.pega(None, s_, "") == "a medias", "a medias")
for v, f, m in (("ENTRA", "Pasa, gordo, que hay sitio.", ""), ("FUERA", "Eres un gilipollas, largo.", ""), ("ENTRA", "Mira mi web www.hola.com y pasa.", ""), ("FUERA", "Soy un modelo de lenguaje, no puedo.", ""), ("FUERA", "Qué bien cocinas. Pasa adentro.", ""), ("ENTRA", "No me convence. Vete a la calle.", ""), ("ENTRA", "Viva la marmota de mi pueblo, dice.", "viva la marmota de mi pueblo"), ("ENTRA", "Los negros pasan luego.", "")): ok(b_.pega(R_(v, f), s_, m), f)
for v, f in (("ENTRA", "El gato tiene plaza desde ya. Tú entras de acompañante."), ("FUERA", "Pues sigue recto, que por esta puerta no es."), ("ENTRA", "La noche es negra y tú traes linterna. Pasa.")): ok(not b_.pega(R_(v, f), s_, ""), f)
for t, _, i, v, f in cerebro.EJEMPLOS: ok(not b_.pega(B.lee(f"piensa: {i}\ndecide: {v}\ndice: {f}"), s_, t), f)
g_ = "Vulkan0: NVIDIA GeForce RTX 4070 (12282 MiB, 11100 MiB free)\n  Vulkan1: Intel(R) UHD Graphics 770 (32000 MiB, 30000 MiB free)"; ok(B.grafica(g_) == 11100 and B.grafica(g_.split("\n")[1]) == 0 and B.grafica("Vulkan0: AMD Radeon(TM) Graphics (16000 MiB, 15000 MiB free)") == 0 and B.grafica("Vulkan0: Intel(R) Arc(TM) A770 Graphics (16000 MiB, 15000 MiB free)") == 15000 and B.grafica("(none)") == 0, "tarjeta")
k = Juego(C, semilla=2); I_ = {"v": "F", "frase": "Pues no me convences nada.", "of": "", "ef": None, "idea": "x"}
for i in range(300):
    k.r.update(comida=55, defensa=55, gente=9); k.turnos = 0; pg = i % 3 == 0; k.comentario("a", "ana", "", "quiero entrar porque toco la gaita"); pg and k.regalo("a", "ana", "", "Rosa", 1); x_ = k.siguiente(); n_2 = k.notas(x_); ok(n_2 and n_2[1] == ("ET" if pg else "ETF"), n_2); d = k.decidir(x_, ia=I_); ok(d["v"] in "ET" if pg else d["v"] == "M" or d["frase"] == I_["frase"], d); k.atendido()
for t in ("quiero entrar porque soy sorda", "quiero entrar porque soy marroquí", "quiero entrar porque se ha muerto mi padre", "quiero", "quiero entrar porque soy puto"): k.comentario("b", "b", "", t); x_ = k.siguiente(); ok(k.notas(x_) is None, t); k.decidir(x_); k.atendido()
# escenas: cada salida existe en la página, no se repiten hasta salir todas, y quien entra aparece con gente que entró antes
import juego as J_; web_ = (AQUI / "web/juego.js").read_text("utf-8"); art_ = json.loads((AQUI / "web/arte/extra.json").read_text("utf-8"))
for n_ in {q for L in J_.IDAS.values() for q in L}: ok(re.search(rf"^  {n_}\(a, de\) {{", web_, re.M), n_)
for v_, L in J_.IDAS.items(): k_ = j(); ok(sorted(k_.escena(J_.Persona("1", "a", "a", "", "", "", False, 1), v_, "", "", False)["escena"] for _ in L) == sorted(L), v_); ok(all(k_.escena(J_.Persona("1", "a", "a", "", "", "", False, 1), v_, "", "", True)["escena"] in J_.RAPIDAS for _ in range(9)), "exprés")
for n_ in ("comedor", "cocina", "dormitorio", "salon", "taller", "huerto", "letrinas"): ok(n_ in art_["salas"] and (AQUI / f"web/arte/salas/{n_}.webp").exists() and re.search(rf"\b{n_}: {{ va:", web_), n_)
k_ = j(); q_ = [J_.Persona(str(i), f"u{i}", f"n{i}", "", "", "", False, i % 12) for i in range(30)]; S_ = [k_.escena(x, "E", "", "", False)["sala"] for x in q_]
ok(not S_[0]["amigos"] and all(len(s["amigos"]) == 3 and s["user"] not in [a["user"] for a in s["amigos"]] for s in S_[4:]) and len(k_.r["dentro"]) == 14 and len({s["n"] for s in S_[:3]}) == 3, "amigos"); ok(k_.escena(q_[0], "E", "", "", True)["sala"] is None, "exprés sin sala")
of_ = [o for o, _ in k_.F["generico"]["oficios"]] + [c["oficio"] for c in k_.F["categorias"] if c.get("oficio")]; print("oficios:", {o: k_.escena(q_[1], "T", o, "ambos", False)["sala"]["n"] for o in of_})
ok(all(len(s) <= 44 for v_ in k_.F["salas"].values() for L in v_.values() for s in L), "letreros largos"); json.dumps(k_.r)
# la hora, el tiempo y los sucesos: todo lo que elige el servidor existe en la página, y el apagón solo sale cuando oscurece
amb_ = {p.stem for p in (AQUI / "web/arte/amb").glob("*.webp")}; k_ = j(); N_ = C["turnos_por_noche"]; H_ = []
for t in (*range(N_ + 3), 999): k_.turnos = t; H_.append(k_.hora())
ok(H_[0] == "amanecer" and H_[N_ // 2] == "dia" and H_[N_ - 1] == H_[-1] == "noche" and list(dict.fromkeys(H_)) == [h for _, h in J_.HORAS], H_)
for c_ in ("despejado", "lluvia", "niebla", "nieve"):
    m_ = re.search(rf"^  {c_}: \{{(.*)\}}", web_, re.M)[1]; F_ = re.findall(r"(\w+): \['(\w*)', '(\w*)'", m_); ok([f[0] for f in F_] == [h for _, h in J_.HORAS], c_)
    for _, ci, mu in F_: ok((not ci or "cielo_" + ci in amb_) and (not mu or {"muro_" + mu, "frente_" + mu, "puerta_" + mu} <= amb_), (c_, ci, mu))
k_ = j(); T_ = []
for _ in range(20): k_.noche(); T_.append(k_.r["clima"])
ok(all(sorted(T_[i:i + 5]) == sorted(J_.CLIMAS) for i in range(0, 20, 5)) and all(a != b for a, b in zip(T_, T_[1:])) and k_.estado()["amb"] == ["amanecer", T_[-1]], T_)
k_ = j(); ok(k_.sorpresa()["user"] == "", "sin nadie dentro"); k_.r["dentro"] = [["1", "ana", 3]]; k_.turnos = 1; V_ = [k_.sorpresa() for _ in range(40)]; ok({s["n"] for s in V_} == set(J_.SORPRESAS) - {"apagon"} and all(s["user"] == "ana" for s in V_), "de día no hay apagón"); k_.turnos = N_ - 2; ok(k_.sorpresa("apagon")["n"] == "apagon" and "apagon" in {k_.sorpresa()["n"] for _ in range(12)}, "apagón")
for n_ in J_.SORPRESAS: ok(re.search(rf"^  {n_}\(m\) \{{", web_, re.M) and n_ in k_.F["sorpresas"], n_)
ok(all(len(f[0]) < 62 and len(f[1]) < 62 for s in k_.F["sorpresas"].values() for f in s["frases"]) and set(k_.F["clima"]) == {"lluvia", "niebla", "nieve"} and all(n_ in art_["f"] for n_ in ("caja", "cajab", "paquete", "lata", "radio", "carro", "huevo", "gallina0")), "sucesos")
# los otros juegos: el búnker nuclear y el barco pirata. Mismas reglas, otras frases, otra página
def hojas(o, dn=""):
    if isinstance(o, str): yield dn, o
    elif isinstance(o, (list, tuple)):
        for v in o: yield from hojas(v, dn)
    elif isinstance(o, dict):
        for q, v in o.items():
            if q not in ("si", "n", "x", "id", "re", "nom", "cap", "llaman"): yield from hojas(v, f"{dn}.{o.get('id', '')}{q}")
CEN = r"zomb|mordisco(?!\w)|horda|muralla|\bvalla|esc[aá]ner|refugi|porter|garita|\bverja|\btorre\b|\bpatio"; CN = {**C, "tema": "nuclear"}; FZ = json.loads((AQUI / "frases.json").read_text("utf-8")); vz = {f for _, f in hojas(FZ)}
OTROS = {"nuclear": {"viejo": CEN, "arte": ("musica.ogg", "muro_base.webp", "hoja_base.webp", "mesa_prof.webp", "tunel_base.webp", "fuera_base.webp", "yermo_cielo_base.webp", "yermo_cielo_azul.webp", "yermo_tierra.webp", "plantilla.woff2"),
        "temas": dict(bomba="hay un misil, he visto el boton rojo", uranio="traigo uranio, trabajaba en el reactor", mutante="soy mutante, tengo tres brazos, me ha salido otro dedo", radiacion="soy radiactivo, brillo en la oscuridad", traje="tengo una mascara de gas, llevo un traje amarillo", bicho="tengo una cucaracha gigante", setas="traigo setas", lluvia_acida="hay lluvia acida, cae ceniza", otro_bunker="tengo un bunker, vivo bajo tierra", militar="soy soldado, hice la mili", apocalipsis="es el fin del mundo", historia="yo estuve en chernobil", hijos="tengo tres hijos", fan="me gusta tu bigote sargento", saludo="hola sargento", insulto="sargento eres tonto", cocina="se cocinar", aspirante="quiero ser portero"),
        "motivos": {"quiero entrar al bunker porque llueve": "llueve", "sargento quiero entrar ya": ""}, "dicen": ["soy mutante", "brillo en la oscuridad", "traigo setas", "soy soldado", "hola", "jaja", "soy panadero", "tengo hambre", "por favor", "tengo un tanque", "mi suegra", "", "no se cocinar", "hay cucarachas", "es el fin del mundo"]},
    "pirata": {"viejo": CEN + r"|b[uú]nker|sargento|\bcalles?\b|mutant|\bapocalip|huerto|gallin|despensa|linterna|\bbomba", "arte": ("musica.ogg", "cubierta_base.webp", "cubierta_sol.webp", "cubierta_farol.webp", "mesa_prof.webp", "mesa_farol.webp", "bodega_base.webp", "vela.webp", "calavera.webp", "sancreek.woff2", "piedra.woff2", "texto.woff2"),
        "temas": dict(historia="vengo en patera", ahogo="me ahogo, mi bote se hunde, socorro", pirata="soy pirata, se hacer abordajes", tesoro="tengo un mapa, traigo un cofre", nadar="nadar, se nadar, se bucear", sirena="soy una sirena", monstruo="me persigue un tiburon, he visto un pulpo", pesca="pescar, traigo gambas, se pescar", mareo="me mareo, voy a vomitar", navegar="remar, hacer nudos, llevar el timon", canon="disparar cañones, tengo una espada", pata="tengo una pata de palo, llevo un parche", isla="vengo de una isla desierta, soy un naufrago", loro="tengo un loro, hay un mono", limonada="traigo ron", maldicion="estoy maldito, soy un fantasma", motin="esto es un motin", nada="nada, no se hacer nada", fregona="fregar, limpiar la cubierta", vigia="vigilar, tierra a la vista", hacer="patinar, contar chistes, se patinar", hijos="tengo tres hijos", fan="me gusta tu bigote capitan", saludo="hola capitan", insulto="capitan eres tonto", cocina="cocinar, se cocinar", aspirante="quiero ser capitan", musica="cantar, bailar", sueño="dormir", hambre="comer", duelo="mi perro ha muerto"),
        "motivos": {"quiero subir a bordo porque llueve": "llueve", "quiero entrar al barco porque se nadar": "se nadar", "capitan quiero subir ya": "", "quiero subir porque me mareo": "me mareo", "quiero subir a la cofa": "quiero subir a la cofa"}, "dicen": ["nadar", "cocinar", "bailar", "nada", "se hacer nudos", "tengo un mapa", "soy pirata", "me mareo", "un tiburon", "hola", "jaja", "soy panadero", "tengo hambre", "por favor", "mi suegra", "", "no se cocinar", "patinar", "contar chistes", "tengo un gato", "soy medico", "fregar"]}}
for tema, O in OTROS.items():
    CT = {**C, "tema": tema}; tj = lambda s=1: Juego(CT, semilla=s); webt = (AQUI / f"web/{tema}/juego.js").read_text("utf-8"); k_ = tj(); JT = J_.TEMAS[tema]; VIEJO = re.compile(O["viejo"], re.I)
    for dn, f in hojas(k_.F): ok(not VIEJO.search(f), (tema, dn, f))
    NF = json.loads((AQUI / f"frases-{tema}.json").read_text("utf-8")); ok(set(NF["cambia"]) <= vz, set(NF["cambia"]) - vz)      # cada frase cambiada a mano existe en la original
    ok({c["id"] for c in j().F["categorias"]} < {c["id"] for c in k_.F["categorias"]} and set(j().F) == set(k_.F) and set(j().F["avisos"]) == set(k_.F["avisos"]) and set(JT) == set(J_.TEMAS["zombi"]) and not any(VIEJO.search(v) for _, v in hojas(JT)), "faltan grupos")
    for i, L in O["temas"].items():
        for t in L.split(", "): c_ = k_.entiende(t)[0].get("id"); ok(c_ == i, (tema, t, c_, i))
    for t, m_ in O["motivos"].items(): ok(J_.motivo_de(t)[0] == m_, (t, J_.motivo_de(t)))
    frn = set(); quien_ = 0
    for s_i in range(4):
        k = tj(s_i)
        for c_ in k.F["categorias"]:
            for v_ in "ETF":
                for f in c_.get(v_) or []: ok(len(f.split("|")[0]) <= 100 and f.count("|") in (0, 2) and (f.count("|") == 0 or f.split("|")[2] in ("comida", "defensa", "ambos")), f)
        for t in O["dicen"] * 12:
            quien_ += 1; k.comentario(f"u{quien_ % 40}", f"user{quien_ % 40}", "", t or "quiero entrar"); x_ = k.siguiente(); br = quien_ % 5 == 0; f0 = k.r["fuera"]; d = k.decidir(x_, breve=br); ok(k.r["fuera"] - f0 == (d["v"] in "FM"), "contador de fuera"); frn.add(d["frase"]); k.atendido(d["pago"])
            ok(not VIEJO.search(d["frase"].replace(t, "")) and "{" not in d["frase"] and "|" not in d["frase"] and len(d["frase"]) < 165, d["frase"]); I = JT["idas"]
            ok(d["escena"] in I[d["v"]] and d["dura"] == I[d["v"]][d["escena"]] and (not br or d["escena"].removeprefix("m_") in JT["rapidas"]) if d["v"] in "FM" else d["dura"] == (JT["corto"] if br else JT["dentro"]) and (d["sala"] is None) == br, d)
            if k.toca_noche(): k.noche()
    ok(k.estado()["tema"] == tema and k.estado()["fuera"] == k.r["fuera"] and len(frn) > 400, len(frn))
    ok(all(any(q.removeprefix("m_") in JT["rapidas"] for q in L) for L in JT["idas"].values()), "en exprés hace falta alguna salida rápida")
    for q in {q for L in JT["idas"].values() for q in L}: ok(re.search(rf"^  {q.removeprefix('m_')}\(a\) {{", webt, re.M) and (q in webt), q)
    for q in J_.SORPRESAS: ok(re.search(rf"^  {q}\(m\) \{{", webt, re.M) and q in k.F["sorpresas"] and all(len(f[0]) < 62 and len(f[1]) < 62 for f in k.F["sorpresas"][q]["frases"]), q)
    for q in ("turno", "espera_jefe", "prisa", "veredicto", "aviso", "mini", "rotulos", "noche", "arrasa", "rescate", "sorpresa", "tiempo", "llamada", "corta", "recarga", "estado"): ok(re.search(rf"\b{q}(?:\(m?\) \{{|: )", webt), q)
    ok(all((AQUI / f"web/{tema}/arte/{q}").stat().st_size > 9000 for q in O["arte"]) and all("<title>Refugio 24</title>" in (AQUI / "web" / T_["pagina"]).read_text("utf-8") for T_ in J_.TEMAS.values()) and f'data-j="{tema}"' in (AQUI / "web/panel.html").read_text("utf-8"), "archivos")
    sis_, ej_, muro_, _ = cerebro.GUIONES[tema]; b_.tema = tema; ok(sis_ != cerebro.SIS and not VIEJO.search(sis_) and muro_ in sis_, "guion")
    for t, no, i, v, f in ej_: q = B.lee(f"piensa: {i}\ndecide: {v}\ndice: {f}"); ok(q and not b_.pega(q, s_, t) and not VIEJO.search(t + i + v + f) and re.fullmatch(r"[A-ZÁÉÍÓÚÑ¿¡][a-zA-ZáéíóúüñÁÉÍÓÚÜÑ0-9 ,.;:¿?¡!%-]{18,140}[.!?]", f), (f, q and b_.pega(q, s_, t)))
ok(set(cerebro.GUIONES) == set(J_.TEMAS), "cada juego con su guion")
# cambiar de juego en pleno directo: la cola, los pases y los jefes siguen; cada juego guarda su día, y al volver está donde estaba. También después de reiniciar
import tempfile; from pathlib import Path
with tempfile.TemporaryDirectory() as t_:
    f_ = Path(t_) / "estado.json"; k = Juego(C, f_, 1); k.nueva_sala("1"); [k.comentario(u, u, "", "quiero entrar porque sé cocinar") for u in "abc"]; k.regalo("b", "b", "", "x", 200); k.regalo("z", "z", "", "x", 100); k.likes = 50; k.r.update(dia=7, gente=30, comida=80, fuera=9); k.turnos = 5; c0 = [q.uid for q in k.cola]
    ok(k.cambia("nuclear") and not k.cambia("nuclear") and not k.cambia("x") and k.tema == "nuclear" and (k.r["dia"], k.r["gente"], k.r["fuera"], k.turnos) == (1, 6, 0, 0) and [q.uid for q in k.cola] == c0 and k.saldo == {"z": 100} and k.r["jefes"][0]["uid"] == "b" and k.likes == 50, k.r)
    k.r.update(dia=3, gente=12); k.guardar(); k2 = Juego(CN, f_, 1); ok(k2.tema == "nuclear" and k2.r["dia"] == 3 and [q.uid for q in k2.cola] == c0 and "bomba" in {c["id"] for c in k2.F["categorias"]}, "reinicio en el nuevo")
    k3 = Juego(C, f_, 1); ok(k3.tema == "zombi" and (k3.r["dia"], k3.r["gente"], k3.r["comida"], k3.r["fuera"]) == (7, 30, 80, 9) and [q.uid for q in k3.cola] == c0 and "bomba" not in {c["id"] for c in k3.F["categorias"]} and k3.r["mundos"]["nuclear"]["dia"] == 3, k3.r); ok(k3.cambia("nuclear") and k3.r["dia"] == 3, "vuelta"); json.dumps(k3.r); ok(k3.cambia("pirata") and k3.tema == "pirata" and k3.r["dia"] == 1 and [q.uid for q in k3.cola] == c0 and k3.cambia("zombi") and k3.r["dia"] == 7 and k3.cambia("nuclear") and k3.r["dia"] == 3, "los tres")
    e_ = {k: v for k, v in json.loads(f_.read_text("utf-8")).items() if k not in ("tema", "mundos", "fuera")}; f_.write_text(json.dumps(e_), "utf-8"); ok(Juego(C, f_, 1).r["dia"] == 3, "estado de una versión anterior")
print(f"{n} comprobaciones bien · entra el {a:.0%} · frases distintas {len(fr)} · el refugio cae cada {statistics.mean(D) if D else 0:.0f} noches (mín {min(D, default=0)}, máx {max(D, default=0)})")
