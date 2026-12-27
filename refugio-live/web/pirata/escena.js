// El escenario: la cubierta y la bodega son fotos en capas (cada luz, una foto; aquí se suman y se tiñen con la hora) y todo lo demás se mueve en 3D.
import * as H from '../nuclear/three.js';
import { PI, sin, cos, min, max } from '../nuclear/modelo.js';
import { creaMar } from './mar.js';
export { Particulas } from '../nuclear/escena.js';
export const MARGEN = 60, BAJA = 1893, ZB = -1.52;      // BAJA: cuántos puntos hay de la cubierta a la bodega. ZB: la borda
export const SITIO = { marca: { x: .47, y: 0, z: .10 }, entrada: { x: 1.90, y: 0, z: .80 }, mesa: { x: -.80, y: .40, z: -.44 }, lado: { x: -.20, y: .34, z: -.96 }, rincon: { x: -1.34, y: .26, z: -.86 }, escotilla: { x: 1.05, y: 0, z: -.62 }, tabla: { x: .32, y: .02, z: -1.45 }, punta: { x: .32, y: .05, z: -3.45 }, percha: { x: -.27, y: 1.27, z: .20 } };
const VERT = `uniform vec4 marco; uniform vec3 vista; varying vec2 u_; void main(){ u_ = vec2(uv.x, uv.y); vec2 p = marco.xy + vec2(position.x, position.y) * marco.zw; p = (p - vista.xy) * vista.z + vec2(540., 960.); gl_Position = vec4(p.x / 540. - 1., 1. - p.y / 960., 0., 1.); }`;
const FRAG = `uniform sampler2D tB, tS, tF, tD; uniform vec3 cB, cS, cF; uniform vec2 zf; varying vec2 u_;
void main(){ vec4 b = texture2D(tB, u_); if (b.a < .004) discard; vec3 c = b.rgb * cB;
#ifdef SOL
c += texture2D(tS, u_).rgb * cS;
#endif
#ifdef FAROL
c += texture2D(tF, u_).rgb * cF;
#endif
gl_FragColor = vec4(c, b.a);
#include <tonemapping_fragment>
#include <colorspace_fragment>
#ifdef FONDO
vec4 d = texture2D(tD, u_); float z = 6.5 + 4. * (floor(d.r * 255. + .5) / 255. + d.g / 255.); gl_FragDepth = d.a < .5 ? 1. : (1. / z - 1. / zf.x) / (1. / zf.y - 1. / zf.x);
#endif
}`;

