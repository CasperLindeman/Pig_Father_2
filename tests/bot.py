"""En bot som spiller gjennom hele spillet. Gir en liste med taster som kan spilles av igjen."""
from pigfather.welt import EXITS, KEY4, KEY9, SWORD
from pigfather.world import World, Input, Box, W, H, L5, L7, DOORS, BELTS15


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
        if w.rules_2019:
            self.until(lambda w: m.devil, lambda w: dict(shoot=True))
        else:
            self.until(lambda w: w.gift_ready, lambda w: dict(shoot=True))
            self.goto(400)
            self.until(lambda w: m.devil, lambda w: dict(use=True))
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
        self.go(lambda w: w.ending or w.night, 1)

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

    # ------------------------------------------------------------- Die Welt
    def path(self, tx, ty):
        """Korteste vei på et rutenett på 10 px, med plass til hele grisen."""
        z = self.w.welt
        key = (z.room, z.opened, z.key4, z.key9, z.boss.state in ("lost", "awake"), z.boss.state == "awake")
        if key not in self.free:
            walls = z.walls()
            self.free[key] = {(i, j) for i in range(0, 117) for j in range(0, 77)
                              if not any(Box(i * 10 - 3, j * 10 - 3, 42, 42).hits(b) for b in walls)}
        free = self.free[key]
        start = min(free, key=lambda p: abs(p[0] * 10 - z.me.x) + abs(p[1] * 10 - z.me.y))
        goal = min(free, key=lambda p: abs(p[0] * 10 - tx) + abs(p[1] * 10 - ty))
        prev, queue = {goal: None}, [goal]
        for p in queue:                     # bakfra, så prev peker mot målet
            if p == start:
                break
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (p[0] + d[0], p[1] + d[1])
                if n in free and n not in prev:
                    prev[n] = p
                    queue.append(n)
        assert start in prev, f"ingen vei i rom {z.room} til {tx},{ty}"
        n = prev[start] or start
        ahead = prev[n] or n
        if abs(start[0] * 10 - z.me.x) + abs(start[1] * 10 - z.me.y) > 9:
            n = start
        elif ahead[0] == start[0] or ahead[1] == start[1]:
            n = ahead
        return n[0] * 10 - z.me.x, n[1] * 10 - z.me.y

    def steer(self, tx, ty):
        dx, dy = self.path(tx, ty)
        return dict(left=dx < -2.5, right=dx > 2.5, jump=dy < -2.5, down=dy > 2.5)

    def welt_to(self, *rooms):
        z = self.w.welt
        edge = {"u": (582, -5), "d": (582, 765), "l": (-5, 382), "r": (1165, 382)}
        for room in rooms:
            way = next(k for k, v in EXITS[z.room].items() if v == room)
            here = z.room
            push = dict(u=dict(jump=True), d=dict(down=True), l=dict(left=True), r=dict(right=True))[way]

            def act(w):
                m = z.me
                x, y = edge[way]
                near = (abs(m.x - x) < 25 and abs(m.y - y) < 60) if way in "ud" else (abs(m.y - y) < 25 and abs(m.x - x) < 60)
                return push if near else self.steer(x, y)
            self.until(lambda w: z.room != here or w.room < 20, act, 3000)

    def welt_grab(self, thing, done):
        self.until(lambda w: done(), lambda w: self.steer(thing.x, thing.y), 4000)

    def wake_all(self):
        z = self.w.welt

        def act(w):
            left = [b for b in z.pigs if b.room == z.room and not b.awake]
            b = min(left, key=lambda b: abs(b.x - z.me.x) + abs(b.y - z.me.y))
            dx, dy = b.x - z.me.x, b.y - z.me.y
            if max(abs(dx), abs(dy)) < 78 and min(abs(dx), abs(dy)) < 30:
                k = dict(left=dx < 0, right=dx > 0) if abs(dx) > abs(dy) else dict(jump=dy < 0, down=dy > 0)
                return dict(shoot=True, **k)
            return self.steer(b.x, b.y)
        self.until(lambda w: not [b for b in z.pigs if b.room == z.room and not b.awake], act, 6000)

    def welt(self, everyone):
        """Juksing: livet fylles på. Testen gjelder om alt kan nås og gjøres."""
        w, z = self.w, self.w.welt
        self.god, self.free = True, {}
        self.welt_to(1, 2)
        self.welt_grab(SWORD, lambda: z.sword)
        self.welt_to(1, 3)
        for room in (3, 4, 5, 6):           # eneste vei til rom 7 går rundt hele kartet
            if room > 3:
                self.welt_to(room)
            if room == 4:
                self.welt_grab(KEY4, lambda: z.key4)
            if everyone:
                self.wake_all()
        self.welt_to(3)
        self.welt_to(7)
        if everyone:
            self.wake_all()
        self.welt_grab(KEY9, lambda: z.key9)
        self.welt_to(3, 1)
        self.until(lambda w: z.opened, lambda w: self.steer(582, 52))
        self.welt_to(9)
        b, m = z.boss, z.me

        def fight(w):
            b = z.boss
            dx, dy = b.x + 65 - m.x - 18, b.y + 65 - m.y - 18
            if b.state == "dizzy":
                if max(abs(dx), abs(dy)) < 118 and min(abs(dx), abs(dy)) < 60:
                    k = dict(left=dx < 0, right=dx > 0) if abs(dx) > abs(dy) else dict(jump=dy < 0, down=dy > 0)
                    return dict(shoot=True, **k)
                return dict(left=dx < -40, right=dx > 40, jump=dy < -40, down=dy > 40)
            if b.state == "lost":
                return dict(use=True) if max(abs(dx), abs(dy)) < 115 else dict(left=dx < -40, right=dx > 40, jump=dy < -40, down=dy > 40)
            return {}
        self.until(lambda w: z.boss.state == "awake", fight, 9000)
        self.god = False
        self.welt_to(17)
