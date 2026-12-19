# -*- coding: utf-8 -*-
"""Generateur du jeton de heros VEN (Vengeance, Drax), 0-3.

Construit comme le jeton RTL : l'etoile du THW recoloree (ici vert fonce, bord
vert), une silhouette de Drax (fournie par Merlin, sources/drax-silhouette.png)
qui deborde de l'etoile, bandeau noir "VEN" aux mesures du libelle THW, valeur
blanche cernee de noir et inclinee.
Plafond de 3 : texte du heros Drax, "to a maximum of 3".
Sortie : ./ven_tokens/ (apercu.png + une image par valeur).
Origine : Merlin - jetons de heros, Drax (2026-12-19).
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CARDS = os.path.join(ROOT, '055c536f-adba-4bc2-acbf-9aefb9756046', 'Sets', 'Stat_Tokens', 'Cards')
THW = os.path.join(CARDS, '7babd7f2-dcfd-4037-aef2-7fa08d2af7dd.d.png')
SIL = os.path.join(HERE, 'sources', 'drax-silhouette.png')
FONT = 'C:/OS-Merlin/projets/marvel-champions/mc4db-2.0/react-src/public/fonts/Futura Extra Bold.otf'
BAND_TOP = 216
FILL, RIM = (16, 62, 40), (40, 110, 75)   # dark green burst, green rim
TATTOO = (16, 62, 40)                     # the tattoos read in the star's green

def silhouette():
    """Drax's shape with its holes filled: dark ink stays black, the white
    tattoo lines inside take the star's green."""
    src = Image.open(SIL).convert('RGBA')
    white = Image.new('RGBA', src.size, (255, 255, 255, 255))
    flat = Image.alpha_composite(white, src).convert('L')
    ink = flat.point(lambda v: 255 if v < 140 else 0)
    # Shape = the source's own opaque area (its background is transparent,
    # the tattoos are opaque white and often open onto the outline).
    shape = src.split()[3].point(lambda v: 255 if v > 128 else 0)
    im = Image.new('RGBA', src.size, TATTOO + (255,))
    im.paste((0, 0, 0, 255), (0, 0), ink)
    im.putalpha(shape)
    return im.crop(shape.getbbox())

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
    im.paste(FILL + (255,), (0, 0), main.filter(ImageFilter.MinFilter(15)))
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

def token(v, sil):
    base = Image.open(THW).convert('RGBA')
    im = burst(base)
    s = sil.copy()
    s.thumbnail((286, 212), Image.LANCZOS)
    pos = ((300 - s.size[0]) // 2 + 6, 216 - s.size[1])
    halo = Image.new('RGBA', s.size, (170, 200, 180, 255))
    halo.putalpha(s.split()[3].filter(ImageFilter.MaxFilter(5)))
    im.paste(halo, pos, halo)
    im.paste(s, pos, s)
    band = base.crop((0, BAND_TOP, 300, 300))
    im.paste(band, (0, BAND_TOP), band)
    d = ImageDraw.Draw(im)
    d.rectangle((40, 224, 260, 266), fill=(0, 0, 0, 255))
    label(d, 'VEN')
    fd = ImageFont.truetype(FONT, 110 if v < 10 else 92)
    layer = Image.new('RGBA', (300, 300), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((158, 118), str(v), font=fd, fill=(255, 255, 255, 255),
                               anchor='mm', stroke_width=9, stroke_fill=(0, 0, 0, 255))
    layer = layer.transform(layer.size, Image.AFFINE, (1, 0.18, -20, 0, 1, 0), Image.BICUBIC)
    return Image.alpha_composite(im, layer)

if __name__ == '__main__':
    out = os.path.join(HERE, 'ven_tokens')
    if not os.path.isdir(out):
        os.makedirs(out)
    sil = silhouette()
    for v in range(4):
        suffix = '' if v == 0 else '.' + chr(ord('a') + v)
        token(v, sil).save(os.path.join(out, 'VEN%s.png' % suffix))
    sheet = Image.new('RGBA', (320 * 5, 300), (255, 255, 255, 255))
    for i, p in enumerate(['riposte_tokens/RTL.c.png', 'chi_tokens/CHI.c.png']):
        t = Image.open(os.path.join(HERE, p)).convert('RGBA')
        sheet.paste(t, (320 * i, 0), t)
    for i, v in enumerate([0, 1, 3]):
        t = token(v, sil)
        sheet.paste(t, (320 * (i + 2), 0), t)
    sheet.save(os.path.join(out, 'apercu.png'))
    print('4 images + apercu dans', out)
