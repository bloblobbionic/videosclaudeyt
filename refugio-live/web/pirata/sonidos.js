// Los efectos del barco. Se suman a los del búnker y, como aquellos, se sintetizan al momento, sin archivos.
import { FX, tono, soplo } from '../nuclear/sonido.js';
const R = (a, b) => a + Math.random() * (b - a);
Object.assign(FX, {
  chof(k = 1) { soplo(700, .55, 1.1 * k, 0, .5, 220); soplo(2600, .5, .45 * k, .05, .6, 900); tono(170, 55, .3, .5 * k); for (let i = 0; i < 7; i++) tono(R(500, 1200), R(900, 1900), .05, .06, 'sine', .25 + i * .06); }, ola() { soplo(260, 1.3, 1.6, 0, .5, 900); soplo(1800, 1.1, .7, .35, .5, 500); },
  gaviota() { for (let i = 0; i < 3; i++) { tono(1250, 1700, .09, .13, 'sawtooth', i * .24); tono(1700, 980, .15, .13, 'sawtooth', i * .24 + .08); } }, loro() { tono(900, 1500, .08, .16, 'sawtooth'); tono(1500, 700, .14, .16, 'sawtooth', .08); tono(1100, 1600, .07, .12, 'square', .26); tono(1600, 800, .13, .12, 'square', .33); },
  mono() { for (let i = 0; i < 6; i++) tono(520 + i * 60, 820 + i * 80, .07, .14, 'sawtooth', i * .10); }, ladra(n = 2) { for (let i = 0; i < n; i++) { tono(330, 180, .10, .34, 'sawtooth', i * .22); soplo(900, .08, .4, i * .22); } },
  campana(n = 2) { for (let i = 0; i < n; i++) for (const [f, v] of [[1180, .22], [2360, .10], [3130, .07]]) tono(f, f * .995, 1.1, v, 'sine', i * .34); }, madera() { for (let i = 0; i < 5; i++) tono(R(170, 240), R(120, 170), .07, .20, 'sawtooth', i * .08); soplo(500, .3, .15, 0, 4, 300); },
  fantasma() { tono(300, 520, .9, .13, 'sine'); tono(520, 240, 1.0, .13, 'sine', .8); tono(304, 526, .9, .08, 'triangle'); soplo(700, 1.8, .16, 0, 3, 300); }, rugido() { tono(95, 48, 1.7, .55, 'sawtooth'); tono(143, 60, 1.5, .30, 'square'); soplo(260, 1.7, 1.2, 0, .6, 110); for (let i = 0; i < 3; i++) { tono(420, 230, .11, .22, 'sawtooth', .35 + i * .2); soplo(1000, .08, .3, .35 + i * .2); } },      // ruge y ladra a la vez
  mordisco() { soplo(1800, .05, 1.2); tono(260, 90, .10, .8, 'square'); }, peligro() { for (let i = 0; i < 4; i++) tono(i % 2 ? 92 : 82, i % 2 ? 90 : 80, .17, .55, 'sawtooth', i * .21); }, huesos() { for (let i = 0; i < 12; i++) { tono(R(700, 1700), R(500, 900), .03, .22, 'square', R(0, .5)); } },
  mecha(d = .5) { soplo(5200, d, .30, 0, .7); }, ballena() { tono(140, 260, .8, .30, 'sine'); tono(260, 120, .9, .30, 'sine', .7); }, chorro(d) { soplo(1500, d, .9, 0, .5, 2400); }, salto() { tono(260, 620, .20, .28, 'triangle'); }, cuerda() { soplo(1200, .25, .4, 0, 2, 3200); }, cohete2() { tono(420, 1900, .55, .08); soplo(1500, .5, .5, .5); for (let i = 0; i < 8; i++) soplo(4200, .02, .4, .6 + i * .05); }
});
export { FX };
