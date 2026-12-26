"""Ayudas para construir la escena en Blender con el eje Y hacia arriba (x derecha, y arriba, z hacia la cámara), en metros."""
import bpy, bmesh, math, os, random
from mathutils import Matrix, Vector

PI = math.pi
RAIZ = None; PARTE = [""]; PARTES = {}; _malla = {}; _mat = {}
rnd = random.Random(7)


def lin(h, k=1.0):
    c = [((h >> s) & 255) / 255 for s in (16, 8, 0)]
    return [k * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c] + [1]


def empieza():
    global RAIZ
    bpy.ops.wm.read_factory_settings(use_empty=True); _malla.clear(); _mat.clear(); PARTES.clear(); PARTE[0] = ""
    RAIZ = bpy.data.objects.new("raiz", None); RAIZ.rotation_euler = (PI / 2, 0, 0); bpy.context.scene.collection.objects.link(RAIZ)
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 6; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    s.render.film_transparent = True; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"; s.render.use_persistent_data = True
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("m"); s.world = w; w.use_nodes = True
    return s


def ambiente(color, fuerza):
    n = bpy.context.scene.world.node_tree.nodes["Background"]; n.inputs[0].default_value = lin(color); n.inputs[1].default_value = fuerza


def grupo(padre=None, x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    o = bpy.data.objects.new("g", None); bpy.context.scene.collection.objects.link(o); o.parent = padre or RAIZ
    o.location = (x, y, z); o.rotation_mode = "ZYX"; o.rotation_euler = (rx, ry, rz); o.scale = (s, s, s) if not isinstance(s, tuple) else s
    return o


def pon(padre, malla, m, x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    o = bpy.data.objects.new("o", malla); bpy.context.scene.collection.objects.link(o); o.parent = padre or RAIZ
    o.location = (x, y, z); o.rotation_mode = "ZYX"; o.rotation_euler = (rx, ry, rz); o.scale = (s, s, s) if not isinstance(s, tuple) else s
    if isinstance(m, int): m = mat(m)
    if malla.materials and malla.materials[0] is not m or not malla.materials:
        if malla.materials: o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m
        else: malla.materials.append(m)
    PARTES.setdefault(PARTE[0], []).append(o)
    return o


# ---------- mallas (se guardan para no repetirlas) ----------
def _hace(clave, f, liso=True, angulo=None):
    if clave in _malla: return _malla[clave]
    bm = bmesh.new(); f(bm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(str(clave)[:50]); bm.to_mesh(me); bm.free()
    if liso:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        if angulo: me.set_sharp_from_angle(angle=angulo)
    _malla[clave] = me; return me


def _bisel(bm, r, seg=3): bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=seg, profile=.6, affect="EDGES", clamp_overlap=True)


def caja(a, b, c, r=None):
    r = min(a, b, c) * .16 if r is None else r; r = min(r, .05 if r < .05 else r)
    def f(bm):
        bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(a, b, c), verts=bm.verts)
        if r > .0004: _bisel(bm, r)
    return _hace(("caja", a, b, c, r), f, True, .7)


def bola(r, n=32):
    return _hace(("bola", r, n), lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n // 2, radius=r))


def _eje_y(bm): bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(-PI / 2, 3, "X"), verts=bm.verts)


def cil(r1, r2, h, n=32, bis=None):
    """r1 arriba, r2 abajo"""
    bis = min(r1, r2, h) * .18 if bis is None else bis
    def f(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=max(r2, .0001), radius2=max(r1, .0001), depth=h); _eje_y(bm)
        if bis > .0004:
            e = [e for e in bm.edges if len(e.link_faces) == 2 and any(len(x.verts) > 4 for x in e.link_faces)]
            bmesh.ops.bevel(bm, geom=e, offset=bis, segments=3, profile=.6, affect="EDGES", clamp_overlap=True)
    return _hace(("cil", r1, r2, h, n, bis), f, True, .7)


def capsula(r, h, n=28):
    def f(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=16, radius=r); _eje_y(bm)
        for v in bm.verts: v.co.y += h / 2 if v.co.y > -1e-5 else -h / 2
    return _hace(("cap", r, h, n), f)


def toro(R, r, n=36, m=12, arco=2 * PI):
    def f(bm):
        k = n if arco >= 2 * PI - .01 else n + 1; A = []
        for i in range(k):
            a = arco * i / n; A.append([bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))) for b in (2 * PI * j / m for j in range(m))])
        for i in range(n):
            P, Q = A[i], A[(i + 1) % k]
            for j in range(m): bm.faces.new((P[j], Q[j], Q[(j + 1) % m], P[(j + 1) % m]))
        if k > n: bm.faces.new(A[0]); bm.faces.new(A[-1])
    return _hace(("toro", R, r, n, m, arco), f)


