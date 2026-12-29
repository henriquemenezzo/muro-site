# python3 paginas.py <site root> [--rascunhos]
# The site's text pages (the blog, D-12): every .md in versoes/centro-refino/paginas/ becomes <url>/index.html,
# in the identity of the legal pages (title on the night, text on the paper). Then sitemap.xml and robots.txt
# are written again from scratch, so the sitemap always holds exactly the published pages.
#   default        only pages with "estado: aprovado" are built, and only they enter the sitemap;
#   --rascunhos    drafts too, marked "não indexar" and with their [print: …] notes showing: for a preview, never for the site.
# No dependency: the Markdown below is the small part these pages use.
import html, json, math, os, re, shutil, sys
from datetime import date
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lojas

SRC = os.path.normpath(os.environ.get('MURO_PAGINAS', '/Users/henriquelimamenezesdasneves/Documents/Projetos/Muro-Site/versoes/centro-refino/paginas'))
SITE = 'https://muroapp.com.br'
MONTHS_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
# Words of the page itself, by language (front matter "lang: en"; Portuguese when absent).
# A page in two languages names its other half with "par: <url>": both get hreflang links and share the sitemap entry's alternates.
L = {
    'pt': dict(html='pt-BR', og='pt_BR', apple='https://apps.apple.com/br/app/id', get='Baixar na', on='Disponível no', muro='O Muro',
               back='Voltar ao Muro', toc='Nesta página', blog='Blog', blog_url='/blog/', prev='Anterior', next='Próximo', all='Todos os artigos', home_name='Muro', blog_title='Blog do Muro', blog_dek='Como largar o celular e ler mais, por quem fez o Muro.', blog_desc='Guias para bloquear redes sociais, fazer o limite de tempo funcionar e ler mais, por quem fez o Muro.', foot='Rodapé', updated='Atualizado em ', min='min de leitura', faq='perguntas-frequentes',
               privacy='Privacidade', terms='Termos de Uso', other=('/en/', 'en', 'English'), home='/', author='Henrique Lima, criador do Muro',
               pitch='O Muro guarda o Instagram, o TikTok e o que mais te distrai até você ler as páginas do dia.'),
    'en': dict(html='en', og='en_US', apple='https://apps.apple.com/app/id', get='Download on the', on='Get it on', muro='Muro',
               back='Back to Muro', toc='On this page', blog='Blog', blog_url='/en/blog/', prev='Previous', next='Next', all='All articles', home_name='Muro', blog_title='The Muro blog', blog_dek='Putting the phone down and reading more, from the people who make Muro.', blog_desc='Guides to blocking social media, making screen time limits stick and reading more, from the people who make Muro.', foot='Footer', updated='Updated ', min='min read', faq='faq',
               privacy='Privacy', terms='Terms of Use', other=('/', 'pt-BR', 'Português'), home='/en/', author='Henrique Lima, maker of Muro',
               pitch='Muro keeps Instagram, TikTok and whatever else pulls you away locked until you read your pages for the day.'),
}
MONTHS = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']

# Pages that are not made here but belong in the sitemap (BACKLOG §8: the sitemap is only ever written by this script).
# Where else Muro is the same thing (schema.org sameAs): the stores now; Wikidata and the profiles when they exist.
SAME_AS = [f'https://apps.apple.com/app/id{lojas.C.APP_ID}', f'https://play.google.com/store/apps/details?id={lojas.C.PLAY_ID}', 'https://www.wikidata.org/wiki/Q142407328']
ORG = lambda: {'@type': 'Organization', 'name': 'Muro', 'url': SITE + '/', 'logo': {'@type': 'ImageObject', 'url': SITE + '/apple-touch-icon.png'}, 'sameAs': SAME_AS}

FIXED = [('/', None), ('/en/', None), ('/privacidade.html', None), ('/termos.html', None),
         # made by paginas_noite.py (Dev Web, 6/dez; live 18/dez), in pairs
         ('/android/', None), ('/en/android/', None), ('/imprensa/', None), ('/en/press/', None), ('/criadores/', None), ('/en/creators/', None)]
FIXED_PAIRS = {'/': '/en/', '/en/': '/', '/android/': '/en/android/', '/en/android/': '/android/',
               '/imprensa/': '/en/press/', '/en/press/': '/imprensa/', '/criadores/': '/en/creators/', '/en/creators/': '/criadores/'}


def front(text):
    m = re.match(r'---\n(.*?)\n---\n', text, re.S)
    assert m, 'page without front matter'
    meta = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.startswith('#'): continue
        k, _, v = line.partition(':')
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] == '"': v = v[1:-1].replace('\\"', '"')
        meta[k.strip()] = v
    return meta, text[m.end():]


def slug(s):
    s = s.lower()
    for a, b in zip('áàâãäéèêëíìîïóòôõöúùûüçñ', 'aaaaaeeeeiiiiooooouuuucn'): s = s.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', s)
    def link(m):
        text, url = m.group(1), html.unescape(m.group(2))
        out = not url.startswith(('/', '#', SITE))
        attrs = ' rel="noopener"' if out else ''
        return f'<a href="{html.escape(url)}"{attrs}>{text}</a>'
    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, s)
    return s


