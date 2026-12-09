// node dbg.js html out.jpg t '{"cam":[...]}'  -> fuerza parámetros en el plano activo
const { chromium } = require('playwright');
(async () => { const [html, outp, t, ov] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 540, height: 1024 } }); p.on('pageerror', e => console.log(e.message));
  await p.goto('file://' + html + '?noloop&res=0.33'); await p.waitForTimeout(1000);
  const d = await p.evaluate(([t, ov]) => { let i = 0; while (i < EP.shots.length - 1 && EP.shots[i + 1].t <= t) i++; Object.assign(EP.shots[i], JSON.parse(ov)); delete EP.shots[i].cam2; SERIE.frame(+t); return document.getElementById('out').toDataURL('image/jpeg', .8); }, [t, ov]);
  require('fs').writeFileSync(outp, Buffer.from(d.split(',')[1], 'base64')); await b.close(); })();
