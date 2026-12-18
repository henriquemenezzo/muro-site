# python3 redirecionar.py <site root>
# /b/<valor>/: one link for bios and posts. On an iPhone it opens the App Store, on Android the Play Store, both with the
# campaign of that value (ct / utm_campaign = <valor>); on a computer it opens the home with ?utm_… so medir.js passes it on.
# noindex, out of the sitemap. Add a value to VALORES and publish again.
import os, sys, html, json
from urllib.parse import quote
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lojas, config as C

VALORES = ['instagram-bio', 'instagram-stories', 'tiktok-bio', 'threads-bio', 'linkedin-bio', 'youtube', 'youtube-bio',
           'reddit', 'x-bio', 'facebook', 'whatsapp', 'email', 'producthunt', 'qr']

PAGE = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>Muro</title><link rel="icon" href="/assets/muro.svg" type="image/svg+xml">
<script>(()=>{{const ua=navigator.userAgent||'';const ios=/iPhone|iPad|iPod/.test(ua)||(/Macintosh/.test(ua)&&navigator.maxTouchPoints>1);
const and=/Android/.test(ua);location.replace(ios?{apple}:and?{play}:{home});}})();</script>
<style>body{{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#fafafa;font:16px/1.5 -apple-system,'Helvetica Neue',Arial,sans-serif;color:#141414}}a{{color:#141414;margin:0 10px}}</style>
</head><body><noscript><p><a href="{apple_h}">App Store</a><a href="{play_h}">Google Play</a><a href="{home_h}">muroapp.com.br</a></p></noscript></body></html>
"""

# Short links at the root, for the bios (Social media, 18/dez): /<alias>/ → campaign, utm_medium=bio.
# Never a name the app uses: /@…, /g/, /foco, /liga, /buscar, /.well-known, the partners' folders.
ALIASES = {'ig': 'instagram-bio', 'tt': 'tiktok-bio'}

def write(root, rel, v, medium=None):
    assert lojas.CAMPAIGN.match(v) and len(v) <= 40, v
    src = v.split('-')[0]; medium = medium or lojas.MEDIUM.get(src, 'web')
    apple = lojas.store_url(f'https://apps.apple.com/br/app/apple-store/id{C.APP_ID}', v)
    play = f'https://play.google.com/store/apps/details?id={C.PLAY_ID}&referrer=' + quote(f'utm_source={src}&utm_medium={medium}&utm_campaign={v}', safe='')
    home = f'/?utm_source={src}&utm_medium={medium}&utm_campaign={v}'
    d = os.path.join(root, rel); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w').write(PAGE.format(apple=json.dumps(apple), play=json.dumps(play), home=json.dumps(home),
        apple_h=html.escape(apple), play_h=html.escape(play), home_h=html.escape(home)))

def build(root):
    for a, v in ALIASES.items():
        assert not a.startswith(('@', 'g', 'foco', 'liga', 'buscar', '.')) and not os.path.exists(os.path.join(root, a, 'index.html')) or open(os.path.join(root, a, 'index.html')).read().startswith('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex'), a
        write(root, a, v, 'bio')
    for v in VALORES:
        write(root, os.path.join('b', v), v)
    print('redirecionamentos:', len(ALIASES), 'curtos +', len(VALORES), 'em /b/')

def _old(root):
    for v in VALORES:
        assert lojas.CAMPAIGN.match(v) and len(v) <= 40, v
        apple = lojas.store_url(f'https://apps.apple.com/br/app/apple-store/id{C.APP_ID}', v)
        play = lojas.store_url(f'https://play.google.com/store/apps/details?id={C.PLAY_ID}', v)
        src = v.split('-')[0]
        home = '/?' + '&'.join([f'utm_source={src}', f'utm_medium={lojas.MEDIUM.get(src, "web")}', f'utm_campaign={v}'])
        d = os.path.join(root, 'b', v); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(PAGE.format(apple=json.dumps(apple), play=json.dumps(play), home=json.dumps(home),
            apple_h=html.escape(apple), play_h=html.escape(play), home_h=html.escape(home)))
    print('redirecionamentos /b/:', len(VALORES))

if __name__ == '__main__':
    build(sys.argv[1])