def torno(perfil, n=36, suave=True):
    """perfil: [(radio, altura)…] de abajo arriba, girado alrededor del eje Y y suavizado"""
    P = tuple(perfil); D = [P[0]]      # curva suave que pasa por todos los puntos (Catmull-Rom)
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for q in ((.25, .5, .75, 1) if suave else (1,)): D.append(tuple(max(0, .5 * (2 * b[k] + (c[k] - a[k]) * q + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * q * q + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * q ** 3)) if k == 0 else .5 * (2 * b[k] + (c[k] - a[k]) * q + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * q * q + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * q ** 3) for k in (0, 1)) if q < 1 else c)
    def f(bm):
        A = []
        for r, y in D: A.append([bm.verts.new((0, y, 0))] if r < 1e-5 else [bm.verts.new((r * math.sin(a), y, r * math.cos(a))) for a in (2 * PI * j / n for j in range(n))])
        for p, q in zip(A, A[1:]):
            for j in range(n):
                k = (j + 1) % n
                if len(p) == 1 and len(q) == 1: continue
                if len(p) == 1: bm.faces.new((p[0], q[j], q[k]))
                elif len(q) == 1: bm.faces.new((p[j], p[k], q[0]))
                else: bm.faces.new((p[j], p[k], q[k], q[j]))
    return _hace(("torno", P, n, suave), f)


def casquete(r, t, n=36):
    """media esfera desde arriba; t = 0..1 cuánto baja"""
    k = 12; return torno([(r * math.sin(PI * t * (1 - i / k)), r * math.cos(PI * t * (1 - i / k))) for i in range(k + 1)], n, False)


def plano(a, b, cortes=1):
    def f(bm):
        bmesh.ops.create_grid(bm, x_segments=cortes, y_segments=cortes, size=.5); bmesh.ops.scale(bm, vec=(a, b, 1), verts=bm.verts)
        uv = bm.loops.layers.uv.new("UVMap")
        for c in bm.faces:
            for l in c.loops: l[uv].uv = (l.vert.co.x / a + .5, l.vert.co.y / b + .5)
    return _hace(("plano", a, b, cortes), f, False)


def piedra(r, s=0):
    def f(bm):
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r); q = random.Random(s)
        for v in bm.verts: v.co *= .8 + q.random() * .35
        for v in bm.verts: v.co.y *= .7
    return _hace(("piedra", r, s), f, True, .5)


def funde(padre, bolas, m, voxel=.022, suave=6, x=0, y=0, z=0):
    """une bolas (x,y,z,r[,escala]) en una sola masa suave, como plastilina: pelo, barbas, sacos…"""
    def f(bm):
        for b in bolas:
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=b[3], matrix=Matrix.Translation(b[:3]) @ (Matrix.Diagonal((*b[4], 1)) if len(b) > 4 else Matrix()))
    me = _hace(("funde", tuple(bolas)), f); o = pon(padre, me, m, x, y, z)
    r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; r.use_smooth_shade = True
    q = o.modifiers.new("s", "SMOOTH"); q.factor = .5; q.iterations = suave; return o


# ---------- materiales ----------
def _nodo(t, tipo, **e):
    n = t.nodes.new(tipo)
    for k, v in e.items(): setattr(n, k, v)
    return n


