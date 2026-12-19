# -*- coding: utf-8 -*-
"""Generateur du jeton de heros GROW (croissance, Groot), 0-10.

Construit comme les jetons RTL / CHI / VEN : etoile du THW recoloree, une
silhouette de Groot (image fournie par Merlin, sources/groot-silhouette-source.png,
le texte "I AM GROOT" du bas coupe) qui deborde de l'etoile, bandeau noir
"GROW", valeur blanche cernee de noir et inclinee.
Variante C choisie par Merlin (2026-12-19) : `py gen_grow_tokens.py C`.
Plafond 10 : textes de Groot, "to a maximum of 10".
Sortie : ./grow_tokens/ (apercu.png + une image par valeur).
Origine : Merlin - jetons de heros, Groot (2026-12-19).
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CARDS = os.path.join(ROOT, '055c536f-adba-4bc2-acbf-9aefb9756046', 'Sets', 'Stat_Tokens', 'Cards')
THW = os.path.join(CARDS, '7babd7f2-dcfd-4037-aef2-7fa08d2af7dd.d.png')
SIL = os.path.join(HERE, 'sources', 'groot-silhouette-source.png')
FONT = 'C:/OS-Merlin/projets/marvel-champions/mc4db-2.0/react-src/public/fonts/Futura Extra Bold.otf'
BAND_TOP = 216
TEXT_TOP = 524   # first row of the "I AM GROOT" caption in the source

# Variants: (star fill, star rim, silhouette ink, light parts inside, halo)
VARIANTS = {
    'A': ((70, 40, 20), (125, 80, 45), (0, 0, 0), (70, 40, 20), (190, 150, 110)),
    'B': ((18, 58, 30), (45, 105, 60), (110, 55, 20), (225, 200, 160), (20, 20, 20)),
    'C': ((70, 40, 20), (125, 80, 45), (20, 12, 6), (215, 185, 140), (190, 150, 110)),
}

def silhouette(ink_col, light_col):
    src = Image.open(SIL).convert('RGB')
    src = src.crop((0, 0, src.size[0], TEXT_TOP))
    g = src.convert('L')
    ink = g.point(lambda v: 255 if v < 215 else 0)
    # Shape: ink plus the light areas it encloses (baby Groot, the eyes).
    blob = ink.copy()
    ImageDraw.floodfill(blob, (0, 0), 128)
    shape = blob.point(lambda v: 0 if v == 128 else 255)
    im = Image.new('RGBA', src.size, light_col + (255,))
    im.paste(ink_col + (255,), (0, 0), ink)
    im.putalpha(shape)
    return im.crop(shape.getbbox())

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
    # GROW is 4 letters: tighten if it would overflow the black band.
    if tw > 200:
        gap = max(4, gap - int((tw - 200) / (len(txt) - 1)) - 1)
        tw = sum(bx[2] - bx[0] for bx in boxes) + gap * (len(txt) - 1)
    x = centre - tw / 2.0
    for c, bx in zip(txt, boxes):
        d.text((x - bx[0], top - bx[1]), c, font=f, fill=(255, 255, 255, 255))
        x += (bx[2] - bx[0]) + gap

def token(v, sil, var):
    fill, rim, _, _, halo_col = VARIANTS[var]
    base = Image.open(THW).convert('RGBA')
    im = burst(base, fill, rim)
    s = sil.copy()
    s.thumbnail((286, 214), Image.LANCZOS)
    pos = ((300 - s.size[0]) // 2, 218 - s.size[1])
    halo = Image.new('RGBA', s.size, halo_col + (255,))
    halo.putalpha(s.split()[3].filter(ImageFilter.MaxFilter(5)))
    im.paste(halo, pos, halo)
    im.paste(s, pos, s)
    band = base.crop((0, BAND_TOP, 300, 300))
    im.paste(band, (0, BAND_TOP), band)
    d = ImageDraw.Draw(im)
    d.rectangle((40, 224, 260, 266), fill=(0, 0, 0, 255))
    label(d, 'GROW')
    fd = ImageFont.truetype(FONT, 110 if v < 10 else 92)
    layer = Image.new('RGBA', (300, 300), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((158, 118), str(v), font=fd, fill=(255, 255, 255, 255),
                               anchor='mm', stroke_width=9, stroke_fill=(0, 0, 0, 255))
    layer = layer.transform(layer.size, Image.AFFINE, (1, 0.18, -20, 0, 1, 0), Image.BICUBIC)
    return Image.alpha_composite(im, layer)

if __name__ == '__main__':
    out = os.path.join(HERE, 'grow_tokens')
    if not os.path.isdir(out):
        os.makedirs(out)
    if len(sys.argv) > 1:
        # Final images for one chosen variant.
        var = sys.argv[1]
        sil = silhouette(VARIANTS[var][2], VARIANTS[var][3])
        for v in range(11):
            suffix = '' if v == 0 else '.' + chr(ord('a') + v)
            token(v, sil, var).save(os.path.join(out, 'GROW%s.png' % suffix))
        print('11 images (variante %s) dans' % var, out)
    else:
        names = sorted(VARIANTS)
        sheet = Image.new('RGBA', (320 * 3, 320 * len(names)), (255, 255, 255, 255))
        for r, var in enumerate(names):
            sil = silhouette(VARIANTS[var][2], VARIANTS[var][3])
            for i, v in enumerate([0, 4, 10]):
                t = token(v, sil, var)
                sheet.paste(t, (320 * i, 320 * r + 10), t)
        sheet.save(os.path.join(out, 'apercu.png'))
        print('apercu des variantes dans', out)
