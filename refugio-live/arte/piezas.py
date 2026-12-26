"""Piezas con detalle para los muñecos de bloques: telas con pliegues, costuras, punto de lana, mechones, trenzados…"""
from comun import *
import comun
sin, cos = math.sin, math.cos
CAB = (.33, .28, .28); RC_ = .17      # la cabeza: medio ancho, medio alto, medio fondo y redondeo


def tono(c, k): return int("".join("%02x" % max(0, min(255, int(((c >> s) & 255) * k))) for s in (16, 8, 0)), 16)


PLIEGUES = {
    "": lambda x, y, z: 0,
    "manga": lambda x, y, z: .011 * sin(y * 42 + x * 12) * max(0, 1 - abs(y) / .17) + .005 * sin(y * 25 + z * 20),
    "torso": lambda x, y, z: .009 * sin(y * 34 + abs(x) * 16) * max(0, 1 - (y + .27) / .30) + .006 * sin(x * 26 + y * 11),
    "pierna": lambda x, y, z: .010 * sin(y * 46 + x * 9) * max(0, 1 - abs(y + .10) / .14) + .006 * sin(y * 30 + z * 14 + x * 5),
    "saco": lambda x, y, z: .009 * sin(x * 21 + y * 17) + .004 * sin(z * 40),
    "roto": lambda x, y, z: .012 * sin(y * 30 + x * 22) + .008 * sin(x * 41 - y * 13)}


def bloque(a, b, c, r=.05, pliegue="", afina=0, n=None):
    """bloque de esquinas redondas; afina: más estrecho arriba"""
    n = n or (28 if pliegue else 14); F = PLIEGUES[pliegue]
    def f(bm):
        bmesh.ops.create_cube(bm, size=1); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=n, use_grid_fill=True); H = (a / 2, b / 2, c / 2); I = [max(h - r, .0001) for h in H]
        rep = lambda t, h: math.copysign(h - r + r * sin(PI / 2 * max(0, (abs(t) * 2 - .62) / .38)), t) if abs(t) * 2 > .62 and r < h * .8 else t * 2 * (h - r if r < h * .8 else h) / (.62 if r < h * .8 else 1)      # más puntos en las esquinas
        for v in bm.verts:
            o = v.co.copy(); p = Vector([rep(o[i], H[i]) for i in range(3)]); q = Vector([max(-I[i], min(I[i], p[i])) for i in range(3)]); d = p - q
            if d.length < 1e-6: d = Vector([math.copysign(1, o[i]) if abs(abs(o[i]) - .5) < 1e-4 else 0 for i in range(3)])
            d.normalize(); p = q + d * r; p += d * F(p.x, p.y, p.z); k = 1 - afina * (p.y / b + .5); p.x *= k; p.z *= k; v.co = p
    return comun._hace(("bloque", a, b, c, r, afina, n, pliegue), f)


def tubo(P, R, n=9, cierra=False):
    """tubo por una lista de puntos; R: grosor fijo o función de 0..1"""
    P = [Vector(p) for p in P]; k = len(P); R_ = R if callable(R) else (lambda t: R)
    def f(bm):
        A = []; u = None
        for i, p in enumerate(P):
            t = (P[(i + 1) % k] - P[i - 1]) if cierra or 0 < i < k - 1 else (P[1] - P[0] if i == 0 else P[-1] - P[-2]); t.normalize()
            u = (u - t * u.dot(t)) if u is not None else (Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))); u = u - t * u.dot(t); u.normalize(); w = t.cross(u); r = max(R_(i / (k - 1)), .0008); A.append([bm.verts.new(p + (u * cos(2 * PI * j / n) + w * sin(2 * PI * j / n)) * r) for j in range(n)])
        for i in range(k if cierra else k - 1):
            a, b = A[i], A[(i + 1) % k]
            for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
        if not cierra: bm.faces.new(A[0]); bm.faces.new(A[-1])
    f_ = lambda bm: f(bm); clave = ("tubo", tuple(round(v, 4) for p in P for v in p), n, cierra, tuple(round(R_(q), 4) for q in (0, .3, .6, 1))); return comun._hace(clave, f_)


