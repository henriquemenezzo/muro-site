#!/usr/bin/env python3
"""Páginas do turno da noite (6/dez), no visual das páginas legais (noite + papel), RASCUNHO (noindex):
/android/, /en/android/, /imprensa/, /en/press/.  Uso: paginas_noite.py <raiz do site>
O CSS base vem do <style> do termos.html da própria raiz, pra ficar igual às legais."""
import re, sys, pathlib, html
root = pathlib.Path(sys.argv[1])
SITE = 'https://muroapp.com.br'
base_css = re.search(r'<style>(.*?)</style>', (root / 'termos.html').read_text(), re.S).group(1)
# só o que a página não usa (índice lateral) fica de fora; o resto é igual
base_css = base_css.replace('display:grid;grid-template-columns:minmax(0,4fr) minmax(0,7fr);column-gap:clamp(32px,5vw,72px);align-items:start', 'display:block')

EXTRA = r"""
  .text{margin:0 auto}
  .sub{max-width:30em;margin:clamp(14px,1.2vw,28px) auto 0;color:var(--light-soft);font-size:clamp(16px,1.15vw,26px);line-height:1.45;text-wrap:balance}
  /* the stores, as on the home */
  .stores{display:inline-grid;grid-template-columns:1fr 1fr;gap:clamp(10px,.7vw,16px);margin-top:clamp(28px,2.4vw,56px)}
  .stores.one{grid-template-columns:1fr}
  .store{display:flex;align-items:center;justify-content:center;gap:.62em;padding:.56em 1.25em .56em 1em;border-radius:999px;white-space:nowrap;
       background:var(--light);color:var(--night);text-decoration:none;font-size:clamp(16px,1.1vw,26px);transition:background .2s}
  .store:hover{background:#fff}
  .store:focus-visible{outline:2px solid var(--light);outline-offset:3px}
  .store svg{width:1.32em;height:1.32em;flex:none;fill:currentColor}
  .store span{display:flex;flex-direction:column;align-items:flex-start;text-align:left}
  .store small{font-size:.66em;line-height:1.15;color:#4a4a4a}
  .store b{font-size:1em;line-height:1.15;font-weight:500;letter-spacing:-.01em}
  .store.alt{background:#2b2b2b;color:var(--light)}
  .store.alt:hover{background:#333}
  .store.alt small{color:#9b9b9b}
  .other{margin:16px 0 0;color:var(--light-soft);font-size:clamp(14px,1vw,22px)}
  .other a{color:var(--light);text-underline-offset:.22em}
  /* the store's own pictures, raw, in a row that slides on a phone */
  .shots{display:flex;gap:clamp(12px,1.2vw,24px);max-width:calc(var(--maxw) - 48px);margin:0 auto;padding:0 var(--side) clamp(48px,4vw,96px);
       overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;justify-content:center}
  .shots::-webkit-scrollbar{display:none}
  .shots img,.shots a{flex:1 1 0;min-width:0;max-width:330px}
  .shots img{width:100%;height:auto;border-radius:clamp(14px,1.2vw,24px);scroll-snap-align:center;background:#111}
  .paper .shots{padding-top:clamp(48px,4vw,96px)}
  @media (max-width:860px){.shots{justify-content:flex-start;padding-left:24px;padding-right:24px}.shots img,.shots a{flex:none;width:62vw;max-width:none}}
  /* the facts: label and value, one per line */
  .facts{margin:0 0 1em;display:grid;grid-template-columns:minmax(8em,auto) 1fr;gap:.55em 1.4em}
  .facts dt{color:var(--ink-soft)}
  .facts dd{margin:0}
  @media (max-width:520px){.facts{grid-template-columns:1fr;gap:.1em}.facts dd{margin-bottom:.7em}}
  /* downloads: quiet pills on the paper */
  .dl{display:flex;flex-wrap:wrap;gap:10px;margin:.4em 0 1.2em}
  .dl a{display:inline-flex;align-items:center;gap:.5em;padding:.5em 1em;border-radius:999px;background:#e7e7e7;color:var(--ink);text-decoration:none;font-size:.9em}
  .dl a:hover{background:#dcdcdc}
  .dl a:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
  .logos{margin:.6em 0 1em}.logos img{width:120px;height:120px}
  .logos figure{margin:0;display:flex;flex-direction:column;gap:8px;font-size:.8em;color:var(--ink-soft)}
  .logos .tile{width:120px;height:120px;border-radius:24px;display:grid;place-items:center}
  .logos .tile img{width:84px;height:84px}
  .quote{margin:1.2em 0;padding:0 0 0 1em;border-left:2px solid #d6d6d6;font-family:var(--serif);font-size:1.08em}
  .text .lede + p{margin-top:1.1em}
  .steps{counter-reset:s;list-style:none;padding:0 !important}
  .steps li{counter-increment:s;position:relative;padding-left:2.2em !important;margin-bottom:1em !important}
  .steps li::before{content:counter(s);position:absolute;left:0;top:.05em;width:1.5em;height:1.5em;border-radius:50%;background:#e4e4e4;
       font-size:.85em;display:grid;place-items:center;color:var(--ink)}
  .pitch{display:grid;grid-template-columns:1fr 1fr;gap:1.4em;margin:.4em 0 1em}
  .pitch div{background:#ebebeb;border-radius:18px;padding:1.1em 1.2em}
  .pitch h3{margin:0 0 .5em;font:400 1.12em/1.2 var(--serif)}
  .pitch ul{margin:0}
  @media (max-width:640px){.pitch{grid-template-columns:1fr}}
  .form{display:grid;gap:.7em;margin:.6em 0 1em;max-width:30em}
  .form label{display:grid;gap:.25em;font-size:.85em;color:var(--ink-soft)}
  .form input,.form textarea{font:inherit;font-size:1rem;color:var(--ink);background:#fff;border:0;border-radius:12px;padding:.7em .9em;box-shadow:inset 0 0 0 1px #dedede}
  .form input:focus-visible,.form textarea:focus-visible{outline:2px solid var(--ink);outline-offset:1px}
  .form button{justify-self:start;font:inherit;font-size:.95em;border:0;border-radius:999px;padding:.7em 1.3em;background:var(--ink);color:#fff;cursor:pointer}
  .form button:focus-visible{outline:2px solid var(--ink);outline-offset:3px}
  .copy{all:unset;cursor:pointer;font-size:.8em;color:var(--ink-soft);margin-left:.6em}
  .copy:hover{color:var(--ink)}
  .copy:focus-visible{outline:2px solid var(--ink);outline-offset:2px;border-radius:3px}
"""

