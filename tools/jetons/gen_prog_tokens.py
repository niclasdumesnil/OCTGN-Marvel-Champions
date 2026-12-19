# -*- coding: utf-8 -*-
"""Generateur du jeton de heros PROG (progression, Ironheart), 0-99.

Construit comme le jeton RTL : etoile du THW recoloree, silhouette noire de
Riri Williams face a son armure (image fournie par Merlin,
sources/ironheart-source.webp : Riri detouree, casque et buste de l'armure
gardes, machinerie et cables coupes), qui deborde de l'etoile, bandeau noir
"PROG", valeur blanche cernee de noir et inclinee.
Variante A choisie par Merlin (2026-12-19) : etoile rouge Ironheart, bord dore.
`py gen_prog_tokens.py A`.
0-99 a la demande de Merlin : faces "1".."99" (valeur en chiffres, comme
l'Action Clock), le codage par lettres des autres jetons s'arretant a 25.
Sortie : ./prog_tokens/ (apercu.png des variantes, ou les 100 images d'une
variante : `py gen_prog_tokens.py <variante>`).
Origine : Merlin - jetons de heros, Ironheart (2026-12-19).
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CARDS = os.path.join(ROOT, '055c536f-adba-4bc2-acbf-9aefb9756046', 'Sets', 'Stat_Tokens', 'Cards')
THW = os.path.join(CARDS, '7babd7f2-dcfd-4037-aef2-7fa08d2af7dd.d.png')
SRC = os.path.join(HERE, 'sources', 'ironheart-source.webp')
FONT = 'C:/OS-Merlin/projets/marvel-champions/mc4db-2.0/react-src/public/fonts/Futura Extra Bold.otf'
BAND_TOP = 216
SCENE_BOTTOM = 600  # rows kept from the silhouette: helmet, arm, Riri's head and torso

# Variants: (star fill, star rim, halo around the silhouette)
VARIANTS = {
    'A': ((175, 25, 30), (240, 190, 60), (250, 215, 120)),   # Ironheart red, gold rim
    'B': ((22, 22, 22), (175, 25, 30), (200, 200, 200)),     # CHI black, red rim
    'C': ((90, 96, 104), (175, 25, 30), (225, 225, 225)),    # armour grey, red rim
}

# Helmet and torso of the armour, in source pixels (the machinery behind is cut).
HELMET = [(360, 30), (420, 10), (500, 30), (535, 110), (520, 200), (450, 285),
          (400, 280), (370, 230), (355, 150)]
TORSO = [(200, 300), (250, 262), (330, 300), (420, 320), (470, 380), (482, 500),
         (482, 600), (497, 690), (470, 835), (330, 835), (300, 700), (300, 580),
         (240, 520), (200, 470), (185, 390)]

def silhouette():
    im = Image.open(SRC).convert('L')
    W, H = im.size
    fg = im.point(lambda v: 255 if v < 235 else 0).filter(ImageFilter.MaxFilter(3))
    # Riri: the figure on the right, seeded on her hair, cut off the armour
    # her fingers touch.
    reg = Image.new('L', im.size, 0)
    reg.paste(fg.crop((452, 0, W, H)), (452, 0))
    d = ImageDraw.Draw(reg)
    d.rectangle((0, 448, 505, H), fill=0)
    d.rectangle((0, 0, 470, H), fill=0)
    ImageDraw.floodfill(reg, (900, 260), 128)
    riri = reg.point(lambda v: 255 if v == 128 else 0)
    # Armour: whatever is drawn inside the helmet and torso outlines, closed
    # so its white plates do not notch the edge.
    zone = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(zone)
    d.polygon(HELMET, fill=255)
    d.polygon(TORSO, fill=255)
    armour = fg.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
    armour = Image.composite(armour, Image.new('L', im.size, 0), zone)
    both = Image.composite(Image.new('L', im.size, 255), riri, armour)
    # Fill the holes: everything not reachable from any border.
    p = ImageOps.expand(both, 1, fill=0)
    ImageDraw.floodfill(p, (0, 0), 100)
    p = p.crop((1, 1, W + 1, H + 1))
    shape = p.point(lambda v: 0 if v == 100 else 255).filter(ImageFilter.MinFilter(3))
    out = Image.new('RGBA', im.size, (0, 0, 0, 255))
    out.putalpha(shape)
    out = out.crop(shape.getbbox())
    return out.crop((0, 0, out.size[0], SCENE_BOTTOM))

def burst(base, fill, rim):
    a = base.split()[3].point(lambda v: 255 if v > 40 else 0)
    mask = Image.new('L', base.size, 0)
    mask.paste(a.crop((0, 0, 300, BAND_TOP)), (0, 0))
    blob = mask.copy()
    ImageDraw.floodfill(blob, (150, 120), 128)
    main = blob.point(lambda v: 255 if v == 128 else 0)
    im = Image.new('RGBA', base.size, (0, 0, 0, 0))
    im.paste((0, 0, 0, 255), (0, 0), mask)
    im.paste(rim + (255,), (0, 0), main.filter(ImageFilter.MinFilter(7)))
    im.paste(fill + (255,), (0, 0), main.filter(ImageFilter.MinFilter(15)))
    return im

def label(d, txt):
    gap, cap, top, centre = 9, 35, 226, 149
    size = 30
    while True:
        f = ImageFont.truetype(FONT, size)
        bb = d.textbbox((0, 0), 'H', font=f)
        if bb[3] - bb[1] >= cap or size > 80:
            break
        size += 1
    boxes = [d.textbbox((0, 0), c, font=f) for c in txt]
    tw = sum(bx[2] - bx[0] for bx in boxes) + gap * (len(txt) - 1)
    if tw > 200:
        gap = max(4, gap - int((tw - 200) / (len(txt) - 1)) - 1)
        tw = sum(bx[2] - bx[0] for bx in boxes) + gap * (len(txt) - 1)
    x = centre - tw / 2.0
    for c, bx in zip(txt, boxes):
        d.text((x - bx[0], top - bx[1]), c, font=f, fill=(255, 255, 255, 255))
        x += (bx[2] - bx[0]) + gap

def token(v, sil, var):
    fill, rim, halo_col = VARIANTS[var]
    base = Image.open(THW).convert('RGBA')
    im = burst(base, fill, rim)
    s = sil.copy()
    s.thumbnail((296, 214), Image.LANCZOS)
    pos = ((300 - s.size[0]) // 2, 218 - s.size[1])
    halo = Image.new('RGBA', s.size, halo_col + (255,))
    halo.putalpha(s.split()[3].filter(ImageFilter.MaxFilter(5)))
    im.paste(halo, pos, halo)
    im.paste(s, pos, s)
    band = base.crop((0, BAND_TOP, 300, 300))
    im.paste(band, (0, BAND_TOP), band)
    d = ImageDraw.Draw(im)
    d.rectangle((40, 224, 260, 266), fill=(0, 0, 0, 255))
    label(d, 'PROG')
    fd = ImageFont.truetype(FONT, 110 if v < 10 else 92)
    layer = Image.new('RGBA', (300, 300), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((158, 118), str(v), font=fd, fill=(255, 255, 255, 255),
                               anchor='mm', stroke_width=9, stroke_fill=(0, 0, 0, 255))
    layer = layer.transform(layer.size, Image.AFFINE, (1, 0.18, -20, 0, 1, 0), Image.BICUBIC)
    return Image.alpha_composite(im, layer)

if __name__ == '__main__':
    out = os.path.join(HERE, 'prog_tokens')
    if not os.path.isdir(out):
        os.makedirs(out)
    sil = silhouette()
    if len(sys.argv) > 1:
        var = sys.argv[1]
        for v in range(100):
            # Faces named by the value itself ("" = 0, "1".."99").
            suffix = '' if v == 0 else '.' + str(v)
            token(v, sil, var).save(os.path.join(out, 'PROG%s.png' % suffix))
        print('100 images (variante %s) dans' % var, out)
    else:
        names = sorted(VARIANTS)
        sheet = Image.new('RGBA', (320 * 3, 320 * len(names)), (255, 255, 255, 255))
        for r, var in enumerate(names):
            for i, v in enumerate([0, 6, 99]):
                t = token(v, sil, var)
                sheet.paste(t, (320 * i, 320 * r + 10), t)
        sheet.save(os.path.join(out, 'apercu.png'))
        print('apercu des variantes dans', out)
