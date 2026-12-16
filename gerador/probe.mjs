// node probe.mjs <url> <w> <h> <mobile 0|1> <wait s> <js expression>  — prints the expression's value after the wait
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
const [url, W, H, M, T, X] = process.argv.slice(2);
const port = 9100 + Math.floor(Math.random() * 190);
const prof = `${tmpdir()}/pr-${port}`; mkdirSync(prof, { recursive: true });
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${port}`, '--hide-scrollbars', '--autoplay-policy=no-user-gesture-required', `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let ws; for (let i = 0; i < 60 && !ws; i++) { try { const t = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(x => x.type === 'page'); if (t) ws = t.webSocketDebuggerUrl; } catch {} await sleep(200); }
const sock = new WebSocket(ws); await new Promise(r => sock.addEventListener('open', r));
let id = 0; const wait = new Map();
sock.addEventListener('message', e => { const m = JSON.parse(e.data); if (m.id && wait.has(m.id)) { wait.get(m.id)(m.result ?? m.error); wait.delete(m.id); } });
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait.set(i, r); sock.send(JSON.stringify({ id: i, method, params })); });
await send('Page.enable'); await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: +W, height: +H, deviceScaleFactor: 2, mobile: M === '1' });
if (M === '1') await send('Emulation.setTouchEmulationEnabled', { enabled: true });
await send('Page.navigate', { url }); await sleep(+T * 1000);
const r = await send('Runtime.evaluate', { expression: X, awaitPromise: true, returnByValue: true });
console.log(JSON.stringify(r.result?.value ?? r, null, 1));
sock.close(); chrome.kill(); process.exit(0);
