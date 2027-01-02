// Repertorio de poses. Pared en x = 0, el muñeco está en x < 0. yaw: 90° mira a la pared, 0 mira al público, -90° le da la espalda.
// Cada función devuelve dónde quiere estar cada cosa; los muelles de muneco.js ponen la inercia.
const G = Math.PI / 180, s = Math.sin, c = Math.cos, PI = Math.PI, lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
/** punto del cuerpo (x a su izquierda, y altura, z hacia delante) -> mundo */
const cu = (o, k, x, y, z) => { const a = s(o.yaw), b = c(o.yaw); o[k + 'x'] = o.px + x * b + z * a; o[k + 'y'] = y; o[k + 'z'] = o.pz - x * a + z * b; };
const pie = (o, l, x, z, giro = 0, y = 0, i = 0) => { const a = s(o.yaw), b = c(o.yaw); o[l + 'fx'] = o.px + x * b + z * a; o[l + 'fy'] = y; o[l + 'fz'] = o.pz - x * a + z * b; o[l + 'fg'] = o.yaw + giro; o[l + 'fi'] = i; };
const base = (x, yaw) => ({ px: x, py: .98, pz: 0, yaw: yaw * G, lean: 0, roll: 0, hy: 0, hp: 0, hr: 0, rojo: 0, palma: 0, estira: 0, cara: 'normal' });

