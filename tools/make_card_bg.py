"""New card background: same idea as the old one (NYC skyline, Brooklyn Bridge, US flag, NY seal, golden sunset
lights) drawn clean and light so the card text stays readable. CR80 card 3.375 x 2.125 in -> 1350 x 850 px."""
import math, random, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance

S = Path(sys.argv[1])
OUTW, OUTH = 1350, 850
K = 2
W, H = OUTW * K, OUTH * K
PPI = OUTW / 3.375 * K
HZ = 0.64 * H                     # waterline
random.seed(11)

def lerp(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))
def vgrad(stops, h=H, w=W):
    col = Image.new('RGB', (1, h))
    for y in range(h):
        t = y / (h - 1)
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if p0 <= t <= p1: col.putpixel((0, y), lerp(c0, c1, (t - p0) / ((p1 - p0) or 1))); break
    return col.resize((w, h))
def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def fade(lay, alpha): lay.putalpha(lay.getchannel('A').point(lambda v: round(v * alpha))); return lay
def radial(cx, cy, rx, ry, blur):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur))

# ---- 1. sunset sky + water base
sky = vgrad([(0, (86, 146, 214)), (.30, (165, 205, 240)), (.52, (250, 226, 196)), (.64, (255, 200, 130)),
             (.645, (238, 170, 96)), (.80, (214, 150, 92)), (1, (196, 132, 86))]).convert('RGBA')
img = sky
# sun glow behind the skyline (right of centre, behind One WTC)
glow = Image.new('RGBA', (W, H), (255, 236, 170, 255)); glow.putalpha(radial(.60 * W, HZ - .04 * H, .40 * W, .26 * H, 160))
img.alpha_composite(glow)
core = Image.new('RGBA', (W, H), (255, 250, 225, 255)); core.putalpha(radial(.60 * W, HZ - .02 * H, .10 * W, .07 * H, 60))
img.alpha_composite(core)

# ---- 2. US flag waving in the top-left, shaded, fading out
FW, FH = int(1.25 * W), int(.80 * H)
flat = Image.new('RGBA', (FW, FH), (255, 255, 255, 255)); fd = ImageDraw.Draw(flat)
sh = FH / 13
for i in range(0, 13, 2): fd.rectangle([0, i * sh, FW, (i + 1) * sh], fill=(191, 13, 48, 255))
cw, ch = FW * .40, sh * 7
fd.rectangle([0, 0, cw, ch], fill=(28, 52, 120, 255))
def star(d, cx, cy, r):
    d.polygon([(cx + (r if k % 2 == 0 else r * .4) * math.cos(-math.pi / 2 + k * math.pi / 5),
                cy + (r if k % 2 == 0 else r * .4) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)],
              fill=(255, 255, 255, 255))
for r in range(9):
    n = 6 if r % 2 == 0 else 5
    for c in range(n):
        star(fd, cw * (c + (1 if r % 2 else .5)) / 6, ch * (r + .5) / 9, sh * .28)
# wave: shift each column vertically + shade by slope
waved = Image.new('RGBA', (FW, FH + 200), (0, 0, 0, 0))
shade = Image.new('L', (FW, FH + 200), 128)
amp, k = 55, 2 * math.pi * 1.6 / FW
for x in range(FW):
    dy = amp * math.sin(k * x + .4) + x * .06
    waved.paste(flat.crop((x, 0, x + 1, FH)), (x, int(100 + dy)))
    s = 128 + int(70 * math.cos(k * x + .4))
    shade.paste(s, (x, 0, x + 1, FH + 200))
