"""Inline card assets into carnets_template.html -> Hacer Carnets.html"""
import sys, io, base64
from pathlib import Path
from PIL import Image
S = Path(sys.argv[1]); OUT = Path(sys.argv[2])
A = S / 'out' / 'card_assets'

def enc(name, width, fmt):
    im = Image.open(A / name)
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    if fmt == 'JPEG':
        im.convert('RGB').save(b, 'JPEG', quality=82)
        return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
    im.save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

html = (S / 'carnets_template.html').read_text(encoding='utf-8')
for key, val in {'__BG__': enc('bg.jpg', 1100, 'JPEG'), '__LOGO__': enc('logo.png', 360, 'PNG'),
                 '__SIG__': enc('sig.png', 500, 'PNG'), '__LOGOBW__': enc('logo_bw.png', 400, 'PNG')}.items():
    html = html.replace(key, val)
assert '__' not in html.split('<script>')[0].replace('__LOGO__', ''), 'placeholder left'
OUT.write_text(html, encoding='utf-8')
print('ok', OUT, len(html))
