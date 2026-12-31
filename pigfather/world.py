"""Spillogikken, helt uten pygame.

Rom 1-11 er en tro kopi av fysikken i originalen (varriant2.py, 2019), også
særhetene: holder du W inne, hopper du på nytt i lufta. tests/ sjekker dette mot
opptak av originalen. Rom 12-14 er nye.

World.step(inp) kjører ett bilde (1/60 s). Det som skjer, legges i World.events,
slik at lyd og effekter kan reagere uten å påvirke fysikken.
"""
from dataclasses import dataclass, field

W, H = 1200, 750
GRAV = 10 * 0.75
VEL = 6 * 0.75
CHARGE_FRAMES = 14
CHARGE_COOLDOWN = 40


@dataclass
class Input:
    left: bool = False
    right: bool = False
    jump: bool = False
    shoot: bool = False
    use: bool = False
    charge: bool = False


@dataclass
class Box:
    x: float
    y: float
    w: float
    h: float

    def hits(self, o):
        return (self.x + self.w > o.x and self.x < o.x + o.w
                and self.y + self.h > o.y and self.y < o.y + o.h)


@dataclass
class Man(Box):
    is_jump: bool = False
    jump: bool = False          # har lært å hoppe
    jump_count: float = 10
    facing: int = 1
    devil: bool = False
    crown: bool = False
    health: int = 5
    cooldown: int = 0
    hit: bool = False
    bounce: bool = False
    bouncetime: int = 0
    grounded: bool = False
    can_charge: bool = False
    charge: int = 0
    charge_cd: int = 0


@dataclass
class Bullet(Box):
    vel: float = 0


@dataclass
class Wall(Box):
    health: int = 1


@dataclass
class Mover(Box):
    vel: float = 0
    horizontal: bool = False
    walk: int = 0
    count: int = 0

    def move(self):
        if self.walk > 0:
            d = self.vel
        elif self.walk > -self.count:
            d = -self.vel
        else:
            self.walk = self.count
            return
        if self.horizontal:
            self.x += d
        else:
            self.y += d
        self.walk -= 1


@dataclass
class Satan(Box):
    walk: int = 450
    count: int = 300
    vel: float = 2
    feet: int = 0
    health1: int = 8
    health2: int = 8
    health3: int = 8


BUTCHER_FLOOR = 650


@dataclass
class Butcher(Box):
    health: int = 5
    state: str = "stalk"        # stalk, windup, lunge, stuck, dead
    t: int = 80
    facing: int = -1

    def pose(self, h):
        self.h = h
        self.y = BUTCHER_FLOOR - h


@dataclass
class Cleaver(Box):
    vx: float = 0
    vy: float = 0


@dataclass
class Crusher(Box):
    phase: int = 0

    def update(self, t):
        """Venter oppe, smeller ned, trekkes sakte opp. h er hvor langt den når."""
        p = (t + self.phase) % 150
        if p < 70:
            self.h = 330
        elif p < 80:
            self.h = 330 + 32 * (p - 70)
        elif p < 95:
            self.h = 650
        else:
            self.h = 650 - 320 * (p - 95) / 55


L5, L7 = H * 0.550, H * 0.95 - 230          # hylla i rom 5 og rom 7
LEDGES3 = [Box(W * 0.625, H * 0.765, W * 0.4375, H * 0.1),
           Box(W * 0.84375, H * 0.765 - H * 0.1, W * 0.4375, H * 0.104),
           Box(W * 0.3125, H * 0.765 - H * 0.1 * 2, W * 0.4375, H * 0.104),
           Box(W * -0.125, H * 0.765 - H * 0.1 * 2, W * 0.4375, H * 0.104)]
SHELVES5 = [Box(0, L5, W * 0.1875, H * 0.02), Box(W * 0.8125, L5, W * 0.187500, H * 0.02)]
STAIRS5 = [Box(W * 0.1875, H * 0.425, W * 0.09375, H * 0.04),
           Box(W * 0.3125, H * 0.3, W * 0.09375, H * 0.04),
           Box(W * 0.5, H * 0.175, W * 0.09375, H * 0.04),
           Box(W * 0.78125, H * 0.3, W * 0.125, H * 0.04),
           Box(W * 0.90625, H * 0.175, W * 0.125, H * 0.04)]
