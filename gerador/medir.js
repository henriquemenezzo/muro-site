// Muro · what the site measures. Written to /assets/site/medir.js by fonte/lojas.py, from fonte/config.py: edit there.
// Everything runs in its own scope: no name here can clash with one an app's built-in browser adds to the page.
(() => {
  const GTM = '%GTM%', PT = '%PT%';
  const w = window, d = document, root = d.documentElement;
  // Cloudflare Web Analytics: visits and where they came from (Google, ChatGPT, Perplexity…), with no cookies and nothing per person
  try { if (location.hostname === 'muroapp.com.br') { const cf = d.createElement('script'); cf.defer = true; cf.src = 'https://static.cloudflareinsights.com/beacon.min.js';
    cf.setAttribute('data-cf-beacon', '{"token": "c0cc94cc85ee43bcbd57cdb216f5f5c7"}'); d.head.appendChild(cf); } } catch (e) {}
  const dl = w.dataLayer = w.dataLayer || [];
  function gtag() { dl.push(arguments); }
  // Google's consent mode: every kind of storage stays off until the reader says yes.
  gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'denied', wait_for_update: 500 });

  // The campaign this visit came with (?utm_source=…&utm_campaign=…). Only these labels, never who the person is,
  // and only while this tab stays open, so a second page of the site still passes it on.
  const clean = v => (v || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40);
  let from = null;
  try {
    const q = new URLSearchParams(location.search);
    if (q.get('utm_source') || q.get('utm_campaign')) {
      from = { source: clean(q.get('utm_source')), medium: clean(q.get('utm_medium')), campaign: clean(q.get('utm_campaign')) };
      sessionStorage.setItem('muro.from', JSON.stringify(from));
    } else from = JSON.parse(sessionStorage.getItem('muro.from') || 'null');
  } catch (e) {}

  // utm_medium by the first word of the campaign, when the link didn't say (growth/METRICS.md §4; the same table as fonte/lojas.py)
  const MEDIUM = { site: 'web', parceiro: 'criador', instagram: 'social', tiktok: 'social', threads: 'social', linkedin: 'social',
    youtube: 'social', imprensa: 'imprensa', diretorio: 'diretorio', anuncio: 'pago' };
  const platform = a => a.hostname === 'apps.apple.com' ? 'ios' : a.hostname === 'play.google.com' ? 'android' : '';

  // Each store button already carries its own place (data-ct, e.g. site-home-topo) in the link.
  // A visit that came with a campaign passes that one on instead: the App Store has room for one value (ct),
  // so it takes the campaign; Google Play keeps the button in utm_content.
  if (from && (from.campaign || from.source)) {
    const ct = from.campaign || from.source;
    d.querySelectorAll('a[data-ct]').forEach(a => {
      try {
        const u = new URL(a.href), p = platform(a);
        if (p === 'ios' && PT) { u.searchParams.set('pt', PT); u.searchParams.set('ct', ct); u.searchParams.set('mt', '8'); }
        if (p === 'android') u.searchParams.set('referrer', new URLSearchParams({
          utm_source: from.source || ct.split('-')[0], utm_medium: from.medium || MEDIUM[from.source || ct.split('-')[0]] || 'web', utm_campaign: ct, utm_content: a.dataset.ct }).toString());
        a.href = u.toString();
      } catch (e) {}
    });
  }

  // The two events every ad network counts. They never leave the page by themselves: until the yes they wait here,
  // and they go into dataLayer only after the consent update, so every tag reads them with consent already given.
  const pending = [];
  const emit = e => { if (w.__muroTags || !GTM) dl.push(e); else pending.push(e); };
  const base = () => ({ page_path: location.pathname, page_lang: root.lang || '', utm_source: from ? from.source : '', utm_campaign: from ? from.campaign : '' });
  emit(Object.assign({ event: 'Site Page Viewed' }, base()));
  d.addEventListener('click', e => {
    const a = e.target.closest && e.target.closest('a[href]');
    const p = a && platform(a);
    if (p) emit(Object.assign({ event: 'Site Store Clicked', platform: p, place: a.dataset.ct || '' }, base()));
  }, true);
  // A tool on the page (the reading calculator, /assets/site/meta.js) says which sum was done and a range of the answer.
  // Never the numbers typed in.
  d.addEventListener('muro:tool', e => {
    const t = e.detail || {};
    emit(Object.assign({ event: 'Site Tool Used', tool: t.tool || '', mode: t.mode || '', action: t.action || 'result', result_bucket: t.result_bucket || '' }, base()));
  });

  if (!GTM) return;

  // ——— Cookie notice: only exists once Tag Manager does ———
  const KEY = 'muro.cookies', YEAR = 365 * 864e5;
  let saved = null;
  try { saved = (localStorage.getItem(KEY) || '').split(' '); } catch (e) {}
  const answer = saved && saved[0] && Date.now() - Date.parse(saved[1]) < YEAR ? saved[0] : '';
  const pt = !/^en/i.test(root.lang || '');
  const T = pt
    ? { q: 'Aceita cookies de medição?', body: 'Eles contam ao Google, à Meta e a outras redes de anúncio que você chegou por elas. Sem o seu sim, nada é medido.', more: 'Como usamos', href: '/privacidade.html#pt-o-site-e-os-cookies', no: 'Recusar', yes: 'Aceitar' }
    : { q: 'Allow measurement cookies?', body: 'They tell Google, Meta and other ad networks that you came through them. Without your yes, nothing is measured.', more: 'How we use them', href: '/privacidade.html#en-the-website-and-cookies', no: 'Decline', yes: 'Accept' };

  const load = () => {
    if (w.__muroTags) return;
    w.__muroTags = 1;
    gtag('consent', 'update', { ad_storage: 'granted', ad_user_data: 'granted', ad_personalization: 'granted', analytics_storage: 'granted' });
    dl.push({ 'gtm.start': Date.now(), event: 'gtm.js' });
    const s = d.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtm.js?id=' + GTM;
    d.head.appendChild(s);
    pending.splice(0).forEach(e => dl.push(e));
  };
  // A "no" after a "yes": each pixel is told with its own consent command (the ChatGPT one clears its cookies itself),
  // the ad cookies left are deleted, and the page reloads without Tag Manager.
  const forget = () => {
    try { if (w.oaiq) w.oaiq('consent', false); } catch (e) {}
    try { if (w.fbq) w.fbq('consent', 'revoke'); } catch (e) {}
    try { if (w.pintrk) w.pintrk('setconsent', false); } catch (e) {}
    try { if (w.ttq && w.ttq.revokeConsent) w.ttq.revokeConsent(); } catch (e) {}
    d.cookie.split(';').map(c => c.split('=')[0].trim()).filter(n => /^(_ga|_gid|_gcl|_fbp|_fbc|_ttp|_tt_|_uet|_pin|_epik|_rdt|_scid|__opp|__obr|__oai|oai)/.test(n))
      .forEach(n => { for (const dom of ['', '; domain=' + location.hostname, '; domain=.' + location.hostname.replace(/^www\./, '')]) d.cookie = n + '=; Max-Age=0; path=/' + dom; });
  };
  const choose = v => {
    try { localStorage.setItem(KEY, v + ' ' + new Date().toISOString().slice(0, 10)); } catch (e) {}
    if (v === 'sim') load();
    else if (w.__muroTags) { forget(); location.reload(); }
  };

  let box = null;
  const show = () => {
    if (box) { box.hidden = false; box.querySelector('button').focus(); return; }
    const css = d.createElement('style');
    css.textContent =
      '.muro-cookies{position:fixed;z-index:2147483000;left:max(16px,env(safe-area-inset-left,0px));right:max(16px,env(safe-area-inset-right,0px));bottom:calc(16px + env(safe-area-inset-bottom,0px));' +
      'max-width:400px;margin:0 auto;box-sizing:border-box;padding:16px;border-radius:20px;background:#1c1c1c;color:#eeeeee;' +
      'font:14px/1.45 "Helvetica Neue",Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased;box-shadow:0 12px 40px rgba(0,0,0,.32);' +
      'transition:opacity .3s ease,transform .3s ease}' +
      '.muro-cookies[data-in]{opacity:0;transform:translateY(12px)}' +
      '@media (min-width:861px){.muro-cookies{left:max(24px,env(safe-area-inset-left,0px));right:auto;margin:0}}' +
      '.muro-cookies p{margin:0 0 14px;text-wrap:pretty}.muro-cookies b{font-weight:500;display:block;margin-bottom:2px}' +
      '.muro-cookies a{color:#eeeeee;text-underline-offset:3px}' +
      '.muro-cookies div{display:grid;grid-template-columns:1fr 1fr;gap:8px}' +
      '.muro-cookies button{min-height:44px;padding:10px 12px;border:0;border-radius:999px;font:500 15px/1.2 "Helvetica Neue",Helvetica,Arial,sans-serif;cursor:pointer;background:#2e2e2e;color:#eeeeee}' +
      '.muro-cookies button[data-v="sim"]{background:#eeeeee;color:#101010}' +
      '.muro-cookies button:focus-visible,.muro-cookies a:focus-visible{outline:2px solid #eeeeee;outline-offset:2px}' +
      '@media (prefers-reduced-motion:reduce){.muro-cookies{transition:none}}';
    d.head.appendChild(css);
    box = d.createElement('section');
    box.className = 'muro-cookies';
    box.setAttribute('aria-label', 'Cookies');
    box.setAttribute('data-in', '');
    box.innerHTML = '<p><b></b><span></span> <a></a></p><div><button type="button" data-v="nao"></button><button type="button" data-v="sim"></button></div>';
    box.querySelector('b').textContent = T.q;
    box.querySelector('span').textContent = T.body;
    const link = box.querySelector('a'); link.textContent = T.more; link.href = T.href;
    box.querySelector('[data-v="nao"]').textContent = T.no;
    box.querySelector('[data-v="sim"]').textContent = T.yes;
    box.addEventListener('click', e => {
      const b = e.target.closest('button[data-v]');
      if (!b) return;
      box.hidden = true;
      choose(b.dataset.v);
    });
    d.body.appendChild(box);
    requestAnimationFrame(() => requestAnimationFrame(() => box.removeAttribute('data-in')));
  };

  // A "Cookies" link at the end of the footer, to change the answer later.
  const footer = () => {
    const nav = d.querySelector('footer nav') || d.querySelector('footer span:last-child') || d.querySelector('footer');
    if (!nav || nav.querySelector('[data-cookies]')) return;
    const a = d.createElement('a');
    a.href = '#cookies'; a.textContent = 'Cookies'; a.setAttribute('data-cookies', '');
    a.addEventListener('click', e => { e.preventDefault(); show(); });
    nav.appendChild(a);
  };

  const start = () => {
    footer();
    if (answer === 'sim') load();
    // The notice never comes over the home's opening: it waits for it to end, then a moment more, or the first scroll.
    else if (!answer) {
      let t = 0;
      const go = () => { clearTimeout(t); removeEventListener('scroll', go); show(); };
      const calm = () => { t = setTimeout(go, 900); addEventListener('scroll', go, { once: true, passive: true }); };
      if (!root.classList.contains('splashing')) calm();
      else new MutationObserver((r, o) => { if (!root.classList.contains('splashing')) { o.disconnect(); calm(); } })
        .observe(root, { attributes: true, attributeFilter: ['class'] });
    }
  };
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', start); else start();
})();
