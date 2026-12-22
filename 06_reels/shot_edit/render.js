// node render.js OUT_DIR [--at 0.5,3.2,...] [--workers 4]   -> JPEG frames (all, or only the given seconds)
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
// Draw a frame, then wait until every picture in it is decoded and painted. Without this a picture can be blank for one frame.
const draw = async f => {
  seek(f);
  const ids = new Set([...document.querySelectorAll('#root use')].map(u => u.getAttribute('href').slice(1)));
  await Promise.all([...ids].map(i => document.getElementById(i)).filter(e => e && e.decode).map(e => e.decode()));
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
};
(async () => {
  const out = path.resolve(process.argv[2]), arg = k => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
  fs.mkdirSync(out, { recursive: true });
  const tl = JSON.parse(fs.readFileSync(path.join(__dirname, 'timeline.json'))), at = arg('--at'), N = +(arg('--workers') || 4);
  const frames = at ? at.split(',').map(s => Math.min(tl.frames - 1, Math.round(s * tl.fps))) : [...Array(tl.frames).keys()];
  await Promise.all([...Array(Math.min(N, frames.length)).keys()].map(async k => {
    const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: tl.presenter ? 1000 : 1920 } });
    p.on('pageerror', e => { console.error('PAGE', e.message); process.exitCode = 1; });
    await p.goto('file://' + path.join(__dirname, 'index.html')); await p.evaluate(() => window.ready); await p.waitForTimeout(300);
    const size = Math.ceil(frames.length / N), mine = at ? frames.filter((_, i) => i % N === k) : frames.slice(k * size, (k + 1) * size);
    for (const f of mine) { await p.evaluate(draw, f); await p.screenshot({ path: path.join(out, `f${String(f).padStart(5, '0')}.${tl.presenter ? 'png' : 'jpg'}`), ...(tl.presenter ? { type: 'png', omitBackground: true } : { type: 'jpeg', quality: 93 }) }); }
    await b.close();
  }));
})();
