# -*- coding: utf-8 -*-
"""Generateur des jetons RTL (Retaliate / Riposte), 0-10.

Meme bandeau noir que les jetons THW/ATK/DEF/REC (repris du PNG THW, texte
repeint), une silhouette de Nightcrawler sur l'etoile du THW en noir, la
valeur posee dessus (blanc cerne de noir, incline comme les chiffres THW).
Sortie : ./riposte_tokens/ (apercu.png + une image par valeur).
Origine : Merlin - jeton Riposte (2026-12-18).
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CARDS = os.path.join(ROOT, '055c536f-adba-4bc2-acbf-9aefb9756046', 'Sets', 'Stat_Tokens', 'Cards')
THW = os.path.join(CARDS, '7babd7f2-dcfd-4037-aef2-7fa08d2af7dd.d.png')
SIL = os.path.join(HERE, 'sources', 'nightcrawler-silhouette.png')
FONT = 'C:/OS-Merlin/projets/marvel-champions/mc4db-2.0/react-src/public/fonts/Futura Extra Bold.otf'
BAND_TOP = 216  # first fully white row of the band outline, below the blue burst

def silhouette():
    sil = Image.open(SIL).convert('L')
    alpha = sil.point(lambda v: 255 if v < 100 else 0)
    im = Image.new('RGBA', sil.size, (0, 0, 0, 255))
    im.putalpha(alpha)
    return im.crop(alpha.getbbox())

def burst(base):
    """The THW burst, recoloured: same shape and black outline, near-black
    fill, grey rim (variant B chosen by Merlin, 2026-12-18). The shape is the
    THW alpha above the band, so the digit printed on it is gone.
    """
    a = base.split()[3].point(lambda v: 255 if v > 40 else 0)
    mask = Image.new('L', base.size, 0)
    mask.paste(a.crop((0, 0, 300, BAND_TOP)), (0, 0))
    blob = mask.copy()
    ImageDraw.floodfill(blob, (150, 120), 128)  # main burst only, not the speed lines
    main = blob.point(lambda v: 255 if v == 128 else 0)
    im = Image.new('RGBA', base.size, (0, 0, 0, 0))
    im.paste((0, 0, 0, 255), (0, 0), mask)
    im.paste((75, 75, 75, 255), (0, 0), main.filter(ImageFilter.MinFilter(7)))
    im.paste((22, 22, 22, 255), (0, 0), main.filter(ImageFilter.MinFilter(15)))
    return im

def token(v, sil):
    base = Image.open(THW).convert('RGBA')
    im = burst(base)
    band = base.crop((0, BAND_TOP, 300, 300))
    im.paste(band, (0, BAND_TOP), band)
    d = ImageDraw.Draw(im)
    d.rectangle((40, 224, 260, 266), fill=(0, 0, 0, 255))
    # "RTL" (Retaliate): English 3-letter label like THW/ATK/DEF/REC/SCH, set on
    # the THW label's own measures (read on its PNG): letters 35 px high, top at
    # y=226, 11 px of black between the letters, centred on x=149. Placed by the
    # ink box of each letter, so the gaps match whatever the glyph sidebearings;
    # 9 px between ink boxes measures 11-12 px on the antialiased edges, as THW.
    txt, gap, cap, top, centre = 'RTL', 9, 35, 226, 149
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
    s = sil.copy()
    s.thumbnail((286, 200), Image.LANCZOS)
    pos = ((300 - s.size[0]) // 2, 212 - s.size[1])
    # Thin grey outline so the black silhouette reads on the dark burst.
    halo = Image.new('RGBA', s.size, (150, 150, 150, 255))
    halo.putalpha(s.split()[3].filter(ImageFilter.MaxFilter(5)))
    im.paste(halo, pos, halo)
    im.paste(s, pos, s)
    fd = ImageFont.truetype(FONT, 110 if v < 10 else 92)
    layer = Image.new('RGBA', (300, 300), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((158, 118), str(v), font=fd, fill=(255, 255, 255, 255),
                               anchor='mm', stroke_width=9, stroke_fill=(0, 0, 0, 255))
    layer = layer.transform(layer.size, Image.AFFINE, (1, 0.18, -20, 0, 1, 0), Image.BICUBIC)
    return Image.alpha_composite(im, layer)

if __name__ == '__main__':
    out = os.path.join(HERE, 'riposte_tokens')
    if not os.path.isdir(out):
        os.makedirs(out)
    sil = silhouette()
    for v in range(11):
        suffix = '' if v == 0 else '.' + chr(ord('a') + v)
        token(v, sil).save(os.path.join(out, 'RTL%s.png' % suffix))
    thw = Image.open(THW).convert('RGBA')
    sheet = Image.new('RGBA', (320 * 5, 300), (255, 255, 255, 255))
    sheet.paste(thw, (0, 0), thw)
    for i, v in enumerate([0, 3, 7, 10]):
        t = token(v, sil)
        sheet.paste(t, (320 * (i + 1), 0), t)
    sheet.save(os.path.join(out, 'apercu.png'))
    print('11 images + apercu dans', out)
