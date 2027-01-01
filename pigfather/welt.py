"""Die Welt: verdenen for de døde grisene, sett ovenfra. Bygget på del 2 fra 2019.

Kartet, sverdet, nøkkelen og det gule rommet er fra originalen. Rutene er 50 x 50 og
banen er 1200 x 800. De blå grisene har glemt hvem de er. Sverdet vekker dem, og da
følger de etter deg. I rom 9 venter faren din, eller bestefar hvis faren din lever.

        7
    6   3   1   8  (døra til overflaten)       9 ligger over 1
    5   4   2
"""
import math
from dataclasses import dataclass, field
from pigfather.world import Box, P, S, L

SIZE, SPEED, WW, WH = 36, 4.5, 1200, 800
BORDER = [(0, 0, 50, 350), (0, 450, 50, 350), (0, 0, 550, 50), (0, 750, 550, 50),
          (650, 0, 550, 50), (650, 750, 550, 50), (1150, 0, 50, 350), (1150, 450, 50, 350)]
UP, DOWN, LEFT, RIGHT = (550, 0, 100, 50), (550, 750, 100, 50), (0, 350, 50, 100), (1150, 350, 50, 100)
g = lambda x, y, w, h: (x * 50, y * 50, w, h)
WALLS = {
    1: [g(9, 5, 50, 300), g(10, 5, 200, 50), g(10, 10, 50, 50), g(13, 10, 50, 50), g(14, 5, 50, 300)],
    2: [LEFT, RIGHT, DOWN,                      # labyrinten fra 2019, uendret
        g(2, 2, 50, 400), g(3, 4, 150, 50), g(3, 8, 100, 50), g(4, 9, 100, 50), g(6, 8, 50, 200), g(3, 11, 200, 50),
        g(2, 11, 50, 150), g(5, 12, 50, 100), g(4, 13, 50, 100), g(6, 13, 150, 50), g(8, 11, 50, 100), g(9, 11, 50, 50),
        g(10, 9, 50, 250), g(11, 9, 100, 50), g(13, 9, 50, 250), g(14, 11, 100, 50), g(4, 2, 200, 50), g(7, 3, 50, 150),
        g(4, 6, 250, 50), g(8, 7, 600, 50), g(8, 8, 50, 100), g(19, 4, 50, 150), g(9, 2, 50, 100), g(10, 3, 50, 150),
        g(11, 5, 300, 50), g(16, 6, 50, 50), g(17, 8, 50, 50), g(15, 9, 350, 50), g(21, 10, 50, 200), g(17, 10, 50, 200),
        g(15, 13, 100, 50), g(16, 14, 50, 50), g(19, 11, 50, 200), g(21, 2, 50, 300), g(22, 7, 50, 50), g(13, 3, 100, 50),
        g(14, 2, 250, 50), g(16, 3, 50, 50)],
    3: [(500, 250, 50, 350), (500, 700, 50, 50), g(11, 5, 350, 50), g(17, 1, 50, 200)],
    4: [RIGHT, DOWN, g(10, 1, 50, 550), g(10, 11, 450, 50), g(5, 3, 50, 600), g(18, 1, 50, 350)],
    5: [LEFT, DOWN, (250, 200, 50, 200), (250, 500, 300, 50), (700, 150, 50, 250), (700, 550, 250, 50)],
    6: [LEFT, UP, (300, 200, 250, 50), (300, 200, 50, 200), (750, 500, 250, 50), (950, 300, 50, 250)],
    7: [LEFT, UP, RIGHT, (400, 200, 50, 250), (750, 200, 50, 250), (400, 200, 400, 50)],
    8: [(50, 0, 1150, 350), (50, 450, 1150, 350)],
    9: [LEFT, RIGHT],
}
# utgang: rom -> {retning: nytt rom}
EXITS = {1: dict(d=2, l=3, r=8, u=9), 2: dict(u=1), 3: dict(u=7, d=4, r=1, l=6), 4: dict(l=5, u=3),
         5: dict(u=6, r=4), 6: dict(r=3, d=5), 7: dict(d=3), 8: dict(l=1, r=0), 9: dict(d=1, u=17)}
GATE4 = (500, 600, 50, 150)
GATE3 = (500, 600, 50, 100)      # snarvei tilbake når du har nøkkelen fra rom 7
KEY4, KEY9 = Box(1050, 100, 24, 24), Box(588, 300, 24, 24)
SWORD = Box(590, 540, 20, 50)
HEAL = Box(500, 300, 200, 200)


@dataclass
class Blue(Box):
    room: int = 0
    kind: str = "patrol"        # patrol, chase, dash
    vx: float = 0
    vy: float = 0
    count: int = 1              # bilder før en patrulje snur
    hp: int = 3
    awake: bool = False
    t: int = 0
    stun: int = 0


