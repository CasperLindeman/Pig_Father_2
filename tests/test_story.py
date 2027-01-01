"""Møtene med faren din, Die Welt og alle sluttene."""
import unittest
from pigfather.welt import TOTAL
from pigfather.world import World, Input, H, L7
from tests.bot import Bot


def arena(devil, photo):
    """Rett inn til Satan, med eller uten drakt og bilde."""
    b = Bot()
    w, m = b.w, b.w.man
    w.room, m.x, m.y, m.jump, m.crown = 9, 1100, 600, True, True
    w.costume = m.devil = devil
    w.photo = photo
    return b


def surface(fate):
    """Oppe om natta etter slakteren, rett foran døra til Die Welt."""
    w = World(room=4, night=True, photo=True, fate=fate, code=5, god=4, god_wait=0)
    w.man.x, w.man.y, w.man.jump, w.man.crown, w.man.can_charge = 1000, 110, True, True, True
    return Bot(w)


class Story(unittest.TestCase):
    def after(self, b):
        b.crown()
        b.slaughterhouse()
        b.god = True
        b.finale()
        b.god = False
        self.assertTrue(b.w.night)
        return b.w.ending

    def test_three_ways_to_kill(self):
        for devil, photo, fate in ((False, False, "hitman"), (True, False, "standard"), (True, True, "patricide")):
            with self.subTest(fate):
                b = arena(devil, photo)
                b.satan()
                self.assertEqual((b.w.fate, b.w.peace), (fate, False))
                self.assertEqual(self.after(b), "satan")

    def test_reunion_then_god_with_only_dad(self):
        b = arena(False, True)
        b.go(lambda w: w.room == 10, 1)
        b.do()
        self.assertTrue(b.w.peace)
        self.assertEqual(self.after(b), "")
        w, m = b.w, b.w.man
        w.room, w.code, m.x, m.y = 5, 5, 1120, 80          # opp trappa i kirka
        b.go(lambda w: w.room == 17, 1, lambda w: True)
        b.god_fight()
        self.assertEqual(w.ending, "duo")

    def test_costume_stays_on_but_tears_if_you_do_not_fight(self):
        b = arena(True, True)
        w, m = b.w, b.w.man
        b.go(lambda w: w.room == 10, 1)
        for _ in range(60):
            b.do()
        self.assertFalse(w.peace)
        b.until(lambda w: w.peace, lambda w: dict(left=m.x > w.satan.x + 80, right=m.x < w.satan.x + 80), 3000)
        self.assertFalse(m.devil)
        self.assertEqual(w.satan.health3, 8)
        self.assertGreaterEqual(m.health, 1)

    def test_fighting_back_does_not_tear_it(self):
        b = arena(True, True)
        w, m = b.w, b.w.man
        b.go(lambda w: w.room == 10, 1)
        w.satan.health1 = 7
        m.health = 2
        for _ in range(30):
            w.step(Input())
        self.assertFalse(w.peace)

    def test_the_costume_is_a_choice(self):
        w = World(room=7)
        m = w.man
        m.x, m.y, m.jump, w.rope7b.health = 480, 445, True, 0
        for _ in range(120):
            w.step(Input())
        self.assertTrue(w.gift_ready)
        self.assertFalse(m.devil)
        while m.x > 400:
            w.step(Input(left=True))
        self.assertFalse(m.devil)
        w.step(Input(use=True))
        self.assertTrue(m.devil and w.costume)

    def test_you_leave_god_when_you_want(self):
        b = Bot()
        w, m = b.w, b.w.man
        w.room, m.x, m.y, m.jump, m.crown, w.code, w.god, w.god_wait = 5, 1120, 80, True, True, 5, 4, 0
        b.go(lambda w: w.room == 6, 1, lambda w: True)
        for _ in range(400):
            b.do()                          # blir ikke kastet ut
        self.assertEqual(w.room, 6)
        b.goto(1100)
        b.do(use=True)
        self.assertEqual(w.room, 4)
        for _ in range(100):
            b.do()
        self.assertLess(m.y, 500)           # tilbake utenfor kirka, ikke nede hos Satan

    def test_hatch_under_the_rug(self):
        """Bildet viser veien faren din brukte. Ingen drakt trengs."""
        b = Bot()
        w, m = b.w, b.w.man
        w.room, m.x, m.y, m.jump, m.crown = 11, 545, 600, True, True
        b.do(use=True)
        self.assertEqual(w.room, 11)        # ikke før du har funnet bildet
        b.go(lambda w: w.photo, -1)
        b.goto(530)
        b.do(use=True)
        self.assertEqual(w.room, 9)
        b.go(lambda w: w.room == 10, 1)
        b.do()
        self.assertTrue(w.peace)

    def test_hatch_is_closed_at_night(self):
        w = World(room=11, night=True, photo=True)
        w.man.x, w.man.y = 530, 612.5
        w.step(Input(use=True))
        self.assertEqual(w.room, 11)

    def test_photo_in_the_secret_room(self):
        b = Bot()
        w, m = b.w, b.w.man
        w.room, m.x, m.y, m.jump, m.crown = 7, 300, 445, True, True
        b.photo()
        self.assertTrue(w.photo)
        self.assertEqual(w.room, 7)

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
        self.assertTrue(w.sheep)
        self.assertFalse(m.devil)
        b.go(lambda w: w.photo, -1)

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

    def test_the_door(self):
        for night, photo, ending, welt in ((False, False, "forgotten", False), (False, True, "forgotten", False),
                                           (True, False, "", False), (True, True, "", True)):
            w = World(room=4, night=night, photo=photo)
            w.man.x, w.man.y, w.man.jump = 1000, 110, True
            for _ in range(60):
                w.step(Input(right=w.room == 4, jump=w.room == 4))
                if w.ending:
                    break
            self.assertEqual((w.ending, w.room >= 20), (ending, welt))

    def test_die_welt(self):
        for fate, everyone, ending in (("standard", False, "duo"), ("patricide", True, "father"), ("mercy", True, "father")):
            with self.subTest(fate):
                b = surface(fate)
                w = b.w
                b.go(lambda w: w.room >= 20, 1, lambda w: w.man.y > 100)
                b.welt(everyone)
                self.assertEqual(w.room, 17)
                self.assertEqual(w.saved, TOTAL if everyone else 0)
                b.god = True
                b.god_fight()
                self.assertEqual(w.ending, ending)

    def test_holding_right_does_not_throw_you_out_again(self):
        b = surface("standard")
        for _ in range(300):
            b.do(right=True, jump=b.w.man.y > 100 and b.w.room == 4)
        self.assertEqual(b.w.room, 28)
        for _ in range(5):
            b.do()
        self.assertEqual(b.w.room, 28)
        for _ in range(10):
            b.do(left=True)
        self.assertEqual(b.w.room, 28)
        b.until(lambda w: w.room == 4, lambda w: dict(right=True), 60)

    def test_leaving_die_welt_keeps_progress(self):
        b = surface("standard")
        w = b.w
        b.go(lambda w: w.room >= 20, 1, lambda w: w.man.y > 100)
        b.free = {}
        w.welt.sword = True
        b.do()                              # slipp D, ellers blir du værende
        b.welt_to(0)
        self.assertEqual(w.room, 4)
        b.go(lambda w: w.room >= 20, 1, lambda w: w.man.y > 100)
        self.assertTrue(w.welt.sword)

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