export async function creaEscena(cv, ligero = 0) {
  const r = new H.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance', alpha: false }); r.autoClear = false; r.toneMapping = H.ACESFilmicToneMapping; r.toneMappingExposure = 1.22; r.shadowMap.enabled = true; r.shadowMap.type = H.PCFShadowMap; r.setClearColor(0x0a1420, 1); const corte = new H.Plane(new H.Vector3(0, 1, 0), 99); r.clippingPlanes = [corte];      // recorta a quien se mete por la escotilla
  const cam = new H.PerspectiveCamera(32, 9 / 16, .5, 60); cam.position.set(0, 2.35, 8.58); cam.lookAt(0, 1.79, 0); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); const P0 = cam.projectionMatrix.clone();
  const carga = new H.TextureLoader(), foto = async (n, color = true) => { const t = await carga.loadAsync(`pirata/arte/${n}.webp`); t.colorSpace = color ? H.SRGBColorSpace : H.NoColorSpace; t.generateMipmaps = false; t.minFilter = t.magFilter = color ? H.LinearFilter : H.NearestFilter; return t; };
  const plano = new H.PlaneGeometry(1, 1); plano.translate(.5, .5, 0); { const p = plano.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, 1 - p.getY(i)); }
  const capa = async (n, luces, prof, y = 0) => {
    const T = await Promise.all(['base', ...luces].map(l => foto(`${n}_${l}`))), D = prof ? await foto(`${n}_prof`, false) : null;
    const m = new H.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthTest: !!prof, depthFunc: H.AlwaysDepth, depthWrite: !!prof, side: H.DoubleSide, defines: { ...Object.fromEntries(luces.map(l => [l.toUpperCase(), 1])), ...(prof ? { FONDO: 1 } : {}) }, uniforms: { marco: { value: new H.Vector4(-MARGEN, y - MARGEN, 1080 + 2 * MARGEN, 1920 + 2 * MARGEN) }, vista: { value: new H.Vector3(540, 960, 1) }, cB: { value: new H.Color(1, 1, 1) }, cS: { value: new H.Color(1, 1, 1) }, cF: { value: new H.Color(0, 0, 0) }, zf: { value: new H.Vector2(.5, 60) }, tD: { value: D } } });
    ['base', ...luces].forEach((l, i) => m.uniforms[{ base: 'tB', sol: 'tS', farol: 'tF' }[l]] = { value: T[i] }); const q = new H.Mesh(plano, m); q.frustumCulled = false; const s = new H.Scene(); s.add(q); return { s, u: m.uniforms };
  };
  const [cubierta, mesa, bodega, lona] = await Promise.all([capa('cubierta', ['sol', 'farol']), capa('mesa', ['sol', 'farol'], true), capa('bodega', [], false, BAJA), foto('vela')]);
  // ---------- ambiente para los reflejos ----------
  const amb = new H.Scene(), panel = (c, k, x, y, z, a, b) => { const m = new H.Mesh(new H.PlaneGeometry(a, b), new H.MeshBasicMaterial({ color: new H.Color(c).multiplyScalar(k), side: H.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); amb.add(m); };
  amb.background = new H.Color('#5a7a94'); panel('#fff0d0', 7, 4, 5, 6, 4, 3); panel('#a8d0ff', 2.6, -6, 3, 4, 3, 5); panel('#8ad8f0', 1.6, 0, 1, -6, 12, 3); panel('#a87a4a', 1, 0, -5, 0, 12, 12); const env = new H.PMREMGenerator(r).fromScene(amb, .03).texture;
  const L = [], esc3 = (k, sombra) => {
    const s = new H.Scene(); s.environment = env; const hem = new H.HemisphereLight('#d0e4ff', '#8a6a48', 1), sol = new H.DirectionalLight('#fff0d8', 1), azul = new H.DirectionalLight('#a8ccff', 1), nuca = new H.DirectionalLight('#fff0d8', 1); sol.position.set(3.4, 5.4, 4.6); azul.position.set(-4.5, 3, 3); nuca.position.set(-2.2, 3.6, -5); sol.target.position.set(.2, .6, -.3); s.add(hem, sol, sol.target, azul, nuca);
    if (sombra) { sol.castShadow = true; sol.shadow.mapSize.set(1536, 1536); const c = sol.shadow.camera; c.left = -2.6; c.right = 2.6; c.top = 2.6; c.bottom = -2.3; c.near = 1; c.far = 15; sol.shadow.normalBias = .022; sol.shadow.bias = -.0004; sol.shadow.radius = 5; }
    const f1 = new H.PointLight('#ff9a40', 0, 6, 1.5), f2 = new H.PointLight('#ff9a40', 0, 4, 1.5), f3 = new H.PointLight('#ff8a30', 0, 3, 1.5); f1.position.set(.78, 1.4, -1.15); f2.position.set(-1.16, 1.42, .55); f3.position.set(1.05, .45, -.62); s.add(f1, f2, f3); const q = { s, hem, sol, azul, nuca, f1, f2, f3, k }; L.push(q); return q;
  };
  const E = { r, cam, ligero, P0, L, esc3, corte, capas: { cubierta, mesa, bodega }, baja: 0, apagon: 0, fantasma: 0, mece: 1, vista: { x: 540, y: 960, z: 1 }, otra: null };
  const M = E.mar = creaMar(E); const fuera = E.fuera = esc3(1), gente = E.gente = esc3(1, true), hueco = E.hueco = esc3(1), puesto = E.puesto = esc3(1), sala = E.sala = esc3(1, true);
  const sombraDe = E.sombraDe = o => new H.ShadowMaterial({ opacity: o, color: 0x1a0c04 }), suelo = new H.Mesh(new H.PlaneGeometry(9, 2.77), sombraDe(.50)); suelo.rotation.x = -PI / 2; suelo.position.set(0, .004, -.135); suelo.receiveShadow = true; suelo.renderOrder = -1; gente.s.add(suelo); for (const [x0, x1] of [[-4, 0], [.64, 4.6]]) { const w = new H.Mesh(new H.PlaneGeometry(x1 - x0, .85), sombraDe(.34)); w.position.set((x0 + x1) / 2, .425, -1.44); w.receiveShadow = true; w.renderOrder = -1; gente.s.add(w); }
  { const f = new H.Mesh(new H.PlaneGeometry(9, 4), sombraDe(.5)); f.rotation.x = -PI / 2; f.position.set(0, .004, -.3); f.receiveShadow = true; f.renderOrder = -1; sala.s.add(f); }
  sala.fija = 1; sala.sol.position.set(1.2, 6, 3.2); sala.sol.color.set('#ffe0a8'); sala.sol.intensity = 2.6; sala.hem.color.set('#ffd8a8'); sala.hem.groundColor.set('#5a3418'); sala.hem.intensity = 1.0; sala.azul.color.set('#ffb060'); sala.azul.intensity = 1.0; sala.nuca.color.set('#ffa040'); sala.nuca.intensity = 1.1; sala.f1.position.set(-.28, 2.5, -.1); sala.f1.intensity = 5; sala.s.environmentIntensity = .34;
  // ---------- la vela, que se hincha ----------
  const VA = 16, VB = 11, vela = new H.Mesh(new H.PlaneGeometry(1, 1, VA, VB), new H.MeshStandardMaterial({ map: lona, roughness: .95, side: H.DoubleSide })), vp = vela.geometry.attributes.position; vela.frustumCulled = false; fuera.s.add(vela); const palo = new H.Mesh(new H.CylinderGeometry(.05, .05, 3.4, 14), new H.MeshStandardMaterial({ color: '#8a5a30', roughness: .8 })); palo.rotation.z = PI / 2; palo.position.set(-1.05, 2.70, -1.95); fuera.s.add(palo); palo.visible = false;
  const soplaVela = t => { let i = 0; for (let b = 0; b <= VB; b++) for (let a = 0; a <= VA; a++, i++) { const u = a / VA, v = b / VB, h = sin(PI * u) * sin(PI * min(1, v * .92 + .08)), w = 1.36 * (1 - .10 * (1 - v)); vp.setXYZ(i, -1.12 + (u - .5) * 2 * w + .015 * sin(t * 2.1 + v * 5), 5.02 - 2.18 * v + .20 * (1 - (2 * u - 1) ** 2) * v * v, -1.95 + h * (.46 + .07 * sin(t * 1.1)) + .030 * sin(t * 3.1 + u * 7 + v * 4) * v); } vp.needsUpdate = true; vela.geometry.computeVertexNormals(); };
  // ---------- lluvia y nieve ----------
  const NG = 150, gotas = new H.InstancedMesh(new H.BoxGeometry(1, 1, 1), new H.MeshBasicMaterial({ color: '#d8ecf8', transparent: true, opacity: .55 }), NG), o = new H.Object3D(), G = Array.from({ length: NG }, (_, i) => ({ x: (i * .618 % 1) * 3.6 - 1.8, y: Math.random() * 5, z: 1.2 - (i % 7) * .5, f: Math.random() * 6 })); gotas.frustumCulled = false; gotas.visible = false; gotas.count = NG; puesto.s.add(gotas);
  E.cae = (dt, c, t) => { gotas.visible = c === 'lluvia' || c === 'nieve'; if (!gotas.visible) return; const n = c === 'nieve'; gotas.material.opacity = n ? .92 : .42; G.forEach((g, i) => { g.y -= dt * (n ? .55 + (i % 5) * .08 : 7.5 + (i % 5)); g.x -= dt * (n ? .12 * sin(t + g.f) : 1.3); if (g.y < -.3) { g.y += 5; g.x = Math.random() * 3.9 - 1.8; } o.position.set(g.x, g.y, g.z); o.rotation.set(0, 0, n ? g.f + t : -.17); n ? o.scale.set(.020, .020, .020) : o.scale.set(.0055, .22, .0055); o.updateMatrix(); gotas.setMatrixAt(i, o.matrix); }); gotas.instanceMatrix.needsUpdate = true; };
  E.mide = (w, h) => { const k = [1, .8, .62][min(2, E.ligero)]; r.setPixelRatio(1); r.setSize(Math.round(w * k), Math.round(h * k), false); r.shadowMap.enabled = E.ligero < 2; };
  const T2 = new H.Matrix4(); E.enfoca = v => { T2.set(v.z, 0, 0, -(v.x - 540) / 540 * v.z, 0, v.z, 0, (v.y - 960) / 960 * v.z, 0, 0, 1, 0, 0, 0, 0, 1); cam.projectionMatrix.multiplyMatrices(T2, P0); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); };
  // ---------- foto del cartel de «se busca»: se dibuja un instante en la esquina del lienzo y se copia ----------
  const cuarto = esc3(1), ojo = new H.PerspectiveCamera(22, 1, .1, 20), tam = new H.Vector2(); cuarto.fija = 1; cuarto.hem.intensity = .55; cuarto.sol.intensity = 2.5; cuarto.azul.intensity = .6; cuarto.nuca.intensity = 1.2; cuarto.s.environmentIntensity = .42;
  E.retrato = (p, lienzo, o = {}) => {
    const g = lienzo.getContext('2d'), w = lienzo.width, h = lienzo.height, antes = p.raiz.parent, { x, y, z } = p.raiz.position, giro = p.raiz.quaternion.clone(), esc = p.raiz.scale.clone(), P = { ...p.P }; r.getSize(tam); if (w > tam.x || h > tam.y) return;
    p.raiz.position.set(0, 0, 0); p.raiz.rotation.set(0, 0, 0); p.raiz.scale.setScalar(p.q.alto); p.mueve({ ry: .22, hy: .06, hz: .04, mx: .1, bL: .15, bR: .15, ceja: .2, ...o.pose }, 99, 99); p.boca(o.boca || 's'); cuarto.s.add(p.raiz);
    const som = p.q.gorro === 'capitan' ? .10 : 0, alto = (1.18 + som) * p.q.alto, d = (o.d || 3.15) + som * 5; ojo.aspect = w / h; ojo.position.set(.25, alto + .22, d); ojo.lookAt(0, alto - .02, 0); ojo.updateProjectionMatrix(); r.setViewport(0, 0, w, h); r.setScissor(0, 0, w, h); r.setScissorTest(true); r.setClearColor(new H.Color(o.fondo || '#d8c08a'), 1); r.clear(); r.render(cuarto.s, ojo); r.setClearColor(0x0a1420, 1);
    g.clearRect(0, 0, w, h); g.drawImage(cv, 0, cv.height - h, w, h, 0, 0, w, h); r.setScissorTest(false); r.setViewport(0, 0, tam.x, tam.y); cuarto.s.remove(p.raiz); if (antes) antes.add(p.raiz); p.raiz.position.set(x, y, z); p.raiz.quaternion.copy(giro); p.raiz.scale.copy(esc); p.mueve(P, 99, 99);
  };
  const cB = new H.Color(), cS = new H.Color(), cF = new H.Color(), ver = new H.Color('#58ffb8');
  E.pinta = t => {
    const v = E.vista, p = M.P, ap = 1 - .75 * E.apagon, tit = 1 + .06 * sin(t * 9.1) * sin(t * 5.3) + .04 * sin(t * 23), fa = p.f * tit, fan = E.fantasma; cB.copy(p.base).multiplyScalar(p.kb * ap); cS.copy(p.sol).multiplyScalar(p.ks * ap); cF.setRGB(1, 1, 1).lerp(ver, fan * .85).multiplyScalar(fa * (1 + fan * .5));
    for (const q of L) { if (q.fija) continue; q.hem.intensity = .62 * p.kb * ap; q.hem.color.copy(p.base).lerp(p.a, .25); q.sol.intensity = 2.45 * p.ks * ap; q.sol.color.copy(p.sol); q.azul.intensity = .55 * p.kb * ap; q.nuca.intensity = (.55 + (p.y < .2 ? 1.2 : 0)) * p.ks * ap; q.nuca.color.copy(p.sol).lerp(p.h, .5); q.s.environmentIntensity = .42 * p.kb * ap; const luz = q === M.obj || q === fuera ? 0 : fa; q.f1.intensity = luz * 3.4; q.f2.intensity = luz * 1.9; q.f3.intensity = luz * 1.0; q.f1.color.set('#ff9a40').lerp(ver, fan * .85); }
    r.clear(); if (E.otra) { M.encuadra(v, 1, E.giroMar || 0, 0); E.otra(t); M.pinta(); return; }
    const by = v.y + E.baja * BAJA, mc = E.mece * (.6 + .4 * p.mar), gi = mc * (.011 * sin(t * .62) + .005 * sin(t * 1.13 + 1)), su = mc * .16 * sin(t * .74 + .6);
    if (E.baja < .97) { M.encuadra({ x: v.x, y: by, z: v.z }, .35, gi, su); M.pinta(); r.clearDepth(); soplaVela(t); }
    for (const n in E.capas) { const u = E.capas[n].u; u.vista.value.set(v.x, by, v.z); if (n !== 'bodega') { u.cB.value.copy(cB); u.cS.value.copy(cS); u.cF.value.copy(cF); } }
    if (E.baja > .01) { r.render(bodega.s, cam); E.enfoca({ x: v.x, y: by - BAJA, z: v.z }); r.render(sala.s, cam); r.clearDepth(); }
    if (E.baja < .97) {
      E.enfoca({ x: v.x, y: by, z: v.z }); r.render(fuera.s, cam); r.render(cubierta.s, cam); r.clearDepth(); r.render(gente.s, cam); if (hueco.n) { corte.constant = -.16; r.render(hueco.s, cam); corte.constant = 99; } r.clearDepth(); r.render(mesa.s, cam); r.render(puesto.s, cam);
    }
  };
  const _p = new H.Vector3(); E.aPantalla = (x, y, z, c = cam) => { _p.set(x, y, z).project(c); return { x: (_p.x + 1) * 540, y: (1 - _p.y) * 960, z: _p.z }; };
  return E;
}
