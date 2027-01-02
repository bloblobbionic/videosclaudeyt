// La escena 3D: los dos muñecos, sus luces y sus sombras. El fondo y la pared son de la página (estilo.css)
import * as T from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Muneco, lee } from './muneco.js';

const ALTO = 8.1, SUELO = .185;      // unidades que caben a lo alto; altura del suelo en la franja
export class Escena {
  constructor(buf, W, H, pr = 1) {
    this.W = W; this.H = H; this.ancho = ALTO * W / H; const r = this.r = new T.WebGLRenderer({ alpha: true, antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: false }); r.setPixelRatio(pr); r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.toneMapping = T.NeutralToneMapping; r.toneMappingExposure = 1.02;
    const S = this.s = new T.Scene(), fov = 16, d = ALTO / 2 / Math.tan(fov / 2 * Math.PI / 180), cy = ALTO * (.5 - SUELO), a = .1; this.cam = new T.PerspectiveCamera(fov, W / H, 1, 100); this.cam.position.set(0, cy + Math.sin(a) * d, Math.cos(a) * d); this.cam.lookAt(0, cy, 0);
    const pm = new T.PMREMGenerator(r); S.environment = pm.fromScene(new RoomEnvironment(), .04).texture; S.environmentIntensity = .38; pm.dispose();
    S.add(new T.HemisphereLight('#ffffff', '#ffc4b8', 1.25)); const k = new T.DirectionalLight('#fff1dd', 2.35); k.position.set(.7, 10, 8.5); k.castShadow = true; k.shadow.mapSize.set(2048, 1024); Object.assign(k.shadow.camera, { left: -8, right: 8, top: 5.5, bottom: -3, near: 1, far: 26 }); k.shadow.radius = 5; k.shadow.bias = -.0004; k.shadow.normalBias = .03; S.add(k);
    const de = new T.DirectionalLight('#ffe9dc', .85); de.position.set(0, 1, 10); S.add(de);
    for (const [x, c] of [[-7, '#ff9adf'], [7, '#9af4ff']]) { const l = new T.DirectionalLight(c, 1.1); l.position.set(x, 4, -6); S.add(l); }
    const su = new T.Mesh(new T.PlaneGeometry(40, 20), new T.ShadowMaterial({ opacity: .26, color: '#1b2a6b' })); su.rotation.x = -Math.PI / 2; su.receiveShadow = true; S.add(su);
    const P = lee(buf); this.m = [new Muneco(P, true), new Muneco(P, false)]; this.m[1].dentro.scale.x = -1; this.m.forEach(m => S.add(m.raiz)); this.pared = .5; this.v = new T.Vector3();
  }
  /** x de la franja (0..1) -> mundo */
  x(u) { return (u - .5) * this.ancho; }
  /** tamaño del muñeco según el hueco que le deja la pared */
  tam(i) { const hueco = (i ? 1 - this.pared : this.pared) * this.ancho; return Math.min(1, Math.max(.3, hueco / 3.35)); }
  dibuja(dt) {
    this.m.forEach((m, i) => { if (dt) m.mueve(dt); m.raiz.position.x = this.x(this.pared) + (i ? .1 : -.1); const t = this.tam(i); m.escala += (t - m.escala) * (dt ? 1 - Math.exp(-dt * 14) : 1); m.raiz.scale.setScalar(m.escala); }); this.r.render(this.s, this.cam);
  }
  /** punto del muñeco -> píxeles de la franja */
  punto(i, p) { const v = this.v.copy(p); this.m[i].dentro.localToWorld(v).project(this.cam); return [(v.x + 1) / 2 * this.W, (1 - v.y) / 2 * this.H]; }
  /** retrato para el marcador */
  retrato(i, pose, w, h) {
    const m = this.m[i], cam = new T.PerspectiveCamera(20, w / h, .1, 60), rt = [], p0 = m.pose, t0 = m.t; this.m[1 - i].raiz.visible = false; const su = this.s.children.find(o => o.material?.isShadowMaterial); su.visible = false;
    m.pose = pose; m.t = .35; m.salta(); m.raiz.position.x = 0; m.raiz.scale.setScalar(1); m.raiz.updateMatrixWorld(true); const c = this.v.copy(m.cab); m.dentro.localToWorld(c); cam.position.set(c.x, c.y + .1, c.z + 9.4); cam.lookAt(c.x, c.y - .12, c.z);
    const r = this.r, ta = new T.Vector2(); r.getSize(ta); const pr = r.getPixelRatio(); r.setPixelRatio(1); r.setSize(w, h, false); r.render(this.s, cam); const k = document.createElement('canvas'); k.width = w; k.height = h; k.getContext('2d').drawImage(r.domElement, 0, 0);
    r.setPixelRatio(pr); r.setSize(ta.x, ta.y, false); this.m[1 - i].raiz.visible = true; su.visible = true; m.pose = p0; m.t = t0; m.salta(); return k;
  }
}