FLOOR7 = Box(0, H * 0.95, W, 100)
SHELF7 = Box(0, L7, W * 0.5, 30)
WARP7_TOP = Box(0, H * 0.95 - 200, 20, 200)
WARP7_GREEN = Box(0, L7 - 100, 20, 100)
WARP7_YELLOW = Box(0, L7 - 200, 20, 100)
BLOCK7 = Box(570, 0, 30, 200)
FLOOR13 = [Box(0, 650, 260, 100), Box(420, 650, 300, 100), Box(900, 650, 300, 100)]
CEILING = Box(-100, -100, W + 200, 100)


@dataclass
class World:
    room: int = 1
    man: Man = field(default_factory=lambda: Man(W * 0.375, H * 0.815, W * 0.05 / 1.6, H * 0.05))
    bullets: list = field(default_factory=list)
    events: list = field(default_factory=list)
    code: int = 0               # antall fakler tent i rom 5 (5 = løst)
    god: int = 1
    god_wait: int = 100
    dialog_sleep: int = 0
    delay: int = 0
    ticks: int = 0              # løpstid i bilder, stopper når Satan dør
    age: int = 0
    deaths: int = 0
    secret: bool = False
    door2: int = 0
    satan: Satan = field(default_factory=lambda: Satan(350, 460, 200, 300))
    wall3: Wall = field(default_factory=lambda: Wall(W * 0.25, H * 0.165, W * 0.046875, H * 0.4, 5))
    rope7: Wall = field(default_factory=lambda: Wall(W * 0.75, 0, 10, 200, 3))
    step7: Box = field(default_factory=lambda: Box(W * 0.75 - 40, 200, 100, 100))
    rope7b: Wall = field(default_factory=lambda: Wall(100, 0, 10, 270, 3))
    gift7: Box = field(default_factory=lambda: Box(385, 100, 40, 40))
    movers: list = field(default_factory=lambda: [
        Mover(50, 350, 150, 50, 1, False, 300, 450), Mover(1000, 500, 150, 50, 1, False, -150, 450),
        Mover(300, 350, 150, 50, 1, True, 450, 450), Mover(700, 200, 150, 50, 3, True, 0, 150)])
    # nytt område
    cracked: dict = field(default_factory=lambda: {
        12: [Wall(900, -100, 45, 750)],
        13: [Wall(540, -100, 45, 750), Wall(1110, -100, 45, 750)]})
    crushers: list = field(default_factory=lambda: [Crusher(630, 0, 60, 330), Crusher(980, 0, 60, 330, 75)])
    safe: tuple = (50, 600)
    butcher: Butcher = field(default_factory=lambda: Butcher(900, 490, 120, 160))
    cleavers: list = field(default_factory=list)
    finished: bool = False

    @property
    def seconds(self):
        return self.ticks // 60

    def emit(self, name, x=None, y=None):
        m = self.man
        self.events.append((name, m.x + m.w / 2 if x is None else x, m.y + m.h / 2 if y is None else y))

    # ---------------------------------------------------------------- ett bilde
    def step(self, inp):
        m = self.man
        self.events = []
        self.age += 1
        start_room = self.room
        was_grounded, health, m.grounded = m.grounded, m.health, False
        if self.satan.health3 > 0:
            self.ticks += 1
        self.delay = max(0, self.delay - 1)
        self.door2 = max(0, self.door2 - 1)
        if m.hit:
            if m.cooldown == 0:
                m.cooldown = 60
            else:
                m.cooldown -= 1
                if m.cooldown == 0:
                    m.hit = False
        if m.y > 750:
            m.health -= 1
            m.y = 400
            m.hit = True
            m.cooldown = 60

        self._move_bullets()
        if inp.shoot and self.delay < 1 and m.crown:
            self.delay = 60
            self.bullets.append(Bullet(m.x + m.w * 0.5, m.y - H * 0.05, 20, 16, 10 * 0.75 * m.facing))
            self.emit("shoot", m.x + m.w / 2, m.y - 25)
        if m.charge > 0 or (inp.charge and m.can_charge and m.charge_cd == 0):
            self._charge()
        else:
            m.charge_cd = max(0, m.charge_cd - 1)
            self._walk(inp)
            self._jump(inp)
        self._use(inp)
        self._teleport()
        self._collide()
        self._satan()
        if self.room >= 12:
            self._new_rooms()
        self._scenery()

        if m.grounded and not was_grounded:
            self.emit("land", m.x + m.w / 2, m.y + m.h)
        if m.health < health:
            self.emit("hurt")
        if self.room != start_room:
            self.emit("room")
        if m.health < 1:
            self.emit("dead")

    def _walk(self, inp):
        m = self.man
        if inp.left and m.x > VEL:
            m.x -= VEL
            m.facing = -1
        if inp.right and m.x < W - m.w - VEL:
            m.x += VEL
            m.facing = 1

    def _jump(self, inp):
        m = self.man
        if not m.is_jump:
            if self.room == 2 and m.x > W * 0.78125 and m.y < H * 0.6:
                m.y -= 8
            elif m.jump and inp.jump:
                m.is_jump = True
                self.emit("jump", m.x + m.w / 2, m.y + m.h)
            else:
                m.y += GRAV
        if m.is_jump:
            if m.jump_count >= -10:
                m.y -= m.jump_count * abs(m.jump_count) * 0.2 * 0.75
                m.jump_count -= 0.5
            else:
                m.is_jump = False
                m.jump_count = 10

    def _use(self, inp):
        m = self.man
        if self.room == 4 and inp.use and W * 0.4875 - m.w < m.x < W * 0.55:
            self.room = 5
        if self.room == 6:
            if self.dialog_sleep > 0:
                self.dialog_sleep -= 1
            elif inp.use:
                self.dialog_sleep = 20
                self.god += 1
                if self.god <= 4:
                    self.emit("talk")

    # ------------------------------------------------------------ romoverganger
    def _teleport(self):
        m, r = self.man, self.room
        if r == 1:
            if m.x < W * 0.00625:
                self.room, m.x = 2, W - m.w - W * 0.03125
            elif m.x > W - m.w - 10:
                self.room, m.x, m.y = 3, W * 0.031250, H * 0.815
        elif r == 2:
            if m.x < W * 0.075 and not m.jump:
                m.jump = True
                self.emit("pickup")
            if m.x > W - m.w - W * 0.006250 and m.y > H * 0.6:
                self.room, m.x = 1, W * 0.03125
            elif m.x < W * 0.05 and m.y < H * 0.6:
                self.room = 3
                m.x += W * 0.09375
            elif m.y < 0:
                self.room, m.y = 7, H * 0.9
        elif r == 3:
            if m.x < W * 0.00625 and m.y > H * 0.6:
                self.room, m.x, m.y = 1, W - m.w - W * 0.03125, H * 0.815
            elif m.x > W - m.w - W * 0.00625:
                self.room, m.x = 4, W * 0.0625
            elif m.x < W * 0.05 and m.y < H * 0.6:
                self.room = 2
                m.x += W * 0.09375
        elif r == 4:
            if m.x < 20:
                self.room, m.x = 3, W * 0.9375
            if m.y > H - m.h - 10:
                self.room, m.y = 9, 0
            if m.x > 1190 - m.w and m.y < 150:
                m.x = 1110             # originalen startet del 2 her
                self.door2 = 180
                self.emit("door2")
        elif r == 5:
            if m.x > W * 0.9875 - m.w and m.y < H * 0.15:
                self.room, m.x, m.y = 6, W * 0.5, H * 0.7
        elif r == 6:
            if self.god > 3 and self.god_wait > 0:
                self.god_wait -= 1
            if self.god_wait == 0:
                if not m.crown:
                    self.emit("pickup")
                m.crown = True
                self.room, m.y = 4, H * 0.615
        elif r == 7:
            if m.x > 1140:
                self.room, m.x = 8, 50
            if m.x < 20 and m.y < 450:
                self.room, m.x = 11, 1100
        elif r == 8:
            if m.x < 20:
                self.room, m.x = 7, 1110
            elif m.y > 735:
                self.room, m.y = 1, 0
        elif r == 9:
            if m.x > 1180 - m.w:
                self.room, m.x = 10, 50
        elif r == 10:
            if self.satan.health3 > 0:
                if m.x < 20:
                    self.room, m.x = 9, 1100
            elif m.x > 1150:           # nytt: veggen åpner seg når Satan er død
                self.room, m.x, m.y = 12, 40, 600
        elif r == 11:
            if m.x > 1150:
                self.room, m.x = 7, 50
        elif r in (12, 13) and m.x > 1150:
            self.room, m.x, m.y = r + 1, 40, 600
            m.charge = 0
            self.safe = (40, 600)

    # --------------------------------------------------------------- kollisjon
    def _solid(self, b):
        m = self.man
        x, y, w, h = b.x, b.y, b.w, b.h
        if m.y + m.h > y and m.y < y + h and x < m.x + m.w < x + 2 * VEL:
            m.x = x - m.w
        elif m.y + m.h > y and m.y < y + h and x + w - VEL * 2 < m.x < x + w:
            m.x = x + w
        if y < m.y + m.h < y + GRAV * 3 and m.x + m.w > x and m.x < x + w:
            m.y = y - m.h
            m.is_jump, m.jump_count, m.grounded = False, 10, True
        elif y + h - VEL * 4 < m.y < y + h and m.x + m.w > x and m.x < x + w:
            m.y = y + h
            m.is_jump, m.jump_count = False, 10

    def solids(self):
        """Alt som er fast i rommet, i samme rekkefølge som i originalen."""
        r, devil = self.room, self.man.devil
        if r == 1:
            return [Box(0, H * 0.865, 850, 150), Box(W * 0.81875, H * 0.865, 300, 150)]
        if r == 2:
            return [Box(0, 400, 30, 250), Box(0, H * 0.865, W, 150), Box(0, H * 0.565, W, H * 0.05)]
        if r == 3:
            return [Box(0, H * 0.865, W, 150), *LEDGES3] + ([self.wall3] if self.wall3.health > 0 else [])
        if r == 4:
            return [Box(0, H * 0.665, W * 0.9375, H * 0.1), Box(0, H * 0.95, W * 0.3, 100),
                    Box(W * 0.4, H * 0.95, W * 0.6, 100), Box(1100, 150, 150, 30)] + (
                        [] if devil else [Box(990, 300, 400, 400)])
        if r == 5:
            return [Box(0, H * 0.665, W, H * 0.3), *SHELVES5] + (STAIRS5 if self.code == 5 else [])
        if r == 6:
            return [Box(0, H * 0.8, W, H * 0.3)]
        if r == 7:
            return [FLOOR7, self.step7, SHELF7]
        if r == 8:
            return [Box(0, H * 0.95, 600, 100), Box(700, H * 0.95, 600, 100), Box(1170, 0, 30, H)] + (
                [] if devil else [Box(500, 400, 400, 400)])
        if r == 9:
            return [Box(0, 700, 1200, 100), Box(0, 0, 50, 750)]
        if r == 10:
            alive = self.satan.health3 > 0
            return [Box(0, 0, 30, 500)] + ([Box(1170, 0, 30, 700)] if alive else []) + [
                Box(0, 700, 1200, 100), *self.movers] + ([self.satan] if alive else [])
        if r == 12:
            return [CEILING, Box(0, 650, W, 100), Box(-30, 0, 40, 650), *self.cracked[12]]
        if r == 13:
            return [CEILING, Box(-30, 0, 40, 650), *FLOOR13, *self.cracked[13]]
        if r == 14:
            return [CEILING, Box(0, 650, W, 100), Box(-30, 0, 60, 650), Box(1170, 0, 60, 650)]
        return []

    def _collide(self):
        for b in self.solids():
            self._solid(b)
        if self.room == 5 and self.code < 5:
            self._code()
        elif self.room == 10:
            self._stomp()
        elif self.room == 11:
            self.man.y -= GRAV

    def _code(self):
        """Rom 5: riktig rekkefølge er høyre-oppe, venstre-oppe, venstre-nede x2, høyre-nede."""
        m, before = self.man, self.code
        top, low = L5 - m.h, H * 0.615
        if m.x < W * 0.0125 and m.y in (top, low):
            up, m.x = m.y == top, W * 0.98125 - m.w
            if up:
                self.code = 2 if self.code == 1 else 0
            else:
                self.code = self.code + 1 if self.code in (2, 3) else 0
            m.y = low if up else top
        elif m.x > W * 0.9875 - m.w and m.y in (top, low):
            up, m.x = m.y == top, W * 0.01875
            if up:
                self.code = 1
            else:
                self.code = 5 if self.code == 4 else 0
            m.y = low if up else top
        else:
            return
        self.emit("solved" if self.code == 5 else "torch" if self.code > before else "wrong")

    # ------------------------------------------------------------------- Satan
    def _stomp(self):
        m, e = self.man, self.satan
        on_head = Box(e.x, e.y - 10, e.w, 60).hits(m)
        if (e.health1 > 0 or e.health2 > 0) and on_head:
            m.health -= 1
            m.bounce, m.bouncetime, m.hit = True, 20, True
        if not m.bounce and on_head:
            e.health3 -= 1
            m.bounce, m.bouncetime = True, 40
            if e.health3 >= 0:
                self.emit("satan_dead" if e.health3 == 0 else "stomp", e.x + 100, e.y)
        if m.bounce:
            if m.bouncetime > 0:
                m.y -= m.bouncetime
                m.bouncetime -= 1
            else:
                m.bounce = False

    def _satan(self):
        m, e = self.man, self.satan
        if self.room == 9:
            if m.health < 5:
                self.emit("heal")
            m.health = 5
            e.health1 = e.health2 = e.health3 = 8
        elif self.room == 10:
            if e.health1 > 0 or e.health2 > 0 or e.health3 > 0:
                if e.count > 0:
                    e.count -= 1
                    e.x += e.vel
                elif e.count > -e.walk:
                    e.count -= 1
                    e.x -= e.vel
                else:
                    e.count = e.walk
            if e.health3 > 0 and not m.hit and (e.x - 3 < m.x + m.w and m.x < e.x + e.w + 3
                                                and m.y + m.h > e.y and m.y < e.y + e.h):
                m.health -= 1
                m.hit = True

    # -------------------------------------------------------------------- skudd
    def _move_bullets(self):
        for b in self.bullets[:]:
            if 0 < b.x < W:
                b.x += b.vel
                if not self._bullet_hits(b):
                    continue
            self.bullets.remove(b)

    def _bullet_hits(self, b):
        """Sant hvis skuddet skal bort."""
        def damage(wall, name="wall_hit"):
            if wall.health > 0 and b.hits(wall):
                wall.health -= 1
                self.emit(name if wall.health else "wall_break", b.x, b.y)
                return True

        if self.room == 3:
            return damage(self.wall3)
        if self.room == 7:
            if b.hits(WARP7_TOP):
                b.x, b.y = W * 0.98, 50
                self.emit("warp", b.x, b.y)
            if damage(self.rope7):
                return True
            for warp in (WARP7_GREEN, WARP7_YELLOW):
                if b.hits(warp):
                    b.x = W * 0.98
                    b.y -= 100
                    self.emit("warp", b.x, b.y)
            return b.hits(BLOCK7) or damage(self.rope7b)
        if self.room == 10:
            e = self.satan
            if b.y + b.h > e.y:
                if e.x < b.x + b.w < e.x + 50:
                    e.health1 -= 1
                elif e.x + 100 < b.x < e.x + e.w:
                    e.health2 -= 1
                else:
                    return False
                self.emit("satan_hit", b.x, b.y)
                return True
        if self.room >= 12:
            if any(b.hits(w) for w in self.cracked.get(self.room, [])):
                self.emit("clang", b.x, b.y)
                return True
            if self.room == 14 and self.butcher.state != "dead" and b.hits(self.butcher):
                self.emit("clang", b.x, b.y)
                return True
        return False

    def _scenery(self):
        """Ting som originalen flyttet på mens den tegnet."""
        if self.room == 7:
            if self.rope7.health <= 0:
                if self.step7.y < 600:
                    self.step7.y += 10
                else:
                    self.step7.y = FLOOR7.y - 100
            if self.rope7b.health <= 0:
                if self.gift7.y < L7 - 40:
                    self.gift7.y += 10
                elif not self.man.devil:
                    self.man.devil = True
                    self.emit("devil")
        elif self.room == 10:
            for p in self.movers:
                p.move()
        elif self.room == 11:
            self.secret = True

    # --------------------------------------------------------- nytt: rom 12-14
    def _charge(self):
        m = self.man
        if m.charge == 0:
            m.charge = CHARGE_FRAMES
            m.is_jump, m.jump_count = False, 10
            self.emit("charge")
        for _ in range(3):              # små steg, så vi ikke går gjennom vegger
            m.x = max(0, min(W - m.w, m.x + 4.5 * m.facing))
            for wall in self.cracked.get(self.room, [])[:]:
                if m.hits(wall):
                    self.cracked[self.room].remove(wall)
                    self.emit("smash", wall.x + wall.w / 2, m.y)
            if self.room >= 12:
                for b in self.solids():
                    self._solid(b)
        m.charge -= 1
        if m.charge == 0:
            m.charge_cd = CHARGE_COOLDOWN

    def _hurt(self):
        m = self.man
        if not m.hit:
            m.health -= 1
            m.hit = True
            return True

    def _new_rooms(self):
        m = self.man
        if self.room == 12:
            m.health = 5
            if not m.can_charge and Box(560, 560, 60, 90).hits(m):
                m.can_charge = True
                self.emit("pickup")
        elif self.room == 13:
            if m.grounded:
                self.safe = (m.x, m.y)
            elif m.y + m.h > 700:       # lava
                m.health -= 1
                m.hit, m.cooldown, m.charge = True, 60, 0
                m.x, m.y = self.safe
                m.is_jump, m.jump_count = False, 10
            for c in self.crushers:
                before = c.h
                c.update(self.age)
                if c.h == 650 and before < 650:
                    self.emit("crush", c.x + 30, 650)
                if c.hits(m):
                    self._hurt()
        elif self.room == 14:
            self._butcher()

    def _butcher(self):
        m, e = self.man, self.butcher
        if e.state == "dead":
            return
        e.t -= 1
        speed = 6 - e.health            # 1..5, raskere jo mer skadd
        if e.state == "stalk":
            d = 1 if m.x + m.w / 2 > e.x + e.w / 2 else -1
            e.facing = d
            e.x += d * (1.5 + 0.25 * speed)
            if e.t == 40 and e.health <= 3:
                self.cleavers.append(Cleaver(e.x + e.w / 2, e.y + 30, 34, 26, d * 8, -7))
                self.emit("throw", e.x + 60, e.y)
            if e.t <= 0:
                e.state, e.t = "windup", 48 - 3 * speed
                self.emit("windup", e.x + 60, e.y)
        elif e.state == "windup":
            if e.t <= 0:
                e.pose(85)
                e.state = "lunge"
        elif e.state == "lunge":
            e.x += e.facing * (9.5 + 0.6 * speed)
            if e.x <= 30 or e.x + e.w >= 1170:
                e.x = max(30, min(1170 - e.w, e.x))
                e.state, e.t = "stuck", 105 - 5 * speed
                self.emit("crush", e.x + (0 if e.facing < 0 else e.w), 600)
        elif e.state == "stuck" and e.t <= 0:
            e.pose(160)
            e.state, e.t = "stalk", 80

        if e.hits(m):
            if e.state == "stuck":
                if m.charge:
                    e.health -= 1
                    m.charge, m.charge_cd = 0, CHARGE_COOLDOWN
                    m.hit, m.cooldown = True, 45     # pusterom, uten skade
                    e.pose(160)
                    e.state, e.t = "stalk", 80
                    e.x = max(30, min(1170 - e.w, e.x))
                    m.x = max(40, min(1120, m.x - 90 * m.facing))
                    self.emit("butcher_hit", e.x + 60, e.y + 50)
                    if e.health <= 0:
                        e.state, self.finished = "dead", True
                        self.cleavers.clear()
                        self.emit("butcher_dead", e.x + 60, e.y + 80)
            else:
                self._hurt()
        for c in self.cleavers[:]:
            c.x += c.vx
            c.y += c.vy
            c.vy += 0.3
            if c.hits(m):
                self._hurt()
            if c.y > 640 or not -50 < c.x < W + 50:
                self.cleavers.remove(c)