def _ruido(t, co, escala, det=4, rug=.55, est=None):
    if est: m = _nodo(t, "ShaderNodeMapping"); m.inputs["Scale"].default_value = est; t.links.new(co, m.inputs[0]); co = m.outputs[0]
    n = _nodo(t, "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = escala; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = rug; t.links.new(co, n.inputs["Vector"]); return n.outputs[0]


def _rampa(t, e, a, b, inv=False):
    m = _nodo(t, "ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); m.inputs["From Min"].default_value = a; m.inputs["From Max"].default_value = b; m.inputs["To Min"].default_value = 1 if inv else 0; m.inputs["To Max"].default_value = 0 if inv else 1; t.links.new(e, m.inputs[0]); return m.outputs[0]


def _mezcla(t, f, a, b):
    m = _nodo(t, "ShaderNodeMix", data_type="RGBA")
    if hasattr(f, "links"): t.links.new(f, m.inputs[0])
    else: m.inputs[0].default_value = f
    for v, k in ((a, 6), (b, 7)): t.links.new(v, m.inputs[k]) if hasattr(v, "links") else setattr(m.inputs[k], "default_value", v)
    return m.outputs[2]


def mat(col, tipo="liso", rug=None, sucio=None, img=None, fuerza=1.0, escala=1.0, metal=None):
    """tipos: liso, piel, tela, pelo, metal (pintado y oxidado), acero, hormigon, madera, goma, brilla, asfalto, chapa"""
    k = (col, tipo, rug, sucio, id(img) if img else 0, fuerza, escala, metal)
    if k in _mat: return _mat[k]
    m = _mat[k] = bpy.data.materials.new(f"{tipo}{len(_mat)}"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; I = b.inputs; c = lin(col)
    if tipo == "brilla":
        t.nodes.remove(b); e = _nodo(t, "ShaderNodeEmission"); e.inputs[0].default_value = c; e.inputs[1].default_value = fuerza; t.links.new(e.outputs[0], t.nodes["Material Output"].inputs[0])
        if img: i = _nodo(t, "ShaderNodeTexImage", image=img); t.links.new(i.outputs[0], e.inputs[0])
        return m
    co = _nodo(t, "ShaderNodeTexCoord").outputs["Object"]; base = c; alt = None; fb = .15; db = .01; R = rug
    osc = lambda q: [v * q for v in c[:3]] + [1]
    if img: base = _nodo(t, "ShaderNodeTexImage", image=img).outputs[0]
    if tipo == "liso": R = .5 if R is None else R; sucio = .12 if sucio is None else sucio
    elif tipo == "piel": R = .48 if R is None else R; I["Subsurface Weight"].default_value = .22; I["Subsurface Radius"].default_value = (.09, .035, .02); I["Subsurface Scale"].default_value = 1; I["Coat Weight"].default_value = .06; sucio = 0 if sucio is None else sucio
    elif tipo == "tela": R = .88 if R is None else R; I["Sheen Weight"].default_value = .35; I["Sheen Roughness"].default_value = .4; alt = _ruido(t, co, 70 * escala, 3); fb = .16; db = .006; sucio = .3 if sucio is None else sucio
    elif tipo == "pelo": R = .55 if R is None else R; alt = _ruido(t, co, 9, 3, .5, (3.2, .8, 3.2)); fb = .5; db = .03; sucio = 0 if sucio is None else sucio
    elif tipo == "goma": R = .62 if R is None else R; sucio = .25 if sucio is None else sucio
    elif tipo in ("metal", "chapa"):
        R = .42 if R is None else R; o = _ruido(t, co, 2.3 * escala, 9, .68); f = _rampa(t, o, .56, .66) ; ox = _mezcla(t, _ruido(t, co, 14 * escala, 5), lin(0x3a1c10), lin(0x9a5226)); base = _mezcla(t, f, base, ox); alt = o; fb = .22; db = .012; sucio = .4 if sucio is None else sucio
        r = _nodo(t, "ShaderNodeMapRange"); r.inputs["To Min"].default_value = R; r.inputs["To Max"].default_value = .92; t.links.new(f, r.inputs[0]); t.links.new(r.outputs[0], I["Roughness"]); I["Metallic"].default_value = .25 if metal is None else metal; R = None
    elif tipo == "acero": R = .32 if R is None else R; I["Metallic"].default_value = .9; alt = _ruido(t, co, 30, 4); fb = .08; sucio = .3 if sucio is None else sucio
    elif tipo == "hormigon":
        R = .9 if R is None else R; a = _ruido(t, co, 1.4 * escala, 8, .62); base = _mezcla(t, _rampa(t, a, .35, .68), osc(.58), osc(1.2)); ch = _ruido(t, co, 2.2 * escala, 7, .6, (2.6, .22, 2.6)); base = _mezcla(t, _rampa(t, ch, .52, .72), base, osc(.24)); alt = _ruido(t, co, 11 * escala, 9, .7); fb = .55; db = .03; sucio = .2 if sucio is None else sucio
    elif tipo == "madera":
        R = .7 if R is None else R; v = _ruido(t, co, 5 * escala, 7, .6, (.5, 7, 7)); base = _mezcla(t, _rampa(t, v, .3, .7), osc(.45), osc(1.25)); alt = v; fb = .3; db = .015; sucio = .3 if sucio is None else sucio
    elif tipo == "asfalto":
        a = _ruido(t, co, .55, 6, .6); ch = _rampa(t, a, .50, .585); g = _ruido(t, co, 42, 6, .7); mm = _ruido(t, co, 1.7, 8, .65)
        base = _mezcla(t, _rampa(t, mm, .35, .7), osc(.55), osc(1.25)); base = _mezcla(t, ch, base, osc(.32)); alt = g
        r = _nodo(t, "ShaderNodeMapRange"); r.inputs["To Min"].default_value = .62; r.inputs["To Max"].default_value = .035; t.links.new(ch, r.inputs[0]); t.links.new(r.outputs[0], I["Roughness"]); I["Specular IOR Level"].default_value = .7
        bu = _nodo(t, "ShaderNodeBump"); bu.inputs["Distance"].default_value = .02; mu = _nodo(t, "ShaderNodeMath", operation="SUBTRACT"); mu.inputs[0].default_value = 1; t.links.new(ch, mu.inputs[1]); mu2 = _nodo(t, "ShaderNodeMath", operation="MULTIPLY"); t.links.new(mu.outputs[0], mu2.inputs[0]); mu2.inputs[1].default_value = .5; t.links.new(mu2.outputs[0], bu.inputs["Strength"]); t.links.new(g, bu.inputs["Height"]); t.links.new(bu.outputs[0], I["Normal"])
        t.links.new(base, I["Base Color"]); return m
    if sucio:      # manchas grandes, distintas en cada objeto
        oi = _nodo(t, "ShaderNodeObjectInfo"); ad = _nodo(t, "ShaderNodeVectorMath", operation="ADD"); t.links.new(co, ad.inputs[0]); sc = _nodo(t, "ShaderNodeVectorMath", operation="SCALE"); sc.inputs[0].default_value = (9, 5, 7); t.links.new(oi.outputs["Random"], sc.inputs["Scale"]); t.links.new(sc.outputs[0], ad.inputs[1])
        n = _ruido(t, ad.outputs[0], 3.2 * escala, 7, .66); f = _rampa(t, n, .5, .74); mu = _nodo(t, "ShaderNodeMath", operation="MULTIPLY"); t.links.new(f, mu.inputs[0]); mu.inputs[1].default_value = min(1, sucio * 1.6); base = _mezcla(t, mu.outputs[0], base, lin(0x2a2018))
    if hasattr(base, "links"): t.links.new(base, I["Base Color"])
    else: I["Base Color"].default_value = base
    if R is not None: I["Roughness"].default_value = R
    if alt: bu = _nodo(t, "ShaderNodeBump"); bu.inputs["Strength"].default_value = fb; bu.inputs["Distance"].default_value = db; t.links.new(alt, bu.inputs["Height"]); t.links.new(bu.outputs[0], I["Normal"])
    return m


# ---------- luz, cámara y foto ----------
def luz(tipo, color, w, pos, a=(0, 0, 0), tam=1.0, cono=None, grupo_=None):
    d = bpy.data.lights.new("l", {"punto": "POINT", "foco": "SPOT", "panel": "AREA", "sol": "SUN"}[tipo]); d.color = lin(color)[:3]; d.energy = w
    if tipo == "panel": d.size = tam
    elif tipo == "sol": d.angle = tam
    else: d.shadow_soft_size = tam
    if tipo == "foco": d.spot_size = cono or 1; d.spot_blend = .7
    o = bpy.data.objects.new("l", d); bpy.context.scene.collection.objects.link(o); p = Vector((pos[0], -pos[2], pos[1])); q = Vector((a[0], -a[2], a[1])); o.location = p
    o.rotation_euler = (q - p).to_track_quat("-Z", "Y").to_euler(); o["grupo"] = grupo_ or "base"; return o


def camara(pos, a, orto=None, fov=None):
    d = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", d); s = bpy.context.scene; s.collection.objects.link(o); s.camera = o; d.sensor_fit = "VERTICAL"; d.clip_end = 400
    p = Vector((pos[0], -pos[2], pos[1])); q = Vector((a[0], -a[2], a[1])); o.location = p; o.rotation_euler = (q - p).to_track_quat("-Z", "Y").to_euler()
    if orto: d.type = "ORTHO"; d.ortho_scale = orto
    else: d.angle_y = fov
    return o


def saca(ruta, w, h, muestras=48, borde=None):
    s = bpy.context.scene; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.cycles.samples = muestras; s.render.filepath = ruta; s.render.use_border = bool(borde); s.render.use_crop_to_border = False
    if borde: s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = borde
    bpy.ops.render.render(write_still=True)


def imagen(ruta): return bpy.data.images.load(ruta, check_existing=True)
