// Escena del refugio: decorado en capas con cámara móvil + recortes en un canvas a 30 fps. Todo lo decide el servidor (refugio.py).
(async () => {
const $ = i => document.getElementById(i), esc = $('esc'), Q = new URLSearchParams(location.search);
const ajusta = () => { const k = Math.min(innerWidth / 1080, innerHeight / 1920); esc.style.transform = `translate(${(innerWidth - 1080 * k) / 2}px,0) scale(${k})`; }; ajusta(); addEventListener('resize', ajusta);
if (location.search === '?ventana') {      // ventana para capturar: 9:16 exacto y lo más grande que quepa en la pantalla
  const mide = () => { const h = Math.floor(screen.availHeight - (outerHeight - innerHeight)), a = Math.round(h * 9 / 16) + outerWidth - innerWidth; if (Math.abs(outerWidth - a) > 2 || Math.abs(outerHeight - screen.availHeight) > 2) resizeTo(a, screen.availHeight); }; setTimeout(mide, 500); setTimeout(mide, 1500);
}
const img = async s => createImageBitmap(await (await fetch('arte/' + s)).blob());
const [A, atlas, frente, cerca, puerta, fuego, frenteRojo, frenteDentro] = await Promise.all([fetch('arte/arte.json').then(r => r.json()), ...['atlas', 'frente', 'cerca', 'puerta', 'fuego', 'frente_rojo', 'frente_dentro'].map(n => img(n + '.webp'))]);
const M = A.m, F = A.f, PIV = A.piv, cv = $('c'), g = cv.getContext('2d'), TOP = 300; let RC = 1, ligero = Q.has('ligero') ? 1 : 0, lentos = 0;      // RC: resolución del lienzo, la justa para el tamaño de la ventana
const afina = () => { const r = ligero ? .5 : Math.max(.6, Math.min(1, Math.min(innerWidth / 1080, innerHeight / 1920) * 1.45)); if (Math.abs(r - RC) > .04 || cv.width === 300) { RC = r; cv.width = 1400 * RC; cv.height = 1720 * RC; } }; afina(); addEventListener('resize', afina); await document.fonts.ready;
const FPS = +(Q.get('fps') || 30), K = 2.3 * .9;      // alto de un personaje en metros * escala
const lerp = (a, b, k) => a + (b - a) * k, mez = (p, q, k) => ({ x: lerp(p.x, q.x, k), y: lerp(p.y, q.y, k), e: lerp(p.e, q.e, k) }), R = (a, b) => a + Math.random() * (b - a);
let T = 0;

// ---------- sonido (Web Audio; los efectos se sintetizan) ----------
const AC = new AudioContext(), sal = AC.createDynamicsCompressor(), vMus = AC.createGain(), vVoz = AC.createGain();
sal.connect(AC.destination); vMus.connect(sal); vVoz.connect(sal); const oido = AC.createAnalyser(), onda = new Uint8Array(512); oido.fftSize = 512; vVoz.connect(oido); const MUS = +(Q.get('musica') ?? .16); vMus.gain.value = MUS; vVoz.gain.value = 1.25;
const boton = $('ini'); setTimeout(() => { if (AC.state !== 'running') boton.style.display = 'block'; }, 600); setTimeout(() => boton.remove(), 9000); addEventListener('pointerdown', () => AC.resume()); setInterval(() => AC.state !== 'running' && AC.resume(), 3000);      // el botón nunca se queda en pantalla en pleno directo
  boton.onclick = () => { AC.resume(); boton.remove(); };
fetch('arte/musica.ogg').then(r => r.arrayBuffer()).then(b => AC.decodeAudioData(b)).then(b => { const s = AC.createBufferSource(); s.buffer = b; s.loop = true; s.connect(vMus); s.start(); });
const ruido = AC.createBuffer(1, AC.sampleRate, AC.sampleRate); { const d = ruido.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
function tono(f0, f1, d, v = .3, tipo = 'sine', t0 = 0) { const t = AC.currentTime + t0, o = AC.createOscillator(), n = AC.createGain(); o.type = tipo; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + d); n.gain.setValueAtTime(v, t); n.gain.exponentialRampToValueAtTime(.001, t + d); o.connect(n).connect(vFx); o.start(t); o.stop(t + d); }
function soplo(f, d, v = .3, t0 = 0, q = 1) { const t = AC.currentTime + t0, s = AC.createBufferSource(), b = AC.createBiquadFilter(), n = AC.createGain(); s.buffer = ruido; b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q; n.gain.setValueAtTime(v, t); n.gain.exponentialRampToValueAtTime(.001, t + d); s.connect(b).connect(n).connect(vFx); s.start(t, Math.random() * .3, d); }
const FX = {
  puerta() { for (let i = 0; i < 6; i++) { soplo(900, .07, .5, i * .06); tono(140, 90, .08, .2, 'square', i * .06); } }, cierra() { soplo(300, .25, 1); tono(90, 40, .3, .6); },
  bien() { [523, 659, 784, 1047].forEach((f, i) => tono(f, f, .22, .22, 'triangle', i * .07)); }, curra() { [392, 392, 587].forEach((f, i) => tono(f, f, .16, .25, 'triangle', i * .11)); soplo(2500, .06, .5, .02); soplo(2500, .06, .5, .24); },
  vip() { [[523, 0], [523, .13], [523, .26], [784, .39], [659, .62], [784, .76], [1047, .9]].forEach(([f, t], i) => { const d = i > 5 ? .7 : .18; tono(f, f, d, .2, 'square', t); tono(f / 2, f / 2, d, .2, 'triangle', t); }); },
  mal() { tono(220, 110, .45, .3, 'sawtooth'); tono(208, 100, .45, .25, 'sawtooth'); }, muelle() { tono(160, 900, .32, .5, 'triangle'); tono(900, 220, .9, .16, 'sine', .3); }, plof() { soplo(260, .3, 1); tono(120, 50, .25, .5); },
  escaner() { for (let i = 0; i < 6; i++) tono(1400, 1400, .06, .16, 'square', i * .13); }, moneda() { [988, 1319, 1568].forEach((f, i) => tono(f, f, .25, .2, 'square', i * .08)); },
  sirena() { for (let i = 0; i < 3; i++) { tono(330, 700, .55, .28, 'sawtooth', i * 1.1); tono(700, 330, .55, .28, 'sawtooth', i * 1.1 + .55); } }, grunyido() { const p = R(70, 110); tono(p, p * .7, .8, .22, 'sawtooth'); soplo(400, .7, .25); }, paso() { soplo(180, .05, .25); },
  helice(d) { for (let i = 0; i < d * 11; i++) soplo(170, .07, .28, i / 11); }, canon() { soplo(140, .6, 1.4, 0, .6); tono(110, 32, .5, .8); soplo(1800, .12, .5); }, cohete() { tono(500, 1700, .3, .07, 'sine'); soplo(2600, .4, .18, .3); } };
let vFx; const nuevoFx = () => { if (vFx) vFx.disconnect(); vFx = AC.createGain(); vFx.gain.value = .5; vFx.connect(sal); }; nuevoFx();
function musica(k) { vMus.gain.cancelScheduledValues(AC.currentTime); vMus.gain.setTargetAtTime(MUS * k, AC.currentTime + (k < 1 ? 0 : .8), k < 1 ? .07 : .45); }      // casi desaparece mientras alguien habla y vuelve despacio cuando nadie contesta
let habla = { quien: '', fin: 0 }, sonando = null, nVoz = 0;
function calla() { nVoz++; habla = { quien: '', fin: 0 }; if (sonando) { try { sonando.stop(); } catch (e) {} sonando = null; } musica(1); }
async function di(v, quien) {      // una sola voz a la vez: la nueva corta la anterior
  calla(); const yo = nVoz; habla = { quien, fin: T + v.dur }; if (!v.audio || AC.state !== 'running') return;
  try { const b = await AC.decodeAudioData(await (await fetch(v.audio)).arrayBuffer()), s = AC.createBufferSource(); if (yo !== nVoz) return; sonando = s; s.buffer = b; s.playbackRate.value = v.tono; s.connect(vVoz); s.onended = () => { if (sonando === s) musica(1); }; musica(.2); s.start(); habla = { quien, fin: T + b.duration / v.tono }; } catch (e) { console.warn('voz', e); }
}

// ---------- cámara: planos con movimiento suave, balanceo de cámara en mano y profundidad ----------
// el plano dice qué punto de la escena (x,y) queda en el centro útil de la pantalla (540,CY: el hueco entre los bocadillos y la barra de likes) y con cuánto zoom
const CY = 1108;
const GEN = { x: 540, y: 1110, z: 1.08 }, PUERTA = { x: 590, y: 1040, z: 1.3 }, COLA = { x: 275, y: 1130, z: 1.42 }, DOS = { x: 660, y: 1078, z: 1.26 }, GARITA = { x: 800, y: 938, z: 1.46 }, elige = L => L[Math.floor(Math.random() * L.length)];
let cam = { ...GEN }, obj = GEN, camT = 0, camK = 2.6, tiembla = 0, ultimo = '';
function plano(o, k = 2.6) { obj = o; camK = k; camT = T; }      // k: rapidez (2 suave, 8 latigazo)
const visita = () => { const q = elige([{ x: 505, y: 1192, z: 1.44, e: .012 }, { x: 420, y: 1150, z: 1.2, e: .03 }, { x: 560, y: 1160, z: 1.3, e: .02 }, { x: 499, y: 1120, z: 1.6, e: -.02 }].filter(q => q.z !== ultimo)); ultimo = q.z; return q; };
const capas = [[$('lejos'), .5, .45], [$('medio'), 1, 1]];
function mueveCamara(dt) {
  const s = obj.s && obj.s(), k = 1 - Math.exp(-dt * camK), z = Math.max(1, obj.z + (obj.e || 0) * Math.min(7, T - camT));
  cam.z += (z - cam.z) * k; cam.x += ((s ? s.x : obj.x) - cam.x) * k; cam.y += ((s ? s.y : obj.y) - cam.y) * k;
  const Z = cam.z * (1 + Math.sin(T * .31) * .012), a = 540 / Z, X = Math.max(a - 156, Math.min(1236 - a, cam.x + Math.sin(T * .43) * 15 + Math.sin(T * 1.1) * 4)), Y = Math.max(CY / Z - 96, Math.min(2076 - (1920 - CY) / Z, cam.y + Math.sin(T * .37 + 1) * 10 + Math.sin(T * .97) * 3)), t = T < tiembla ? 11 : 0, tx = t && R(-t, t), ty = t && R(-t, t);
  for (const [e, kz, kx] of capas) { const zz = 1 + (Z - 1) * kz, x = 540 + (X - 540) * kx, y = CY + (Y - CY) * kx; e.style.transform = `translate(${(540 - x * zz + tx).toFixed(2)}px,${(CY - y * zz + ty).toFixed(2)}px) scale(${zz.toFixed(4)})`; }
  ver = { X, Y, Z };
}
let ver = { X: 540, Y: 1060, Z: 1 };

// ---------- actores ----------
const gente = new Map(), zombis = []; let part = [], frentePers = null, tiempos = [];
const dentroDe = (s, f) => tiempos.push([T + s, f]);
const et = $('cola');
function nuevo(d, i) {
  const p = M.cola[Math.min(i, 8)], a = { ...d, pos: { ...p, x: p.x - (i > 7 ? 120 : 40) }, ob: p, fase: R(0, 9), parp: R(0, 4), tic: R(2, 9), giro: 0, alfa: 0, modo: 'cola' };
  a.et = document.createElement('div'); a.et.className = 'et'; et.append(a.et); return a;
}
function borra(a) { a.et.remove(); gente.delete(a.id); suelto(a); }
function ponCola(L) {
  const ids = new Set(L.map(d => d.id));
  L.forEach((d, i) => { let a = gente.get(d.id); if (!a) { gente.set(d.id, a = nuevo(d, i)); if (T < llegan) a.pos.x = -120 - i * 60; } if (a.modo !== 'cola') return; if (a.puesto - i > 1) { a.gesto = 'v'; a.gestoFin = T + 1.4; } a.ob = M.cola[i]; a.puesto = i; a.et.textContent = d.user ? '@' + d.user : ''; a.et.classList.toggle('vip', !!d.vip); a.et.style.display = d.user && i < 1 ? '' : 'none'; });
  for (const a of gente.values()) if (a.modo === 'cola' && !ids.has(a.id)) borra(a);
}
function anima(a, dur, f, fin) { a.an = { t0: T, dur, f, fin }; }
const pon = (a, g, s) => { a.gesto = g; a.gestoFin = T + s; };
const reacciona = (g, s, parte = .7) => { for (const a of gente.values()) if (a.modo === 'cola' && Math.random() < parte) dentroDe(R(0, .35), () => pon(a, g, s * R(.7, 1.2))); };      // la cola reacciona a lo que pasa
const humo = (x, y, n, r) => { for (let i = 0; i < n; i++) part.push({ x: x + R(-r, r) * .5, y: y + R(-10, 10), vx: R(-60, 60), vy: R(-70, -20), g: -20, r: R(.5, 1) * r, h: 1, t: T, d: R(.7, 1.3) }); };
const chispas = (x, y, n, cols, v = 520) => { for (let i = 0; i < n; i++) { const a = R(0, 6.3), s = R(.2, 1) * v; part.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s - 240, g: 900, r: R(6, 15), c: cols[i % cols.length], t: T, d: R(.6, 1.3) }); } };

