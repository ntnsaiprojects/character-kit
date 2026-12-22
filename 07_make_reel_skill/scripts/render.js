// node render.js WORK_DIR OUT_DIR [--look | --at 0.5,3.2] [--workers 4]   -> JPEG frames
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const draw = async f => {                                   // draw a frame, then wait until every picture in it is decoded, or it can be blank
  seek(f);
  const used = [...document.querySelectorAll('#hostsvg use')].map(u => document.getElementById(u.getAttribute('href').slice(1)));
  await Promise.all([...document.querySelectorAll('#stage img'), ...used].filter(e => e && e.decode).map(e => e.decode()));
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
};
(async () => {
  const [work, out] = process.argv.slice(2).map(p => path.resolve(p)), arg = k => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
  fs.mkdirSync(out, { recursive: true });
  const tl = JSON.parse(fs.readFileSync(path.join(work, 'timeline.json'))), N = +(arg('--workers') || 4), fr = s => Math.max(0, Math.min(tl.frames - 1, Math.round(s * tl.fps)));
  let frames = [...Array(tl.frames).keys()], some = false;
  if (arg('--at')) { frames = arg('--at').split(',').map(fr); some = true; }
  if (process.argv.includes('--look')) { frames = [...new Set([0, ...tl.scenes.flatMap(s => { const it = s.show.length ? s.show : [s]; return it.map(i => fr(i.e - .12)); })])]; some = true; }
  await Promise.all([...Array(Math.min(N, frames.length)).keys()].map(async k => {
    const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
    p.on('pageerror', e => { console.error('PAGE', e.message); process.exitCode = 1; });
    await p.goto('file://' + path.join(__dirname, '../engine/index.html') + '?tl=' + encodeURIComponent(path.join(work, 'timeline.js'))); await p.evaluate(() => window.ready);
    const size = Math.ceil(frames.length / N), mine = some ? frames.filter((_, i) => i % N === k) : frames.slice(k * size, (k + 1) * size);
    for (const f of mine) { await p.evaluate(draw, f); await p.screenshot({ path: path.join(out, `f${String(f).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 93 }); }
    await b.close();
  }));
})().catch(e => { console.error(e.message); process.exit(1); });
