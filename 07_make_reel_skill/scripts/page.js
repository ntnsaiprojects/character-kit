// node page.js URL OUT.png HIDE_SELECTOR [find text...]   -> 950 px wide capture of the phone layout, up to 9000 px tall
const { chromium } = require('playwright');
(async () => {
  const [url, out, hide, ...find] = process.argv.slice(2), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 475, height: 900 }, deviceScaleFactor: 2 });
  const r = await p.goto(url, { waitUntil: 'load', timeout: 60000 }); if (!r.ok()) throw Error(`${r.status()} from ${url}`);
  await p.evaluate(async () => { for (let y = 0; y < 4500; y += 450) { scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); } scrollTo(0, 0); });     // wake up lazy pictures
  await p.evaluate(h => {                                   // take away cookie notices, and stop sticky bars from covering text
    for (const e of document.querySelectorAll('body *')) { const s = getComputedStyle(e); if (/fixed|sticky/.test(s.position)) { if (/cookie|consent|privacy choices/i.test(e.innerText || '')) e.style.display = 'none'; else e.style.position = s.position === 'fixed' ? 'absolute' : 'relative'; } }
    if (h) document.querySelectorAll(h).forEach(e => e.style.display = 'none');
  }, hide);
  await p.waitForTimeout(600); const H = Math.min(4500, await p.evaluate(() => document.documentElement.scrollHeight));
  await p.screenshot({ path: out, clip: { x: 0, y: 0, width: 475, height: H }, fullPage: true });
  console.log(`${await p.title()} | 950x${H * 2}`);
  for (const f of find) {
    const m = await p.evaluate(t => {                       // smallest box around the words, as fractions of the picture
      const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), n = []; let s = ''; while (w.nextNode()) { n.push([s.length, w.currentNode]); s += w.currentNode.data; }
      const at = k => { const e = n.filter(x => x[0] <= k).pop(); return [e[1], k - e[0]]; }, low = s.replace(/\s/g, ' ').toLowerCase(), f = t.toLowerCase();
      for (let i = low.indexOf(f); i >= 0; i = low.indexOf(f, i + 1)) { const g = document.createRange(), z = at(i + f.length - 1); g.setStart(...at(i)); g.setEnd(z[0], z[1] + 1); const q = g.getBoundingClientRect(); if (q.width > 4 && q.height > 4) return [q.x, q.y + scrollY, q.width, q.height]; }
      return null;
    }, f);
    if (!m || m[1] > H) { console.log(`"${f}" was not found in the capture`); continue; }
    const v = [m[0] / 475, m[1] / H, m[2] / 475, m[3] / H].map(x => +x.toFixed(4)); console.log(`"${f}": "mark": [${v}], "scroll": [0, ${Math.max(0, v[1] - 170 / H).toFixed(4)}]`);
  }
  await b.close();
})().catch(e => { console.error(e.message.split('\n')[0]); process.exit(1); });
