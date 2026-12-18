// Gera as camadas do Reels em ./camadas (fundos e textos transparentes)
// Uso: node render.js   e depois   bash montar.sh
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

(async () => {
  const out = path.join(__dirname, 'camadas');
  fs.mkdirSync(out, { recursive: true });
  for (const f of fs.readdirSync(out)) if (/^(fundo|texto)-\d+\.png$/.test(f)) fs.unlinkSync(path.join(out, f));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.join(__dirname, 'cenas.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForLoadState('networkidle');
  let n = 0;
  for (const q of await page.$$('.quadro')) {
    const tipo = await q.getAttribute('data-tipo');
    const nome = tipo === 'fundo'
      ? `fundo-${String(n).padStart(2, '0')}.png`
      : `texto-${String(n++).padStart(2, '0')}.png`;
    await q.screenshot({ path: path.join(out, nome), omitBackground: tipo === 'texto' });
    console.log(nome);
  }
  await browser.close();
})();
