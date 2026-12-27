// La tripulación: cada persona sale de su nombre, siempre con la misma pinta de pirata.
import { azar } from '../nuclear/modelo.js';
import { muneco as muneco_, prepara as prepara_ } from '../nuclear/actores.js';
const TELA = ['#b8342a', '#2f5f8f', '#2f7a5a', '#d8902a', '#6a3f80', '#8a4a2a', '#1f6a74', '#c0486a', '#54606a', '#7a8a3a'], CLARA = ['#f4e8d0', '#e8d8b0', '#d8e4e8', '#f0c8a0'], CAPA = ['#2a2230', '#5a1f1c', '#1f3248', '#2f3d2a', '#4a2c18'], PANT = ['#4a3a30', '#33405a', '#5a4632', '#2c2c38', '#6a5a42'];
const PLUMA = ['#d8402c', '#f4ecd8', '#3f9ab8', '#e8b02a', '#4f9a4c'];
export function pirata(user, o = {}) {      // lo que se pone cada uno; con o se fuerza algo (jefe, vip, maldito…)
  const r = azar(user + '~'), e = L => L[Math.floor(r() * L.length)], q = { mochila: 0, ancla: 1, ropa: e(TELA), ropa2: e(CLARA), pant: e(PANT), traje: e(['corsario', 'corsario', 'corsario', 'rayas', 'rayas', 'casaca', 'camiseta', 'peto', 'vestido']) }, g = r();
  const gafas = r(), pe = r(), ga = r(), pa = r(), ci = r(), ba = r(), so = r();
  if (q.traje === 'corsario') q.traje = 'chaleco'; if (q.traje !== 'peto') q.faja = e(TELA); q.hebilla = r() < .55; if (q.traje === 'rayas') q.ropa = e(['#b8342a', '#2f5f8f', '#2a2a34', '#2f7a5a']);
  q.gorro = g < .34 ? 'panuelo' : g < .58 ? 'capitan' : g < .68 ? 'marinero' : g < .74 ? 'paja' : g < .78 ? 'lana' : ''; if (q.gorro === 'capitan') { q.colGorro = e(CAPA); q.colGorro2 = r() < .7 ? '#f0b83a' : '#e8dcc0'; q.altoGorro = .26 + r() * .08; if (so < .5) q.pluma = e(PLUMA); } else if (q.gorro === 'panuelo') q.colGorro = e(TELA);
  q.gafas = gafas < .24 ? 'parche' : gafas < .32 ? 'vista' : gafas < .37 ? 'sol' : ''; q.parcheIzq = r() < .5; q.pendiente = pe < .42; q.garfio = ga < .09; q.pata = pa < .10; q.cicatriz = ci < .16; q.barba = ba < .20 ? 'barba' : ba < .30 ? 'bigote' : ba < .36 ? 'perilla' : '';
  if (o.corona) q.gorro = ''; if (o.esqueleto) { q.pata = q.garfio = false; if (q.traje === 'vestido') q.faja = 0; } if (o.jefe) { Object.assign(q, { gorro: 'capitan', colGorro: '#7a1f24', colGorro2: '#ffd23f', altoGorro: .36, pluma: '#f4ecd8', traje: 'casaca', ropa: '#7a1f24', galon: '#ffd23f' }); o = { ...o }; delete o.jefe; } return { ...q, ...o };
}
export const muneco = (u, o) => muneco_(u, pirata(u, o)), prepara = (u, o) => prepara_(u, pirata(u, o));
export const CAPITAN = { piel: '#eeb089', pelo: '#b8622a', peinado: 'melena', traje: 'casaca', ropa: '#7c2226', ropa2: '#f4ecd8', pant: '#33303c', galon: '#f0b83a', gorro: 'capitan', colGorro: '#2a2230', colGorro2: '#f0b83a', altoGorro: .36, pluma: '#d8402c', gafas: 'parche', parcheIzq: true, barba: 'mostacho', cejas: 1, narizota: 1, pecas: false, tirita: false, mancha: false, pendiente: 1, cicatriz: 0, faja: '#c8902c', hebilla: 1, garfio: 0, pata: 1, mochila: 0, iris: '#3a2a20', alto: 1.08, ancho: 1.12 };
