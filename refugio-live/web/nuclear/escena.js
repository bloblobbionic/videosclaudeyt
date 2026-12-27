// El escenario: fotos del búnker en capas (cada luz es una foto aparte y aquí se suman) y, entre capa y capa, los muñecos en 3D de verdad.
import * as H from './three.js';
import { PI, sin, cos, min, max } from './modelo.js';
export const ANCHO = 1080, ALTO = 1920, MARGEN = 60;
export const SITIO = { marca: { x: .47, y: 0, z: .10 }, entrada: { x: 1.82, y: 0, z: .50 }, mesa: { x: -.80, y: .40, z: -.44 }, lado: { x: -.24, y: .34, z: -.98 }, rincon: { x: -1.36, y: .24, z: -1.05 }, umbral: { x: .44, y: .20, z: -1.30 }, dentro: { x: .42, y: .32, z: -2.55 } };
const PUERTA = { x: 677.6, y: 1037, r: 383.4 };      // en la foto

const VERT = `uniform vec4 marco; uniform vec3 vista; uniform vec4 giro; varying vec2 u_; void main(){ u_ = vec2(uv.x, uv.y); vec2 p = marco.xy + vec2(position.x, position.y) * marco.zw; vec2 c = vec2(${PUERTA.x.toFixed(1)}, ${PUERTA.y.toFixed(1)}); vec2 q = p - c; p = c + vec2(q.x * giro.x - q.y * giro.y, q.x * giro.y + q.y * giro.x) + giro.zw; p = (p - vista.xy) * vista.z + vec2(540., 960.); gl_Position = vec4(p.x / 540. - 1., 1. - p.y / 960., 0., 1.); }`;
const FRAG = `uniform sampler2D tB, tV, tR, tC, tD; uniform vec4 luz; uniform vec3 tinte; uniform vec2 zf; varying vec2 u_;
void main(){ vec4 b = texture2D(tB, u_); if (b.a < .004) discard; vec3 c = b.rgb * luz.x * tinte;
#ifdef VERDE
c += texture2D(tV, u_).rgb * luz.y;
#endif
#ifdef ROJA
c += texture2D(tR, u_).rgb * luz.z;
#endif
#ifdef CALIDA
c += texture2D(tC, u_).rgb * luz.w;
#endif
gl_FragColor = vec4(c, b.a);
#include <tonemapping_fragment>
#include <colorspace_fragment>
#ifdef FONDO
vec4 d = texture2D(tD, u_); float z = 6.5 + 4. * (floor(d.r * 255. + .5) / 255. + d.g / 255.); gl_FragDepth = d.a < .5 ? 1. : (1. / z - 1. / zf.x) / (1. / zf.y - 1. / zf.x);
#endif
}`;

