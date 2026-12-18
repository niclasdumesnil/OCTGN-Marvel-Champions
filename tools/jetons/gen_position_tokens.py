"""Jetons de position (Position Token, set Stat_Tokens) en epingle de carte.

300x300, transparents, rendus a 4x puis reduits. Une couleur par siege, celles des
aspects de mc4db (P1 rouge, P2 bleu, P3 vert, P4 jaune). Sortie : pin1.png a pin4.png
a cote du script ; les copier en <id>.png, <id>.b.png, <id>.c.png, <id>.d.png dans
Sets/Stat_Tokens/Cards (id = positionTokenId, scripts/actions.py).
Origine : Merlin - scenario The Big Apple (The City Never Sleeps), 2026-10-11.
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
S = 1200  # rendu a 4x puis reduction (anticrenelage)
COLORS = [((224, 20, 20), (120, 0, 0)), ((52, 153, 235), (10, 60, 130)),
          ((0, 171, 65), (0, 80, 30)), ((242, 202, 0), (150, 100, 0))]
FONT = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 330)


def pin_mask(cx, cy, r, tip):
    m = Image.new('L', (S, S), 0)
    d = ImageDraw.Draw(m)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    # flancs tangents de la goutte jusqu'a la pointe
    a = math.asin(r / (tip - cy))
    pts = [(cx - r * math.cos(a), cy + r * math.sin(a)), (cx, tip), (cx + r * math.cos(a), cy + r * math.sin(a))]
    d.polygon(pts, fill=255)
    return m


def gradient(c1, c2):
    g = Image.new('RGB', (S, S))
    px = g.load()
    for y in range(S):
        t = y / S
        col = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
        for x in range(S):
            px[x, y] = col
    return g


for n, (c1, c2) in enumerate(COLORS, 1):
    cx, cy, r, tip = S // 2, 470, 400, 1150
    outer = pin_mask(cx, cy, r, tip)
    inner = pin_mask(cx, cy, r - 45, tip - 70)
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    # ombre portee
    sh = Image.new('RGBA', (S, S), (0, 0, 0, 170))
    img.paste(sh, (25, 30), outer.filter(ImageFilter.GaussianBlur(30)))
    # liseré blanc
    img.paste(Image.new('RGBA', (S, S), (250, 250, 250, 255)), (0, 0), outer)
    # corps en degrade
    img.paste(gradient(c1, c2).convert('RGBA'), (0, 0), inner)
    # reflet en haut a gauche
    hl = Image.new('L', (S, S), 0)
    ImageDraw.Draw(hl).ellipse((cx - 300, cy - 330, cx + 120, cy - 60), fill=90)
    hl = hl.filter(ImageFilter.GaussianBlur(40))
    img.paste(Image.new('RGBA', (S, S), (255, 255, 255, 255)), (0, 0), Image.composite(hl, Image.new('L', (S, S), 0), inner))
    # pastille centrale et numero
    d = ImageDraw.Draw(img)
    d.ellipse((cx - 250, cy - 250, cx + 250, cy + 250), fill=(255, 255, 255, 235))
    txt = 'P%d' % n
    w = d.textlength(txt, font=FONT)
    d.text((cx - w / 2 + 6, cy - 185 + 8), txt, font=FONT, fill=(0, 0, 0, 90))
    d.text((cx - w / 2, cy - 185), txt, font=FONT, fill=c2)
    img.resize((300, 300), Image.LANCZOS).save(os.path.join(OUT, 'pin%d.png' % n))
print('ok')
