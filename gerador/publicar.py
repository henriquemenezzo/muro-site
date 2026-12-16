# python3 publicar.py <versoes/centro-refino> <site root (a clean worktree of origin/main)>
# Copies the home (pt), /en/ and the legal pages into the site root, with images and clips under assets/home/.
import re, sys, os, shutil
SRC, W = sys.argv[1], sys.argv[2]
os.makedirs(f'{W}/assets/home/img', exist_ok=True); os.makedirs(f'{W}/assets/home/video', exist_ok=True)
LOCAL = '/assets/home/'
def own(s):
    # on the live site the font and the smooth-scroll library come from the site itself, not from other servers
    s = s.replace("'https://cdn.jsdelivr.net/npm/lenis@1.3.4/dist/lenis.min.js'", "'" + LOCAL + "lenis.min.js'")
    import re as _re
    s = _re.sub(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">\n?', '', s)
    s = _re.sub(r'<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin>\n?', '', s)
    s = _re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?family=Playfair\+Display[^"]*">',
                '<style>@font-face{font-family:"Playfair Display";font-style:italic;font-weight:400;font-display:swap;src:url(' + LOCAL + 'fonts/playfair-italic-leiard.woff2) format("woff2")}</style>', s)
    return s
def assets(s, up):
    for q in ('"', '`'):
        s = s.replace(f'{q}{up}img/', f'{q}{up}assets/home/img/').replace(f'{q}{up}video/', f'{q}{up}assets/home/video/').replace(f'{q}{up}anim/', f'{q}{up}assets/home/anim/')
    return s
s = open(f'{SRC}/index.html').read()
s = s.replace('href="../../assets/muro.svg"', 'href="assets/muro.svg"').replace('href="../../apple-touch-icon.png"', 'href="apple-touch-icon.png"')
s = own(assets(s, ''))
# links that still come by #en (the old home switched language in place) open the English page
M = '<script>\n// Everything runs in its own scope'
assert s.count(M) == 1
s = s.replace(M, '<script>if (location.hash === \'#en\') location.replace(\'en/\');</script>\n' + M, 1)
assert '../../' not in s and not re.search(r'["`](img|video)/', s)
open(f'{W}/index.html', 'w').write(s)
e = open(f'{SRC}/en/index.html').read()
e = e.replace('href="../../../assets/muro.svg"', 'href="../assets/muro.svg"').replace('href="../../../apple-touch-icon.png"', 'href="../apple-touch-icon.png"')
e = own(assets(e, '../'))
e = e.replace('<meta property="og:image" content="https://muroapp.com.br/assets/previas/site.png">', '<meta property="og:image" content="https://muroapp.com.br/assets/previas/site-en.png">')
assert '../../' not in e and not re.search(r'["`](\.\./)?(img|video)/', e)
os.makedirs(f'{W}/en', exist_ok=True); open(f'{W}/en/index.html', 'w').write(e)
for f in ['privacidade.html', 'termos.html', 'excluir-conta.html']:
    t = open(f'{SRC}/{f}').read()
    t = t.replace('href="../../assets/muro.svg"', 'href="assets/muro.svg"').replace('href="../../apple-touch-icon.png"', 'href="apple-touch-icon.png"')
    t = assets(t, '')
    assert '../../' not in t, f
    open(f'{W}/{f}', 'w').write(t)
txt = ''.join(open(f'{W}/{p}').read() for p in ['index.html', 'en/index.html'] + ['privacidade.html', 'termos.html', 'excluir-conta.html'])
os.makedirs(f'{W}/assets/home/anim', exist_ok=True); os.makedirs(f'{W}/assets/home/fonts', exist_ok=True)
for f in os.listdir(f'{SRC}/anim'): shutil.copy2(f'{SRC}/anim/{f}', f'{W}/assets/home/anim/{f}')
for f, dst in [(f'{SRC}/vendor/lenis.min.js', f'{W}/assets/home/lenis.min.js'), (f'{SRC}/vendor/playfair-italic-leiard.woff2', f'{W}/assets/home/fonts/playfair-italic-leiard.woff2')]:
    shutil.copy2(f, dst)
for d in ('img', 'video'):
    for f in os.listdir(f'{SRC}/{d}'):
        if f.startswith('escudo'): continue
        src = f'{SRC}/{d}/{f}'
        if os.path.isdir(src): shutil.copytree(src, f'{W}/assets/home/{d}/{f}', dirs_exist_ok=True)
        else: shutil.copy2(src, f'{W}/assets/home/{d}/{f}')
shutil.copy2(f'{SRC}/favicon.ico', f'{W}/favicon.ico')
# then the text pages, the sitemap and robots.txt, and last the store campaigns and medir.js on every page of ours
import subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, f'{HERE}/paginas.py', W], check=True)
subprocess.run([sys.executable, f'{HERE}/lojas.py', W], check=True)
print('ok')