export async function creaEscena(cv, ligero = 0) {
  const r = new H.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance', alpha: false }); r.autoClear = false; r.toneMapping = H.ACESFilmicToneMapping; r.toneMappingExposure = 1.25; r.shadowMap.enabled = true; r.shadowMap.type = H.PCFShadowMap; r.setClearColor(0x050607, 1); const corte = new H.Plane(new H.Vector3(0, 1, 0), 99); r.clippingPlanes = [corte];      // para que nadie asome por debajo del suelo al caer por la trampilla
  const cam = new H.PerspectiveCamera(32, 9 / 16, .5, 60); cam.position.set(0, 2.35, 8.58); cam.lookAt(0, 1.79, 0); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); const P0 = cam.projectionMatrix.clone();
  // ---------- capas ----------
  const carga = new H.TextureLoader(), foto = async (n, color = true) => { const t = await carga.loadAsync(`nuclear/arte/${n}.webp`); t.colorSpace = color ? H.SRGBColorSpace : H.NoColorSpace; t.generateMipmaps = false; t.minFilter = t.magFilter = color ? H.LinearFilter : H.NearestFilter; return t; };
  const plano = new H.PlaneGeometry(1, 1); plano.translate(.5, .5, 0); { const p = plano.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, 1 - p.getY(i)); }
  const capa = async (n, luces, kz, prof) => {
    const sola = luces === ''; if (sola) luces = []; const T = await Promise.all(['base', ...luces].map(l => foto(sola ? n : `${n}_${l}`))), D = prof ? await foto(`${n}_prof`, false) : null, k = { base: 'tB', azul: 'tV', verde: 'tV', roja: 'tR', calida: 'tC' };
    const m = new H.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthTest: !!prof, depthFunc: H.AlwaysDepth, depthWrite: !!prof, side: H.DoubleSide, defines: { ...Object.fromEntries(luces.map(l => [l === 'azul' ? 'VERDE' : l.toUpperCase(), 1])), ...(prof ? { FONDO: 1 } : {}) }, uniforms: { marco: { value: new H.Vector4(-MARGEN, -MARGEN, ANCHO + 2 * MARGEN, ALTO + 2 * MARGEN) }, vista: { value: new H.Vector3(540, 960, 1) }, giro: { value: new H.Vector4(1, 0, 0, 0) }, luz: { value: new H.Vector4(1, 1, 0, 0) }, tinte: { value: new H.Color(1, 1, 1) }, zf: { value: new H.Vector2(.5, 60) }, tD: { value: D } } });
    ['base', ...luces].forEach((l, i) => m.uniforms[k[l]] = { value: T[i] }); const q = new H.Mesh(plano, m); q.frustumCulled = false; const s = new H.Scene(); s.add(q); return { s, u: m.uniforms, kz };
  };
  const [fuera, tunel, hoja, muro, mesa] = await Promise.all([capa('fuera', [], .72), capa('tunel', [], .98), capa('hoja', ['verde', 'roja'], 1), capa('muro', ['verde', 'roja', 'calida'], 1), capa('mesa', ['verde', 'roja'], 1, true)]);
  // ---------- ambiente para los reflejos ----------
  const amb = new H.Scene(), panel = (c, k, x, y, z, a, b) => { const m = new H.Mesh(new H.PlaneGeometry(a, b), new H.MeshBasicMaterial({ color: new H.Color(c).multiplyScalar(k), side: H.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); amb.add(m); };
  amb.background = new H.Color('#2c2e34'); panel('#ffd8a8', 7, 4, 5, 6, 4, 3); panel('#8ab0ff', 2.4, -6, 3, 4, 3, 5); panel('#6aff3a', 2.2, 5, -1.5, -1, 2, 2); panel('#ffb060', 3, 0, 5, -4, 5, 2); panel('#6a5540', 1, 0, -5, 0, 12, 12); const env = new H.PMREMGenerator(r).fromScene(amb, .03).texture;
  // ---------- grupos en 3D ----------
  const L = [], esc3 = (k, sombra) => {
    const s = new H.Scene(); s.environment = env; s.environmentIntensity = .42 * k; const hem = new H.HemisphereLight('#b8c4d8', '#5a4632', .42 * k), sol = new H.DirectionalLight('#ffd9ac', 2.35 * k), azul = new H.DirectionalLight('#8fb4ff', .55 * k), nuca = new H.DirectionalLight('#ffbf80', 1.15 * k); sol.position.set(3.0, 5.2, 5.6); azul.position.set(-4.5, 3, 3); nuca.position.set(-.8, 5, -4.2); sol.target.position.set(.2, .8, 0); s.add(hem, sol, sol.target, azul, nuca);
    if (sombra) { sol.castShadow = true; sol.shadow.mapSize.set(1536, 1536); const c = sol.shadow.camera; c.left = -2.4; c.right = 2.4; c.top = 2.4; c.bottom = -2.2; c.near = 1; c.far = 14; sol.shadow.normalBias = .022; sol.shadow.bias = -.0004; sol.shadow.radius = 5; }
    const ver = new H.PointLight('#74ff2c', 0, 5, 1.6), roj = new H.PointLight('#ff2a14', 0, 9, 1.2), cal = new H.PointLight('#ffb060', 0, 7, 1.4); ver.position.set(1.18, .92, -.30); roj.position.set(1.34, 3.4, .6); cal.position.set(.44, 1.7, -1.9); s.add(ver, roj, cal); const q = { s, hem, sol, azul, nuca, ver, roj, cal, k, base: [hem.intensity, sol.intensity, azul.intensity, nuca.intensity, s.environmentIntensity] }; L.push(q); return q;
  };
  const mutantes = esc3(.62), dentro = esc3(.55), gente = esc3(1, true), puesto = esc3(1, false); dentro.sol.color.set('#ffb870'); dentro.nuca.color.set('#ffa040'); mutantes.nuca.color.set('#8aff50');
  const sombraDe = o => new H.ShadowMaterial({ opacity: o, color: 0x0a0604 }), suelo = new H.Mesh(new H.PlaneGeometry(9, 5), sombraDe(.55)), pared = new H.Mesh(new H.PlaneGeometry(9, 5), sombraDe(.34)); suelo.rotation.x = -PI / 2; suelo.position.set(0, .004, 1.05); pared.position.set(0, 2.5, -1.36); suelo.receiveShadow = pared.receiveShadow = true; suelo.renderOrder = pared.renderOrder = -1; gente.s.add(suelo, pared);
  const E = { r, cam, ligero, mutantes, dentro, gente, puesto, capas: { fuera, tunel, hoja, muro, mesa }, puerta: 0, alarma: 0, apagon: 0, verde: 1, guino: 0, vista: { x: 540, y: 960, z: 1 }, tinteFuera: new H.Color('#ffffff'), otra: null, suelo: false, capa, esc3, sombraDe, P0 };
  E.mide = (w, h) => { const k = [1, .8, .62][min(2, E.ligero)]; r.setPixelRatio(1); r.setSize(Math.round(w * k), Math.round(h * k), false); r.shadowMap.enabled = E.ligero < 2; };
  const T2 = new H.Matrix4(); E.enfoca = v => { T2.set(v.z, 0, 0, -(v.x - 540) / 540 * v.z, 0, v.z, 0, (v.y - 960) / 960 * v.z, 0, 0, 1, 0, 0, 0, 0, 1); cam.projectionMatrix.multiplyMatrices(T2, P0); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); };
  // ---------- foto de carnet: se dibuja un instante en la esquina del lienzo y se copia a la ficha ----------
  const cuarto = esc3(1), ojo = new H.PerspectiveCamera(22, 188 / 212, .1, 20), tam = new H.Vector2(); cuarto.nuca.color.set('#bfe0ff');
  E.retrato = (p, lienzo, o = {}) => {
    const g = lienzo.getContext('2d'), w = lienzo.width, h = lienzo.height, antes = p.raiz.parent, { x, y, z } = p.raiz.position, giro = p.raiz.quaternion.clone(), esc = p.raiz.scale.clone(), P = { ...p.P }; r.getSize(tam); if (w > tam.x || h > tam.y) return;
    p.raiz.position.set(0, 0, 0); p.raiz.rotation.set(0, 0, 0); p.raiz.scale.setScalar(p.q.alto); p.mueve({ ry: .22, hy: .06, hz: .04, mx: .1, bL: .15, bR: .15, ceja: .2, ...o.pose }, 99, 99); p.boca(o.boca || 's'); cuarto.s.add(p.raiz);
    const alto = 1.18 * p.q.alto, d = o.d || 3.15; ojo.aspect = w / h; ojo.position.set(.25, alto + .22, d); ojo.lookAt(0, alto - .02, 0); ojo.updateProjectionMatrix(); r.setViewport(0, 0, w, h); r.setScissor(0, 0, w, h); r.setScissorTest(true); r.setClearColor(0x000000, 0); r.clear(); r.setClearColor(new H.Color(o.fondo || '#7fa89a'), 1); r.clear(); r.render(cuarto.s, ojo); r.setClearColor(0x050607, 1);
    g.clearRect(0, 0, w, h); g.drawImage(cv, 0, cv.height - h, w, h, 0, 0, w, h); r.setScissorTest(false); r.setViewport(0, 0, tam.x, tam.y);
    cuarto.s.remove(p.raiz); if (antes) antes.add(p.raiz); p.raiz.position.set(x, y, z); p.raiz.quaternion.copy(giro); p.raiz.scale.copy(esc); p.mueve(P, 99, 99);
  };
  E.pinta = t => {
    const v = E.vista, { capas } = E, off = 1 - E.apagon * .93, ver = E.verde * (.86 + .10 * sin(t * 2.3) + .05 * sin(t * 7.1) * sin(t * 3.7)) * (1 - E.apagon * .62), roj = E.alarma * (.55 + .45 * sin(t * 7.4)), cal = min(1, E.puerta * 1.25) * off;
    r.clear();
    if (E.otra) { E.otra(t); return; }      // escena aparte (la bomba, el convoy…)
    for (const n in capas) { const c = capas[n], z = 1 + (v.z - 1) * c.kz; c.u.vista.value.set(540 + (v.x - 540) * c.kz, 960 + (v.y - 960) * c.kz, z); c.u.luz.value.set(off * (1 - .28 * E.alarma), ver * .85, roj * 1.5, cal * .8); }
    capas.fuera.u.tinte.value.copy(E.tinteFuera); capas.tunel.u.luz.value.x = .55 + .45 * off;
    const k = E.puerta, kk = k * k * (3 - 2 * k), dx = -kk * PUERTA.r * 2.35, a = dx / PUERTA.r; capas.hoja.u.giro.value.set(cos(a), sin(a), dx, 0);
    E.enfoca(v);
    for (const q of L) { const o = q === dentro ? 1 : off * (1 - .25 * E.alarma); q.hem.intensity = q.base[0] * o; q.sol.intensity = q.base[1] * o; q.azul.intensity = q.base[2] * max(o, .25); q.nuca.intensity = q.base[3] * o; q.s.environmentIntensity = q.base[4] * o; q.ver.intensity = q === dentro ? 0 : ver * 1.5; q.roj.intensity = q === dentro ? 0 : roj * 16; q.cal.intensity = q === gente || q === puesto ? cal * 7 : 0; }
    r.render(capas.fuera.s, cam); r.render(mutantes.s, cam); r.clearDepth();
    if (k > .01) { r.render(capas.tunel.s, cam); r.render(dentro.s, cam); r.clearDepth(); }
    if (k < .995) r.render(capas.hoja.s, cam);
    r.render(capas.muro.s, cam); corte.constant = E.suelo ? -.012 : 99; r.render(gente.s, cam); corte.constant = 99; r.clearDepth();
    // el puesto: la mesa trae su propia profundidad, así que quien está detrás queda tapado y las manos asoman por encima
    r.render(capas.mesa.s, cam); r.render(puesto.s, cam);
  };
  E.aPantalla = (x, y, z) => { const p = new H.Vector3(x, y, z).project(cam); return { x: (p.x + 1) * 540, y: (1 - p.y) * 960 }; };
  return E;
}

