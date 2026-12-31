"""Spillet skal kunne fullføres, også den nye delen."""
import unittest
from tests.bot import Bot


class Playthrough(unittest.TestCase):
    def test_whole_game(self):
        b = Bot()
        b.part1()
        self.assertTrue(b.w.man.devil and b.w.man.crown and b.w.man.jump)
        b.satan()
        b.crown()
        b.slaughterhouse()
        b.finale()
        self.assertEqual(b.w.ending, "standard")
