// node elshot.mjs <url> <out.png> <w> <h> <selector> [pad] [scale]  — a close-up of one element, after the page has settled
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
const [url, out, W, H, sel, PAD = 40, SC = 3] = process.argv.slice(2);
const port = 9900 + Math.floor(Math.random() * 90);
const prof = `${tmpdir()}/el-${port}`; mkdirSync(prof, { recursive: true });
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${port}`, '--hide-scrollbars', `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let ws; for (let i = 0; i < 60 && !ws; i++) { try { const t = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(x => x.type === 'page'); if (t) ws = t.webSocketDebuggerUrl; } catch {} await sleep(200); }
const sock = new WebSocket(ws); await new Promise(r => sock.addEventListener('open', r));
let id = 0; const wait = new Map();
sock.addEventListener('message', e => { const m = JSON.parse(e.data); if (m.id && wait.has(m.id)) { wait.get(m.id)(m.result ?? m.error); wait.delete(m.id); } });
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait.set(i, r); sock.send(JSON.stringify({ id: i, method, params })); });
const ev = async x => (await send('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true })).result?.value;
await send('Page.enable'); await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: +W, height: +H, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url }); await sleep(3500);
await ev(`(()=>{const e=document.querySelector(${JSON.stringify(sel)});scrollTo({top:e.getBoundingClientRect().top+scrollY-innerHeight/2,behavior:'instant'})})()`);
await sleep(2000);
const r = await ev(`(()=>{const b=document.querySelector(${JSON.stringify(sel)}).getBoundingClientRect();return {x:b.left+scrollX,y:b.top+scrollY,w:b.width,h:b.height}})()`);
const p = +PAD;
const shot = await send('Page.captureScreenshot', { format: 'png', clip: { x: r.x - p, y: r.y - p, width: r.w + 2 * p, height: r.h + 2 * p, scale: +SC } });
writeFileSync(out, Buffer.from(shot.data, 'base64'));
console.log(JSON.stringify(r));
sock.close(); chrome.kill(); process.exit(0);
