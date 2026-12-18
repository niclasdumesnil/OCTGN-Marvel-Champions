# -*- coding: utf-8 -*-
"""Carte "Trap Deck" du scenario Shadow Labyrinth (Shadowland), format paysage.

Posee sous Shifting Corridors ; un double clic revele la carte du dessus du
deck Piege. Style repris des cartes Shadowland : cadre turquoise, bandeau
titre blanc a bord biseaute, fond bleu nuit.
Sortie : ./trap_deck/trap_deck.png (630 x 300, soit 63 x 30 dans OCTGN).
Origine : Merlin - deck Piege de Shadow Labyrinth (2026-12-18).
"""
import os, math
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FUTURA = 'C:/OS-Merlin/projets/marvel-champions/mc4db-2.0/react-src/public/fonts/Futura Extra Bold.otf'
BODY = 'C:/Windows/Fonts/arialbd.ttf'
W, H = 630, 300
TEAL, NAVY, NAVY2, WHITE, BLACK = (38, 150, 170), (16, 34, 56), (24, 52, 82), (250, 250, 250), (12, 12, 12)

def jaw_trap(d, cx, cy, r):
    """A bear trap seen from above: steel ring, teeth pointing inward, a
    pressure plate in the middle and the two springs on the sides.
    """
    for sgn in (-1, 1):  # springs
        x0 = cx + sgn * (r + 4)
        x1 = cx + sgn * (r + 46)
        d.rectangle((min(x0, x1), cy - 9, max(x0, x1), cy + 9), fill=(170, 170, 170), outline=BLACK, width=4)
        for k in range(1, 5):
            x = x0 + sgn * k * 9
            d.line([(x, cy - 9), (x, cy + 9)], fill=BLACK, width=2)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BLACK)
    d.ellipse((cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5), fill=(185, 185, 185))
    ri = r - 16
    d.ellipse((cx - ri, cy - ri, cx + ri, cy + ri), fill=BLACK)
    d.ellipse((cx - ri + 4, cy - ri + 4, cx + ri - 4, cy + ri - 4), fill=NAVY)
    n = 16
    for i in range(n):
        a = 2 * math.pi * i / n
        a1, a2 = a - math.pi / n * 0.8, a + math.pi / n * 0.8
        base1 = (cx + (ri - 2) * math.cos(a1), cy + (ri - 2) * math.sin(a1))
        base2 = (cx + (ri - 2) * math.cos(a2), cy + (ri - 2) * math.sin(a2))
        tip = (cx + (ri - 20) * math.cos(a), cy + (ri - 20) * math.sin(a))
        d.polygon([base1, tip, base2], fill=WHITE, outline=BLACK)
    pr = 13
    d.ellipse((cx - pr, cy - pr, cx + pr, cy + pr), fill=(200, 60, 50), outline=BLACK, width=4)

def card():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cut = 26
    outer = [(cut, 0), (W, 0), (W, H - cut), (W - cut, H), (0, H), (0, cut)]
    d.polygon(outer, fill=TEAL)
    m = 12
    inner = [(cut + m, m), (W - m, m), (W - m, H - cut - m // 2), (W - cut - m // 2, H - m), (m, H - m), (m, cut + m)]
    # diagonal hatch, like the halftone on the cards, kept inside the frame
    hatch = Image.new('RGBA', (W, H), NAVY)
    hd = ImageDraw.Draw(hatch)
    for x in range(-H, W, 22):
        hd.line([(x, H), (x + H, 0)], fill=NAVY2, width=8)
    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).polygon(inner, fill=255)
    im.paste(hatch, (0, 0), mask)
    # title band
    d.polygon([(m, 34), (W - 70, 34), (W - 40, 96), (m, 96)], fill=BLACK)
    d.polygon([(m, 40), (W - 76, 40), (W - 50, 90), (m, 90)], fill=WHITE)
    ft = ImageFont.truetype(FUTURA, 46)
    d.text((40, 65), 'TRAP DECK', font=ft, fill=BLACK, anchor='lm')
    jaw_trap(d, 500, 195, 66)
    fb = ImageFont.truetype(BODY, 26)
    d.text((40, 160), 'Double-click:', font=fb, fill=WHITE, anchor='lm')
    d.text((40, 198), 'reveal the top card', font=fb, fill=WHITE, anchor='lm')
    d.text((40, 236), 'of the Trap deck.', font=fb, fill=WHITE, anchor='lm')
    return im

if __name__ == '__main__':
    out = os.path.join(HERE, 'trap_deck')
    if not os.path.isdir(out):
        os.makedirs(out)
    card().save(os.path.join(out, 'trap_deck.png'))
    print('ok')
