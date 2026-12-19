# -*- coding: utf-8 -*-
"""Generateur du jeton de heros TOON (Spider-Ham), 0-10.

Construit comme les jetons RTL / CHI / VEN / GROW : etoile du THW recoloree
(rouge en haut, bleu en bas, les couleurs de Spider-Ham, demande de Merlin),
le dessin de Spider-Ham fourni par Merlin (sources/spiderham-dessin-source.png)
qui deborde de l'etoile, bandeau noir "TOON", valeur blanche cernee de noir.
Variante D choisie par Merlin (2026-12-19) : silhouette noire, etoile coupee
rouge / bleu. `py gen_toon_tokens.py D`.
Pas de plafond dans les textes de Spider-Ham : 0-10 comme les autres jetons.
Sortie : ./toon_tokens/ (apercu.png des variantes, ou les 11 images d'une
variante : `py gen_toon_tokens.py <variante>`).
Origine : Merlin - jetons de heros, Spider-Ham (2026-12-19).
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CARDS = os.path.join(ROOT, '055c536f-adba-4bc2-acbf-9aefb9756046', 'Sets', 'Stat_Tokens', 'Cards')
THW = os.path.join(CARDS, '7babd7f2-dcfd-4037-aef2-7fa08d2af7dd.d.png')
SIL = os.path.join(HERE, 'sources', 'spiderham-dessin-source.png')
FONT = 'C:/OS-Merlin/projets/marvel-champions/mc4db-2.0/react-src/public/fonts/Futura Extra Bold.otf'
BAND_TOP = 216
RED, BLUE = (190, 25, 30), (25, 60, 160)
RED_RIM, BLUE_RIM = (235, 90, 90), (90, 130, 225)

# Variants: (figure style, star style)
#   figure 'line': white body, black lines (the drawing as is)
#   figure 'black': solid black silhouette
#   star 'grad': red at the top fading to blue at the bottom
#   star 'split': red top half, blue bottom half, slanted cut
VARIANTS = {
    'A': ('line', 'grad'),
    'B': ('line', 'split'),
    'C': ('black', 'grad'),
    'D': ('black', 'split'),
}

def silhouette(style):
    src = Image.open(SIL).convert('L')
    ink = src.point(lambda v: 255 if v < 140 else 0)
    blob = ink.copy()
    ImageDraw.floodfill(blob, (0, 0), 128)
    shape = blob.point(lambda v: 0 if v == 128 else 255)
    if style == 'line':
        im = Image.new('RGBA', src.size, (255, 255, 255, 255))
        im.paste((0, 0, 0, 255), (0, 0), ink)
    else:
        im = Image.new('RGBA', src.size, (0, 0, 0, 255))
    im.putalpha(shape)
    return im.crop(shape.getbbox())

def two_tone(size, top, bottom, style):
    """Red-over-blue paint for the burst, as a full 300x300 image."""
    w, h = size
    im = Image.new('RGBA', size)
    d = ImageDraw.Draw(im)
    if style == 'grad':
        for y in range(h):
            t = min(1.0, max(0.0, (y - 50) / 130.0))
            c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
            d.line((0, y, w, y), fill=c + (255,))
    else:
        d.rectangle((0, 0, w, h), fill=bottom + (255,))
        d.polygon([(0, 0), (w, 0), (w, 95), (0, 135)], fill=top + (255,))
    return im

def burst(base, star):
    a = base.split()[3].point(lambda v: 255 if v > 40 else 0)
    mask = Image.new('L', base.size, 0)
    mask.paste(a.crop((0, 0, 300, BAND_TOP)), (0, 0))
    blob = mask.copy()
    ImageDraw.floodfill(blob, (150, 120), 128)
    main = blob.point(lambda v: 255 if v == 128 else 0)
    im = Image.new('RGBA', base.size, (0, 0, 0, 0))
    im.paste((0, 0, 0, 255), (0, 0), mask)
    im.paste(two_tone(base.size, RED_RIM, BLUE_RIM, star), (0, 0), main.filter(ImageFilter.MinFilter(7)))
    im.paste(two_tone(base.size, RED, BLUE, star), (0, 0), main.filter(ImageFilter.MinFilter(15)))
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
    fig, star = VARIANTS[var]
    base = Image.open(THW).convert('RGBA')
    im = burst(base, star)
    s = sil.copy()
    s.thumbnail((286, 216), Image.LANCZOS)
    pos = ((300 - s.size[0]) // 2, 220 - s.size[1])
    halo = Image.new('RGBA', s.size, (0, 0, 0, 255) if fig == 'line' else (255, 255, 255, 255))
    halo.putalpha(s.split()[3].filter(ImageFilter.MaxFilter(5)))
    im.paste(halo, pos, halo)
    im.paste(s, pos, s)
    band = base.crop((0, BAND_TOP, 300, 300))
    im.paste(band, (0, BAND_TOP), band)
    d = ImageDraw.Draw(im)
    d.rectangle((40, 224, 260, 266), fill=(0, 0, 0, 255))
    label(d, 'TOON')
    fd = ImageFont.truetype(FONT, 110 if v < 10 else 92)
    layer = Image.new('RGBA', (300, 300), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((158, 118), str(v), font=fd, fill=(255, 255, 255, 255),
                               anchor='mm', stroke_width=9, stroke_fill=(0, 0, 0, 255))
    layer = layer.transform(layer.size, Image.AFFINE, (1, 0.18, -20, 0, 1, 0), Image.BICUBIC)
    return Image.alpha_composite(im, layer)

if __name__ == '__main__':
    out = os.path.join(HERE, 'toon_tokens')
    if not os.path.isdir(out):
        os.makedirs(out)
    if len(sys.argv) > 1:
        var = sys.argv[1]
        sil = silhouette(VARIANTS[var][0])
        for v in range(11):
            suffix = '' if v == 0 else '.' + chr(ord('a') + v)
            token(v, sil, var).save(os.path.join(out, 'TOON%s.png' % suffix))
        print('11 images (variante %s) dans' % var, out)
    else:
        names = sorted(VARIANTS)
        sheet = Image.new('RGBA', (320 * 3, 320 * len(names)), (255, 255, 255, 255))
        for r, var in enumerate(names):
            sil = silhouette(VARIANTS[var][0])
            for i, v in enumerate([0, 4, 10]):
                t = token(v, sil, var)
                sheet.paste(t, (320 * i, 320 * r + 10), t)
        sheet.save(os.path.join(out, 'apercu.png'))
        print('apercu des variantes dans', out)