def blocks(md, preview):
    """Markdown → list of (kind, html). Kinds: h2, h3, p, ul, ol, quote, table, note, stores, calc, embed."""
    out, para, lines = [], [], md.splitlines()
    def flush():
        if para:
            out.append(('p', '<p>' + inline(' '.join(para)) + '</p>')); para.clear()
    i = 0
    while i < len(lines):
        l = lines[i].rstrip()
        if not l.strip():
            flush(); i += 1; continue
        if l.strip() == '---':
            flush(); i += 1; continue
        if l.strip() == '{{lojas}}':
            flush(); out.append(('stores', '')); i += 1; continue
        if l.strip() == '{{tempo-livro}}':
            flush(); out.append(('tempo', '')); i += 1; continue
        if l.strip() in ('{{calculadora}}', '{{incorporar}}'):
            flush(); out.append(('calc' if 'calc' in l else 'embed', '')); i += 1; continue
        m = re.match(r'^\[(print|vídeo|video|conferir)[^\]]*\]', l.strip())
        if m:
            flush()
            assert preview, f'placeholder left in an approved page: {l.strip()}'
            out.append(('note', f'<p class="todo">{html.escape(l.strip())}</p>')); i += 1; continue
        m = re.match(r'^(#{1,3}) (.+)$', l)
        if m:
            flush()
            level, text = len(m.group(1)), m.group(2).strip()
            if level == 1: out.append(('h1', text))
            else: out.append((f'h{level}', text))
            i += 1; continue
        if re.match(r'^\s*([-*]|\d+\.) ', l):
            flush()
            ordered = bool(re.match(r'^\s*\d+\. ', l))
            items = []
            while i < len(lines) and lines[i].strip():
                cur = lines[i]
                if re.match(r'^\s*([-*]|\d+\.) ', cur): items.append(re.sub(r'^\s*([-*]|\d+\.) ', '', cur).strip())
                else: items[-1] += ' ' + cur.strip()
                i += 1
            tag = 'ol' if ordered else 'ul'
            out.append((tag, f'<{tag}>' + ''.join(f'<li>{inline(t)}</li>' for t in items) + f'</{tag}>'))
            continue
        if l.startswith('>'):
            flush(); q = []
            while i < len(lines) and lines[i].startswith('>'):
                q.append(lines[i][1:].strip()); i += 1
            out.append(('quote', '<blockquote><p>' + inline(' '.join(q)) + '</p></blockquote>'))
            continue
        if l.startswith('|'):
            flush(); rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')]); i += 1
            head, body = rows[0], [r for r in rows[1:] if not all(re.fullmatch(r':?-{3,}:?', c) for c in r)]
            # a table with long cells becomes one block per row on a phone (pagina.css), so nothing gets squeezed or cut
            stack = ' stack' if any(len(re.sub(r'[*`]', '', c)) > 24 for r in body for c in r) else ''
            t = f'<div class="table{stack}"><table><thead><tr>' + ''.join(f'<th scope="col">{inline(c)}</th>' for c in head) + '</tr></thead><tbody>'
            t += ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in body) + '</tbody></table></div>'
            out.append(('table', t)); continue
        para.append(l.strip()); i += 1
    flush()
    return out


def long_date(iso, lang='pt'):
    d = date.fromisoformat(iso)
    if lang == 'en': return f'{MONTHS_EN[d.month - 1]} {d.day}, {d.year}'
    day = '1º' if d.day == 1 else str(d.day)
    return f'{day} de {MONTHS[d.month - 1]} de {d.year}'


APPLE_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.152 6.896c-.948 0-2.415-1.078-3.96-1.04-2.04.027-3.91 1.183-4.961 3.014-2.117 3.675-.546 9.103 1.519 12.09 1.013 1.454 2.208 3.09 3.792 3.039 1.52-.065 2.09-.987 3.935-.987 1.831 0 2.35.987 3.96.948 1.637-.026 2.676-1.48 3.676-2.948 1.156-1.688 1.636-3.325 1.662-3.415-.039-.013-3.182-1.221-3.22-4.857-.026-3.04 2.48-4.494 2.597-4.559-1.429-2.09-3.623-2.324-4.39-2.376-2-.156-3.675 1.09-4.61 1.09zM15.53 3.83c.843-1.012 1.4-2.427 1.245-3.83-1.207.052-2.662.805-3.532 1.818-.78.896-1.454 2.338-1.273 3.714 1.338.104 2.715-.688 3.559-1.701"/></svg>'
PLAY_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#4285F4" d="M1.337.924a1.486 1.486 0 0 0-.112.568v21.017c0 .217.045.419.124.6l11.155-11.087L1.337.924z"/><path fill="#34A853" d="M13.544 10.989l3.258-3.238L3.45.195a1.466 1.466 0 0 0-.946-.179l11.04 10.973z"/><path fill="#FBBC04" d="M22.018 13.298l-3.919 2.218-3.515-3.493 3.543-3.521 3.891 2.202a1.49 1.49 0 0 1 0 2.594z"/><path fill="#EA4335" d="M13.544 13.056l-11 10.933c.298.036.612-.016.906-.183l13.324-7.54-3.23-3.21z"/></svg>'


def stores_html(ct, pitch, T=None):
    T = T or L['pt']
    apple = lojas.store_url(T['apple'] + lojas.C.APP_ID, ct).replace('&', '&amp;')
    play = lojas.store_url('https://play.google.com/store/apps/details?id=' + lojas.C.PLAY_ID, ct).replace('&', '&amp;')
    return (f'<aside class="cta" aria-label="{T["muro"]}"><p class="pitch">{inline(pitch)}</p>'
            f'<div class="stores"><a class="store badge" data-ct="{ct}" href="{apple}">{APPLE_SVG}<span><small>{T["get"]}</small><b>App Store</b></span></a>'
            f'<a class="store badge alt" data-ct="{ct}" href="{play}">{PLAY_SVG}<span><small>{T["on"]}</small><b>Google Play</b></span></a></div></aside>')


CSS = open(os.path.join(HERE, 'pagina.css')).read()

