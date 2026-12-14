import math
from random import Random

import pygame as pg

from assets import Assets, TILE
from battle import Battle, CREATURES, creature_image, draw_battle
from player import Player
from world import World, world_random


DIRECTIONS = {
    pg.K_w: (0,-1), pg.K_UP: (0,-1), pg.K_s: (0,1), pg.K_DOWN: (0,1),
    pg.K_a: (-1,0), pg.K_LEFT: (-1,0), pg.K_d: (1,0), pg.K_RIGHT: (1,0),
}


class Camera:
    def __init__(self, view, world):
        self.width, self.height = view
        self.limit = world.width*TILE-self.width, world.height*TILE-self.height
        self.x = self.y = 0

    def follow(self, pos, dt=None):
        factor = 1 if dt is None else 1 - math.exp(-9 * dt)
        x = min(self.limit[0], max(0, (pos[0]+.5)*TILE-self.width/2))
        y = min(self.limit[1], max(0, (pos[1]+.5)*TILE-self.height/2))
        self.x += (x-self.x)*factor
        self.y += (y-self.y)*factor


class Game:
    def __init__(self):
        self.screen = pg.display.set_mode((0, 0), pg.FULLSCREEN)
        pg.display.set_caption("Pixel Adventure")
        self.world = World()
        sw, sh = self.screen.get_size()
        zoom = max(1, round(min(sw/640, sh/360)),
                   math.ceil(sw/(self.world.width*TILE)),
                   math.ceil(sh/(self.world.height*TILE)))
        self.view = pg.Surface((sw//zoom, sh//zoom))
        self.scaled = pg.Surface((self.view.get_width()*zoom, self.view.get_height()*zoom))
        self.frame = self.scaled.get_rect(center=self.screen.get_rect().center)
        self.screen.fill("#203b37")
        self.rng = Random()
        self.camera = Camera(self.view.get_size(), self.world)
        self.reset()
        self.assets = Assets()
        self.creatures = {c: creature_image(c) for c in CREATURES}
        self.grass_help = "Högt gräs   Här lever vilda varelser"
        self.tiles = {}
        for y in range(self.world.height):
            for x in range(self.world.width):
                kind = self.world.ground.get((x,y), "grass")
                variant = int(16*world_random(x,y,2))
                tile = self.assets.tiles[kind, variant]
                if kind in ("water", "path"):
                    tile = self.edge_tile(tile, kind, x, y)
                self.tiles[x,y] = tile
        self.font = pg.font.Font(None, 16)
        self.help = self.font.render("WASD/pilar Gå   Shift Spring   G Rutnät   R Start   Esc Avsluta",
                                     True, "#e5eedb", "#24382f")
        self.grid = False
        self.clock = pg.time.Clock()

    def edge_tile(self, base, kind, x, y):
        edges = [((0,-1),(0,0),(31,0)), ((0,1),(0,31),(31,31)),
                 ((-1,0),(0,0),(0,31)), ((1,0),(31,0),(31,31))]
        tile = base
        for (dx,dy), start, end in edges:
            if self.world.ground.get((x+dx,y+dy)) != kind:
                if tile is base:
                    tile = base.copy()
                color = "#b7c699" if kind == "water" else "#a58d5e"
                pg.draw.line(tile, color, start, end, 2)
        return tile

    def reset(self):
        self.player = Player(self.world.start)
        self.battle = None
        self.grass_steps = 0
        self.camera.follow(self.player.visual)

    def arrive(self, cell):
        if self.world.ground.get(cell) != "tall_grass":
            return False
        self.grass_steps += 1
        if self.grass_steps >= 2 and (self.grass_steps >= 8 or self.rng.random() < .25):
            self.battle = Battle(self.rng.choice(CREATURES), self.rng)
            self.grass_steps = 0
            return True
        return False

    
    def event(self, e):
        if e.type == pg.QUIT:
            return False

        if self.battle:

            # MUSKLICK
            if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                if not self.battle.result:
                    scale_x = self.frame.width / self.view.get_width()
                    scale_y = self.frame.height / self.view.get_height()

                    mouse_pos = (
                        (e.pos[0] - self.frame.left) / scale_x,
                        (e.pos[1] - self.frame.top) / scale_y
                    )

                    for i, rect in enumerate(self.battle.button_rects):
                        if rect.collidepoint(mouse_pos):
                            self.battle.act(i)
                            return True

                    if self.battle.fly_rect.collidepoint(mouse_pos):
                        self.battle.act("fly")

                return True

            # TANGENTBORD
            if e.type == pg.KEYDOWN:

                if self.battle.result:
                    if e.key in (pg.K_RETURN, pg.K_KP_ENTER):
                        if self.battle.hp == 0:
                            self.reset()

                        self.battle = None

                else:
                    actions = {
                        pg.K_1: 0,
                        pg.K_2: 1,
                        pg.K_3: 2,
                        pg.K_4: 3,
                        pg.K_KP1: 0,
                        pg.K_KP2: 1,
                        pg.K_KP3: 2,
                        pg.K_KP4: 3
                    }

                    if e.key in actions:
                        self.battle.act(actions[e.key])

                    elif e.key == pg.K_ESCAPE:
                        self.battle.act("fly")

            return True

        # VANLIGA SPELKONTROLLER
        if e.type == pg.KEYDOWN:
            if e.key == pg.K_ESCAPE:
                return False

            if e.key in DIRECTIONS:
                self.player.press(e.key, DIRECTIONS[e.key])

            elif e.key == pg.K_g:
                self.grid = not self.grid

            elif e.key == pg.K_r:
                self.reset()

        elif e.type == pg.KEYUP:
            self.player.release(e.key)

        elif e.type == pg.WINDOWFOCUSLOST:
            self.player.held.clear()
            self.player.taps.clear()

        return True


    def draw(self):
        ox, oy = round(self.camera.x), round(self.camera.y)
        w, h = self.view.get_size()
        left, top = ox//TILE, oy//TILE
        right = math.ceil((ox+w)/TILE)
        bottom = math.ceil((oy+h)/TILE)
        for y in range(top, bottom):
            for x in range(left, right):
                pos = (x*TILE-ox, y*TILE-oy)
                self.view.blit(self.tiles[x,y], pos)
                if self.grid:
                    pg.draw.rect(self.view, "#527351", (*pos,TILE,TILE), 1)
        items = []
        for y in range(top, min(self.world.height, bottom+2)):
            for x in range(max(0,left-1), min(self.world.width,right+1)):
                kind = self.world.objects.get((x,y))
                if kind:
                    items.append((y+1, x+.5, kind))
        px, py = self.player.visual
        items.append((py+.95, px+.5, "player"))
        for foot, center, kind in sorted(items):
            point = round(center*TILE)-ox, round(foot*TILE)-oy
            if kind == "player":
                sprite = self.assets.player[self.player.facing]
                pg.draw.ellipse(self.view, "#4c693e", (point[0]-8, point[1]-4, 16, 4))
                bob = round(2*math.sin(math.pi*self.player.progress))
                point = point[0], point[1]-bob
            else:
                sprite = self.assets.objects[kind]
            self.view.blit(sprite, sprite.get_rect(midbottom=point))
        x, y = self.player.cell
        status = self.font.render(f"Ruta {x}, {y}    {self.clock.get_fps():.0f} FPS",
                                  True, "#f3edcd", "#24382f")
        self.view.blit(status, (5,5))
        if self.battle:
            draw_battle(self.view, self.battle, self.assets.player["right"],
                        self.creatures[self.battle.species], self.font)
        else:
            self.view.blit(self.help, (5,h-self.help.get_height()-5))
            if self.world.ground.get(self.player.cell) == "tall_grass":
                hint = self.font.render(self.grass_help, False, "#e5eedb", "#24382f")
                self.view.blit(hint, (5, 20))
        pg.transform.scale(self.view, self.scaled.get_size(), self.scaled)
        self.screen.blit(self.scaled, self.frame)
        pg.display.flip()

    def run(self):
        while True:
            dt = min(self.clock.tick(60)/1000, .05)
            for event in pg.event.get():
                if not self.event(event):
                    return
            if not self.battle:
                self.player.update(dt, self.world, pg.key.get_mods() & pg.KMOD_SHIFT,
                                   self.arrive)
            self.camera.follow(self.player.visual, dt)
            self.draw()


if __name__ == "__main__":
    pg.init()
    try:
        Game().run()
    finally:
        pg.quit()