// ---------- el jefe: baja a la garita, decide y se va ----------
let jefe = null, aparta = 0; const SITIO = { x: 806, y: 1243, e: 200 };
// quien acaba su mandato se queda de ayudante: un paso al lado del portero, sin boina y sin decidir nada
let ayuda = null, junto = 0; const idos = [], LADO = { x: 938, y: 1228, e: 172 }, DETRAS = { x: 894, y: 1142, e: 160 };      // con jefe en la garita, el ayudante se asoma entre los dos
const seVa = (a, fin) => {      // salta de la garita y se marcha andando
  const de = { ...a.pos }; a.modo = 'va'; FX.muelle();
  anima(a, 2.3, k => { if (k < .22) { const q = k / .22; a.pos = mez(de, { x: 690, y: 1400, e: 204 }, q); a.pos.y -= Math.sin(q * Math.PI) * 130; a.fuera = q > .4; a.anda = 0; } else { a.anda = 1; const q = (k - .22) / .78; a.izq = 1; a.pos = mez({ x: 690, y: 1400, e: 204 }, { x: -190, y: 1450, e: 212 }, q); } }, () => { suelto(a); fin(); });
};
function ponAyuda(h, j) {
  if (ayuda && (!h || h.user !== ayuda.user)) {
    const a = ayuda; ayuda = null;
    if (j && j.user === a.user && !jefe) { jefe = a; a.turnos = j.turnos; a.modo = 'garita'; const de = { ...a.pos }; anima(a, .7, k => a.pos = mez(de, SITIO, k), () => { pon(a, 'S', 1.3); FX.bien(); chispas(830, 1000, 26, ['#ffd23f', '#ff9de6', '#fff']); }); }      // ha vuelto a pagar: recupera el mando
    else { idos.push(a); seVa(a, () => idos.splice(idos.indexOf(a), 1)); }
  }
  if (!h || ayuda) return;
  if (jefe && jefe.user === h.user && jefe.modo === 'garita') { ayuda = jefe; jefe = null; ayuda.modo = 'ayuda'; ayuda.gestoFin = 0; pon(ayuda, 'v', 1.6); }
  else ayuda = { ...h, pos: { ...LADO }, fase: R(0, 9), parp: R(0, 4), giro: 0, alfa: 1, modo: 'ayuda' };
}
function ponJefe(j) {
  if (jefe && (!j || j.user !== jefe.user) && jefe.modo !== 'va') {
    const a = jefe; seVa(a, () => { if (jefe === a) jefe = null; });
  }
  if (!j) return;
  if (jefe && jefe.user === j.user && jefe.modo !== 'va') { jefe.turnos = j.turnos; return; }
  const viejo = jefe && jefe.modo === 'va' || idos.length, a = { ...j, pos: { ...SITIO }, fase: R(0, 9), parp: R(0, 4), giro: 0, alfa: 1, modo: 'garita' };
  if (!vistoEstado) { jefe = a; return; }
  const llega = () => { if (!quiereJefe || quiereJefe.user !== j.user || jefe && jefe.modo !== 'va') return; a.turnos = quiereJefe.turnos; jefe = a; a.modo = 'llega'; a.fuera = 1; a.pos = { x: -190, y: 1450, e: 212 }; FX.paso(); plano({ s: () => ({ x: Math.max(330, a.pos.x + 90), y: 1110 }), z: 1.16 }, 3.2);
    anima(a, 2, k => { if (k < .74) { a.anda = 1; a.pos = mez({ x: -190, y: 1450, e: 212 }, { x: 690, y: 1400, e: 204 }, k / .74); } else { a.anda = 0; const q = (k - .74) / .26; a.pos = mez({ x: 690, y: 1400, e: 204 }, SITIO, q); a.pos.y -= Math.sin(q * Math.PI) * 170; a.fuera = q < .6; } }, () => { a.modo = 'garita'; a.pos = { ...SITIO }; pon(a, 'S', 1.3); FX.bien(); chispas(830, 1000, 26, ['#ffd23f', '#ff9de6', '#fff']); plano({ x: 800, y: 985, z: 1.4 }, 3.4); }); };
  viejo ? dentroDe(2.4, llega) : llega();
}

