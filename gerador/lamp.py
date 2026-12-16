# The two pauses between sections: one hanging lamp, its light on a book.
# python3 lamp.py open|closed  -> prints the <svg>. Greys only, no outlines, a contact shadow under the book.
import sys

def svg(kind, k):
    lamp = f'''
  <defs>
    <linearGradient id="sh{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a4a4a"/><stop offset="1" stop-color="#1e1e1e"/></linearGradient>
    <linearGradient id="cn{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset=".75" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <radialGradient id="rm{k}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#000" stop-opacity=".07"/><stop offset=".55" stop-color="#000" stop-opacity=".045"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
    <linearGradient id="pl{k}" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#e2e2e2"/><stop offset=".25" stop-color="#efefef"/><stop offset="1" stop-color="#f7f7f7"/></linearGradient>
    <linearGradient id="pr{k}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#e2e2e2"/><stop offset=".25" stop-color="#efefef"/><stop offset="1" stop-color="#f7f7f7"/></linearGradient>
    <linearGradient id="cv{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6a6a6a"/><stop offset="1" stop-color="#4a4a4a"/></linearGradient>
    <radialGradient id="gl{k}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
    <filter id="b8{k}" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="7"/></filter>
    <filter id="b3{k}" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="3"/></filter>
  </defs>
  <ellipse cx="180" cy="190" rx="176" ry="104" fill="url(#rm{k})"/>
  <line x1="180" y1="0" x2="180" y2="66" stroke="#bdbdbd" stroke-width="1"/>
  <rect x="176.5" y="62" width="7" height="9" rx="2" fill="#4d4d4d"/>
  <path class="lit" d="M152 103 L208 103 L304 266 L56 266 Z" fill="url(#cn{k})" filter="url(#b8{k})"/>
  <path d="M146 104 C146 84 160 70 180 70 C200 70 214 84 214 104 Z" fill="url(#sh{k})"/>
  <ellipse cx="180" cy="104" rx="34" ry="3.6" fill="#262626"/>
  <ellipse class="lit" cx="180" cy="104.6" rx="25" ry="2.4" fill="#fff"/>
'''
    if kind == 'open':
        lines = ''.join(f'<path d="M{104+0*i} {243+4.4*i} C126 {239+4.4*i} 150 {240+4.4*i} 170 {247+4.4*i}" />' for i in range(3)) + \
                ''.join(f'<path d="M190 {247+4.4*i} C210 {240+4.4*i} 234 {239+4.4*i} 256 {243+4.4*i}" />' for i in range(3))
        book = f'''
  <ellipse cx="180" cy="270" rx="100" ry="7" fill="#000" opacity=".13" filter="url(#b3{k})"/>
  <path d="M94 254 C122 249 158 252 180 262 L180 267 C158 257 122 254 92 259 Z" fill="#d2d2d2"/>
  <path d="M266 254 C238 249 202 252 180 262 L180 267 C202 257 238 254 268 259 Z" fill="#d2d2d2"/>
  <path d="M180 250 C160 238 124 233 96 238 L94 254 C122 249 158 252 180 262 Z" fill="url(#pl{k})"/>
  <path d="M180 250 C200 238 236 233 264 238 L266 254 C238 249 202 252 180 262 Z" fill="url(#pr{k})"/>
  <g fill="none" stroke="#d3d3d3" stroke-width="1.1" stroke-linecap="round">{lines}</g>
  <ellipse class="lit" cx="180" cy="248" rx="66" ry="11" fill="url(#gl{k})"/>
'''
    else:
        book = f'''
  <ellipse cx="180" cy="270" rx="84" ry="6.5" fill="#000" opacity=".16" filter="url(#b3{k})"/>
  <path d="M126 250 L234 250 L236 264 C236 266 235 267 233 267 L127 267 C125 267 124 266 124 264 Z" fill="#dcdcdc"/>
  <g stroke="#cbcbcb" stroke-width=".7"><line x1="128" y1="254" x2="233" y2="254"/><line x1="128" y1="257.5" x2="233" y2="257.5"/><line x1="128" y1="261" x2="234" y2="261"/></g>
  <path d="M124 264 L124 266.5 C124 268 125 269 127 269 L233 269 C235 269 236 268 236 266.5 L236 264 Z" fill="#5a5a5a"/>
  <path d="M134 232 L226 232 C230 232 232 233.5 233 236 L237 248 C237.6 250 236.4 251.5 234 251.5 L126 251.5 C123.6 251.5 122.4 250 123 248 L127 236 C128 233.5 130 232 134 232 Z" fill="url(#cv{k})"/>
  <path d="M214 251 L214 279 L217.5 275.5 L221 279 L221 251 Z" fill="#8f8f8f"/>
  <ellipse class="lit lit-soft" cx="180" cy="241" rx="46" ry="7" fill="url(#gl{k})"/>
'''
    return f'<svg class="lamp" viewBox="0 0 360 290" aria-hidden="true" focusable="false">{lamp}{book}</svg>'

if __name__ == '__main__':
    kind = sys.argv[1]
    print(svg(kind, 'a' if kind == 'open' else 'b'))
