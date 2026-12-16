// node shoot.mjs <url> <outprefix> <w> <h> <scale> <mobile 0|1> pos...
// pos: a number (px), "s:<selector>" (scroll to that element) or "e:<js expression giving a y>".
// Prints how tall the page is, its scroll width (to catch sideways overflow) and any page errors.
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';

const [url, out, W, H, S, M, ...ys] = process.argv.slice(2);
const port = 9300 + Math.floor(Math.random() * 300);
const prof = `${tmpdir()}/shoot-${port}`; mkdirSync(prof, { recursive: true });
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${port}`, '--hide-scrollbars', '--autoplay-policy=no-user-gesture-required', `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let ws;
for (let i = 0; i < 60 && !ws; i++) {
  try { const t = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(x => x.type === 'page'); if (t) ws = t.webSocketDebuggerUrl; } catch {}
  await sleep(200);
}
const sock = new WebSocket(ws); await new Promise(r => sock.addEventListener('open', r));
let id = 0; const wait = new Map(); const logs = [];
sock.addEventListener('message', e => {
  const m = JSON.parse(e.data);
  if (m.id && wait.has(m.id)) { wait.get(m.id)(m.result ?? m.error); wait.delete(m.id); }
  if (m.method === 'Runtime.exceptionThrown') logs.push(m.params.exceptionDetails.exception?.description);
  if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') logs.push(JSON.stringify(m.params.args.map(a => a.value)));
});
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait.set(i, r); sock.send(JSON.stringify({ id: i, method, params })); });
const ev = async x => (await send('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true })).result?.value;

await send('Page.enable'); await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: +W, height: +H, deviceScaleFactor: +S, mobile: M === '1' });
if (M === '1') await send('Emulation.setTouchEmulationEnabled', { enabled: true });
await send('Page.navigate', { url }); await sleep(3500);
let k = 0;
for (const y of ys) {
  const top = y.startsWith('s:') ? `document.querySelector(${JSON.stringify(y.slice(2))}).getBoundingClientRect().top+scrollY`
    : y.startsWith('e:') ? `(${y.slice(2)})` : y;
  await ev(`scrollTo({top:${top},behavior:'instant'})`);
  await sleep(1600);
  const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: 88 });
  writeFileSync(`${out}-${String(++k).padStart(2, '0')}.jpg`, Buffer.from(r.data, 'base64'));
}
console.log(JSON.stringify({ shots: k, height: await ev('document.documentElement.scrollHeight'), sw: await ev('document.documentElement.scrollWidth'), logs }));
sock.close(); chrome.kill(); process.exit(0);
