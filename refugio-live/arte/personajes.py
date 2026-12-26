"""python personajes.py <salida> <cuáles…>   (g0…g11, z0…z2, s0 s1, p, t0 t1, e0 e1). Una foto por pieza; las articulaciones van a <salida>/piv_*.json"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gente import *; import gente
from bpy_extras.object_utils import world_to_camera_view as wv
SAL = sys.argv[1]; Q = sys.argv[2:]; MU = int(os.environ.get("MU", 40)); PRUEBA = os.environ.get("PRUEBA"); os.makedirs(SAL, exist_ok=True)


def luces(ry):
    ambiente(0x46548a, .5)
    luz("panel", 0xffcf9c, 520, (3.6, 5.2, 5.2), (0, 1, 0), 1.6)          # farola cálida, arriba a la derecha
    luz("panel", 0x57b4ff, 620, (-4.2, 3.6, -4.2), (0, 1.1, 0), 1.6)      # luna por detrás: perfila el contorno
    luz("panel", 0xff8a4a, 170, (4.6, 1.6, -3.4), (0, .9, 0), 1.4)        # rebote naranja por el otro lado
    luz("panel", 0x7088d8, 60, (-3.5, 1.4, 5), (0, .9, 0), 3)


def hace(n, monta, ry, W, H, alto, caras, partes, detras=False):
    s = empieza(); g = grupo(); luces(ry)
    raiz_antes = set(bpy.context.scene.objects); monta()
    for o in list(bpy.context.scene.objects):
        if o not in raiz_antes and o.parent is not None and o.parent.name.startswith("raiz"): o.parent = g
    g.rotation_euler = (0, ry, 0)
    junta(g); cam = camara((0, 1.05, 10), (0, 0, 0), alto); cam.data.shift_y = .455; todos = [o for L in PARTES.values() for o in L]; bpy.context.view_layer.update()

    def foto(nombre, ver, fuera=(), mu=MU):      # ver: piezas que salen; las demás solo dan sombra, salvo las de "fuera", que no están
        for p, L in PARTES.items():
            for o in L: o.visible_camera = p in ver; o.hide_render = p in fuera
        P = [wv(s, cam, o.matrix_world @ Vector(c)) for p in ver for o in PARTES.get(p, []) for c in o.bound_box]; m = .03
        b = (max(0, min(p.x for p in P) - m), min(1, max(p.x for p in P) + m), max(0, min(p.y for p in P) - m), min(1, max(p.y for p in P) + m)); s.render.resolution_x, s.render.resolution_y = W, H
        saca(f"{SAL}/{nombre}.png", W, H, mu, b)
    s.render.resolution_x, s.render.resolution_y = W, H
    rasgos = [p for p in PARTES if ":" in p and p.split(":")[0] in ("ojo", "ceja", "boca")]; manos = [p for p in PARTES if p.startswith("brazoF:")]
    prim = caras.get("n", "nnn"); cara = lambda c: [f"ojo:{c[0]}", f"boca:{c[1]}", f"ceja:{c[2]}"]; otros = [p for p in rasgos if p not in cara(prim)] + [p for p in manos if p != "brazoF:n"]
    if PRUEBA:
        for c in (PRUEBA.split(',') if caras else ['n']): v = [p for p in PARTES if p not in rasgos + manos] + ['brazoF:n'] + (cara(caras[c]) if caras else []); foto(f'{n}{c}', v, [p for p in rasgos + manos if p not in v], 20)
        return
    if os.environ.get("SOLO") == "nuca": partes = []
    for p in partes:      # cada pieza sola (si no, lo que tapan las demás saldría negro al moverlas); el torso, además, con la sombra de la cabeza
        if p in PARTES:
            foto(f"{n}_{p.replace(':', '')}", [p], [q for q in PARTES if q != p])
            if p == "torso": foto(f"{n}_torsoS", [p], [q for q in PARTES if q not in (p, "cab")])
    if os.environ.get("SOLO") == "cuerpo": return
    if detras: foto(f"{n}_cab", ["cab"], [q for q in PARTES if q != "cab"])
    else:
        for k, c in caras.items(): v = ["cab", *cara(c)]; foto(f"{n}_{k}", [p for p in v if p in PARTES], [p for p in rasgos if p not in v] + [p for p in manos if p != "brazoF:n"] + (["brazoF", "brazoB"] if n[:2] == "g6" else []))      # sus trenzas caen por dentro de los hombros
    if not detras or True:
        J = {}; loc = g.matrix_world
        H_ = {"F": (-PH, PHY, .02), "B": (PH, PHY, .02), "cu": (0, 1.06, .02)} if n == "p" else {"F": hombro(-1), "B": hombro(1), "lF": cadera(-1), "lB": cadera(1), "cu": CUELLO}
        for k, p in H_.items(): v = wv(s, cam, loc @ Vector(p)); J[k] = [round((v.x - .5) * W, 1), round((1 - v.y - .955) * H, 1)]
        json.dump(J, open(f"{SAL}/piv_{n}.json", "w"))


CZ = dict(n="nne", h="nAe"); CJ = {k: CARAS[k] for k in "nchHef"}; CS = {k: CARAS[k] for k in ("n", "h", "f")}
P5 = ["torso", "brazoF", "brazoB", "piernaF", "piernaB"]
for q in Q:
    t0 = time.time(); k, i = q[0], int(q[1:] or 0); W, H = 440, 560
    if k in "gzs":
        o = dict(g=GENTE, z=ZOMBI, s=SOLDADO)[k][i]
        def m(det=False, boina=False): cuerpo(o); cabeza(o, caras=dict(g=CARAS, z=CZ, s=CS)[k], detras=det)
        if os.environ.get("SOLO") != "nuca": hace(q, m, .5, W, H, 2.3, dict(g=CARAS, z=CZ, s=CS)[k], P5 + (["escudo"] if k == "s" else []))
        if k == "g" and (not PRUEBA or "x" in os.environ.get("VER", "")):
            hace(q + "x", lambda: m(True), 2.75, W, H, 2.3, {}, P5, True)
            if not os.environ.get("SOLO"): hace(q + "J", lambda: (cuerpo(o), cabeza({**o, "vend": 0, "mascara": 0}, caras=CJ, boina=True)), .42, W, H, 2.3, CJ, [])
    elif k == "p": hace("p", portero, -.42, 560, 600, 2.42, CP, ["torso", "brazoB", "brazoF:n", "brazoF:p", "brazoF:m", "brazoF:t"])
    else:
        s = empieza(); g = grupo(None, 0, 0, 0, 0, -.25, 0); luces(0); a = set(bpy.context.scene.objects); maquina(dict(t="tanque", e="heli")[k], i)
        for o in list(bpy.context.scene.objects):
            if o not in a and o.parent is not None and o.parent.name.startswith("raiz"): o.parent = g
        c = camara((0, 1.05, 10), (0, 0, 0), 3.6); c.data.shift_y = .455; saca(f"{SAL}/{q}.png", 900, 560, 48)
    print("HECHO", q, round(time.time() - t0, 1), "s", flush=True)
