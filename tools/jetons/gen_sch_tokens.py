# -*- coding: utf-8 -*-
"""Generateur des jetons SCH (Scheme), 0-9, derives des jetons THW.

On repart des PNG THW (meme forme, meme bleu, meme chiffre) et on ne repeint
que le texte du bandeau noir : THW -> SCH. Sortie : ./sch_tokens/, a recopier
dans Sets/Stat_Tokens/Cards sous le GUID de la carte SCH (schTokenId dans
scripts/actions.py).
Origine : Merlin - jeton SCH, meme famille que THW/ATK/DEF/REC (2026-11-07).
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CARDS = os.path.join(ROOT, '055c536f-adba-4bc2-acbf-9aefb9756046', 'Sets', 'Stat_Tokens', 'Cards')
THW_ID = '7babd7f2-dcfd-4037-aef2-7fa08d2af7dd'
# Futura Extra Bold: the font of the THW/ATK/DEF/REC labels (seen in the Photoshop
# source, 2026-11-08), the one mc4db ships.
FONT = 'C:/OS-Merlin/projets/marvel-champions/mc4db-2.0/react-src/public/fonts/Futura Extra Bold.otf'
TRACK = 6
BLACK = (0, 0, 0, 255)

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

def make(src, dst):
    im = Image.open(src).convert('RGBA')
    d = ImageDraw.Draw(im)
    # Efface le texte THW a l'interieur du bandeau, sans toucher au liseré blanc
    d.rectangle((60, 224, 240, 266), fill=BLACK)
    draw_label(d, 'SCH')
    im.save(dst)

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sch_tokens')
    if not os.path.isdir(out):
        os.makedirs(out)
    for v in range(10):
        suffix = '' if v == 0 else '.' + chr(ord('a') + v)
        make(os.path.join(CARDS, THW_ID + suffix + '.png'), os.path.join(out, 'SCH%s.png' % suffix))
    print('10 images generees dans', out)
