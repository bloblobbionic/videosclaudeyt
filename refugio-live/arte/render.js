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
  w('fondo', await p.evaluate(() => plano('fondo'))); w('frente', await p.evaluate(() => plano('frente'))); w('puerta', await p.evaluate(() => puerta()));
  const J = [];
  for (let i = 0; i < 12; i++) for (const [n, f] of [['n', {}], ['c', { cierra: 1 }], ['h', { habla: 1.1 }]]) J.push([`g${i}${n}`, 'gente', i, f]);
  for (let i = 0; i < 3; i++) for (const [n, f] of [['a', { paso: 0 }], ['b', { paso: .25 }]]) J.push([`z${i}${n}`, 'zombi', i, f]);
  for (const [n, f] of [['n', {}], ['c', { cierra: 1 }], ['h', { habla: 1.2 }], ['i', { habla: .55 }], ['s', { si: 1, habla: .5 }], ['x', { no: 1, enfado: 1, habla: 1.2 }]]) J.push([`p${n}`, 'portero', 0, f]);
  for (const [n, t, i, f] of J) w(n, await p.evaluate(a => sprite(...a), [t, i, f]));
  fs.writeFileSync(path.join(out, 'medidas.json'), JSON.stringify(await p.evaluate(() => medidas()), null, 1));
  await b.close(); srv.close();
});
