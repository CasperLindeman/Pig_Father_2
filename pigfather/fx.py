"""Pynt: partikler, risting, og klem-og-strekk. Leser World, men endrer den aldri."""
import math
import random
import pygame

FIRE = [(255, 240, 150), (255, 180, 40), (240, 90, 20), (140, 40, 20)]
DUST = [(200, 190, 170), (160, 150, 130)]
BLOOD = [(220, 0, 0), (150, 0, 0), (255, 70, 70)]
GOLD = [(255, 230, 120), (255, 200, 40), (255, 255, 255)]
STONE = [(120, 110, 110), (80, 75, 75), (160, 150, 145)]
PIG = [(255, 0, 255), (255, 150, 255), (255, 255, 255)]


class Particles:
    def __init__(self):
        self.items = []

    def burst(self, x, y, colours, n=12, speed=4, up=0, grav=.25, size=6, life=30):
        for _ in range(n):
            a, s = random.uniform(0, math.tau), random.uniform(.2, 1) * speed
            self.items.append([x, y, math.cos(a) * s, math.sin(a) * s - up, grav,
                               random.uniform(.5, 1) * size, random.randint(life // 2, life), life, random.choice(colours)])
        del self.items[:-600]

    def step(self):
        for p in self.items:
            p[0] += p[2]
            p[1] += p[3]
            p[3] += p[4]
            p[6] -= 1
        self.items = [p for p in self.items if p[6] > 0]

    def draw(self, win):
        for x, y, _, _, _, size, left, life, colour in self.items:
            s = max(1, size * min(1, 1.6 * left / life))
            pygame.draw.rect(win, colour, (x - s / 2, y - s / 2, s, s))


class Fx:
    def __init__(self):
        self.p = Particles()
        self.shake = 0.0
        self.squash = 0.0        # over 0: flat og bred, under 0: lang og tynn
        self.flash = 0
        self.fade = 0
        self.trail = []
        self.t = 0

    def handle(self, events, world):
        b = self.p.burst
        for name, x, y in events:
            if name == "jump":
                self.squash = -.35
                b(x, y, DUST, 6, 2)
            elif name == "land":
                self.squash = .35
                b(x, y, DUST, 6, 2.5, .5)
            elif name == "shoot":
                b(x, y, FIRE, 6, 3, grav=0, life=14)
            elif name in ("wall_hit", "clang"):
                b(x, y, STONE if name == "wall_hit" else GOLD, 10, 4)
                self.shake = max(self.shake, 3)
            elif name in ("smash", "wall_break"):
                b(x, y, STONE, 50, 9, 2, size=16, life=50)
                self.shake = 14
            elif name == "crush":
                b(x, y, STONE, 14, 5, 2)
                self.shake = max(self.shake, 7)
            elif name == "hurt":
                b(x, y, BLOOD, 18, 5, 2)
                self.shake, self.flash = 10, 8
            elif name in ("satan_hit", "stomp", "butcher_hit"):
                b(x, y, BLOOD, 26, 7, 2, size=10, life=40)
                self.shake = max(self.shake, 4 if name == "satan_hit" else 12)
            elif name in ("satan_dead", "butcher_dead"):
                for _ in range(4):
                    b(x + random.uniform(-80, 80), y + random.uniform(0, 100), BLOOD + FIRE, 60, 12, 4, size=16, life=90)
                self.shake = 30
            elif name in ("pickup", "solved", "heal", "free", "wake"):
                b(x, y, GOLD, 40, 6, 1, grav=.05, life=50)
            elif name == "torch":
                b(world.man.x, world.man.y, FIRE, 16, 4, 2, grav=-.05)
            elif name == "warp":
                b(x, y, [(0, 255, 0), (255, 255, 0)], 16, 5, grav=0)
            elif name == "devil":
                b(x, y, FIRE + BLOOD, 120, 11, 2, size=12, life=70)
                self.shake = 20
            elif name == "swing":
                pass
            elif name == "costume":
                b(x, y, [(185, 15, 25), (255, 150, 255), (240, 220, 190)], 24, 5, 1, life=24)
            elif name == "bolt":
                b(x, y, [(255, 230, 90), (255, 255, 255)], 30, 9, 2, life=30)
                self.shake = max(self.shake, 9)
            elif name == "charge":
                b(x, y, DUST, 12, 4)
            elif name == "room":
                self.fade = 12
                self.p.items.clear()
                self.trail.clear()

    def step(self, world):
        self.t += 1
        self.p.step()
        self.shake = self.shake * .86 if self.shake > .5 else 0
        self.squash *= .82
        self.flash = max(0, self.flash - 1)
        self.fade = max(0, self.fade - 1)
        m = world.man
        self.trail = ([(m.x, m.y)] + self.trail)[:6] if m.charge else self.trail[:-1]
        r, rnd = world.room, random.random
        if r in (12, 13, 14, 16) and rnd() < .3:        # glør
            self.p.burst(random.uniform(0, 1200), 740, FIRE, 1, 1, 3, grav=-.01, size=5, life=120)
        elif r == 11 and rnd() < .5:
            self.p.burst(random.uniform(0, 1200), random.uniform(0, 750), GOLD, 1, .5, grav=0, size=4, life=60)
        elif r == 2 and rnd() < .6:                 # lufta løfter til høyre
            self.p.burst(random.uniform(950, 1190), 420, [(120, 200, 255), (200, 240, 255)], 1, .5, 5, grav=0, size=5, life=60)
        if world.room == 9 and rnd() < .3:
            self.p.burst(random.uniform(60, 1190), 690, [(120, 255, 160)], 1, .5, 2, grav=0, size=6, life=70)

    def offset(self):
        s = self.shake
        return (random.uniform(-s, s), random.uniform(-s, s)) if s else (0, 0)
