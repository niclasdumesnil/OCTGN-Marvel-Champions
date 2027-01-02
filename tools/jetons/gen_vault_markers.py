# -*- coding: utf-8 -*-
"""Marqueurs de la carte The Vault (Kajislav) : V, vilains sous The Vault, et
M, sbires (minions) sous The Vault. Sorties : ./vault_labels/marker_V.png et
marker_M.png (96 x 96, comme les autres marqueurs du module).
Origine : Merlin - scenario The Vault (2027-01-02).
"""
import os
from PIL import Image, ImageDraw, ImageFont
from gen_trap_deck import HERE, BLACK, FUTURA

def marker(letter, colour):
    im = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 378, 378), fill=BLACK)
    d.ellipse((30, 30, 354, 354), fill=colour)
    d.text((192, 196), letter, font=ImageFont.truetype(FUTURA, 230), fill=(255, 255, 255), stroke_width=14, stroke_fill=BLACK, anchor='mm')
    return im.resize((96, 96), Image.LANCZOS)

if __name__ == '__main__':
    out = os.path.join(HERE, 'vault_labels')
    marker('V', (122, 52, 168)).save(os.path.join(out, 'marker_V.png'))
    marker('M', (226, 110, 20)).save(os.path.join(out, 'marker_M.png'))
    print('ok')
