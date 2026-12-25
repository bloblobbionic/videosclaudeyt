// Arte del refugio: escena 3D que se renderiza UNA vez a capas PNG (render.js).
// El directo no usa 3D: solo mueve estos recortes.
import * as THREE from 'three';
const W = 1080, H = 1920;
export const MAR = { x: 160, y: 100, w: 1400, h: 2180 };      // lo que se dibuja: el cuadro de 1080x1920 más un margen por cada lado
const R = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.15;
document.body.appendChild(R.domElement);
let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .82, metalness: 0, ...o });
const glow = (c, k = 1.6) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k) });
function add(p, g, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) {
  const o = new THREE.Mesh(g, typeof m === 'object' ? m : mat(m)); o.position.set(x, y, z); o.rotation.set(rx, ry, rz);
  o.castShadow = o.receiveShadow = true; p.add(o); return o;
}
const box = (a, b, c) => new THREE.BoxGeometry(a, b, c), sph = (r, a = 28) => new THREE.SphereGeometry(r, a, a);
const cyl = (a, b, h, n = 24) => new THREE.CylinderGeometry(a, b, h, n), cap = (r, h) => new THREE.CapsuleGeometry(r, h, 10, 28);
function txt(t, w, h, bg, fg, size, font = '900 ' + size + 'px "Arial Black", Arial') {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d');
  x.fillStyle = bg; x.fillRect(0, 0, w, h);
  for (let i = 0; i < 90; i++) { x.fillStyle = `rgba(0,0,0,${rnd() * .16})`; x.fillRect(rnd() * w, rnd() * h, rnd() * 40, rnd() * 8); }
  x.fillStyle = fg; x.font = font; x.textAlign = 'center'; x.textBaseline = 'middle';
  t.split('\n').forEach((l, i, a) => x.fillText(l, w / 2, h / 2 + (i - (a.length - 1) / 2) * size * 1.05));
  const m = new THREE.CanvasTexture(c); m.colorSpace = THREE.SRGBColorSpace; return m;
}
function hazard(w, h) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d');
  x.fillStyle = '#e9b01e'; x.fillRect(0, 0, w, h); x.fillStyle = '#1d1a20';
  for (let i = -h; i < w + h; i += 64) { x.beginPath(); x.moveTo(i, h); x.lineTo(i + 32, h); x.lineTo(i + 32 + h, 0); x.lineTo(i + h, 0); x.fill(); }
  const m = new THREE.CanvasTexture(c); m.colorSpace = THREE.SRGBColorSpace; return m;
}

// ---------- cámara y luz ----------
const cam = new THREE.PerspectiveCamera(39, W / H, .1, 200);
cam.position.set(0, 4.3, 15); cam.lookAt(0, 1.55, 0); cam.updateMatrixWorld();
function luces(s, retrato) {
  s.add(new THREE.HemisphereLight(0x7d8cff, 0x3a2438, retrato ? 1.5 : 1.0));
  const luna = new THREE.DirectionalLight(0x8fb4ff, retrato ? 2.2 : 1.5); luna.position.set(-7, 11, -5);
  const foco = new THREE.DirectionalLight(0xffc98a, retrato ? 2.7 : 2.1); foco.position.set(5, 9, 9); foco.castShadow = true;
  foco.shadow.mapSize.set(4096, 4096); const c = foco.shadow.camera; c.left = -12; c.right = 12; c.top = 14; c.bottom = -10; c.far = 50; foco.shadow.bias = -.0006; foco.shadow.normalBias = .03; foco.shadow.radius = 5;
  s.add(luna, foco);
}

