"""En bot som spiller gjennom hele spillet. Gir en liste med taster som kan spilles av igjen."""
from pigfather.world import World, Input, W, H, L5, L7, DOORS, BELTS15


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

    def photo(self):
        """Fra hylla i rom 7 (med glorie) til bildet og tilbake."""
        w, m = self.w, self.w.man
        self.go(lambda w: w.room == 11, -1, lambda w: m.x < 60)
        self.go(lambda w: w.photo, -1)
        self.go(lambda w: w.room == 7, 1)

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

    def crown(self):
        """Vent til slakteren har tatt faren din, ta kronen og følg etter."""
        w, m = self.w, self.w.man
        self.until(lambda w: w.abducted, lambda w: dict(right=m.x < 700, left=m.x > 720), 3000)
        self.go(lambda w: m.can_charge, 1)
        self.go(lambda w: w.room == 12, 1)
        self.until(lambda w: not w.cracked[12], lambda w: dict(right=True, charge=m.x > 100))

    def door(self, room, play):
        w, m = self.w, self.w.man
        self.goto(DOORS[room] + 26)
        self.until(lambda w: w.room == room, lambda w: dict(use=m.grounded))
        self.until(lambda w: room in w.done, play, 4000)
        self.go(lambda w: w.room == 12, 1)

    def slaughterhouse(self, order=(13, 15, 16)):
        w, m = self.w, self.w.man
        c1, c2 = w.crushers
        phase = lambda c: (w.age + c.phase) % 150
        up = lambda c: 118 < phase(c) or phase(c) < 40      # oppe lenge nok til å gå under

        def grinder(w):
            for c in (c1, c2):
                if c.x - 60 < m.x <= c.x - m.w + 2 and not up(c):
                    return {}
            edge = any(a - 32 < m.x < a for a in (240, 560, 880))
            return dict(right=True, charge=edge)

        def belts(w):
            near = any(0 < c.x - m.x < 150 for c in w.crates)
            on = any(x - 30 < m.x < x + n for x, n in BELTS15)
            return dict(right=True, charge=on, jump=near and m.charge_cd > 0)

        # (hvor du skal, og hvilken vei du skal storme)
        plan = [(150, 522.5, 1), (440, 432.5, 0), (680, 342.5, 1), (1000, 252.5, 0), (850, 162.5, -1)]
        at = [0]

        def pigsty(w):
            i = min(at[0], 4)
            x, y, charge = plan[i]
            there = m.grounded and abs(m.y - y) < 1
            if there and abs(m.x - x) < 12 or (charge and there and m.charge):
                if not charge or len(w.cracked[16]) <= {0: 2, 2: 1, 4: 0}[i]:
                    at[0] += 1
                    return {}
                return dict(left=charge < 0, right=charge > 0, charge=m.facing == charge)
            if m.charge:
                return {}
            # stå på kanten først, så rett opp og inn
            edge = {1: 340, 2: 548, 3: 860, 4: 975}.get(i)
            if edge and m.y > y + 60 and m.grounded and abs(m.x - edge) > 6:
                return dict(left=m.x > edge, right=m.x < edge)
            return dict(left=m.x > x + 5, right=m.x < x - 5, jump=m.y > y + 1)

        for r in order:
            self.door(r, {13: grinder, 15: belts, 16: pigsty}[r])
        self.go(lambda w: w.room == 14, 1)

    def finale(self):
        w, m, b = self.w, self.w.man, self.w.butcher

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
        self.go(lambda w: w.ending or w.room == 17, 1)

    def god_fight(self):
        w, m, g = self.w, self.w.man, self.w.boss
        way = [1]

        def play(w):
            if m.x > 1000:
                way[0] = -1
            elif m.x < 150:
                way[0] = 1
            if g.state == "sit":
                return dict(shoot=True, right=m.facing < 0)
            if g.state == "foot":
                dx = g.x - m.x - m.w / 2
                return dict(left=dx < 0, right=dx > 0, charge=abs(dx) < 220 and (dx > 0) == (m.facing > 0))
            return dict(left=way[0] < 0, right=way[0] > 0)
        self.until(lambda w: w.ending, play, 9000)
