// El exterior: páramo con la central al fondo. Aquí cae la bomba y aquí llega el ejército.
import * as H from './three.js';
import { PI, sin, cos, min, max } from './modelo.js';
import { lerp, tope, suave, frena } from './actores.js';
export async function creaYermo(E) {
  const { r, cam } = E, [cielo, tierra] = await Promise.all([E.capa('yermo_cielo', ['azul'], .5), E.capa('yermo_tierra', '', 1)]);
  const lejos = E.esc3(1), gente = E.esc3(1, true), suelo = new H.Mesh(new H.PlaneGeometry(14, 22), E.sombraDe(.5)); suelo.rotation.x = -PI / 2; suelo.position.set(0, .012, -6); suelo.receiveShadow = true; suelo.renderOrder = -1; gente.s.add(suelo);
  const c = gente.sol.shadow.camera; c.left = -5; c.right = 5; c.top = 6; c.bottom = -4; c.far = 30; c.updateProjectionMatrix(); gente.sol.shadow.mapSize.set(2048, 2048); gente.sol.position.set(5, 7.5, 5); gente.sol.target.position.set(0, 0, -3); lejos.sol.position.set(5, 7.5, 5);
  // la seta: bolas de plastilina que suben y se van enfriando
  const N = 92, bola = new H.SphereGeometry(1, 22, 16), seta = new H.InstancedMesh(bola, new H.MeshStandardMaterial({ roughness: 1 }), N), brasa = new H.InstancedMesh(bola, new H.MeshBasicMaterial({ toneMapped: true }), 26), o = new H.Object3D(), col = new H.Color(), c2 = new H.Color(), az = i => (sin(i * 127.1 + 3.3) * 43758.5453 % 1 + 1) % 1; seta.frustumCulled = brasa.frustumCulled = false; seta.visible = brasa.visible = false; for (let i = 0; i < N; i++) seta.setColorAt(i, col); for (let i = 0; i < 26; i++) brasa.setColorAt(i, col); lejos.s.add(seta, brasa);
  const onda = new H.Mesh(new H.TorusGeometry(1, .16, 14, 80), new H.MeshStandardMaterial({ color: '#e8c89a', roughness: 1 })); onda.rotation.x = -PI / 2; onda.visible = false; lejos.s.add(onda);
  const Y = { lejos, gente, seta: -1, X: -2.3, Z: -30, tinte: new H.Color('#ffffff'), tinteCielo: new H.Color('#ffffff'), brillo: 1, onda: -1, azul: 0 };
  Y.pinta = t => {
    const v = E.vista, u = Y.seta; seta.visible = brasa.visible = u >= 0; if (u >= 0) {
      const sube = frena(tope(u / 2.6)), crece = frena(tope(u / 1.9)), H0 = .8 + 6.3 * sube, frio = tope((u - .5) / 3.2); let n = 0, m = 0;
      for (let i = 0; i < 30; i++) { const k = i / 29, y = k * H0, a = i * 2.4 + u * .5, w = (.95 - .45 * sin(k * PI) + .35 * k) * crece; o.position.set(Y.X + cos(a) * w * .55, y, Y.Z + sin(a) * w * .55); o.scale.setScalar(max(.01, (1.0 + .55 * az(i)) * crece * (.8 + .3 * sin(k * PI + 2)))); o.updateMatrix(); seta.setMatrixAt(n, o.matrix); col.set('#ffb04a').lerp(c2.set(i % 3 ? '#a8623c' : '#c47c4c'), tope(frio * 1.3 - k * .2)); seta.setColorAt(n++, col); }      // tallo
      for (let i = 0; i < 44; i++) { const a = i / 44 * 2 * PI * 3 + i * .3, fila = i % 3, g = u * 1.6 + fila * 2.1, Rr = (2.7 + .9 * cos(g)) * crece, y = H0 + .9 * sin(g) * crece; o.position.set(Y.X + cos(a) * Rr, y, Y.Z + sin(a) * Rr * .8); o.scale.setScalar(max(.01, (1.15 + .7 * az(i + 9)) * crece)); o.updateMatrix(); seta.setMatrixAt(n, o.matrix); col.set('#ffc04a').lerp(c2.set(['#d87a44', '#b8603c', '#e89a5c'][fila]), frio); seta.setColorAt(n++, col); }      // el sombrero, que gira hacia dentro
      for (let i = 0; i < 18; i++) { const a = i * 2.4, q = Math.sqrt(i / 18) * 2.2 * crece; o.position.set(Y.X + cos(a) * q, H0 + (1.55 - q * .22) * crece, Y.Z + sin(a) * q * .7); o.scale.setScalar(max(.01, (1.25 + .6 * az(i + 70)) * crece)); o.updateMatrix(); seta.setMatrixAt(n, o.matrix); col.set('#ffd87a').lerp(c2.set(i % 2 ? '#e08a50' : '#f0ac6c'), frio); seta.setColorAt(n++, col); }
      for (let i = 0; i < 26; i++) { const a = i * 2.4 + u, q = (i < 12 ? 2.4 : 1.0) * crece; o.position.set(Y.X + cos(a) * q, i < 12 ? H0 - .75 * crece : i / 26 * H0 * .6, Y.Z + 1 + sin(a) * q * .7); o.scale.setScalar(max(.01, (.7 + .5 * az(i + 40)) * crece * (1 - tope((u - 2.6) / 2.5)))); o.updateMatrix(); brasa.setMatrixAt(m, o.matrix); brasa.setColorAt(m++, col.set(i % 2 ? '#ff7a1a' : '#ffc83a').multiplyScalar(1.6)); }
      for (const q of [seta, brasa]) { q.instanceMatrix.needsUpdate = true; q.instanceColor.needsUpdate = true; } }
    onda.visible = Y.onda >= 0 && Y.onda < 1; if (onda.visible) { const k = Y.onda; onda.position.set(Y.X, .2, Y.Z); onda.scale.set(1 + 34 * k, 1 + 34 * k, 3 + 9 * k); }
    for (const [q, tin] of [[cielo, Y.tinteCielo], [tierra, Y.tinte]]) { const z = 1 + (v.z - 1) * (q === cielo ? .5 : 1), kz = q === cielo ? .5 : 1; q.u.vista.value.set(540 + (v.x - 540) * kz, 960 + (v.y - 960) * kz, z); q.u.luz.value.set(Y.brillo * (q === cielo ? 1 - Y.azul : 1), q === cielo ? Y.azul : 0, 0, 0); q.u.tinte.value.copy(tin); }
    for (const q of [lejos, gente]) { q.sol.intensity = q.base[1] * 1.25 * Y.brillo; q.hem.intensity = q.base[0] * (q === lejos ? 2.6 : 1.6); q.ver.intensity = q.roj.intensity = q.cal.intensity = 0; q.sol.color.copy(Y.sol || c2.set('#ffd0a0')); }
    E.enfoca(v); r.render(cielo.s, cam); r.render(lejos.s, cam); r.clearDepth(); r.render(tierra.s, cam); r.render(gente.s, cam);
  };
  return Y;
}