APPLE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.152 6.896c-.948 0-2.415-1.078-3.96-1.04-2.04.027-3.91 1.183-4.961 3.014-2.117 3.675-.546 9.103 1.519 12.09 1.013 1.454 2.208 3.09 3.792 3.039 1.52-.065 2.09-.987 3.935-.987 1.831 0 2.35.987 3.96.948 1.637-.026 2.676-1.48 3.676-2.948 1.156-1.688 1.636-3.325 1.662-3.415-.039-.013-3.182-1.221-3.22-4.857-.026-3.04 2.48-4.494 2.597-4.559-1.429-2.09-3.623-2.324-4.39-2.376-2-.156-3.675 1.09-4.61 1.09zM15.53 3.83c.843-1.012 1.4-2.427 1.245-3.83-1.207.052-2.662.805-3.532 1.818-.78.896-1.454 2.338-1.273 3.714 1.338.104 2.715-.688 3.559-1.701"/></svg>'
PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#4285F4" d="M1.337.924a1.486 1.486 0 0 0-.112.568v21.017c0 .217.045.419.124.6l11.155-11.087L1.337.924z"/><path fill="#34A853" d="M13.544 10.989l3.258-3.238L3.45.195a1.466 1.466 0 0 0-.946-.179l11.04 10.973z"/><path fill="#FBBC04" d="M22.018 13.298l-3.919 2.218-3.515-3.493 3.543-3.521 3.891 2.202a1.49 1.49 0 0 1 0 2.594z"/><path fill="#EA4335" d="M13.544 13.056l-11 10.933c.298.036.612-.016.906-.183l13.324-7.54-3.23-3.21z"/></svg>'
APP_STORE = 'https://apps.apple.com/br/app/id6808436578'
def play_url(ct): return f'https://play.google.com/store/apps/details?id=com.riklima.muro.android&amp;referrer=utm_source%3Dsite%26utm_medium%3Dweb%26utm_campaign%3D{ct}'
def b_play(ct, lang, alt=False):
    s = ('Disponível no', 'Google Play') if lang == 'pt' else ('Get it on', 'Google Play')
    return f'<a class="store{" alt" if alt else ""}" data-ct="{ct}" href="{play_url(ct)}">{PLAY}<span><small>{s[0]}</small><b>{s[1]}</b></span></a>'
def b_apple(ct, lang, alt=False):
    s = ('Baixar na', 'App Store') if lang == 'pt' else ('Download on the', 'App Store')
    return f'<a class="store{" alt" if alt else ""}" data-ct="{ct}" href="{APP_STORE}">{APPLE}<span><small>{s[0]}</small><b>{s[1]}</b></span></a>'

