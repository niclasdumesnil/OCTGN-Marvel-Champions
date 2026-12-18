# -*- coding: utf-8 -*-
"""Generateur du compteur de manigances annexes en pile de victoire, 0-9 et 9+.

Meme silhouette et meme bandeau que les jetons de stat : on repart des PNG THW,
on decale la teinte du bleu vers l'orange (les pixels peu satures - blanc du
chiffre, noir du cerne - ne bougent pas), puis on repeint le bandeau en SIDE.
Les faces sont 0, 1..9, puis 9+ (alternate "k"). Sortie : ./victory_counter/,
a recopier dans Sets/Stat_Tokens/Cards sous le GUID de la carte (victoryCounterId
dans scripts/actions.py).
Origine : Merlin - compteur de manigances annexes en pile de victoire (2026-11-07).
"""
import os, colorsys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CARDS = os.path.join(ROOT, '055c536f-adba-4bc2-acbf-9aefb9756046', 'Sets', 'Stat_Tokens', 'Cards')
THW_ID = '7babd7f2-dcfd-4037-aef2-7fa08d2af7dd'
# Futura Extra Bold: the font of the THW/ATK/DEF/REC labels (seen in the Photoshop
# source, 2026-11-08), the one mc4db ships.
FONT = 'C:/OS-Merlin/projets/marvel-champions/mc4db-2.0/react-src/public/fonts/Futura Extra Bold.otf'
NUMFONT = 'C:/OS-Merlin/projets/marvel-champions/mc4db-2.0/react-src/public/fonts/Futura Extra Bold.otf'
HUE = 0.085  # orange, the colour of threat
TRACK = 4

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

def make(suffix, dst, plus=False):
    im = Image.open(os.path.join(CARDS, THW_ID + suffix + '.png')).convert('RGBA')
    px = im.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            if s > 0.25:
                r, g, b = colorsys.hsv_to_rgb(HUE, min(1.0, s * 1.05), min(1.0, v * 1.05))
                px[x, y] = (int(r * 255), int(g * 255), int(b * 255), a)
    d = ImageDraw.Draw(im)
    if plus:
        # "9+" : the count went past what a single digit can show.
        d.rectangle((88, 78, 212, 196), fill=px[70, 160])
        nf = ImageFont.truetype(NUMFONT, 96)
        d.text((150, 118), '9+', font=nf, fill='white', anchor='mm', stroke_width=7, stroke_fill=(20, 20, 22, 255))
    d.rectangle((60, 224, 240, 266), fill=(0, 0, 0, 255))
    draw_label(d, 'SIDE')
    im.save(dst)

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'victory_counter')
    if not os.path.isdir(out):
        os.makedirs(out)
    for v in range(10):
        suffix = '' if v == 0 else '.' + chr(ord('a') + v)
        make(suffix, os.path.join(out, 'SIDE%s.png' % suffix))
    make('.j', os.path.join(out, 'SIDE.k.png'), plus=True)
    print('11 images generees dans', out)
