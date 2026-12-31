"""Tegner World. classic=True gir utseendet fra 2019: rosa firkant, ingen effekter."""
import math
from pathlib import Path
import pygame
from pigfather import world as wd
from pigfather.world import W, H
from pigfather.satan_art import draw_satan

IMG = Path(__file__).resolve().parent.parent / "assets/img"
BLACK, WHITE, PINK, DARKRED, TEAL = (0, 0, 0), (255, 255, 255), (255, 0, 255), (100, 0, 0), (0, 100, 100)
DEVIL = (185, 15, 25)
PURPLE = (150, 0, 150)
FAKKEL_X = [W * (.21875 + .125 * i) for i in range(5)]


def lighter(c, d):
    return tuple(max(0, min(255, v + d)) for v in c)


class Renderer:
    def __init__(self):
        self.img = {p.stem: pygame.image.load(p).convert_alpha() for p in IMG.iterdir()}
        self.big, self.font = pygame.font.Font(None, 100), pygame.font.Font(None, 50)
        self.small = pygame.font.Font(None, 34)
        self.canvas = pygame.Surface((W, H))
        self.classic = False
        self.walk = 0.0
        self.last_x = 0
        self.glows = {}

    # ----------------------------------------------------------------- hjelpere
    def text(self, s, x, y, font=None, colour=BLACK, centre=False):
        t = (font or self.font).render(s, True, colour)
        self.canvas.blit(t, (x - t.get_width() / 2 if centre else x, y))

    def sign(self, lines, y=280, font=None):
        """Skilt midt på skjermen."""
        font = font or self.big
        w, lh = max(font.size(s)[0] for s in lines) + 50, font.get_height() + 12
        x = W / 2 - w / 2
        box = pygame.Rect(x, y, w, lh * len(lines) + 24)
        pygame.draw.rect(self.canvas, WHITE, box)
        if not self.classic:
            pygame.draw.rect(self.canvas, BLACK, box, 4)
        for i, s in enumerate(lines):
            self.text(s, W / 2, y + 16 + i * lh, font, centre=True)

    def glow(self, x, y, r, colour):
        if self.classic:
            return
        key = (int(r) // 4 * 4, colour)
        if key not in self.glows:
            g = pygame.Surface((key[0] * 2 + 2,) * 2)
            for i in range(key[0], 0, -4):
                f = (1 - i / key[0]) ** 2
                pygame.draw.circle(g, tuple(int(c * f) for c in colour), (key[0], key[0]), i)
            self.glows[key] = g
        self.canvas.blit(self.glows[key], (x - key[0], y - key[0]), special_flags=pygame.BLEND_RGB_ADD)

    def block(self, b, colour):
        """Plattform. Ny stil gir lys kant oppe og skygge nede."""
        r = pygame.Rect(round(b.x), round(b.y), round(b.w), round(b.h))
        pygame.draw.rect(self.canvas, colour, r)
        if not self.classic and r.h > 12 and r.w > 12:
            pygame.draw.rect(self.canvas, lighter(colour, 45), (r.x, r.y, r.w, 5))
            pygame.draw.rect(self.canvas, lighter(colour, -35), (r.x, r.bottom - 5, r.w, 5))

    def blit(self, name, x, y):
        self.canvas.blit(self.img[name], (x, y))

    # -------------------------------------------------------------------- bildet
    def draw(self, screen, w, fx):
        self.t = fx.t
        self.room(w)
        self.overlay_under(w)
        for b in w.bullets:
            self.glow(b.x + 7, b.y + 7, 40, (200, 110, 30))
            self.blit("bullet_r" if b.vel > 0 else "bullet_l", b.x, b.y)
        if not self.classic:
            fx.p.draw(self.canvas)
        self.pig(w, fx)
        self.hud(w)
        if self.classic:
            screen.blit(self.canvas, (0, 0))
            return
        if fx.flash:
            veil = pygame.Surface((W, H))
            veil.fill((200, 0, 0))
            veil.set_alpha(fx.flash * 12)
            self.canvas.blit(veil, (0, 0))
        screen.fill(BLACK)
        screen.blit(self.canvas, fx.offset())
        if fx.fade:
            veil = pygame.Surface((W, H))
            veil.set_alpha(fx.fade * 18)
            screen.blit(veil, (0, 0))

    def room(self, w):
        c, m, r = self.canvas, w.man, w.room
        rect = pygame.draw.rect
        if r == 1:
            self.blit("bg1", 0, 0)
            self.blit("floor1", 0, H * .815 + m.h)
            rect(c, (5, 5, 0), (W * .70625, H * .865, W * .18125, H * .2))
            self.blit("bridge", W * .81875, H * .865)
            self.blit("darkroom", 0, H * .22)
        elif r == 2:
            c.fill(BLACK)
            self.blit("jumppad", W * .059375, H * .83)
            for i in range(4):
                for y in (.865, .938):
                    self.blit("floor2", W * -.05 + W * .285 * i, H * y)
            rect(c, (100, 100, 100), (0, 400, 30, 250))
            self.portal()
            self.blit("ledge2", 0, H * .565)
            self.blit("levitate", W * .71875, H * .08)
            if not m.jump:
                bob = 0 if self.classic else 6 * math.sin(self.t / 12) - 6
                self.glow(W * .0825, H * .8 + bob, 60, (0, 90, 90))
                rect(c, (0, 200, 200), (W * .07625, H * .79 + bob, W * .02 / 1.6, H * .02))
        elif r == 3:
            self.blit("bg3", 0, 0)
            for b in wd.LEDGES3:
                self.blit("ledge3", b.x, b.y)
            self.portal()
            if w.wall3.health > 0:
                n = 1 if w.wall3.health == 5 else 2 if w.wall3.health > 2 else 3
                self.blit(f"wall{n}", w.wall3.x, w.wall3.y)
        elif r == 4:
            self.blit("bg4", 0, 0)
            self.blit("floor4", 0, H * .665)
            rect(c, BLACK, (1100, 150, 150, 30))
            if m.x > 990 - m.w or m.y > H * .665:
                rect(c, BLACK, (0, H * .765, 1200, H * .95 - H * .765))
                rect(c, BLACK, (W * .9375, H * .665, 100, H * .285))
                rect(c, BLACK, (W * .3, H * .94, W * .1, 200))
        elif r == 5:
            c.fill(WHITE)
            rect(c, (211, 211, 211), (0, H * .665, W, H * .35))
            for b in wd.SHELVES5 + (wd.STAIRS5 if w.code == 5 else []):
                self.block(b, BLACK)
            for i in range(w.code):
                self.blit("torch", FAKKEL_X[i], H * .8)
                if not self.classic:
                    self.flame(FAKKEL_X[i] + 37, H * .8 + 14, i)
        elif r == 6:
            self.blit("bg6", 0, 0)
            if w.god <= 3:
                self.blit(f"god{w.god}", 0, 0)
        elif r == 7:
            self.room7(w)
        elif r == 8:
            c.fill(BLACK)
            self.block(wd.FLOOR7, DARKRED)
            self.block(wd.Box(1170, 0, 30, H), DARKRED)
            self.blit("devildoor", 500, 500)
            for x, y, ww, h in ((500, 500, 10, 210), (780, 500, 10, 210), (500, 500, 280, 10)):
                rect(c, (255, 155, 0), (x, y, ww, h))
            self.glow(645, 610, 200 + 12 * math.sin(self.t / 15), (90, 25, 0))
            if 500 - m.w < m.x < 790:
                rect(c, (0, 0, 255), (600, 710, 100, 100))
        elif r == 9:
            c.fill(BLACK)
            self.block(wd.Box(0, 0, 50, 750), PURPLE)
            self.block(wd.Box(0, 700, 1200, 100), PURPLE)
            self.text("Healing room", 400, 200, self.big, WHITE)
        elif r == 10:
            self.room10(w)
        elif r == 11:
            c.fill(BLACK)
            self.text("Created by: Casper Lindeman", 200, 250 + (0 if self.classic else 8 * math.sin(self.t / 25)), self.big, WHITE)
        else:
            self.slaughterhouse(w)

    def portal(self):
        self.blit("portal", 0, H * .165)
        self.glow(75, H * .365, 150 + 14 * math.sin(self.t / 14), (50, 20, 80))

    def flame(self, x, y, i=0):
        self.glow(x, y, 80 + 10 * math.sin(self.t / 5 + i * 2), (90, 50, 10))
        for k, col in enumerate(((240, 90, 20), (255, 180, 40), (255, 240, 150))):
            h = 34 - 10 * k + 5 * math.sin(self.t / 4 + i * 2 + k)
            ww, dx = 18 - 5 * k, 3 * math.sin(self.t / 6 + i)
            pygame.draw.polygon(self.canvas, col, [(x - ww / 2, y), (x + ww / 2, y), (x + dx, y - h)])

    def room7(self, w):
        c, rect = self.canvas, pygame.draw.rect
        c.fill(BLACK)
        self.block(wd.FLOOR7, DARKRED)
        for b, col in ((wd.WARP7_TOP, TEAL), (wd.Box(1180, 0, 20, 200), TEAL),
                       (wd.WARP7_GREEN, (0, 255, 0)), (wd.Box(1180, wd.L7 - 200, 20, 100), (0, 255, 0)),
                       (wd.WARP7_YELLOW, (255, 255, 0)), (wd.Box(1180, wd.L7 - 300, 20, 100), (255, 255, 0))):
            rect(c, col, (b.x, b.y, b.w, b.h))
            self.glow(b.x + 10, b.y + b.h / 2, 70 + 8 * math.sin(self.t / 12), tuple(v // 4 for v in col))
        self.block(wd.SHELF7, DARKRED)
        self.block(wd.BLOCK7, DARKRED)
        self.block(wd.Box(0, wd.L7 - 220, 300, 30), DARKRED)
        if w.rope7.health > 0:
            b = w.rope7
            rect(c, DARKRED, (b.x, b.y, b.w, b.h))
            if b.health < 3:
                rect(c, WHITE, (900, 50, 10, 3))
                rect(c, WHITE, (900, 120, 10, 3))
        self.block(w.step7, WHITE if self.classic else (225, 225, 225))
        if w.rope7b.health > 0:
            b = w.rope7b
            rect(c, DARKRED, (b.x, b.y, b.w, b.h))
            rect(c, DARKRED, (400, 0, 10, 100))
            if b.health < 3:
                for x, y in ((100, 30), (100, 90), (100, 200), (400, 70)):
                    rect(c, WHITE, (x, y, 10, 2))
        if not w.man.devil:
            g = w.gift7
            self.glow(g.x + 20, g.y + 20, 70 + 10 * math.sin(self.t / 10), (90, 0, 90))
            rect(c, PURPLE, (g.x, g.y, g.w, g.h))

    def room10(self, w):
        self.canvas.fill(BLACK)
        e = w.satan
        if not self.classic:
            for i in range(9):          # flammer bak
                x, h = i * 150, 130 + 50 * math.sin(self.t / 18 + i * 1.7)
                pygame.draw.polygon(self.canvas, (45, 5, 10), [(x - 90, 700), (x + 90, 700), (x + 25 * math.sin(self.t / 14 + i), 700 - h)])
        self.block(wd.Box(0, 700, 1200, 100), PURPLE)
        self.block(wd.Box(0, 0, 30, 500), PURPLE)
        if e.health3 > 0:
            self.block(wd.Box(1170, 0, 30, 700), PURPLE)
            draw_satan(self.canvas, e)
        else:
            self.blit("pig_dead", e.x, e.y + 35)
            self.glow(1190, 650, 120 + 15 * math.sin(self.t / 10), (120, 60, 20))
        for p in w.movers:
            self.block(p, PURPLE)

    # ------------------------------------------------------- slakteriet, rom 12-14
    def slaughterhouse(self, w):
        c, r, rect = self.canvas, w.room, pygame.draw.rect
        c.fill((26, 16, 20))
        for y in range(0, 700, 50):             # murstein
            for x in range(-(y // 50 % 2) * 50, W, 100):
                rect(c, (36, 22, 27), (x + 2, y + 2, 96, 46))
        for i, x in enumerate((180, 420, 780, 1040)):       # kjøttkroker
            sway = 0 if self.classic else 10 * math.sin(self.t / 40 + i)
            pygame.draw.line(c, (70, 70, 75), (x, 0), (x + sway, 130), 4)
            pygame.draw.arc(c, (120, 120, 125), (x + sway - 14, 122, 28, 34), 3.1, 6.3, 5)
        if r == 13:
            for x0, x1 in ((260, 420), (720, 900)):
                rect(c, (200, 60, 10), (x0, 700, x1 - x0, 50))
                for x in range(x0, x1, 10):
                    h = 6 + (0 if self.classic else 5 * math.sin(self.t / 10 + x / 17))
                    rect(c, (255, 150, 30), (x, 700 - h, 10, h + 6))
                self.glow((x0 + x1) / 2, 710, 150, (110, 40, 0))
        for b in wd.FLOOR13 if r == 13 else [wd.Box(0, 650, W, 100)]:
            self.block(b, (92, 62, 62))
        for b in w.cracked.get(r, []):
            self.block(b, (112, 100, 98))
            for y in range(40, 650, 120):
                pygame.draw.lines(c, (45, 38, 38), False, [(b.x + 6, y), (b.x + 24, y + 26), (b.x + 13, y + 48), (b.x + 36, y + 84)], 4)
        if r == 12:
            self.text("THE SLAUGHTERHOUSE", W / 2, 230, self.big, (150, 40, 40), centre=True)
            rect(c, (70, 50, 50), (555, 625, 70, 25))
            if not w.man.can_charge:
                y = 590 + 6 * math.sin(self.t / 12)
                self.glow(590, y, 90, (120, 90, 10))
                pygame.draw.polygon(c, (255, 205, 50), [(572, y + 18), (576, y - 12), (587, y - 20), (590, y - 4),
                                                        (593, y - 20), (604, y - 12), (608, y + 18)])
        elif r == 13:
            for k in w.crushers:
                rect(c, (60, 60, 66), (k.x + 22, 0, 16, k.h - 60))
                self.block(wd.Box(k.x, k.h - 90, k.w, 80), (135, 135, 145))
                for i in range(4):
                    x = k.x + i * 15
                    pygame.draw.polygon(c, (215, 215, 225), [(x, k.h - 12), (x + 15, k.h - 12), (x + 7.5, k.h)])
        elif r == 14:
            for x in (0, 1170):
                self.block(wd.Box(x, 0, 30, 650), (92, 62, 62))
            self.butcher(w.butcher)
            for k in w.cleavers:
                s = pygame.Surface((40, 40), pygame.SRCALPHA)
                rect(s, (215, 215, 225), (4, 8, 24, 18))
                rect(s, (120, 70, 30), (26, 9, 13, 6))
                s = pygame.transform.rotate(s, self.t * 24 % 360)
                c.blit(s, s.get_rect(center=(k.x + 17, k.y + 13)))

    def butcher(self, b):
        c, rect, f = self.canvas, pygame.draw.rect, b.facing
        x, y, t = b.x, b.y, self.t
        skin, apron = (225, 170, 140), (235, 230, 225)
        if b.state == "dead":
            rect(c, skin, (x, 615, 60, 35))
            rect(c, apron, (x + 50, 610, 110, 40))
            rect(c, (170, 20, 20), (x + 80, 620, 40, 20))
            return
        if b.state == "windup":
            x += 4 * math.sin(t * 1.6)
            self.glow(x + 60, y + 60, 170, (110, 0, 0))
        if b.state in ("lunge", "stuck"):          # bøyd framover, 120 x 85
            body = wd.Box(x, y + 5, 120, 58)
            rect(c, (60, 60, 90), (x + 12, y + 60, 24, 25))
            rect(c, (60, 60, 90), (x + 84, y + 60, 24, 25))
            self.block(body, apron)
            hx = x + (82 if f > 0 else -8)
            rect(c, skin, (hx, y + 14, 46, 44))
            rect(c, BLACK, (hx + (28 if f > 0 else 10), y + 26, 8, 8))
            if b.state == "stuck":
                for i in range(3):
                    a = t / 9 + i * 2.1
                    pygame.draw.circle(c, (255, 230, 90), (hx + 23 + 34 * math.cos(a), y - 6 + 9 * math.sin(a)), 5)
        else:
            step = 7 * math.sin(t / 6)
            rect(c, (60, 60, 90), (x + 24, y + 128 - max(0, step), 26, 32))
            rect(c, (60, 60, 90), (x + 70, y + 128 - max(0, -step), 26, 32))
            self.block(wd.Box(x + 8, y + 48, 104, 86), (150, 45, 45))
            rect(c, apron, (x + 24, y + 60, 72, 74))
            for i in range(5 - b.health):
                rect(c, (190, 0, 0), (x + 28 + i * 15, y + 70 + i * 11 % 40, 16, 20))
            rect(c, skin, (x + 34, y, 52, 50))
            rect(c, apron, (x + 30, y - 14, 60, 18))
            ex = x + (62 if f > 0 else 42)
            rect(c, (200, 0, 0) if b.state == "windup" else BLACK, (ex, y + 16, 9, 9))
            rect(c, (60, 30, 20), (x + 42, y + 30, 36, 8))
            ax = x + (108 if f > 0 else -22)
            rect(c, skin, (ax, y + 62, 34, 18))
            kx = ax + (24 if f > 0 else -14)
            rect(c, (120, 70, 30), (kx + 6, y + 46, 8, 34))
            rect(c, (215, 215, 225), (kx - 4, y + 16, 28, 32))
        for i in range(5):
            rect(c, (200, 30, 30) if i < b.health else (60, 40, 40), (W / 2 - 150 + i * 62, 60, 54, 16))
        self.text("THE BUTCHER", W / 2, 25, self.small, WHITE, centre=True)

    # ---------------------------------------------------------------- hovedperson
    def pig(self, w, fx):
        m, c, rect = w.man, self.canvas, pygame.draw.rect
        colour = WHITE if m.hit and (self.classic or self.t // 4 % 2) else (DARKRED if self.classic else DEVIL) if m.devil else PINK
        if self.classic:
            rect(c, colour, (m.x, m.y, m.w, m.h))
            if m.crown:
                self.blit("crown", m.x - W * .00625, m.y - H * .05)
            return
        for i, (x, y) in enumerate(fx.trail):
            s = pygame.Surface((m.w, m.h))
            s.fill((255, 180, 60))
            s.set_alpha(130 - i * 20)
            c.blit(s, (x, y))
        moving = abs(m.x - self.last_x) > .5
        self.last_x = m.x
        self.walk = self.walk + .35 if moving and m.grounded else 0
        q = fx.squash + (.03 * math.sin(self.t / 14) if not moving else 0)
        if m.charge:
            q = .3
        ww, h = m.w * (1 + q * .6), m.h * (1 - q * .6)
        x, y, f = m.x + m.w / 2 - ww / 2, m.y + m.h - h, m.facing
        dark = lighter(colour, -70)
        legs = 5
        for i, lx in enumerate((.12, .62)):         # bein
            lift = 3 * max(0, math.sin(self.walk * 1.6 + i * math.pi))
            rect(c, dark, (x + ww * lx, y + h - legs - lift, ww * .26, legs))
        tail = x if f > 0 else x + ww
        pygame.draw.lines(c, dark, False, [(tail, y + h * .45), (tail - f * 5, y + h * .35 + 2 * math.sin(self.t / 5)),
                                           (tail - f * 3, y + h * .25), (tail - f * 8, y + h * .2)], 3)
        rect(c, colour, (x, y, ww, h - legs))
        for ex in (x + 3, x + ww - 11):             # ører, eller horn
            if m.devil:
                pygame.draw.polygon(c, (240, 220, 190), [(ex, y + 1), (ex + 8, y + 1), (ex + 4, y - 11)])
            else:
                pygame.draw.polygon(c, dark, [(ex, y + 1), (ex + 8, y + 1), (ex + 4, y - 7)])
        cx = x + ww / 2 + f * 5
        blink = self.t % 210 < 6
        for d in (-8, 5):
            if blink:
                rect(c, BLACK, (cx + d, y + 13, 5, 2))
            else:
                rect(c, (255, 220, 0) if m.devil else WHITE, (cx + d - 1, y + 9, 7, 8))
                rect(c, BLACK, (cx + d + (3 if f > 0 else 0), y + 11, 3, 5))
        sn = pygame.Rect(cx - 8 + f * 2, y + h * .52, 17, 10)
        rect(c, lighter(colour, 80) if m.devil else (255, 160, 255), sn)
        rect(c, dark, (sn.x + 4, sn.y + 3, 3, 4))
        rect(c, dark, (sn.x + 10, sn.y + 3, 3, 4))
        if m.crown:
            self.blit("crown", m.x - W * .00625, y - H * .05 - (6 if m.devil else 0))

    # ---------------------------------------------------------------------- tekst
    def hud(self, w):
        for i in range(5):
            r = (75 + 50 * i, 50, 20, 20)
            if w.man.health > i:
                beat = not self.classic and w.man.health == 1 and self.t % 40 < 20
                pygame.draw.rect(self.canvas, (255, 120, 120) if beat else (255, 0, 0), r)
            pygame.draw.rect(self.canvas, (90, 90, 90) if w.room in (2, 7, 8, 9, 10, 11, 12, 13, 14) else BLACK, r, 2)

    def overlay_under(self, w):
        m, r = w.man, w.room
        if r == 1 and not m.jump and 350 < m.x < 500 and m.y > 600:
            self.sign(["Top left corner is your health"], 180, self.font)
            self.sign(["A and D", "to move"])
        elif r == 2 and m.x < W * .075 and not m.crown:
            self.sign(["W", "to jump"], 180)
        elif r == 3 and not m.devil and m.crown and m.x > 1050:
            self.sign(["SPACE", "to shoot"])
        elif r == 4:
            if m.y == H * .615 and W * .4875 - m.w < m.x < W * .55:
                self.blit("w", W * .4875, H * .22)
                pygame.draw.rect(self.canvas, WHITE, (W * .5, H * .245, 40, 30))
                self.text("E", W * .51, H * .25)
            if w.door2:
                self.sign(["You found the door to part 2.", "It is not built yet."], 280, self.font)
        elif r == 7 and m.devil:
            self.sign(["You can now enter", "where only devils", "are meant to be"], 240, self.font)
        elif r == 10 and w.satan.health3 < 1:
            self.text("You KILLED Satan", 300, 60, self.big, (255, 0, 0))
            self.text(f"Time: {w.seconds}", 400, 150, self.big, WHITE)
            y = 240
            for ok, s, col in ((m.devil, "Completionist", WHITE), (w.seconds < 150 and not w.deaths, "Speedrunner", WHITE),
                               (w.seconds <= 90 and not w.deaths, "True Master", (0, 200, 200)),
                               (w.secret, "You found the Secret room!", WHITE)):
                if ok:
                    self.text(s, 400, y, self.font, col)
                    y += 45
            self.text("The wall is gone...", 870, 590, self.small, (255, 170, 90))
        elif r == 12:
            if m.can_charge and w.cracked[12]:
                self.sign(["SHIFT to charge", "Pigs go through walls"], 330, self.font)
        elif r == 14 and w.finished:
            self.text("THE BUTCHER IS DEAD", W / 2, 180, self.big, (255, 60, 60), centre=True)
            self.text("Long live the Pig Father", W / 2, 270, self.font, WHITE, centre=True)
            self.text("ENTER for the menu", W / 2, 340, self.small, (180, 180, 180), centre=True)
