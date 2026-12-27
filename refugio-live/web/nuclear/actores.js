// Los muñecos vivos: respiran, parpadean, hablan, andan y hacen gestos. Y el reloj de la función: temporizadores y animaciones.
import * as H from './three.js';
import { persona, sin, cos, min, max, abs, PI } from './modelo.js';
import { habla, volumen } from './sonido.js';
export const lerp = (a, b, k) => a + (b - a) * k, tope = (x, a = 0, b = 1) => max(a, min(b, x)), suave = k => k * k * (3 - 2 * k), frena = k => 1 - (1 - k) ** 3, acel = k => k * k, R = (a, b) => a + Math.random() * (b - a), elige = L => L[Math.floor(Math.random() * L.length)];
export const rebota = k => k < .73 ? (k / .73) ** 2 : k < .91 ? 1 - .12 * sin((k - .73) / .18 * PI) : 1 - .03 * sin((k - .91) / .09 * PI);

// ---------- reloj: todo va con T, así que «cortar ya» lo para todo de golpe ----------
export const reloj = { T: 0, tag: '' }; let tiempos = [], tweens = [];
export const dentroDe = (s, f, fijo) => { const q = { t: reloj.T + s, f, tag: reloj.tag, fijo }; tiempos.push(q); return q; };
export const anima = (d, f, fin) => { const q = { t0: reloj.T, d: max(.001, d), f, fin, tag: reloj.tag }; tweens.push(q); f(0); return q; };
export const para = q => { if (!q) return; const i = tweens.indexOf(q); if (i >= 0) tweens.splice(i, 1); const j = tiempos.indexOf(q); if (j >= 0) tiempos.splice(j, 1); };
export const cancela = tag => { tiempos = tiempos.filter(q => q.fijo || tag !== undefined && q.tag !== tag); tweens = tweens.filter(q => tag !== undefined && q.tag !== tag); };
const corre = (q, f, ...a) => { const g = reloj.tag; reloj.tag = q.tag; try { f(...a); } catch (e) { console.error(e); window.fallo = String(e.message || e).slice(0, 200); } reloj.tag = g; };
export function avanzaReloj(dt) {
  reloj.T += dt; const T = reloj.T;
  for (const q of [...tiempos].filter(q => q.t <= T).sort((a, b) => a.t - b.t)) { const i = tiempos.indexOf(q); if (i < 0) continue; tiempos.splice(i, 1); corre(q, q.f); }
  for (const q of [...tweens]) { if (!tweens.includes(q)) continue; const k = tope((T - q.t0) / q.d); corre(q, q.f, k); if (k >= 1) { const i = tweens.indexOf(q); if (i >= 0) tweens.splice(i, 1); if (q.fin) corre(q, q.fin); } }
}

