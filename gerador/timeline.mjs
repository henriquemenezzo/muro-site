// node timeline.mjs <url> <outprefix> <w> <h> <scale> <mobile 0|1> t1 t2 ...  (seconds after load starts)
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
const [url, out, W, H, S, M, ...ts] = process.argv.slice(2);
const port = 9600 + Math.floor(Math.random() * 300);
const prof = `${tmpdir()}/tl-${port}`; mkdirSync(prof, { recursive: true });
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${port}`, '--hide-scrollbars', `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let ws; for (let i = 0; i < 60 && !ws; i++) { try { const t = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(x => x.type === 'page'); if (t) ws = t.webSocketDebuggerUrl; } catch {} await sleep(200); }
const sock = new WebSocket(ws); await new Promise(r => sock.addEventListener('open', r));
let id = 0; const wait = new Map();
sock.addEventListener('message', e => { const m = JSON.parse(e.data); if (m.id && wait.has(m.id)) { wait.get(m.id)(m.result ?? m.error); wait.delete(m.id); } });
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait.set(i, r); sock.send(JSON.stringify({ id: i, method, params })); });
await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: +W, height: +H, deviceScaleFactor: +S, mobile: M === '1' });
const t0 = Date.now(); await send('Page.navigate', { url });
let k = 0;
for (const t of ts) {
  const ms = +t * 1000 - (Date.now() - t0); if (ms > 0) await sleep(ms);
  const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: 85 });
  writeFileSync(`${out}-${String(++k).padStart(2, '0')}.jpg`, Buffer.from(r.data, 'base64'));
}
sock.close(); chrome.kill(); process.exit(0);
