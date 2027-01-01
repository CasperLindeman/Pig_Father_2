"""Spillogikken, helt uten pygame.

Rom 1-10 er en tro kopi av fysikken i originalen (varriant2.py, 2019), også
særhetene: holder du W inne, hopper du på nytt i lufta. tests/ sjekker dette mot
opptak av originalen. Rom 11 er bygget om, rom 12-16 er
slakteriet, rom 17 er kampen mot Gud, og rom 20 + n er rom n i Die Welt (welt.py).

Historien styres av to ting: har du drakta på (man.devil), og har du funnet
familiebildet (photo). Se _family() for møtet med Satan og ENDINGS for sluttene.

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
    down: bool = False          # bare i Die Welt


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
    devil: bool = False         # har djeveldrakta på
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
    clipped: bool = False       # traff piggene i taket: ingen flyving før du lander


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
    bare: bool = False          # kronen er slått av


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
class God:
    health: int = 5
    state: str = "sit"          # sit, bolts, aim, fall, foot, rise, end
    t: int = 0
    n: int = 0                  # lyn igjen i denne runden
    x: float = 600              # midten av foten
    y: float = -600             # undersiden av foten
    bolts: list = field(default_factory=list)   # [x, alder]
    dad: float = 240

    def foot(self):
        return Box(self.x - 75, self.y - 110, 150, 110)


@dataclass
class Cleaver(Box):
    vx: float = 0
    vy: float = 0


@dataclass
class Crate(Box):
    end: float = 0              # hvor båndet slutter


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
CEILING = Box(-100, -100, W + 200, 100)
FLOOR = Box(-50, 650, W + 100, 100)
# slakteriet: kjølerommet (12) har tre dører, og alle tre må gjøres før porten til slakteren åpner seg
DOORS = {13: 300, 15: 560, 16: 820}
GATE12 = Box(1060, -100, 45, 750)
EXIT = Box(1150, -100, 80, 750)
LEVER = Box(1080, 590, 75, 60)
FLOOR13 = [Box(-50, 650, 290, 100), Box(370, 650, 190, 100), Box(690, 650, 190, 100), Box(1010, 650, 240, 100)]
SPIKES13 = Box(-100, -100, W + 200, 620)
BELTS15 = [(170, 370), (640, 380)]
BELT_SPEED = 5.6
LEDGES16 = [Box(120, 560, 260, 20), Box(430, 470, 160, 20), Box(650, 380, 250, 20), Box(960, 290, 200, 20),
            Box(640, 200, 260, 20)]

# det hemmelige rommet: gjemmestedet til faren din
BED11 = Box(690, 600, 130, 50)
HATCH11 = Box(500, 646, 90, 12)          # luka under teppet: veien pappa brukte selv
SHELF11 = Box(850, 400, 150, 16)
NOTES11 = [(1010, 1110, "Du, 1 år. Du, 2 år. Så ingenting."),
           (690, 820, "Senga di. Fortsatt redd opp."),
           (470, 640, "Alt kjøttet går OPP."),
           (330, 440, "Ettersøkt av Gud.")]
FLOOR17 = H * 0.8
LIFT17 = 15                     # varelevering fra slakteriet

ENDINGS = ("forgotten", "satan", "duo", "father")
P, S, G, B, L = "pig", "satan", "god", "butcher", "piglet"
# når du møter Satan, når kronen hans ryker, og når han dør
MEET = {
    "hitman": [(S, "Vent ... er det DEG?", 130)],
    "standard": [(S, "Ingen kommer forbi meg!", 120)],
    "patricide": [(P, "Pappa! Det er meg!", 100), (S, "Løgn, djevel!", 110)],
}
BROKEN = {
    "hitman": [(S, "Du har øynene til moren din.", 170)],
    "standard": [(S, "Faller jeg, kommer HAN inn ...", 170)],
    "patricide": [(S, "Bare ikke rør gutten min.", 170)],
}
LAST = {
    "hitman": [(S, "Jeg beholdt ... bildet ...", 200)],
    "standard": [(S, "Hvem passer ... veggen ...", 200)],
    "patricide": [(P, "Hva har jeg gjort?", 170)],
}
REUNION = [(P, "PAPPA!", 70), (S, "Gud spiser oss. Jeg holder slakteren ute.", 170),
           (S, "Oi. Jeg slapp veggen.", 100)]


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
    # historien
    costume: bool = False       # har tatt på drakta. Glidelåsen er ødelagt, så den sitter fast
    rules_2019: bool = False    # drakta kommer på av seg selv, som i originalen (for testene)
    hinted: bool = False
    photo: bool = False
    sheep: bool = False         # fant sauedrakta. Bare pynt: faren din kjenner deg igjen uansett
    met: bool = False
    broken: bool = False
    torn: bool = False
    peace: bool = False
    fate: str = ""              # hvordan møtet med faren din gikk
    ending: str = ""
    night: bool = False         # tilbake på overflaten etter slakteren
    talk: list = field(default_factory=list)    # [hvem, tekst, bilder igjen]
    total: int = 0              # hele turen i bilder, stopper ikke når Satan dør
    welt: object = None
    saved: int = 0              # griser med opp fra Die Welt
    all_saved: bool = False
    # slakteren henter faren din
    dead_t: int = 0
    grab: int = 0
    thief: Box = None
    dragging: bool = False
    hole: bool = False
    abducted: bool = False
    helmet: Box = None          # farens krone, liggende på gulvet
    # slakteriet
    done: set = field(default_factory=set)
    cracked: dict = field(default_factory=lambda: {
        12: [Wall(180, -100, 45, 750)],
        16: [Wall(320, 500, 60, 60), Wall(780, 320, 60, 60), Wall(660, 140, 60, 60)]})
    crushers: list = field(default_factory=lambda: [Crusher(475, 0, 55, 330), Crusher(795, 0, 55, 330, 75)])
    crates: list = field(default_factory=list)
    saws: list = field(default_factory=lambda: [
        Mover(610, 220, 44, 44, 3, False, 130, 130), Mover(915, 180, 44, 44, 3, False, 120, 120),
        Mover(250, 604, 44, 44, 4, True, 150, 150)])
    safe: tuple = (50, 600)
    butcher: Butcher = field(default_factory=lambda: Butcher(900, 490, 120, 160))
    cleavers: list = field(default_factory=list)
    finished: bool = False
    boss: God = field(default_factory=God)

    @property
    def seconds(self):
        return self.ticks // 60

    def emit(self, name, x=None, y=None):
        m = self.man
        self.events.append((name, m.x + m.w / 2 if x is None else x, m.y + m.h / 2 if y is None else y))

    def say(self, *lines):
        self.talk = [list(line) for line in lines]
        self.emit("talk")

    def _talking(self):
        if self.talk:
            self.talk[0][2] -= 1
            if self.talk[0][2] <= 0:
                self.talk.pop(0)
                if self.talk:
                    self.emit("talk")

    # ---------------------------------------------------------------- ett bilde
    def step(self, inp):
        m = self.man
        self.events = []
        self.age += 1
        self.total += 1
        self._talking()
        if self.room >= 20:
            self._in_welt(inp)
            return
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
        if self.room == 10:
            self._family()
        elif self.room >= 12:
            self._slaughterhouse()
        self._scenery()

        if m.grounded and not was_grounded:
            self.emit("land", m.x + m.w / 2, m.y + m.h)
        if m.health < health:
            self.emit("hurt")
        if self.room != start_room:
            self.emit("room")
            self._enter()
        if m.health < 1:
            self.emit("dead")

    # --------------------------------------------------------------- Die Welt
    def _in_welt(self, inp):
        before = self.room
        self.welt.step(inp, self)
        if self.room >= 20:
            self.room = 20 + self.welt.room
        if self.room != before:
            self.emit("room")
        if self.man.health < 1:
            self.emit("dead")

    def enter_welt(self):
        from pigfather.welt import Welt
        if not self.welt:
            self.welt = Welt()
            self.say((P, "Hallo? Er dere ... griser?", 130))
        self.welt.me.x, self.welt.me.y = 1080, 382
        self.welt.trail, self.welt.fresh = [], True
        self.room = 20 + self.welt.room

    def leave_welt(self, to):
        from pigfather.welt import TOTAL
        m = self.man
        self.saved, self.all_saved = self.welt.saved, self.welt.saved == TOTAL
        if to == 17:
            self.room, m.x, m.y, m.health, m.hit = 17, 160, 540, 5, False
            self._enter()
        else:
            self.room, m.x, m.y = 4, 1050, 100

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
            elif m.jump and inp.jump and not m.clipped:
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
                if self.god < 4:
                    self.emit("talk")
                elif self.god == 4:
                    self.say((G, "Satan er der nede. Ta ham, bror!", 100))
                elif self.god_wait == 0:        # på besøk igjen: du går selv når du vil
                    self.room, m.x, m.y = 4, 600, H * 0.615
        if self.room == 11 and inp.use and self.at_hatch:
            self.room, m.x, m.y, m.is_jump, m.jump_count = 9, 400, 0, False, 10
        if self.room == 7 and inp.use and self.gift_ready and abs(m.x - self.gift7.x) < 50 and m.y < L7:
            self.costume = m.devil = True
            self.emit("devil")
        if self.room == 12 and inp.use and m.y > 590:
            for room, x in DOORS.items():
                if x - 10 < m.x < x + 90 - m.w + 10:
                    self.room, m.x, m.y = room, 40, 600
                    self.safe = (40, 600)
                    self.crates.clear()
                    break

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
                if self.night and not self.photo:
                    self.say((P, "Jeg vet ikke hvem jeg leter etter ennå.", 180),
                             (P, "Han sa noe om et bilde ...", 160))
                else:
                    self.door2 = 180
                    self.emit("door2")
                    if self.night:
                        self.enter_welt()
                    else:
                        self._end("forgotten")
        elif r == 5:
            if m.x > W * 0.9875 - m.w and m.y < H * 0.15:
                self.room, m.x, m.y = 6, W * 0.5, H * 0.7
                if self.night and self.fate == "mercy":
                    self.room, m.x, m.y, m.health = 17, 160, 540, 5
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
            if self.satan.health3 > 0 and not self.peace:
                if m.x < 20:
                    self.room, m.x = 9, 1100
            elif m.x > 1150 and self.abducted:
                self.room, m.x, m.y = 12, 40, 600
        elif r == 11:
            if m.x > 1150:              # ut på hylla igjen
                self.room, m.x, m.y = 7, 50, L7 - m.h - 5
        elif r == 12:
            if m.x < 12:
                self.room, m.x, m.y = 10, 1100, 600
            elif m.x > 1150:
                self.room, m.x, m.y = 14, 50, 600
        elif r in DOORS and (m.x < 12 or m.x > 1150):
            self.room, m.x, m.y = 12, DOORS[r] + 26, 600
        elif r == 14 and self.finished and m.x > 1090:
            self.room, m.x, m.y = 1, 600, H * 0.815
            self.night, m.charge = True, 0
            if self.fate != "mercy":
                self._end("satan")

    def _end(self, name):
        self.ending = name
        self.emit("ending")

    def _enter(self):
        """Replikker når du kommer inn i et rom."""
        self.talk = []
        self.man.clipped = False
        r = self.room
        if r == 10 and not self.met:
            self.met = True
            if self.kind != "mercy":
                self.say(*MEET[self.kind])
        elif r == 6 and self.god_wait == 0:
            self.say((G, "Så du fant bildet. Synd, bror." if self.night and self.photo else
                      "Er han død? Nydelig, bror." if self.night else
                      "Hva er det du har PÅ deg, bror?" if self.man.devil else "Tilbake allerede, bror?", 150))
        elif r == 14 and not self.finished:
            self.say((S if self.fate == "mercy" else L, "Få ham til å løpe i VEGGEN!", 200))
        elif r == 17:
            self.say((G, "Hvem slapp DERE opp hit?", 170))
        elif r == 1 and self.night and self.fate == "mercy":
            self.say((S, "Gud bor over kirka. De andre er bak døra helt øverst.", 330))

    @property
    def at_hatch(self):
        m, h = self.man, HATCH11
        return self.photo and not self.night and m.y > 590 and h.x < m.x + m.w / 2 < h.x + h.w

    @property
    def gift_ready(self):
        """Drakta ligger på hylla i rom 7 og venter."""
        return self.rope7b.health <= 0 and not self.costume and self.gift7.y >= L7 - 40

    @property
    def kind(self):
        """Hvilket av de fire møtene dette er akkurat nå."""
        if self.man.devil:
            return "patricide" if self.photo else "standard"
        return "mercy" if self.photo else "hitman"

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
                        [Box(W * 0.9375, H * 0.665, 100, H * 0.1)] if self.night else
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
            alive = self.satan.health3 > 0 and not self.peace
            return [Box(0, 0, 30, 500)] + ([] if self.hole else [Box(1170, 0, 30, 700)]) + [
                Box(0, 700, 1200, 100), *self.movers] + ([self.satan] if alive else [])
        shut = [] if r in self.done else [EXIT]
        if r == 12:
            return [CEILING, FLOOR, *self.cracked[12]] + ([GATE12] if len(self.done) < 3 else [])
        if r == 13:
            return [SPIKES13, *FLOOR13, *shut]
        if r == 15:
            return [CEILING, FLOOR, *shut]
        if r == 16:
            return [CEILING, FLOOR, *LEDGES16, *self.cracked[16], *shut]
        if r == 11:
            return [CEILING, FLOOR, SHELF11]
        if r == 17:
            return [CEILING, Box(-50, FLOOR17, W + 100, 200)]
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
        elif self.room == 11:           # senga er en trampoline når du lander på den
            m, b = self.man, BED11
            rising = m.is_jump and m.jump_count > 0
            if not rising and b.x < m.x + m.w and m.x < b.x + b.w and b.y < m.y + m.h < b.y + GRAV * 3:
                m.y, m.is_jump, m.jump_count = b.y - m.h, True, 13.5
                self.emit("jump")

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
        if self.peace or self.grab:
            return
        on_head = Box(e.x, e.y - 10, e.w, 60).hits(m)
        if (e.health1 > 0 or e.health2 > 0) and on_head:
            m.health -= 1
            m.bounce, m.bouncetime, m.hit = True, 20, True
        if not m.bounce and on_head:
            e.health3 -= 1
            m.bounce, m.bouncetime = True, 40
            if e.health3 >= 0:
                self.emit("satan_dead" if e.health3 == 0 else "stomp", e.x + 100, e.y)
            if e.health3 == 0:
                self.fate = self.kind
                self.say(*LAST[self.fate])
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
        elif self.room == 10 and not self.peace:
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
            if b.y + b.h > e.y and not self.peace and not self.grab:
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
                elif not self.costume and self.rules_2019:
                    self.costume = self.man.devil = True
                    self.emit("devil")
        elif self.room == 4:
            m = self.man
            if m.x > 900 and m.y > 400 and m.crown and not m.devil and not self.night and not self.hinted:
                self.hinted = True
                self.say((P, "Bare djevler slipper inn.", 110), (P, "Det må finnes en annen vei ned.", 140))
        elif self.room == 10:
            for p in self.movers:
                p.move()
        elif self.room == 11:
            self.secret = True
            m = self.man
            if not self.photo and m.x < 260:
                self.photo = True
                self.emit("pickup")
                self.say((P, "Pappa?", 110), *([] if self.night else [(P, "Det står noe bak: «Under teppet.»", 200)]))
            if not self.sheep and Box(900, 350, 50, 50).hits(m):
                self.sheep = True
                self.emit("pickup")
                self.emit("sheep")

    # -------------------------------------------------- møtet med faren din, rom 10
    def _family(self):
        m, e = self.man, self.satan
        if e.health3 > 0 and not self.peace:
            if self.kind == "patricide" and e.health1 + e.health2 == 16:
                # Slår du ikke, revner drakta litt for hvert slag du tar. Til slutt ser han deg.
                if m.health <= 2:
                    self.costume = m.devil = False
                    self.emit("costume")
                elif m.health < 5 and not self.torn:
                    self.torn = True
                    self.say((P, "Drakta revner ...", 110))
            if self.kind == "mercy":
                self.peace, self.fate, m.bounce = True, "mercy", False
                self.bullets.clear()
                self.say(*REUNION)
                return
            if not self.broken and e.health1 <= 0 and e.health2 <= 0:
                self.broken = True
                self.say(*BROKEN[self.kind])
            return
        if self.helmet and self.helmet.hits(m):
            self.helmet = None
            m.can_charge = True
            self.emit("pickup")
            self.say((P, "Kronen til pappa." if self.photo else "Tung krone.", 110))
        if self.abducted:
            return
        self.dead_t += 1
        if not self.grab and (not self.talk if self.peace else self.dead_t > 240):
            self.grab = 1
        if not self.grab:
            return
        self.grab += 1
        if self.grab in (20, 50):
            self.emit("crush", 1170, 560)
        elif self.grab == 80:
            self.hole = True
            self.thief = Box(1150, 540, 120, 160)
            self.emit("smash", 1180, 560)
            self.say((B, "MIDDAG!", 80) if self.peace else (B, "Vakten er borte. BACON!", 120))
        elif self.grab > 80 and not self.dragging:
            self.thief.x -= 9
            if self.thief.x <= e.x + 150:
                self.dragging = e.bare = True
                self.helmet = Box(1000, 660, 60, 40)
                self.emit("clang", 1030, 670)
                if self.peace:
                    self.say((S, "Ta kronen! STANG HAM!", 200))
        elif self.dragging:
            self.thief.x += 6
            e.x = self.thief.x - 150
            if e.x > W + 20:
                self.abducted, self.thief = True, None

    # ---------------------------------------------------------- slakteriet, rom 12-16
    def _charge(self):
        m = self.man
        if m.charge == 0:
            m.charge = CHARGE_FRAMES    # hoppet fryses og fortsetter etterpå, så du ikke vinner høyde
            self.emit("charge")
        for _ in range(3):              # små steg, så vi ikke går gjennom vegger
            m.x = max(0, min(W - m.w, m.x + 4.5 * m.facing))
            for wall in self.cracked.get(self.room, [])[:]:
                if m.hits(wall):
                    self.cracked[self.room].remove(wall)
                    self.emit("free" if self.room == 16 else "smash", wall.x + wall.w / 2, m.y)
            if self.room not in (5, 10):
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

    def _slaughterhouse(self):
        m, r = self.man, self.room
        if m.grounded:
            m.clipped = False
        if r == 12:
            m.health = 5
        elif r == 13:
            self._grinder()
        elif r == 15:
            self._belts()
        elif r == 16:
            for saw in self.saws:
                saw.move()
                if saw.hits(m):
                    self._hurt()
        elif r == 14:
            self._butcher()
        elif r == 17:
            self._god()
        if r in DOORS and r not in self.done:
            if (not self.cracked[16]) if r == 16 else LEVER.hits(m):
                self.done.add(r)
                self.emit("solved")

    def _grinder(self):
        """Pigger i taket: du kan ikke fly over lavaen, bare storme."""
        m = self.man
        if m.y <= SPIKES13.y + SPIKES13.h and not m.clipped:
            m.clipped = True
            self._hurt()
        if m.grounded:
            self.safe = (m.x, m.y)
        elif m.y + m.h > 700:           # lava
            m.health -= 1
            m.hit, m.cooldown, m.charge = True, 60, 0
            m.x, m.y = self.safe
            m.is_jump, m.jump_count = False, 10
        for c in self.crushers:
            before = c.h
            c.update(self.age)
            if c.h == 650 and before < 650:
                self.emit("crush", c.x + c.w / 2, 650)
            if c.hits(m):
                self._hurt()

    def _belts(self):
        """Båndet og viftene drar deg bakover fortere enn du går, også i lufta."""
        m = self.man
        for i, (x, w) in enumerate(BELTS15):
            if x < m.x + m.w / 2 < x + w and not m.charge:
                m.x -= BELT_SPEED
            if (self.age + 65 * i) % 130 == 0:
                self.crates.append(Crate(x + w - 50, 600, 50, 50, x))
        for c in self.crates[:]:
            c.x -= BELT_SPEED + 1
            if c.hits(m):
                if m.charge:
                    self.emit("smash", c.x + 25, 620)
                else:
                    self._hurt()
                    m.x = max(20, m.x - 40)
                self.crates.remove(c)
            elif c.x < c.end:
                self.crates.remove(c)

    def _god(self):
        """Lyn der du står, så en diger fot. Pappa holder foten mens du stanger tærne."""
        m, g = self.man, self.boss
        if g.state == "sit":
            if m.charge or self.bullets:        # du velger selv å begynne
                g.state, g.t, g.n = "bolts", 70, 2
                self.emit("windup", 600, 200)
                self.say((S, "Jeg holder foten. Stang TÆRNE!", 200))
            return
        fast = 5 - g.health
        g.t -= 1
        for b in g.bolts[:]:
            b[1] += 1
            if b[1] == 42:
                self.emit("bolt", b[0], 580)
            if 42 <= b[1] < 56 and Box(b[0] - 32, 0, 64, 600).hits(m) and g.state != "end":
                self._hurt()
            if b[1] > 60:
                g.bolts.remove(b)
        if g.state == "bolts" and g.t <= 0:
            if g.n > 0:
                g.n -= 1
                g.t = 34 - 3 * fast
                g.bolts.append([m.x + m.w / 2, 0])
            elif not g.bolts:
                g.state, g.t = "aim", 70
        elif g.state == "aim":
            if g.t > 26:
                g.x = max(120, min(W - 120, m.x + m.w / 2))
            if g.t <= 0:
                g.state = "fall"
        elif g.state == "fall":
            g.y += 100
            if g.y >= FLOOR17:
                g.y, g.state, g.t = FLOOR17, "foot", 140 - 8 * fast + 50 * self.all_saved
                self.emit("crush", g.x, FLOOR17)
                if g.foot().hits(m):
                    self._hurt()
        elif g.state == "foot":
            side = g.x - 190 if g.x > 400 else g.x + 90
            g.dad += max(-14, min(14, side - g.dad))
            foot = g.foot()
            foot.x, foot.w = foot.x - 14, foot.w + 28
            if m.charge and foot.hits(m):
                g.health -= 1
                m.charge, m.charge_cd = 0, CHARGE_COOLDOWN
                m.hit, m.cooldown = True, 45
                m.x = max(20, min(1140, m.x - 80 * m.facing))
                self.emit("butcher_hit", g.x, 560)
                g.state = "rise"
                if g.health <= 0:
                    g.state, g.t = "end", 210
                    self.bullets.clear()
                    self.say((G, "Bror! Vi kan dele baconet!", 130), (S, "SAMMEN!", 80))
            elif g.t <= 0:
                g.state = "rise"
        elif g.state == "rise":
            g.y -= 45
            if g.y < -600:
                g.state, g.t, g.n = "bolts", 30, 2 + (fast + 1) // 2
        elif g.state == "end":
            g.y -= 45
            if g.t < 80:
                g.dad += 12
            if g.t in (60, 40, 20):
                self.emit("satan_dead", 600, 250)
            if g.t <= 0:
                self._end("father" if self.all_saved else "duo")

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
                e.state, e.t = "stuck", 105 - 5 * speed + 40 * (16 in self.done)     # grisene snubler ham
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
                        self.say((S if self.fate == "mercy" else L, "Ta heisen!", 160))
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
