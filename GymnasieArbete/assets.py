from pathlib import Path
from random import Random

import pygame as pg

TILE = 32
ROOT = Path(__file__).resolve().parent / "assets"


def canvas(size=(TILE, TILE)):
    return pg.Surface(size, pg.SRCALPHA)


def make_tree():
    image = canvas((52, 65))
    pg.draw.ellipse(image, (29, 53, 42, 95), (5, 53, 43, 11))
    pg.draw.polygon(image, "#553f33", [(21, 36), (32, 36), (31, 54),
                    (36, 61), (29, 59), (24, 62), (17, 61), (22, 53)])
    pg.draw.rect(image, "#ae8050", (24, 40, 3, 18))
    for x, y, w, h in [(1, 24, 29, 25), (17, 24, 33, 26),
                       (4, 13, 32, 29), (19, 12, 32, 30), (11, 1, 32, 31)]:
        pg.draw.ellipse(image, "#294d40", (x, y, w, h))
        pg.draw.ellipse(image, "#42704b", (x+1, y, w-3, h-5))
        pg.draw.ellipse(image, "#63904e", (x+3, y+1, w-10, h//2))
        pg.draw.line(image, "#91ad63", (x+7, y+5), (x+11, y+4), 2)
    return image


def make_objects():
    rock = canvas()
    pg.draw.ellipse(rock, (36, 59, 43, 110), (2, 22, 28, 8))
    pg.draw.polygon(rock, "#525f62", [(2,23),(8,13),(18,9),(25,13),(30,23),(24,27),(7,27)])
    pg.draw.polygon(rock, "#919e95", [(3,22),(9,14),(18,10),(24,14),(18,20),(8,23)])
    pg.draw.line(rock, "#c4c9ab", (10,14), (16,12), 2)
    bush = canvas()
    for x, y in [(1,15), (14,14), (8,9)]:
        pg.draw.ellipse(bush, "#375b40", (x,y,17,15))
        pg.draw.ellipse(bush, "#699254", (x+1,y,14,10))
        pg.draw.rect(bush, "#db9765", (x+6,y+3,2,2))
    return {"tree": make_tree(), "rock": rock, "bush": bush}


class Assets:
    def __init__(self):
        original = pg.image.load(ROOT / "mange.png").convert_alpha()
        right = pg.transform.scale_by(original, 2)
        self.player = {"right": right, "left": pg.transform.flip(right, True, False)}
        self.objects = make_objects()
        grass = pg.image.load(ROOT / "Pixelgräs med vita blommor.png").convert_alpha()
        # Dela bilden i sammanhängande utsnitt så att detaljerna får plats.
        atlas = pg.transform.scale(grass, (4*TILE, 4*TILE))
        self.tiles = {}
        for i in range(16):
            rng = Random(i)
            tile = canvas()
            tile.fill("#73a553")
            tile.blit(atlas, (0,0), (i%4*TILE, i//4*TILE, TILE, TILE))
            self.tiles["grass", i] = tile
            tall = tile.copy()
            tall.fill((168, 209, 148), special_flags=pg.BLEND_RGB_MULT)
            for row in range(3):
                for col in range(3):
                    x = 5 + 10*col + rng.randrange(-2, 3)
                    y = 9 + 10*row + rng.randrange(-1, 2)
                    pg.draw.polygon(tall, "#39613e", [(x-5,y-6),(x-1,y-3),
                                    (x,y-9),(x+2,y-4),(x+5,y-7),(x+2,y),(x-2,y)])
                    pg.draw.line(tall, "#a5c361", (x,y-7), (x,y-3))
            self.tiles["tall_grass", i] = tall
            meadow = tile.copy()
            for _ in range(5):
                x, y = rng.randrange(2,30), rng.randrange(2,27)
                pg.draw.line(meadow, "#4e773e", (x,y), (x,y+3))
                pg.draw.line(meadow, "#fff1c5", (x-2,y), (x+2,y))
                pg.draw.line(meadow, "#fff1c5", (x,y-1), (x,y+1))
                meadow.set_at((x,y), "#edb251")
            self.tiles["flowers", i] = meadow
            for kind, base, fleck in [("path", "#c8a071", "#b58f63"),
                                       ("water", "#548f99", "#78b4ae")]:
                surface = canvas()
                surface.fill(base)
                for _ in range(9):
                    x, y = rng.randrange(32), rng.randrange(32)
                    length = rng.randrange(2, 7) if kind == "water" else 2
                    pg.draw.line(surface, fleck, (x,y), (x+length,y))
                self.tiles[kind, i] = surface
