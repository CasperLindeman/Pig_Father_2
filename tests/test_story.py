"""De fire møtene med faren din, og alle sluttene."""
import copy
import unittest
from pigfather.world import World, Input, H
from tests.bot import Bot


def arena(devil, photo):
    """Rett inn til Satan, med eller uten drakt og bilde."""
    b = Bot()
    w, m = b.w, b.w.man
    w.room, m.x, m.y, m.jump, m.crown = 9, 1100, 600, True, True
    w.costume, m.devil, w.photo = True, devil, photo
    return b


class Story(unittest.TestCase):
    def to_ending(self, b):
        b.crown()
        b.slaughterhouse()
        b.god = True
        b.finale()
        b.god = False
        return b.w.ending

    def test_three_ways_to_kill(self):
        for devil, photo, fate in ((False, False, "hitman"), (True, False, "standard"), (True, True, "patricide")):
            with self.subTest(fate):
                b = arena(devil, photo)
                b.satan()
                self.assertEqual((b.w.fate, b.w.peace), (fate, False))
                self.assertEqual(self.to_ending(b), fate)
                self.assertTrue(b.w.night)

    def test_reunion(self):
        b = arena(False, True)
        b.go(lambda w: w.room == 10, 1)
        b.do()
        self.assertTrue(b.w.peace)
        health = b.w.satan.health3
        self.assertEqual(self.to_ending(b), "")
        self.assertEqual(b.w.satan.health3, health)
        self.assertEqual(b.w.room, 17)
        home = copy.deepcopy(b)
        for _ in range(300):
            home.do()                       # Gud begynner ikke av seg selv
        home.goto(1050)
        home.do(use=True)
        self.assertEqual(home.w.ending, "mercy")
        b.god_fight()
        self.assertEqual(b.w.ending, "father")

    def test_charge_gives_no_height(self):
        def top(charge):
            w = World(room=9)
            m = w.man
            m.x, m.y, m.jump, m.can_charge = 300, 662.5, True, True
            best = 999
            for i in range(400):
                w.step(Input(jump=True, right=i < 60, charge=charge and i % 25 > 10))
                w.man.x = min(w.man.x, 1000)
                best = min(best, m.y)
            return best
        self.assertEqual(top(True), top(False))

    def test_secret_room_moves_normally_and_hides_a_sheep(self):
        b = Bot()
        w, m = b.w, b.w.man
        w.room, m.x, m.y, m.jump = 11, 1100, 300, True
        for _ in range(100):
            b.do()
        self.assertTrue(m.grounded)
        b.goto(740)
        b.until(lambda w: m.y < 340, lambda w: dict(jump=m.y > 600))
        b.goto(900)
        self.assertTrue(w.sheep and w.costume)
        b.go(lambda w: w.photo, -1)

    def test_take_off_costume_in_the_fight(self):
        b = arena(True, True)
        b.go(lambda w: w.room == 10, 1)
        for _ in range(60):
            b.do()
        self.assertFalse(b.w.peace)
        for _ in range(5):                  # holdt inne teller som ett trykk
            b.do(costume=True)
        self.assertTrue(b.w.peace)
        self.assertFalse(b.w.man.devil)

    def test_photo_then_god_drops_you_without_costume(self):
        """Bildet uten drakt: gå tilbake til Gud og velg selv når du vil ned."""
        b = Bot()
        w, m = b.w, b.w.man
        w.room, m.x, m.y, m.jump, m.crown, w.photo, w.code, w.god, w.god_wait = 5, 1120, 80, True, True, True, 5, 4, 0
        b.go(lambda w: w.room == 6, 1, lambda w: True)
        for _ in range(400):
            b.do()                          # blir ikke kastet ut
        self.assertEqual(w.room, 6)
        b.goto(1060)
        b.do(use=True)
        self.assertEqual(w.room, 4)
        b.go(lambda w: m.y > 600, 1)
        b.go(lambda w: w.room == 9, -1)
        b.go(lambda w: w.room == 10, 1)
        b.do()
        self.assertTrue(w.peace)

    def test_photo_in_the_secret_room(self):
        b = Bot()
        w, m = b.w, b.w.man
        w.room, m.x, m.y, m.jump, m.crown = 7, 300, 445, True, True
        b.photo()
        self.assertTrue(w.photo)
        self.assertEqual(w.room, 7)

    def test_the_door(self):
        for night, photo, want in ((False, False, "runaway"), (True, True, "home"), (True, False, "")):
            w = World(room=4, night=night, photo=photo)
            w.man.x, w.man.y, w.man.jump = 1000, 110, True
            for _ in range(60):
                w.step(Input(right=True, jump=True))
                if w.ending:
                    break
            self.assertEqual(w.ending, want)

    def test_no_way_down_at_night(self):
        w = World(room=4, night=True)
        w.man.x, w.man.y = 1000, H * .615
        for _ in range(200):
            w.step(Input(right=True))
        self.assertEqual(w.room, 4)

    def test_the_rooms_can_be_done_in_any_order(self):
        for order in ((16, 15, 13), (15, 13, 16)):
            b = Bot()
            w, m = b.w, b.w.man
            w.room, m.x, m.y, m.jump, m.can_charge = 12, 240, 600, True, True
            w.cracked[12].clear()
            b.slaughterhouse(order)
            self.assertEqual(w.room, 14)


if __name__ == "__main__":
    unittest.main()