// ---------- decorado ----------
const BID = [-2.75, .2];
const PUERTA = { x0: -.85, x1: .75, y1: 2.75, z: 0 };
function decorado() {
  const s = new THREE.Scene(); const fondo = new THREE.Group(), frente = new THREE.Group(), lejos = new THREE.Group(), cerca = new THREE.Group(); s.add(lejos, fondo, frente, cerca); luces(s);
  s.fog = new THREE.Fog(0x8a4a7c, 20, 75);
  // cielo
  const c = document.createElement('canvas'); c.width = MAR.w / 2; c.height = MAR.h / 2; const x = c.getContext('2d'); x.translate(MAR.x / 2, MAR.y / 2);
  const g = x.createLinearGradient(0, 0, 0, 960); g.addColorStop(0, '#0f1238'); g.addColorStop(.3, '#2b2766'); g.addColorStop(.47, '#7a3f7e'); g.addColorStop(.57, '#e0705a'); g.addColorStop(.63, '#ffb066');
  x.fillStyle = g; x.fillRect(-MAR.x, -MAR.y, MAR.w, MAR.h);
  for (let i = 0; i < 90; i++) { x.fillStyle = `rgba(255,255,255,${.2 + rnd() * .6})`; x.beginPath(); x.arc(rnd() * 720 - 90, rnd() * 430 - 50, .5 + rnd() * 1.1, 0, 7); x.fill(); }
  const mg = x.createRadialGradient(120, 215, 30, 120, 215, 190); mg.addColorStop(0, 'rgba(255,240,205,.55)'); mg.addColorStop(1, 'rgba(255,240,205,0)'); x.fillStyle = mg; x.fillRect(-MAR.x, -MAR.y, MAR.w, 560);
  x.fillStyle = '#fff0cf'; x.beginPath(); x.arc(120, 215, 46, 0, 7); x.fill(); x.fillStyle = 'rgba(220,190,160,.5)'; [[105, 200, 10], [135, 232, 13], [128, 195, 6]].forEach(a => { x.beginPath(); x.arc(...a, 0, 7); x.fill(); });
  const sky = new THREE.CanvasTexture(c); sky.colorSpace = THREE.SRGBColorSpace; s.background = sky;
  // suelo
  add(lejos, new THREE.PlaneGeometry(140, 140), 0x5b4a5e, 0, 0, -30, -Math.PI / 2); add(lejos, new THREE.PlaneGeometry(9, 90), 0x3f3b4c, -1.6, .01, -20, -Math.PI / 2, 0, .1);
  add(fondo, new THREE.PlaneGeometry(140, 58), 0x5b4a5e, 0, 0, 9, -Math.PI / 2);      // el suelo cercano; el lejano va con la ciudad
  add(fondo, new THREE.PlaneGeometry(60, 14), 0x433f52, 0, .015, 7.5, -Math.PI / 2);
  for (let i = 0; i < 11; i++) add(fondo, new THREE.PlaneGeometry(.8, .13), 0xd9c27a, -6 + i * 1.5, .03, 5.6, -Math.PI / 2);
  for (let i = 0; i < 46; i++) { const r = .05 + rnd() * .16; add(fondo, new THREE.DodecahedronGeometry(r), [0x77687a, 0x5e5368, 0x8b7a80][i % 3], -5 + rnd() * 10, r * .5, -4 + rnd() * 13, rnd(), rnd(), rnd()); }
  for (let i = 0; i < 9; i++) { const k = add(fondo, new THREE.PlaneGeometry(.05 + rnd() * .04, .8 + rnd() * 1.4), 0x25222f, -4 + rnd() * 8, .032, 2.6 + rnd() * 7, -Math.PI / 2, 0, rnd() * 3); k.castShadow = false; }
  // ciudad en ruinas
  for (let i = 0; i < 40; i++) {
    const z = -26 - rnd() * 24, h = 2 + rnd() * 4.6, w = 1.6 + rnd() * 2.6, px = -25 + i * 1.25 + rnd(); const col = [0x2b2450, 0x272650, 0x382a58][i % 3];
    add(lejos, box(w, h, 2), col, px, h / 2, z, 0, 0, (rnd() - .5) * .08); add(lejos, box(w * .5, h * .25, 1.8), col, px - w * .2, h + h * .08, z, 0, 0, rnd() * .3);
    for (let k = 0; k < 7; k++) if (rnd() > .5) { const v = add(lejos, box(.22, .3, .1), glow(0xff9a3c, 1.1), px + (rnd() - .5) * w * .7, .8 + rnd() * h * .8, z + 1.02); v.castShadow = false; }
  }
  // muro: frente + lateral que se pierde al fondo
  const M = 0x8d8798, M2 = 0x7b7489;
  const bloque = (px, py, w, h, d = .5) => add(fondo, box(w - .03, h - .03, d), rnd() > .5 ? M : M2, px, py, -.1 + (rnd() - .5) * .05);
  for (let r = 0; r < 5; r++) { const y = .4 + r * .8; for (let k = 0; k < 9; k++) { const px = 1.45 + k * 1.1 + (r % 2 ? .4 : 0); bloque(px, y, 1.1, .8); } bloque(-1.28, y, .55, .8, .6); }
  add(fondo, box(12, .32, .75), 0x9d97a8, 6.8, 4.1, -.1); add(fondo, box(.8, .32, .85), 0x9d97a8, -1.28, 4.1, -.1);
  bloque(0, 3.75, 2.2, .85); add(fondo, box(2.2, .32, .75), 0x9d97a8, 0, 4.1, -.1);
  for (let i = 0; i < 10; i++) add(fondo, box(.5, 4, 2.1), i % 2 ? 0x77708a : 0x6d6680, -1.25, 2, -1.3 - i * 2.1);
  // alambre de espino
  for (let i = 0; i < 26; i++) add(fondo, new THREE.TorusGeometry(.2, .017, 6, 18), mat(0xc9ccd8, { metalness: .4 }), -1.5 + i * .19, 4.45, -.1, 0, Math.PI / 2.4, 0);
  for (let i = 0; i < 40; i++) add(fondo, new THREE.TorusGeometry(.2, .017, 6, 12), mat(0xaeb1c4), -1.25, 4.2, -.6 - i * .35, 0, .5, 0);
  // interior del refugio (se ve al abrir)
  const luzI = glow(0xffc36b, 1.0);
  add(fondo, box(1.62, 2.8, .05), 0xb9713f, -.05, 1.4, -3.2); add(fondo, box(.05, 2.8, 3), 0xa5623a, -.88, 1.4, -1.7); add(fondo, box(.05, 2.8, 3), 0xa5623a, .78, 1.4, -1.7);
  add(fondo, box(1.7, .05, 3), 0x8a5a3c, -.05, .03, -1.7); add(fondo, box(1.7, .05, 3), 0x7a4a30, -.05, 2.8, -1.7);
  add(fondo, sph(.12), glow(0xffe2a0, 2), -.05, 2.45, -1.6); const pl = new THREE.PointLight(0xffb45e, 14, 6); pl.position.set(-.05, 2.2, -1.6); s.add(pl);
  [[-.2, .3, 0x5f7f4a], [.3, .3, 0xc7a14a], [.05, .85, 0xb2483b]].forEach(a => add(fondo, box(.48, .5, .4), a[2], a[0] - .3, a[1], -2.7));
  // coche abandonado y restos a la izquierda
  const co = new THREE.Group(); co.position.set(-4.3, 0, -4.5); co.rotation.y = .7; co.scale.setScalar(1.05); fondo.add(co);
  add(co, box(3.4, .7, 1.5), 0xb35a3c, 0, .65, 0); add(co, box(1.8, .6, 1.3), 0x9c4c36, -.2, 1.25, 0); add(co, box(1.6, .42, 1.34), 0x2a2740, -.2, 1.27, 0);
  [[-1.1, .76], [1.1, .76], [-1.1, -.76], [1.1, -.76]].forEach(a => add(co, cyl(.36, .36, .25), 0x201d28, a[0], .36, a[1], Math.PI / 2));
  add(fondo, cyl(.05, .07, 4.6), 0x2d2a3a, -2.95, 2.3, -3.2); add(fondo, box(.8, .06, .1), 0x2d2a3a, -2.6, 4.55, -3.2); add(fondo, box(.34, .1, .2), glow(0xffd98c, 2), -2.3, 4.48, -3.2);
  const lf = new THREE.PointLight(0xffb15c, 60, 13); lf.position.set(-2.3, 4.1, -2.4); s.add(lf);
  add(fondo, cyl(.32, .3, .85), 0x4b3b3a, BID[0], .42, BID[1]); [.15, .45, .8].forEach(y => add(fondo, cyl(.335, .335, .04), 0x2a2226, BID[0], y, BID[1])); add(fondo, cyl(.27, .27, .02), glow(0xff8a2a, 1.6), BID[0], .86, BID[1]);
  const lb = new THREE.PointLight(0xff8436, 16, 6); lb.position.set(BID[0], 1.5, BID[1] + .3); s.add(lb);
  // farolas de guirnalda
  for (let i = 0; i < 8; i++) { const k = i / 7, bx = -1.3 + k * 3.7, by = 3.62 - Math.sin(k * Math.PI) * .32 + .28; const b = add(fondo, sph(.07), glow([0xffd27a, 0xff8f6b, 0x9fe8c8][i % 3], 1.5), bx, by, .5); b.castShadow = false; }

  // ---- FRENTE (tapa a los personajes) ----
  const hz = new THREE.MeshStandardMaterial({ map: hazard(512, 64), roughness: .7 }), hv = new THREE.MeshStandardMaterial({ map: hazard(64, 512), roughness: .7 });
  add(frente, box(.24, 2.95, .5), hv, -.98, 1.47, .22); add(frente, box(.24, 2.95, .5), hv, .88, 1.47, .22); add(frente, box(2.1, .3, .5), hz, -.05, 2.92, .22);
  add(frente, box(2.0, .62, .14), new THREE.MeshStandardMaterial({ map: txt('REFUGIO 24', 1024, 317, '#26433f', '#ffe9b0', 142), roughness: .8 }), -.05, 3.45, .5, .05);
  // garita del portero
  const ga = new THREE.Group(); ga.position.set(1.62, 0, 1.5); frente.add(ga);
  const V = 0x3f7d6b, V2 = 0x2f6254;
  add(ga, box(1.5, 1.12, .16), V, 0, .56, .55); for (let i = 0; i < 5; i++) add(ga, box(.04, 1.1, .04), V2, -.6 + i * .3, .56, .65);
  add(ga, box(1.66, .12, .46), 0xc99a5b, 0, 1.17, .55); add(ga, box(.12, 2.2, .12), V2, -.7, 2.0, .55);
  add(ga, box(1.0, .3, .05), new THREE.MeshStandardMaterial({ map: txt('PORTERO', 512, 154, '#f0c33c', '#2a2027', 92) }), .1, .62, .67, 0, 0, -.03);
  const techo = add(ga, box(1.85, .14, 1.4), 0xb2483b, .05, 3.12, .15, .1); add(ga, box(1.86, .12, .1), 0xe8dcc0, .05, 2.98, .86);
  // trasera de la garita: va al fondo
  const gb = new THREE.Group(); gb.position.copy(ga.position); fondo.add(gb);
  add(gb, box(1.5, 3, .1), 0x25504a, 0, 1.5, -.5); add(gb, box(.1, 3, 1), 0x2b5a50, .78, 1.5, 0); add(gb, box(.6, .4, .04), 0xe8dcc0, .3, 2.55, -.42); add(gb, sph(.09), glow(0xffe2a0, 2), 0, 2.86, .1);
  const p2 = new THREE.PointLight(0xffc27a, 9, 4); p2.position.set(1.6, 2.75, 2); s.add(p2);
  // primer plano inferior: sacos, barriles, señal
  const saco = (px, py, pz, r = 0) => { const o = add(cerca, cap(.17, .34), [0xb79a6c, 0xa98b5f, 0xc4a878][Math.floor(rnd() * 3)], px, py, pz, 0, r, Math.PI / 2); o.scale.z = 1.25; o.scale.x = .8; };
  for (let r = 0; r < 3; r++) for (let k = 0; k < 3 - r; k++) saco(1.05 + k * .52 + r * .26, .15 + r * .26, 3.5, .1);
  const br = (px, pz, col) => { add(cerca, cyl(.3, .3, .86), col, px, .43, pz); [.12, .43, .74].forEach(y => add(cerca, cyl(.315, .315, .05), 0x2c2833, px, y, pz)); };
  br(-1.95, 4.6, 0xc4492f); br(1.95, 5.6, 0x3b7f86); br(1.35, 6.0, 0xc79a34);
  [[-1.5, 5.6], [-.9, 6.2]].forEach(a => { add(cerca, new THREE.ConeGeometry(.2, .62, 24), 0xf0702e, a[0], .33, a[1]); add(cerca, cyl(.115, .145, .14), 0xf6efe0, a[0], .36, a[1]); add(cerca, box(.5, .05, .5), 0xf0702e, a[0], .03, a[1]); });
  return { s, fondo, frente, lejos, cerca };
}

