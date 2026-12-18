# -*- coding: utf-8 -*-
"""Generateur du jeton BUF (boost de stats, alli\u00e9s THW/ATK, minions SCH/ATK), -9 a 9.

Meme forme que les jetons de stat : moitie gauche prise au jeton THW (bleu),
moitie droite au jeton ATK (rouge) - les deux ont la meme silhouette et le meme
chiffre, la jonction est donc invisible. Seul le bandeau est repeint : BUF.
Sortie : ./buf_tokens/, a recopier dans Sets/Stat_Tokens/Cards sous le GUID de
la carte BUF (bufTokenId dans scripts/actions.py).
Origine : Merlin - jeton de boost bicolore (2026-11-07).
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CARDS = os.path.join(ROOT, '055c536f-adba-4bc2-acbf-9aefb9756046', 'Sets', 'Stat_Tokens', 'Cards')
THW_ID = '7babd7f2-dcfd-4037-aef2-7fa08d2af7dd'
ATK_ID = '3dc2a6bd-a2be-41c1-902c-34affe007df6'
# Futura Extra Bold: the font of the THW/ATK/DEF/REC labels (seen in the Photoshop
# source, 2026-11-08), the one mc4db ships.
FONT = 'C:/OS-Merlin/projets/marvel-champions/mc4db-2.0/react-src/public/fonts/Futura Extra Bold.otf'
TRACK = 6

def draw_label(d, txt):
    """Draws txt in the black band so its box matches the THW label (136 x 37 px).

    The size is fitted on the cap height, the letter spacing on the width, so any
    3- or 4-letter label gets the same footprint as the original THW.
    """
    size = 40
    while True:
        f = ImageFont.truetype(FONT, size)
        bb = d.textbbox((0, 0), 'H', font=f)
        if bb[3] - bb[1] >= 38 or size > 80:
            break
        size += 1
    ws = [d.textlength(c, font=f) for c in txt]
    track = (136 - sum(ws)) / float(len(txt) - 1)
    x = 149 - 136 / 2.0
    for c, w in zip(txt, ws):
        d.text((x, 242), c, font=f, fill=(255, 255, 255, 255), anchor='lm')
        x += w + track

def add_minus(im):
    """Negative faces (-1..-9): a minus sign in the burst's left lobe, white with a
    black rim and the same slant as the digits. Origine : Merlin - BUF negatif
    (2026-12-18).
    """
    d = ImageDraw.Draw(im)
    x0, y0, w, h, sk = 54, 121, 30, 13, 3
    d.polygon([(x0 + sk - 5, y0 - 5), (x0 + w + sk + 5, y0 - 5), (x0 + w + 5, y0 + h + 5), (x0 - 5, y0 + h + 5)], fill=(0, 0, 0, 255))
    d.polygon([(x0 + sk, y0), (x0 + w + sk, y0), (x0 + w, y0 + h), (x0, y0 + h)], fill=(255, 255, 255, 255))
    return im

def make(suffix, dst, negative=False):
    left = Image.open(os.path.join(CARDS, THW_ID + suffix + '.png')).convert('RGBA')
    right = Image.open(os.path.join(CARDS, ATK_ID + suffix + '.png')).convert('RGBA')
    im = left.copy()
    im.paste(right.crop((150, 0, 300, 300)), (150, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((60, 224, 240, 266), fill=(0, 0, 0, 255))
    draw_label(d, 'BUF')
    if negative:
        im = add_minus(im)
    im.save(dst)

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'buf_tokens')
    if not os.path.isdir(out):
        os.makedirs(out)
    for v in range(10):
        suffix = '' if v == 0 else '.' + chr(ord('a') + v)
        make(suffix, os.path.join(out, 'BUF%s.png' % suffix))
    # Negative faces, alternate type "m1".."m9" (BUF Token (-1)..(-9)).
    for v in range(1, 10):
        make('.' + chr(ord('a') + v), os.path.join(out, 'BUF.m%d.png' % v), negative=True)
    print('19 images generees dans', out)