// ---------- gestos: cambian la postura M; pueden devolver la boca ----------
const GES = {
  g(M, q, d, a) { const s = sin(q * 5.5 + a.f); M.aL = .78 + .26 * s; M.cL = -.95 - .22 * s; M.bL = .30; if (!a.p.utiles) { M.aR = .52 - .24 * s; M.cR = -.80 + .22 * s; M.bR = .28; } M.hz += .05 * s; },
  h(M) { M.bL = M.bR = .62; M.aL = M.aR = .30; M.cL = M.cR = -1.55; M.ceja = .8; M.hz = .16; return 't'; },
  r(M, q) { M.hy += .40 * sin(q * 9); M.enfado = .55; return 't'; }, n(M, q) { M.hx += .24 * abs(sin(q * 7)); return 's'; },
  p(M, q) { M.aL = 1.42 + .05 * sin(q * 14); M.cL = -.08; M.bL = .10; M.enfado = .4; M.ty = -.15; }, m(M, q) { M.aL = 1.30 + .10 * sin(q * 6); M.cL = -.12 + .08 * sin(q * 9); M.bL = .06 + .16 * sin(q * 4); M.enfado = .35; M.mx = .5; },
  w(M, q) { M.aL = 2.75; M.bL = .30 + .28 * sin(q * 12); M.cL = -.35; M.ceja = .5; return 'f'; },
  l(M, q) { M.s += .045 * abs(sin(q * 11)); M.hx = -.20; M.aL = M.aR = .62; M.cL = M.cR = -1.5; M.ojo = .35; M.ceja = .5; return 'f'; },
  v(M, q) { M.aL = 2.75; M.aR = 2.75; M.bL = M.bR = .34 + .20 * sin(q * 15); M.cL = M.cR = -.15; M.y += .11 * abs(sin(q * 8.5)); M.pL = M.pR = .2 * abs(sin(q * 8.5)); M.rL = M.rR = .3 * abs(sin(q * 8.5)); M.ceja = .7; return 'f'; },
  d(M, q) { M.aL = 2.35; M.aR = 2.35; M.cL = M.cR = -.9; M.bL = M.bR = .5; M.ojo = 1.55; M.ceja = 1; M.x += .014 * sin(q * 60); return 'd'; },
  t(M, q) { M.aR = .92; M.cR = -2.05; M.bR = -.12; M.hx = .06; M.hz = .13; M.mx = .5; M.my = .65; M.ceja = .35; M.hy = .1 * sin(q * 2); return 'n'; }, k(M, q) { M.aR = 2.55; M.cR = -1.5 + .14 * sin(q * 20); M.bR = -.05; M.hz = -.13; M.mx = -.3; M.my = .3; return 't'; },
  s(M, q) { const u = q < .34; M.aR = u ? 1.75 : .72; M.cR = u ? -.95 : -.30; M.bR = .22; M.y -= u ? -.03 : .025; M.hx = u ? -.08 : .14; M.enfado = .4; return q > .34 ? 's' : 'n'; },
  x(M, q) { const c = .45 * sin(q * 12); M.aL = M.aR = 1.2; M.cL = M.cR = -.75; M.bL = M.bR = c; M.hy += .30 * sin(q * 12); M.enfado = .9; return 't'; },
  S(M) { M.aR = 1.55; M.bR = .85; M.cR = -2.2; M.s = 1.03; M.hx = -.06; return 'n'; }, b(M, q) { const u = q * 8.1, s = sin(u); M.y += .05 * abs(s); M.ty = .35 * s; M.tz = .10 * s; M.hz = -.16 * s; M.aL = 1.5 + 1.1 * s; M.aR = 1.5 - 1.1 * s; M.cL = M.cR = -.9; M.pL = .28 * max(0, s); M.pR = .28 * max(0, -s); M.rL = .5 * max(0, s); M.rR = .5 * max(0, -s); return 'f'; },
  z(M, q, d, a) { const u = q * 2.1 + a.f; M.aL = 1.55 + .14 * sin(u); M.aR = 1.45 + .14 * sin(u + 1.7); M.bL = M.bR = .06; M.cL = M.cR = -.12; M.hz = .20 * sin(u * .7); M.tz = .06 * sin(u); return 'd'; },
  c(M, q) { M.aL = M.aR = 1.05; M.cL = M.cR = -2.1; M.bL = M.bR = -.22; M.hx = .26; M.ceja = .7; M.enfado = -.9; M.ojo = .12; M.s += .02 * sin(q * 30); return 't'; }, a(M, q) { M.hx = .42; M.enfado = -.8; M.ceja = .3; M.aL = M.aR = -.05; M.cL = M.cR = -.08; M.tx = .10; return 't'; },
  e(M, q) { M.pL = .95 * sin(q * 24); M.pR = -.95 * sin(q * 24); M.rL = .5 + .5 * sin(q * 24); M.rR = .5 - .5 * sin(q * 24); M.aL = 2.5 + .5 * sin(q * 21); M.aR = 2.5 - .5 * sin(q * 21); M.ojo = 1.5; M.ceja = 1; return 'd'; },
  i(M) { M.hx = -.42; M.my = .8; M.ojo = 1.45; M.ceja = 1; M.aL = .3; M.aR = 2.0; M.cR = -.2; M.bR = .1; return 'd'; } };      // i: señala al cielo