// ---------- personajes ----------
function cara(h, o, f, r) {           // ojos, cejas, boca
  const ey = .04;
  [-1, 1].forEach(l => {
    if (f.cierra) { add(h, new THREE.TorusGeometry(r * .17, .014, 6, 14, Math.PI), 0x1d1622, l * r * .36, ey + .0, r * .95, 0, 0, Math.PI); return; }
    const e = add(h, sph(r * .25), o.zombi ? 0xfff2b0 : 0xffffff, l * r * .36, ey, r * .82); e.scale.z = .55;
    const p = add(h, sph(r * .115), 0x17121c, l * r * .36 + r * .06, ey - (o.zombi ? .02 : 0), r * .975); p.scale.z = .4;
    const q = add(h, sph(r * .035), glow(0xffffff, 1.2), l * r * .36 + r * .1, ey + r * .05, r * 1.02); q.castShadow = false;
  });
  const ce = f.enfado ? .42 : (o.triste || f.triste ? -.3 : .08);
  [-1, 1].forEach(l => add(h, cap(r * .05, r * .28), o.pelo || 0x3a2a26, l * r * .37, ey + r * (f.enfado ? .3 : .38), r * .9, 0, 0, Math.PI / 2 + l * ce));
  if (o.gafas) [-1, 1].forEach(l => add(h, new THREE.TorusGeometry(r * .29, .016, 8, 24), 0x222026, l * r * .36, ey, r * 1.0));
  if (o.mascara) { add(h, sph(r * .5), 0x3c4a45, 0, -r * .42, r * .72); [-1, 1].forEach(l => add(h, cyl(r * .2, r * .2, r * .2), 0x9aa59c, l * r * .42, -r * .5, r * .95, 1.2, 0, -l * .5)); return; }
  const by = -r * .4;
  if (f.habla) { const b = add(h, sph(r * .2), 0x4a1420, 0, by, r * .88); b.scale.set(1.1, f.habla, .4); const t = add(h, sph(r * .11), 0xe8707a, 0, by - r * .09 * f.habla, r * .95); t.scale.set(1.1, .6, .3); }
  else if (o.zombi) { add(h, box(r * .5, r * .16, .04), 0x3a1622, 0, by, r * .92); [-1, 0, 1].forEach(l => add(h, box(r * .09, r * .1, .05), 0xfff6d8, l * r * .16, by + r * .03, r * .94)); }
  else add(h, new THREE.TorusGeometry(r * .17, .014, 6, 14, Math.PI), 0x4a1420, 0, by + (o.triste ? -.04 : .03), r * .93, 0, 0, o.triste ? 0 : Math.PI);
}
function persona(o, f = {}) {
  const g = new THREE.Group(), r = .43; const B = mat(o.ropa), S = mat(o.piel), P = mat(o.pant || 0x3b3f5c);
  [-1, 1].forEach((l, i) => { const q = new THREE.Group(); q.position.set(l * .17, .42, 0); g.add(q); if (f.piernas) q.rotation.set(f.piernas[i], 0, f.abre ? l * f.abre : 0); add(q, cap(.12, .22), P, 0, -.18, 0); const z = add(q, sph(.15), o.bota || 0x2a2430, 0, -.33, .06); z.scale.set(1, .65, 1.35); });
  const c = add(g, cap(.33, .34), B, 0, .72, 0); c.scale.z = .85;
  if (o.cint) add(g, cyl(.335, .335, .08), 0x2a2027, 0, .5, 0).scale.z = .87;
  if (o.camisa) { add(g, box(.2, .42, .06), 0xf4eee2, 0, .78, .27, -.05); if (o.corbata) add(g, box(.08, .34, .05), o.corbata, 0, .76, .31, -.05); }
  if (o.bata) { add(g, box(.16, .16, .05), 0xd8433e, -.17, .82, .27); add(g, box(.05, .12, .055), 0xffffff, -.17, .82, .275); add(g, box(.12, .05, .055), 0xffffff, -.17, .82, .275); }
  if (o.delantal) { add(g, box(.42, .46, .05), 0xf6efe0, 0, .64, .27); }
  if (o.bufanda) add(g, new THREE.TorusGeometry(.27, .08, 10, 26), o.bufanda, 0, 1.0, .02, Math.PI / 2);
  if (o.mochila) { add(g, box(.5, .56, .28), o.mochila, 0, .82, -.38); add(g, cyl(.12, .12, .56), 0xc4a878, 0, 1.16, -.38, 0, 0, Math.PI / 2); }
  [-1, 1].forEach((l, i) => {
    const a = new THREE.Group(); a.position.set(l * .33, .92, .02); g.add(a);
    add(a, cap(.095, .26), B, 0, -.17, 0); add(a, sph(.105), S, 0, -.38, 0);
    if (o.zombi) a.rotation.set(-1.45 + l * .12 + (f.paso || 0), 0, l * .12); else if (f.brazos) { a.rotation.set(...f.brazos[i]); if (f.pulgar && i === 0) add(a, cap(.045, .12), S, 0, -.5, .06); if (o.escudo && i) { const e = add(a, box(.5, .72, .06), o.escudo, 0, -.42, .16); e.rotation.x = -f.brazos[i][0]; add(e, new THREE.CircleGeometry(.13, 5), glow(0xffe08a, 1), 0, .06, .035); } } else a.rotation.z = l * .22;
  });
  const h = new THREE.Group(); h.position.set(0, 1.36, .02); g.add(h); if (o.zombi) h.rotation.z = .16 + (f.paso || 0) * .5;
  const k = add(h, sph(r, 36), S); k.scale.y = .95; [-1, 1].forEach(l => add(h, sph(.085), S, l * r * .98, -.02, 0));
  const N = add(h, sph(.055), S, 0, -.05, r * .98); N.material = mat(new THREE.Color(o.piel).multiplyScalar(.88));
  cara(h, o, f, r);
  const PE = mat(o.pelo || 0x3a2a26), Q = o.gorro;
  const casq = (m, e = 1.05, t = .5) => { const a = add(h, new THREE.SphereGeometry(r * e, 32, 20, 0, 7, 0, Math.PI * t), m, 0, .04, -.03, -.22); return a; };
  if (o.pelo && !o.calvo) casq(PE, 1.06, .46);
  if (Q === 'lana') { casq(mat(o.gcol), 1.1, .45); add(h, new THREE.TorusGeometry(r * 1.0, .075, 10, 30), mat(o.gcol2), 0, .13, -.03, Math.PI / 2 - .22); add(h, sph(.12), o.gcol2, 0, .52, -.13); }
  if (Q === 'casco') { casq(mat(o.gcol, { roughness: .35 }), 1.16, .44); add(h, box(.56, .05, .2), o.gcol, 0, .27, .4, -.12); }
  if (Q === 'paja') { add(h, cyl(.72, .74, .04, 32), 0xe2bd6a, 0, .22, -.04, -.12); add(h, cyl(.3, .38, .28), 0xe2bd6a, 0, .37, -.07, -.12); add(h, cyl(.385, .39, .07), 0xb2483b, 0, .27, -.05, -.12); }
  if (Q === 'chef') { add(h, cyl(.34, .33, .26), 0xfdf8ee, 0, .43, -.05); [[0, 0], [.2, .1], [-.2, .1], [.1, -.17], [-.1, -.17]].forEach(a => add(h, sph(.2), 0xfdf8ee, a[0], .62, a[1] - .05)); }
  if (Q === 'boina') { casq(mat(0x9c2f33), 1.1, .43); const b = add(h, sph(r * .62), 0x9c2f33, .24, .38, -.02); b.scale.set(1.1, .42, 1); add(h, new THREE.TorusGeometry(r * 1.03, .05, 8, 30), 0x2a2027, 0, .17, -.02, Math.PI / 2 - .12); add(h, cyl(.09, .09, .03), glow(0xffd257, 1), -.2, .28, .39, 1.35); }
  if (Q === 'gorra') { casq(mat(o.gcol), 1.1, .42); const v = add(h, cyl(.27, .27, .035), o.gcol2 || o.gcol, 0, .27, .4, -.16); v.scale.z = 1; }
  if (Q === 'moño') { add(h, sph(.17), PE, 0, .5, -.14); }
  if (Q === 'coleta') { const q = add(h, cap(.12, .36), PE, -.02, .02, -.5, .5); add(h, sph(.1), 0xff7a9a, 0, .24, -.42); [-1, 1].forEach(l => add(h, sph(.13), PE, l * .3, .25, .22)); }
  if (Q === 'cresta') for (let i = 0; i < 6; i++) add(h, new THREE.ConeGeometry(.085, .34, 10), o.gcol, 0, .5 - Math.abs(i - 2) * .035, .24 - i * .11, -.35 + i * -.18 + .5);
  if (Q === 'capucha') { const q = add(h, new THREE.SphereGeometry(r * 1.17, 32, 24, 0, 7, 0, Math.PI * .62), mat(o.ropa, { side: 2 }), 0, .0, -.06, -.85); }
  if (Q === 'rizos') for (let i = 0; i < 26; i++) { const a = i * 2.4, u = .12 + (i / 26) * .9; add(h, sph(.13), PE, Math.sin(a) * u * r * .95, .12 + Math.sqrt(Math.max(0, 1 - u * u)) * .36, Math.cos(a) * u * r * .7 - .12); }
  if (o.barba) { const q = add(h, sph(r * .8), PE, 0, -.24, .1); q.scale.set(1.05, .72, .9); const b = add(h, cap(.04, .16), PE, 0, -.12, r * .98, 0, 0, Math.PI / 2); if (f.habla) add(h, sph(.07), 0x4a1420, 0, -.2, .45).scale.z = .4; }
  if (o.vend) { add(h, new THREE.TorusGeometry(r * .93, .06, 8, 30), 0xf1e8d6, 0, .2, 0, Math.PI / 2 - .12, .08); add(h, sph(.06), 0xc23a3a, .2, .18, .4).scale.z = .4; }
  return g;
}
const PIEL = [0xf2c3a0, 0xd99a6c, 0x9a6142, 0xf6d3b8, 0xc98556, 0x74452f];
export const GENTE = [
  { ropa: 0xd8573f, piel: PIEL[0], pelo: 0x5b3422, gorro: 'lana', gcol: 0x2f7d86, gcol2: 0xf0d9a4, mochila: 0x5d6b3a },
  { ropa: 0x8d6bb8, piel: PIEL[3], pelo: 0xe4e1ea, gorro: 'moño', gafas: 1, bufanda: 0xe06a8a, pant: 0x574a6e },
  { ropa: 0x23222c, piel: PIEL[1], pelo: 0x23222c, calvo: 1, gorro: 'cresta', gcol: 0x3fe08a, cint: 1, pant: 0x7a2f3c },
  { ropa: 0x3a4870, piel: PIEL[0], pelo: 0x2b2230, camisa: 1, corbata: 0xc23a3a, triste: 1, gafas: 1 },
  { ropa: 0x4f8f5a, piel: PIEL[4], pelo: 0x6a4a2a, gorro: 'paja', barba: 1, pant: 0x3c5a8a },
  { ropa: 0xf4f1ea, piel: PIEL[2], pelo: 0x1f1a1e, gorro: 'rizos', bata: 1, pant: 0x5fa3b0 },
  { ropa: 0xf0a930, piel: PIEL[3], pelo: 0xd9792f, gorro: 'coleta', mochila: 0x3b6aa0, pant: 0x3b3f5c },
  { ropa: 0x6a7a4a, piel: PIEL[1], pelo: 0x3a2a26, gorro: 'capucha', calvo: 1, mascara: 1, pant: 0x3d3a36, mochila: 0x44403a },
  { ropa: 0xfaf4e8, piel: PIEL[0], pelo: 0x4a3020, gorro: 'chef', delantal: 1, pant: 0x4b4b57 },
  { ropa: 0x2f6fd0, piel: PIEL[5], pelo: 0x1a1517, gorro: 'gorra', gcol: 0xe8433e, gcol2: 0xffffff, bufanda: 0xf0c33c },
  { ropa: 0xe88a3a, piel: PIEL[4], pelo: 0x2b2230, gorro: 'casco', gcol: 0xf4c81f, cint: 1, pant: 0x3a4870 },
  { ropa: 0xe06a9a, piel: PIEL[2], pelo: 0x3b1f4a, gorro: 'rizos', gafas: 1, triste: 1, vend: 1 },
];
const ZOMBI = [
  { zombi: 1, ropa: 0x5a6b7a, piel: 0x8fbf6a, pelo: 0x3a3a30, pant: 0x4a4050 },
  { zombi: 1, ropa: 0x9a5a4a, piel: 0x7fb07a, calvo: 1, pelo: 0x4a5a3a, camisa: 1, corbata: 0x33405a, vend: 1 },
  { zombi: 1, ropa: 0x7a6a9a, piel: 0xa6c96a, pelo: 0x5a3a5a, gorro: 'moño', pant: 0x3d3a4a },
];
function portero(f) {
  const o = { ropa: 0x556b3e, piel: 0xe0a47a, pelo: 0x4a2f20, calvo: 1 }; const g = new THREE.Group(), r = .5; const B = mat(o.ropa), S = mat(o.piel), PE = mat(o.pelo);
  const c = add(g, cap(.5, .5), B, 0, .5, 0); c.scale.z = .8; add(g, box(.74, .6, .3), 0x39452c, 0, .55, .3); [-.2, .2].forEach(x => add(g, box(.24, .22, .1), 0x4b5a39, x, .42, .47)); add(g, box(.3, .1, .04), 0xf0c33c, -.18, .72, .47);
  [-1, 1].forEach(l => {
    const a = new THREE.Group(); a.position.set(l * .55, .82, .05); g.add(a); const alza = (l < 0 && (f.si || f.no)), B2 = f.brazos && f.brazos[l < 0 ? 0 : 1];
    add(a, cap(.15, .3), B, 0, -.2, 0); const m = new THREE.Group(); m.position.y = -.46; a.add(m); add(m, sph(.17), S);
    if (alza) { a.rotation.set(-1.0, 0, -1.9); if (f.si) add(m, cap(.06, .16), S, .1, -.1, .1, 0, 0, .9); else for (let i = 0; i < 4; i++) add(m, cap(.045, .16), S, -.12 + i * .08, -.17, .02); }
    else if (B2) { a.rotation.set(...B2); if (f.dedo && l < 0) add(m, cap(.055, .2), S, 0, -.2, .02); if (f.mano && l < 0) for (let i = 0; i < 4; i++) add(m, cap(.045, .16), S, -.12 + i * .08, -.17, .02); }
    else a.rotation.set(-.5, 0, l * .3);
  });
  const h = new THREE.Group(); h.position.set(0, 1.42, .05); g.add(h); if (f.no) h.rotation.y = -.2; if (f.cabeza) h.rotation.set(...f.cabeza);
  add(h, sph(r, 36), S).scale.set(1.04, .96, 1); [-1, 1].forEach(l => add(h, sph(.1), S, l * r, -.02, 0)); const N = add(h, sph(.1), 0xd18e66, 0, -.05, r * .98);
  cara(h, { pelo: o.pelo }, { ...f, habla: 0 }, r);
  const by = -.27; [-1, 1].forEach(l => { const b = add(h, cap(.085, .2), PE, l * .14, -.17, r * .93, 0, 0, Math.PI / 2 + l * .38); b.scale.z = .7; });
  if (f.habla) { const b = add(h, sph(.13), 0x4a1420, 0, by - .05, r * .84); b.scale.set(1.1, f.habla, .5); }
  add(h, new THREE.SphereGeometry(r * 1.08, 32, 20, 0, 7, 0, Math.PI * .42), 0x9c2f33, 0, .08, -.03, -.12); const bo = add(h, sph(r * .62), 0x9c2f33, .3, .42, -.02); bo.scale.set(1.1, .42, 1); add(h, new THREE.TorusGeometry(r * 1.0, .05, 8, 30), 0x2a2027, 0, .2, -.02, Math.PI / 2 - .12); add(h, cyl(.09, .09, .03), glow(0xffd257, 1), -.22, .3, .44, 1.35);
  return g;
}

