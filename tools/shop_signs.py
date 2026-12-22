"""The painted name boards of the shops: carved cream letters on the chipped teal planks.

Run after tools/shop_textures.py: python3 tools/shop_signs.py   (needs pillow, numpy, scipy, fonttools, brotli)
Writes sign_{color,normal,orm}: one board per row, in the order of NAMES. To rename a company, change NAMES and run it again.
"""
import io
import os

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(ROOT, 'assets', 'textures', 'shops')
NAMES = [('Knot & Plank', 'WE BUY YOUR LOGS'), ('Crank & Spanner', 'FINE TOOLS SINCE FOREVER')]
W, H = 2048, 352


def font(size, weight):
    f = TTFont(os.path.join(ROOT, 'site', 'bitter.woff2')); f.flavor = None
    b = io.BytesIO(); f.save(b); b.seek(0)
    t = ImageFont.truetype(b, size); t.set_variation_by_axes([weight])
    return t


def letters(name, line):
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
    big, small = font(196, 800), font(50, 700)
    d.text((W / 2, 136), name, font=big, fill=255, anchor='mm')
    n = sum(small.getlength(c) + 9 for c in line) - 9; x = W / 2 - n / 2
    for c in line: d.text((x, 292), c, font=small, fill=255, anchor='lm'); x += small.getlength(c) + 9
    for s in (-1, 1):                                              # a rule and a diamond on both sides of the small line
        a = W / 2 + s * (n / 2 + 40)
        d.line((a, 292, a + s * 190, 292), fill=255, width=8)
        q = a + s * 225; d.polygon([(q - 17, 292), (q, 275), (q + 17, 292), (q, 309)], fill=255)
    return np.asarray(im, np.float32) / 255


def load(kind):
    a = np.asarray(Image.open(os.path.join(TEX, f'paint_{kind}.png')).convert('RGB').resize((1024, 1024)), np.float32) / 255
    return np.concatenate([a, a], 1)


def main():
    maps, rnd = {k: load(k) for k in ('color', 'normal', 'orm')}, np.random.default_rng(5)
    out = {k: [] for k in maps}
    for i, (name, line) in enumerate(NAMES):
        row = {k: np.roll(np.roll(m, -i * 530, 1), -i * 448, 0)[32:32 + H].copy() for k, m in maps.items()}
        m = letters(name, line)
        chip = gaussian_filter(rnd.standard_normal((H, W)), 5) * 16 + gaussian_filter(rnd.standard_normal((H, W)), 2) * 4
        keep = m * np.clip((1.75 - chip) * 3, 0, 1)                # old letters lose a little paint
        shadow = np.clip(gaussian_filter(np.roll(m, (7, 5), (0, 1)), 5) * (1 - m) * 1.1, 0, 1)[..., None]
        edge = np.clip(gaussian_filter(m, 3) * 2 - 1, 0, 1)
        cream = np.array([.95, .84, .60]) * (.80 + .20 * edge + .05 * np.clip(gaussian_filter(rnd.standard_normal((H, W)), 22) * 30, -1, 1))[..., None]
        c = row['color'] * (1 - .62 * shadow)
        out['color'].append(c * (1 - keep[..., None]) + cream * keep[..., None])
        h = gaussian_filter(m, 2.6) * 9
        gy, gx = np.gradient(h)
        n = row['normal'] * 2 - 1
        n[..., 0] -= gx; n[..., 1] += gy                            # image rows run down, the green channel points up
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        out['normal'].append(n * .5 + .5)
        out['orm'].append(row['orm'])
    for k, rows in out.items():
        im = Image.fromarray((np.clip(np.concatenate(rows), 0, 1) * 255).astype(np.uint8))
        im.save(os.path.join(TEX, f'sign_{k}.png'))
        size = (1024, 352) if k != 'color' else (1536, 528)
        im.resize(size, Image.LANCZOS).save(os.path.join(ROOT, 'site', 'assets', 'shops', f'sign_{k}.webp'), quality=86, method=6)


if __name__ == '__main__':
    main()
