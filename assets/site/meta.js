// Muro · the reading calculator (/meta-de-leitura/ and /meta-de-leitura/embed/). Written to /assets/site/meta.js by fonte/paginas.py: edit there.
// Two sums with the same numbers: minutes a day traded from social media → books a year, and books a year → pages a day.
// Nothing typed here leaves the page. The only thing it tells medir.js is which sum was done and a range of the answer.
(() => {
  const d = document, w = window;
  const box = d.querySelector('[data-calc]');
  if (!box) return;
  const EMBED = box.hasAttribute('data-embed');
  const GUEST = !!box.closest('.muro-calc');   // drawn into another site's page by incorporar.js
  const PAGE = 'https://muroapp.com.br/meta-de-leitura/';
  const YEAR = 2027;
  const S = { mode: 'screen_time', social: 180, trade: 1, goal: 12, pages: 250, pace: 30 };

  try { const h = +new URLSearchParams(location.search).get('h'); if (h >= 15 && h <= 720) S.social = Math.round(h / 15) * 15; } catch (e) {}
  const $ = s => box.querySelector(s);
  const out = (k, v) => { const el = $(`[data-out="${k}"]`); if (el && el.textContent !== String(v)) el.textContent = v; };
  const n = v => Math.round(v).toLocaleString('pt-BR');
  const dur = m => {
    m = Math.round(m);
    if (m < 60) return `${m} min`;
    const h = Math.floor(m / 60), r = m % 60;
    return r ? `${h} h ${r} min` : `${h} h`;
  };
  const plural = (v, one, many) => (v === 1 ? one : many);
  // "nas suas 3 h", "na sua 1 h", "nos seus 45 min" (and "minhas" for the share line)
  const yours = (m, mine) => { const t = dur(m); const [a, b] = m < 60 ? ['nos', mine ? 'meus' : 'seus'] : m < 120 ? ['na', mine ? 'minha' : 'sua'] : ['nas', mine ? 'minhas' : 'suas'];
    return m < 120 && m >= 60 && t !== '1 h' ? `${a === 'na' ? 'nas' : a} ${mine ? 'minhas' : 'suas'} ${t}` : `${a} ${b} ${t}`; };

  function sums() {
    const traded = Math.round(S.social * S.trade);
    const books = Math.floor((traded * S.pace / 60) * 365 / S.pages);
    const perDay = Math.max(1, Math.ceil(S.goal * S.pages / 365));
    return { traded, books, half: Math.floor(books / 2), days: Math.max(1, Math.round(S.social * 365 / 1440)),
             perDay, minutes: Math.max(1, Math.round(perDay / S.pace * 60)), total: S.goal * S.pages };
  }

  // a shelf with one spine per book: heights and greys vary like a real shelf, always the same for the same place
  const SHELF_MAX = 48;
  function shelf(el, count) {
    if (!el) return;
    const shown = Math.min(count, SHELF_MAX);
    while (el.children.length > shown + 0) el.lastChild.remove();
    for (let i = el.children.length; i < shown; i++) {
      const b = d.createElement('i');
      const r = Math.sin(i * 12.9898) * 43758.5453, f = r - Math.floor(r);
      const g = [0x1e, 0x33, 0x4a, 0x66, 0x8a, 0xb0][Math.floor(f * 6)];
      b.style.height = (62 + Math.floor(((r * 7) % 1 + 1) % 1 * 38)) + '%';
      // on another site the spines are the site's own text colour, lighter and darker
      b.style.background = GUEST ? `color-mix(in srgb, currentColor ${Math.round(100 - (g - 0x1e) / (0xb0 - 0x1e) * 70)}%, transparent)` : `rgb(${g},${g},${g})`;
      b.style.animationDelay = Math.min(i * 12, 240) + 'ms';
      el.appendChild(b);
    }
    el.style.width = `min(100%, ${Math.max(140, shown * 11)}px)`;
    el.dataset.more = count > SHELF_MAX ? '+' + (count - SHELF_MAX) : '';
    el.setAttribute('aria-label', `${count} ${plural(count, 'livro', 'livros')}`);
  }

  function render() {
    const r = sums();
    out('social', dur(S.social));
    out('goal', S.goal);
    out('books', r.books);
    out('books-unit', plural(r.books, 'livro por ano', 'livros por ano'));
    out('tela-sub', `Lendo ${yours(S.social)} por dia nas redes. No ano, isso soma ${r.days} ${plural(r.days, 'dia inteiro', 'dias inteiros')}.`);
    out('tela-fact', `Em um ano, ${dur(S.social)} por dia nas redes somam ${r.days} ${plural(r.days, 'dia inteiro', 'dias inteiros')}.`);
    out('ppd', r.perDay);
    out('ppd-unit', plural(r.perDay, 'página por dia', 'páginas por dia'));
    out('meta-sub', `Uns ${dur(r.minutes)} por dia, no seu ritmo.`);
    out('meta-fact', `São ${n(r.total)} páginas no ano: ${S.goal} ${plural(S.goal, 'livro', 'livros')} de ${S.pages}.`);
    out('conta', `Livros de ${S.pages} páginas, a ${S.pace} páginas por hora`);
    shelf(box.querySelector('[data-shelf="tela"]'), r.books);
    shelf(box.querySelector('[data-shelf="meta"]'), S.goal);
    box.querySelectorAll('input[type=range]').forEach(i => {
      i.style.setProperty('--p', ((i.value - i.min) / (i.max - i.min) * 100) + '%');
    });
    box.querySelectorAll('[data-pick]').forEach(g => g.querySelectorAll('button').forEach(b =>
      b.setAttribute('aria-pressed', String(+b.dataset.v === S[g.dataset.pick]))));
  }

  // ——— the two tabs ———
  const tabs = [...box.querySelectorAll('[role=tab]')];
  const show = (tab, focus) => {
    tabs.forEach(t => {
      const on = t === tab;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
      d.getElementById(t.getAttribute('aria-controls')).hidden = !on;
    });
    S.mode = tab.dataset.mode;
    if (focus) tab.focus();
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => { show(t); touched(); });
    t.addEventListener('keydown', e => {
      const k = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
      if (k === undefined) return;
      e.preventDefault();
      show(tabs[(k + tabs.length) % tabs.length], true);
    });
  });
  if (location.hash === '#meta') show(tabs[1]);

  // ——— inputs ———
  box.querySelectorAll('input[data-in]').forEach(i => i.addEventListener('input', () => { S[i.dataset.in] = +i.value; render(); touched(); }));
  box.querySelectorAll('[data-pick]').forEach(g => g.addEventListener('click', e => {
    const b = e.target.closest('button[data-v]');
    if (!b) return;
    S[g.dataset.pick] = +b.dataset.v; render(); touched();
  }));

  // ——— what medir.js hears (it only passes it on after the cookie yes, like every other event) ———
  // books a year in five ranges: the answer in the first sum, the goal in the second.
  const bucket = b => b <= 6 ? '1-6' : b <= 12 ? '7-12' : b <= 24 ? '13-24' : b <= 52 ? '25-52' : '53+';
  const tell = action => {
    const r = sums();
    d.dispatchEvent(new CustomEvent('muro:tool', { detail: {
      tool: 'reading_goal', mode: S.mode, action, result_bucket: bucket(S.mode === 'goal' ? S.goal : r.books) } }));
  };
  // a sum counts once it has been still for a moment, and once per range, so dragging a slider isn't forty events
  const told = new Set();
  let wait = 0;
  function touched() {
    clearTimeout(wait);
    wait = setTimeout(() => {
      const r = sums(), key = S.mode + ':' + bucket(S.mode === 'goal' ? S.goal : r.books);
      if (!told.has(key)) { told.add(key); tell('result'); }
    }, 1500);
  }

  // ——— sharing: an image with the number (for Stories and WhatsApp) and a line of text ———
  const link = () => S.mode === 'goal' ? PAGE + '#meta' : PAGE + 'r/' + S.social + '/';
  const text = () => {
    const r = sums();
    return S.mode === 'goal'
      ? `Para ler ${S.goal} ${plural(S.goal, 'livro', 'livros')} em ${YEAR}, ${plural(r.perDay, 'basta 1 página', 'bastam ' + r.perDay + ' páginas')} por dia. Faça a sua conta: ${link()}`
      : `Se eu lesse ${yours(S.social, true)} por dia nas redes, seriam ${r.books} ${plural(r.books, 'livro', 'livros')} por ano. Faça a sua conta: ${link()}`;
  };
  const SERIF = 'Charter, "Bitstream Charter", "Iowan Old Style", Georgia, serif';
  const SANS = '"Helvetica Neue", Helvetica, Arial, sans-serif';
  const icon = new Promise(res => { const i = new Image(); i.onload = () => res(i); i.onerror = () => res(null); i.crossOrigin = 'anonymous'; i.src = 'https://muroapp.com.br/assets/home/img/icone.webp'; });
  const lines = (g, s, max) => {
    const words = s.split(' '), rows = [];
    let row = '';
    for (const word of words) {
      const t = row ? row + ' ' + word : word;
      if (g.measureText(t).width > max && row) { rows.push(row); row = word; } else row = t;
    }
    return rows.concat(row);
  };
  async function picture() {
    const r = sums();
    const [big, unit, say] = S.mode === 'goal'
      ? [r.perDay, plural(r.perDay, 'página por dia', 'páginas por dia'), `para ler ${S.goal} ${plural(S.goal, 'livro', 'livros')} em ${YEAR}`]
      : [r.books, plural(r.books, 'livro por ano', 'livros por ano'), `lendo ${yours(S.social, true)} por dia nas redes`];
    const c = d.createElement('canvas'); c.width = 1080; c.height = 1920;
    const g = c.getContext('2d');
    g.fillStyle = '#101010'; g.fillRect(0, 0, 1080, 1920);
    const img = await icon;
    if (img) {
      const s = 168, x = 540 - s / 2, y = 300;
      g.save(); g.beginPath();
      if (g.roundRect) { g.roundRect(x, y, s, s, s * .225); g.clip(); }
      g.drawImage(img, x, y, s, s); g.restore();
    }
    g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillStyle = '#eeeeee';
    g.font = `400 ${String(big).length > 2 ? 300 : 380}px ${SERIF}`;
    g.fillText(String(big), 540, 1030);
    g.font = `400 84px ${SERIF}`;
    g.fillText(unit, 540, 1150);
    g.fillStyle = '#9b9b9b'; g.font = `400 46px ${SANS}`;
    lines(g, say, 760).forEach((l, i) => g.fillText(l, 540, 1250 + i * 62));
    g.font = `500 40px ${SANS}`; g.fillStyle = '#eeeeee';
    g.fillText('Faça a sua conta', 540, 1660);
    g.font = `400 40px ${SANS}`; g.fillStyle = '#9b9b9b';
    g.fillText('muroapp.com.br/meta-de-leitura', 540, 1716);
    return new Promise(res => c.toBlob(res, 'image/png'));
  }
  const FILE = 'muro-meta-de-leitura.png';
  const probe = (() => { try { return new File([''], FILE, { type: 'image/png' }); } catch (e) { return null; } })();
  const canShare = !!(navigator.share && probe && navigator.canShare && navigator.canShare({ files: [probe] }));
  // the buttons: on a phone that shares files, the system's own sheet with the picture first; then each network by name
  const row = $('[data-share]');
  const say = (b, label) => { const was = b.dataset.label || b.textContent; b.dataset.label = was; b.textContent = label; setTimeout(() => { b.textContent = was; }, 2400); };
  const save = async () => {
    const blob = await picture();
    const a = d.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = FILE;
    d.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  };
  const native = async () => {
    try { await navigator.share({ files: [new File([await picture()], FILE, { type: 'image/png' })], text: text() }); return true; }
    catch (err) { return !!(err && err.name === 'AbortError'); }
  };
  const B = (act, label) => `<button type="button" data-act="${act}">${label}</button>`;
  row.innerHTML = (canShare ? `<span class="share-main">${B('share', 'Compartilhar com a imagem')}</span>` : '')
    + `<span class="share-nets">${B('stories', 'Stories')}${B('whatsapp', 'WhatsApp')}${B('x', 'X')}${B('threads', 'Threads')}</span><span class="share-link">${B('link', 'Copiar link')}</span>`;
  const open = url => w.open(url, '_blank', 'noopener');
  const copy = async t => { try { await navigator.clipboard.writeText(t); return true; } catch (err) { return false; } };
  row.addEventListener('click', async e => {
    const b = e.target.closest('button[data-act]');
    if (!b) return;
    const act = b.dataset.act, t = text();
    d.dispatchEvent(new CustomEvent('muro:tool', { detail: { tool: 'reading_goal', mode: S.mode, action: 'share_' + act, result_bucket: bucket(S.mode === 'goal' ? S.goal : sums().books) } }));
    if (act === 'link') {
      if (await copy(link())) say(b, 'Link copiado'); else w.prompt('Copie o link:', link());
      return;
    }
    // on a phone every button hands the picture itself to the system sheet, so WhatsApp, Instagram or any app gets the image
    if (canShare && await native()) return;
    // on a computer an app can't be handed a file: the picture is downloaded, the text (with a link whose preview is
    // the same picture) copied, and the network opened with the text in it
    await save();
    await copy(t);
    if (act === 'whatsapp') open('https://web.whatsapp.com/send?text=' + encodeURIComponent(t));
    else if (act === 'x') open('https://x.com/intent/post?text=' + encodeURIComponent(t));
    else if (act === 'threads') open('https://www.threads.net/intent/post?text=' + encodeURIComponent(t));
    say(b, act === 'stories' ? 'Imagem baixada' : 'Imagem baixada e texto copiado');
  });

  // ——— the embed code on the page: copy it in one tap ———
  d.querySelectorAll('[data-copy]').forEach(b => b.addEventListener('click', async () => {
    const code = b.parentNode.querySelector('code').textContent;
    try { await navigator.clipboard.writeText(code); say(b, 'Copiado'); }
    catch (e) { const r = d.createRange(); r.selectNodeContents(b.parentNode.querySelector('code')); getSelection().removeAllRanges(); getSelection().addRange(r); }
  }));

  // ——— inside another site ———
  if (EMBED) {
    // the credit link says which site the visit came from: ?de=<name> in the embed code, or the site's own address
    const clean = v => (v || '').toLowerCase().replace(/^www\./, '').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
    let from = '';
    try { from = new URLSearchParams(location.search).get('de') || new URL(d.referrer).hostname; } catch (e) {}
    const ct = ('blog-' + clean(from)).slice(0, 40).replace(/-+$/, '');
    const credit = $('[data-credit]');
    if (credit) credit.href = PAGE + '?utm_source=blog&utm_medium=blog&utm_campaign=' + ct;
    // and the frame grows to what it holds (meta-de-leitura/embed.js, on the other site, listens)
    if (w.parent !== w) {
      let last = 0;
      const post = () => {
        const h = Math.ceil(d.documentElement.getBoundingClientRect().height);
        if (h !== last) { last = h; w.parent.postMessage({ muro: 'meta-de-leitura', height: h }, '*'); }
      };
      new ResizeObserver(post).observe(d.body);
      post();
    }
  }

  render();
})();