FOOT = {
  'pt': [('/blog/', 'Blog'), ('/privacidade.html', 'Privacidade'), ('/termos.html', 'Termos de Uso'), ('/imprensa/', 'Imprensa'), ('/criadores/', 'Criadores')],
  'en': [('/en/blog/', 'Blog'), ('/privacidade.html#en', 'Privacy'), ('/termos.html#en', 'Terms'), ('/en/press/', 'Press'), ('/en/creators/', 'Creators')],
}

def page(*, path, lang, pair, title, desc, h1, sub, hero_extra, body, ld=None, og='site.png', og_alt=''):
    url = SITE + path; L = 'pt-BR' if lang == 'pt' else 'en'
    pt_url, en_url = (url, SITE + pair) if lang == 'pt' else (SITE + pair, url)
    foot = '\n      '.join(f'<a href="{h}"{" aria-current=\"page\"" if h == path else ""}>{t}</a>' for h, t in FOOT[lang])
    other = f'<a href="{pair}" hreflang="{"en" if lang == "pt" else "pt-BR"}">{"English" if lang == "pt" else "Português"}</a>'
    ldj = f'<script type="application/ld+json">{ld}</script>\n' if ld else ''
    return f"""<!doctype html>
<html lang="{L}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="pt-BR" href="{pt_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="x-default" href="{pt_url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Muro">
<meta property="og:locale" content="{"pt_BR" if lang == "pt" else "en_US"}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{html.escape(title.removesuffix(" · Muro") if len(title) > 40 else title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{SITE}/assets/previas/{og}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:alt" content="{html.escape(og_alt)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#101010">
<link rel="icon" href="/assets/muro.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
{ldj}<style>{base_css}{EXTRA}</style>
<script src="/assets/site/medir.js" defer></script>
</head>
<body>
<header class="bar">
  <a class="brand" href="{"/" if lang == "pt" else "/en/"}"><span class="appicon"><img src="/assets/home/img/icone.webp" alt="" width="256" height="256"></span><span class="sr">{"Voltar ao Muro" if lang == "pt" else "Back to Muro"}</span></a>
</header>
<main>
  <div class="head">
    <h1>{h1}</h1>
    <p class="sub">{sub}</p>
    {hero_extra}
  </div>
  <div class="paper">
{body}
  </div>
</main>
<footer>
  <div>
    <span translate="no">Muro</span>
    <nav aria-label="{"Rodapé" if lang == "pt" else "Footer"}">
      {foot}
      {other}
    </nav>
  </div>
</footer>
<script>
{{ // the partner form: nothing is sent from the page; it opens an e-mail, filled in, to send from the person's own mail
  const f = document.querySelector('[data-form]');
  if (f) f.addEventListener('submit', e => {{
    e.preventDefault(); const d = new FormData(f), en = document.documentElement.lang === 'en';
    const body = [...d.entries()].map(([k, v]) => k + ': ' + v).join('\\n');
    location.href = 'mailto:' + f.dataset.form + '?subject=' + encodeURIComponent((en ? 'Muro partnership: ' : 'Parceria Muro: ') + (d.get(en ? 'Profile' : 'Perfil') || '')) + '&body=' + encodeURIComponent(body);
  }});
}}
{{ // "Copiar": copies the text of the block it sits in (press texts)
  document.querySelectorAll('[data-copy]').forEach(b => b.addEventListener('click', async () => {{
    const t = document.getElementById(b.dataset.copy).innerText.trim();
    try {{ await navigator.clipboard.writeText(t); const o = b.textContent; b.textContent = b.dataset.done; setTimeout(() => b.textContent = o, 1600); }} catch (e) {{}}
  }}));
}}
</script>
</body>
</html>
"""

def shots(lang, alts):
    ims = ''.join(f'<img src="/assets/site/android/{lang}-{n}.webp" alt="{html.escape(a)}" width="656" height="1311" loading="lazy" decoding="async">' for n, a in alts)
    return f'    <div class="shots">{ims}</div>'

