# -*- coding: utf-8 -*-
"""Generateur du jeton de heros CHI (Iron Fist), 0-10.

Construit comme le jeton RTL : l'etoile du THW en noir (bord gris), le
caractere chinois du chi (U+6C23) en or sombre decoupe dans l'etoile, bandeau
noir "CHI" aux mesures du libelle THW, valeur blanche cernee de noir et
inclinee. Variante A choisie par Merlin (2026-12-18). Aucun embleme d'Iron
Fist n'etant disponible en image, le caractere en tient lieu.
Sortie : ./chi_tokens/ (apercu.png + une image par valeur).
Origine : Merlin - jetons de heros, Iron Fist (2026-12-18).
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CARDS = os.path.join(ROOT, '055c536f-adba-4bc2-acbf-9aefb9756046', 'Sets', 'Stat_Tokens', 'Cards')
THW = os.path.join(CARDS, '7babd7f2-dcfd-4037-aef2-7fa08d2af7dd.d.png')
FONT = 'C:/OS-Merlin/projets/marvel-champions/mc4db-2.0/react-src/public/fonts/Futura Extra Bold.otf'
BAND_TOP = 216
FILL, RIM = (22, 22, 22), (75, 75, 75)   # the RTL token's black burst
SYMBOL = (150, 115, 25)                  # dark gold
CJK = 'C:/Windows/Fonts/msjhbd.ttc'       # Microsoft JhengHei Bold, has U+6C23

def burst(base):
    a = base.split()[3].point(lambda v: 255 if v > 40 else 0)
    mask = Image.new('L', base.size, 0)
    mask.paste(a.crop((0, 0, 300, BAND_TOP)), (0, 0))
    blob = mask.copy()
    ImageDraw.floodfill(blob, (150, 120), 128)
    main = blob.point(lambda v: 255 if v == 128 else 0)
    im = Image.new('RGBA', base.size, (0, 0, 0, 0))
    im.paste((0, 0, 0, 255), (0, 0), mask)
    im.paste(RIM + (255,), (0, 0), main.filter(ImageFilter.MinFilter(7)))
    inside = main.filter(ImageFilter.MinFilter(15))
    im.paste(FILL + (255,), (0, 0), inside)
    # The chi character, slanted like the digits, clipped to the burst.
    f = ImageFont.truetype(CJK, 150)
    sym = Image.new('RGBA', base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sym).text((150, 126), u'\u6c23', font=f, fill=SYMBOL + (255,), anchor='mm')
    sym = sym.transform(sym.size, Image.AFFINE, (1, 0.12, -14, 0, 1, 0), Image.BICUBIC)
    sym.putalpha(Image.composite(sym.split()[3], Image.new('L', base.size, 0), inside))
    return Image.alpha_composite(im, sym)

def label(d, txt):
    # THW label measures: letters 35 px high, top y=226, 9 px between ink
    # boxes, centred on x=149 (same as the RTL token).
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

def token(v):
    base = Image.open(THW).convert('RGBA')
    im = burst(base)
    band = base.crop((0, BAND_TOP, 300, 300))
    im.paste(band, (0, BAND_TOP), band)
    d = ImageDraw.Draw(im)
    d.rectangle((40, 224, 260, 266), fill=(0, 0, 0, 255))
    label(d, 'CHI')
    fd = ImageFont.truetype(FONT, 110 if v < 10 else 92)
    layer = Image.new('RGBA', (300, 300), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((158, 118), str(v), font=fd, fill=(255, 255, 255, 255),
                               anchor='mm', stroke_width=9, stroke_fill=(0, 0, 0, 255))
    layer = layer.transform(layer.size, Image.AFFINE, (1, 0.18, -20, 0, 1, 0), Image.BICUBIC)
    return Image.alpha_composite(im, layer)

if __name__ == '__main__':
    out = os.path.join(HERE, 'chi_tokens')
    if not os.path.isdir(out):
        os.makedirs(out)
    for v in range(11):
        suffix = '' if v == 0 else '.' + chr(ord('a') + v)
        token(v).save(os.path.join(out, 'CHI%s.png' % suffix))
    thw = Image.open(THW).convert('RGBA')
    sheet = Image.new('RGBA', (320 * 5, 300), (255, 255, 255, 255))
    sheet.paste(thw, (0, 0), thw)
    for i, v in enumerate([0, 3, 7, 10]):
        t = token(v)
        sheet.paste(t, (320 * (i + 1), 0), t)
    sheet.save(os.path.join(out, 'apercu.png'))
    print('11 images + apercu dans', out)
