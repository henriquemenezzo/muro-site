#!/usr/bin/env python3
"""Auditoria 6/dez: correções invisíveis na home (pt e en). Roda numa raiz do site: auditoria.py <raiz>.
Serve também em versoes/centro-refino (mesmo HTML), antes de um publicar.py."""
import re, sys, pathlib
root = pathlib.Path(sys.argv[1])
for rel, pre in (("index.html", ""), ("en/index.html", "../")):
    f = root / rel; s = f.read_text(); o = s
    # 1. perguntas: <dd role="region"> não é permitido (e quebra a <dl>); o botão já diz o que abre (aria-controls)
    s = re.sub(r'<dd id="(qa-\d+)" role="region" aria-labelledby="qb-\d+">', r'<dd id="\1">', s)
    # 2. telas do celular: versão de 600 px pra telas de 1x–2x (as de 828 px ficam pro iPhone 3x)
    old = ("const pic = (n, how = 'lazy') => `<img ${how === 'later' ? 'data-' : ''}src=\"%sassets/home/img/c/${n}.webp\" alt=\"\" width=\"828\" height=\"1800\" decoding=\"async\"${how === 'lazy' ? ' loading=\"lazy\"' : ''}>`;" % pre)
    new = ("const pic = (n, how = 'lazy') => { const d = how === 'later' ? 'data-' : '', u = `%sassets/home/img/c/`;\n"
           "      return `<img ${d}srcset=\"${u}600/${n}.webp 600w, ${u}${n}.webp 828w\" sizes=\"280px\" ${d}src=\"${u}${n}.webp\" alt=\"\" width=\"828\" height=\"1800\" decoding=\"async\"${how === 'lazy' ? ' loading=\"lazy\"' : how === 'now' ? ' fetchpriority=\"high\"' : ''}>`; };" % pre)
    if old in s: s = s.replace(old, new)
    old2 = "el.querySelectorAll('img[data-src]').forEach(i => { i.src = i.dataset.src; });"
    new2 = "el.querySelectorAll('img[data-src]').forEach(i => { i.srcset = i.dataset.srcset; i.src = i.dataset.src; });"
    if old2 in s: s = s.replace(old2, new2)
    # 3. a primeira página do livro (o maior desenho da abertura no celular) já pedida pelo HTML, antes do script
    pl = (f'<link rel="preload" as="image" media="(max-width: 860px)" href="{pre}assets/home/img/c/papel-a.webp" '
          f'imagesrcset="{pre}assets/home/img/c/600/papel-a.webp 600w, {pre}assets/home/img/c/papel-a.webp 828w" imagesizes="280px" fetchpriority="high">\n')
    if 'rel="preload" as="image"' not in s:
        s = s.replace('<link rel="icon"', pl + '<link rel="icon"', 1)
    f.write_text(s); print(rel, "mudou" if s != o else "igual", s.count("600/"), s.count('role="region"'))