// ---------- mensajes ----------
const v = (e, on) => $(e).classList.toggle('v', on), boca = $('bocadillo'); let puertaK = 0, puertaO = 0, brazo = '', brazoFin = 0, escan = 0, horda = null, asalto = null, estampida = null, llegan = 0, nAviso = 0, nJefe = 0, vistoEstado = false, quiereJefe = null, congela = false, pendiente = null;
function bocadillo(clase, texto, de = '') { boca.className = clase + (texto.length > 88 ? ' m' : ''); boca.textContent = texto; if (de) { const i = document.createElement('i'); i.textContent = de; boca.prepend(i); } boca.ancho = boca.offsetWidth; boca.izq = boca.offsetLeft; }
const gestoP = (g, s) => { brazo = g; brazoFin = T + s; };      // gesto del portero
function foto(e, url, sprite) {
  e.textContent = ''; e.style.background = '';
  if (url) { const i = new Image(); i.referrerPolicy = 'no-referrer'; i.style.cssText = 'width:100%;height:100%;object-fit:cover'; i.onerror = () => foto(e, '', sprite); i.src = url; e.append(i); return; }
  const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = c.height = 264; c.style.cssText = 'display:block;width:100%;height:100%'; x.setTransform(.84, 0, 0, .84, 126, 408); muneco(x, 'g' + sprite, { ...QUIETO, h: .04 }); e.append(c);
}
const COLS = { E: '#1c9a5b', T: '#d98a00', F: '#c9252d', M: '#5c9a12' };
const MSG = {
  estado(m) {
    if (congela) { pendiente = m; return; }      // durante el rescate los números no cambian hasta la partida nueva
    esc.classList.toggle('tk', !!m.menu); $('dia').textContent = m.dia; $('gente').textContent = m.gente; for (const k of ['comida', 'defensa']) { $(k).style.transform = `scaleX(${m[k] / 100})`; $(k).classList.toggle('bajo', m[k] < 25); }
    ponCola(m.cola); ponLista(m); ponFaltan(m.noche);
    const j = quiereJefe = m.jefe; $('jefe').style.display = j ? 'block' : 'none'; if (j) $('jefe').textContent = `👑 @${j.user.length > 14 ? j.user.slice(0, 13) + '…' : j.user} · ${j.turnos} turno${j.turnos === 1 ? '' : 's'}` + (j.mas > 0 ? ` (+${j.mas})` : ''); ponAyuda(m.ayudante, j); ponJefe(j); vistoEstado = true;
    $('likes').firstElementChild.style.transform = `scaleX(${m.likes / m.meta})`; $('likes').lastElementChild.textContent = `❤ ${m.likes} / ${m.meta} likes → caja de suministros`;
  },
  turno(m) {
    let a = gente.get(m.p.id); if (!a) gente.set(m.p.id, a = nuevo(m.p, 0)); a.modo = 'marca'; a.et.style.display = 'none'; frentePers = a; const de = { ...a.pos }, D = m.voz.dur;
    a.guion = Array.from({ length: 12 }, (_, i) => i % 2 ? 'h' : elige(['g', 'k', 'g', 'k', 'r', 'v', 'h'])); const P = m.llega || .75; a.desde = T + P; anima(a, P, k => { a.pos = mez(de, M.marca, k); a.anda = k < 1; });
    if (jefe?.modo !== 'llega') plano({ s: () => ({ x: a.pos.x + 130, y: 1130 }), z: 1.16 }, 4);
    dentroDe(P * .6, () => { $('user').textContent = m.p.vecino ? m.p.user : '@' + m.p.user; $('msg').textContent = m.voz.texto; $('carta').classList.toggle('l', m.voz.texto.length > (m.p.sube ? 40 : 60)); cuenta(m.p.sube || 0); foto($('foto'), m.p.foto, m.p.sprite); $('carta').classList.toggle('vip', !!m.p.vip); v('carta', true); }); dentroDe(P, () => { di(m.voz, 'gente'); plano(visita(), 5); });
    if (D > 2.6) dentroDe(P + D * .55, () => { if (Math.random() < .3) { reacciona('g', 1, .5); plano(COLA, 6); } else { gestoP('t', D * .45); if (jefe) pon(jefe, 'T', D * .45); plano({ ...GARITA, e: .02 }, 6); } });
    if (D > 4.4) dentroDe(P + D * .8, () => plano(visita(), 6));
  },
  espera_jefe(m) {      // cuenta atrás hasta que el jefe conteste en el chat
    const n = ++nJefe; di(m.voz, 'portero'); gestoP('p', 1); if (jefe) pon(jefe, 'T', m.seg); plano({ x: 790, y: 950, z: 1.36, e: .025 }, 4);
    const pinta = s => { if (n !== nJefe || !boca.classList.contains('g') && s < m.seg) return; if (s <= 0) { boca.className = ''; return; } bocadillo('g v', `${m.quien}, escribe ${m.pago ? 'SÍ o CURRA' : 'SÍ, NO o CURRA'} (${s})`); if (s < m.seg && s % 6 === 0) { const L = [DOS, { x: 505, y: 1180, z: 1.4 }, { x: 790, y: 945, z: 1.45 }]; plano(L[(s / 6) % 3], 3); if (frentePers) pon(frentePers, elige(['r', 'k', 'r']), 2.2); } dentroDe(s === m.seg ? m.voz.dur + 1.2 : 1, () => pinta(s - 1)); }; pinta(m.seg);      // el tiempo corre desde que acaba la pregunta
  },
  prisa(m) { di(m.voz, 'portero'); gestoP(elige(['r', 'p', 't']), m.voz.dur); plano({ ...GARITA, e: .03 }, 5); },      // el portero le mete prisa al jefe; la cuenta atrás sigue en pantalla
  veredicto(m) {
    const a = gente.get(m.id) || frentePers, D = m.voz.dur, quien = m.jefe ? 'jefe' : 'portero'; bocadillo('v' + (m.jefe ? ' j' : ''), m.voz.texto, m.jefe && `@${m.jefe} decide:`); di(m.voz, quien);
    if (m.jefe) { if (jefe) jefe.gestoFin = 0; } else gestoP(elige(['p', 'r', 'l', 't', 'p', 'r']), Math.min(1.3, D * .5));
    plano(elige([{ ...GARITA, e: .025 }, { ...GARITA, e: .025 }, { x: 740, y: 975, z: 1.32, e: .03 }, DOS]), 5); if (a) { a.gestoFin = 0; if (Math.random() < .5) dentroDe(D * .25, () => pon(a, 'r', D * .5)); }
    if (D > 3.2 && a) dentroDe(D * .5, () => plano({ x: 520, y: 1185, z: 1.42, e: .03 }, 6));
    if (m.v === 'M') { dentroDe(.1, () => { escan = T + 1.1; FX.escaner(); plano({ x: 520, y: 1180, z: 1.4 }, 6); reacciona('d', 1.6, .8); }); }
    dentroDe(Math.max(.3, D - .25), () => {
      const s = $('sello'), si = m.v === 'E' || m.v === 'T'; s.style.setProperty('--k', COLS[m.v]); s.textContent = { E: '¡ENTRA!', T: '¡A CURRAR!', F: '¡FUERA!', M: '¡MORDIDO!' }[m.v]; if (m.oficio) { const o = document.createElement('small'); o.textContent = m.oficio.toUpperCase(); s.append(o); } v('sello', true); suma(m.suma); tiembla = T + .22;
      gestoP(m.jefe ? 'l' : si ? 's' : 'x', 1.2); if (jefe && m.jefe) pon(jefe, si ? 'S' : 'X', 1.4); dentroDe(1.35, () => { v('sello', false); v('carta', false); boca.className = ''; });
      if (ayuda) pon(ayuda, m.v === 'M' ? 'd' : si ? 'v' : 'k', 1.3);
      reacciona(m.v === 'E' ? 'v' : m.v === 'F' ? elige(['d', 'k', 'v']) : m.v === 'M' ? 'd' : 'g', 1.2, .6);
      if (si) guino = T + 1.5; else rojoFin = T + 1.7;
      if (!a) return; si ? entra(a, m.v === 'T') : echa(a, m.v === 'M');
    });
  },
  recarga() { location.reload(); },      // botón «Recargar» del panel
  corta() {                              // «Cortar ya»: silencio, carteles fuera y la persona se marcha
    calla(); nuevoFx(); tiempos = []; v('sello', false); v('carta', false); v('aviso', false); boca.className = ''; $('noche').className = $('rayos').className = $('velo').className = ''; esc.classList.remove('n', 'gal', 'fin'); horda = asalto = estampida = null; llegan = 0; rojoFin = guino = escan = brazoFin = tiembla = puertaO = 0; plano(GEN, 3); if (jefe && jefe.modo === 'garita') jefe.gestoFin = 0; suelta();
    const a = frentePers; frentePers = null; if (!a || !gente.has(a.id) || (a.modo === 'vuela' || a.trasPuerta) && a.an) return;
    const de = { ...a.pos }; anima(a, .5, k => { a.anda = 1; a.trasPuerta = false; a.pos = { x: de.x - 330 * k, y: de.y + 150 * k, e: de.e * (1 + .1 * k) }; a.alfa = 1 - k; }, () => borra(a));
  },
  llamada(m) { bocadillo('v', m.voz.texto); di(m.voz, 'portero'); gestoP(elige(['w', 'p', 'r']), 1.4); plano({ ...GARITA, e: .02 }, 3); dentroDe(m.voz.dur * .6, () => plano(COLA, 2.2)); dentroDe(m.voz.dur + .4, () => boca.className = ''); },
  saluda(m) { bocadillo('v', m.voz.texto); di(m.voz, 'portero'); gestoP('w', m.voz.dur + .1); reacciona('g', 1, .3); plano({ ...GARITA, e: .03 }, 6); dentroDe(m.voz.dur + .15, () => boca.className = ''); },
  aviso: muestraAviso, rotulos(m) { rotulos(m.L); }, mini(m) {
    if (m.voz) { minis.unshift(m); saleMini(); di(m.voz, 'portero'); gestoP('p', 1); if (m.tipo === 'avanza') plano({ ...COLA, e: .02 }, 4); return; }
    if (minis.some(q => q.user === m.user && q.sub === m.sub)) return;
    minis.push(m); if (minis.length > 25) minis.shift(); if (!hayMini) saleMini(); },
  noche(m) {
    esc.classList.add('n'); FX.sirena(); const n = $('noche'); n.className = 'v'; n.children[0].textContent = '¡HORDA!'; n.children[1].textContent = 'Defensa contra zombis'; plano({ x: 420, y: 1090, z: 1.2 }, 3); dentroDe(.6, () => { bocadillo('v', m.voz.texto); di(m.voz, 'portero'); gestoP('p', 1.2); }); reacciona('d', 3, .9);
    horda = ejercitoZ(11, .22, 1400); horda.bien = m.bien; horda.fin = T + 3.9; for (let i = 0; i < 5; i++) dentroDe(.7 + i * .6, FX.grunyido); dentroDe(1.9, () => plano({ x: 560, y: 1120, z: 1.1, e: .03 }, 2));
    const D = Math.max(5.2, m.voz.dur + 2.2);
    dentroDe(3.9, () => { tiembla = T + .5; FX.plof(); if (m.bien) chispas(560, 1450, 40, ['#ffd23f', '#ff8a2a', '#fff'], 900); else { puertaO = 1; dentroDe(1, () => puertaO = 0); } });
    dentroDe(D, () => { n.className = 'v' + (m.bien ? ' ok' : ''); n.children[0].textContent = m.caido ? '¡HA CAÍDO!' : m.bien ? '¡RESISTE!' : '¡HAN ENTRADO!'; n.children[1].textContent = m.caido ? 'Empezamos de cero' : (m.perdidos ? `Hemos perdido a ${m.perdidos} · ` : '') + `Llega el día ${m.dia}`; bocadillo('v', m.voz2.texto); di(m.voz2, 'portero'); gestoP(m.bien ? 'l' : 'r', 1.6); reacciona(m.bien ? 'v' : 'r', 2.4, .9); (m.bien ? FX.bien : FX.mal)(); esc.classList.remove('n'); esc.classList.add('fin'); plano({ x: 640, y: 1080, z: 1.16, e: .02 }, 3); });
    dentroDe(D + m.voz2.dur + .9, () => { n.className = ''; esc.classList.remove('fin'); boca.className = ''; horda = null; plano(GEN); });
  },
  rescate(m) {      // Galaxia: rodeados por la horda, llega el ejército, victoria y partida nueva
    congela = true; esc.classList.add('n', 'gal'); FX.sirena(); const n = $('noche'), L = m.lucha, t0 = T; n.className = 'v'; n.children[0].textContent = '¡RODEADOS!'; n.children[1].textContent = `Día ${m.dia} · ${m.salvados} supervivientes`; plano({ x: 330, y: 1100, z: 1.25 }, 3); reacciona('d', 3, 1); if (jefe) pon(jefe, 'X', 2);
    horda = ejercitoZ(22, .07, 1340); horda.fin = 1e9; horda.tope = 380; for (let i = 0; i < 4; i++) dentroDe(.3 + i * .5, FX.grunyido); asalto = { t0: T + 1.9, dis: [], fin: 0 };
    dentroDe(1.7, () => { n.children[0].textContent = '¡EL EJÉRCITO!'; n.children[1].textContent = `Lo ha llamado @${m.quien}`; n.className = 'v ok'; esc.classList.remove('n'); esc.classList.add('fin'); FX.helice(L - 1); bocadillo('v', m.voz.texto); di(m.voz, 'portero'); gestoP('p', 1.6); plano({ x: 690, y: 1100, z: 1.12 }, 3); dentroDe(m.voz.dur + .1, () => boca.className = ''); reacciona('v', 2, .8); });
    dentroDe(3.4, () => plano({ x: 560, y: 1130, z: 1.06, e: .02 }, 3)); const N = 5, paso = (L - 3.9) / N;
    for (let i = 0; i < N; i++) dentroDe(3.7 + i * paso, () => { if (!asalto) return; asalto.dis.push(T); FX.canon(); tiembla = T + .35; const v = horda.filter(z => !z.adios && T > z.t0).slice(i === N - 1 ? 0 : -5), x = v.length ? v[0].px : 300; v.forEach(z => { z.adios = T + R(0, .15); z.gx = R(260, 700); }); chispas(x + 60, 1400, 34, ['#ffd23f', '#ff8a2a', '#ff5a2a', '#fff', '#5a4a55'], 900); });
    dentroDe(L, () => {
      horda = null; asalto.fin = T; esc.classList.remove('n', 'gal'); esc.classList.add('fin'); n.className = 'v ok'; n.children[0].textContent = '¡VICTORIA!'; n.children[1].textContent = `@${m.quien} salva a ${m.salvados} supervivientes`; bocadillo('v', m.voz2.texto); di(m.voz2, 'portero'); gestoP('l', m.fiesta); reacciona('v', m.fiesta, 1); if (jefe) pon(jefe, 'S', m.fiesta); FX.vip(); plano({ x: 560, y: 1080, z: 1.05, e: .03 }, 3); puertaO = 1;
      for (let i = 0; i < 9; i++) dentroDe(i * .45, () => { chispas(R(120, 960), R(720, 1000), 26, ['#ffd23f', '#8df0c4', '#ff6fae', '#7cc8ff', '#fff'], 700); if (i % 2) FX.cohete(); });
    });
    dentroDe(L + m.fiesta - .45, () => $('velo').className = 'v');
    dentroDe(L + m.fiesta, () => { asalto = null; puertaO = 0; suelta(); n.className = 'v ok'; n.children[0].textContent = 'DÍA 1'; n.children[1].textContent = `Refugios salvados: ${m.victorias}`; bocadillo('v', m.voz3.texto); di(m.voz3, 'portero'); gestoP('r', 1.4); cam = { x: 540, y: 960, z: 1.5 }; plano(GEN, 1.4); });
    dentroDe(L + m.fiesta + .25, () => $('velo').className = ''); dentroDe(L + m.fiesta + m.voz3.dur + .5, () => { n.className = ''; esc.classList.remove('fin'); boca.className = ''; });
  },
  arrasa(m) {      // Corgi: la horda gigante baja por el camino, cruza la cola de atrás adelante y no deja a nadie
    congela = true; esc.classList.add('n'); FX.sirena(); const n = $('noche'), L = m.paso, t0 = T + 1.3; n.className = 'v larga'; n.children[0].textContent = '¡HORDA GIGANTE!'; n.children[1].textContent = `La ha soltado @${m.quien}`; plano({ x: 250, y: 1010, z: 1.42, e: .05 }, 4); reacciona('d', 3, 1); if (jefe) pon(jefe, 'X', L - 1);
    estampida = hazEstampida(t0, L); for (let t = .2; t < L - 1; t += .55) dentroDe(t, FX.grunyido); for (let t = 1.3; t < L - .6; t += .3) dentroDe(t, () => { tiembla = T + .1; soplo(120, .22, .8); });
    dentroDe(.4, () => { bocadillo('v', m.voz.texto); di(m.voz, 'portero'); gestoP('p', m.voz.dur); }); dentroDe(m.voz.dur + .6, () => boca.className = ''); dentroDe(1.9, () => plano({ x: 400, y: 1120, z: 1.16, e: -.012 }, 2.4));
    for (const a of gente.values()) if (a.modo === 'cola') dentroDe(t0 - T + BAJA * ((a.ob.y - 815) / 1085) ** (1 / 1.8), () => {      // la primera fila le alcanza: sale volando
      if (a.modo !== 'cola' || !gente.has(a.id)) return; const de = { ...a.pos }, vx = R(-120, 900), alto = R(520, 900), gi = R(9, 17) * (Math.random() < .3 ? -1 : 1); a.modo = 'vuela'; a.et.style.display = 'none'; pon(a, 'd', 9); FX.muelle(); chispas(de.x, de.y - 170, 9, ['#fff', '#ffd23f', '#ff8a2a'], 460);
      anima(a, R(1.25, 1.6), k => { a.vuela = 1; a.pos = { x: de.x + vx * k, y: de.y + 900 * k * k - Math.sin(k * Math.PI) * alto, e: de.e * (1 + .55 * k) }; a.giro = -k * gi; }, () => borra(a)); });
    for (const t of [L - 2.1, L - 1.55, L - 1.05, L - .6]) dentroDe(t, () => { tiembla = T + .26; FX.plof(); FX.canon(); });      // las pisadas del coloso
    dentroDe(L - 2.5, () => n.className = 'larga');      // el título se aparta para que se vea al coloso
    dentroDe(L, () => { estampida = null; ponLista({ lista: [], total: 0 }); esc.classList.remove('n'); esc.classList.add('fin'); n.className = 'v ok larga'; n.children[0].textContent = '¡COLA ARRASADA!'; n.children[1].textContent = (m.n > 1 ? `${m.n} fuera · ` : '') + 'Comenta y vuelves a la cola'; humo(200, 1250, 14, 150); FX.mal(); plano({ x: 420, y: 1090, z: 1.14, e: .02 }, 3); bocadillo('v', m.voz2.texto); di(m.voz2, 'portero'); gestoP('r', 1.8); });
    dentroDe(L + .85, () => { llegan = T + 1; suelta(); }); dentroDe(L + .9 + Math.max(2.4, m.voz2.dur), () => { n.className = ''; esc.classList.remove('fin'); boca.className = ''; plano(GEN); });
  } };
