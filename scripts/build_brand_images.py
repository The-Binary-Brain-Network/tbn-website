"""
Share pictures, favicon and app-icon PNGs, drawn from the brand book artwork
with headless Chrome. Needs Chrome and Pillow.
Run:  python scripts/build_brand_images.py CHROME_PATH TEMP_FOLDER
"""
import base64, os, re, subprocess, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME, TMP = sys.argv[1], os.path.abspath(sys.argv[2])
rd = lambda p: open(os.path.join(ROOT, p), 'rb').read()
uri = lambda p, t: 'data:%s;base64,%s' % (t, base64.b64encode(rd(p)).decode())
FONT = '<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">'

def draw(name, w, h, body, alpha=False):
    src = os.path.join(TMP, name + '.html'); out = os.path.join(TMP, name + '.png')
    open(src, 'w', encoding='utf-8').write('<!DOCTYPE html><meta charset="utf-8">%s<style>*{margin:0;box-sizing:border-box}body{width:%dpx;height:%dpx;overflow:hidden;position:relative}</style>%s' % (FONT, w, h, body))
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--user-data-dir=' + os.path.join(TMP, 'chrome-img'),
                    '--window-size=%d,%d' % (max(w, 500), h), '--virtual-time-budget=6000', '--screenshot=' + out] + (['--default-background-color=00000000'] if alpha else [])
                   + ['file:///' + src.replace('\\', '/')], check=True, capture_output=True)
    return Image.open(out).crop((0, 0, w, h))

MARK = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"{size}><defs><mask id="m" maskUnits="userSpaceOnUse" x="-100" y="-100" width="400" height="400"><rect x="-100" y="-100" width="400" height="400" fill="white"/>'
        '<path d="M74 20H76A10 10 0 0 1 76 40H74Z"/><path d="M74 50H77A15 15 0 0 1 77 80H74Z"/><path d="M46 20H44A10 10 0 0 0 44 40H46Z"/><path d="M46 50H43A15 15 0 0 0 43 80H46Z"/></mask></defs>{bg}'
        '<g fill="{c}" mask="url(#m)"><path d="M64 10H76A20 20 0 0 1 76 50H64Z"/><path d="M64 40H77A25 25 0 0 1 77 90H64Z"/><path d="M64 10H74V90H64Z"/><path d="M56 10H44A20 20 0 0 0 44 50H56Z"/><path d="M56 40H43A25 25 0 0 0 43 90H56Z"/><path d="M46 10H56V90H46Z"/></g>'
        '<rect x="56" y="40" width="8" height="10" fill="#FF0000"/></svg>')
open(os.path.join(ROOT, 'favicon.svg'), 'w', encoding='utf-8', newline='\n').write(MARK.format(vb='16 6 88 88', size='', bg='', c='#2E4DA7'))
tile = MARK.format(vb='0 -10 120 120', size=' width="512" height="512"', bg='<rect x="0" y="-10" width="120" height="120" fill="#fff"/>', c='#2E4DA7')
im = draw('icon', 512, 512, tile).convert('RGB')
im.resize((180, 180), Image.LANCZOS).save(os.path.join(ROOT, 'apple-touch-icon.png'), optimize=True)
fav = draw('fav', 256, 256, MARK.format(vb='16 6 88 88', size=' width="256" height="256"', bg='', c='#2E4DA7'), True)
fav.save(os.path.join(ROOT, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
draw('logo', 1200, 330, '<body style="background:#fff"><img style="position:absolute;left:40px;top:32px;width:1120px" src="%s">' % uri('assets/brand/bbn-lockup-color.svg', 'image/svg+xml')).convert('RGB').save(os.path.join(ROOT, 'assets/brand/bbn-logo.png'), optimize=True)

def og(name, ground, ink, top, line, shot):
    body = ('<body style="background:%s;color:%s;font-family:Space Grotesk">%s<div style="position:absolute;left:64px;top:236px;width:500px;font-weight:700;font-size:60px;line-height:1.06;letter-spacing:-.03em">%s</div>'
            '<div style="position:absolute;left:64px;bottom:54px;font:400 24px Poppins;opacity:.8">tbn.tbbn.in</div>'
            '<img src="%s" style="position:absolute;left:610px;top:96px;width:1040px;border-radius:12px;box-shadow:0 24px 60px rgba(0,0,0,.35)">'
            % (ground, ink, top, line, uri('assets/screens/%s.webp' % shot, 'image/webp')))
    draw(name, 1200, 630, body).convert('RGB').save(os.path.join(ROOT, name + '.png'), optimize=True)

lock = lambda k, n: ('<div style="position:absolute;left:64px;top:60px;display:flex;align-items:center;gap:20px"><img src="%s" width="80" height="80"><div style="font-weight:700;font-size:46px;letter-spacing:-.02em;line-height:1">%s'
                     '<div style="font:400 20px Poppins;letter-spacing:0;opacity:.8;margin-top:8px">by Binary Brain</div></div></div>' % (uri(k + '-icon.svg', 'image/svg+xml'), n))
og('og-tbn', '#0F1A3A', '#fff', '<img style="position:absolute;left:64px;top:60px;width:300px" src="%s">' % uri('assets/brand/bbn-lockup-white.svg', 'image/svg+xml'), 'Software that keeps work moving.', 'slate-room-board')
og('og-folio', '#0E1015', '#fff', lock('folio', 'Folio'), 'Every food order on the right room’s bill.', 'folio-invoices')
og('og-pass', '#1F141A', '#fff', lock('pass', 'Pass'), 'Restaurant billing that keeps working.', 'pass-quick-bill')
og('og-slate', '#0B3F3B', '#fff', lock('slate', 'Slate'), 'Your front desk, on your phone too.', 'slate-room-board')
print('brand images written')
