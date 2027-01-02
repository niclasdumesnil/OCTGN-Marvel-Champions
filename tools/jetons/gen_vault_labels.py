# -*- coding: utf-8 -*-
"""Etiquettes "Activation Order" 1 a 8 du scenario The Vault (Kajislav), et icone
de la pile Villain Discard.

Une etiquette se pose sous chaque emplacement de vilain : elle reserve la place.
Sorties : ./vault_labels/order_N.png (630 x 200, soit 63 x 20 dans OCTGN) et
./vault_labels/skull-discard.png (l'icone de la pile Villain, en gris).
Origine : Merlin - scenario The Vault (2027-01-02).
"""
import os
from PIL import Image, ImageDraw, ImageFont
from gen_trap_deck import HERE, BLACK, FUTURA

PURPLE, DARK, WHITE = (122, 52, 168), (34, 16, 50), (250, 250, 250)
W, H = 630, 200
SYMBOLS = os.path.join(HERE, '..', '..', '055c536f-adba-4bc2-acbf-9aefb9756046', 'symbols')

def label(n):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(28, 0), (W, 0), (W, H - 28), (W - 28, H), (0, H), (0, 28)], fill=PURPLE)
    d.polygon([(33, 12), (W - 12, 12), (W - 12, H - 33), (W - 33, H - 12), (12, H - 12), (12, 33)], fill=DARK)
    d.polygon([(12, 33), (33, 12), (400, 12), (360, H - 12), (12, H - 12)], fill=WHITE)
    d.text((190, H // 2), 'ORDER', font=ImageFont.truetype(FUTURA, 84), fill=BLACK, anchor='mm')
    d.text((496, H // 2), str(n), font=ImageFont.truetype(FUTURA, 165), fill=WHITE, anchor='mm')
    return im

if __name__ == '__main__':
    out = os.path.join(HERE, 'vault_labels')
    if not os.path.isdir(out):
        os.makedirs(out)
    for n in range(1, 9):
        label(n).save(os.path.join(out, 'order_%d.png' % n))
    skull = Image.open(os.path.join(SYMBOLS, 'skull.png')).convert('RGBA')
    grey = skull.convert('LA').convert('RGBA')
    grey.putalpha(skull.getchannel('A'))
    grey.save(os.path.join(out, 'skull-discard.png'))
    print('ok')