def herd():
    b = lambda room, x, y, kind="patrol", vx=0, vy=0, count=1: Blue(x, y, SIZE, SIZE, room, kind, vx, vy, count)
    return [b(3, 560, 620, "patrol", 2, 0, 250), b(3, 900, 150, "patrol", 0, 2, 60),
            b(4, 960, 120, "patrol", 0, 3, 95), b(4, 1010, 400, "patrol", 0, -3, 95),
            b(4, 1060, 120, "patrol", 0, 3, 95), b(4, 1110, 400, "patrol", 0, -3, 95),
            b(5, 150, 150, "chase"), b(5, 400, 650, "chase"), b(5, 900, 250, "chase"),
            b(6, 450, 350, "dash"), b(6, 150, 650, "chase"), b(6, 850, 250, "dash"),
            b(7, 200, 200, "dash"), b(7, 950, 500, "dash")]


TOTAL = len(herd())


@dataclass
class Boss(Box):
    hp: int = 6
    state: str = "walk"         # walk, wind, dash, dizzy, lost, awake
    t: int = 90
    vx: float = 0
    vy: float = 0
    taken: int = 0              # treff i denne svimle runden


@dataclass
class Welt:
    room: int = 8
    me: Box = field(default_factory=lambda: Box(1080, 382, SIZE, SIZE))
    face: tuple = (-1, 0)
    sword: bool = False
    swing: int = 0
    cd: int = 0
    key4: bool = False
    key9: bool = False
    opened: bool = False
    pigs: list = field(default_factory=herd)
    follow: list = field(default_factory=list)      # indekser i den rekkefølgen de våknet
    trail: list = field(default_factory=list)
    boss: Boss = field(default_factory=lambda: Boss(535, 200, 130, 130))
    orbs: list = field(default_factory=list)
    age: int = 0
    moving: bool = False
    fresh: bool = True          # kom nettopp inn: slipp D før du kan gå ut igjen

    @property
    def saved(self):
        return len(self.follow)

    def walls(self):
        out = [Box(*b) for b in BORDER + WALLS[self.room]]
        if self.room == 1 and not self.opened:
            out.append(Box(*UP))
        if self.room == 4 and not self.key4:
            out.append(Box(*GATE4))
        if self.room == 3 and not self.key9:
            out.append(Box(*GATE3))
        if self.room == 9 and self.boss.state != "awake":
            out += [Box(*UP), Box(*DOWN)] if self.boss.state != "lost" else [Box(*UP)]
        return out

    def move(self, b, dx, dy):
        """Flytter b og stopper mot vegger. Sant hvis den traff noe."""
        hit = False
        walls = self.walls()
        b.x += dx
        for w in walls:
            if b.hits(w):
                b.x, hit = (w.x - b.w if dx > 0 else w.x + w.w), True
        b.y += dy
        for w in walls:
            if b.hits(w):
                b.y, hit = (w.y - b.h if dy > 0 else w.y + w.h), True
        return hit

    def blade(self):
        m, (fx, fy) = self.me, self.face
        if fx:
            return Box(m.x if fx > 0 else m.x - 46, m.y - 2, m.w + 46, m.h + 4)
        return Box(m.x - 2, m.y if fy > 0 else m.y - 46, m.w + 4, m.h + 46)

    def step(self, inp, world):
        m, man = self.me, world.man
        emit = lambda name, b: world.emit(name, b.x + b.w / 2, (b.y + b.h / 2) * 750 / WH)
        self.age += 1
        if man.hit:
            man.cooldown -= 1
            man.hit = man.cooldown > 0
        dx, dy = inp.right - inp.left, inp.down - inp.jump
        self.moving = bool(dx or dy)
        self.fresh = self.fresh and inp.right
        if dx or dy:
            self.face = (dx, 0) if dx else (0, dy)
            k = SPEED if not (dx and dy) else SPEED * .75
            self.move(m, dx * k, dy * k)
            self.trail = ([(m.x, m.y)] + self.trail)[:12 * TOTAL + 12]
        self.cd, self.swing = max(0, self.cd - 1), max(0, self.swing - 1)
        if inp.shoot and self.sword and self.cd == 0:
            self.cd, self.swing = 22, 12
            emit("swing", m)
        self._things(inp, world, emit)
        self._herd(world, emit)
        if self.room == 9:
            self._boss(inp, world, emit)
        self._exits(world)

    def _hurt(self, world):
        man = world.man
        if not man.hit:
            man.health -= 1
            man.hit, man.cooldown = True, 60
            world.emit("hurt", self.me.x + 18, self.me.y * 750 / WH)

    def _things(self, inp, world, emit):
        m = self.me
        if self.room == 1 and m.hits(HEAL) and world.man.health < 5:
            world.man.health = 5
            emit("heal", m)
        if self.room == 2 and not self.sword and m.hits(SWORD):
            self.sword = True
            emit("pickup", m)
        if self.room == 4 and not self.key4 and m.hits(KEY4):
            self.key4 = True
            emit("pickup", m)
        if self.room == 7 and not self.key9 and m.hits(KEY9):
            self.key9 = True
            emit("pickup", m)
        if self.room == 1 and self.key9 and not self.opened and m.hits(Box(550, 0, 100, 70)):
            self.opened = True
            emit("solved", m)

    def _herd(self, world, emit):
        m = self.me
        for i, b in enumerate(self.pigs):
            if b.awake or b.room != self.room:
                continue
            b.stun = max(0, b.stun - 1)
            b.t += 1
            if self.swing and not b.stun and self.blade().hits(b):
                b.hp -= 1
                b.stun = 20
                self.move(b, 30 * self.face[0], 30 * self.face[1])
                emit("wake" if b.hp <= 0 else "clang", b)
                if b.hp <= 0:
                    b.awake = True
                    self.follow.append(i)
                    if self.saved == 1:
                        world.say((L, "Jeg ... jeg er en GRIS!", 130))
                    elif self.saved == TOTAL:
                        world.say((L, "Det var alle! Ganz oben!", 160))
                continue
            if b.stun:
                continue
            cx, cy = m.x - b.x, m.y - b.y
            d = math.hypot(cx, cy) or 1
            if b.kind == "patrol":
                if b.t % b.count == 0 or self.move(b, b.vx, b.vy):
                    b.vx, b.vy = -b.vx, -b.vy
            elif b.kind == "chase":
                if d < 420:
                    self.move(b, 2.3 * cx / d, 2.3 * cy / d)
            else:                               # dash: sikter, så løper den rett fram
                p = b.t % 130
                if p == 90:
                    b.vx, b.vy = 8 * cx / d, 8 * cy / d
                elif p > 90 and self.move(b, b.vx, b.vy):
                    b.t += 130 - p
            if b.hits(m):
                self._hurt(world)
                b.stun = 12
                self.move(b, -40 * cx / d, -40 * cy / d)

    def _boss(self, inp, world, emit):
        b, m = self.boss, self.me
        cx, cy = m.x + 18 - b.x - b.w / 2, m.y + 18 - b.y - b.h / 2
        d = math.hypot(cx, cy) or 1
        b.t -= 1
        if b.state == "walk":
            self.move(b, 1.6 * cx / d, 1.6 * cy / d)
            if b.t <= 0:
                b.state, b.t = "wind", 42
                emit("windup", b)
        elif b.state == "wind":
            if b.t == 12:                       # låser retningen litt før han løper
                b.vx, b.vy = 11 * cx / d, 11 * cy / d
            if b.t <= 0:
                b.state = "dash"
        elif b.state == "dash":
            if self.move(b, b.vx, b.vy):
                b.state, b.t, b.taken = "dizzy", 110, 0
                emit("crush", b)
        elif b.state == "dizzy":
            if self.swing == 11 and self.blade().hits(b):
                b.hp -= 1
                b.taken += 1
                emit("clang", b)
                if b.hp <= 0:
                    b.state = "lost"
                    self.orbs.clear()
                    emit("torch", b)
                    return
            if b.t <= 0 or b.taken >= 2:
                b.state, b.t = "walk", 80
                n = 8 if b.hp > 2 else 12
                self.orbs += [[b.x + 65, b.y + 65, 4 * math.cos(math.tau * i / n), 4 * math.sin(math.tau * i / n)] for i in range(n)]
                emit("warp", b)
                self.move(m, 60 * cx / d, 60 * cy / d)
        elif b.state == "lost" and inp.use and d < 170:
            b.state = "awake"
            emit("solved", b)
            dad = world.fate != "mercy"
            world.say((S, "... Gutten min? Jeg husker." if dad else "Bestefar husker ALT igjen!", 170),
                      (S, "Nå går vi opp til ham.", 150))
        for o in self.orbs[:]:
            o[0] += o[2]
            o[1] += o[3]
            if Box(o[0] - 9, o[1] - 9, 18, 18).hits(m):
                self._hurt(world)
                self.orbs.remove(o)
            elif not (50 < o[0] < 1150 and 50 < o[1] < 750):
                self.orbs.remove(o)
        if b.state in ("walk", "wind", "dash") and b.hits(m):
            self._hurt(world)

    def _exits(self, world):
        m = self.me
        way = "u" if m.y < 8 else "d" if m.y > WH - m.h - 8 else "l" if m.x < 8 else "r" if m.x > WW - m.w - 8 else ""
        if not way:
            return
        to = EXITS[self.room].get(way)
        if to is None:
            return
        if to == 0 and self.fresh:
            m.x = WW - m.w - 12
            return
        if to in (0, 17):               # ut på overflaten, eller opp til Gud
            m.x = 1080
            world.leave_welt(to)
            return
        self.room = to
        if way == "u":
            m.y = WH - m.h - 12
        elif way == "d":
            m.y = 12
        elif way == "l":
            m.x = WW - m.w - 12
        else:
            m.x = 12
        self.trail = [(m.x, m.y)]
        self.orbs.clear()
        world.talk = []
        for b in self.pigs:
            b.t = 0
        if to == 9 and self.boss.state not in ("lost", "awake"):
            self.boss = Boss(535, 200, 130, 130)
            m.y = 700                   # døra smeller igjen bak deg
            world.say((P, "Pappa? Du er helt blå." if world.fate != "mercy" else "Hvem er DEN svære?", 130))
