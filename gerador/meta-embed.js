// Muro · the reading calculator inside another site. Served as /meta-de-leitura/embed.js; written by fonte/paginas.py.
// The frame (<iframe data-muro …>) says how tall it is, and this makes it that tall. Nothing else: no cookie, no tracking.
(() => {
  addEventListener('message', e => {
    const m = e.data;
    if (!m || m.muro !== 'meta-de-leitura') return;
    document.querySelectorAll('iframe[data-muro]').forEach(f => {
      if (f.contentWindow !== e.source) return;
      try { if (new URL(f.src, location.href).origin !== e.origin) return; } catch (err) { return; }
      f.style.height = Math.min(Math.max(Math.round(+m.height) || 0, 320), 2400) + 'px';
    });
  });
})();