a = waved.getchannel('A')
lite = Image.new('RGBA', waved.size, (255, 255, 255, 255)); lite.putalpha(shade.point(lambda v: max(0, v - 128) * 70 // 70))
dark = Image.new('RGBA', waved.size, (0, 0, 0, 255)); dark.putalpha(shade.point(lambda v: max(0, 128 - v) * 55 // 70))
waved.alpha_composite(lite); waved.alpha_composite(dark)
waved.putalpha(a)
waved = waved.rotate(-6, resample=Image.BICUBIC, expand=False)
fl = layer(); fl.paste(waved, (int(-.12 * W), int(-.22 * H)), waved)
m = radial(.10 * W, -.05 * H, .80 * W, .62 * H, 180)
fl.putalpha(ImageChops.multiply(fl.getchannel('A'), m))
img.alpha_composite(fade(fl.filter(ImageFilter.GaussianBlur(1.5)), .42))

# ---- 3. skyline: far layer (hazy) and near layer (navy gradient, lit windows)
def tower(d, x, w, h, kind, fill):
    b, t = HZ, HZ - h
    if kind == 'wtc':
        d.polygon([(x, b), (x + w, b), (x + w * .78, t), (x + w * .22, t)], fill=fill)
        d.rectangle([x + w * .47, t - h * .30, x + w * .53, t], fill=fill)
    elif kind == 'esb':
        for f0, f1, top in ((0, 1, .22), (.12, .88, .12), (.28, .72, .04), (.40, .60, -.02)):
            d.rectangle([x + w * f0, t + h * top, x + w * f1, b], fill=fill)
        d.rectangle([x + w * .47, t - h * .22, x + w * .53, t], fill=fill)
    elif kind == 'chrysler':
        d.rectangle([x, t + h * .16, x + w, b], fill=fill)
        for i in range(4):
            d.ellipse([x + w * (.08 + i * .06), t + h * (.02 + i * .04), x + w * (.92 - i * .06), t + h * (.30 + i * .02)], fill=fill)
        d.polygon([(x + w * .44, t + h * .05), (x + w * .56, t + h * .05), (x + w * .5, t - h * .20)], fill=fill)
    elif kind == 'slant':
        d.polygon([(x, b), (x + w, b), (x + w, t + h * .12), (x, t)], fill=fill)
    else:
        d.rectangle([x, t, x + w, b], fill=fill)
        if random.random() < .35: d.rectangle([x + w * .25, t - h * .06, x + w * .75, t], fill=fill)
    return t

far = layer(); dfar = ImageDraw.Draw(far)
x = -10
while x < W:
    w = random.uniform(.020, .05) * W; h = random.uniform(.10, .24) * H
    tower(dfar, x, w, h, None, (255, 255, 255, 255)); x += w * random.uniform(.75, 1.0)
farc = Image.new('RGBA', (W, H), (128, 150, 190, 255)); farc.putalpha(far.getchannel('A'))
img.alpha_composite(fade(farc.filter(ImageFilter.GaussianBlur(3)), .55))

near = layer(); dn = ImageDraw.Draw(near)
plan = {.52: ('wtc', .062, .50), .74: ('esb', .058, .40), .38: ('chrysler', .036, .33), .86: ('slant', .05, .22)}
x, boxes = -10, []
while x < W:
    key = next((k for k in plan if abs(x / W - k) < .025), None)
    if key is not None:
        kind, wf, hf = plan.pop(key); w, h = wf * W, hf * H
    else:
        kind, w, h = None, random.uniform(.018, .045) * W, random.uniform(.05, .17) * H
    t = tower(dn, x, w, h, kind, (255, 255, 255, 255)); boxes.append((x, t, w, kind)); x += w * random.uniform(.9, 1.04)
nearc = vgrad([(0, (60, 92, 150)), (.45, (60, 92, 150)), (.64, (28, 46, 88)), (1, (28, 46, 88))]).convert('RGBA')
nearc.putalpha(near.getchannel('A'))
win = layer(); dw = ImageDraw.Draw(win)
for (bx, t, w, kind) in boxes:
    for wy in range(int(t + 18), int(HZ - 8), 15):
        for wx in range(int(bx + 7), int(bx + w - 8), 11):
            if random.random() < .30: dw.rectangle([wx, wy, wx + 4, wy + 6], fill=(255, 220, 140, 255))
win.putalpha(ImageChops.multiply(win.getchannel('A'), near.getchannel('A')))
nearc.alpha_composite(win)
img.alpha_composite(fade(nearc.copy(), .72))

# ---- 4. reflection of the skyline in the water
refl = nearc.crop((0, 0, W, int(HZ))).transpose(Image.FLIP_TOP_BOTTOM)
refl = refl.resize((W, int(HZ * .55)))
rl = layer(); rl.paste(refl, (0, int(HZ)), refl)
rl = rl.filter(ImageFilter.GaussianBlur(5))
rm = vgrad([(0, (0, 0, 0)), (.64, (0, 0, 0)), (.645, (120, 120, 120)), (.85, (20, 20, 20)), (1, (0, 0, 0))]).convert('L')
rl.putalpha(ImageChops.multiply(rl.getchannel('A'), rm))
img.alpha_composite(fade(rl, .55))
# shimmering ripples and the sun's golden path on the water
rp = layer(); dr = ImageDraw.Draw(rp)
for i in range(140):
    y = HZ + random.uniform(.01, .36) * H
    spread = (y - HZ) / H
    cx = .60 * W + random.gauss(0, .06 + spread * .5) * W
    ln = random.uniform(.02, .08) * W
    dr.line([(cx - ln / 2, y), (cx + ln / 2, y)], fill=(255, 238, 190, 255), width=random.randint(2, 5))
img.alpha_composite(fade(rp.filter(ImageFilter.GaussianBlur(1.2)), .55))

# ---- 5. Brooklyn Bridge in the foreground: two gothic towers, cables, deck with golden lights
bz = layer(); db = ImageDraw.Draw(bz)
DECK = .90 * H
STEEL = (30, 38, 66, 255)
towers = [(.30 * W, .40 * H), (.70 * W, .40 * H)]
tw = .055 * W
for (tx, ttop) in towers:
    db.rectangle([tx - tw / 2, ttop, tx + tw / 2, H], fill=STEEL)
    db.rectangle([tx - tw / 2 - 6, ttop - 10, tx + tw / 2 + 6, ttop + 10], fill=STEEL)
    for f in (-.25, .25):                                    # two pointed arches (see-through)
        ax0, ax1 = tx + tw * (f - .13), tx + tw * (f + .13)
        db.rectangle([ax0, ttop + .10 * H, ax1, DECK - 4], fill=(0, 0, 0, 0))
        db.polygon([(ax0, ttop + .10 * H + 1), (ax1, ttop + .10 * H + 1), ((ax0 + ax1) / 2, ttop + .06 * H)], fill=(0, 0, 0, 0))
def cable(p0, p1, sag, n=80):
    return [(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t + sag * 4 * t * (1 - t)) for t in (i / n for i in range(n + 1))]
(t1x, t1y), (t2x, t2y) = towers
spans = [cable((-.08 * W, DECK - .04 * H), (t1x, t1y), .10 * H), cable((t1x, t1y), (t2x, t2y), .36 * H),
         cable((t2x, t2y), (1.08 * W, DECK - .04 * H), .10 * H)]
for pts in spans:
    db.line(pts, fill=STEEL, width=7)
    for (px, py) in pts[2:-2:3]:
        if abs(px - t1x) > tw * .6 and abs(px - t2x) > tw * .6: db.line([(px, py), (px, DECK)], fill=STEEL, width=2)
for (tx, ty) in towers:                                       # diagonal stays
    for s in (-1, 1):
        for k in range(1, 6): db.line([(tx, ty + 12), (tx + s * k * .035 * W, DECK)], fill=STEEL, width=2)
db.rectangle([-10, DECK, W + 10, DECK + .022 * H], fill=STEEL)
img.alpha_composite(fade(bz, .38))
lamps = layer(); dlp = ImageDraw.Draw(lamps)
for x in range(0, W, 42):
    dlp.ellipse([x - 7, DECK - 9, x + 7, DECK + 5], fill=(255, 214, 120, 255))
img.alpha_composite(fade(lamps.filter(ImageFilter.GaussianBlur(5)), .9))
img.alpha_composite(fade(lamps.filter(ImageFilter.GaussianBlur(1)), .9))

# ---- 6. NY state seal from the old card, right side
old = Image.open(S / 'out' / 'card_assets_old' / 'bg.jpg').convert('RGB')
cx, cy, r = 1220, 447, 116
seal = old.crop((cx - r, cy - r, cx + r, cy + r)).resize((int(.62 * PPI),) * 2, Image.LANCZOS)
seal = ImageEnhance.Contrast(seal).enhance(1.4); seal = ImageEnhance.Color(seal).enhance(1.25)
sm = Image.new('L', seal.size, 0); ImageDraw.Draw(sm).ellipse([3, 3, seal.size[0] - 4, seal.size[1] - 4], fill=255)
sm = sm.filter(ImageFilter.GaussianBlur(2))
sx, sy = int(2.62 * PPI), int(1.00 * PPI)
shadow = layer(); ImageDraw.Draw(shadow).ellipse([sx + 6, sy + 10, sx + seal.size[0] + 6, sy + seal.size[1] + 10], fill=(0, 0, 0, 255))
img.alpha_composite(fade(shadow.filter(ImageFilter.GaussianBlur(14)), .30))
sl = layer(); sl.paste(seal.convert('RGBA'), (sx, sy), sm)
img.alpha_composite(fade(sl, .92))

# ---- 7. soft vignette
v = radial(.5 * W, .5 * H, .75 * W, .85 * H, 220).point(lambda p: 255 - p)
vig = Image.new('RGBA', (W, H), (16, 30, 66, 255)); vig.putalpha(v.point(lambda p: int(p * .30)))
img.alpha_composite(vig)

out = img.convert('RGB').resize((OUTW, OUTH), Image.LANCZOS)
out.save(S / 'out' / 'card_assets' / 'bg.jpg', quality=92)
print('saved', out.size)