# ——— "Quanto tempo leva pra ler": pages of your edition × your pace ({{tempo-livro}} in a page). Self-contained, no extra file.
TEMPO_LIVRO = """<section class="tl" aria-label="Quanto tempo leva pra ler">
<style>.tl{background:#f0f0f0;border-radius:18px;padding:22px 22px 18px;margin:28px 0;font-family:-apple-system,'Helvetica Neue',Arial,sans-serif}
.tl label{display:block;font-size:14px;color:#555;margin:0 0 6px}.tl .row{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:14px}
.tl input{font:inherit;font-size:20px;width:130px;padding:10px 12px;border:0;border-radius:12px;background:#fff}
.tl .seg{display:flex;gap:6px}.tl .seg button{font:inherit;font-size:15px;border:0;border-radius:999px;padding:9px 14px;background:#fff;cursor:pointer}
.tl .seg button[aria-pressed=true]{background:#141414;color:#fff}.tl .out{font-family:Charter,Georgia,serif;font-size:30px;line-height:1.2;margin:6px 0 4px}
.tl .sub{font-size:14px;color:#555;margin:0}</style>
<div class="row"><div><label for="tl-p">Páginas do seu livro</label><input id="tl-p" type="number" inputmode="numeric" min="1" max="3000" value="250"></div>
<div><label>Seu ritmo</label><div class="seg" role="group" aria-label="Páginas por hora"><button type="button" data-v="20" aria-pressed="false">Devagar</button><button type="button" data-v="30" aria-pressed="true">Normal</button><button type="button" data-v="45" aria-pressed="false">Rápido</button></div></div></div>
<p class="out" aria-live="polite" id="tl-o">umas 8h20</p><p class="sub" id="tl-s">Com 20 minutos por dia, você termina em 25 dias.</p>
<script>(()=>{const p=document.getElementById('tl-p'),o=document.getElementById('tl-o'),s=document.getElementById('tl-s'),b=[...document.querySelectorAll('.tl .seg button')];let v=30;
const h=m=>{m=Math.round(m);if(m<60)return m+' min';const H=Math.floor(m/60),M=Math.round((m%60)/10)*10;return M?H+'h'+String(M).padStart(2,'0'):H+'h'};
const r=()=>{const n=Math.max(1,Math.min(3000,+p.value||0));const min=n/v*60;o.textContent='umas '+h(min);const d=Math.ceil(min/20);s.textContent='Com 20 minutos por dia, você termina em '+d+(d===1?' dia.':' dias.')};
p.addEventListener('input',r);b.forEach(x=>x.addEventListener('click',()=>{v=+x.dataset.v;b.forEach(y=>y.setAttribute('aria-pressed',y===x));r()}));r();})();</script>
</section>"""


# ——— The reading calculator ({{calculadora}} in a page; {{incorporar}} shows the code for other sites) ———
# Its script is /assets/site/meta.js (fonte/meta.js); the same card, alone, is <page>/embed/ for blogs.
META_CSS = open(os.path.join(HERE, 'meta.css')).read()
META_SCRIPT = '<script src="/assets/site/meta.js" defer></script>'


def chips(pick, items):
    return (f'<div class="chips" data-pick="{pick}">'
            + ''.join(f'<button type="button" data-v="{v}" aria-pressed="false">{v}<small>{u}</small></button>' for v, u in items) + '</div>')


def calc_html(embed=False):
    """The calculator (Lightyear/Aave on Mobbin): the answer big on top with a shelf of its books, the controls under it."""
    credit = ('\n  <p class="calc-credit"><a data-credit href="https://muroapp.com.br/meta-de-leitura/" target="_blank" rel="noopener">'
              'Calculadora de leitura do Muro</a></p>') if embed else ''
    def seg(pick, items, label):
        return (f'<div class="seg" role="group" aria-label="{label}" data-pick="{pick}">'
                + ''.join(f'<button type="button" data-v="{v}" aria-pressed="false">{u}</button>' for v, u in items) + '</div>')
    return f'''<section class="calc" data-calc{' data-embed' if embed else ''} aria-label="Calculadora de leitura">
  <div class="calc-tabs" role="tablist" aria-label="O que calcular">
    <button type="button" role="tab" id="calc-t1" data-mode="screen_time" aria-controls="calc-p1" aria-selected="true">Tempo de tela</button>
    <button type="button" role="tab" id="calc-t2" data-mode="goal" aria-controls="calc-p2" aria-selected="false" tabindex="-1">Meta de 2027</button>
  </div>
  <div class="calc-panel" id="calc-p1" role="tabpanel" aria-labelledby="calc-t1">
    <div class="calc-answer" aria-live="polite">
      <p class="calc-kicker">Você leria</p>
      <p class="calc-big"><b data-out="books">131</b></p>
      <p class="calc-unit" data-out="books-unit">livros por ano</p>
      <div class="shelf" data-shelf="tela" role="img" aria-label="131 livros"></div>
      <p class="calc-sub" data-out="tela-sub">Lendo nas suas 3 h por dia nas redes. No ano, elas somam 46 dias inteiros.</p>
    </div>
    <div class="calc-row">
      <div class="calc-top"><label for="calc-social">Suas horas por dia nas redes</label><output for="calc-social" data-out="social">3 h</output></div>
      <input type="range" id="calc-social" data-in="social" min="15" max="720" step="15" value="180" aria-describedby="calc-social-hint">
      <p class="calc-hint" id="calc-social-hint">Está em Ajustes › Tempo de Uso, no iPhone, ou em Bem-estar digital, no Android.</p>
    </div>
  </div>
  <div class="calc-panel" id="calc-p2" role="tabpanel" aria-labelledby="calc-t2" hidden>
    <div class="calc-answer" aria-live="polite">
      <p class="calc-kicker">Você precisa de</p>
      <p class="calc-big"><b data-out="ppd">9</b></p>
      <p class="calc-unit" data-out="ppd-unit">páginas por dia</p>
      <div class="shelf" data-shelf="meta" role="img" aria-label="12 livros"></div>
      <p class="calc-sub" data-out="meta-sub">Uns 18 min por dia, no seu ritmo.</p>
    </div>
    <div class="calc-row">
      <div class="calc-top"><label for="calc-goal">Livros em 2027</label><output for="calc-goal" data-out="goal">12</output></div>
      <input type="range" id="calc-goal" data-in="goal" min="1" max="60" step="1" value="12">
    </div>
  </div>
  <details class="calc-conta">
    <summary><span data-out="conta">Livros de 250 páginas, a 30 páginas por hora</span><b>Mudar</b></summary>
    <div class="calc-row">
      <p class="calc-top"><span>Páginas por livro</span></p>
      {seg('pages', [(150, '150'), (250, '250'), (400, '400')], 'Páginas por livro')}
    </div>
    <div class="calc-row">
      <p class="calc-top"><span>Seu ritmo, em páginas por hora</span></p>
      {seg('pace', [(20, '20'), (30, '30'), (45, '45')], 'Páginas por hora')}
      <p class="calc-hint">Leia 10 minutos e conte as páginas. Vezes 6 é o seu ritmo.</p>
    </div>
  </details>
  <p class="calc-share" data-share></p>{credit}
</section>'''


