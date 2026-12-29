# python3 lojas.py <site root> [more pages relative to the root…]
# Run by publicar.py as its last step. From config.py, on this session's pages (growth/BACKLOG.md §8):
#   1. every store link marked with data-ct="<campaign>" gets its campaign (growth/METRICS.md §4);
#      inside a script, a store URL followed by /* ct:<campaign> */ gets it too;
#   2. /assets/site/medir.js is written, and each page loads it;
#   3. the search-engine verification tags go in the home, when they exist.
# Running it again gives the same result.
import os, re, sys
from html import unescape
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config as C

# The pages of the Web session. /<parceiro>/ (iOS, via gerar.py) and .well-known/ are never touched.
OWN = ['index.html', 'en/index.html', 'privacidade.html', 'termos.html', 'excluir-conta.html',
       'foco/index.html', 'liga/index.html', 'buscar/index.html', 'g/index.html', '404.html',
       'android/index.html', 'en/android/index.html', 'imprensa/index.html', 'en/press/index.html', 'criadores/index.html', 'en/creators/index.html']
# partner pages without an offer code yet (gerador/parceiro_desafio.py, P6 of 29/dec)
OWN += [f'{s}/index.html' for s in ('leitoroculto', 'carolfachinello', 'ocaradoslivros', 'filosofiaaforismo', 'reisimao',
                                     'bookstagramdatay', 'compartilhandoleituras', 'oquevailerhoje', 'servinoreads')]

# utm_medium by the first word of the campaign (METRICS §4)
MEDIUM = {'site': 'web', 'parceiro': 'criador', 'instagram': 'social', 'tiktok': 'social',
          'linkedin': 'social', 'threads': 'social', 'youtube': 'social', 'imprensa': 'imprensa', 'diretorio': 'diretorio', 'anuncio': 'pago',
          'reddit': 'social', 'x': 'social', 'whatsapp': 'social', 'facebook': 'social', 'email': 'email', 'producthunt': 'diretorio', 'qr': 'offline'}

CAMPAIGN = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')


def store_url(url, ct):
    """The store URL with this campaign: pt+ct+mt on the App Store (once PT exists), referrer on Google Play."""
    assert CAMPAIGN.match(ct) and len(ct) <= 40, ct
    u = urlsplit(unescape(url))
    q = [(k, v) for k, v in parse_qsl(u.query) if k not in ('pt', 'ct', 'mt', 'referrer')]
    if u.netloc == 'apps.apple.com':
        if C.PT:
            q += [('pt', C.PT), ('ct', ct), ('mt', '8')]
    elif u.netloc == 'play.google.com':
        source = ct.split('-')[0]
        q += [('referrer', urlencode([('utm_source', source), ('utm_medium', MEDIUM.get(source, 'web')), ('utm_campaign', ct)]))]
    else:
        raise ValueError(f'not a store link: {url}')
    return urlunsplit((u.scheme, u.netloc, u.path, urlencode(q), u.fragment))


def tag_links(s):
    def anchor(m):
        a = m.group(0)
        ct = re.search(r'\bdata-ct="([^"]+)"', a).group(1)
        return re.sub(r'\bhref="([^"]+)"', lambda h: 'href="' + store_url(h.group(1), ct).replace('&', '&amp;') + '"', a, count=1)
    s = re.sub(r'<a\b[^>]*\bdata-ct="[^"]+"[^>]*>', anchor, s)
    # in scripts: 'https://apps.apple.com/…' /* ct:site-perfil */
    s = re.sub(r"'(https://(?:apps\.apple|play\.google)\.com/[^']*)'(\s*/\* ct:([a-z0-9-]+) \*/)",
               lambda m: "'" + store_url(m.group(1), m.group(3)) + "'" + m.group(2), s)
    return s


SCRIPT = '<script src="/assets/site/medir.js" defer></script>'

def with_script(s):
    if SCRIPT in s: return s
    assert s.count('</head>') == 1
    return s.replace('</head>', SCRIPT + '\n</head>', 1)


def verification(s):
    s = re.sub(r'<meta name="(google-site-verification|msvalidate\.01)" content="[^"]*">\n', '', s)
    tags = ''
    if C.GOOGLE_VERIFICATION: tags += f'<meta name="google-site-verification" content="{C.GOOGLE_VERIFICATION}">\n'
    if C.BING_VERIFICATION: tags += f'<meta name="msvalidate.01" content="{C.BING_VERIFICATION}">\n'
    return s.replace('<meta charset="utf-8">\n', '<meta charset="utf-8">\n' + tags, 1)


def page(root, rel):
    p = os.path.join(root, rel)
    s = open(p).read()
    t = with_script(tag_links(s))
    if rel == 'index.html': t = verification(t)
    if t != s: open(p, 'w').write(t)


def medir(root):
    js = open(os.path.join(HERE, 'medir.js')).read()
    assert re.fullmatch(r'(GTM-[A-Z0-9]+)?', C.GTM) and re.fullmatch(r'\d*', C.PT)
    js = js.replace("'%GTM%'", repr(C.GTM)).replace("'%PT%'", repr(C.PT))
    os.makedirs(os.path.join(root, 'assets/site'), exist_ok=True)
    open(os.path.join(root, 'assets/site/medir.js'), 'w').write(js)


if __name__ == '__main__':
    root = sys.argv[1]
    for rel in OWN + sys.argv[2:]:
        if os.path.exists(os.path.join(root, rel)): page(root, rel)
    medir(root)
    print('lojas ok', 'PT' if C.PT else 'sem PT', C.GTM or 'sem GTM')
