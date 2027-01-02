// Un muñeco: piezas esculpidas + brazos, piernas y coletas que se doblan en cada fotograma. Todo está pensado con la pared a la
// derecha, en x = 0; el chico es el mismo sistema puesto del revés (escala -1).
import * as T from 'three';
import { cara } from './caras.js';
import { POSES } from './poses.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Q = () => new T.Quaternion(), ARR = V(0, 1, 0);
export function lee(buf) {
  const n = new DataView(buf).getUint32(0, true), L = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), b = 4 + n, out = {};
  for (const c of L) {
    const g = new T.BufferGeometry(), q = new Uint16Array(buf, b + c.o[0], c.v * 3), p = new Float32Array(c.v * 3), col = new Uint8Array(buf, b + c.o[2], c.v * 3), lin = new Float32Array(c.v * 3), k = new T.Color();
    for (let i = 0; i < c.v * 3; i++) p[i] = q[i] / 65535 * c.e + c.lo[i % 3];
    for (let i = 0; i < c.v; i++) { k.setRGB(col[i * 3] / 255, col[i * 3 + 1] / 255, col[i * 3 + 2] / 255, T.SRGBColorSpace); lin.set([k.r, k.g, k.b], i * 3); }
    g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('normal', new T.BufferAttribute(new Int8Array(buf, b + c.o[1], c.v * 3), 3, true)); g.setAttribute('color', new T.BufferAttribute(lin, 3));
    g.setIndex(new T.BufferAttribute(c.g ? new Uint32Array(buf, b + c.o[3], c.i) : new Uint16Array(buf, b + c.o[3], c.i), 1)); out[c.n] = g;
  }
  return out;
}
function mat(rough, extra = {}) { return new T.MeshPhysicalMaterial({ vertexColors: true, roughness: rough, metalness: 0, sheen: .12, sheenRoughness: .6, sheenColor: new T.Color('#ffffff'), ...extra }); }

/** tubo que sigue una curva; radio(u, ángulo) y color(u) */
class Tubo {
  constructor(largo, ancho, radio, color, m) {
    this.l = largo; this.a = ancho; this.radio = radio; const n = (largo + 1) * (ancho + 1); this.g = new T.BufferGeometry(); this.p = new Float32Array(n * 3); this.n = new Float32Array(n * 3); const c = new Float32Array(n * 3), idx = []; this.r = new Float32Array(n); this.cs = []; 
    for (let j = 0; j <= ancho; j++) { const t = j / ancho * Math.PI * 2; this.cs.push([Math.cos(t), Math.sin(t)]); }
    for (let i = 0; i <= largo; i++) for (let j = 0; j <= ancho; j++) { const u = i / largo, k = i * (ancho + 1) + j; this.r[k] = radio(u, j / ancho * Math.PI * 2); const q = color(u, j / ancho * Math.PI * 2); c.set([q.r, q.g, q.b], k * 3); if (i < largo && j < ancho) { const d = k + ancho + 1; idx.push(k, k + 1, d, k + 1, d + 1, d); } }
    this.g.setAttribute('position', new T.BufferAttribute(this.p, 3).setUsage(T.DynamicDrawUsage)); this.g.setAttribute('normal', new T.BufferAttribute(this.n, 3).setUsage(T.DynamicDrawUsage)); this.g.setAttribute('color', new T.BufferAttribute(c, 3)); this.g.setIndex(idx);
    this.m = new T.Mesh(this.g, m); this.m.frustumCulled = false; this.m.castShadow = true; this.m.receiveShadow = true;
    this.P = Array.from({ length: largo + 1 }, () => V()); this.t = V(); this.x = V(); this.y = V();
  }
  /** pone la curva: f(u, destino) */
  pon(f, lado) {
    const { l, a, P, t, x, y, p, n, r, cs } = this, w = a + 1; for (let i = 0; i <= l; i++) f(i / l, P[i]);
    x.copy(lado);
    for (let i = 0; i <= l; i++) {
      t.subVectors(P[Math.min(l, i + 1)], P[Math.max(0, i - 1)]).normalize(); x.addScaledVector(t, -x.dot(t)).normalize(); y.crossVectors(t, x); const o = P[i], i0 = Math.max(0, i - 1) * w, i1 = Math.min(l, i + 1) * w, paso = P[Math.min(l, i + 1)].distanceTo(P[Math.max(0, i - 1)]) || 1e-4;
      for (let j = 0; j <= a; j++) {
        const k = i * w + j, c = cs[j][0], s = cs[j][1], q = r[k], dr = (r[i1 + j] - r[i0 + j]) / paso, da = (r[i * w + (j + 1) % a] - r[i * w + (j + a - 1) % a]) / (4 * Math.PI / a) / (q || 1e-3), nc = c + da * s, ns = s - da * c, e = k * 3;
        p[e] = o.x + (x.x * c + y.x * s) * q; p[e + 1] = o.y + (x.y * c + y.y * s) * q; p[e + 2] = o.z + (x.z * c + y.z * s) * q;
        const nx = x.x * nc + y.x * ns - t.x * dr, ny = x.y * nc + y.y * ns - t.y * dr, nz = x.z * nc + y.z * ns - t.z * dr, m = 1 / (Math.hypot(nx, ny, nz) || 1); n[e] = nx * m; n[e + 1] = ny * m; n[e + 2] = nz * m;
      }
    }
    this.g.attributes.position.needsUpdate = this.g.attributes.normal.needsUpdate = true;
  }
}
const suave = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, C = h => new T.Color(h), mezcla = (a, b, t) => a.clone().lerp(b, t);