# ---------------------------------------------------------------- /android/
ANDROID_PT = page(
  path='/android/', lang='pt', pair='/en/android/', og='android.png', og_alt='As folhas do logo do Muro ao lado do título “Muro no Android.”',
  title='Muro para Android: bloqueie o Instagram até ler · Muro',
  desc='O Muro no Android bloqueia o Instagram, o TikTok e os apps que você escolher até você ler as páginas do dia. Grátis no Google Play.',
  h1='<em>Muro</em> no Android',
  sub='Bloqueie o Instagram, o TikTok e o que mais te distrai até ler as páginas do dia.',
  hero_extra=f'<div class="stores one">{b_play("site-android-topo", "pt")}</div>\n    <p class="other">Tem iPhone? <a data-ct="site-android-topo" href="{APP_STORE}">Baixe na App Store</a></p>',
  body=shots('pt', [(2, 'Bloqueie os apps que te viciam: Instagram, TikTok, YouTube e X com cadeado'), (1, 'Leia mais, role menos: um livro aberto no Muro'), (5, 'Grife, anote e guarde o que importa'), (7, 'Uma liga de leitores, todo mês')]) + """
    <div class="doc"><div class="text">
      <p class="lede">É o mesmo Muro do iPhone: você escolhe os apps que te puxam pro celular e quantas páginas quer ler por dia. Até ler, eles ficam fechados. Leu, abriu.</p>

      <h2>Como o bloqueio funciona no Android</h2>
      <p>No Android não existe um Tempo de Uso como o da Apple, então o <span translate="no">Muro</span> pede quatro permissões do próprio sistema e explica cada uma antes de abrir a tela de ajustes:</p>
      <ul>
        <li><strong>Acesso ao uso</strong>, pra saber qual app veio pra frente. Nunca o que acontece dentro dele.</li>
        <li><strong>Sobrepor a outros apps</strong>, pra mostrar a tela do <span translate="no">Muro</span> por cima do app que está esperando a sua leitura.</li>
        <li><strong>Notificações</strong>, porque o Android exige um aviso fixo enquanto o Foco está ligado. Ele mostra quantas páginas faltam.</li>
        <li><strong>Sempre ativo</strong>, fora da economia de bateria, pra o Android não fechar o Foco durante a noite.</li>
      </ul>
      <p>A lista dos apps que você escolheu fica só no seu celular. Não vai pra sua conta nem pro servidor.</p>

      <h2>Xiaomi, Redmi, POCO e Samsung</h2>
      <p>Alguns celulares fecham apps por conta própria pra economizar bateria. Nos Xiaomi, Redmi e POCO, o <span translate="no">Muro</span> também pede pra entrar no <strong>Início automático</strong>. Sem isso, o bloqueio pode sumir de um dia pro outro. Nos Samsung, confira em Configurações › Bateria que o <span translate="no">Muro</span> não está em <strong>Apps em suspensão</strong>. Se o bloqueio parar, abra o <span translate="no">Muro</span> uma vez e ele volta a segurar os apps.</p>

      <h2>iPhone e Android na mesma conta</h2>
      <p>Com uma conta, seus livros, notas, grifos e a sua ofensiva vão junto quando você troca de celular, de iPhone pra Android ou o contrário. Entre com o e-mail ou com o Google.</p>

      <h2>Quanto custa</h2>
      <p>Ler é grátis. O bloqueio dos apps faz parte do Premium: R$ 24,90 por mês ou R$ 149,90 por ano, pago pelo Google Play. Você ganha 3 dias de Foco sem precisar de cartão e, depois, mais 7 dias grátis pela loja. Cancela quando quiser no próprio Google Play.</p>

      <h2>Perguntas</h2>
      <p><strong>Funciona no meu celular?</strong><br>Funciona do Android 8 em diante.</p>
      <p><strong>O <span translate="no">Muro</span> vê o que eu faço nos apps?</strong><br>Não. Ele só sabe qual app está aberto na tela, pra saber se é um dos que você bloqueou.</p>
      <p><strong>E se eu precisar de um app antes de ler?</strong><br>Na tela do <span translate="no">Muro</span>, peça uma pausa de 15, 30 ou 60 minutos. Você não perde a ofensiva.</p>
      <p><strong>Quais livros eu consigo ler?</strong><br>Seis clássicos já vêm de graça no app, e você abre os seus em PDF ou EPUB.</p>
      <p class="soft">Os detalhes de cada permissão estão na <a href="/privacidade.html#pt-foco-no-android">Política de Privacidade</a>.</p>
    </div></div>
""",
)