def embed_code(url):
    """What a blog pastes: a place, a plain link (the backlink, in their HTML, no nofollow) and the script that draws the calculator
    into their page in their own type and colours. data-cor is optional: without it, the colour of their links."""
    page = SITE + url
    return (f'<div data-muro-calculadora data-cor=""></div>\n'
            f'<p><a href="{page}">Calculadora de leitura do Muro</a></p>\n'
            f'<script src="{page}incorporar.js" async></script>')


def scope_css(css, scope='.muro-calc'):
    """meta.css for another site's page: every rule under the scope, the animation renamed, the embed-code rules left out."""
    out = []
    for m in re.finditer(r'(@media[^{]+)\{((?:[^{}]*\{[^}]*\})+)\s*\}|(@keyframes\s+\w+\s*\{(?:[^{}]*\{[^}]*\})+\s*\})|([^{}@]+)\{([^}]*)\}', re.sub(r'/\*.*?\*/', '', css, flags=re.S)):
        if m.group(1):
            out.append(m.group(1).strip() + '{' + scope_css(m.group(2), scope) + '}')
        elif m.group(3):
            out.append(m.group(3).replace('spine', 'muro-spine'))
        else:
            sels = [x.strip() for x in m.group(4).split(',')]
            if any(x.startswith('.snippet') for x in sels): continue
            out.append(','.join(f'{scope} {x}' for x in sels) + '{' + m.group(5).strip().replace('animation:spine', 'animation:muro-spine') + '}')
    return '\n'.join(out)


# On another site: the site's own font and text colour, no paper behind it, its link colour (or data-cor) as the one accent.
GUEST_CSS = """.muro-calc{display:block;max-width:640px;margin:1.5em auto;color:inherit;font:inherit}
.muro-calc .calc{--ink:currentColor;--ink-soft:color-mix(in srgb,currentColor 62%,transparent);--surface:color-mix(in srgb,currentColor 5%,transparent);
  --track:color-mix(in srgb,currentColor 18%,transparent);--on:var(--muro-accent);--serif:inherit;--sans:inherit;
  margin:0;background:var(--surface);color:inherit;font-family:inherit}
.muro-calc .calc *{font-family:inherit;letter-spacing:normal;text-transform:none}
.muro-calc .calc p,.muro-calc .calc-row{color:inherit}
.muro-calc .calc-tabs,.muro-calc .calc .seg{background:color-mix(in srgb,currentColor 8%,transparent)}
.muro-calc .calc-tabs button[aria-selected="true"],.muro-calc .calc .seg button[aria-pressed="true"]{background:var(--muro-accent);color:var(--muro-on)}
.muro-calc .calc-row,.muro-calc .calc-conta,.muro-calc .calc-share{border-color:color-mix(in srgb,currentColor 12%,transparent)}
.muro-calc .calc input[type=range]::-webkit-slider-runnable-track{background:linear-gradient(to right,var(--muro-accent) var(--p),var(--track) var(--p))}
.muro-calc .calc input[type=range]::-moz-range-progress{background:var(--muro-accent)}
.muro-calc .calc input[type=range]::-webkit-slider-thumb{background:var(--muro-accent);box-shadow:none}
.muro-calc .calc input[type=range]::-moz-range-thumb{background:var(--muro-accent);box-shadow:none}
.muro-calc .shelf{border-bottom-color:currentColor}
.muro-calc .calc-share .share-main button{background:var(--muro-accent);color:var(--muro-on)}
.muro-calc .calc-share .share-nets button{background:color-mix(in srgb,currentColor 8%,transparent);color:inherit}
.muro-calc .calc button{color:inherit;background-image:none;text-shadow:none;box-shadow:none;margin:0;width:auto;line-height:1.2}
.muro-calc .calc p{margin:0;padding:0}
"""


def embed_script(url):
    """/meta-de-leitura/incorporar.js: draws the calculator into the page that pasted the code (each place marked
    data-muro-calculadora), with its CSS under .muro-calc, then loads the calculator's own script."""
    css = scope_css(META_CSS) + '\n' + GUEST_CSS
    return f"""// Muro · calculadora de leitura para outros sites. Gerado por fonte/paginas.py: edite lá.
(() => {{
  const d = document, me = d.currentScript;
  const ROOT = me && me.src ? new URL('/', me.src).href : 'https://muroapp.com.br/';
  const spot = d.querySelector('[data-muro-calculadora]');
  if (!spot || spot.dataset.ready) return;
  spot.dataset.ready = '1';
  if (!d.getElementById('muro-calc-css')) {{
    const st = d.createElement('style'); st.id = 'muro-calc-css'; st.textContent = {json.dumps(css)}; d.head.appendChild(st);
  }}
  spot.classList.add('muro-calc');
  spot.innerHTML = {json.dumps(calc_html())};
  // the accent: data-cor, or the colour of this site's links; the text on it, black or white by its lightness
  let accent = (spot.dataset.cor || '').trim();
  if (!accent) {{ const a = d.createElement('a'); a.href = '#'; a.style.display = 'none'; spot.appendChild(a); accent = getComputedStyle(a).color; a.remove(); }}
  const probe = d.createElement('i'); probe.style.color = accent; spot.appendChild(probe);
  const rgb = (getComputedStyle(probe).color.match(/[\\d.]+/g) || [0, 0, 0]).map(Number); probe.remove();
  const lum = (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255;
  spot.style.setProperty('--muro-accent', accent);
  spot.style.setProperty('--muro-on', lum > 0.6 ? '#111' : '#fff');
  const s = d.createElement('script'); s.src = ROOT + 'assets/site/meta.js'; s.defer = true; d.head.appendChild(s);
}})();
"""


