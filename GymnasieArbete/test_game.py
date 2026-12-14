import os
import unittest
from random import Random

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame as pg
from main import Game
from battle import Battle, CREATURES
from world import World
from player import Player


class GridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = World()

    def test_map(self):
        world = self.world
        cells = {(x,y) for x in range(world.width) for y in range(world.height)}
        self.assertEqual(world.reachable(), {p for p in cells if world.walkable(p)})
        self.assertEqual(world.ground[world.start], "path")
        self.assertTrue(all(p not in world.ground for p in world.objects))

    def test_battle_choices(self):
        for species in CREATURES:
            fight = Battle(species, Random(5))
            fight.act("attack")
            self.assertTrue(fight.heavy)
            before = fight.hp
            fight.act("guard")
            self.assertGreater(fight.hp, before)
            while not fight.result:
                fight.act("guard" if fight.heavy else "attack")
            self.assertEqual(fight.enemy_hp, 0)
            fight = Battle(species, Random(5))
            fight.hp = 1
            fight.act("attack")
            self.assertEqual(fight.hp, 0)
            self.assertTrue(fight.result)

    def test_grass_encounter(self):
        pg.init()
        try:
            game = Game()
            self.assertFalse(game.arrive(game.world.start))
            self.assertEqual(game.grass_steps, 0)
            game.player.press("w", (0,-1))
            game.grass_steps = 7
            game.player.update(.5,game.world,False,game.arrive)
            self.assertEqual(game.player.visual, (13,24))
            self.assertIsNotNone(game.battle)
            self.assertFalse(game.player.held)
            game.draw()
            game.event(pg.event.Event(pg.KEYDOWN,key=pg.K_3))
            self.assertTrue(game.battle.result)
            game.event(pg.event.Event(pg.KEYDOWN,key=pg.K_RETURN))
            self.assertIsNone(game.battle)
            self.assertEqual(game.player.cell, (13,24))
            for size, source in zip(game.scaled.get_size(), game.view.get_size()):
                self.assertEqual(size % source, 0)
        finally:
            pg.quit()

    def test_quick_taps_and_turns(self):
        player = Player(self.world.start)
        for key, direction in [("d",(1,0)), ("s",(0,1))]:
            player.press(key, direction)
            player.release(key)
        player.update(.125, self.world, False)
        self.assertEqual(player.cell, (14,25))
        self.assertEqual(player.visual, (13.5,25))
        player.update(.125, self.world, False)
        self.assertEqual(player.visual, (14,25))
        player.update(.25, self.world, False)
        self.assertEqual(player.visual, (14,26))
        player.update(1, self.world, False)
        self.assertEqual(player.cell, (14,26))

    def test_held_run(self):
        player = Player(self.world.start)
        player.press("d",(1,0))
        player.update(.5, self.world, False)
        self.assertEqual(player.visual, (15,25))
        player.update(.5, self.world, True)
        self.assertAlmostEqual(player.visual[0], 18.4)

    def test_collisions(self):
        checked = set()
        for x,y in self.world.reachable():
            for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
                p = x+dx,y+dy
                if self.world.walkable(p):
                    continue
                player = Player((x,y))
                player.press("test",(dx,dy))
                player.update(1,self.world,True)
                self.assertEqual(player.visual,(x,y))
                checked.add(self.world.objects.get(p, self.world.ground.get(p,"edge")))
        self.assertEqual(checked, {"tree","rock","bush","water","edge"})

    def test_fullscreen_loop_assets_and_camera(self):
        pg.init()
        try:
            game = Game()
            camera = game.camera
            for pos in [(0,0), (63,0), (0,41), (63,41), game.world.start]:
                camera.follow(pos)
                for value, limit in zip((camera.x,camera.y), camera.limit):
                    self.assertTrue(0 <= value <= limit)
                game.draw()
            game.event(pg.event.Event(pg.KEYDOWN,key=pg.K_g))
            self.assertTrue(game.grid)
            game.event(pg.event.Event(pg.KEYDOWN,key=pg.K_d))
            game.player.update(.1,game.world,False)
            game.event(pg.event.Event(pg.KEYDOWN,key=pg.K_r))
            self.assertEqual(game.player.visual,game.world.start)
            pg.event.post(pg.event.Event(pg.KEYDOWN,key=pg.K_ESCAPE))
            game.run()
        finally:
            pg.quit()


if __name__ == "__main__":
    unittest.main()
