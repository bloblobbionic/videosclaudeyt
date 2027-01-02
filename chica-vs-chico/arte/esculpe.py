"""Esculpe las piezas rígidas de los dos muñecos (cabeza, pelo, torso, manos, zapatillas) con volúmenes matemáticos que se
funden entre sí, y las guarda en un solo archivo para la página.   python arte/esculpe.py web/munecos.bin
Brazos, piernas y coletas no van aquí: los dobla la página en cada fotograma."""
import json, struct, sys
import numpy as np
from skimage.measure import marching_cubes

V = lambda *a: np.array(a, np.float32)
rng = np.random.default_rng(7)
def rgb(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def esfera(p, c, r): return np.linalg.norm(p - c, axis=-1) - r
def elip(p, c, r): q = (p - c) / r; k = np.linalg.norm(q, axis=-1); return (k - 1) * min(r)
def caja(p, c, b, r): q = np.abs(p - c) - (V(*b) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def capsula(p, a, b, ra, rb): ab = b - a; h = np.clip(((p - a) @ ab) / max(float(ab @ ab), 1e-9), 0, 1); return np.linalg.norm(p - a - h[..., None] * ab, axis=-1) - (ra + (rb - ra) * h)
def toro(p, c, R, r, eje=1, ap=(1, 1, 1)):
    q = (p - c) / V(*ap); o = [i for i in range(3) if i != eje]; return np.hypot(np.hypot(q[..., o[0]], q[..., o[1]]) - R, q[..., eje]) - r
def gira(p, ang, eje, c=(0, 0, 0)):
    c = V(*c); p = p - c; s, k = np.sin(ang), np.cos(ang); i, j = [(1, 2), (2, 0), (0, 1)][eje]; q = p.copy(); q[..., i] = k * p[..., i] + s * p[..., j]; q[..., j] = -s * p[..., i] + k * p[..., j]; return q + c


def malla(sdf, color, lo, hi, paso, ao=(.05, .11, .2, .32), fuerza=.9):
    lo, hi = V(*lo), V(*hi); n = np.ceil((hi - lo) / paso).astype(int) + 1
    g = np.stack(np.meshgrid(*[lo[i] + paso * np.arange(n[i], dtype=np.float32) for i in range(3)], indexing="ij"), -1)
    d = np.concatenate([sdf(b) for b in np.array_split(g, max(1, n[0] // 24))]); v, f, _, _ = marching_cubes(d, 0.0, spacing=(paso,) * 3); v = v.astype(np.float32) + lo
    e = paso * .8; N = np.stack([sdf(v + e * np.eye(3, dtype=np.float32)[i]) - sdf(v - e * np.eye(3, dtype=np.float32)[i]) for i in range(3)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    o = np.zeros(len(v), np.float32); w = 1.0
    for h in ao: o += w * np.clip(h - sdf(v + N * h), 0, h) / h; w *= .72
    o = 1 - np.clip(o / 2.6 * fuerza, 0, .8); c = np.broadcast_to(color(v, N), v.shape).copy()
    c = c * o[:, None] ** V(.82, 1.0, 1.0) if c.ndim == 2 else c      # las sombras de contacto tiran a cálidas
    a, b, k = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    if (np.einsum("ij,ij->i", np.cross(b - a, k - a), N[f[:, 0]]) < 0).mean() > .5: f = f[:, ::-1]
    return v, N, np.clip(c, 0, 1), f.astype(np.uint32)


# ---------------------------------------------------------------- cabeza (radio ~1, mira a +z)
PIEL_A, PIEL_O = rgb("#ffd0ad"), rgb("#f7ba8c")
def cabeza(p):
    d = elip(p, V(0, .04, 0), (1.0, .94, .9)); q = p.copy(); q[..., 0] = np.abs(q[..., 0])
    d = smin(d, elip(q, V(.42, -.34, .36), (.5, .42, .44)), .3)                      # mofletes
    d = smin(d, elip(p, V(0, -.62, .34), (.4, .26, .36)), .3)                        # barbilla
    o = gira(q, .28, 1, (1.0, -.12, -.02)); oreja = smax(elip(o, V(1.02, -.12, -.02), (.2, .27, .13)), -elip(o, V(1.06, -.11, .12), (.115, .17, .11)), .05); d = smin(d, oreja, .07)
    return smin(d, elip(p, V(0, -.16, .97), (.085, .07, .08)), .07)
def piel(base):
    def c(p, n):
        r = np.exp(-((np.abs(p[:, 0]) - 1.04) ** 2 + (p[:, 1] + .12) ** 2) / .03) * .6 + np.exp(-(p[:, 0] ** 2 + (p[:, 1] + .16) ** 2 + (p[:, 2] - 1.03) ** 2) / .012) * .45
        return base * (1 - r[:, None] * .45) + V(1, .5, .42) * r[:, None] * .45
    return c

# ---------------------------------------------------------------- pelo
def mechon(pts, r0, r1, pico=1.0):
    """curva suave por los puntos; gruesa en el centro y en punta al final"""
    P = np.array(pts, np.float32); t = np.linspace(0, len(P) - 1, 9); i = np.clip(t.astype(int), 0, len(P) - 2); f = (t - i)[:, None]; g = lambda k: P[np.clip(k, 0, len(P) - 1)]
    a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); C = .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3); u = np.linspace(0, 1, 9)
    return [(C[k], C[k + 1], *(r1 + (r0 - r1) * (1 - u[m] ** 2.2) ** pico for m in (k, k + 1))) for k in range(8)]
def casco(p, grosor=.1):
    """capa de pelo pegada al cráneo, sin la cara"""
    d = elip(p, V(0, .1, -.06), (1.0 + grosor, .98 + grosor, .96 + grosor)); cara = elip(p, V(0, -.42, .95), (.86, .84, .9)); return smax(smax(d, -cara, .08), -.62 - p[..., 1] - .5 * np.clip(-p[..., 2], 0, 1), .1)
def junta(p, L, k):
    d = np.full(p.shape[:-1], 9, np.float32)
    for m in L:
        for s in m: d = smin(d, capsula(p, *s), k)
    return d

def pelo_chica():
    M = []; raya = V(.18, 1.1, .3)
    for s, xs in ((1, (.34, .58, .8, .97)), (-1, (.02, -.28, -.55, -.8, -.97))):            # flequillo abierto a un lado
        for j, x in enumerate(xs): z = float(np.sqrt(max(.04, 1.06 - x * x * .98))); M.append(mechon([raya + V(s * .03 * j, 0, -.12 * j), V((raya[0] + x) / 2, .98 - .05 * j, .5 + .25 * z), V(x, .58 - .03 * j, z * .98), V(x * 1.06 + s * .03, .2 - .1 * j - .02 * (j % 2), z * .96 + .02)], .235, .045, .55))
    for s in (1, -1): M.append(mechon([V(s * .82, .72, .5), V(s * 1.0, .3, .5), V(s * 1.03, -.15, .5), V(s * .95, -.55, .52)], .11, .02))      # patillas
    for a in np.linspace(-1.15, 1.15, 9): M.append(mechon([V(.15 * np.sin(a), 1.12, -.1), V(.75 * np.sin(a), .85, -.1 - .72 * np.cos(a)), V(1.0 * np.sin(a), .25, -.12 - .95 * np.cos(a)), V(.8 * np.sin(a), -.5, -.1 - .86 * np.cos(a))], .2, .06))
    def f(p):
        d = smin(casco(p, .07), junta(p, M, .065), .05); an = np.arctan2(p[..., 0] - .1, p[..., 1] + .3); return d + .008 * np.sin(an * 46 + 5 * p[..., 2])
    A, B, C = rgb("#c23c10"), rgb("#f2661a"), rgb("#ffa040")
    def c(p, n): t = np.clip(.5 + .42 * p[:, 1] + .2 * n[:, 2], 0, 1)[:, None]; r = (.5 + .5 * np.sin(np.arctan2(p[:, 0] - .1, p[:, 1] + .3) * 46 + 5 * p[:, 2]))[:, None]; return (A * (1 - t) + B * t) * (.9 + .1 * r) + .1 * C * r * t
    return f, c

def pelo_chico():
    """rizos: bolas enroscadas por toda la cabeza, más grandes arriba"""
    B = []; n = 150
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; r = np.sqrt(1 - y * y); a = i * 2.39996; d = V(r * np.cos(a), y, r * np.sin(a))
        if d[2] > .25 and d[1] < .52 - .1 * abs(d[0]): continue                                # la cara
        if d[1] < -.42 or (abs(d[0]) > .86 and d[1] < .12 and d[2] > -.25): continue           # nuca y orejas
        alto = max(0, d[1]); B.append((d * V(1.06, 1.05 + .24 * alto, 1.03) + V(0, .04, -.04 + .1 * alto) + rng.normal(0, .025, 3).astype(np.float32), .2 + .08 * alto + rng.uniform(-.02, .03), rng.normal(0, 1, 3)))
    for x, y, z, r in ((-.5, .68, .84, .24), (-.18, .62, .98, .25), (.16, .7, .97, .24), (.48, .68, .86, .23), (-.74, .5, .64, .2), (.74, .52, .64, .2), (.02, 1.0, .8, .27), (-.02, .47, 1.02, .13)): B.append((V(x, y, z), r, rng.normal(0, 1, 3)))
    def f(p):
        d = casco(p, .05)
        for c, r, e in B:
            q = p - c; m = np.linalg.norm(q, axis=-1); cerca = m < r + .3; e = e / np.linalg.norm(e); b = np.full(m.shape, 9, np.float32)
            if not cerca.any(): continue
            Q = q[cerca]; z = Q @ e.astype(np.float32); u = np.cross(e, [0, 1, .3]); u /= np.linalg.norm(u); w = np.cross(e, u); an = np.arctan2(Q @ w.astype(np.float32), Q @ u.astype(np.float32)); b[cerca] = m[cerca] - r + .024 * np.sin(z * 30 + an)      # surco en espiral
            d = smin(d, b, .05)
        return d
    A, C = rgb("#2e140b"), rgb("#7a3c1c")
    def c(p, n): t = np.clip(.3 + .3 * p[:, 1] + .35 * n[:, 1] + .12 * n[:, 2], 0, 1)[:, None]; return A * (1 - t) + C * t
    return f, c

# ---------------------------------------------------------------- torsos (origen en la cadera; el cuello está en y=1.0)
def torso_chico(p):
    d = smin(elip(p, V(0, .34, 0), (.5, .5, .4)), elip(p, V(0, .74, 0), (.42, .36, .33)), .2); q = p.copy(); q[..., 0] = np.abs(q[..., 0])
    d = smin(d, esfera(q, V(.34, .76, 0), .17), .12); d = smin(d, toro(p, V(0, -.03, 0), .4, .085, 1, (1.1, 1, .9)), .03)      # hombros y goma
    d = smin(d, elip(p, V(0, .88, -.26), (.42, .2, .26)), .06); d = smin(d, toro(gira(p, -.32, 0, (0, .93, 0)), V(0, .95, .02), .3, .1, 1, (1.15, 1, 1.05)), .04)      # capucha
    b = smax(caja(p, V(0, .2, .36), (.29, .17, .14), .06), elip(p, V(0, .34, 0), (.56, .56, .46)), .02); d = smin(d, b, .015)
    return d
def col_chico(p, n):
    A, B = rgb("#ff6a1f"), rgb("#e14d0c"); t = np.clip((p[:, 1] - .0) / .06, 0, 1)[:, None]; c = B * (1 - t) + A * t; h = np.clip((np.abs(p[:, 1] - .92 + .3 * p[:, 2]) < .03).astype(float), 0, 1)[:, None] * 0; return c * (1 - h)
def cordones(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); d = smin(capsula(q, V(.12, .86, .33), V(.14, .68, .4), .026, .026), capsula(q, V(.14, .68, .4), V(.13, .52, .44), .026, .026), .02); return np.minimum(d, capsula(q, V(.13, .5, .445), V(.13, .44, .45), .036, .036))
def torso_chica(p):
    d = smin(elip(p, V(0, .3, 0), (.42, .44, .34)), elip(p, V(0, .72, 0), (.36, .34, .29)), .2); q = p.copy(); q[..., 0] = np.abs(q[..., 0]); d = smin(d, esfera(q, V(.3, .75, 0), .145), .12); return smin(d, toro(p, V(0, .98, .02), .2, .06), .05)
def col_chica(p, n): t = (.5 + .5 * np.tanh(14 * np.sin(p[:, 1] * 30)))[:, None]; return rgb("#ffd21f") * (1 - t) + rgb("#fff6df") * t
def peto(p):
    q = p.copy(); q[..., 0] = np.abs(q[..., 0]); base = torso_chica(p); capa = smax(base - .045, -(base + .03), .01); forma = np.minimum(smax(p[..., 1] - .3, -9 * np.ones_like(p[..., 1]), .01), smax(caja(p, V(0, .46, .34), (.25, .22, .4), .06), -p[..., 2], .02)); d = smax(capa, forma, .03)
    d = smin(d, toro(p, V(0, .06, 0), .36, .1, 1, (1.08, 1, .92)), .08); d = smin(d, elip(p, V(0, -.08, 0), (.42, .2, .34)), .08)
    tir = np.minimum(capsula(q, V(.2, .62, .33), V(.27, .9, .16), .05, .05), np.minimum(capsula(q, V(.27, .9, .16), V(.25, .9, -.16), .05, .05), capsula(q, V(.25, .9, -.16), V(.12, .36, -.36), .05, .05))); d = smin(d, smax(tir, base - .07, .02), .02)
    return smin(d, smax(caja(p, V(0, .44, .36), (.13, .1, .12), .03), base - .075, .015), .01)
def col_peto(p, n): r = (.5 + .5 * np.sin(p[:, 0] * 70) * np.sin(p[:, 1] * 70))[:, None]; return rgb("#2f62c9") * (.94 + .08 * r)
def botones(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return elip(q, V(.2, .6, .385), (.055, .055, .035))

# ---------------------------------------------------------------- manos (muñeca en el origen; los dedos hacia +y, la palma a +z) y zapatillas (tobillo en el origen, punta a +z)
def mano(p):
    d = elip(p, V(0, .15, 0), (.145, .15, .085))
    for i, x in enumerate((-.1, -.033, .035, .1)): d = smin(d, capsula(p, V(x * .9, .2, 0), V(x * 1.35, .36 - .04 * abs(i - 1.4), .015), .045, .04), .03)
    return smin(smin(d, capsula(p, V(-.1, .1, .02), V(-.21, .22, .05), .05, .042), .04), capsula(p, V(0, -.06, 0), V(0, .08, 0), .085, .09), .05)
def puno(p):
    d = elip(p, V(0, .15, .0), (.15, .14, .13))
    for x in (-.1, -.034, .034, .1): d = smin(d, capsula(p, V(x, .24, -.01), V(x, .17, .12), .05, .047), .022)
    return smin(smin(d, capsula(p, V(-.13, .1, .06), V(-.03, .12, .16), .047, .045), .025), capsula(p, V(0, -.06, 0), V(0, .08, 0), .085, .09), .05)
def zapa(p): d = smin(elip(p, V(0, -.09, .2), (.17, .14, .28)), elip(p, V(0, -.05, .0), (.155, .16, .17)), .12); d = smin(d, capsula(p, V(0, -.02, .0), V(0, .08, -.01), .125, .125), .05); return smax(d, -.2 - p[..., 1], .03)
def suela(p): q = p.copy(); q[..., 1] = (q[..., 1] + .2) * 2.2; d = smin(elip(q, V(0, 0, .23), (.2, .13, .29)), elip(q, V(0, 0, 0), (.185, .13, .2)), .14); return smax(smax(d, -.25 - p[..., 1], .02), p[..., 1] + .145, .02)
def lazos(p): d = capsula(p, V(-.075, .03, .15), V(.075, .03, .15), .024, .024); return np.minimum(d, np.minimum(capsula(p, V(-.085, .018, .22), V(.085, .018, .22), .024, .024), capsula(p, V(-.085, -.005, .29), V(.085, -.005, .29), .024, .024)))

liso = lambda h: (lambda p, n: rgb(h))
pc, cc = pelo_chica(); po, co = pelo_chico(); cerca = ((-.8, -.5, -.7), (.8, 1.35, .75))
PIEZAS = {
    "chica.cabeza": (cabeza, piel(PIEL_A), (-1.4, -1.1, -1.1), (1.4, 1.2, 1.25), .045), "chico.cabeza": (cabeza, piel(PIEL_O), (-1.4, -1.1, -1.1), (1.4, 1.2, 1.25), .045),
    "chica.pelo": (pc, cc, (-1.35, -1.1, -1.35), (1.35, 1.45, 1.4), .032), "chico.pelo": (po, co, (-1.45, -.9, -1.45), (1.45, 1.75, 1.45), .034),
    "chico.torso": (torso_chico, col_chico, *cerca, .028), "chico.cordones": (cordones, liso("#fff4e4"), (-.3, .35, .1), (.3, 1, .6), .016),
    "chica.torso": (torso_chica, col_chica, *cerca, .018), "chica.peto": (peto, col_peto, *cerca, .022), "chica.botones": (botones, liso("#ffcf3a"), (-.35, .45, .25), (.35, .75, .5), .014),
    "chica.mano": (mano, liso("#ffd0ad"), (-.35, -.2, -.25), (.3, .5, .25), .017), "chica.puno": (puno, liso("#ffd0ad"), (-.3, -.2, -.25), (.3, .45, .3), .017),
    "chico.mano": (mano, liso("#f7ba8c"), (-.35, -.2, -.25), (.3, .5, .25), .017), "chico.puno": (puno, liso("#f7ba8c"), (-.3, -.2, -.25), (.3, .45, .3), .017),
    "chica.zapa": (zapa, liso("#ff4f8b"), (-.3, -.35, -.3), (.3, .3, .6), .02), "chico.zapa": (zapa, liso("#e8283c"), (-.3, -.35, -.3), (.3, .3, .6), .02),
    "suela": (suela, liso("#ffffff"), (-.3, -.35, -.3), (.3, .1, .6), .018), "lazos": (lazos, liso("#ffffff"), (-.2, -.1, .05), (.2, .12, .4), .013),
}
if __name__ == "__main__":
    cab, cuerpo = [], b""
    for n, (s, c, lo, hi, paso) in PIEZAS.items():
        v, N, col, f = malla(s, c, lo, hi, paso); lo = v.min(0); e = float((v - lo).max()); ancho = np.uint16 if len(v) < 65536 else np.uint32
        D = [np.round((v - lo) / e * 65535).astype(np.uint16).tobytes(), np.round(N * 127).astype(np.int8).tobytes(), np.round(col * 255).astype(np.uint8).tobytes(), f.astype(ancho).tobytes()]; o = []
        for b in D: cuerpo += b"\0" * (-len(cuerpo) % 4); o.append(len(cuerpo)); cuerpo += b
        cab.append({"n": n, "v": len(v), "i": f.size, "lo": lo.round(5).tolist(), "e": round(e, 5), "o": o, "g": int(ancho is np.uint32)}); print(n, len(v), "vértices")
    h = json.dumps(cab, separators=(",", ":")).encode(); h += b" " * (-len(h) % 4); open(sys.argv[1], "wb").write(struct.pack("<I", len(h)) + h + cuerpo); print(round((len(h) + len(cuerpo)) / 1e6, 2), "MB")
