# python3 sync_en.py <versoes/centro-refino> — copies the Portuguese page's style and script into the English page,
# with the English page's paths (../) and words (the Foco pill's "Done", the notification).
import sys
D = sys.argv[1]
pt = open(f'{D}/index.html').read(); en = open(f'{D}/en/index.html').read()
def cut(s, a, b, last=False):
    i = s.index(a); j = s.rindex(b) if last else s.index(b); return i, j
i, j = cut(pt, '<style>', '</style>'); style = pt[i:j]
i2, j2 = cut(en, '<style>', '</style>'); en = en[:i2] + style + en[j2:]
i, j = cut(pt, '<script>\n// Everything runs in its own scope', '</script>', True); js = pt[i:j]
for a, b in [('src="img/', 'src="../img/'), ('poster="img/', 'poster="../img/'), ('src="video/', 'src="../video/'), ('data-anim="anim/', 'data-anim="../anim/')]:
    js = js.replace(a, b)
def rep(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:80]); return s.replace(a, b)
js = rep(js, "<b>Seus apps foram desbloqueados</b><span>Você leu as 3 páginas de hoje.</span></div><time>agora</time>",
         "<b>Your apps are unlocked</b><span>You read today’s 3 pages.</span></div><time>now</time>")
js = rep(js, "const DONE = 'Feito';", "const DONE = 'Done';")
assert '"img/' not in js and "'img/" not in js
i2, j2 = cut(en, '<script>\n// Everything runs in its own scope', '</script>', True); en = en[:i2] + js + en[j2:]
open(f'{D}/en/index.html', 'w').write(en); print('en synced')