def result_pages(root, d, url):
    """/meta-de-leitura/r/<minutes>/: one static page per slider value, so a shared link shows that person's number as its
    preview (og:image made beforehand in <paginas>/meta-r/, ogr.mjs). Never indexed; a visitor is sent on to the calculator set to it."""
    src = os.path.join(SRC, 'meta-r')
    if not os.path.isdir(src): return 0
    os.makedirs(os.path.join(root, 'assets/site/meta-r'), exist_ok=True)
    n = 0
    for f in sorted(os.listdir(src)):
        if not f.endswith('.jpg'): continue
        m = int(f[:-4]); n += 1
        shutil.copy2(os.path.join(src, f), os.path.join(root, 'assets/site/meta-r', f))
        books = math.floor((m * 30 / 60) * 365 / 250)
        dur = f'{m} min' if m < 60 else (f'{m // 60} h {m % 60} min' if m % 60 else f'{m // 60} h')
        title = f'{books} {"livro" if books == 1 else "livros"} por ano nas minhas {dur} de redes por dia'
        here = f'{SITE}{url}r/{m}/'
        os.makedirs(os.path.join(d, 'r', str(m)), exist_ok=True)
        open(os.path.join(d, 'r', str(m), 'index.html'), 'w').write(f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{html.escape(title)} · Muro</title>
<link rel="canonical" href="{SITE}{url}">
<meta name="description" content="Quantos livros cabem no seu tempo nas redes? Faça a sua conta na calculadora de leitura do Muro.">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Muro">
<meta property="og:url" content="{here}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="Faça a sua conta na calculadora de leitura do Muro.">
<meta property="og:image" content="{SITE}/assets/site/meta-r/{m}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script>location.replace('{url}?h={m}' + location.hash)</script>
</head>
<body><p><a href="{url}?h={m}">Calculadora de leitura do Muro</a></p></body>
</html>
''')
    return n


def embed_page(url):
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Calculadora de leitura · Muro</title>
<link rel="canonical" href="{SITE}{url}">
<style>
  html,body{{margin:0;background:transparent}}
  body{{font-size:17px;-webkit-text-size-adjust:100%}}
  .calc{{margin:0}}
{META_CSS}</style>
{META_SCRIPT}
</head>
<body>
{calc_html(embed=True)}
</body>
</html>
'''


def build(path, preview):
    meta, md = front(open(path).read())
    lang = meta.get('lang', 'pt'); T = L[lang]
    pair = meta.get('par', '')
    pair = '/' + pair.replace('muroapp.com.br', '').strip('/') + '/' if pair else ''
    url = '/' + meta['url'].replace('muroapp.com.br', '').strip('/') + '/'
    name = url.strip('/')
    ct = meta.get('campanha') or 'site-' + name.replace('/', '-')
    bs = blocks(md, preview)
    h1 = next(t for k, t in bs if k == 'h1')
    bs = [b for b in bs if b[0] != 'h1']
    # the first paragraph all in bold is the line under the title
    dek = ''
    if bs and bs[0][0] == 'p' and re.fullmatch(r'<p><strong>.*</strong></p>', bs[0][1]):
        dek = bs[0][1][len('<p><strong>'):-len('</strong></p>')]; bs = bs[1:]
    words = len(re.sub(r'<[^>]+>', ' ', ' '.join(h for _, h in bs)).split())
    minutes = max(1, math.ceil(words / 200))
    toc, body, faq, in_faq, q = [], [], [], False, None
    pitch = meta.get('chamada', T['pitch'])
    placed = tool = False
    # "howto: <h2 slug>, …" in the front matter: the first numbered list under each of those headings becomes a HowTo (schema.org)
    want = [x.strip() for x in meta.get('howto', '').split(',') if x.strip()]
    howtos, cur_h2 = [], None
    for k, h in bs:
        if k == 'h2':
            hid = slug(h); toc.append((hid, h)); in_faq = hid == T['faq']; q = None
            cur_h2 = (hid, h) if hid in want else None
            body.append(f'<h2 id="{hid}">{inline(h)}</h2>')
            continue
        if k == 'ol' and cur_h2:
            steps = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<li>(.*?)</li>', h)]
            howtos.append((cur_h2, steps)); cur_h2 = None
        if k == 'h3':
            body.append(f'<h3>{inline(h)}</h3>')
            if in_faq: q = [h, []]; faq.append(q)
        elif k == 'stores':
            body.append(stores_html(ct, pitch, T)); placed = True
        elif k == 'calc':
            body.append(calc_html()); tool = True
        elif k == 'tempo':
            body.append(TEMPO_LIVRO)
        elif k == 'embed':
            code = embed_code(url)
            body.append(f'<div class="snippet"><pre><code>{html.escape(code)}</code></pre><button type="button" data-copy>Copiar o código</button></div>')
        else:
            if in_faq and q is not None: q[1].append(re.sub(r'<[^>]+>', '', h))
            body.append(h)
    if not placed:
        # before the sources, or at the end
        at = next((i for i, h in enumerate(body) if h.startswith(('<h2 id="fontes"', '<h2 id="sources"'))), len(body))
        body.insert(at, stores_html(ct, pitch, T))
    title = meta['title']
    desc = meta['description']
    canonical = SITE + url
    published, updated = meta.get('publicado', ''), meta.get('atualizado', '') or meta.get('publicado', '')
    author = meta.get('autor', T['author'])
    author_name = author.split(',')[0]
    ld = [{'@context': 'https://schema.org', '@type': 'Article', 'headline': h1, 'description': desc, 'inLanguage': T['html'],
           'mainEntityOfPage': canonical, 'image': SITE + '/assets/previas/site.png',
           'author': {'@type': 'Person', 'name': author_name, 'url': SITE + T['home']},
           'publisher': ORG()}]
    if published: ld[0]['datePublished'] = published
    if updated: ld[0]['dateModified'] = updated
    ld.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': T['home_name'], 'item': SITE + T['home']},
        {'@type': 'ListItem', 'position': 2, 'name': T['blog'], 'item': SITE + T['blog_url']},
        {'@type': 'ListItem', 'position': 3, 'name': h1, 'item': canonical}]})
    for (hid, h2), steps in howtos:
        ld.append({'@context': 'https://schema.org', '@type': 'HowTo', 'name': re.sub(r'[*`]', '', h2) if h2.lower().startswith(('como', 'how')) else re.sub(r'[*`]', '', h1) + ' · ' + re.sub(r'[*`]', '', h2),
                   'inLanguage': T['html'], 'url': canonical + '#' + hid,
                   'step': [{'@type': 'HowToStep', 'position': n + 1, 'text': t, 'url': canonical + '#' + hid} for n, t in enumerate(steps)]})
    if faq:
        ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': ' '.join(b)}} for a, b in faq if b]})
    # "schema: sobre" (the "about Muro" page): the facts as Organization + SoftwareApplication, for search engines and AIs
    if meta.get('schema') == 'sobre':
        org = ORG(); org['founder'] = {'@type': 'Person', 'name': 'Henrique Lima'}; org['description'] = desc
        ld.append({'@context': 'https://schema.org', **org})
        for os_, url_ in (('iOS', SAME_AS[0]), ('Android', SAME_AS[1])):
            ld.append({'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': 'Muro', 'operatingSystem': os_,
                       'applicationCategory': 'LifestyleApplication', 'url': SITE + '/', 'downloadUrl': url_, 'inLanguage': ['pt-BR', 'en'],
                       'description': T['pitch'], 'publisher': ORG(),
                       'offers': [{'@type': 'Offer', 'price': '0', 'priceCurrency': 'BRL', 'description': 'Ler, grifar, ofensiva, liga e grupos'},
                                  {'@type': 'Offer', 'price': '24.90', 'priceCurrency': 'BRL', 'description': 'Muro Premium, mensal'},
                                  {'@type': 'Offer', 'price': '149.90', 'priceCurrency': 'BRL', 'description': 'Muro Premium, anual'}]})
    # "schema: livro" with livro_nome, livro_autor, livro_ano: a Book (public domain, free to read)
    if meta.get('schema') == 'livro':
        ld.append({'@context': 'https://schema.org', '@type': 'Book', 'name': meta.get('livro_nome', h1), 'author': {'@type': 'Person', 'name': meta.get('livro_autor', '')},
                   'datePublished': meta.get('livro_ano', ''), 'inLanguage': 'pt', 'isAccessibleForFree': True})
    draft = meta.get('estado', 'rascunho') != 'aprovado'
    capa = meta.get('capa', '')            # a file in <paginas>/capas/, shown under the title (Every, The New Yorker)
    og = '/assets/site/capas/' + meta['og'] if meta.get('og') else '/assets/previas/site.png'
    cover = (f'<figure class="cover"><img src="/assets/site/capas/{capa}" alt="{html.escape(meta.get("capa_alt", ""))}" '
             f'width="1600" height="1000" fetchpriority="high"></figure>') if capa else ''
    if meta.get('og'): ld[0]['image'] = SITE + og
    parts = [html.escape(author)]
    if updated: parts.append((T['updated'] if published and updated != published else '') + long_date(updated, lang))
    parts.append(f"{minutes} {T['min']}")
    byline = ' '.join(f'<span>{p}</span>' for p in parts)
    toc_html = ''.join(f'<li><a href="#{i}">{inline(t)}</a></li>' for i, t in toc)
    robots = '<meta name="robots" content="noindex">\n' if draft else ''
    alts = ''
    if pair:
        me, other = (('pt-BR', canonical), ('en', SITE + pair)) if lang == 'pt' else (('en', canonical), ('pt-BR', SITE + pair))
        xd = canonical if lang == 'pt' else SITE + pair
        alts = ''.join(f'<link rel="alternate" hreflang="{h}" href="{u}">\n' for h, u in (me, other, ('x-default', xd)))
    ohref, olang, oname = T['other']
    if pair: ohref = pair
    page = f'''<!doctype html>
<html lang="{T['html']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{robots}<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">
{alts}<meta property="og:type" content="article">
<meta property="og:site_name" content="Muro">
<meta property="og:locale" content="{T['og']}">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{SITE}{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#101010">
<meta name="apple-itunes-app" content="app-id={lojas.C.APP_ID}">
<link rel="icon" href="/assets/muro.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
<style>
{CSS}{META_CSS if tool else ''}</style>
{lojas.SCRIPT}{chr(10) + META_SCRIPT if tool else ''}
</head>
<body>
<header class="bar">
  <a class="brand" href="{T['home']}"><span class="appicon"><img src="/assets/home/img/icone.webp" alt="" width="256" height="256"></span><span class="sr">{T['back']}</span></a>
  <a class="bar-link" href="{T['blog_url']}">{T['blog']}</a>
</header>
<main>
  <article>
    <div class="head">
      <a class="kicker" href="{T['blog_url']}">{T['blog']}</a>
      <h1>{inline(h1)}</h1>
      {f'<p class="dek">{dek}</p>' if dek else ''}
      <p class="byline">{byline}</p>
    </div>
    {cover}
    <div class="paper">
      <div class="doc">
        <nav class="toc" aria-label="{T['toc']}"><ol>{toc_html}</ol></nav>
        <div class="text">
{chr(10).join('          ' + b for b in body)}
        </div>
      </div>
    </div>
    <!--NAV-->
  </article>
</main>
<footer>
  <div>
    <a href="{T['home']}" translate="no">Muro</a>
    <nav aria-label="{T['foot']}">
      <a href="{T['blog_url']}">{T['blog']}</a>
      <a href="/privacidade.html{'#en' if lang == 'en' else ''}">{T['privacy']}</a>
      <a href="/termos.html{'#en' if lang == 'en' else ''}">{T['terms']}</a>
      <a href="{ohref}" hreflang="{olang}" lang="{olang}">{oname}</a>
    </nav>
  </div>
</footer>
</body>
</html>
'''
    card = dict(url=url, title=h1, meta_title=title, dek=dek, desc=desc, lang=lang, date=published or updated, capa=capa, og=meta.get('og', ''), capa_alt=meta.get('capa_alt', ''), draft=draft, lista=meta.get('lista', 'sim') != 'nao')
    return url, page, draft, updated, tool, (lang, pair), card


