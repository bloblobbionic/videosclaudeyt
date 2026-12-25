// node arte/render.js <carpeta node_modules/three> <salida>
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), http = require('http');
const [three, out] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const srv = http.createServer((q, r) => {
  const u = q.url; let f = u === '/escena.js' ? path.join(__dirname, 'escena.js') : u.startsWith('/three/') ? path.join(three, u.slice(7)) : null;
  if (!f) { r.setHeader('content-type', 'text/html'); return r.end('<script type="importmap">{"imports":{"three":"/three/build/three.module.js"}}</script><script type="module" src="/escena.js"></script>'); }
  r.setHeader('content-type', 'text/javascript'); r.end(fs.readFileSync(f));
}).listen(0, async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage();
  p.on('console', m => m.type() === 'error' && console.log(m.text())); p.on('pageerror', e => console.log(e.message));
  await p.goto('http://127.0.0.1:' + srv.address().port); await p.waitForFunction('window.listo', null, { timeout: 60000 });
  const w = (n, d) => fs.writeFileSync(path.join(out, n + '.png'), Buffer.from(d.split(',')[1], 'base64'));
  for (const c of ['lejos', 'medio', 'frente', 'cerca']) w(c, await p.evaluate(c => plano(c), c)); w('puerta', await p.evaluate(() => puerta()));
  const J = [], z = (a, b) => [[...a], [...b]];      // brazos: [izquierdo, derecho] de quien mira la pantalla; giros en radianes
  const PG = { n: {}, c: { cierra: 1 }, h: { habla: 1.1 }, g: { habla: 1, brazos: z([0, 0, -.35], [-.5, 0, 2]) }, k: { habla: .6, brazos: z([-1.1, 0, -.55], [-1.1, 0, .55]) }, r: { habla: .5, triste: 1, brazos: z([-1.45, 0, .42], [-1.45, 0, -.42]) },
    v: { habla: 1.2, brazos: z([0, 0, -2.65], [0, 0, 2.65]) }, d: { habla: 1.4, triste: 1, brazos: z([0, 0, -1.7], [0, 0, 1.7]), piernas: [-.5, .4], abre: .35 },
    a: { brazos: z([.7, 0, -.2], [-.7, 0, .2]), piernas: [-.62, .55] }, b: { brazos: z([-.7, 0, -.2], [.7, 0, .2]), piernas: [.55, -.62] } };
  PG.x = { ...PG.a, ry: 2.8 }; PG.y = { ...PG.b, ry: 2.8 };
  const B = { lleva: { gorro: 'boina', calvo: 0, mascara: 0, mochila: 0 }, ry: -.42 };      // el jefe en la garita, mirando a la cola
  Object.assign(PG, { N: B, C: { ...B, cierra: 1 }, H: { ...B, habla: 1.1, brazos: z([-.9, 0, -.7], [-.6, 0, .3]) }, T: { ...B, brazos: z([-2.15, 0, .5], [-.5, 0, .2]) }, S: { ...B, habla: .8, pulgar: 1, brazos: z([-.8, 0, -2.0], [-.5, 0, .3]) }, X: { ...B, enfado: 1, habla: 1.2, brazos: z([-1.35, 0, -1.0], [-.5, 0, .3]) } });
  for (let i = 0; i < 12; i++) for (const n in PG) J.push([`g${i}${n}`, 'gente', i, PG[n]]);
  for (let i = 0; i < 3; i++) for (const [n, f] of [['a', { paso: 0, piernas: [-.4, .35] }], ['b', { paso: .25, piernas: [.35, -.4] }]]) J.push([`z${i}${n}`, 'zombi', i, f]);
  for (const [n, f] of [['n', {}], ['c', { cierra: 1 }], ['h', { habla: 1.2 }], ['i', { habla: .55 }], ['s', { si: 1, habla: .5 }], ['x', { no: 1, enfado: 1, habla: 1.2 }],
    ['w', { habla: .8, mano: 1, brazos: z([0, 0, -2.5], [-.5, 0, .3]) }], ['p', { habla: 1, dedo: 1, brazos: z([-1.0, 0, -1.15], [-.5, 0, .3]) }], ['t', { brazos: z([-2.1, 0, .75], [-.5, 0, .3]), cabeza: [.05, -.15, .12] }], ['r', { habla: .7, brazos: z([-.7, 0, -1.3], [-.7, 0, 1.3]) }], ['l', { cierra: 1, habla: 1.4, cabeza: [-.28, 0, .06] }]]) J.push([`p${n}`, 'portero', 0, f]);
  const es = [-1.2, 0, .25];
  for (let i = 0; i < 2; i++) for (const [n, f] of [['a', { ry: .85, brazos: z([.6, 0, -.2], es), piernas: [-.62, .55] }], ['b', { ry: .85, brazos: z([-.6, 0, -.2], es), piernas: [.55, -.62] }], ['v', { habla: 1.2, brazos: z([0, 0, -2.6], es) }]]) J.push([`s${i}${n}`, 'soldado', i, f]);
  for (const k of [0, 1]) J.push([`t${k}`, 'tanque', 0, { k }], [`e${k}`, 'heli', 0, { k }]);
  for (const [n, t, i, f] of J) w(n, await p.evaluate(a => sprite(...a), [t, i, f]));
  fs.writeFileSync(path.join(out, 'medidas.json'), JSON.stringify(await p.evaluate(() => medidas()), null, 1));
  await b.close(); srv.close();
});