ANDROID_EN = page(
  path='/en/android/', lang='en', pair='/android/', og='android-en.png', og_alt='The leaves of the Muro logo beside the title “Muro on Android.”',
  title='Muro for Android: block Instagram until you read · Muro',
  desc='Muro for Android blocks Instagram, TikTok and the apps you choose until you read your pages for the day. Free on Google Play.',
  h1='<em>Muro</em> on Android',
  sub='Block Instagram, TikTok and whatever else pulls you in until you read your pages for the day.',
  hero_extra=f'<div class="stores one">{b_play("site-android-topo", "en")}</div>\n    <p class="other">On iPhone? <a data-ct="site-android-topo" href="{APP_STORE}">Download it on the App Store</a></p>',
  body=shots('en', [(2, 'Block the apps that hook you: Instagram, TikTok, YouTube and X locked'), (1, 'Read more, scroll less: a book open in Muro'), (5, 'Highlight, note and save what matters'), (7, 'A league of readers, every month')]) + """
    <div class="doc"><div class="text">
      <p class="lede">It's the same Muro as on iPhone: you pick the apps that pull you in and how many pages you want to read a day. Until you read, they stay closed. Read, and they're back.</p>

      <h2>How blocking works on Android</h2>
      <p>Android has no Screen Time like Apple's, so <span translate="no">Muro</span> asks for four of the system's own permissions, and explains each one before opening the settings screen:</p>
      <ul>
        <li><strong>Usage access</strong>, to know which app came to the front. Never what happens inside it.</li>
        <li><strong>Display over other apps</strong>, to show <span translate="no">Muro</span>'s screen over an app that stays locked until you read.</li>
        <li><strong>Notifications</strong>, because Android requires a persistent notification while Focus is on. It shows how many pages are left.</li>
        <li><strong>Always on</strong>, outside battery optimization, so Android doesn't close Focus overnight.</li>
      </ul>
      <p>The list of apps you chose stays on your phone. It never goes to your account or to the server.</p>

      <h2>Xiaomi, Redmi, POCO and Samsung</h2>
      <p>Some phones close apps on their own to save battery. On Xiaomi, Redmi and POCO, <span translate="no">Muro</span> also asks to be added to <strong>Autostart</strong>. Without it, blocking can stop from one day to the next. On Samsung, check in Settings › Battery that <span translate="no">Muro</span> isn't in <strong>Sleeping apps</strong>. If blocking stops, open <span translate="no">Muro</span> once and it holds the apps again.</p>

      <h2>iPhone and Android, one account</h2>
      <p>With an account, your books, notes, highlights and streak come along when you switch phones, from iPhone to Android or the other way around. Sign in with your e-mail or with Google.</p>

      <h2>What it costs</h2>
      <p>Reading is free. Blocking apps is part of Premium, a monthly or yearly subscription through Google Play, with the price shown in the app before you buy. You get 3 days of Focus without a card and, when the store offers one, a free week after that. Cancel any time in Google Play.</p>

      <h2>Questions</h2>
      <p><strong>Will it work on my phone?</strong><br>It works on Android 8 and later.</p>
      <p><strong>Does <span translate="no">Muro</span> see what I do in my apps?</strong><br>No. It only knows which app is on the screen, to tell whether it's one you blocked.</p>
      <p><strong>What if I need an app before reading?</strong><br>On <span translate="no">Muro</span>'s screen, ask for a 15, 30 or 60-minute break. You keep your streak.</p>
      <p><strong>What can I read?</strong><br>Your own books, in PDF or EPUB.</p>
      <p class="soft">Each permission is explained in the <a href="/privacidade.html#en">Privacy Policy</a>.</p>
    </div></div>
""",
)

