"""Meny, død, omstart og rekorder, uten skjerm og lydkort."""
import os
import tempfile
import unittest
from pathlib import Path
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame
from pigfather import records
from pigfather.app import App
from pigfather.world import Input


class AppTest(unittest.TestCase):
    def setUp(self):
        records.FILE = Path(tempfile.mkdtemp()) / "r.json"
        self.app = App()

    def test_die_and_retry(self):
        a = self.app
        a.key(pygame.K_RETURN)
        while a.w.room != 3:
            a.update(Input(right=True))         # faller i hullet og går videre
            a.draw()
            if a.scene == "dead":
                break
        self.assertEqual(a.w.man.health, 0)
        ticks = a.w.ticks
        a.key(pygame.K_RETURN)
        self.assertEqual((a.scene, a.w.man.health, a.w.deaths, a.w.room, a.w.ticks), ("play", 5, 1, 1, ticks))

    def test_draws_every_room_in_both_styles(self):
        a = self.app
        a.new_game()
        for classic in (False, True):
            a.r.classic = classic
            for room in range(1, 15):
                a.w.room, a.w.door2, a.w.code = room, 9, 5
                a.fx.handle([("smash", 100, 100)], a.w)
                a.fx.step(a.w)
                a.draw()
            for state in ("windup", "lunge", "stuck", "dead"):
                a.w.butcher.state = state
                a.w.finished = state == "dead"
                a.draw()

    def test_records(self):
        records.save(100, 0)
        records.save(120, 0)
        records.save(50, 2)
        self.assertEqual(records.load(), {"satan": 100, "satan_with_deaths": 50})


if __name__ == "__main__":
    unittest.main()
