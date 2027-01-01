"""Meny, død, omstart og rekorder, uten skjerm og lydkort."""
import os
import tempfile
import unittest
from pathlib import Path
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame
from pigfather import records
from pigfather.app import App, ENDINGS
from pigfather.world import Input


class AppTest(unittest.TestCase):
    def setUp(self):
        records.FILE = Path(tempfile.mkdtemp()) / "r.json"
        self.app = App()

    def test_die_and_retry(self):
        a = self.app
        a.key(pygame.K_RETURN)
        a.w.man.health = 1
        while a.scene == "play" and a.w.room == 1:
            a.update(Input(right=True))         # faller i hullet
            a.draw()
        self.assertEqual(a.w.man.health, 0)
        ticks = a.w.ticks
        a.key(pygame.K_RETURN)
        self.assertEqual((a.scene, a.w.man.health, a.w.deaths, a.w.room, a.w.ticks), ("play", 5, 1, 1, ticks))

    def test_draws_every_room_in_both_styles(self):
        a = self.app
        a.new_game()
        for classic in (False, True):
            a.r.classic = classic
            for room in range(1, 18):
                a.w.room, a.w.door2, a.w.code = room, 9, 5
                a.fx.handle([("smash", 100, 100)], a.w)
                a.fx.step(a.w)
                a.draw()
            for state in ("sit", "bolts", "aim", "foot", "end"):
                a.w.room, a.w.boss.state, a.w.boss.y, a.w.boss.bolts = 17, state, 600, [[300, 10], [500, 45]]
                a.draw()
            a.w.room = 14
            for state in ("windup", "lunge", "stuck", "dead"):
                a.w.butcher.state = state
                a.w.finished = state == "dead"
                a.draw()

    def test_draws_die_welt(self):
        a = self.app
        for fate in ("standard", "mercy"):
            a.new_game()
            a.w.fate = fate
            a.w.enter_welt()
            z = a.w.welt
            for room in range(1, 10):
                z.room, a.w.room = room, 20 + room
                for facing in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    z.face, z.swing = facing, 5
                    a.draw()
            z.follow, z.trail, z.sword, z.key9 = [0, 1, 2], [(300, 300)] * 50, True, True
            z.orbs = [[400, 400, 1, 1]]
            for state in ("walk", "wind", "dizzy", "lost", "awake"):
                z.boss.state = state
                a.draw()

    def test_draws_every_ending(self):
        a = self.app
        a.new_game()
        for name in ENDINGS:
            for a.w.fate in ("hitman", "standard", "patricide", "mercy") if name == "satan" else ("mercy",):
                if name == "satan" and a.w.fate == "mercy":
                    continue
                a.w.ending, a.scene = name, "ending"
                a.draw()
        a.w.ending = "satan"
        a.key(pygame.K_RETURN)
        self.assertEqual(a.scene, "play")
        a.w.ending, a.scene = "duo", "ending"
        a.key(pygame.K_RETURN)
        self.assertEqual(a.scene, "menu")
        a.draw()

    def test_records(self):
        records.save(100, 0)
        records.save(120, 0)
        records.save(50, 2)
        self.assertEqual(records.load(), {"satan": 100, "satan_with_deaths": 50})


if __name__ == "__main__":
    unittest.main()