export const POSES = {
  espera(t) { const o = base(-1.95, 28); o.py += .025 * s(t * 3.2); o.hr = .04 * s(t * 1.6); o.hp = .03 * s(t * 3.2 + .5); pie(o, 'l', .24, .02, .25); pie(o, 'r', -.24, .02, -.25); cu(o, 'lh', .62, 1.05 + .03 * s(t * 3.2), .18); cu(o, 'rh', -.62, 1.05 + .03 * s(t * 3.2), .18); return o; },
  // de espaldas a la pared, aguantando el empujón del otro
  aguanta(t) {
    const o = base(-1.3, -58), q = s(t * 47) * .012 + s(t * 31) * .012; o.k = 19; o.py = .86 + .02 * s(t * 9); o.lean = -.16 + q; o.hp = .17 + .05 * s(t * 9) + q; o.hr = -.1 + q * 2; o.hy = .12; o.rojo = 1; o.estira = -.05 + .02 * s(t * 9); o.cara = 'aguanta'; o.px += q;
    o.lfx = -2.2; o.lfy = 0; o.lfz = .34; o.lfg = -64 * G; o.lfi = 0; o.rfx = -2.58; o.rfy = 0; o.rfz = -.34; o.rfg = -74 * G; o.rfi = 0; o.lhx = -.42; o.lhy = 1.05; o.lhz = .6; o.rhx = -.38; o.rhy = 1.0; o.rhz = -.5; o.lpuno = o.rpuno = 1; return o;
  },
  // empujón con las dos manos
  empuja(t) {
    const o = base(-1.84, 66), e = .5 + .5 * s(t * 8); o.k = 18; o.py = .84 - .03 * e; o.px += .07 * e; o.lean = .5 + .05 * e; o.hp = -.06 + .06 * e; o.hy = -.16; o.hr = -.05; o.cara = t % 2.6 > 1.9 ? 'alegre' : 'decidida'; o.palma = 1; o.pared = 1;
    o.lhx = o.rhx = -.13; o.lhy = 1.42; o.rhy = 1.55; o.lhz = -.28; o.rhz = .34; o.rfx = -1.5; o.rfy = 0; o.rfz = .3; o.rfg = 74 * G; o.rfi = 0; o.lfx = -2.95; o.lfy = .05; o.lfz = -.22; o.lfg = 82 * G; o.lfi = .45; return o;
  },
  // golpe de palma, con una pierna adelantada
  palmada(t) {
    const o = base(-1.72, 56), e = lim(1 - t * 3); o.k = 24; o.py = .76; o.lean = .32 + .2 * e; o.hp = -.04; o.hy = -.1; o.cara = 'decidida'; o.palma = .9; o.pared = 1; o.rhx = -.13; o.rhy = 1.5; o.rhz = .25; cu(o, 'lh', .55, 1.25, -.1); o.lpuno = 1;
    o.rfx = -1.15; o.rfy = 0; o.rfz = .32; o.rfg = 72 * G; o.rfi = 0; o.lfx = -2.75; o.lfy = .03; o.lfz = -.25; o.lfg = 62 * G; o.lfi = .3; return o;
  },
  // puñetazos seguidos flotando
  punos(t) {
    const o = base(-1.72, 68), a = t * 24, L = lim(.5 + .9 * s(a)), R = 1 - L; o.k = 30; o.py = 1.5 + .1 * s(t * 7); o.lean = .32; o.roll = .1 * s(a); o.hp = -.12; o.hy = -.24; o.cara = 'estrellas'; cu(o, 'lh', .22, o.py + .62, .5 + .75 * L); cu(o, 'rh', -.22, o.py + .55, .5 + .75 * R); o.lpuno = o.rpuno = 1; o.pared = 1;
    pie(o, 'r', -.2, -.05, 0, .55 + .1 * s(t * 9), .5); pie(o, 'l', .2, -.62, 0, .5 - .1 * s(t * 9), .9); return o;
  },
  // patada voladora, pedaleando
  patada(t) {
    const o = base(-1.72, 58), a = t * 20, L = lim(.5 + .9 * s(a)), R = 1 - L; o.k = 27; o.py = 1.45 + .08 * s(t * 8); o.lean = -.36; o.hp = -.02; o.hy = -.3; o.cara = 'estrellas'; cu(o, 'lh', .5, o.py + .75, .35); cu(o, 'rh', -.5, o.py + .75, .35); o.lpuno = o.rpuno = 1;
    pie(o, 'l', .16, .3 + 1.15 * L, 0, .85 + .25 * L, -1.1 * L); pie(o, 'r', -.16, .3 + 1.15 * R, 0, .75 + .25 * R, -1.1 * R); return o;
  },
  // patada en giro con aros de viento
  giro(t) {
    const o = base(-1.75, 60); o.yaw += t * 15; o.k = 34; o.am = 1; o.py = 1.42 + .07 * s(t * 8); o.lean = -.14; o.hp = .03; o.cara = 'feliz'; cu(o, 'lh', .45, o.py + .8, .4); cu(o, 'rh', -.45, o.py + .8, .4); o.lpuno = o.rpuno = 1; pie(o, 'l', .2, 1.3, 0, 1.12, -1.2); pie(o, 'r', -.12, -.05, 0, .4, .7); o.aros = 1; return o;
  },
  // salto de entrada del supercombo
  salto(t) { const o = base(-1.95, 40 + 360 * lim(t / .5)), y = s(PI * lim(t / .55)); o.k = 30; o.am = 1; o.py = 1 + 1.5 * y; o.cara = 'alegre'; o.estira = .1 * y; cu(o, 'lh', 1.12, o.py + 1.5, .5); cu(o, 'rh', -1.12, o.py + 1.5, .5); o.lpuno = o.rpuno = 1; pie(o, 'l', .2, -.2 * y, 0, 1.15 * y, .5 * y); pie(o, 'r', -.2, -.35 * y, 0, 1.25 * y, .7 * y); return o; },
  // va ganando: enseña la copa
  copa(t) {
    const o = base(-1.85, 8), b = Math.abs(s(t * 6)); o.k = 17; o.py = .98 + .07 * b; o.roll = .06 * s(t * 6); o.hr = -.1 * s(t * 6); o.hy = .1; o.cara = t % 3 < 1.9 ? 'guino' : 'feliz'; o.copa = 1; cu(o, 'rh', -1.22, 1.95 + .14 * b, .5); cu(o, 'lh', 1.1, 2.0 + .14 * b, .42); o.lpuno = o.rpuno = 1; pie(o, 'l', .27, 0, .3); pie(o, 'r', -.27, 0, -.3); return o;
  },
  // va ganando: saluda con la copa bajo el brazo
  saluda(t) { const o = base(-1.9, 34); o.py += .03 * s(t * 6); o.hr = .08 * s(t * 3); o.hp = -.06; o.cara = t % 2 < 1.2 ? 'alegre' : 'guino'; o.copa = 2; cu(o, 'lh', .98, 1.95 + .05 * s(t * 11), .4 + .1 * s(t * 11)); cu(o, 'rh', -.48, 1.32, .52); o.rpuno = 1; pie(o, 'l', .24, .08, .2); pie(o, 'r', -.24, -.04, -.2); return o; },
  // va perdiendo mucho: empuja mareado
  mareo(t) { const o = base(-1.75, 50); o.k = 11; o.py = .84; o.lean = .3; o.roll = .1 * s(t * 3); o.hr = .22 * s(t * 3.4); o.hp = .08 + .1 * c(t * 3.4); o.hy = -.3; o.cara = 'mareo'; o.palma = 1; o.pared = 1; o.lhx = o.rhx = -.13; o.lhy = 1.25; o.rhy = 1.4; o.lhz = -.22; o.rhz = .38; o.rfx = -1.45; o.rfy = 0; o.rfz = .3; o.rfg = 1.1; o.rfi = 0; o.lfx = -2.5; o.lfy = .03; o.lfz = -.2; o.lfg = 1.2; o.lfi = .3; return o; },
  // va perdiendo mucho: llora
  llora(t) { const o = base(-1.9, 12), q = Math.abs(s(t * 9)); o.k = 15; o.py = .93 + .03 * q; o.lean = .1; o.hp = .1 + .07 * q; o.hr = .1 * s(t * 4.5); o.cara = 'berrea'; o.lagrimas = 1; cu(o, 'lh', .5, 2.1 + .06 * q, 1.06); cu(o, 'rh', -.5, 2.1 + .06 * q, 1.06); o.lpuno = o.rpuno = 1; pie(o, 'l', .17, 0, -.1); pie(o, 'r', -.17, 0, .1); return o; },
  sollozo(t) { const o = base(-1.85, -14), q = Math.abs(s(t * 5)); o.k = 13; o.py = .92; o.lean = .16; o.hp = .2 + .05 * q; o.hr = -.1; o.cara = 'llora'; o.lagrimas = 1; cu(o, 'rh', -.34, 2.12 + .05 * q, 1.08); cu(o, 'lh', .46, 1.0, .3); pie(o, 'l', .17, 0, -.1); pie(o, 'r', -.17, 0, .1); return o; },
  // ronda ganada
  victoria(t) { const b = Math.abs(s(t * 7.5)), o = base(-2, 14); o.k = 24; o.py = .95 + .75 * b; o.cara = 'estrellas'; o.estira = .07 * b - .03; o.hr = .1 * s(t * 3.75); cu(o, 'lh', 1.16, o.py + 1.4, .5); cu(o, 'rh', -1.16, o.py + 1.4, .5); o.lpuno = o.rpuno = 1; pie(o, 'l', .24, -.1 * b, .2, .7 * b, .5 * b); pie(o, 'r', -.24, -.2 * b, -.2, .7 * b, .6 * b); return o; },
};
