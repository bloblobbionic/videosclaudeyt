// node shots.js <html> <out_prefix> t1 t2 ... -> capturas del lienzo (comprobación)
const { chromium } = require('playwright');
(async () => {
  const [html, pre, ...ts] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const p = await b.newPage({ viewport: { width: 540, height: 1024 } });
  p.on('console', m => { if (m.type() === 'error') console.log('ERR', m.text().slice(0, 2000)); });
  p.on('pageerror', e => console.log('PAGEERR', e.message.slice(0, 2000)));
  await p.goto('file://' + html + '?noloop&res=' + (process.env.RES || '0.33'));
  await p.waitForTimeout(1500);
  for (const t of ts) {
    const t0 = Date.now();
    const data = await p.evaluate(t => { SERIE.frame(+t); return document.getElementById('out').toDataURL('image/jpeg', .8); }, t);
    require('fs').writeFileSync(`${pre}_${t}.jpg`, Buffer.from(data.split(',')[1], 'base64'));
    console.log(t, Date.now() - t0, 'ms');
  }
  await b.close();
})();
