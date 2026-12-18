# -*- coding: utf-8 -*-
"""Marqueur de statut "Blanked" (la carte perd son texte imprime).

Meme format et meme composition que les marqueurs Stunned / Confused / Tough
(Markers/055c536f-adba-4bc2-acbf-9aefb900000{6,7,8}.png, 445 x 302) : cadre
colore, cartouche noir avec le titre en capitales "peintes", texte de regle
en dessous. Cadre bleu, panneau gris clair, cartouche en coups de gomme.
Sortie : ./blanked/blanked.png
Origine : Merlin - statut Blanking (2026-12-18).
"""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = 'C:/OS-Merlin/projets/marvel-champions/mc4db-2.0/react-src/public/fonts/'
TITLE = FONTS + 'KomikaTitle-Paint.ttf'
BODY = FONTS + 'AvenirNextLTPro-Medium.otf'
W, H = 445, 302

def gradient(w, h, top, bottom):
    g = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(g)
    for y in range(h):
        t = y / float(h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,))
    return g

def status():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W - 1, H - 1), 14, fill=255)
    im.paste(gradient(W, H, (64, 150, 225), (24, 92, 170)), (0, 0), mask)   # frame, blue (Merlin)
    inner = Image.new('L', (W, H), 0)
    ImageDraw.Draw(inner).rounded_rectangle((18, 16, W - 19, H - 17), 10, fill=255)
    im.paste(gradient(W, H, (246, 247, 249), (214, 218, 224)), (0, 0), inner)  # panel
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((18, 16, W - 19, H - 17), 10, outline=(20, 70, 140), width=2)
    # eraser strokes behind the title band
    rnd = random.Random(7)
    for i in range(9):
        y = 46 + i * 11 + rnd.randint(-3, 3)
        x0 = 40 + rnd.randint(-15, 15)
        x1 = W - 40 + rnd.randint(-15, 15)
        d.line([(x0, y), (x1, y + rnd.randint(-6, 6))], fill=(178, 184, 192), width=7)
    # black band, ragged like a half-erased block
    pts = []
    for x in range(52, W - 51, 12):
        pts.append((x, 58 + rnd.randint(-6, 4)))
    for x in range(W - 52, 51, -12):
        pts.append((x, 140 + rnd.randint(-4, 6)))
    d.polygon(pts, fill=(28, 28, 30))
    ft = ImageFont.truetype(TITLE, 54)
    d.text((W / 2, 99), 'BLANKED', font=ft, fill=(255, 255, 255), anchor='mm')
    fb = ImageFont.truetype(BODY, 23)
    for i, line in enumerate(['This card loses all of its', 'printed text.']):
        d.text((W / 2, 200 + i * 29), line, font=fb, fill=(40, 40, 44), anchor='mm')
    return im

if __name__ == '__main__':
    out = os.path.join(HERE, 'blanked')
    if not os.path.isdir(out):
        os.makedirs(out)
    status().save(os.path.join(out, 'blanked.png'))
    print('ok')
