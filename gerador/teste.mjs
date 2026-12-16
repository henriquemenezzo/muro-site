// node teste.mjs <base url>  — the home under the conditions a phone can meet, one line of results per case.
// Cases: phones on 4G / slow 3G with a slow CPU, video refused (low power mode, app web views),
// data saver, reduced motion, sizes from 320 to 1920. Each case: weight downloaded, time until the title shows,
// sideways overflow, page errors, and whether every clip is moving (video playing or the moving picture shown).
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
const BASE = process.argv[2];
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function run(c) {
  const port = 9400 + Math.floor(Math.random() * 500);
  const prof = `${tmpdir()}/tt-${port}-${Date.now()}`; mkdirSync(prof, { recursive: true });
  const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${port}`, '--hide-scrollbars', '--autoplay-policy=no-user-gesture-required', `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
  let ws; for (let i = 0; i < 80 && !ws; i++) { try { const t = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(x => x.type === 'page'); if (t) ws = t.webSocketDebuggerUrl; } catch {} await sleep(150); }
  const sock = new WebSocket(ws); await new Promise(r => sock.addEventListener('open', r));
  let id = 0; const wait = new Map(); const errors = []; let bytes = 0; const requests = new Map();
  sock.addEventListener('message', e => {
    const m = JSON.parse(e.data);
    if (m.id && wait.has(m.id)) { wait.get(m.id)(m.result ?? m.error); wait.delete(m.id); }
    if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description?.split('\n')[0]);
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map(a => a.value).join(' '));
    if (m.method === 'Network.responseReceived') requests.set(m.params.requestId, m.params.response.url);
    if (m.method === 'Network.loadingFinished') bytes += m.params.encodedDataLength;
    if (m.method === 'Network.loadingFailed' && !m.params.canceled) errors.push('failed ' + (requests.get(m.params.requestId) || m.params.requestId));
  });
  const send = (method, params = {}) => new Promise(r => { const i = ++id; wait.set(i, r); sock.send(JSON.stringify({ id: i, method, params })); });
  const ev = async x => (await send('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true })).result?.value;
  await send('Page.enable'); await send('Runtime.enable'); await send('Network.enable');
  await send('Network.setCacheDisabled', { cacheDisabled: true });
  await send('Emulation.setDeviceMetricsOverride', { width: c.w, height: c.h, deviceScaleFactor: c.dpr || 3, mobile: c.w < 860 });
  if (c.w < 860) await send('Emulation.setTouchEmulationEnabled', { enabled: true });
  if (c.net) await send('Network.emulateNetworkConditions', { offline: false, latency: c.net.rtt, downloadThroughput: c.net.down * 1024 / 8, uploadThroughput: 256 * 1024 / 8 });
  if (c.cpu) await send('Emulation.setCPUThrottlingRate', { rate: c.cpu });
  if (c.reduce) await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  // what a phone can do to a page before it runs: refuse to play video, or ask for less data
  let pre = 'window.__t0 = performance.now(); new PerformanceObserver(l => { const e = l.getEntries(); window.__lcp = e[e.length - 1].startTime; }).observe({ type: "largest-contentful-paint", buffered: true });';
  if (c.noVideo) pre += 'HTMLMediaElement.prototype.play = function () { return Promise.reject(new DOMException("blocked", "NotAllowedError")); };';
  if (c.saveData) pre += 'Object.defineProperty(navigator, "connection", { value: { saveData: true, effectiveType: "4g" } });';
  await send('Page.addScriptToEvaluateOnNewDocument', { source: pre });
  const t0 = Date.now();
  await send('Page.navigate', { url: BASE + (c.path || '') });
  // wait for the load event (or 25 s on slow networks)
  for (let i = 0; i < 250; i++) { if (await ev('document.readyState') === 'complete') break; await sleep(100); }
  const loadMs = Date.now() - t0; const loadBytes = bytes;
  await sleep(2600); // the splash lifts
  const top = await ev(`(() => ({ lcp: Math.round(window.__lcp || 0), sw: document.documentElement.scrollWidth, w: innerWidth, h1: !!document.querySelector('h1') && getComputedStyle(document.querySelector('h1 .rv-w') || document.querySelector('h1')).translate }))()`);
  // walk the page the way a reader does, and look at each moving thing when it is in front of you
  const seen = await ev(`(async () => {
    const out = {}; const raf = () => new Promise(r => requestAnimationFrame(r)); const zz = ms => new Promise(r => setTimeout(r, ms));
    const moving = el => { const v = el.querySelector('video');
      // phones: a screen built from pictures counts when its pictures are in
      const scr = el.querySelector('.scr');
      if (scr) { const ims = [...scr.querySelectorAll('img')]; return ims.length && ims.every(i => i.complete && i.naturalWidth) ? 'screen' : 'loading'; }
      if (!v) return 'nothing';
      if (v._img) return v._img.naturalWidth ? 'picture' : 'nothing';
      return !v.paused && v.readyState >= 2 ? 'video' : (v.poster ? 'still' : 'nothing'); };
    const go = async y => { scrollTo({ top: y, behavior: 'instant' }); await raf(); await zz(${c.settle || 900}); };
    const p = document.querySelector('.paper');
    out.hero = moving(document.querySelector('.fan .mid'));
    const t = document.querySelector('#track'), pin = document.querySelector('.pin');
    if (document.documentElement.classList.contains('stack')) {
      // phones: four plain blocks, each with its own clip
      const ns = [...document.querySelectorAll('.note')];
      for (let k = 0; k < ns.length; k++) {
        await go(ns[k].getBoundingClientRect().top + scrollY - innerHeight * .15);
        out['chapter' + (k + 1)] = moving(ns[k]);
        out['note' + (k + 1)] = +getComputedStyle(ns[k]).opacity;
      }
    } else
    for (const f of [.5, 1.5, 2.5, 3.5]) {
      await go(p.offsetTop + t.offsetTop + (t.offsetHeight - pin.offsetHeight) * f / 4);
      const vs = [...document.querySelectorAll('#pinned video')]; const k = Math.floor(f);
      const v = vs[k]; const img = v._img;
      out['chapter' + (k + 1)] = img ? (img.naturalWidth ? 'picture' : 'nothing') : (!v.paused && v.readyState >= 2 ? 'video' : 'still');
      out['note' + (k + 1)] = +getComputedStyle(document.querySelectorAll('.note')[k]).opacity;
    }
    const end = document.querySelector('.end');
    await go(end.getBoundingClientRect().top + scrollY - innerHeight * .3);
    out.end = moving(document.querySelector('.end .stage'));
    return out;
  })()`);
  const total = bytes;
  sock.close(); chrome.kill();
  return { case: c.name, load: (loadMs / 1000).toFixed(1) + 's', lcp: (top.lcp / 1000).toFixed(1) + 's', firstLoadKB: Math.round(loadBytes / 1024), afterScrollKB: Math.round(total / 1024), overflow: top.sw > top.w ? `${top.sw}>${top.w}` : 'no', ...seen, errors: errors.length ? errors.slice(0, 3) : 'none' };
}

const G4 = { down: 9000, rtt: 60 }, F3 = { down: 1600, rtt: 150 }, S3 = { down: 400, rtt: 400 };
const cases = [
  { name: 'iPhone, 4G', w: 390, h: 844, net: G4, cpu: 2 },
  { name: 'Android barato, 3G lento', w: 360, h: 780, dpr: 2, net: S3, cpu: 6, settle: 6000 },
  { name: 'iPhone, video bloqueado', w: 390, h: 844, net: F3, cpu: 4, noVideo: true, settle: 2500 },
  { name: 'economia de dados', w: 390, h: 844, net: F3, cpu: 4, saveData: true },
  { name: 'menos movimento', w: 390, h: 844, net: G4, cpu: 2, reduce: true },
  { name: 'iPhone SE', w: 375, h: 667, net: G4, cpu: 2 },
  { name: '320 px', w: 320, h: 568, dpr: 2, net: G4, cpu: 2 },
  { name: 'ingles, celular', w: 390, h: 844, net: F3, cpu: 4, path: 'en/' },
  { name: 'computador 1440', w: 1440, h: 900, dpr: 2, net: G4 },
  { name: 'computador 1920', w: 1920, h: 1080, dpr: 1, net: G4 },
];
const only = process.argv[3];
for (const c of cases) {
  if (only && !c.name.includes(only)) continue;
  try { console.log(JSON.stringify(await run(c))); } catch (e) { console.log(JSON.stringify({ case: c.name, crash: String(e) })); }
}
process.exit(0);