// ---------- el ejército que llega con una Galaxia ----------
const SOLDADO = [
  { ropa: 0x5d7a3c, piel: PIEL[0], pelo: 0x3a2a26, gorro: 'casco', gcol: 0x4c6a33, cint: 1, pant: 0x4a5a36, mochila: 0x3d4a2c, escudo: 0x3f5c8a },
  { ropa: 0x5d7a3c, piel: PIEL[2], pelo: 0x1f1a1e, gorro: 'casco', gcol: 0x4c6a33, cint: 1, pant: 0x4a5a36, mochila: 0x3d4a2c, escudo: 0x3f5c8a, gafas: 1 }];
function maquina(t, f) {
  const g = new THREE.Group(), V = 0x5f7d3e, V2 = 0x4a632f, N = 0x2a2a30;
  if (t === 'tanque') {
    [-1, 1].forEach(l => { const o = add(g, cap(.42, 2.5), N, 0, .44, l * .78, 0, 0, Math.PI / 2); o.scale.z = .8; for (let i = 0; i < 5; i++) add(g, cyl(.25, .25, .12), 0x6b7482, -1.2 + i * .6, .44, l * 1.1, Math.PI / 2 + f.k, 0, 0); });
    add(g, box(3.1, .62, 1.5), V, 0, 1.0, 0); add(g, box(.9, .5, 1.4), V2, 1.35, .92, 0, 0, 0, -.5); const c = add(g, sph(.86), V, -.15, 1.36, 0); c.scale.set(1.15, .72, .9);
    add(g, cyl(.15, .15, 1.9), V2, 1.45 - f.k * .5, 1.62, 0, 0, 0, Math.PI / 2 - .08); add(g, cyl(.21, .21, .32), N, 2.4 - f.k * .5, 1.7, 0, 0, 0, Math.PI / 2 - .08); add(g, cyl(.3, .32, .14), V2, -.3, 1.98, 0);
    const e = add(g, new THREE.CircleGeometry(.3, 5), glow(0xffe08a, 1), 0, 1.4, .84); e.rotation.z = .3; add(g, cyl(.02, .02, 1.3), N, -.9, 2.3, -.3); add(g, box(.5, .3, .02), 0xd8433e, -1.15, 2.8, -.3);
  } else {
    const c = add(g, sph(.95), V, 0, 1.3, 0); c.scale.set(1.25, .9, .85); const v = add(g, sph(.8), mat(0x9fe3ff, { roughness: .2 }), .5, 1.38, .1); v.scale.set(1.0, .72, .82); add(g, cyl(.13, .28, 2.2), V, -1.9, 1.5, 0, 0, 0, Math.PI / 2 + .1); add(g, box(.5, .7, .08), V2, -2.9, 1.75, 0, 0, 0, .3);
    [-1, 1].forEach(l => { add(g, cap(.06, 2.0), N, .1, .22, l * .5, 0, 0, Math.PI / 2); [-.5, .6].forEach(x => add(g, cyl(.04, .04, .45), N, x, .45, l * .45)); }); add(g, cyl(.06, .06, .5), N, 0, 2.3, 0);
    const p = add(g, box(f.k ? 5.2 : 1.4, .05, .22), new THREE.MeshBasicMaterial({ color: 0x2a2a30, transparent: true, opacity: .75 }), 0, 2.55, 0); p.rotation.z = .04; const e = add(g, new THREE.CircleGeometry(.24, 5), glow(0xffe08a, 1), -.35, 1.3, .84);
  }
  return g;
}