# ---------------------------------------------------------------- /imprensa/
def press(lang):
    pt = lang == 'pt'
    T = (lambda a, b: a if pt else b)
    short_id, long_id = f'{lang}-curto', f'{lang}-longo'
    copy_btn = lambda i: f'<button class="copy" type="button" data-copy="{i}" data-done="{T("Copiado", "Copied")}">{T("Copiar", "Copy")}</button>'
    body = f"""    <div class="doc"><div class="text">
      <p class="lede">{T('Tudo pra escrever sobre o <span translate="no">Muro</span>: o que ele é, números, logo e as telas exatas da loja, sem montagem. Use à vontade.',
                        'Everything to write about <span translate="no">Muro</span>: what it is, the facts, the logo and the exact store screenshots, unedited. Use them freely.')}</p>

      <h2>{T('Em uma frase', 'In one sentence')}{copy_btn(short_id)}</h2>
      <p id="{short_id}">{T('O Muro é um app brasileiro de leitura que bloqueia o Instagram, o TikTok e outros apps até a pessoa ler as páginas do dia.',
                           'Muro is a Brazilian reading app that blocks Instagram, TikTok and other apps until you read your pages for the day.')}</p>

      <h2>{T('Em um parágrafo', 'In a paragraph')}{copy_btn(long_id)}</h2>
      <div id="{long_id}">
      <p>{T('O Muro troca rede social por leitura. A pessoa escolhe os apps que mais a distraem e uma meta de páginas por dia; até cumprir a meta, esses apps ficam bloqueados. Cada página só conta se ficar na tela o tempo de ser lida. No app, dá pra ler PDFs e EPUBs próprios ou clássicos grátis, grifar, anotar e revisar o que leu, manter uma ofensiva de dias seguidos e disputar uma liga mensal com outros leitores. Ler é grátis; o bloqueio faz parte do Premium. O Muro foi criado pelo designer Henrique Lima e está na App Store e no Google Play.',
            'Muro swaps social media for reading. You choose the apps that distract you most and a daily page goal; until you reach it, those apps stay blocked. A page only counts if it stays on screen long enough to be read. In the app you can read your own PDFs and EPUBs, highlight, take notes and review what you read, keep a daily streak and compete in a monthly league with other readers. Reading is free; blocking is part of Premium. Muro was created by designer Henrique Lima, in Brazil, and is on the App Store and Google Play.')}</p>
      </div>

      <h2>{T('Fatos', 'Facts')}</h2>
      <dl class="facts">
        <dt>{T('Nome', 'Name')}</dt><dd><span translate="no">Muro</span> ({T('na loja: “Muro: Hábito de Leitura”', 'on the stores: “Muro: Reading Habit”')})</dd>
        <dt>{T('Criador', 'Founder')}</dt><dd>Henrique Lima, designer</dd>
        <dt>{T('Lançamento', 'Launch')}</dt><dd>{T('iPhone em novembro de 2026; Android em 27 de novembro de 2026', 'iPhone in November 2026; Android on November 27, 2026')}</dd>
        <dt>{T('Plataformas', 'Platforms')}</dt><dd>iPhone (App Store), Android (Google Play)</dd>
        <dt>{T('Idiomas', 'Languages')}</dt><dd>{T('Português e inglês', 'Portuguese and English')}</dd>
        <dt>{T('Preço', 'Price')}</dt><dd>{T('Grátis pra ler. Premium (bloqueio dos apps): R$ 24,90 por mês ou R$ 149,90 por ano no Brasil', 'Free to read. Premium (app blocking): monthly or yearly subscription, price shown in the store')}</dd>
        <dt>{T('Privacidade', 'Privacy')}</dt><dd>{T('No iPhone, o bloqueio usa o Tempo de Uso da Apple e o Muro nem sabe quais apps foram escolhidos. Sem anúncios.', 'On iPhone, blocking uses Apple’s Screen Time, and Muro never learns which apps were chosen. No ads.')}</dd>
        <dt>Site</dt><dd><a href="/">muroapp.com.br</a></dd>
      </dl>

      <h2>{T('Logo', 'Logo')}</h2>
      <p>{T('O ícone do app é o logo do <span translate="no">Muro</span>. Use o ícone inteiro, sem recolorir nem recortar as folhas.', 'The app icon is <span translate="no">Muro</span>’s logo. Use the whole icon; please don’t recolor it or cut out the leaves.')}</p>
      <div class="logos"><img src="/assets/imprensa/muro-icone-1024.png" alt="{T('Ícone do Muro', 'Muro icon')}" width="120" height="120"></div>
      <div class="dl">
        <a href="/assets/imprensa/muro-icone-1024.png" download>{T('Ícone PNG, 1024 px', 'Icon PNG, 1024 px')}</a>
        <a href="/assets/muro.svg" download="muro.svg">{T('Ícone SVG', 'Icon SVG')}</a>
      </div>

      <h2>{T('Telas da loja', 'Store screenshots')}</h2>
      <p>{T('As imagens exatas que estão no Google Play hoje, em tamanho original. Pode recortar; só não monte em mockup de celular diferente do real.', 'The exact images on Google Play today, full size. Crop them if you need to; please don’t put them in a different phone mockup.')}</p>
    </div></div>
    <div class="shots">{''.join(f'<a href="/assets/imprensa/{lang}/loja-{i}.png" download><img src="/assets/site/android/{lang}-{i}.webp" alt="{T("Tela da loja", "Store screenshot")} {i}" width="656" height="1311" loading="lazy" decoding="async"></a>' for i in (1, 2, 5, 7))}</div>
    <div class="doc" style="padding-top:0"><div class="text">
      <div class="dl">
        <a href="/assets/imprensa/muro-imprensa-{lang}.zip" download>{T('Baixar tudo (.zip): ícone e as 8 telas', 'Download everything (.zip): icon and all 8 screenshots')}</a>
      </div>

      <h2>{T('Contato', 'Contact')}</h2>
      <p>{T('Entrevistas, dados e acesso ao Premium pra testar:', 'Interviews, data and Premium access for review:')} <a href="mailto:henrique-lima-neves@hotmail.com">henrique-lima-neves@hotmail.com</a></p>
    </div></div>
"""
    return page(
      path='/imprensa/' if pt else '/en/press/', lang=lang, pair='/en/press/' if pt else '/imprensa/',
      title=T('Imprensa · Muro', 'Press · Muro'),
      desc=T('Kit de imprensa do Muro: o que é, fatos, logo e telas da loja pra baixar.', 'Muro press kit: what it is, facts, logo and store screenshots to download.'),
      h1=T('<em>Imprensa</em>', '<em>Press</em>'),
      sub=T('O app que bloqueia rede social até você ler.', 'The app that blocks social media until you read.'),
      hero_extra='', body=body, og=T('imprensa.png', 'press-en.png'), og_alt=T('As folhas do logo do Muro ao lado do título “Kit de imprensa.”', 'The leaves of the Muro logo beside the title “Press kit.”'))


