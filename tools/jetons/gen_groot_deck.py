# -*- coding: utf-8 -*-
"""Carte "Groot Deck" du scenario The Gardener (Guardians of The Flarking Galaxy).

Posee sous le vilain ; un double clic met en jeu la carte du dessus du deck
GROOT. Gabarit commun de gen_side_deck.py, en vert, avec une pousse dessinee ici.
Sortie : ./groot_deck/groot_deck.png (630 x 300, soit 63 x 30 dans OCTGN).
Origine : Merlin - deck GROOT de The Gardener (2026-12-20).
"""
import os, math
from gen_trap_deck import HERE, BLACK
from gen_side_deck import deck_card

GREEN, DARK, DARK2 = (74, 140, 52), (20, 36, 18), (32, 54, 28)
LEAF, LEAF2, WOOD, EARTH = (120, 196, 70), (60, 120, 44), (134, 88, 48), (84, 54, 34)

def leaf(d, x, y, angle, length, width):
    """A pointed leaf growing from (x, y), with its midrib."""
    ca, sa = math.cos(angle), math.sin(angle)
    left, right = [], []
    for i in range(21):
        t = i / 20.0
        w = width * math.sin(math.pi * t ** 0.8)
        px, py = x + ca * length * t, y + sa * length * t
        left.append((px - sa * w, py + ca * w)); right.append((px + sa * w, py - ca * w))
    pts = left + right[::-1]
    d.polygon(pts, fill=LEAF)
    d.line(pts + [pts[0]], fill=BLACK, width=5, joint='curve')
    d.line([(x, y), (x + ca * length * 0.8, y + sa * length * 0.8)], fill=LEAF2, width=4)

def sapling(d, cx, cy):
    """A young shoot with three leaves, coming out of a mound of earth."""
    base, top = cy + 52, cy - 8
    d.line([(cx, base), (cx - 4, cy + 20), (cx, top)], fill=BLACK, width=20, joint='curve')
    d.line([(cx, base), (cx - 4, cy + 20), (cx, top)], fill=WOOD, width=11, joint='curve')
    leaf(d, cx, top + 6, math.radians(-155), 78, 19)
    leaf(d, cx, top + 6, math.radians(-25), 78, 19)
    leaf(d, cx, top + 4, math.radians(-90), 74, 18)
    d.pieslice((cx - 70, base - 26, cx + 70, base + 40), 180, 360, fill=EARTH, outline=BLACK, width=5)

def card():
    return deck_card('GROOT DECK', ('Double-click: put the top', 'card of the Groot deck', 'into play.'), GREEN, DARK, DARK2, sapling)

if __name__ == '__main__':
    out = os.path.join(HERE, 'groot_deck')
    if not os.path.isdir(out):
        os.makedirs(out)
    card().save(os.path.join(out, 'groot_deck.png'))
    print('ok')
