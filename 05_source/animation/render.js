// usage: node render.js frames.json  (each frame -> PNG with alpha)
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const job = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const W = job.width, H = job.height;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  const heads = job.heads; // {id: path}
  let imgs = '';
  for (const [id, p] of Object.entries(heads)) {
    imgs += `<image id="h_${id}" href="file://${p}" x="${job.headXY[0]}" y="${job.headXY[1]}" width="${job.headWH[0]}" height="${job.headWH[1]}" style="display:none"/>`;
  }
  const html = `<!DOCTYPE html><html><head><style>html,body{margin:0;background:transparent}svg{display:block}</style></head><body>
  <svg id="s" xmlns="http://www.w3.org/2000/svg" viewBox="${job.viewBox}" width="${W}" height="${H}">
    <g id="bg">${job.background || ''}</g>
    <g id="body">
      <g id="torso"></g>
      <image href="file://${job.collar}" x="${job.collarXY[0]}" y="${job.collarXY[1]}" width="${job.collarWH[0]}" height="${job.collarWH[1]}"/>
      <g id="head">${imgs}</g>
      <g id="arms"></g>
    </g>
  </svg></body></html>`;
  fs.writeFileSync(job.htmlPath, html);
  await page.goto('file://' + job.htmlPath);
  await page.evaluate(async () => {
    const ims = [...document.querySelectorAll('image')];
    await Promise.all(ims.map(im => new Promise(r => {
      const i = new Image(); i.onload = r; i.onerror = r; i.src = im.getAttribute('href');
    })));
  });
  await page.waitForTimeout(300);
  let prev = null;
  for (const fr of job.frames) {
    await page.evaluate(([fr, prev]) => {
      if (fr.torso !== undefined) document.getElementById('torso').innerHTML = fr.torso;
      document.getElementById('arms').innerHTML = fr.arms;
      document.getElementById('body').setAttribute('transform', fr.bodyT || '');
      document.getElementById('head').setAttribute('transform', fr.headT || '');
      if (prev && prev !== fr.head) document.getElementById('h_' + prev).style.display = 'none';
      document.getElementById('h_' + fr.head).style.display = 'inline';
    }, [fr, prev]);
    prev = fr.head;
    await page.screenshot({ path: fr.out, omitBackground: true, type: 'png' });
  }
  await browser.close();
})();