// ---------- API para render.js ----------
const D = decorado();
const clear = () => { R.setClearColor(0, 0); R.clear(); };
window.plano = capa => {      // lejos (cielo y ciudad), medio (suelo y muro), frente (marco y garita) y cerca (sacos y barriles): se mueven a distinta velocidad
  R.setPixelRatio(1); R.setSize(MAR.w, MAR.h, false); cam.setViewOffset(W, H, -MAR.x, -MAR.y, MAR.w, MAR.h);
  const bg = D.s.background; D.lejos.visible = capa === 'lejos'; D.fondo.visible = capa === 'medio'; D.frente.visible = capa === 'frente'; D.cerca.visible = capa === 'cerca';
  if (capa !== 'lejos') D.s.background = null; clear(); R.render(D.s, cam); const u = R.domElement.toDataURL('image/png'); D.s.background = bg; cam.clearViewOffset(); return u;
};
window.puerta = () => {
  const s = new THREE.Scene(); luces(s); const g = new THREE.Group(); s.add(g);
  const w = PUERTA.x1 - PUERTA.x0 + .1; for (let i = 0; i < 12; i++) add(g, box(w, .235, .1 + (i % 2) * .05), i % 2 ? 0x7d8794 : 0x6b7482, (PUERTA.x0 + PUERTA.x1) / 2, .12 + i * .235, 0);
  add(g, box(w, .2, .2), new THREE.MeshStandardMaterial({ map: hazard(512, 64) }), (PUERTA.x0 + PUERTA.x1) / 2, .1, .03);
  add(g, box(.9, .5, .02), new THREE.MeshStandardMaterial({ map: txt('NO MUERDAS', 512, 284, '#d9d2c0', '#a02c2c', 74), roughness: .9 }), -.05, 1.75, .11, 0, 0, .05);
  R.setSize(W, H, false); clear(); R.render(s, cam); return R.domElement.toDataURL('image/png');
};
window.sprite = (tipo, i, f) => {
  const maq = tipo === 'tanque' || tipo === 'heli', w = maq ? 900 : tipo === 'portero' ? 560 : 440, h = maq ? 560 : tipo === 'portero' ? 600 : 560; R.setSize(w, h, false);
  const s = new THREE.Scene(); luces(s, true); const g = maq ? maquina(tipo, f) : tipo === 'gente' ? persona({ ...GENTE[i], ...f.lleva }, f) : tipo === 'soldado' ? persona(SOLDADO[i], f) : tipo === 'zombi' ? persona(ZOMBI[i], f) : portero(f);
  g.rotation.y = f.ry ?? (maq ? -.25 : tipo === 'portero' ? -.42 : .5); s.add(g);
  const alto = maq ? 3.6 : tipo === 'portero' ? 2.42 : 2.3; const c = new THREE.OrthographicCamera(-alto * w / h / 2, alto * w / h / 2, alto * .955, -alto * .045, .1, 40); c.position.set(0, 1.05, 10); c.lookAt(0, 0, 0); c.updateProjectionMatrix();
  clear(); R.render(s, c); return R.domElement.toDataURL('image/png');
};
const px = (x, y, z) => { const v = new THREE.Vector3(x, y, z).project(cam); return [Math.round((v.x + 1) / 2 * W), Math.round((1 - v.y) / 2 * H)]; };
window.medidas = () => {
  const esc = (x, z) => px(x, 0, z)[1] - px(x, 1, z)[1];   // px por metro
  const P = (x, z) => { const a = px(x, 0, z); return { x: a[0], y: a[1], e: +esc(x, z).toFixed(1) }; };
  const cola = []; for (let i = 0; i < 9; i++) cola.push(P(-1.62 - i * .27, 2.3 - i * 1.6));
  const a = px(PUERTA.x0, PUERTA.y1, 0), b = px(PUERTA.x1, 0, 0);
  return { cola, marca: P(-.2, 2.5), umbral: P(-.05, .2), dentro: P(-.05, -1.8), portero: P(1.62, 1.5), porteroBase: px(1.62, .82, 1.5), fuego: P(BID[0], BID[1]), fuegoTop: px(BID[0], .86, BID[1]), puerta: [a[0], a[1], b[0], b[1]], zombis: [P(-4.4, -10), P(-3.4, -14), P(-5.6, -16), P(-7, -19)] };
};
window.listo = 1;
