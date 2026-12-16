// node jank.mjs <url> — phone size, CPU slowed 4×: scrolls through the chapters and the carousel in small steps
// and reports how long each scroll step took to draw (median, 95th percentile, and steps over 33 ms).
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
const [url, PRE = ''] = process.argv.slice(2);
const port = 9700 + Math.floor(Math.random() * 200);
const prof = `${tmpdir()}/jk-${port}`; mkdirSync(prof, { recursive: true });
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${port}`, '--hide-scrollbars', `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let ws; for (let i = 0; i < 60 && !ws; i++) { try { const t = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(x => x.type === 'page'); if (t) ws = t.webSocketDebuggerUrl; } catch {} await sleep(200); }
const sock = new WebSocket(ws); await new Promise(r => sock.addEventListener('open', r));
let id = 0; const wait = new Map();
sock.addEventListener('message', e => { const m = JSON.parse(e.data); if (m.id && wait.has(m.id)) { wait.get(m.id)(m.result ?? m.error); wait.delete(m.id); } });
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait.set(i, r); sock.send(JSON.stringify({ id: i, method, params })); });
const ev = async x => (await send('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true })).result?.value;
await send('Page.enable'); await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 3, mobile: true });
await send('Emulation.setTouchEmulationEnabled', { enabled: true });
await send('Page.navigate', { url }); await sleep(4500);
if (PRE) await ev(PRE);
await send('Emulation.setCPUThrottlingRate', { rate: 4 });
const r = await ev(`(async () => {
  const p = document.querySelector('.paper'), t = document.querySelector('#track'), th = document.querySelector('.three');
  const from = p.offsetTop + t.offsetTop, to = p.offsetTop + th.offsetTop + th.offsetHeight;
  const raf = () => new Promise(r => requestAnimationFrame(r));
  const times = [];
  for (let y = from; y < to; y += 24) {
    scrollTo({ top: y, behavior: 'instant' });
    const t0 = performance.now(); await raf(); times.push(performance.now() - t0);
  }
  times.sort((a, b) => a - b);
  const q = f => times[Math.floor(f * (times.length - 1))];
  return { steps: times.length, median: +q(.5).toFixed(1), p95: +q(.95).toFixed(1), over33: times.filter(x => x > 33).length };
})()`);
console.log(JSON.stringify(r));
sock.close(); chrome.kill(); process.exit(0);
