# -*- coding: utf-8 -*-
"""Generateur du jeton de heros PWR (compteurs de pouvoir de Phoenix Force), 0-10.

Construit comme le jeton CHI (demande de Merlin : cette fois rien ne deborde) :
etoile du THW recoloree aux couleurs de Phoenix (vert et jaune), embleme de
phenix (image fournie par Merlin, sources/phoenix-embleme-source.webp) decoupe
dans l'etoile, bandeau noir "PWR", valeur blanche cernee de noir et inclinee.
Variante D choisie par Merlin (2026-12-19) : etoile noire du CHI, bord vert,
phenix dore. `py gen_pwr_tokens.py D`.
Pas de plafond dans les textes de Phoenix : 0-10 comme les autres jetons.
Sortie : ./pwr_tokens/ (apercu.png des variantes, ou les 11 images d'une
variante : `py gen_pwr_tokens.py <variante>`).
Origine : Merlin - jetons de heros, Phoenix (2026-12-19).
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CARDS = os.path.join(ROOT, '055c536f-adba-4bc2-acbf-9aefb9756046', 'Sets', 'Stat_Tokens', 'Cards')
THW = os.path.join(CARDS, '7babd7f2-dcfd-4037-aef2-7fa08d2af7dd.d.png')
SRC = os.path.join(HERE, 'sources', 'phoenix-embleme-source.webp')
FONT = 'C:/OS-Merlin/projets/marvel-champions/mc4db-2.0/react-src/public/fonts/Futura Extra Bold.otf'
BAND_TOP = 216

# Variants: (star fill, star rim, phoenix colour)
VARIANTS = {
    'A': ((20, 110, 50), (240, 200, 30), (245, 205, 30)),    # green star, yellow rim and bird
    'B': ((12, 60, 28), (60, 140, 70), (230, 185, 25)),      # dark green star, gold bird
    'C': ((235, 190, 25), (20, 110, 50), (15, 90, 40)),      # yellow star, green rim and bird
    'D': ((22, 22, 22), (20, 110, 50), (240, 195, 30)),      # CHI's black star, green rim, gold bird
}

def emblem():
    """The phoenix as an alpha mask (black ink of the source)."""
    g = Image.open(SRC).convert('L')
    ink = g.point(lambda v: 255 if v < 128 else 0)
    return ink.crop(ink.getbbox())

def burst(base, fill, rim, bird, mask_bird):
    a = base.split()[3].point(lambda v: 255 if v > 40 else 0)
    mask = Image.new('L', base.size, 0)
    mask.paste(a.crop((0, 0, 300, BAND_TOP)), (0, 0))
    blob = mask.copy()
    ImageDraw.floodfill(blob, (150, 120), 128)
    main = blob.point(lambda v: 255 if v == 128 else 0)
    im = Image.new('RGBA', base.size, (0, 0, 0, 0))
    im.paste((0, 0, 0, 255), (0, 0), mask)
    im.paste(rim + (255,), (0, 0), main.filter(ImageFilter.MinFilter(7)))
    inside = main.filter(ImageFilter.MinFilter(15))
    im.paste(fill + (255,), (0, 0), inside)
    # The phoenix, centred on the burst and clipped to it, like the chi sign.
    e = mask_bird.copy()
    e.thumbnail((190, 190), Image.LANCZOS)
    layer = Image.new('L', base.size, 0)
    layer.paste(e, ((300 - e.size[0]) // 2 + 2, 112 - e.size[1] // 2))
    clip = Image.composite(layer, Image.new('L', base.size, 0), inside)
    im.paste(bird + (255,), (0, 0), clip)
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
    x = centre - tw / 2.0
    for c, bx in zip(txt, boxes):
        d.text((x - bx[0], top - bx[1]), c, font=f, fill=(255, 255, 255, 255))
        x += (bx[2] - bx[0]) + gap

def token(v, bird_mask, var):
    fill, rim, bird = VARIANTS[var]
    base = Image.open(THW).convert('RGBA')
    im = burst(base, fill, rim, bird, bird_mask)
    band = base.crop((0, BAND_TOP, 300, 300))
    im.paste(band, (0, BAND_TOP), band)
    d = ImageDraw.Draw(im)
    d.rectangle((40, 224, 260, 266), fill=(0, 0, 0, 255))
    label(d, 'PWR')
    fd = ImageFont.truetype(FONT, 110 if v < 10 else 92)
    layer = Image.new('RGBA', (300, 300), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((158, 118), str(v), font=fd, fill=(255, 255, 255, 255),
                               anchor='mm', stroke_width=9, stroke_fill=(0, 0, 0, 255))
    layer = layer.transform(layer.size, Image.AFFINE, (1, 0.18, -20, 0, 1, 0), Image.BICUBIC)
    return Image.alpha_composite(im, layer)

if __name__ == '__main__':
    out = os.path.join(HERE, 'pwr_tokens')
    if not os.path.isdir(out):
        os.makedirs(out)
    m = emblem()
    if len(sys.argv) > 1:
        var = sys.argv[1]
        for v in range(11):
            suffix = '' if v == 0 else '.' + chr(ord('a') + v)
            token(v, m, var).save(os.path.join(out, 'PWR%s.png' % suffix))
        print('11 images (variante %s) dans' % var, out)
    else:
        names = sorted(VARIANTS)
        sheet = Image.new('RGBA', (320 * 3, 320 * len(names)), (255, 255, 255, 255))
        for r, var in enumerate(names):
            for i, v in enumerate([0, 4, 10]):
                t = token(v, m, var)
                sheet.paste(t, (320 * i, 320 * r + 10), t)
        sheet.save(os.path.join(out, 'apercu.png'))
        print('apercu des variantes dans', out)