def cuadro(a, b, y, n=40, e=4.0):      # contorno cuadrado de esquinas redondas
    L = []
    for i in range(n): t = 2 * PI * i / n; c, s = cos(t), sin(t); q = (abs(s) ** e + abs(c) ** e) ** (-1 / e); L.append((s * q * a, y, c * q * b))
    return L


def anillo(g, a, b, y, r, m, x=0, z=0, rx=0, rz=0, s=1, e=4.0): return pon(g, tubo(cuadro(a, b, 0, 44, e), r, 10, True), m, x, y, z, rx, 0, rz, s)


def costura(g, pts, m=None, paso=.034, r=.0044):
    m = m or mat(0xf0dcae, "tela")
    for A, B in zip(pts, pts[1:]):
        A, B = Vector(A), Vector(B); d = B - A; k = max(1, int(d.length / paso))
        for i in range(k): o = pon(g, capsula(r, paso * .5, 6), m, *(A + d * ((i + .5) / k))); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d.normalized())


def remate(g, cx, cy, cz, a, b, m=None, paso=.03): x, y = a / 2, b / 2; costura(g, [(cx - x, cy - y, cz), (cx + x, cy - y, cz), (cx + x, cy + y, cz), (cx - x, cy + y, cz), (cx - x, cy - y, cz)], m, paso)


def sup(d, ex=0, H=CAB, r=RC_):
    """punto de la superficie de la cabeza en esa dirección, separado ex"""
    d = Vector(d).normalized(); I = [h - r for h in H]; lo, hi = 0, 1.5
    for _ in range(18):
        t = (lo + hi) / 2; q = [abs(d[i] * t) - I[i] for i in range(3)]; s = math.sqrt(sum(max(v, 0) ** 2 for v in q)) + min(max(q), 0) - r
        if s < ex: lo = t
        else: hi = t
    return d * lo


def esf(a, f): return (sin(a) * cos(f), sin(f), cos(a) * cos(f))      # a: vuelta (0 = de frente), f: altura


def mechon(h, P, r, m, punta=.22): return pon(h, tubo(P, lambda t: r * (min(1, .45 + t * 2.4) if t < .3 else 1 if t < .62 else 1 - (1 - punta) * ((t - .62) / .38) ** 1.5), 8), m)


def _blando(x, a, b): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)


def caida(a, largo=0):      # hasta dónde baja el pelo según el lado: flequillo, patilla o nuca
    q = abs((a + PI) % (2 * PI) - PI); return .56 - .62 * _blando(q, .62, 1.25) - (.50 + largo) * _blando(q, 1.35, 2.3)


def pelo(h, col, sem=3, arriba=1.45, n=58, r=.034, largo=0, raya=0, flequillo=0, capas=2):
    q = random.Random(sem); M_ = [mat(tono(col, k), "pelo") for k in (1, 1.16, .84)]
    if arriba > 1.2: pon(h, tubo([sup(esf(PI, 1.3), .006)] * 2, .001), M_[0])
    for c in range(capas):
        for i in range(n if c == 0 else int(n * .7)):
            a = 2 * PI * (i + q.uniform(-.3, .3)) / (n if c == 0 else int(n * .7)); f1 = caida(a, largo) + q.uniform(-.05, .07) + c * .10 + (flequillo if abs((a + PI) % (2 * PI) - PI) < .7 else 0); f0 = max(arriba, f1 + .25); gx = q.uniform(-.10, .10) + raya * _blando(cos(a), -.2, .8)
            mechon(h, [sup(esf(a + gx * (k / 7) ** 1.4, f0 + (f1 - f0) * k / 7), .008 + c * .020 + .012 * sin(PI * k / 7)) for k in range(8)], r * q.uniform(.85, 1.15), M_[q.choice((0, 0, 1, 2))])


def punto(g, a, b, y0, y1, m, m2=None, filas=5, raya=(2,), sz=1.0, encoge=None, n0=74):
    """uves de punto de lana sobre un contorno cuadrado"""
    for j in range(filas):
        y = y0 + (y1 - y0) * j / max(1, filas - 1); k = encoge(y) if encoge else 1; nc = int(n0 * k); C = cuadro(a * k, b * k, y, nc)
        for i in range(nc):
            p, u, v = C[i], C[(i + 1) % nc], C[i - 1]; t = math.atan2(-(u[2] - v[2]), u[0] - v[0])
            for l in (-1, 1): pon(g, capsula(.0095 * sz, .024 * sz, 6), m2 if m2 and j in raya else m, p[0] + cos(t) * l * .0105 * sz, y, p[2] - sin(t) * l * .0105 * sz, 0, t, l * .5)


