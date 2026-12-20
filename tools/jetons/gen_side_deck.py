# -*- coding: utf-8 -*-
"""Carte "Side Deck" du scenario Red Skull, format paysage.

Posee sous la manigance principale ; un double clic revele la carte du dessus
du deck des manigances annexes. Meme gabarit que la carte Trap Deck
(gen_trap_deck.py), en rouge, avec une pile de manigances annexes dessinee ici.
Sortie : ./side_deck/side_deck.png (630 x 300, soit 63 x 30 dans OCTGN).
Origine : Merlin - deck des manigances annexes de Red Skull (2026-12-20).
"""
import os
from PIL import Image, ImageDraw, ImageFont
from gen_trap_deck import HERE, FUTURA, BODY, W, H, WHITE, BLACK

RED, DARK, DARK2 = (190, 32, 38), (44, 12, 16), (66, 18, 24)

def scheme_pile(d, cx, cy):
    """Three landscape cards, the top one with a threat triangle."""
    w, h = 150, 100
    for k, col in ((2, (120, 120, 120)), (1, (175, 175, 175)), (0, WHITE)):
        x, y = cx - w // 2 + k * 12, cy - h // 2 - k * 12
        d.rounded_rectangle((x, y, x + w, y + h), 10, fill=col, outline=BLACK, width=5)
    x, y = cx - w // 2, cy - h // 2
    d.rectangle((x + 8, y + 8, x + w - 8, y + 24), fill=RED)
    d.polygon([(cx, y + 32), (cx + 34, y + h - 10), (cx - 34, y + h - 10)], fill=RED, outline=BLACK, width=4)
    d.rectangle((cx - 4, y + 50, cx + 4, y + 70), fill=WHITE)
    d.rectangle((cx - 4, y + 75, cx + 4, y + 83), fill=WHITE)

def deck_card(title, lines, frame, dark, dark2, draw):
    """Common layout of the deck cards: frame, hatch, title band, 3 lines, drawing."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cut, m = 26, 12
    d.polygon([(cut, 0), (W, 0), (W, H - cut), (W - cut, H), (0, H), (0, cut)], fill=frame)
    inner = [(cut + m, m), (W - m, m), (W - m, H - cut - m // 2), (W - cut - m // 2, H - m), (m, H - m), (m, cut + m)]
    hatch = Image.new('RGBA', (W, H), dark)
    hd = ImageDraw.Draw(hatch)
    for x in range(-H, W, 22):
        hd.line([(x, H), (x + H, 0)], fill=dark2, width=8)
    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).polygon(inner, fill=255)
    im.paste(hatch, (0, 0), mask)
    d.polygon([(m, 34), (W - 70, 34), (W - 40, 96), (m, 96)], fill=BLACK)
    d.polygon([(m, 40), (W - 76, 40), (W - 50, 90), (m, 90)], fill=WHITE)
    d.text((40, 65), title, font=ImageFont.truetype(FUTURA, 46), fill=BLACK, anchor='lm')
    draw(d, 500, 206)
    fb = ImageFont.truetype(BODY, 26)
    for y, s in zip((160, 198, 236), lines):
        d.text((40, y), s, font=fb, fill=WHITE, anchor='lm')
    return im

def card():
    return deck_card('SIDE DECK', ('Double-click: put the top', 'card of the side-scheme', 'deck into play.'), RED, DARK, DARK2, scheme_pile)

if __name__ == '__main__':
    out = os.path.join(HERE, 'side_deck')
    if not os.path.isdir(out):
        os.makedirs(out)
    card().save(os.path.join(out, 'side_deck.png'))
    print('ok')
