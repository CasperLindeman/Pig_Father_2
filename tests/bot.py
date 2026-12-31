"""En bot som spiller gjennom hele spillet. Gir en liste med taster som kan spilles av igjen."""
from pigfather.world import World, Input, W, H, L5, L7


class Bot:
    def __init__(self, world=None):
        self.w, self.log, self.god = world or World(), [], False

    def do(self, **k):
        i = Input(**k)
        self.w.step(i)
        self.log.append(i)
        if self.god:
            self.w.man.health = 5
        assert self.w.man.health > 0, f"døde i rom {self.w.room}"

    def until(self, cond, act, limit=1500):
        w, n = self.w, 0
        while not cond(w):
            self.do(**act(w))
            n += 1
            assert n < limit, f"sto fast i rom {w.room} på {w.man.x:.0f},{w.man.y:.0f}"

    def go(self, cond, d, jump=lambda w: False, limit=1500, **k):
        self.until(cond, lambda w: dict(left=d < 0, right=d > 0, jump=jump(w), **k), limit)

    def goto(self, x, jump=False):
        w, r = self.w, self.w.room
        self.until(lambda w: abs(w.man.x - x) <= 5 or w.room != r,
                   lambda w: dict(left=w.man.x > x, right=w.man.x < x, jump=jump), 600)

    def part1(self):
        w, m = self.w, self.w.man
        hole = lambda w: w.room == 1 and 760 < m.x < 990
        self.go(lambda w: w.room == 2, -1)
        self.go(lambda w: m.jump, -1)
        self.go(lambda w: w.room == 1, 1)
        self.go(lambda w: w.room == 3, 1, hole)
        self.go(lambda w: w.room == 4, 1, lambda w: m.x > 680)
        self.go(lambda w: m.x > 600, 1)
        self.do(use=True)
        assert w.room == 5
        # koden: opp høyre, opp venstre, ned venstre x2, ned høyre
        for want, side, up in ((1, 1, 1), (2, -1, 1), (3, -1, 0), (4, -1, 0), (5, 1, 0)):
            if up:
                self.goto(W / 2 + side * 240 - 19)
                self.go(lambda w: w.code == want, side, lambda w: m.y > L5 - 37.5 or m.is_jump)
            else:
                self.goto(W / 2)
                self.go(lambda w: w.code == want, side)
        self.goto(120)
        self.goto(120, True)
        for edge, x, y in ((120, 140, L5), (185, 255, H * .425), (325, 400, H * .3), (480, 625, H * .175),
                           (700, 985, H * .3), (1050, 1120, H * .175)):
            self.goto(edge)
            for _ in range(400):
                if m.grounded and abs(m.y + m.h - y) < 1 and abs(m.x - x) < 30 or w.room == 6:
                    break
                self.do(left=m.x > x + 5, right=m.x < x - 5, jump=m.y + m.h > y + 1)
            else:
                raise AssertionError(f"trapp {x},{y}: {m.x},{m.y}")
        self.go(lambda w: w.room == 6, 1, lambda w: m.y > 100)
        self.until(lambda w: w.room == 4, lambda w: dict(use=True))
        # muren i rom 3, så opp til rom 7
        self.go(lambda w: w.room == 3, -1)
        self.goto(1050)
        self.until(lambda w: w.wall3.health == 0 and not w.bullets,
                   lambda w: dict(left=m.x > 700, shoot=m.x < 720, jump=m.x > 800))
        self.go(lambda w: w.room == 2, -1, lambda w: m.x < 480)
        self.go(lambda w: w.room == 7, 1)
        if m.x > 1100:
            self.go(lambda w: w.room == 8, 1)
            self.go(lambda w: w.room == 7, -1)
        self.goto(690)
        self.until(lambda w: w.rope7.health == 0, lambda w: dict(shoot=True))
        for _ in range(60):
            self.do()
        self.until(lambda w: m.grounded and m.y < 600, lambda w: dict(right=m.y < 590, jump=True))
        # hylla er for høy: dunk hodet i undersiden, gli ut til høyre og hopp på nytt derfra
        self.go(lambda w: m.y == L7 + 30 and m.x < 595, -1,
                lambda w: True)
        self.go(lambda w: m.x >= 600, 1, lambda w: True)
        self.until(lambda w: m.y + m.h < L7, lambda w: dict(jump=True))
        self.go(lambda w: m.grounded and m.x < 500, -1, lambda w: m.x > 560)
        for _ in range(60):
            self.do()
        self.until(lambda w: m.devil, lambda w: dict(shoot=True))
        # gjennom djeveldøra og ned til Satan
        self.go(lambda w: w.room == 8, 1, lambda w: 780 < m.x < 960)
        self.go(lambda w: w.room == 1, 1)
        self.go(lambda w: w.room == 3, 1, hole)
        self.go(lambda w: w.room == 4, 1, lambda w: m.x > 680)
        self.go(lambda w: m.y > 600, 1)
        self.go(lambda w: w.room == 9, -1)
        return self.log

    def stomp(self, w):
        m, e = w.man, w.satan
        above = m.y + m.h < e.y - 5
        x = e.x + 80 if above else 110      # opp med heisen til venstre, så ned på hodet
        return dict(left=m.x > x + 5, right=m.x < x - 5, jump=not above)

    def satan(self):
        """Ikke noe pen kamp: helsen fylles på hele tiden."""
        w, m, e = self.w, self.w.man, self.w.satan
        self.god = True

        self.go(lambda w: w.room == 10, 1)
        self.until(lambda w: e.health1 <= 0, lambda w: dict(right=m.facing < 0, jump=False, shoot=True), 6000)
        self.goto(1100, True)
        self.until(lambda w: e.health2 <= 0, lambda w: dict(left=m.facing > 0, shoot=True), 6000)
        self.until(lambda w: e.health3 <= 0, self.stomp, 9000)
        self.god = False
        m.hit, m.health = False, 5
        self.go(lambda w: w.room == 12, 1)

    def finale(self):
        w, m, b = self.w, self.w.man, self.w.butcher
        self.go(lambda w: m.can_charge, 1)
        self.until(lambda w: w.room == 13, lambda w: dict(right=True, charge=m.x > 800))
        c1, c2 = w.crushers
        phase = lambda c: (w.age + c.phase) % 150

        def corridor(w):
            if m.x < 480:
                return dict(right=True, jump=215 < m.x)
            if m.x < 585 and w.cracked[13][0].x < 600:
                return dict(right=True, charge=True)
            for c, stop in ((c1, 575), (c2, 925)):
                if stop - 10 < m.x <= stop and not 95 < phase(c) + 20 < 200:
                    pass
                if stop - 15 < m.x < c.x - m.w + 2 and not (125 < phase(c) or phase(c) < 40):
                    return {}
            return dict(right=True, jump=670 < m.x < 860, charge=m.x > 1045)
        self.until(lambda w: w.room == 14, corridor, 3000)

        def fight(w):
            dx = b.x + b.w / 2 - m.x - m.w / 2
            if b.state == "stuck":
                near = abs(dx) < 200
                return dict(left=dx < 0, right=dx > 0, charge=near and (dx > 0) == (m.facing > 0))
            if b.state == "lunge":
                return dict(jump=abs(dx) < 260, left=dx < 0, right=dx > 0)
            danger = any(abs(c.x - m.x) < 150 for c in w.cleavers)
            away = -1 if dx > 0 else 1
            if b.state == "windup" or abs(dx) > 420:
                return dict(jump=danger)
            if (m.x < 60 and away < 0) or (m.x > 1100 and away > 0):
                return dict(jump=True)
            return dict(left=away < 0, right=away > 0, jump=danger)
        self.until(lambda w: w.finished, fight, 9000)