const _q = new H.Quaternion(), _e = new H.Euler(), _c = new H.Vector3();
export const vivos = new Set();
export class Actor {
  constructor(p, user = '', o = {}) { Object.assign(this, { p, user, f: R(0, 9), parp: R(.5, 4), pos: { x: 0, y: 0, z: 0 }, ry: 0, ryM: 0, rot: { x: 0, z: 0 }, giro: 0, g: '', g0: 0, gf: 0, anda: 0, paso: 0, ritmo: 11, cara: 'n', mira: { x: 0, y: 0 }, voz: '', esca: 1, est: 1, vel: 13, tag: reloj.tag, an: null }, o); this.ry = this.ryM; vivos.add(this); }
  en(grupo) { this.grupo = grupo; grupo.s.add(this.p.raiz); return this; }
  pon(g, d = 1) { this.g = g; this.g0 = reloj.T; this.gf = reloj.T + d; return this; }
  quieto() { this.gf = 0; return this; }
  en_(x, y, z) { this.pos = { x, y, z }; return this; }
  va(P, d, fin, o = {}) {      // camina hasta un sitio
    para(this.an); const a = { ...this.pos }, b = { x: P.x, y: P.y ?? a.y, z: P.z }, L = Math.hypot(b.x - a.x, b.z - a.z); if (L > .05 && !o.sinGiro) { const g = Math.atan2(b.x - a.x, b.z - a.z); this.ryM = b.z - a.z > -.6 ? tope(g, -1.12, 1.12) : g; } this.anda = o.anda ?? min(1, .45 + L / d * .28); this.ritmo = o.ritmo ?? min(20, 6 + L / d * 5.2);
    const E = o.curva || (k => k < .85 ? k * 1.06 : lerp(.901, 1, frena((k - .85) / .15))); this.an = anima(d, k => { const e = E(k); this.pos.x = lerp(a.x, b.x, e); this.pos.y = lerp(a.y, b.y, tope(e * 1.4 - .1)); this.pos.z = lerp(a.z, b.z, e); }, () => { this.anda = 0; this.an = null; if (o.mira !== undefined) this.ryM = o.mira; fin && fin(); }); return this;
  }
  mueve(d, f, fin) { para(this.an); const a = { ...this.pos }; this.an = anima(d, k => f(k, a), () => { this.an = null; fin && fin(); }); return this; }
  vive(dt, vol) {
    const T = reloj.T, t = T + this.f, p = this.p, M = { x: 0, y: 0, tx: 0, tz: 0, ty: 0, bL: .17 + .02 * sin(t * 1.7), bR: .17 + .02 * sin(t * 1.7 + 1), aL: .08 + .05 * sin(t * 1.1), aR: .08 + .05 * sin(t * 1.3 + 2), cL: -.28, cR: -.28, gL: 0, gR: 0, pL: 0, pR: 0, rL: 0, rR: 0, hz: .035 * sin(t * .8), hx: .02 * sin(t * 1.9), hy: .05 * sin(t * .55), s: 1 + .010 * sin(t * 2.4), mx: this.mira.x + .12 * sin(t * .9) * sin(t * .37), my: this.mira.y, ojo: 1, ceja: 0, enfado: this.enfado || 0 };
    let boca = this.cara, kb = 0; if (p.utiles && !this.base) { M.aR = .74; M.cR = -.88; M.bR = .26; } if (this.base) this.base(M, t);
    if (this.anda > .01) { const w = this.anda; this.paso += dt * this.ritmo; const c = sin(this.paso), e = cos(this.paso); M.pL = .80 * c * w; M.pR = -.80 * c * w; M.rL = max(0, e) * .95 * w; M.rR = max(0, -e) * .95 * w; M.y += .045 * (1 - abs(c)) * w; M.tz += .045 * c * w; M.tx += .07 * w; M.aL = -.65 * c * w; M.cL = -.55; if (!p.utiles) { M.aR = .65 * c * w; M.cR = -.55; } }
    if (habla.quien && habla.quien === this.voz && T < habla.fin) { boca = vol > .07 ? 'a' : 'n'; kb = vol; M.hx += .05 * sin(T * 6.3) - .05 * vol; M.hy += .08 * sin(T * 2.3 + this.f); M.ceja += .30 * vol; M.s += .014 * vol; }
    if (T < this.gf) { const b = GES[this.g]?.(M, T - this.g0, this.gf - this.g0, this); if (b && boca !== 'a') boca = b; }
    this.parp -= dt; if (this.parp < 0) this.parp = R(1.8, 4.6); if (this.parp < .10) M.ojo = min(M.ojo, .02); if (this.extra) boca = this.extra(M, t, boca) || boca;
    p.boca(boca, kb); p.mueve(M, dt, this.vel); let d = (this.ryM - this.ry) % (2 * PI); if (d > PI) d -= 2 * PI; if (d < -PI) d += 2 * PI; this.ry += d * (1 - Math.exp(-dt * 9));
    const { x, y, z } = this.pos, r = p.raiz, s = p.q.alto * this.esca, ry = this.ry + this.giro; r.scale.set(s / Math.sqrt(this.est), s * this.est, s / Math.sqrt(this.est));
    if (this.rot.x || this.rot.z) { _q.setFromEuler(_e.set(this.rot.x, 0, this.rot.z)); r.quaternion.setFromEuler(_e.set(0, ry, 0)).premultiply(_q); _c.set(0, .78 * s, 0).applyQuaternion(_q); r.position.set(x - _c.x, y + .78 * s - _c.y, z - _c.z); } else { r.position.set(x, y, z); r.rotation.set(0, ry, 0); }
  }
  cambia(p) { const v = this.p; v.suelta(); v.raiz.parent?.remove(v.raiz); Object.assign(p.P, v.P); this.p = p; this.grupo.s.add(p.raiz); guardaP(v); return this; }
  fuera() { para(this.an); vivos.delete(this); this.p.suelta(); this.p.raiz.parent?.remove(this.p.raiz); this.p.raiz.visible = true; if (!this.suelto) guardaP(this.p); }
}

