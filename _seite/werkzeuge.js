// Nimmt die Werkzeuge von TIDE und KINILAW im Navy der Agentur-Seite auf.
const { chromium } = require('/Users/robertreff/Cloud-Haeuser/_pruef-node/node_modules/playwright');
const fs = require('fs'), path = require('path');
const UMF = fs.readFileSync(path.join(__dirname,'navy-umfaerben.js'),'utf8');
const NAVY0 = `:root,html,body{--wo-nacht:#1f213b!important;--wo-nacht2:#2b3049!important;--wo-tief:#111421!important;--wo-tapete:#111421!important;--wo-filz:#2b3049!important;--wo-punkt:#2b3049!important;--wo-akzent:#1f213b!important;--wo-g3:#1f213b!important;--wo-tinte:#111421!important}`;
const WZ = ['maison','bureau','carte','livre','markenbuch-editor','sticker','imprimerie','reception','registre'];
const HAEUSER = (process.argv[3] || 'tide,kinilaw').split(',');
const ZIEL = process.argv[2];
(async () => {
  const b = await chromium.launch();
  for (const h of HAEUSER) {
    const ordner = path.join(ZIEL, h); fs.mkdirSync(ordner, { recursive: true });
    for (const w of WZ) {
      const c = await b.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
      await c.addInitScript(UMF);
      if (0) await c.addInitScript(css => { const s = () => { const e = document.createElement('style'); e.id = 'navy'; e.textContent = css; (document.head || document.documentElement).appendChild(e); }; if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', s); else s(); }, NAVY0);
      const p = await c.newPage();
      for (let v = 0; v < 3; v++) {
        try { await p.goto(`https://tastyrob123.github.io/${h}-werkbank/werkzeuge/_werkzeuge/${w}/`, { waitUntil: 'networkidle', timeout: 60000 }); break; }
        catch (e) { console.log('Ladefehler', h, w, e.message.split('\n')[0]); await p.waitForTimeout(4000); }
      }
      await p.waitForTimeout(5000);
      try { await p.evaluate(() => window.__navy()); await p.waitForTimeout(1500); await p.evaluate(() => window.__navy()); } catch (e) { console.log('Farbe', h, w, e.message.split('\n')[0]); }
      await p.waitForTimeout(800);
      await p.screenshot({ path: path.join(ordner, `werkzeug-${w}.jpg`), type: 'jpeg', quality: 90 });
      console.log(h, w, p.url());
      await c.close();
    }
  }
  await b.close();
})();