// ---------- humo, chispas y confeti: bolas de plastilina y papelitos, todos en dos mallas ----------
export class Particulas {
  constructor(s, n = 260) {
    const g = new H.SphereGeometry(1, 12, 9), c = new H.BoxGeometry(1, 1.5, .12); this.n = n; this.L = { b: [], p: [], l: [] };
    const mk = (geo, mat) => { const m = new H.InstancedMesh(geo, mat, n); m.instanceMatrix.setUsage(H.DynamicDrawUsage); m.frustumCulled = false; m.count = 0; m.setColorAt(0, new H.Color(1, 1, 1)); s.add(m); return m; };
    this.m = { b: mk(g, new H.MeshStandardMaterial({ roughness: .95 })), p: mk(c, new H.MeshStandardMaterial({ roughness: .6, side: H.DoubleSide })), l: mk(g, new H.MeshBasicMaterial()) }; this.o = new H.Object3D(); this.col = new H.Color();
  }
  // tipo: b bola (humo), p papelito, l luz. v: velocidad; g: gravedad; r0→r1 tamaño; dura
  mas(tipo, o) { const L = this.L[tipo]; if (L.length < this.n) L.push({ t: 0, vx: 0, vy: 0, vz: 0, g: 0, f: 0, r0: .05, r1: .1, dura: 1, color: '#ffffff', gi: Math.random() * 6, vg: (Math.random() - .5) * 14, ...o }); }
  humo(x, y, z, n = 8, o = {}) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.3, v = .3 + Math.random() * .9; this.mas('b', { x, y: y + Math.random() * .05, z, vx: cos(a) * v, vy: .25 + Math.random() * .6, vz: sin(a) * v * .6, f: 2.6, r0: .05, r1: .11 + Math.random() * .10, dura: .7 + Math.random() * .6, color: ['#b8a88c', '#a08f74', '#cbbda2'][i % 3], ...o }); } }
  chispas(x, y, z, n = 20, cols = ['#ffd23f', '#ffb02e', '#ffffff'], v = 3) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.3, f = Math.random() * 1.5, u = v * (.35 + Math.random() * .65); this.mas('l', { x, y, z, vx: cos(a) * u * cos(f), vy: sin(f) * u + .8, vz: sin(a) * u * cos(f) * .5, g: -6, r0: .022, r1: .004, dura: .5 + Math.random() * .6, color: cols[i % cols.length] }); } }
  confeti(x, y, z, n = 40, v = 4, cols = ['#ffd23f', '#5ad07a', '#ff6a9a', '#5ab8ff', '#ffffff', '#ff8a3a']) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.3, u = v * (.3 + Math.random() * .7); this.mas('p', { x, y, z, vx: cos(a) * u * .6, vy: u, vz: sin(a) * u * .35, g: -4.6, f: 1.6, r0: .034, r1: .034, dura: 2 + Math.random() * 1.2, color: cols[i % cols.length] }); } }
  mueve(dt) {
    for (const k in this.L) {
      const L = this.L[k], m = this.m[k]; let j = 0; for (const p of L) {
        p.t += dt; if (p.t >= p.dura) continue; L[j++] = p; const e = Math.exp(-p.f * dt); p.vx *= e; p.vz *= e; p.vy = p.vy * e + p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; if (p.suelo !== undefined && p.y < p.suelo) { p.y = p.suelo; p.vy *= -.3; p.vx *= .6; }
      } L.length = j;
      L.forEach((p, i) => { const q = p.t / p.dura, r = (p.r0 + (p.r1 - p.r0) * Math.sqrt(q)) * (k === 'b' ? 1 - q ** 3 : q > .85 ? (1 - q) / .15 : 1); this.o.position.set(p.x, p.y, p.z); this.o.rotation.set(p.gi + p.vg * p.t, k === 'p' ? p.vg * p.t * .7 : 0, 0); this.o.scale.setScalar(max(1e-4, r)); this.o.updateMatrix(); m.setMatrixAt(i, this.o.matrix); m.setColorAt(i, this.col.set(p.color)); });
      m.count = L.length; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true;
    }
  }
  vacia() { for (const k in this.L) this.L[k].length = 0; }
}
