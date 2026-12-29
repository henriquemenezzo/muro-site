#!/usr/bin/env python3
"""Páginas de parceiro SEM código de oferta (P6, 29/dez/2026): muroapp.com.br/<slug>.
Mesmo visual das páginas de parceiro do gerar.py (o molde é ideiasdaitalia/index.html, já no site), mas sem código:
os botões levam às lojas com a campanha parceiro-<slug> (App Store pt+ct pelo lojas.py; Play com referrer) e a página
convida pro Desafio de janeiro (/desafio-de-leitura/). Quando a Apple e a Play tiverem o código do parceiro,
ele passa pro parceiros.json do app e a página é refeita pelo gerar.py.
Uso: parceiro_desafio.py <raiz do site>   (escreve <slug>/index.html; a prévia sai de previa_parceiro.mjs)"""
import sys, re, os, html
root = sys.argv[1]
PARCEIROS = [
    ('leitoroculto', '@leitor_oculto'), ('carolfachinello', '@carolfachinello'), ('ocaradoslivros', '@ocaradoslivros'),
    ('filosofiaaforismo', '@filosofiaaforismo'), ('reisimao', '@reisimao.livros'), ('bookstagramdatay', '@bookstagramdatay'),
    ('compartilhandoleituras', '@compartilhando.minhas.leituras'), ('oquevailerhoje', '@oquevailerhoje'), ('servinoreads', '@servinoreads'),
]
APP = 'https://apps.apple.com/br/app/id6808436578'
tpl = open(os.path.join(root, 'ideiasdaitalia/index.html')).read()
head = tpl.split('<body>')[0]
style = re.search(r'<style>.*?</style>', head, re.S).group(0)
MARK = re.search(r'<header>.*?</header>', tpl, re.S).group(0)

def page(slug, at):
    ct = f'parceiro-{slug}'
    e = html.escape
    play = f'https://play.google.com/store/apps/details?id=com.riklima.muro.android&amp;referrer=utm_source%3Dparceiro%26utm_medium%3Dcriador%26utm_campaign%3D{ct}'
    t_pt = f'Desafio de janeiro: 31 dias lendo antes do feed, com o {at}'
    t_en = f'The January challenge: 31 days of reading before the feed, with {at}'
    desc = 'Algumas páginas por dia antes de abrir as redes, valendo na Liga de janeiro do Muro. O Muro trava os apps que distraem até você bater a meta do dia.'
    stores = (f'<a class="store" data-ct="{ct}" data-get href="{APP}"><span lang="pt-BR">Baixar na App Store</span><span lang="en">Download on the App Store</span></a>'
              f'<a class="store alt" data-ct="{ct}" href="{play}"><span lang="pt-BR">Baixar no Google Play</span><span lang="en">Get it on Google Play</span></a>')
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(t_pt)} · Muro</title>
<!-- A partner's link without an offer code yet (P6, 29/dez): made by fonte/gerador/parceiro_desafio.py.
     When the partner has Apple and Play codes, add them to the app's parceiros.json and remake it with gerar.py. -->
<meta name="description" content="{e(desc)}">
<!-- For the people the partner sends, not for search. -->
<meta name="robots" content="noindex">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Muro">
<meta property="og:locale" content="pt_BR">
<meta property="og:url" content="https://muroapp.com.br/{slug}">
<meta property="og:title" content="{e(t_pt)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="https://muroapp.com.br/assets/previas/parceiro-{slug}.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="As folhas do logo do Muro ao lado do título “31 dias antes do feed.”">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/muro.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
{style}
<style>.stores{{display:flex;flex-direction:column;align-items:center;gap:12px;margin-top:40px}}.stores .store{{margin:0}}
.store.alt{{background:#2b2b2b;color:#eee}}.more a{{color:inherit}}</style>
</head>
<body>
<div class="page">

  {MARK}

  <main>
    <h1><span lang="pt-BR">31 dias lendo <em>antes do feed.</em></span><span lang="en">31 days of reading <em>before the feed.</em></span></h1>
    <p class="lede"><span lang="pt-BR">Um convite do {e(at)} pro Desafio de janeiro do Muro: algumas páginas por dia antes de abrir as redes, valendo na Liga de janeiro. O Muro trava os apps que distraem até você bater a meta do dia.</span><span lang="en">An invitation from {e(at)} to Muro’s January challenge: a few pages a day before you open social media, counting in the January League. Muro keeps distracting apps locked until you reach the day’s goal.</span></p>

    <div class="stores">{stores}</div>
    <p class="fine"><span lang="pt-BR">Ler é grátis, e a liga também. O bloqueio dos apps faz parte do Premium, com 3 dias grátis, sem cartão.</span><span lang="en">Reading is free, and so is the league. Blocking apps is part of Premium, with 3 free days, no card needed.</span></p>
    <div class="more">
      <p><a href="/desafio-de-leitura/"><span lang="pt-BR">Como funciona o desafio</span><span lang="en">How the challenge works</span></a></p>
    </div>
  </main>

  <footer>
    <a href="/">Muro</a>
    <span><a href="/privacidade.html" lang="pt-BR">Privacidade</a><a href="/privacidade.html#en" lang="en">Privacy</a></span>
  </footer>

</div>
<script>
  // The language chosen on the site, or the browser's; on a phone, only its own store.
  var root = document.documentElement;
  var saved = null; try {{ saved = localStorage.getItem('muro.lang'); }} catch (e) {{}}
  root.lang = saved || (/^pt/i.test(navigator.language || '') ? 'pt-BR' : 'en');
  var ua = navigator.userAgent || '';
  var ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var s = document.querySelectorAll('.stores .store');
  if (ios) s[1].remove(); else if (/Android/.test(ua)) s[0].remove();
  if (root.lang === 'en') {{
    document.title = {repr(t_en)} + ' \\u00b7 Muro';
    var g = document.querySelector('[data-get]'); if (g) g.href = g.href.replace('/br/app/', '/us/app/');
    document.querySelector('.more a').href = '/en/reading-challenge/';
  }}
</script>
</body>
</html>
'''

for slug, at in PARCEIROS:
    os.makedirs(os.path.join(root, slug), exist_ok=True)
    open(os.path.join(root, slug, 'index.html'), 'w').write(page(slug, at))
    print(slug)
