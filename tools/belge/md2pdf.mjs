// Markdown raporlarını ortak stille PDF'e çevirir.
// Kullanım: node tools/belge/md2pdf.mjs <girdi.md> <cikti.pdf> [--yatay]
// Chrome yolu farklıysa CHROME_PATH ortam değişkeniyle verilebilir.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { marked } from 'marked';

const KLASOR = path.dirname(fileURLToPath(import.meta.url));
const [girdi, cikti, ...secenek] = process.argv.slice(2);
if (!girdi || !cikti) {
  console.error('Kullanım: node tools/belge/md2pdf.mjs <girdi.md> <cikti.pdf> [--yatay]');
  process.exit(1);
}
const yatay = secenek.includes('--yatay');
const bekle = ms => new Promise(r => setTimeout(r, ms));

function chromeBul() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  const adaylar = [
    'C:/Program Files/Google/Chrome/Application/chrome.exe',
    'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
    'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
  ];
  const bulunan = adaylar.find(a => fs.existsSync(a));
  if (!bulunan) throw new Error('Chrome bulunamadı. CHROME_PATH ortam değişkenini ayarlayın.');
  return bulunan;
}

// Düz tırnakları metin içinde tipografik tırnaklara çevirir
function tirnak(html) {
  return html.split(/(<[^>]+>)/).map(par => {
    if (par.startsWith('<')) return par;
    let acik = false;
    return par
      .replace(/(\p{L}|\d)(?:'|&#39;)(\p{L})/gu, '$1\u2019$2')
      .replace(/&quot;/g, () => (acik = !acik) ? '\u201C' : '\u201D');
  }).join('');
}

const md = fs.readFileSync(girdi, 'utf8');
let govde = marked.parse(md, { gfm: true, breaks: true });
// HTML geçici klasörde açıldığı için göreli resim yolları, Markdown dosyasının klasörüne göre tam yola çevrilir.
const mdKlasoru = path.dirname(path.resolve(girdi));
govde = govde.replace(/<img([^>]*?) src="(?!https?:|data:|file:)([^"]+)"/g,
  (m, once, yol) => `<img${once} src="${pathToFileURL(path.resolve(mdKlasoru, decodeURI(yol))).href}"`);
// Kod blokları ve satır içi kod olduğu gibi kalır; tırnak dönüşümü yalnızca düz metne uygulanır.
govde = govde.replace(/(<pre[\s\S]*?<\/pre>|<code[\s\S]*?<\/code>)|([^<]+|<[^>]+>)/g, (m, kod) => kod ? kod : tirnak(m));
// Y-01, TC-UT-05, BUG-07 gibi kimlik hücreleri tireden bölünmez.
govde = govde.replace(/<td>([A-Z]{1,5}(?:-[A-Z]{1,4})?-\d+[a-z]?)<\/td>/g, '<td class="id">$1</td>');
const css = fs.readFileSync(path.join(KLASOR, 'stil.css'), 'utf8');
const sayfa = yatay ? '@page { size: A4 landscape; margin: 18mm 18mm 20mm 18mm; }' : '';
const baslik = (md.match(/^#\s+(.+)$/m) || [, path.basename(girdi, '.md')])[1];
const html = `<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>${baslik}</title>
<style>${css}\n${sayfa}</style></head><body>${govde}</body></html>`;

const gecici = fs.mkdtempSync(path.join(os.tmpdir(), 'md2pdf-'));
const htmlYol = path.join(gecici, 'belge.html');
fs.writeFileSync(htmlYol, html);

const port = 9300 + Math.floor(Math.random() * 500);
const chrome = spawn(chromeBul(), ['--headless=new', `--remote-debugging-port=${port}`,
  `--user-data-dir=${path.join(gecici, 'profil')}`, '--no-first-run', '--disable-gpu',
  '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36',
  'about:blank'], { stdio: 'ignore' });

try {
  let surum;
  for (let i = 0; i < 80 && !surum; i++) {
    try { surum = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json(); } catch { await bekle(250); }
  }
  if (!surum) throw new Error('Chrome başlatılamadı.');
  const ws = new WebSocket(surum.webSocketDebuggerUrl);
  await new Promise(r => { ws.onopen = r; });
  let sayac = 0; const bekleyen = new Map(); const olaylar = [];
  ws.onmessage = e => {
    const m = JSON.parse(e.data);
    if (m.id && bekleyen.has(m.id)) {
      const { res, rej } = bekleyen.get(m.id); bekleyen.delete(m.id);
      m.error ? rej(new Error(JSON.stringify(m.error))) : res(m.result);
    } else olaylar.forEach(f => f(m));
  };
  const gonder = (method, params = {}, sessionId) => new Promise((res, rej) => {
    const id = ++sayac; bekleyen.set(id, { res, rej });
    ws.send(JSON.stringify({ id, method, params, sessionId }));
  });
  const { targetId } = await gonder('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await gonder('Target.attachToTarget', { targetId, flatten: true });
  await gonder('Page.enable', {}, sessionId);
  const yuklendi = new Promise(r => olaylar.push(m => {
    if (m.sessionId === sessionId && m.method === 'Page.loadEventFired') r();
  }));
  await gonder('Page.navigate', { url: pathToFileURL(htmlYol).href }, sessionId);
  await yuklendi;
  await gonder('Runtime.evaluate', { expression: 'document.fonts.ready.then(()=>true)', awaitPromise: true }, sessionId);
  const altbilgi = `<div style="width:100%;font-family:Calibri,sans-serif;font-size:8.5pt;color:#000;padding:0 ${yatay ? 18 : 22}mm;text-align:right;">Sayfa <span class="pageNumber"></span> / <span class="totalPages"></span></div>`;
  const { data } = await gonder('Page.printToPDF', {
    printBackground: true, preferCSSPageSize: true, displayHeaderFooter: true,
    headerTemplate: '<div></div>', footerTemplate: altbilgi,
  }, sessionId);
  fs.mkdirSync(path.dirname(path.resolve(cikti)), { recursive: true });
  fs.writeFileSync(cikti, Buffer.from(data, 'base64'));
  ws.close();
  console.log('PDF hazır:', cikti);
} finally {
  chrome.kill();
  await bekle(300);
  try { fs.rmSync(gecici, { recursive: true, force: true }); } catch { /* Chrome dosyayı bırakmadıysa geç */ }
}
