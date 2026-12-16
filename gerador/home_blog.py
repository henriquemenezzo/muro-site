# python3 home_blog.py <site root or versoes/centro-refino>  (3/dez, his ask)
# On the home, pt and en: no opening animation (the leaves opening before the page), and a quiet "Blog" link
# on the right of the top bar and first in the footer. Running it again changes nothing.
import sys, os
root = sys.argv[1]
OLD = "  if (!reduce && scrollY < 40) {"
NEW = "  if (false) { // the opening animation was taken out on 3/dec (he asked); the code stays for now"
CSS = "  .bar{position:relative}\n  .bar-blog{position:absolute;right:var(--side);top:50%;transform:translateY(-50%);padding:10px 0;color:#9b9b9b;font-size:15px;text-decoration:none}\n  .bar-blog:hover{color:#eeeeee}\n"
for rel in ('index.html', 'en/index.html'):
    p = os.path.join(root, rel)
    s = open(p).read()
    if OLD in s: s = s.replace(OLD, NEW, 1)
    assert NEW in s, rel
    if 'class="bar-blog"' not in s:
        a = s.index('<header class="bar">'); b = s.index('</header>', a)
        s = s[:b] + '  <a class="bar-blog" href="blog/">Blog</a>\n' + s[b:]
        f = s.index('<footer>'); n = s.index('<nav aria-label=', f); n = s.index('>', n) + 1
        s = s[:n] + '\n      <a href="blog/">Blog</a>' + s[n:]
        st = s.rindex('</style>', 0, s.index('</head>'))
        s = s[:st] + CSS + s[st:]
    open(p, 'w').write(s)
    print('home ok', rel)

# 4/dec, his ask: the opening's animation stays, but in the top icon itself (the leaves open from the spine where the
# icon already is), and everything on the way in comes out of a soft blur: the titles letter by letter, then the rest.
MARK = '<!-- top icon drawn (4/dec) -->'
CSS2 = '''  /* 4/dec: the top icon drawn like the real one, its leaves opening in place; titles letter by letter out of a blur */
  .bar .appicon.drawn{display:grid;place-items:center;background:linear-gradient(180deg,#191919 0%,#0d0d0d 52%,#030303 100%)}
  .bar .appicon.drawn .splash-mark{width:41.6%}
  .bar .appicon.drawn{animation:icon-in .9s var(--rv-ease) .05s backwards}
  .rv-m{overflow:visible}
  .rv-c{display:inline-block}
  .rv [data-rv-words] .rv-w{translate:none}
  .rv [data-rv-words] .rv-c{opacity:0;filter:blur(10px);translate:0 .18em;
       transition:opacity 1.3s var(--rv-ease) calc(var(--rd,0s) + var(--c) * 22ms),filter 1.3s var(--rv-ease) calc(var(--rd,0s) + var(--c) * 22ms),translate 1.3s var(--rv-ease) calc(var(--rd,0s) + var(--c) * 22ms)}
  .rv [data-rv-words].on .rv-c{opacity:1;filter:none;translate:0 0}
  @media (prefers-reduced-motion:reduce){.splash-mark path[class],.bar .appicon.drawn{animation:none}.rv [data-rv-words] .rv-c{opacity:1;filter:none;translate:none;transition:none}}
'''
OLDW = "const w = document.createElement('span'); w.className = 'rv-w'; w.textContent = t; w.style.setProperty('--i', i++);"
NEWW = ("const w = document.createElement('span'); w.className = 'rv-w'; w.style.setProperty('--i', i++);\n"
        "          [...t].forEach(ch => { const c = document.createElement('span'); c.className = 'rv-c'; c.textContent = ch; c.style.setProperty('--c', k++); w.append(c); });")
for rel in ('index.html', 'en/index.html'):
    p = os.path.join(root, rel)
    s = open(p).read()
    if MARK not in s:
        # the leaves, taken from the old opening's icon
        a = s.index('<svg class="splash-mark"'); b = s.index('</svg>', a) + len('</svg>')
        svg = s[a:b]
        h = s.index('<header class="bar">'); e = s.index('</header>', h)
        bar = s[h:e]
        i0 = bar.index('<span class="appicon">'); i1 = bar.index('</span>', i0) + len('</span>')
        bar = bar[:i0] + '<span class="appicon drawn">' + svg + '</span>' + bar[i1:]
        s = s[:h] + MARK + '\n' + bar + s[e:]
        assert s.count(OLDW) == 1, rel
        s = s.replace(OLDW, NEWW, 1)
        s = s.replace("document.querySelectorAll('[data-rv-words]').forEach(el => {\n    let i = 0;",
                      "document.querySelectorAll('[data-rv-words]').forEach(el => {\n    let i = 0, k = 0;", 1)
        assert 'let i = 0, k = 0;' in s, rel
        st = s.rindex('</style>', 0, s.index('</head>'))
        s = s[:st] + CSS2 + s[st:]
        open(p, 'w').write(s)
        print('home icon+blur ok', rel)

# the hero must be painted hidden once before it is told to come in, or nothing animates (the opening used to give it that time)
OLDR = "} else { splash.remove(); reveals(); }"
NEWR = "} else { splash.remove(); requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(reveals, 120))); }"
for rel in ('index.html', 'en/index.html'):
    p = os.path.join(root, rel)
    s = open(p).read()
    if NEWR not in s:
        assert s.count(OLDR) == 1, rel
        open(p, 'w').write(s.replace(OLDR, NEWR, 1))
        print('hero timing ok', rel)