// la estampida: decenas de zombis a partir de 24 dibujos hechos una sola vez, para que no le cueste al PC
const BAJA = 2.3;      // segundos que tarda cada zombi en bajar por el camino
function hazEstampida(t0, L) {
  const E = .8, img = Array.from({ length: 24 }, (_, i) => lienzo(620 * E, 700 * E, c => { const f = i % 8 / 8 * Math.PI * 2, s = Math.sin(f); c.setTransform(E, 0, 0, E, 310 * E, 670 * E); muneco(c, 'z' + Math.floor(i / 8), { ...QUIETO, bF: -1.5 + s * .3, bB: -1.7 - s * .3, pF: s * .75, pB: -s * .75, t: .12, h: Math.cos(f) * .14, y: -Math.abs(s) * 16, cara: i % 3 ? 'h' : 'n' }, {}); }));
  const N = ligero ? 34 : 64, fin = L - BAJA - .9 - (t0 - T), z = Array.from({ length: N }, (_, i) => { const l = Math.random(); return { i: i % 3, t0: t0 + (i < 9 ? R(0, .1) : R(.08, 1) * fin), xs: -30 + l * 290, xe: -260 + l * 1150 + R(-60, 60), f: R(0, 8), v: R(.94, 1.1), g: R(.92, 1.12) }; });
  z.push({ i: 1, t0: T + L - 2.75, xs: 120, xe: 470, f: 0, v: .8, g: 2.3, lento: 1 }); return { z, img };
}
function mueveEstampida() {      // dónde está cada zombi ahora, de lejos a cerca
  const L = []; for (const z of estampida.z) { const k = (T - z.t0) * z.v / BAJA; if (k < 0 || k > 1) continue; const q = k ** 1.8; L.push({ z, k, x: z.xs + (z.xe - z.xs) * q, y: 815 + 1185 * q, e: 81 + 257 * q }); } return L.sort((a, b) => a.y - b.y);
}
function dibujaZombi({ z, k, x, y, e }) {
  const s = e * K * z.g / 560, im = estampida.img[z.i * 8 + Math.floor(T * (z.lento ? 7 : 15) + z.f) % 8]; g.globalAlpha = Math.min(1, k * 9) * .8; g.drawImage(som, x - 157 * s, y - TOP - 28 * s, 314 * s, 56 * s); g.globalAlpha = Math.min(1, k * 9); g.drawImage(im, x - 310 * s, y - TOP - 670 * s, 620 * s, 700 * s); g.globalAlpha = 1;
  if (!ligero && Math.random() < .05) humo(x, y, 1, 46 * s);
}
function suelta() { congela = false; if (pendiente) { const m = pendiente; pendiente = null; MSG.estado(m); } }
const ejercitoZ = (n, cada, y0) => Array.from({ length: n }, (_, i) => ({ i: i % 3, t0: T + .5 + i * cada + R(0, .2), y: R(y0, 1640), v: R(.85, 1.2), z: R(0, 9), px: 0 })).sort((a, b) => a.y - b.y);
function entra(a, curra) {
  puertaO = 1; FX.puerta(); humo(390, 1226, 4, 60); humo(670, 1226, 4, 60); (curra ? FX.curra : FX.bien)(); if (!curra) chispas(540, 1000, 22, ['#ffd23f', '#8df0c4', '#fff']); pon(a, curra ? 'k' : 'v', .4); plano({ x: 545, y: 1130, z: 1.34, e: .06 }, 5);
  dentroDe(.32, () => { const de = { ...a.pos }; anima(a, 1.1, k => { a.anda = 1; a.espalda = 1; a.pos = k < .45 ? mez(de, M.umbral, k / .45) : mez(M.umbral, M.dentro, (k - .45) / .55); a.trasPuerta = k > .4; a.alfa = k > .85 ? (1 - k) / .15 : 1; }, () => { borra(a); puertaO = 0; FX.cierra(); if (T - camT > .5) plano(GEN, 2); }); });
}
function echa(a, mordido) {
  FX.mal(); if (mordido) { a.zombi = a.sprite % 3; chispas(a.pos.x, a.pos.y - 200, 18, ['#8fdc3c', '#c6ff6b']); }
  const de = { ...a.pos }, z = M.zombis[Math.floor(R(0, 3))]; a.modo = 'vuela'; pon(a, 'd', 9);
  dentroDe(.18, () => { FX.muelle(); plano({ s: () => ({ x: a.pos.x + 60, y: a.pos.y + 60 }), z: 1.28 }, 5); anima(a, 1.05, k => { a.pos = mez(de, z, k); a.pos.y -= Math.sin(k * Math.PI) * 300; a.giro = -k * 15; a.vuela = 1; }, () => {
    FX.plof(); humo(z.x + 40, z.y - 10, 6, 70); tiembla = T + .12; chispas(z.x + 40, z.y - 40, 12, ['#a98b7a', '#7a6a80'], 260); zombis.push({ i: a.sprite % 3, x: z.x, y: z.y, e: z.e, f: R(0, 9), n: a.user && !/^Superviv/.test(a.user) ? '@' + a.user : '', t: T }); if (zombis.length > 5) zombis.shift(); borra(a); }); });
}
const MALOS = ['horda', 'comida', 'zombis'];
const ICO = { likes: '❤️', horda: '🧟', comida: '🥫', record: '🏆', varios: '🎁' };
// la cola con nombre y puesto, de cuatro en cuatro: así cada uno encuentra el suyo aunque vaya el décimo
let laLista = { lista: [], total: 0 }, pagina = 0, paso_ = 0;
function ponLista(m) { laLista = m; if (pagina * 4 >= m.lista.length) pagina = 0; pintaLista(); }
function pintaLista() {
  const { lista, total } = laLista; $('tot').textContent = total ? 'COLA · ' + total : 'COLA VACÍA'; const o = $('lista').lastElementChild, firma = JSON.stringify([pagina, lista.slice(pagina * 4, pagina * 4 + 4), total > 0]); if (o.dataset.f === firma) return; o.dataset.f = firma;
  o.replaceChildren(...(lista.length ? lista.slice(pagina * 4, pagina * 4 + 4) : [null]).map((q, i) => {
    const li = document.createElement('li'); if (!q) { li.className = 'nadie'; li.textContent = 'Escribe y vas el primero'; return li; }
    const n = document.createElement('b'), t = document.createElement('span'); n.textContent = pagina * 4 + i + 1; t.textContent = q.user; li.append(n, t); if (q.vip) li.className = 'vip'; if (q.sube) { const s = document.createElement('i'); s.textContent = '▲' + q.sube; li.append(s); } return li; }));
}
setInterval(() => { const p = Math.ceil(laLista.lista.length / 4); paso_++; pagina = p < 2 || paso_ % 2 ? 0 : 1 + (paso_ / 2) % (p - 1); pintaLista(); }, 4000);      // la primera página sale una de cada dos veces
function ponFaltan(n) { const e = $('faltan'); e.lastElementChild.textContent = n; e.className = 'pill' + (n < 3 ? ' ya' : ''); }
function suma(s) {      // lo que gana el refugio con quien entra: el número salta en su casilla
  for (const k in s || {}) { if (s[k] <= 0) continue; const p = $('p' + k), e = document.createElement('em'); p.querySelectorAll('em').forEach(x => x.remove()); e.textContent = '+' + s[k]; p.append(e); setTimeout(() => e.remove(), 2400); }
}
// el título alterna con «entras seguro», y los precios se iluminan de uno en uno
let vuelta = 0; setInterval(() => { vuelta++; const r = [...$('regalos').children]; r.forEach((e, i) => e.classList.toggle('brilla', i === vuelta % r.length)); const alt = vuelta % 6 > 3, [a, b] = $('titulo').children; a.classList.toggle('v', !alt); b.classList.toggle('v', alt); }, 3000);
function cuenta(n) {      // puestos adelantados: suben de 0 al total junto al mensaje. Sin regalos no sale
  const e = $('sube'), b = e.firstElementChild, t0 = T + .3, d = Math.min(1.1, .25 + n * .05), yo = ++nCuenta; $('carta').classList.toggle('s', n > 0); if (!n) return;
  e.lastElementChild.textContent = n === 1 ? 'puesto' : 'puestos'; b.textContent = '+0'; e.classList.remove('v'); let antes = 0;
  const paso = () => { if (yo !== nCuenta) return; const k = tope((T - t0) / d), x = Math.round(n * (1 - (1 - k) ** 2)); if (x !== antes) { antes = x; b.textContent = '+' + x; } if (k < 1) dentroDe(.04, paso); else e.classList.add('v'); }; paso();
}
let nCuenta = 0;
function muestraAviso(m) {      // el servidor lo manda cuando nadie está hablando
  const e = $('aviso'), f = $('afoto'), n = ++nAviso; e.className = 'v ' + m.tipo; $('atit').textContent = m.titulo; $('ausr').textContent = m.user ? '@' + m.user : ''; $('asub').textContent = m.sub || '';
  f.className = ''; if (ICO[m.tipo]) { f.style.background = '#fff6e0'; f.textContent = ICO[m.tipo]; } else { const a = [...gente.values(), jefe, ayuda].find(a => a && a.user === m.user); foto(f, m.foto, a ? a.sprite : [...m.user || 'a'].reduce((x, c) => x + c.charCodeAt(0), 0) % 12); }
  const vip = m.tipo.startsWith('vip'), r = $('rayos'); gestoP(vip ? 'p' : 'w', 1.6); if (!jefe || jefe.modo === 'garita') plano(m.tipo === 'jefe' || m.tipo === 'fin_jefe' ? { ...GARITA, z: 1.3 } : MALOS.includes(m.tipo) ? { x: 330, y: 1080, z: 1.2, e: .03 } : { x: 560, y: 1080, z: 1.1, e: .035 }, 3.4); if (!MALOS.includes(m.tipo)) reacciona('v', 1.8, .7); r.className = vip ? 'v' : ''; if (vip) { e.className = 'v vip'; $('ausr').textContent = `@${m.user} es el\u00a0VIP`; }
  vip ? FX.vip() : MALOS.includes(m.tipo) ? (FX.grunyido(), FX.mal()) : m.tipo === 'record' ? FX.bien() : FX.moneda();
  if (vip) for (let i = 0; i < 5; i++) dentroDe(.25 + i * .5, () => chispas(140 + (i * 370) % 800, 620, 26, ['#ffd23f', '#fff2a8', '#ffb02e', '#fff'], 800));
  else if (!MALOS.includes(m.tipo)) chispas(540, 640, 34, ['#ffd23f', '#ffb02e', '#fff', '#8df0c4'], 700);
  dentroDe(.35, () => di(m.voz, 'portero')); dentroDe(Math.max(vip || m.tipo === 'jefe' ? 3.3 : 2, m.voz.dur + .25), () => { if (n === nAviso) { e.classList.remove('v'); r.className = ''; } });
}

