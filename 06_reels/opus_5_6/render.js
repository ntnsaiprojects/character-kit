// node render.js OUT_DIR [--at 0.5,3.2]   -> one JPEG per frame, or only the given seconds
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const out = path.resolve(process.argv[2]), i = process.argv.indexOf('--at'), N = +(process.env.WORKERS || 4); fs.mkdirSync(out, { recursive: true });
  const tl = JSON.parse(fs.readFileSync(path.join(__dirname, 'timeline.json'))), all = i > 0 ? process.argv[i + 1].split(',').map(s => Math.round(s * tl.fps)) : [...Array(tl.frames).keys()];
  await Promise.all([...Array(Math.min(N, all.length)).keys()].map(async k => {
    const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
    p.on('pageerror', e => { console.error(e.message); process.exitCode = 1; });
    await p.goto('file://' + path.join(__dirname, 'index.html')); await p.evaluate(() => window.ready);
    for (const f of all.filter((_, j) => j % N === k)) { await p.evaluate(f => window.draw(f), f); await p.screenshot({ path: `${out}/f${String(f).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 93 }); }
    await b.close();
  }));
})();