# ---------------------------------------------------------------- /criadores/
MAIL = 'henrique-lima-neves@hotmail.com'
KIT = [('01-capa-do-livro', 'Capa do livro aberto no Muro', 'A book open in Muro'), ('02-lendo', 'Lendo, com o círculo da página', 'Reading, with the page ring'),
       ('04-leitura-de-hoje-feita', 'Leitura de hoje feita', 'Today’s reading done'), ('06-foco-pausa', 'Foco: pedir uma pausa', 'Focus: asking for a break')]
def creators(lang):
    pt = lang == 'pt'; T = (lambda a, b: a if pt else b)
    shots_html = ''.join(f'<a href="/assets/criadores/{n}.png" download><img src="/assets/criadores/{n}.webp" alt="{html.escape(T(a, b))}" width="600" height="1305" loading="lazy" decoding="async"></a>' for n, a, b in KIT)
    body = f"""    <div class="doc"><div class="text">
      <p class="lede">{T('O <span translate="no">Muro</span> é um app de leitura pra quem quer trocar o tempo de tela por livro. Os apps que a pessoa escolhe, como Instagram e TikTok, ficam bloqueados até ela ler as páginas do dia. Leu, liberou.',
                        '<span translate="no">Muro</span> is a reading app for people who want to swap screen time for books. The apps you choose, like Instagram and TikTok, stay blocked until you read your pages for the day. Read, and they’re back.')}</p>
      <p>{T('Se o seu público quer largar o celular, ter mais foco ou ler mais, a gente quer fazer isso junto com você.', 'If your audience wants to put the phone down, focus better or read more, we’d love to do it with you.')}</p>

      <h2>{T('Como funciona', 'How it works')}</h2>
      <ol class="steps">
        <li>{T('<strong>Você usa o Muro de verdade.</strong> A gente libera o Premium pra você ler com ele antes de falar dele.', '<strong>You use Muro for real.</strong> We give you Premium so you can read with it before you talk about it.')}</li>
        <li>{T('<strong>Você ganha um código e uma página só seus</strong>, como muroapp.com.br/<em>seunome</em>. Quem entra por eles ganha <strong>1 mês grátis no plano anual</strong>.', '<strong>You get your own code and page</strong>, like muroapp.com.br/<em>yourname</em>. Whoever comes through them gets <strong>one month free on the yearly plan</strong>.')}</li>
        <li>{T('<strong>Você mostra quando fizer sentido</strong>: um reel, stories, o seu resumo de leituras do mês. O Muro gera o card do seu dia de leitura direto pro story.', '<strong>You show it when it fits</strong>: a reel, stories, your monthly reading wrap-up. Muro makes a card of your reading day, straight to your story.')}</li>
        <li>{T('<strong>Você recebe 20% de cada assinatura paga</strong> que vier do seu código, todo mês, por 12 meses.', '<strong>You get 20% of every paid subscription</strong> that comes from your code, every month, for 12 months.')}</li>
      </ol>

      <div class="pitch">
        <div><h3>{T('O que o Muro oferece', 'What Muro offers')}</h3><ul>
          <li>{T('Premium pra você', 'Premium for you')}</li>
          <li>{T('Código e página com o seu nome', 'A code and a page with your name')}</li>
          <li>{T('1 mês grátis pra sua comunidade', 'A free month for your community')}</li>
          <li>{T('20% de cada assinatura paga, por 12 meses', '20% of every paid subscription, for 12 months')}</li>
          <li>{T('Um grupo da sua comunidade no app, se fizer sentido', 'A group for your community in the app, if it fits')}</li></ul></div>
        <div><h3>{T('O que a gente pede', 'What we ask')}</h3><ul>
          <li>{T('Usar o app antes de falar dele', 'Use the app before talking about it')}</li>
          <li>{T('Mostrar quando fizer sentido no seu conteúdo', 'Show it when it fits your content')}</li>
          <li>{T('Sem roteiro fechado', 'No fixed script')}</li>
          <li>{T('Sem obrigação de frequência', 'No posting quota')}</li></ul></div>
      </div>

      <h2>{T('Pra quem tem uma comunidade', 'For communities and clubs')}</h2>
      <p>{T('Clubes de leitura, grupos de estudo e projetos podem ter o próprio grupo no <span translate="no">Muro</span>, com o ranking da semana de quem mais leu. Se for um projeto, a comissão pode ir pra ele.', 'Book clubs, study groups and projects can have their own group in <span translate="no">Muro</span>, with a weekly ranking of who read the most. For a project, the commission can go to it.')}</p>
      <p>{T('Uma ideia pra começar: um desafio de 7 dias lendo junto, com você e seus seguidores compartilhando o dia de leitura no story.', 'An idea to start with: a 7-day reading challenge, you and your followers sharing each reading day on your stories.')}</p>

      <h2>{T('Como o código funciona', 'How the code works')}</h2>
      <p>{T('<strong>No iPhone</strong>, a sua página abre o resgate na App Store com o código já preenchido. <strong>No Android</strong>, a pessoa digita o código no Google Play, na hora de assinar (forma de pagamento › Resgatar código). Nos dois, o mês grátis vale pra quem ainda não assinou.', '<strong>On iPhone</strong>, your page opens the App Store’s redeem screen with the code filled in. <strong>On Android</strong>, people type the code in Google Play when subscribing (payment method › Redeem code). On both, the free month is for people who haven’t subscribed yet.')}</p>
      <p>{T('Só conta assinatura paga: quem usou o mês grátis e cancelou não entra na comissão.', 'Only paid subscriptions count: someone who used the free month and cancelled isn’t part of the commission.')}</p>

      <h2>{T('Material', 'Assets')}</h2>
      <p>{T('Telas de verdade do app, sem moldura e sem montagem. Use do jeito que quiser, no seu estilo.', 'Real screens from the app, no frame and no mockup. Use them your way, in your own style.')}</p>
    </div></div>
    <div class="shots">{shots_html}</div>
    <div class="doc" style="padding-top:0"><div class="text">
      <div class="dl">
        <a href="/assets/criadores/muro-telas.zip" download>{T('Baixar as 6 telas e o ícone (.zip)', 'Download the 6 screens and the icon (.zip)')}</a>
        <a href="{T('/imprensa/', '/en/press/')}">{T('Logo e telas da loja', 'Logo and store screenshots')}</a>
      </div>
      <p>{T('Gravações de tela (abrindo um livro, a meta batida, o Foco liberando os apps), a gente manda quando você topar.', 'We’ll send screen recordings (opening a book, hitting the goal, Focus unlocking the apps) once you’re in.')}</p>

      <h2>{T('Bora?', 'Want in?')}</h2>
      <p>{T('Manda uma mensagem pro <a href="https://www.instagram.com/muro.app/">@muro.app</a> no Instagram, ou preencha aqui: abre um e-mail pronto pra você mandar.', 'Message <a href="https://www.instagram.com/muro.app/">@muro.app</a> on Instagram, or fill this in: it opens a ready e-mail for you to send.')}</p>
      <p>{T('Tem um público grande ou trabalha com publi? Conta pra gente no formulário e a gente conversa sobre uma proposta.', 'Have a big audience or do paid partnerships? Tell us in the form and we’ll talk about a proposal.')}</p>
      <form class="form" data-form="{MAIL}">
        <input type="hidden" name="{T('Origem', 'Source')}" value="parceiro-criadores">
        <label>{T('Seu nome', 'Your name')}<input name="{T('Nome', 'Name')}" autocomplete="name" required></label>
        <label>{T('Seu perfil (@ ou link)', 'Your profile (@ or link)')}<input name="{T('Perfil', 'Profile')}" required></label>
        <label>{T('Sobre o que você fala, e pra quem', 'What you talk about, and to whom')}<textarea name="{T('Conteúdo', 'Content')}" rows="3"></textarea></label>
        <button type="submit">{T('Abrir o e-mail', 'Open the e-mail')}</button>
      </form>
    </div></div>
"""
    return page(
      path='/criadores/' if pt else '/en/creators/', lang=lang, pair='/en/creators/' if pt else '/criadores/',
      title=T('Criadores: faça parceria com o Muro · Muro', 'Creators: partner with Muro · Muro'),
      desc=T('Pra quem fala de ler mais e rolar menos: Premium, um código seu com 1 mês grátis pros seguidores e comissão em cada assinatura.', 'For creators who talk about reading more and scrolling less: Premium, your own code with a free month for followers, and commission on every subscription.'),
      h1=T('<em>Criadores</em>', '<em>Creators</em>'),
      sub=T('Fale do Muro pra quem quer ler mais e rolar menos, e ganhe com cada assinatura.', 'Tell people who want to read more and scroll less about Muro, and earn from every subscription.'),
      hero_extra='', body=body, og=T('criadores.png', 'creators-en.png'),
      og_alt=T('As folhas do logo do Muro ao lado do título “Pra quem cria.”', 'The leaves of the Muro logo beside the title “For creators.”'))

out = {'criadores/index.html': creators('pt'), 'en/creators/index.html': creators('en'), 'android/index.html': ANDROID_PT, 'en/android/index.html': ANDROID_EN, 'imprensa/index.html': press('pt'), 'en/press/index.html': press('en')}
for rel, s in out.items():
    f = root / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s); print(rel, len(s))
