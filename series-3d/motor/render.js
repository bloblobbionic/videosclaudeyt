// node render.js <html> <dir_frames> <fps> <res> [desde] [hasta] -> fotogramas jpg numerados
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const [html, dir, fps, res, a, b] = process.argv.slice(2); fs.mkdirSync(dir, { recursive: true });
  const br = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await br.newPage({ viewport: { width: 400, height: 760 } });
  await p.goto('file://' + html + '?noloop&res=' + res); await p.waitForTimeout(1500);
  const total = await p.evaluate(() => SERIE.TOTAL); const F = +fps;
  const i0 = a ? +a : 0, i1 = b ? Math.min(+b, Math.floor(total * F)) : Math.floor(total * F);
  const t0 = Date.now();
  for (let i = i0; i < i1; i++) {
    const f = `${dir}/${String(i).padStart(5, '0')}.jpg`; if (fs.existsSync(f)) continue;
    const d = await p.evaluate(t => { SERIE.frame(t); return document.getElementById('out').toDataURL('image/jpeg', .9); }, i / F);
    fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64'));
    if (i % 100 === 0) console.log(i, '/', i1, ((Date.now() - t0) / (i - i0 + 1)).toFixed(0), 'ms/f');
  }
  await br.close();
})();