def canale(g, a, b, y, alto, r, m, n=58):
    for p in cuadro(a, b, y, n): pon(g, capsula(r, alto, 8), m, *p)


def pompon(g, x, y, z, R, m, m2, n=170, sem=2):
    q = random.Random(sem); pon(g, bola(R * .98), m, x, y, z)
    for i in range(n): v = Vector([q.gauss(0, 1) for _ in range(3)]).normalized(); o = pon(g, capsula(.010, .075, 6), m2 if i % 5 == 0 else m, x + v.x * R * .9, y + v.y * R * .86, z + v.z * R * .9); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(v)


def dibujo(cols, tipo, escala=1.0):
    """tela con dibujo: camuflaje o cuadros"""
    k = ("dib", tuple(cols), tipo, escala)
    if k in comun._mat: return comun._mat[k]
    m = comun._mat[k] = bpy.data.materials.new(tipo); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .9; b.inputs["Sheen Weight"].default_value = .3; co = comun._nodo(t, "ShaderNodeTexCoord").outputs["Object"]; c = lin(cols[0])
    if tipo == "camu":
        for i, h in enumerate(cols[1:]): c = comun._mezcla(t, comun._rampa(t, comun._ruido(t, co, (5.2 + i * 1.7) * escala, 2, .4), .53 + i * .02, .545 + i * .02), c, lin(h))
    else:
        s = comun._nodo(t, "ShaderNodeSeparateXYZ"); t.links.new(co, s.inputs[0])
        for eje, h in ((0, cols[1]), (1, cols[1]), (0, cols[2]), (1, cols[2])):
            fino = h == cols[2]; a = comun._nodo(t, "ShaderNodeMath", operation="MULTIPLY_ADD"); t.links.new(s.outputs[eje], a.inputs[0]); a.inputs[1].default_value = 9.5 * escala; a.inputs[2].default_value = .25 if fino else 0
            f = comun._nodo(t, "ShaderNodeMath", operation="PINGPONG"); t.links.new(a.outputs[0], f.inputs[0]); f.inputs[1].default_value = .5; e = comun._nodo(t, "ShaderNodeMath", operation="LESS_THAN"); t.links.new(f.outputs[0], e.inputs[0]); e.inputs[1].default_value = .035 if fino else .13
            x = comun._nodo(t, "ShaderNodeMath", operation="MULTIPLY"); t.links.new(e.outputs[0], x.inputs[0]); x.inputs[1].default_value = .8 if fino else .55; c = comun._mezcla(t, x.outputs[0], c, lin(h))
    if hasattr(c, "links"): t.links.new(c, b.inputs["Base Color"])
    n = comun._nodo(t, "ShaderNodeBump"); n.inputs["Strength"].default_value = .16; n.inputs["Distance"].default_value = .006; t.links.new(comun._ruido(t, co, 70, 3), n.inputs["Height"]); t.links.new(n.outputs[0], b.inputs["Normal"]); return m


def junta(g):
    """funde los cientos de piececitas de cada parte en una sola malla: pinta igual y va muchísimo más rápido"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); inv = g.matrix_world.inverted()
    for parte, L in list(PARTES.items()):
        bm = bmesh.new(); ms = []; idx = {}
        for o in L:
            e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, depsgraph=dg); me.transform(inv @ o.matrix_world); m = o.material_slots[0].material if o.material_slots else None
            if m not in idx: idx[m] = len(ms); ms.append(m)
            me.polygons.foreach_set("material_index", [idx[m]] * len(me.polygons)); bm.from_mesh(me); bpy.data.meshes.remove(me)
        me = bpy.data.meshes.new(parte); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in ms]; n = bpy.data.objects.new(parte, me); bpy.context.scene.collection.objects.link(n); n.parent = g; [bpy.data.objects.remove(o) for o in L]; PARTES[parte] = [n]