def nav_html(card, cards):
    """Previous and next article in the same language (newest first, as on the blog), and the way to all of them."""
    T = L[card['lang']]
    mine = sorted([c for c in cards if c['lang'] == card['lang']], key=lambda c: (c['date'] or '', c['url']), reverse=True)
    i = mine.index(card)
    def one(c, label, cls):
        if not c: return '<span></span>'
        pic = f'<img src="/assets/site/capas/{c["capa"]}" alt="" width="1600" height="1000" loading="lazy">' if c['capa'] else ''
        return f'<a class="pn {cls}" href="{c["url"]}">{pic}<small>{label}</small><span>{inline(c["title"])}</span></a>'
    prev = mine[i + 1] if i + 1 < len(mine) else None   # older
    nxt = mine[i - 1] if i > 0 else None                # newer
    if not prev and not nxt: return f'<nav class="more" aria-label="{T["blog"]}"><a class="all" href="{T["blog_url"]}">{T["all"]}</a></nav>'
    solo = ' solo' if not (prev and nxt) else ''
    return (f'<nav class="more" aria-label="{T["blog"]}"><div class="pns{solo}">{one(prev, T["prev"], "p") if prev else ""}{one(nxt, T["next"], "n") if nxt else ""}</div>'
            f'<a class="all" href="{T["blog_url"]}">{T["all"]}</a></nav>')