const CAMPOS = ['px', 'py', 'pz', 'yaw', 'lean', 'roll', 'hy', 'hp', 'hr', 'lhx', 'lhy', 'lhz', 'rhx', 'rhy', 'rhz', 'lfx', 'lfy', 'lfz', 'lfg', 'lfi', 'rfx', 'rfy', 'rfz', 'rfg', 'rfi', 'rojo', 'palma', 'estira'];

export class Muneco {
  constructor(piezas, chica) {
    this.chica = chica; const q = chica ? 'chica.' : 'chico.', G = this.raiz = new T.Group(); this.dentro = new T.Group(); G.add(this.dentro); this.v = {}; this.vel = {}; this.pose = 'espera'; this.t = 0; this.golpe = 0; this.vgolpe = 0; this.ahora = ''; this.parpadea = 2; this.escala = 1;
    const malla = (n, m, padre) => { const x = new T.Mesh(piezas[n], m); x.castShadow = true; x.receiveShadow = true; padre.add(x); return x; }, D = this.dentro;
    this.mpiel = mat(.5, { sheenColor: C('#ffb090'), sheen: .7, clearcoat: .12, clearcoatRoughness: .5 }); const tela = mat(.82), pelo = mat(.45, { sheen: .05, clearcoat: .25, clearcoatRoughness: .35 }), goma = mat(.38, { clearcoat: .3, clearcoatRoughness: .3 });
    this.cabeza = new T.Group(); this.torso = new T.Group(); D.add(this.cabeza, this.torso);
    malla(q + 'cabeza', this.mpiel, this.cabeza); malla(q + 'pelo', pelo, this.cabeza); malla(q + 'torso', tela, this.torso);
    if (chica) { malla('chica.peto', tela, this.torso); malla('chica.botones', new T.MeshStandardMaterial({ vertexColors: true, metalness: .7, roughness: .3 }), this.torso); } else malla('chico.cordones', tela, this.torso);
    // la cara va en la parte de delante de la cabeza, un pelín por fuera
    const g = piezas[q + 'cabeza'], p = g.attributes.position, n = g.attributes.normal, ix = [], sitio = new Float32Array(p.count * 3), uv = new Float32Array(p.count * 2);
    for (let i = 0; i < p.count; i++) { sitio.set([p.getX(i) + n.getX(i) * .006, p.getY(i) + n.getY(i) * .006, p.getZ(i) + n.getZ(i) * .006], i * 3); uv[i * 2] = p.getX(i) / 2.1 + .5; uv[i * 2 + 1] = p.getY(i) / 2.1 + .5; }
    for (let i = 0; i < g.index.count; i += 3) { const a = [0, 1, 2].map(k => g.index.getX(i + k)); if (a.every(k => p.getZ(k) > .12 && Math.abs(p.getX(k)) < .99)) ix.push(...a); }
    const f = new T.BufferGeometry(); f.setAttribute('position', new T.BufferAttribute(sitio, 3)); f.setAttribute('normal', n); f.setAttribute('uv', new T.BufferAttribute(uv, 2)); f.setIndex(ix);
    this.mcara = new T.MeshPhysicalMaterial({ transparent: true, roughness: .35, clearcoat: .25, clearcoatRoughness: .3, polygonOffset: true, polygonOffsetFactor: -2 }); const mc = new T.Mesh(f, this.mcara); mc.renderOrder = 2; this.cabeza.add(mc); this.pon_cara('normal');
    // manos, pies
    this.manos = [1, -1].map(s => { const o = new T.Group(); o.userData.s = s; const e = new T.Group(); e.scale.set(s * 1.12, 1.12, 1.12); o.add(e); o.abierta = malla(q + 'mano', this.mpiel, e); o.puno = malla(q + 'puno', this.mpiel, e); o.q = Q(); D.add(o); return o; });
    this.pies = [1, -1].map(s => { const o = new T.Group(), e = new T.Group(); e.scale.set(s * 1.15, 1.15, 1.15); o.add(e); malla(q + 'zapa', goma, e); malla('suela', goma, e); malla('lazos', tela, e); D.add(o); return o; });
    // brazos y piernas
    const piel = C(chica ? '#ffd0ad' : '#f7ba8c'), manga = C(chica ? '#ffd21f' : '#ff6a1f'), crema = C('#fff6df'), puno = C(chica ? '#fff6df' : '#e14d0c'), tej = C('#2f62c9'), tej2 = C('#7fa6ef'), cal = C('#ffffff'), pan = C('#3a4262'), pan2 = C('#2b314c');
    const rb = u => u > .84 ? .135 + .03 * Math.sin((u - .84) / .16 * Math.PI) : .16 - .03 * u + .02 * Math.exp(-((u - .76) ** 2) / .004), cb = u => u > .84 ? puno : chica ? (Math.sin(u * 32) > .1 ? crema : manga) : manga;
    this.brazos = [0, 1].map(() => { const t = new Tubo(22, 16, rb, cb, tela); D.add(t.m); return t; });
    const rp = chica ? u => u < .42 ? .225 + .03 * suave(.1, .36, u) : u < .46 ? .2 : u < .74 ? .125 + .02 * Math.sin((u - .46) / .28 * Math.PI) : u < .79 ? .155 : .14 : u => u > .86 ? .145 + .02 * Math.sin((u - .86) / .14 * Math.PI) : .225 - .035 * u + .022 * Math.exp(-((u - .8) ** 2) / .003);
    const cp = chica ? u => u < .36 ? tej : u < .44 ? tej2 : u < .74 ? piel : u > .8 && u < .88 ? C('#ff4f8b') : cal : u => u > .86 ? pan2 : pan;
    this.piernas = [0, 1].map(() => { const t = new Tubo(30, 16, rp, cp, chica ? mat(.65) : tela); D.add(t.m); return t; });
    // cuello
    this.cuello = new T.Mesh(new T.CylinderGeometry(.16, .18, .4, 16), new T.MeshPhysicalMaterial({ color: piel, roughness: .5 })); D.add(this.cuello);
    if (chica) {
      const A = C('#c94412'), B = C('#ff8a2a'), raya = (u, a) => mezcla(A, B, .35 + .5 * suave(.1, 1, u) + .15 * Math.cos(a * 7 + u * 4));
      this.coletas = [1, -1].map(s => {
        const t = new Tubo(26, 42, (u, a) => (.33 * Math.sin(Math.PI * Math.min(1, .2 + u * .5) ) * (1 - suave(.45, 1, u) * .93)) * (1 + .09 * Math.cos(a * 7 + u * 4) + .03 * Math.cos(a * 15)) * (u < .02 ? .55 : 1), raya, pelo); D.add(t.m);
        const lazo = new T.Mesh(new T.TorusGeometry(.2, .1, 12, 24), new T.MeshPhysicalMaterial({ color: '#25c9b0', roughness: .6, sheen: .5 })); lazo.castShadow = true; this.cabeza.add(lazo); lazo.position.set(s * 1.04, .5, -.28); lazo.rotation.set(0, Math.PI / 2, 0); lazo.rotation.z = s * .5; return { s, t, N: Array.from({ length: 6 }, (_, i) => ({ p: V(s * (1 + i * .1), 3 - i * .3, 0), a: V(s * (1 + i * .1), 3 - i * .3, 0) })) };
      });
    }
    // copa
    const perfil = [[0, 0], [.2, 0], [.21, .05], [.15, .09], [.06, .13], [.05, .24], [.1, .3], [.22, .4], [.27, .55], [.28, .7], [.25, .7], [.24, .56], [.18, .42], [0, .36]].map(a => new T.Vector2(...a)), oro = new T.MeshStandardMaterial({ color: '#ffb81f', metalness: .75, roughness: .22 });
    this.copa = new T.Group(); this.copa.add(new T.Mesh(new T.LatheGeometry(perfil, 28), oro)); for (const s of [1, -1]) { const a = new T.Mesh(new T.TorusGeometry(.12, .032, 8, 18), oro); a.position.set(s * .31, .53, 0); this.copa.add(a); }
    const es = new T.Shape(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 + Math.PI / 2, r = i % 2 ? .05 : .11; es[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } const em = new T.Mesh(new T.ShapeGeometry(es), new T.MeshBasicMaterial({ color: '#fff7c8' })); em.position.set(0, .55, .29); this.copa.add(em);
    this.copa.scale.setScalar(.95); this.copa.traverse(o => { o.castShadow = true; }); this.tcopa = 0; D.add(this.copa);
    this.w = { S: [V(), V()], H: [V(), V()], E: V(), A: V(), d: V(), c: V(), R: Q(), q: Q(), q2: Q(), m: new T.Matrix4(), e: new T.Euler(), P: V(), N: V(), x: V(), y: V(), z: V() };
    this.cab = V(); this.yawR = 0; this.salta(1);
  }
  pon_cara(n) { if (n === this.ahora) return; this.ahora = n; this.mcara.map = cara(n, this.chica); this.mcara.needsUpdate = true; }
  /** cambia de pose; con `otra`, vuelve a empezar aunque sea la misma */
  haz(p, otra) { if (p === this.pose && !otra) return; if (p !== this.pose || otra) this.t = 0; this.pose = p; const o = this.destino(); while (o.yaw - this.v.yaw > Math.PI) this.v.yaw += 2 * Math.PI; while (o.yaw - this.v.yaw < -Math.PI) this.v.yaw -= 2 * Math.PI; }
  pega(f = 1) { this.vgolpe += 9 * f; }
  destino() { const o = POSES[this.pose](this.t, this); return o; }
  salta() { const o = this.destino(); for (const k of CAMPOS) { this.v[k] = o[k] || 0; this.vel[k] = 0; } this.mueve(0); }
  mueve(dt) {
    this.t += dt; const o = this.destino(), v = this.v, W = o.k || 15, pasos = Math.max(1, Math.ceil(dt / .009)), h = dt / pasos;
    for (let n = 0; n < pasos; n++) { for (const k of CAMPOS) { const a = W * W * ((o[k] || 0) - v[k]) - 2 * W * (o.am || .82) * this.vel[k]; this.vel[k] += a * h; v[k] += this.vel[k] * h; } this.vgolpe += (-260 * this.golpe - 17 * this.vgolpe) * h; this.golpe += this.vgolpe * h; }
    // parpadeo
    this.parpadea -= dt; if (this.parpadea < -.12) this.parpadea = 1.6 + Math.random() * 3; this.pon_cara(this.parpadea < 0 && o.cara === 'normal' ? 'parpadeo' : o.cara);
    this.mpiel.color.setRGB(1, 1 - .5 * v.rojo, 1 - .58 * v.rojo); this.cuello.material.color.set(this.chica ? '#ffd0ad' : '#f7ba8c').multiply(this.mpiel.color);
    const w = this.w, { R, P, S, H } = w, g = this.golpe, es = 1 + v.estira; P.set(v.px + g * .34, v.py, v.pz);
    R.setFromEuler(w.e.set(v.lean + Math.abs(g) * .1, v.yaw, v.roll, 'YXZ')); this.torso.position.copy(P); this.torso.quaternion.copy(R); this.torso.scale.set(1 / Math.sqrt(es), es, 1 / Math.sqrt(es));
    const cu = w.A.set(0, es, 0).applyQuaternion(R).add(P); this.cabeza.quaternion.setFromEuler(w.e.set(v.hp, v.yaw + v.hy, v.hr, 'YXZ')); this.cabeza.position.set(0, .87, .06).applyQuaternion(this.cabeza.quaternion).add(cu); this.cab.copy(this.cabeza.position);
    this.cuello.position.copy(cu); this.cuello.quaternion.copy(R);
    for (let i = 0; i < 2; i++) {
      const s = i ? -1 : 1, l = i ? 'r' : 'l';
      // brazo
      const h0 = S[i].set(s * (this.chica ? .33 : .37), .78 * es, 0).applyQuaternion(R).add(P), m = H[i].set(v[l + 'hx'] + (o.pared ? 0 : g * .34), v[l + 'hy'], v[l + 'hz']); this.codo(h0, m, .5, .46, w.d.set(s * .7, -.55, -.5).applyQuaternion(w.q2.setFromEuler(w.e.set(0, v.yaw, 0)))); const e = w.E; 
      w.c.set(2 * e.x - (h0.x + m.x) / 2, 2 * e.y - (h0.y + m.y) / 2, 2 * e.z - (h0.z + m.z) / 2); const c = w.c; const B = (u, d) => { const a = (1 - u) * (1 - u), b = 2 * u * (1 - u), k = u * u; d.set(h0.x * a + c.x * b + m.x * k, h0.y * a + c.y * b + m.y * k, h0.z * a + c.z * b + m.z * k); }; this.brazos[i].pon(B, w.x.set(0, .2, 1));
      const M = this.manos[i]; M.position.copy(m); w.y.subVectors(m, c).normalize(); w.z.set(-s * 1, 0, .25).applyQuaternion(R); w.x.crossVectors(w.y, w.z).normalize(); w.z.crossVectors(w.x, w.y); w.q.setFromRotationMatrix(w.m.makeBasis(w.x, w.y, w.z));
      if (v.palma > .01) { w.y.set(.18, 1, s * -.12 * 0).normalize(); w.z.set(1, -.18, 0).normalize(); w.x.crossVectors(w.y, w.z); w.q.slerp(w.q2.setFromRotationMatrix(w.m.makeBasis(w.x, w.y, w.z)), Math.min(1, v.palma)); }
      M.q.slerp(w.q, 1 - Math.exp(-dt * 26)); if (!dt) M.q.copy(w.q); M.quaternion.copy(M.q); M.abierta.visible = !(M.puno.visible = !!o[l + 'puno']);
      // pierna
      const k0 = w.N.set(s * .21, .02, 0).applyQuaternion(R).add(P), f = w.P2 || (w.P2 = V()); f.set(v[l + 'fx'], v[l + 'fy'] + .27, v[l + 'fz']); this.codo(k0, f, .5, .47, w.d.set(s * .22, .1, 1).applyQuaternion(w.q2.setFromEuler(w.e.set(0, v.yaw, 0))));
      const r = w.E, kx = 2 * r.x - (k0.x + f.x) / 2, ky = 2 * r.y - (k0.y + f.y) / 2, kz = 2 * r.z - (k0.z + f.z) / 2, K = (u, d) => { const a = (1 - u) * (1 - u), b = 2 * u * (1 - u), q = u * u; d.set(k0.x * a + kx * b + f.x * q, k0.y * a + ky * b + f.y * q, k0.z * a + kz * b + f.z * q); }; this.piernas[i].pon(K, w.x.set(0, .2, 1));
      const F = this.pies[i]; F.position.copy(f); F.quaternion.setFromEuler(w.e.set(v[l + 'fi'], v[l + 'fg'], 0, 'YXZ'));
    }
    // copa
    this.tcopa += ((o.copa ? 1 : 0) - this.tcopa) * (1 - Math.exp(-dt * 16)); this.copa.visible = this.tcopa > .03; if (this.copa.visible) { const M = this.manos[1]; this.copa.position.set(0, o.copa === 2 ? .12 : .2, .1).applyQuaternion(M.quaternion).add(M.position); this.copa.rotation.set(0, v.yaw * .6, Math.sin(this.t * 7) * .1); this.copa.scale.setScalar(.95 * this.tcopa); }
    if (this.coletas) this.pelo(dt);
  }
  /** articulación intermedia (codo o rodilla), con estirón de dibujos animados si no llega */
  codo(a, b, l1, l2, polo) {
    const E = this.w.E, d = this.w.y.subVectors(b, a), L = Math.max(.05, d.length()); d.divideScalar(L); const k = Math.max(1, L / (l1 + l2) * 1.02), p = l1 * k, q = l2 * k, x = (L * L + p * p - q * q) / (2 * L), h = Math.sqrt(Math.max(0, p * p - x * x)), n = this.w.z.copy(polo).addScaledVector(d, -polo.dot(d)).normalize(); E.copy(a).addScaledVector(d, x).addScaledVector(n, h);
  }
  pelo(dt) {
    const n = Math.max(1, Math.round(dt / .012)), h = dt ? dt / n : 0, a = this.w.A, b = this.w.d;
    for (const c of this.coletas) {
      const N = c.N; a.set(c.s * 1.06, .5, -.28).applyQuaternion(this.cabeza.quaternion).add(this.cabeza.position); b.set(c.s * 1, -.1, -.35).applyQuaternion(this.cabeza.quaternion).normalize();
      if (!dt) N.forEach((q, i) => { q.p.copy(a).addScaledVector(b, .3 * Math.min(i, 1.5)); q.p.y -= .28 * Math.max(0, i - 1); q.a.copy(q.p); });
      if (N[0].p.distanceTo(a) > 2.5) { const d = a.clone().sub(N[0].p); N.forEach(q => { q.p.add(d); q.a.add(d); }); }
      for (let s = 0; s < n; s++) {
        for (let i = 2; i < 6; i++) { const q = N[i], x = q.p.x, y = q.p.y, z = q.p.z, f = .965; q.p.set(x + (x - q.a.x) * f, y + (y - q.a.y) * f - 15 * h * h, z + (z - q.a.z) * f); q.a.set(x, y, z); }
        N[0].p.copy(a); N[0].a.copy(a); N[1].p.copy(a).addScaledVector(b, .26); N[1].a.copy(N[1].p);
        for (let r = 0; r < 4; r++) for (let i = 2; i < 6; i++) { const u = N[i - 1].p, q = N[i].p; this.w.c.subVectors(q, u); const L = this.w.c.length() || 1e-3; q.copy(u).addScaledVector(this.w.c, .31 / L); this.w.c.subVectors(q, this.cabeza.position); const m = this.w.c.length(); if (m < 1.2) q.copy(this.cabeza.position).addScaledVector(this.w.c, 1.2 / m); if (q.x > -.1) q.x = -.1; if (q.y < .2) q.y = .2; }
      }
      const f = (u, d) => { const t = u * 4.999, i = Math.floor(t), k = t - i, g = j => N[Math.min(5, Math.max(0, j))].p, A = g(i - 1), B = g(i), C = g(i + 1), D = g(i + 2), m = (x, y, z, w) => .5 * (2 * y + (z - x) * k + (2 * x - 5 * y + 4 * z - w) * k * k + (3 * y - x - 3 * z + w) * k * k * k); d.set(m(A.x, B.x, C.x, D.x), m(A.y, B.y, C.y, D.y), m(A.z, B.z, C.z, D.z)); }; c.t.pon(f, b.set(0, .3, 1));
    }
  }
}