// avisos pequeños (seguidores, compartidos y avances): de uno en uno, abajo a la izquierda. Si el portero lo dice, pasa delante
const minis = []; let hayMini = false, relojMini = [];
function saleMini() {
  relojMini.forEach(clearTimeout); const m = minis.shift(); hayMini = !!m; if (!m) return;
  const e = $('mini'), t = m.voz ? Math.max(2300, m.voz.dur * 1000 + 200) : minis.length > 3 ? 900 : 2600; e.className = 'v ' + m.tipo; $('musr').textContent = '@' + m.user; $('msub').textContent = m.sub; foto($('mfoto'), m.foto, [...m.user].reduce((x, c) => x + c.charCodeAt(0), 0) % 12);
  relojMini = [setTimeout(() => e.classList.remove('v'), t), setTimeout(saleMini, t + 350)];
}
function rotulos(L) {      // precios: dibujo del regalo de TikTok, monedas, nombre y qué da
  $('regalos').replaceChildren(...L.map(r => {
    const d = document.createElement('div'), b = document.createElement('b'), n = document.createElement('span'), i = r.iconos.length ? new Image() : null, u = [...r.iconos]; d.className = r.monedas > 999 ? 'rg mil' : 'rg'; n.textContent = r.monedas; b.append(n);
    if (i) { i.referrerPolicy = 'no-referrer'; i.onerror = () => { const x = u.shift(); x ? i.src = x : i.remove(); }; i.src = u.shift(); b.prepend(i); }
    const g = document.createElement('small'); g.textContent = r.regalo; if (i) i.addEventListener('error', () => { if (!i.isConnected) d.classList.add('sin'); }); else d.classList.add('sin'); d.append(b, g, r.texto); return d;
  }));
}

// ---------- dibujo ----------
const lienzo = (w, h, f) => { const c = new OffscreenCanvas(w, h); f(c.getContext('2d'), w, h); return c; }, tope = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const mancha = (cols, r = 64) => lienzo(r * 2, r * 2, x => { const h = x.createRadialGradient(r, r, 0, r, r, r); cols.forEach(([p, c]) => h.addColorStop(p, c)); x.fillStyle = h; x.fillRect(0, 0, r * 2, r * 2); });
const som = mancha([[0, 'rgba(4,4,14,.78)'], [.45, 'rgba(4,4,14,.5)'], [1, 'rgba(4,4,14,0)']]), lla = mancha([[0, '#fff3b0'], [.35, '#ffb02ecc'], [1, '#ff4d1a00']], 32), polvo = mancha([[0, 'rgba(196,176,160,.5)'], [1, 'rgba(150,130,130,0)']], 48);
const cono = lienzo(620, 800, x => { x.filter = 'blur(16px)'; const h = x.createLinearGradient(0, 30, 0, 760); h.addColorStop(0, 'rgba(255,205,140,.85)'); h.addColorStop(.3, 'rgba(255,196,124,.34)'); h.addColorStop(1, 'rgba(255,190,110,0)'); x.fillStyle = h; x.beginPath(); x.moveTo(90, 24); x.lineTo(130, 24); x.lineTo(570, 770); x.lineTo(60, 770); x.fill(); });
const haz = lienzo(700, 200, x => { x.filter = 'blur(10px)'; const h = x.createLinearGradient(0, 0, 700, 0); h.addColorStop(0, 'rgba(255,60,40,.8)'); h.addColorStop(1, 'rgba(255,40,30,0)'); x.fillStyle = h; x.beginPath(); x.moveTo(0, 92); x.lineTo(680, 15); x.lineTo(680, 185); x.lineTo(0, 108); x.fill(); });
function rec(n, x, y, alto, o = {}) {      // máquinas del ejército: un solo dibujo con los pies en (x,y)
  const f = F[n]; if (!f) { fallos = 'falta el dibujo ' + n; return; } const s = alto / 560; g.save(); g.translate(x, y - TOP); if (o.giro) g.rotate(o.giro); g.scale(o.esp ? -s : s, s); g.drawImage(atlas, f[0], f[1], f[2], f[3], f[4], f[5], f[2], f[3]); g.restore();
}

// ---------- luces: cada una es una capa que se suma al decorado; aquí se decide cuánto brilla ----------
const luz = { verde: 1, rojo: 0, dentro: 0, fuego: 1 }, focos = {}; let rojoFin = 0, guino = 0, apagon = 9;
for (const n in A.luz) if (n.startsWith('medio_')) { const [x, y, w, h] = A.luz[n], d = document.createElement('div'); d.className = 'foco'; d.style.cssText = `left:${x}px;top:${y}px;width:${w}px;height:${h}px;background-image:url(arte/${n}.webp)`; $('luces').append(d); focos[n.slice(6)] = d; }
function mueveLuces(dt) {
  const alerta = esc.classList.contains('n') && !esc.classList.contains('gal') || horda && !asalto, rojo = T < rojoFin || alerta, k = 1 - Math.exp(-dt * 14); if (T > apagon) apagon = T + R(9, 26);
  const meta = { rojo: rojo ? alerta ? .55 + .45 * Math.sin(T * 6.5) : .72 + .28 * Math.sin(T * 17) : 0, verde: rojo ? 0 : T < guino ? Math.sin(T * 26) > 0 ? 1 : .15 : .82 + .06 * Math.sin(T * 2.1), dentro: puertaK, fuego: .72 + .16 * Math.sin(T * 9.1) * Math.sin(T * 5.3) + .12 * Math.sin(T * 23) };
  for (const n in luz) { luz[n] += (meta[n] - luz[n]) * k; if (focos[n]) focos[n].style.opacity = luz[n].toFixed(3); }
  $('parpadeo').style.opacity = apagon - T < .34 && Math.sin(T * 71) > -.2 ? .62 : 0;      // el neón falla un instante de vez en cuando
}