def blog_page(lang, cards):
    """The blog's front page: every article in this language, newest first, each a picture, its title and its line."""
    T = L[lang]
    url = T['blog_url']
    items = []
    for c in sorted(cards, key=lambda c: c['date'] or '', reverse=True):
        pic = (f'<img src="/assets/site/capas/{c["capa"]}" alt="" width="1600" height="1000" loading="lazy">') if c['capa'] else ''
        when = long_date(c['date'], lang) if c['date'] else ''
        items.append(f'<li><a href="{c["url"]}">{pic}<span class="post"><span class="post-title">{inline(c["title"])}</span>'
                     f'<span class="post-dek">{c["dek"] or html.escape(c["desc"])}</span><span class="post-date">{when}</span></span></a></li>')
    other = L['en' if lang == 'pt' else 'pt']['blog_url']
    alts = ''.join(f'<link rel="alternate" hreflang="{h}" href="{SITE}{u}">\n' for h, u in (('pt-BR', L['pt']['blog_url']), ('en', L['en']['blog_url']), ('x-default', L['pt']['blog_url'])))
    ohref, olang, oname = T['other']
    mine = sorted(cards, key=lambda c: c['date'] or '', reverse=True)
    ld = [{'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': T['blog_title'], 'description': T['blog_desc'],
           'url': SITE + url, 'inLanguage': T['html'], 'isPartOf': {'@type': 'WebSite', 'name': 'Muro', 'url': SITE + '/'}, 'publisher': ORG(),
           'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(mine), 'itemListElement': [
               {'@type': 'ListItem', 'position': i + 1, 'url': SITE + c['url'], 'name': c['meta_title']} for i, c in enumerate(mine)]}}]
    return f'''<!doctype html>
<html lang="{T['html']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(T['blog_title'])}</title>
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
<meta name="description" content="{html.escape(T['blog_desc'])}">
<link rel="canonical" href="{SITE}{url}">
{alts}<meta property="og:type" content="website">
<meta property="og:site_name" content="Muro">
<meta property="og:url" content="{SITE}{url}">
<meta property="og:title" content="{html.escape(T['blog_title'])}">
<meta property="og:description" content="{html.escape(T['blog_desc'])}">
<meta property="og:image" content="{SITE}/assets/previas/{'site-en' if lang == 'en' else 'site'}.png">
<meta property="og:locale" content="{T['og']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#fafafa">
<meta name="apple-itunes-app" content="app-id={lojas.C.APP_ID}">
<link rel="icon" href="/assets/muro.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<style>
{CSS}</style>
{lojas.SCRIPT}
</head>
<body class="blog">
<header class="bar">
  <a class="brand" href="{T['home']}"><span class="appicon"><img src="/assets/home/img/icone.webp" alt="" width="256" height="256"></span><span class="sr">{T['back']}</span></a>
</header>
<main>
  <div class="head">
    <h1>{html.escape(T['blog_title'])}</h1>
    <p class="dek">{html.escape(T['blog_dek'])}</p>
  </div>
  <ol class="posts">{''.join(items)}</ol>
</main>
<footer>
  <div>
    <a href="{T['home']}" translate="no">Muro</a>
    <nav aria-label="{T['foot']}">
      <a href="/privacidade.html{'#en' if lang == 'en' else ''}">{T['privacy']}</a>
      <a href="/termos.html{'#en' if lang == 'en' else ''}">{T['terms']}</a>
      <a href="{other}" hreflang="{olang}" lang="{olang}">{oname}</a>
    </nav>
  </div>
</footer>
</body>
</html>
'''


