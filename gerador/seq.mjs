// node seq.mjs <url> <outprefix> <w> <h> <selector> <offset px> t1 t2 ...  — a phone-size window: waits for the opening,
// scrolls so the element's top sits <offset> below the top of the window, then takes a picture at each time (seconds after the scroll).
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
const [url, out, W, H, sel, off, ...ts] = process.argv.slice(2);
const port = 9000 + Math.floor(Math.random() * 90);
const prof = `${tmpdir()}/sq-${port}-${Date.now()}`; mkdirSync(prof, { recursive: true });
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${port}`, '--hide-scrollbars', '--autoplay-policy=no-user-gesture-required', `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let ws; for (let i = 0; i < 60 && !ws; i++) { try { const t = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(x => x.type === 'page'); if (t) ws = t.webSocketDebuggerUrl; } catch {} await sleep(200); }
const sock = new WebSocket(ws); await new Promise(r => sock.addEventListener('open', r));
let id = 0; const wait = new Map(); const errs = [];
sock.addEventListener('message', e => { const m = JSON.parse(e.data); if (m.id && wait.has(m.id)) { wait.get(m.id)(m.result ?? m.error); wait.delete(m.id); }
  if (m.method === 'Runtime.exceptionThrown') errs.push(m.params.exceptionDetails.exception?.description?.split('\n')[0]); });
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait.set(i, r); sock.send(JSON.stringify({ id: i, method, params })); });
await send('Page.enable'); await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: +W, height: +H, deviceScaleFactor: 2, mobile: +W < 860 });
if (+W < 860) await send('Emulation.setTouchEmulationEnabled', { enabled: true });
await send('Page.navigate', { url }); await sleep(4200);
await send('Runtime.evaluate', { expression: `scrollTo({ top: document.querySelector(${JSON.stringify(sel)}).getBoundingClientRect().top + scrollY - ${+off}, behavior: 'instant' })` });
const t0 = Date.now(); let k = 0;
for (const t of ts) {
  const ms = +t * 1000 - (Date.now() - t0); if (ms > 0) await sleep(ms);
  const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: 82 });
  writeFileSync(`${out}-${String(++k).padStart(2, '0')}.jpg`, Buffer.from(r.data, 'base64'));
}
if (errs.length) console.log('errors', errs);
sock.close(); chrome.kill(); process.exit(0);
