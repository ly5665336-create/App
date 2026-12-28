// Small JPEGs of the sample artwork from the approved design, as data: URIs on stdout.
const { chromium } = require('playwright'), path = require('path');
(async () => { const b = await chromium.launch(); try { const p = await b.newPage({ viewport: { width: 560, height: 660 } }); await p.goto('file://' + path.join(__dirname, '../../design/index.html')); const o = {};
  for (const k of ['nile', 'toub', 'jab', 'door', 'aca', 'pos', 'tex']) { const h = k === 'toub' || k === 'door' ? 660 : 560; await p.evaluate(([k, h]) => { document.body.innerHTML = document.querySelector('svg').outerHTML + `<svg width="560" height="${h}" style="display:block"><use href="#${k}" width="100%" height="100%"/></svg>`; document.body.style.margin = 0; }, [k, h]); o[k] = 'data:image/jpeg;base64,' + (await p.screenshot({ type: 'jpeg', quality: 80, clip: { x: 0, y: 0, width: 560, height: h } })).toString('base64'); }
  console.log(JSON.stringify(o)); } finally { await b.close(); } })();