// ---------- marionetas: cada pieza gira sobre su articulación ----------
const QUIETO = { bF: .1, bB: -.1, pF: 0, pB: 0, t: 0, h: 0, hx: 0, hy: 0, y: 0, s: 1, cara: 'n' };
const pieza = (c, n, x = 0, y = 0) => { const f = F[n]; if (f) c.drawImage(atlas, f[0], f[1], f[2], f[3], f[4] - x, f[5] - y, f[2], f[3]); };
const gira = (c, n, p, a) => { c.save(); c.translate(p[0], p[1]); c.rotate(a); pieza(c, n, p[0], p[1]); c.restore(); };
function muneco(c, q, P, o = {}) {      // con el origen en los pies y a tamaño de dibujo
  const e = o.espalda ? q + 'x' : q, v = PIV[e], ca = o.boina ? q + 'J' : e, ci = v.lF ? v.lF[1] : 0;
  if (v.lF && !o.medio) { gira(c, e + '_piernaB', v.lB, P.pB); gira(c, e + '_piernaF', v.lF, P.pF); }
  c.save(); c.translate(0, ci + P.y); c.rotate(P.t); c.scale(2 - P.s, P.s); c.translate(0, -ci); const mF = o.mano ? '_brazoF' + o.mano : '_brazoF';
  if (!P.delante) gira(c, e + '_brazoB', v.B, P.bB); pieza(c, e + '_torso'); if (P.delante) gira(c, e + '_brazoB', v.B, P.bB); if (F[q + '_escudo'] && !o.sinEscudo) gira(c, q + '_escudo', v.B, P.bB * .3);
  if (!P.arriba) gira(c, e + mF, v.F, P.bF);
  c.save(); c.translate(v.cu[0] + P.hx, v.cu[1] + P.hy); c.rotate(P.h); if (o.espalda) pieza(c, e + '_cab', v.cu[0], v.cu[1]); else { pieza(c, ca + '_n', v.cu[0], v.cu[1]); if (P.cara !== 'n') pieza(c, ca + '_' + P.cara, v.cu[0], v.cu[1]); } c.restore();
  if (P.arriba) gira(c, e + mF, v.F, P.bF); c.restore();
}
const S = (w, f, a) => Math.sin(T * w + f) * a;
let bocaCara = 'n', bocaT = 0;
function mueveBoca() {      // la boca sigue el volumen de la voz; si no hay audio, se inventa
  if (T < bocaT) return; bocaT = T + .07; if (T >= habla.fin) { bocaCara = 'n'; return; } let v = 0;
  if (sonando) { oido.getByteTimeDomainData(onda); for (const x of onda) v += Math.abs(x - 128); v /= onda.length; } else v = labios() ? R(2, 14) : 0;
  bocaCara = v < 1.6 ? 'n' : v < 6 ? 'h' : elige(['H', 'H', 'o', 'h']);
}
const labios = () => Math.sin(T * 23) + Math.sin(T * 37) > -.3;
// cada postura da hacia dónde va cada articulación; el muñeco llega a ella con suavidad
const POSTURA = {
  n: f => ({ bF: .15 + S(1.7, f, .10), bB: -.15 - S(1.7, f + .5, .10), h: S(.83, f, .075) + S(2.1, f, .02), t: S(1.05, f, .028), hx: S(.45, f, 4), hy: S(2.6, f, 2), s: 1 + S(2.6, f, .016) }),
  // escuchando al portero: asiente, se balancea y se retuerce las manos
  o: f => ({ bF: -.62 + S(2.3, f, .22), bB: .30 + S(2.9, f, .16), delante: Math.sin(T * .7 + f) > 0, h: .05 + S(3.4, f, .06) + S(.9, f, .06), t: S(1.5, f, .04), hx: S(.7, f, 5), hy: Math.abs(S(3.4, f, 5)), y: S(3, f, 1.5), s: 1 + S(3, f, .014) }),
  g: f => ({ bF: .3 + S(3.1, f, .12), bB: -1.35 + S(6.4, f, .38), h: S(4.2, f, .07), t: .03, hy: S(8.4, f, 2) }),
  k: f => ({ bF: 1.15 + S(5, f, .14), bB: -1.15 - S(5, f, .14), h: .11 + S(3, f, .04), hy: 5, cara: 'o' }),
  r: f => ({ bF: -1.32 + S(10, f, .09), bB: .92 - S(10, f, .09), delante: 1, h: -.08 + S(5, f, .04), t: .05, y: S(10, f, 2), cara: 't' }),
  v: f => ({ bF: 2.55 + S(13, f, .28), bB: -2.55 - S(13, f + 1, .28), pF: S(9, f, .16), pB: -S(9, f, .16), h: S(6.5, f, .09), cara: 'f' }),
  d: f => ({ bF: 2.15 + S(24, f, .34), bB: -2.15 + S(22, f, .34), h: S(27, f, .05), t: S(31, f, .02), hy: S(29, f, 2), s: .97, cara: 's' }),
  T: f => ({ bF: -1.93 + S(2.4, f, .05), bB: -.35, arriba: 1, h: .07 + S(1.6, f, .05), t: .02, cara: 'm' }),
  S: f => ({ bF: 2.2 + S(9, f, .16), bB: -.3, h: S(8, f, .06), cara: 'f' }),
  X: f => ({ bF: 1.5 + S(15, f, .4), bB: -.5, h: S(15, f, .1), t: -.03, cara: 'E' }),
  z: f => ({ bF: -1.42 + S(2.3, f, .16), bB: -1.62 + S(2.7, f, .16), h: S(1.5, f, .16), t: S(1.2, f, .06), cara: Math.sin(T * 1.9 + f) > .2 ? 'h' : 'n' }),
};
const andando = (f, v = 10, k = 1) => { const s = Math.sin(T * v + f); return { pF: .52 * s * k, pB: -.52 * s * k, bF: .1 - .6 * s * k, bB: -.1 + .6 * s * k, t: .05, h: Math.sin(T * v * 2 + f) * .025, y: -Math.abs(Math.cos(T * v + f)) * 9 * k, hy: Math.sin(T * v * 2 + f) * 1.5 }; };
let dtA = .033;
function hacia(a, M_, v = 15) { const P = a.P ||= { ...QUIETO }, k = 1 - Math.exp(-dtA * v); for (const n of ['bF', 'bB', 'pF', 'pB', 't', 'h', 'hx', 'hy', 'y', 's']) P[n] += ((M_[n] ?? (n === 's' ? 1 : 0)) - P[n]) * k; P.cara = M_.cara || 'n'; P.delante = M_.delante; P.arriba = M_.arriba; return P; }
function pose(a) {      // qué hace cada persona en este instante
  if (T < a.gestoFin) return a.gesto;
  if (a.modo === 'marca' && habla.quien === 'gente' && T < habla.fin) { const q = a.guion ? a.guion[Math.max(0, Math.floor((T - a.desde) / .9)) % 12] : 'h'; return q; }
  if (a.modo === 'marca' && !a.trasPuerta && T < habla.fin && habla.quien !== 'gente') return (T * .55 + a.fase) % 3 < 2 ? 'o' : 'n';
  if (a.modo === 'cola' && T > a.tic) { a.tic = T + R(3, 9); if (Math.random() < .7) { pon(a, elige(['g', 'k', 'r', 'T', 'k']), R(.8, 1.9)); return a.gesto; } }
  return 'n';
}
// si el PC no llega a unos 22 fotogramas por segundo, la escena se aligera sola: menos resolución, sin reflejos ni luz por persona, y quien está quieto se redibuja menos
let nCuadro = 0, dtR = 0; const libres = [];      // lienzos que han quedado libres: se reutilizan, así no crece la memoria en directos largos
function suelto(a) { if (a.lz) { libres.push(a.lz); if (libres.length > 14) libres.shift(); a.lz = null; } }
function actor(a) {      // cada persona se monta en su propio lienzo pequeño, ahí se le da la luz del sitio donde está, y luego se pinta en la escena
  const p = a.pos, alto = p.e * K, s = alto / 560, hablando = a.modo === 'marca' && habla.quien === 'gente' && T < habla.fin, c = a.vuela ? 'd' : a.anda ? 'a' : pose(a), z = a.zombi != null, q = z ? 'z' + a.zombi : 'g' + a.sprite;
  const salto = a.vuela || a.anda ? 0 : c === 'v' ? Math.abs(Math.sin(T * 9 + a.fase)) * .13 : c === 'd' ? Math.abs(Math.sin(T * 14 + a.fase)) * .03 : 0, e = s * RC, W = Math.ceil(520 * e), H = Math.ceil(640 * e), px = W / 2, py = 610 * e;
  let l = a.lz; const nuevo_ = !l || l.width < W || l.width > W * 1.7; if (nuevo_) { suelto(a); const i = libres.findIndex(c => c.width >= W && c.width <= W * 1.6 && c.height >= H); l = a.lz = i >= 0 ? libres.splice(i, 1)[0] : new OffscreenCanvas(Math.ceil(W * 1.2 / 32) * 32, Math.ceil(H * 1.2 / 32) * 32); a.lx = l.getContext('2d'); }
  const cada = nuevo_ || a.vuela ? 1 : a.modo !== 'cola' || a.anda || a.puesto < 2 ? 1 + ligero : c === 'n' ? 3 + ligero * 2 : 2 + ligero;      // los del fondo de la cola se redibujan menos veces
  if ((nCuadro + (a.puesto || 0)) % cada === 0) {
    let m = a.anda ? andando(a.fase) : (POSTURA[c] || POSTURA.n)(a.fase); if (a.vuela) { m.pF = S(26, 0, .8); m.pB = S(26, 2, .8); }
    if (hablando) { m.cara = c === 'k' || c === 'r' ? ({ n: 't', h: 'T', H: 'T', o: 'o' })[bocaCara] : c === 'v' && bocaCara !== 'n' ? 'f' : bocaCara; m.hy = (m.hy || 0) - (bocaCara === 'H' ? 5 : bocaCara === 'n' ? 0 : 2.5); } else if (!m.cara && (T + a.parp) % 3.7 < .13) m.cara = 'c';
    dtR = dtA; dtA *= cada; hacia(a, m, a.anda ? 40 : 15); dtA = dtR;
    const lc = a.lx; lc.setTransform(1, 0, 0, 1, 0, 0); lc.globalCompositeOperation = 'source-over'; lc.globalAlpha = 1; lc.clearRect(0, 0, l.width, l.height); lc.setTransform(a.izq ? -e : e, 0, 0, e, px, py); muneco(lc, q, a.P, { espalda: a.espalda && !z, boina: a.boina });
    if (!ligero) {
      lc.setTransform(1, 0, 0, 1, 0, 0); lc.globalCompositeOperation = 'source-atop'; const tinta = (col, al) => { if (al > .03) { lc.globalAlpha = al; lc.fillStyle = col; lc.fillRect(0, 0, W, H); } };
      if (!a.vuela) { tinta('#0a1130', tope((400 - p.x) / 260) * .2 + tope((190 - p.e) / 100) * .42); if (p.x < 420) { const h = lc.createLinearGradient(px - 150 * e, 0, px + 90 * e, 0); h.addColorStop(0, '#ff7a22'); h.addColorStop(1, '#ff7a2200'); tinta(h, tope(1 - Math.abs(p.x - 60) / 380) * .42 * luz.fuego); } }
      tinta('#ff2414', luz.rojo * .22); if (luz.dentro > .02 && a.modo === 'marca') { const h = lc.createLinearGradient(0, py, 0, 0); h.addColorStop(0, '#ffb04a00'); h.addColorStop(1, '#ffc060'); tinta(h, luz.dentro * .3); }
    }
  }
  const w = W / RC, h = H / RC, x0 = p.x - w / 2, y = p.y - TOP, y0 = py / RC, blit = (x, y, w, h, hh = H) => g.drawImage(l, 0, 0, W, hh, x, y, w, h);
  if (!a.vuela) {
    const k = 1 - salto * 2.2; g.globalAlpha = a.alfa * .85; g.drawImage(som, p.x - alto * .3 * k, y - alto * .055, alto * .62 * k, alto * .115 * k);
    if (p.x > 330 && !a.trasPuerta && !ligero) { g.globalAlpha = a.alfa * .5; g.save(); g.translate(p.x, y); g.rotate(.2); g.drawImage(som, -alto * .06, -alto * .05, alto * .85, alto * .1); g.restore(); }
    if (!a.trasPuerta && p.y > 1150 && !ligero) { g.save(); g.globalAlpha = a.alfa * .15; g.translate(p.x, y + salto * alto - 4); g.scale(1, -.62); blit(-w / 2, -y0, w, y0, py); g.restore(); }      // reflejo en el suelo mojado
  }
  g.globalAlpha = tope(a.alfa ?? 1); if (a.vuela) { g.save(); g.translate(p.x, y - alto * .45); g.rotate(a.giro); blit(-w / 2, alto * .45 - y0, w, h); g.restore(); } else blit(x0, y - salto * alto - y0, w, h); g.globalAlpha = 1;
}
function pinta(q, x, y, alto, P, o = {}) {      // muñeco directo (hordas y soldados), sin mesa de luz
  const s = alto / 560; g.save(); g.translate(x, y - TOP); g.globalAlpha = tope(o.alfa ?? 1) * .8; if (!o.vuela) g.drawImage(som, -alto * .28, -alto * .05, alto * .56, alto * .1); g.globalAlpha = tope(o.alfa ?? 1);
  if (o.vuela) { g.translate(0, -alto * .45); g.rotate(o.giro); g.translate(0, alto * .45); } else if (o.giro) g.rotate(o.giro); g.scale(o.esp ? -s : s, s); muneco(g, q, P, o); g.restore();
}
function cartel(txt, x, y, tam, fondo, color, giro = 0, max = 250) {      // nombre pintado dentro de la escena
  g.save(); g.translate(x, y - TOP); g.rotate(giro); g.font = `800 ${tam}px N`; let w = g.measureText(txt).width; if (w > max - 24) { g.font = `800 ${tam * (max - 24) / w}px N`; w = max - 24; }
  g.beginPath(); g.roundRect(-w / 2 - 14, -tam * .75, w + 28, tam * 1.5, 14); g.fillStyle = fondo; g.fill(); g.lineWidth = 4; g.strokeStyle = '#120d1c'; g.stroke(); g.fillStyle = color; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, 0, 2); g.restore();
}
function dibujaJefe(a) {      // el jefe y, sin boina, el ayudante
  const b = a === jefe ? 1 : 0, h = b && habla.quien === 'jefe' && T < habla.fin; a.boina = b; if (a.anda || a.fuera) { actor(a); cartel('@' + a.user, a.pos.x, a.pos.y - a.pos.e * K - 6, 32, '#c659d6', '#fff', 0, 340); return; }
  const c = h ? T % 2.4 > 1.4 ? 'S' : 'g' : T < a.gestoFin ? a.gesto : 'n', m = (POSTURA[c] || POSTURA.n)(a.fase); if (c === 'g') m.bF = -.9 + S(6.4, 0, .35); m.cara = h ? bocaCara === 'o' ? 'h' : bocaCara : c === 'T' ? 'n' : ({ n: 1, c: 1, h: 1, H: 1, e: 1, f: 1 })[m.cara] ? m.cara : c === 'X' ? 'e' : 'n'; if (!h && c === 'n' && (T + a.parp) % 3.9 < .13) m.cara = 'c';
  const P = hacia(a, m); g.save(); g.translate(a.pos.x, a.pos.y - TOP - (h ? Math.abs(Math.sin(T * 8)) * 5 : 0)); const s = a.pos.e * K / 560; g.scale(-s, s); muneco(g, 'g' + a.sprite, P, { boina: b, medio: 1 }); g.restore();
}
const POSP = {      // el portero: brazo izquierdo de la pantalla (bF) con distintas manos
  n: () => ({ bF: .42 + S(1.3, 0, .03), bB: -.42 - S(1.3, 1, .03), h: S(.7, 0, .05), hx: S(.5, 0, 5), s: 1 + S(2.1, 0, .010) }), h: () => ({ bF: .62 + S(4.6, 0, .22), bB: -.6 + S(3.9, 1, .2), h: S(3.6, 0, .06), t: S(1.9, 0, .02) }),
  p: () => ({ bF: 1.42 + S(7, 0, .1), bB: -.5, h: -.07 + S(5, 0, .04), t: -.045, mano: 'p' }), w: () => ({ bF: 2.45 + S(12, 0, .34), bB: -.4, h: -.06 + S(6, 0, .05), mano: 'm', cara: 'f' }), s: () => ({ bF: 1.62 + S(9, 0, .07), bB: -.45, h: S(9, 0, .06), hy: Math.abs(S(9, 0, 5)), mano: 't', cara: 'f' }),
  x: () => ({ bF: 1.75 + S(16, 0, .36), bB: -1.1 + S(16, 0, .2), h: S(16, 0, .12), t: -.05, mano: 'm', cara: 'E' }), t: () => ({ bF: -1.88 + S(2, 0, .04), bB: -.35, arriba: 1, h: .08 + S(1.4, 0, .05), cara: 'm' }), r: () => ({ bF: 1.28 + S(4, 0, .12), bB: -1.28 - S(4, 0, .12), h: .1 + S(2.6, 0, .05), hy: 5, mano: 'm', cara: 'o' }),
  l: () => ({ bF: .7 + S(15, 0, .1), bB: -.7 + S(15, 0, .1), h: -.13 + S(15, 0, .035), hy: Math.abs(S(15, 0, 7)), t: S(15, 0, .015), cara: 'f' }) }, por = {};