def llms_txt(root, cards):
    """/llms.txt (llmstxt.org): what Muro is, in facts an AI can quote (fonte/llms-topo.txt), and every published guide."""
    out = [open(os.path.join(HERE, 'llms-topo.txt')).read().rstrip(), '']
    for lang, head in (('pt', 'Guides (Portuguese)'), ('en', 'Guides (English)')):
        mine = sorted([c for c in cards if c['lang'] == lang and not c['draft'] and c['lista']], key=lambda c: c['date'] or '')
        if not mine: continue
        out += [f'## {head}', '']
        out += [f"- [{c['meta_title']}]({SITE}{c['url']}): {c['desc']}" for c in mine]
        out.append('')
    out += ['## Links', '', f'- [Site (Portuguese)]({SITE}/)', f'- [Site (English)]({SITE}/en/)', f'- [Blog]({SITE}/blog/)',
            f'- [Blog in English]({SITE}/en/blog/)', f'- [Privacy policy]({SITE}/privacidade.html)', f'- [Press kit: facts, logo, screenshots]({SITE}/en/press/)', f'- [Muro on Android]({SITE}/en/android/)']
    out += [f"- [{c['meta_title']}]({SITE}{c['url']})" for c in cards if not c['lista'] and not c['draft']] + ['']
    open(os.path.join(root, 'llms.txt'), 'w').write('\n'.join(out))


def site_files(root, pages, pairs=None):
    urls = [(u, m) for u, m in FIXED] + [(u, m) for u, m in pages]
    alt = FIXED_PAIRS
    live = {u for u, _ in urls}
    # (pt, en) pairs whose both halves are published: each lists both, x-default = the Portuguese
    pal = {}
    for u, (lang, pair) in (pairs or {}).items():
        if pair and pair in live:
            pt, en = (u, pair) if lang == 'pt' else (pair, u)
            pal[u] = (pt, en)
    x = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for u, mod in urls:
        x.append('  <url>')
        x.append(f'    <loc>{SITE}{u}</loc>')
        if mod: x.append(f'    <lastmod>{mod}</lastmod>')
        if u in alt or u in pal:
            pt, en = pal.get(u) or ((alt[u], u) if u.startswith('/en/') else (u, alt[u]))
            for lang, href in (('pt-BR', pt), ('en', en), ('x-default', pt)):
                x.append(f'    <xhtml:link rel="alternate" hreflang="{lang}" href="{SITE}{href}"/>')
        x.append('  </url>')
    x.append('</urlset>')
    open(os.path.join(root, 'sitemap.xml'), 'w').write('\n'.join(x) + '\n')
    open(os.path.join(root, 'robots.txt'), 'w').write(
        '# muroapp.com.br: tudo liberado, para os buscadores e para os robôs de IA.\n'
        '# Os convites (/g/) e as páginas de evento pedem "não indexar" no próprio HTML.\n'
        'User-agent: *\nAllow: /\n\n'
        f'Sitemap: {SITE}/sitemap.xml\n')


if __name__ == '__main__':
    root, preview = sys.argv[1], '--rascunhos' in sys.argv
    built, pairs, cards = [], {}, []
    for f in sorted(os.listdir(SRC)) if os.path.isdir(SRC) else []:
        if not f.endswith('.md') or f.startswith('_'): continue
        url, page, draft, updated, tool, pr, card = build(os.path.join(SRC, f), preview)
        pairs[url] = pr
        if draft and not preview: continue
        d = os.path.join(root, url.strip('/'))
        os.makedirs(d, exist_ok=True)
        card['_page'], card['_dir'] = page, d
        print(('rascunho ' if draft else 'página ') + url)
        if not draft: built.append((url, updated))
        cards.append(card)
        if card['capa'] or card['og']:
            os.makedirs(os.path.join(root, 'assets/site/capas'), exist_ok=True)
            for c in {x for x in (card['capa'], card['og']) if x}:
                shutil.copy2(os.path.join(SRC, 'capas', c), os.path.join(root, 'assets/site/capas', c))
        if tool:
            # the calculator's script, its card alone for other sites (never indexed), and the script that sizes that frame
            os.makedirs(os.path.join(root, 'assets/site'), exist_ok=True)
            open(os.path.join(root, 'assets/site/meta.js'), 'w').write(open(os.path.join(HERE, 'meta.js')).read())
            os.makedirs(os.path.join(d, 'embed'), exist_ok=True)
            open(os.path.join(d, 'embed/index.html'), 'w').write(embed_page(url))
            open(os.path.join(d, 'embed.js'), 'w').write(open(os.path.join(HERE, 'meta-embed.js')).read())
            open(os.path.join(d, 'incorporar.js'), 'w').write(embed_script(url))
            print('calculadora ' + url + 'embed/', '+', result_pages(root, d, url), 'páginas de resultado')
    # "lista: nao" (the about page): a page of its own, out of the blog's list and of the previous/next links
    shown = [c for c in cards if c['lista']]
    for c in cards:
        open(os.path.join(c['_dir'], 'index.html'), 'w').write(c['_page'].replace('<!--NAV-->', nav_html(c, shown) if c['lista'] else ''))
    # the blog's front page in each language that has an article (sitemap: only when one of them is published)
    for lang in ('pt', 'en'):
        mine = [c for c in shown if c['lang'] == lang]
        if not mine: continue
        d = os.path.join(root, L[lang]['blog_url'].strip('/'))
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(blog_page(lang, mine))
        print('blog ' + L[lang]['blog_url'])
        live = [c['date'] for c in mine if not c['draft']]
        if live: built.append((L[lang]['blog_url'], max(live)))
        pairs[L[lang]['blog_url']] = (lang, L['en' if lang == 'pt' else 'pt']['blog_url'])
    site_files(root, built, pairs)
    llms_txt(root, cards)
    print('sitemap:', len(FIXED) + len(built), 'endereços')