// ---------- almacén de muñecos: hacer uno cuesta un poco, así que se guardan los últimos ----------
const alma = new Map(), MAX = 26; const llave = (u, o) => u + '|' + JSON.stringify(o || {});
export function muneco(u, o) { const k = llave(u, o), L = alma.get(k); if (L) { alma.delete(k); return L; } const p = persona(u, o); p.k = k; return p; }
export const prepara = (u, o) => { const k = llave(u, o); if (alma.has(k) || [...vivos].some(a => a.p.k === k)) return false; guardaP(muneco(u, o)); return true; };
function guardaP(p) { if (!p.k || alma.has(p.k)) return p.copia || p.tira(); alma.set(p.k, p); while (alma.size > MAX) { const [k, q] = alma.entries().next().value; alma.delete(k); q.tira(); } }
// copia barata de un muñeco (comparte la geometría): para multitudes
export function copia(p) {
  const raiz = p.raiz.clone(true), A = [], B = [], h = {}; p.raiz.traverse(o => A.push(o)); raiz.traverse(o => B.push(o)); const M = new Map(A.map((o, i) => [o, B[i]])); for (const n in p.h) h[n] = M.get(p.h[n]);
  const q = Object.create(p); let boca = ''; Object.assign(q, { h, raiz, P: { ...p.P }, k: null, copia: true, utiles: null }); q.boca = (n, k = 1) => { if (n !== boca) { boca = n; for (const i of 'nstafd') h['b_' + i].visible = i === n; } if (n === 'a') h.b_a.scale.set(.80 + .35 * k, .22 + .98 * k, 1); }; q.mueve = p.mueveDe(q); return q;
}