function dibujaPortero(dt) {      // con jefe en la garita, el portero se aparta a un lado
  aparta += ((jefe && jefe.modo === 'garita' ? 1 : 0) - aparta) * Math.min(1, dt * 5); junto += ((ayuda && !(jefe && jefe.modo === 'garita') ? 1 : 0) - junto) * Math.min(1, dt * 5);
  const hb = habla.quien === 'portero' && T < habla.fin; if (!hb && T > brazoFin && T > ticP) { ticP = T + R(5, 11); gestoP(elige(['t', 'r', 'l', 't']), R(1.1, 1.9)); }
  const c = T < brazoFin ? brazo : hb ? 'h' : 'n', m = (POSP[c] || POSP.n)(); if (hb && c !== 'l') { const e = c === 'x'; m.cara = bocaCara === 'n' ? e ? 'e' : 'n' : e ? 'E' : bocaCara; m.hy = (m.hy || 0) - (bocaCara === 'H' ? 8 : bocaCara === 'n' ? 0 : 4); } else if (!m.cara && T % 4.3 < .13) m.cara = 'c';
  const P = hacia(por, m, 13), ph = M.portero.e * 2.42 * .82 * (1 - .2 * aparta - .1 * junto), e = ph / 600; g.save(); g.beginPath(); g.rect(-160, 0, 1168, 1720); g.clip(); g.translate(M.porteroBase[0] + 112 * aparta - 62 * junto, M.porteroBase[1] - TOP - 12 * aparta + ph * .115); g.scale(e, e); muneco(g, 'p', P, { mano: m.mano || 'n' }); g.restore();
}
let ticP = 6;
function dibujaEjercito() {      // helicóptero, tanque y soldados, todos por la derecha
  const q = T - asalto.t0; if (q < 0) return; const fin = asalto.fin ? T - asalto.fin : -1, sal = k => k < 0 ? 0 : k > 1 ? 1 : 1 - (1 - k) ** 3, h = sal(q / 2.4), hx = lerp(1500, 400, h) + Math.sin(T * 1.1) * 40, hy = lerp(800, 1075, h) + Math.sin(T * 1.9) * 14;
  if (fin < 0) { g.save(); g.globalCompositeOperation = 'lighter'; const x = hx - 60, y = hy - TOP - 120, l = g.createLinearGradient(x, y, x - 80, y + 620); l.addColorStop(0, '#fff7c055'); l.addColorStop(1, '#fff7c000'); g.fillStyle = l; const b = Math.sin(T * 1.7) * 90; g.beginPath(); g.moveTo(x - 20, y); g.lineTo(x + 20, y); g.lineTo(x + 170 + b, y + 620); g.lineTo(x - 250 + b, y + 620); g.fill(); g.restore(); }
  const gh = -.05 + Math.sin(T * 1.3) * .03; rec('e0', hx, hy, 380, { esp: 1, giro: gh }); g.save(); g.translate(hx, hy - TOP); g.rotate(gh); g.fillStyle = 'rgba(16,18,30,.34)'; g.beginPath(); g.ellipse(-2, -246, 300 + Math.sin(T * 70) * 14, 15, 0, 0, 7); g.fill(); g.strokeStyle = 'rgba(150,170,200,.5)'; g.lineWidth = 5; const gr = Math.cos(T * 41) * 290; g.beginPath(); g.moveTo(-2 - gr, -246 - Math.sin(T * 41) * 12); g.lineTo(-2 + gr, -246 + Math.sin(T * 41) * 12); g.stroke(); g.restore();
  const u = asalto.dis.length ? T - asalto.dis[asalto.dis.length - 1] : 9, tk = sal((q - .7) / 2), tx = lerp(1560, 880, tk) + (u < .5 ? Math.sin(u / .5 * Math.PI) * 34 : 0);
  [[1500, 640, 1330, 0, .9], [1650, 520, 1395, 1, 1.15], [1800, 690, 1500, 1, 1.4], [1900, 560, 1545, 0, 1.6]].forEach(([de, a, y, s, r], i) => { const k = sal((q - r) / 1.7), corre = k < .97 && k > 0; pinta(`s${s}`, lerp(de, a, k), y - (fin >= 0 ? Math.abs(Math.sin(T * 8 + i)) * 44 : 0), 370 + (y - 1330) * .3, { ...QUIETO, ...(fin >= 0 ? POSTURA.v(i) : corre || u < .3 ? { ...andando(i, 14), t: .12 } : { ...POSTURA.n(i), bF: -1.1 }), s: 1 }, { esp: 1, sinEscudo: fin >= 0 }); if (!i) rec(`t${tk < .97 ? Math.floor(T * 14) % 2 : 0}`, tx, 1420, 560, { esp: 1, giro: u < .3 ? .03 * (1 - u / .3) : 0 }); });
  if (u < .16) { g.globalCompositeOperation = 'lighter'; const r = 280 * (1 - u / .2); g.drawImage(lla, tx - 380 - r / 2, 1420 - TOP - 262 - r / 2, r, r); g.globalCompositeOperation = 'source-over'; }
}
const frenteXY = M.frente, cercaXY = M.cerca; let cercaA = 1;
let ant = performance.now(), prox = 0, nf = 0, nl = 0, tl = ant, fallos = '', coste = 0; addEventListener('error', e => fallos = String(e.message).slice(0, 200)); window.medir = () => { const r = { nf, ms: coste / Math.max(1, nf) }; nf = coste = 0; return r; };
function cuadro(now) {
  requestAnimationFrame(cuadro); if (now < prox - 2) return; prox = Math.max(prox + 1000 / FPS, now); const t0 = performance.now(), dt = Math.min(.1, (now - ant) / 1000); T += Math.min(2, (now - ant) / 1000); ant = now;
  if (tiempos.length) { const L = tiempos.filter(x => x[0] <= T); if (L.length) { tiempos = tiempos.filter(x => x[0] > T); L.forEach(x => x[1]()); } }
  dtA = dt; nCuadro++; mueveBoca(); mueveCamara(dt); mueveLuces(dt); puertaK += (puertaO - puertaK) * Math.min(1, dt * 9); g.setTransform(RC, 0, 0, RC, 160 * RC, 0); g.clearRect(-160, 0, 1400, 1720);
  // zombis al fondo
  for (const z of zombis) { z.x += Math.sin(T * .3 + z.f) * dt * 9; z.a ||= { fase: z.f, zombi: z.i, modo: 'z', alfa: 1, parp: 0 }; pinta('z' + z.i, z.x + 40, z.y, z.e * K, hacia(z.a, { ...POSTURA.z(z.f), pF: S(3, z.f, .3), pB: -S(3, z.f, .3) }), { esp: Math.cos(T * .3 + z.f) < 0 }); if (z.n && T - z.t < 9) { g.font = '800 24px N'; g.textAlign = 'center'; g.fillStyle = '#c6ff6b'; g.strokeStyle = '#1b2a10'; g.lineWidth = 6; const x = Math.max(110, z.x + 40), y = z.y - TOP - z.e * K - 4; g.strokeText(z.n, x, y); g.fillText(z.n, x, y); } }
  g.globalCompositeOperation = 'source-atop'; g.fillStyle = 'rgba(14,22,52,.42)'; g.fillRect(-160, 0, 560, 700);      // los de lejos, en penumbra
  // fuego del bidón, pavesas, luz de la farola y motas de polvo
  g.globalCompositeOperation = 'lighter'; const [fx, fy] = M.fuegoTop, fu = (n, x, w, h, a) => { g.globalAlpha = a; g.drawImage(fuego, n % 8 * 128, Math.floor(n / 8) * 192, 128, 192, x - w / 2, fy - TOP - h + 16, w, h); };
  fu(Math.floor(T * 26) % 32, fx, 118, 200, .95); fu(Math.floor(T * 22 + 13) % 32, fx - 16, 86, 132, .8); fu(Math.floor(T * 24 + 21) % 32, fx + 18, 80, 118, .8); g.globalAlpha = .5 * luz.fuego; g.drawImage(lla, fx - 130, fy - TOP - 190, 260, 260);
  g.fillStyle = '#ffb050'; for (let i = 0; i < 16; i++) { const k = (T * (.16 + i % 5 * .03) + i * .618) % 1, r = (1 - k) * 4 + 1; g.globalAlpha = (1 - k) * .95; g.fillRect(fx + Math.sin(T * 1.3 + i * 2.4) * (12 + k * 60) + k * 46, fy - TOP - 40 - k * 430, r, r); }
  const [lx, ly] = M.farola, tl_ = $('parpadeo').style.opacity > 0 ? .5 : 1; g.globalAlpha = .26 * tl_; if (!ligero) g.drawImage(cono, lx - 110, ly - TOP - 26); g.globalAlpha = .9 * tl_; g.drawImage(lla, lx - 46, ly - TOP - 34, 92, 92);
  g.fillStyle = '#ffdca8'; for (let i = 0; i < 20 && !ligero; i++) { const k = (T * .035 + i * .381) % 1, x = lx + 20 + k * 40 + (i * 97 % 300) * k + Math.sin(T * .5 + i) * 22; g.globalAlpha = .5 * Math.sin(k * 3.14) * (.5 + .5 * Math.sin(T * 1.4 + i * 3)); g.fillRect(x, ly - TOP + 30 + k * 620, 3, 3); } g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  // movimiento
  const L = [...gente.values()]; if (ayuda) ayuda.pos = mez(ayuda.pos, jefe && jefe.modo === 'garita' ? DETRAS : LADO, Math.min(1, dt * 5));
  for (const a of [...L, jefe, ...idos]) { if (!a) continue;
    if (a.an) { const n = a.an, k = Math.min(1, (T - n.t0) / n.dur); n.f(k); if (k >= 1) { if (a.an === n) a.an = null; a.anda = 0; n.fin && n.fin(); } }
    else if (a.modo === 'cola') { const d = Math.hypot(a.ob.x - a.pos.x, a.ob.y - a.pos.y); a.anda = d > 7; if (d > 1) a.pos = mez(a.pos, a.ob, Math.min(1, dt * 4)); a.alfa = Math.min(1, a.alfa + dt * 4); } else a.alfa = Math.max(a.alfa, a.modo === 'marca' ? 1 : 0); }
  // puerta e interior
  const [px, py, pX, pY] = M.puerta; g.save(); g.beginPath(); g.rect(px - 8, py - TOP, pX - px + 16, pY - py + 6); g.clip(); for (const a of L) if (a.trasPuerta && gente.has(a.id)) actor(a);
  if (asalto && asalto.fin) for (let i = 0; i < 3; i++) { const a = { sprite: i * 4 + 1, pos: { x: 455 + i * 80, y: 1205 + i % 2 * 22, e: 160 }, fase: i, gesto: 'v', gestoFin: T + 1, alfa: puertaK, modo: 'marca' }; actor(a); }
  if (puertaK < .99) g.drawImage(puerta, M.puertaImg[0], M.puertaImg[1] - TOP - puertaK * (pY - py + 20)); g.restore();
  // cola, de lejos a cerca
  const C = L.filter(a => a.modo === 'cola' && gente.has(a.id)).sort((a, b) => a.pos.y - b.pos.y); const Z = estampida ? mueveEstampida() : []; let iz = 0; const lejos = h => { while (iz < Z.length && Z[iz].y < h) dibujaZombi(Z[iz++]); };
  for (const a of C) { lejos(Math.min(1290, a.pos.y)); actor(a); if (a.et.style.display !== 'none') { const s = .55 + a.pos.e / 420, h = a.pos.e * K; a.et.style.transform = `translate(${Math.max(4, a.pos.x - 100)}px,${a.pos.y - h * .97 - 34}px) scale(${s})`; } }
  lejos(1290);
  // garita: portero, jefe y mostrador; después, lo que queda más cerca de la cámara
  for (const a of [ayuda, ...idos]) if (a && !a.fuera) { g.save(); g.beginPath(); g.rect(-160, 0, 1168, 1720); g.clip(); dibujaJefe(a); g.restore(); }
  dibujaPortero(dt); if (jefe && !jefe.fuera) dibujaJefe(jefe);
  g.drawImage(frente, frenteXY[0], frenteXY[1] - TOP); for (const [im, n] of [[frenteRojo, 'rojo'], [frenteDentro, 'dentro']]) if (luz[n] > .01) { const c = A.luz['frente_' + n]; g.globalAlpha = tope(luz[n]); g.drawImage(im, c[0], c[1] - TOP); g.globalAlpha = 1; }
  if (luz.rojo > .04) { g.save(); g.globalCompositeOperation = 'lighter'; g.translate(M.sirena[0], M.sirena[1] - TOP); for (const k of [0, Math.PI]) { const c = Math.cos(T * 7 + k); g.save(); g.scale(c, 1); g.rotate(.12); g.globalAlpha = luz.rojo * (.25 + .3 * Math.abs(c)); g.drawImage(haz, 0, -100); g.restore(); } g.globalAlpha = luz.rojo; g.drawImage(lla, -60, -60, 120, 120); g.restore(); }
  if (jefe && jefe.modo === 'garita') { cartel('JEFE · @' + jefe.user, 893, 1229, 34, '#c659d6', '#fff', .03, 292); cartel('@' + jefe.user, jefe.pos.x - (ayuda ? 34 : 0), jefe.pos.y - jefe.pos.e * K - 4, 28, '#2a1f33', '#ffd23f', 0, ayuda ? 168 : 280); }
  cercaA += ((asalto && T > asalto.t0 ? 0 : 1) - cercaA) * Math.min(1, dt * 4); if (cercaA > .02) { const k = 1 + (ver.Z - 1) * .12, dx = (540 - ver.X) * .1; g.globalAlpha = cercaA; g.drawImage(cerca, 540 + (cercaXY[0] - 540) * k + dx, 1500 + (cercaXY[1] - 1500) * k - TOP, cerca.width * k, cerca.height * k); g.globalAlpha = 1; }
  if (ayuda && jefe && jefe.modo === 'garita') cartel('@' + ayuda.user, 942, jefe.pos.y - jefe.pos.e * K - 4, 24, '#1c9a5b', '#fff', 0, 136);      // los dos nombres, uno al lado del otro
  else if (ayuda) { const y = ayuda.pos.y - ayuda.pos.e * K; cartel('AYUDANTE', ayuda.pos.x - 6, y - 36, 19, '#1c9a5b', '#fff', 0, 180); cartel('@' + ayuda.user, ayuda.pos.x - 6, y - 4, 25, '#2a1f33', '#fff', 0, 210); }
  if (jefe && jefe.fuera) dibujaJefe(jefe); for (const a of idos) if (a.fuera) dibujaJefe(a);
  lejos(9999); for (const a of L) if (a.modo !== 'cola' && !a.trasPuerta && gente.has(a.id)) actor(a);
  if (T < escan && frentePers) { const y = frentePers.pos.y - TOP - 400 * Math.abs(Math.sin((escan - T) * 5)); g.fillStyle = '#7dff4a55'; g.fillRect(frentePers.pos.x - 150, y, 300, 60); g.fillStyle = '#d6ffb0'; g.fillRect(frentePers.pos.x - 150, y + 27, 300, 6); }
  if (asalto && T > asalto.t0) dibujaEjercito();
  if (horda) for (const z of horda) { if (T < z.t0) continue; let x = z.px = Math.min((T - z.t0) * 330 * z.v - 180, (horda.tope || 470) + z.z * 12), y = z.y, o = { giro: Math.sin(T * 9 + z.z) * .08 }; const vuela = z.adios ? T - z.adios : horda.bien && T > horda.fin ? T - horda.fin : -1, q = T - horda.fin;
    if (vuela >= 0) { x -= vuela * (z.gx || 700); y += -vuela * 900 + vuela * vuela * 1500; o = { vuela: 1, giro: -vuela * 9 }; } else if (q > 0) { x += q * 120; y -= q * 230; o.alfa = Math.max(0, 1 - q * .9); } if (y > 2100 || o.alfa === 0 || vuela > 1.6) continue; pinta('z' + z.i, x, y, 470, { ...QUIETO, ...POSTURA.z(z.z), ...(vuela >= 0 ? { pF: S(24, 0, .8), pB: S(24, 2, .8), bF: 2 + S(23, 0, .5), bB: -2 + S(25, 0, .5) } : { pF: S(9, z.z, .55), pB: -S(9, z.z, .55), y: -Math.abs(S(9, z.z, 14)) }) }, o); }
  part = part.filter(p => T - p.t < p.d); for (const p of part) { p.vy += p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; const k = tope((T - p.t) / p.d); g.globalAlpha = 1 - k; if (p.h) { const r = p.r * (1 + k * 1.6); g.drawImage(polvo, p.x - r, p.y - TOP - r, r * 2, r * 2); } else { const w = p.r * (.25 + Math.abs(Math.cos(T * 9 + p.r * 7))); g.fillStyle = p.c; g.fillRect(p.x - w, p.y - TOP - p.r, w * 2, p.r * 1.5); } } g.globalAlpha = 1;
  // la punta del bocadillo señala a quien habla, esté donde esté en la pantalla
  if (boca.classList.contains('v') && boca.ancho) { const x = jefe && boca.classList.contains('j') ? jefe.pos.x : M.porteroBase[0] + 118 * aparta - 62 * junto, s = (x - ver.X) * ver.Z + 540; boca.style.setProperty('--p', Math.round(Math.max(40, Math.min(boca.ancho - 80, s - boca.izq - 20))) + 'px'); }
  nf++; nl++; coste += performance.now() - t0;
}
rotulos(await fetch('/config-publica').then(r => r.json()));
requestAnimationFrame(cuadro);
let caido = false;
(function une() { const w = new WebSocket(`ws://${location.host}/ws${location.search === '?ventana' ? '?ventana' : ''}`); let pulso; w.onopen = () => { if (caido) return location.reload(); nl = 0; tl = performance.now();
    pulso = setInterval(() => { const t = performance.now(), v = nl / (t - tl) * 1000; lentos = !document.hidden && T > 8 && v < 22 ? lentos + 1 : 0; if (lentos > 3 && !Q.get('fps') && !ligero) { ligero = 1; afina(); } if (w.readyState === 1) w.send(JSON.stringify({ c: 'latido', fps: nl / (t - tl) * 1000, audio: AC.state, oculta: document.hidden, fallos })); nl = 0; tl = t; }, 2000); };      // el programa se ha reiniciado: página limpia en la misma ventana
  w.onmessage = e => { const m = JSON.parse(e.data); try { MSG[m.t] && MSG[m.t](m); } catch (x) { console.error(m.t, x); } }; w.onclose = () => { clearInterval(pulso); caido = true; calla(); setTimeout(une, 1000); }; })();
window.listo = 1;
})();
