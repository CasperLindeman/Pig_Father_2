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
HORN, SUIT, PALE = (240, 220, 190), DEVIL, (255, 160, 255)
BLUE = (70, 110, 235)
YK = 750 / 800                  # Die Welt er 800 høy
STEEL, BRICK = (135, 135, 145), (92, 62, 62)
FAKKEL_X = [W * (.21875 + .125 * i) for i in range(5)]


def lighter(c, d):
    return tuple(max(0, min(255, v + d)) for v in c)


class Renderer:
    def __init__(self):
        self.img = {p.stem: pygame.image.load(p).convert_alpha() for p in IMG.iterdir()}
        self.big, self.font = pygame.font.Font(None, 100), pygame.font.Font(None, 50)
        self.small = pygame.font.Font(None, 34)
        self.mid = pygame.font.Font(None, 78)
        self.tiny = pygame.font.Font(None, 26)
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

    def veil(self, colour, alpha):
        v = pygame.Surface((W, H))
        v.fill(colour)
        v.set_alpha(alpha)
        self.canvas.blit(v, (0, 0))

    def bubble(self, w):
        """Snakkeboble over den som snakker."""
        if not w.talk:
            return
        who, s, _ = w.talk[0]
        m, e = w.man, w.satan
        if w.room >= 20:
            z = w.welt
            pos = {"pig": z.me, "piglet": z.pigs[z.follow[-1]] if z.follow else z.me, "satan": z.boss}[who]
            m = wd.Man(pos.x, pos.y * YK + 30, pos.w, pos.h)
            who = "pig"
        x, y = {"pig": (m.x + m.w / 2, m.y - 50), "god": (560, 250), "piglet": (110, 560),
                "satan": (e.x + 100, e.y - 45) if w.room == 10 else (w.boss.dad + 50, 450) if w.room == 17 else
                (750, 490) if w.room == 1 else (870, 340) if w.room == 4 else
                (930, 510) if w.finished else (235, 235),
                "butcher": (w.thief.x + 60, w.thief.y - 20) if w.thief else (w.butcher.x + 60, w.butcher.y - 25)}[who]
        words, lines = s.split(), [""]
        for word in words:
            if self.small.size(lines[-1] + " " + word)[0] > 430:
                lines.append("")
            lines[-1] = (lines[-1] + " " + word).strip()
        bw, bh = max(self.small.size(t)[0] for t in lines) + 32, 27 * len(lines) + 20
        by = max(90, y - bh - 14)
        bx = max(10, min(W - bw - 10, x - bw / 2))
        tx = max(bx + 14, min(bx + bw - 14, x))
        pygame.draw.polygon(self.canvas, BLACK, [(tx - 13, by + bh - 1), (tx + 13, by + bh - 1), (tx, by + bh + 17)])
        pygame.draw.rect(self.canvas, BLACK, (bx - 3, by - 3, bw + 6, bh + 6))
        pygame.draw.rect(self.canvas, WHITE, (bx, by, bw, bh))
        pygame.draw.polygon(self.canvas, WHITE, [(tx - 8, by + bh - 1), (tx + 8, by + bh - 1), (tx, by + bh + 11)])
        for i, t in enumerate(lines):
            self.text(t, bx + 16, by + 12 + 27 * i, self.small)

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
        if w.room < 20:
            self.pig(w, fx)
        if w.room >= 20:
            pass
        elif w.night and w.room < 7:
            self.veil((8, 10, 60), 130)
        self.hud(w)
        self.bubble(w)
        if self.classic:
            screen.blit(self.canvas, (0, 0))
            return
        if fx.flash:
            self.veil((200, 0, 0), fx.flash * 12)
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
            self.heaven()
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
            self.home(w)
            self.text("Created by: Casper Lindeman", 75, 105 + (0 if self.classic else 5 * math.sin(self.t / 25)), self.mid, (255, 225, 170))
        elif r == 17:
            self.blit("bg6", 0, 0)
            self.heaven()
            self.god_fight(w)
        elif r >= 20:
            self.welt(w)
        else:
            self.slaughterhouse(w)
        if w.night and w.fate == "mercy" and r in (1, 4):
            self.dad(700 if r == 1 else 820, 534 if r == 1 else 383, crown=False)
        if w.night and r == 4:              # lyset fra Die Welt
            self.glow(1185, 90, 170 + 20 * math.sin(self.t / 16), (30, 60, 190))

    def heaven(self):
        c, rect = self.canvas, pygame.draw.rect
        # frokosten til Gud
        rect(c, (245, 245, 250), (268, 488, 92, 9))
        for i in range(3):
            pygame.draw.lines(c, (190, 50, 50), False, [(280 + 24 * i, 486), (286 + 24 * i, 478), (292 + 24 * i, 486), (298 + 24 * i, 478)], 7)
            pygame.draw.lines(c, (250, 190, 180), False, [(280 + 24 * i, 484), (286 + 24 * i, 476), (292 + 24 * i, 484), (298 + 24 * i, 476)], 2)

    def god_fight(self, w):
        c, g, rect = self.canvas, w.boss, pygame.draw.rect
        for i in range(w.saved):                # grisene fra Die Welt heier
            self.piglet(150 + 68 * i, 690 - abs(16 * math.sin(self.t / 7 + i)), 1.0)
        if g.state != "sit":
            self.veil((60, 0, 30), 60 + 12 * (5 - g.health))
            for i in range(5):
                rect(c, (255, 205, 50) if i < g.health else (70, 60, 70), (W / 2 - 150 + i * 62, 60, 54, 16))
            self.text("GUD", W / 2, 25, self.small, WHITE, centre=True)
        self.lift(wd.LIFT17, 600)
        self.dad(g.dad, 485 - (abs(6 * math.sin(self.t / 3)) if g.state == "end" else 0), crown=False)
        for x, age in g.bolts:
            if age < 42:
                if age // 4 % 2:
                    rect(c, (255, 80, 80), (x - 32, 0, 3, 600))
                    rect(c, (255, 80, 80), (x + 29, 0, 3, 600))
                rect(c, (255, 80, 80), (x - 32, 594, 64, 6))
            elif age < 58:
                self.glow(x, 580, 150, (120, 110, 40))
                for width, colour in ((26, (255, 220, 70)), (11, WHITE)):
                    pts = [(x + (18 if i % 2 else -18) * math.sin(self.t * 1.7 + i), i * 75) for i in range(8)] + [(x, 600)]
                    pygame.draw.lines(c, colour, False, pts, width)
        if g.state == "aim":
            k = 1 - g.t / 90
            rect(c, (150, 120, 140), (g.x - 75 * k, 596, 150 * k, 9))
        elif g.state in ("fall", "foot", "rise", "end") and g.y > -500:
            skin, dark, x, y = (139, 82, 48), (105, 58, 32), g.x, g.y
            wob = 3 * math.sin(self.t) if g.state == "foot" and g.t < 40 else 0
            rect(c, BLACK, (x - 46 + wob, y - 800, 92, 720))
            rect(c, skin, (x - 41 + wob, y - 800, 82, 725))
            rect(c, BLACK, (x - 79 + wob, y - 88, 158, 78))
            rect(c, skin, (x - 74 + wob, y - 83, 148, 70))
            for i in range(5):                      # tær
                rect(c, BLACK, (x - 74 + i * 30 + wob, y - 40, 28, 30))
                rect(c, skin, (x - 71 + i * 30 + wob, y - 38, 22, 26))
                rect(c, (250, 225, 205), (x - 67 + i * 30 + wob, y - 35, 14, 9))
            rect(c, (25, 20, 25), (x - 80 + wob, y - 62, 160, 17))
            rect(c, (25, 20, 25), (x - 84 + wob, y - 12, 168, 12))
        if g.state == "end" and g.t < 80:
            self.veil(WHITE, (80 - g.t) * 3)

    def home(self, w):
        """Gjemmestedet til pappa. Tingene forteller hvorfor han ble borte."""
        c, rect = self.canvas, pygame.draw.rect
        c.fill((58, 40, 36))
        for x in range(0, W, 80):
            rect(c, (66, 46, 41), (x, 0, 74, 650))
        self.block(wd.FLOOR, (104, 70, 46))
        if w.photo and not w.night:                         # teppet er dratt til side
            h = wd.HATCH11
            rect(c, (60, 38, 24), (h.x - 5, 650, h.w + 10, 24))
            rect(c, (140, 98, 62), (h.x, 654, h.w, 16))
            for x in (22, 45, 68):
                rect(c, (95, 64, 40), (h.x + x, 654, 2, 16))
            rect(c, (200, 200, 205), (h.x + 39, 659, 14, 5))
            self.glow(h.x + 45, 655, 60 + 6 * math.sin(self.t / 12), (70, 20, 60))
            rect(c, (130, 45, 50), (610, 640, 62, 24))
            rect(c, (165, 70, 72), (618, 646, 46, 4))
        else:
            rect(c, (130, 45, 50), (420, 652, 330, 14))     # teppe
        # høydemerker
        rect(c, (150, 110, 70), (1045, 380, 26, 270))
        for y in (598, 560):
            rect(c, (40, 25, 20), (1040, y, 36, 4))
        # etterlyst-plakat
        rect(c, (225, 205, 160), (335, 400, 100, 140))
        self.text("SATAN", 385, 408, self.small, (150, 20, 20), centre=True)
        self.dad(357, 455, .55)
        for d in (-1, 1):                                   # noen har tegnet på horn
            pygame.draw.polygon(c, (200, 20, 20), [(384 + d * 22, 447), (384 + d * 12, 447), (384 + d * 26, 432)])
        # kartet: himmelen øverst, slakteriet nederst, heisen imellom
        rect(c, (240, 235, 215), (480, 330, 160, 215))
        rect(c, (200, 225, 245), (495, 342, 130, 40))
        pygame.draw.circle(c, (255, 205, 50), (560, 362), 13)
        pygame.draw.circle(c, (200, 225, 245), (560, 362), 8)
        rect(c, (110, 60, 60), (495, 492, 130, 40))
        rect(c, (235, 235, 240), (545, 499, 26, 24))
        rect(c, (90, 60, 40), (569, 508, 18, 7))
        pygame.draw.line(c, (180, 30, 30), (560, 488), (560, 396), 5)
        pygame.draw.polygon(c, (180, 30, 30), [(546, 402), (574, 402), (560, 384)])
        for y in (420, 450):
            pygame.draw.lines(c, (190, 50, 50), False, [(585, y), (593, y - 8), (601, y), (609, y - 8)], 5)
        # senga
        b = wd.BED11
        rect(c, (110, 70, 40), (b.x - 8, 575, 12, 75))
        rect(c, (110, 70, 40), (b.x, 625, b.w, 14))
        self.block(wd.Box(b.x, b.y, b.w, 26), (90, 140, 200))
        rect(c, WHITE, (b.x + 6, b.y - 8, 34, 14))
        # hylla med sauedrakta
        self.block(wd.SHELF11, (110, 70, 40))
        if not w.sheep:
            self.wool(905, 362, 40, 32)
            rect(c, (40, 35, 40), (935, 370, 16, 14))
        # bord med lys
        rect(c, (110, 70, 40), (225, 590, 80, 10))
        for x in (232, 290):
            rect(c, (110, 70, 40), (x, 600, 8, 50))
        rect(c, (240, 235, 215), (260, 566, 9, 24))
        self.flame(264, 567)
        self.photo(120, 440, 1.0)

    def wool(self, x, y, w, h):
        for i in range(4):
            for j in range(3):
                pygame.draw.circle(self.canvas, (240, 238, 232) if (i + j) % 2 else (222, 220, 214),
                                   (x + w * (i + .5) / 4, y + h * (j + .5) / 3), w * .19)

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
        if not w.costume:
            g = w.gift7
            if w.gift_ready:
                self.horns(g.x + 20, g.y, 26)
            self.glow(g.x + 20, g.y + 20, 70 + 10 * math.sin(self.t / 10), (90, 0, 90))
            rect(c, PURPLE, (g.x, g.y, g.w, g.h))
            if not self.classic:
                self.horns(g.x + 20, g.y, 26)

    def room10(self, w):
        self.canvas.fill(BLACK)
        e = w.satan
        if not self.classic:
            for i in range(9):          # flammer bak
                x, h = i * 150, 130 + 50 * math.sin(self.t / 18 + i * 1.7)
                pygame.draw.polygon(self.canvas, (45, 5, 10), [(x - 90, 700), (x + 90, 700), (x + 25 * math.sin(self.t / 14 + i), 700 - h)])
        self.block(wd.Box(0, 700, 1200, 100), PURPLE)
        self.block(wd.Box(0, 0, 30, 500), PURPLE)
        if not w.hole:
            self.block(wd.Box(1170, 0, 30, 700), PURPLE)
        else:
            self.block(wd.Box(1170, 0, 30, 470), PURPLE)
            for x, y in ((1150, 684), (1172, 672), (1128, 690)):
                pygame.draw.rect(self.canvas, PURPLE, (x, y, 24, 16))
            self.glow(1190, 610, 120 + 15 * math.sin(self.t / 10), (120, 30, 20))
        if not w.abducted:
            if e.health3 > 0:
                draw_satan(self.canvas, e)
            else:
                self.blit("pig_dead", e.x, e.y + 35)
        if 20 < w.dead_t < 240 and not w.peace:     # sjelen hans stiger opp og ut gjennom taket
            y = e.y + 60 - (w.dead_t - 20) * 3.2
            self.glow(e.x + 100, y + 50, 130, (20, 45, 150))
            self.dad(e.x + 50 + 12 * math.sin(self.t / 12), y, crown=False, blue=True)
        if w.helmet:
            self.dad_crown(w.helmet.x, w.helmet.y + 8, 60)
            self.glow(w.helmet.x + 30, w.helmet.y + 15, 80 + 10 * math.sin(self.t / 10), (90, 90, 60))
        for p in w.movers:
            self.block(p, PURPLE)
        if w.thief:
            self.butcher(wd.Butcher(w.thief.x, w.thief.y, 120, 160, facing=1 if w.dragging else -1))

    # ------------------------------------------------------------------ rekvisitter
    def horns(self, x, y, w):
        for d in (-1, 1):
            hx = x + d * w / 2
            pygame.draw.polygon(self.canvas, HORN, [(hx - 4, y), (hx + 4, y), (hx + d * 3, y - 12)])

    def dad_crown(self, x, y, w):
        """Den grå murkronen til Satan."""
        k, rect = w / 60, pygame.draw.rect
        rect(self.canvas, (100, 100, 100), (x, y + 8 * k, w, 12 * k))
        for i in range(5):
            rect(self.canvas, (140, 140, 140) if i == 2 else (75, 75, 75), (x + i * 13 * k, y + (0 if i == 2 else 3 * k), 8 * k, 9 * k))

    def dad(self, x, y, k=1.0, crown=True, tears=False, blue=False, beard=False):
        """Pappa i liten utgave, 100 x 115 ved k = 1."""
        tint = {(180, 0, 180): (35, 60, 160), (225, 0, 225): (60, 95, 220), PINK: (90, 130, 250), (190, 0, 190): (45, 75, 190)} if blue else {}
        r = lambda c, a, b, w, h: pygame.draw.rect(self.canvas, tint.get(c, c), (x + a * k, y + b * k, w * k, h * k))
        for lx in (8, 66):
            r((180, 0, 180), lx, 98, 26, 17)
        r((225, 0, 225), 0, 0, 100, 100)
        r(PINK, 25, 25, 50, 50)
        for ex in (32, 57):
            r(WHITE, ex, 32, 11, 15)
            r(BLACK, ex + 3, 38, 5, 6)
        r((190, 0, 190), 41, 50, 18, 16)
        r(BLACK, 45, 54, 4, 8)
        r(BLACK, 52, 54, 4, 8)
        r(BLACK, 38, 69, 24, 3)
        if beard:
            r((235, 235, 240), 28, 66, 44, 12)
            r((235, 235, 240), 34, 78, 32, 14)
            r(BLACK, 40, 69, 20, 3)
        if tears:
            for ty in (50, 60):
                r((60, 90, 230), 35, ty, 3, 6)
                r((60, 90, 230), 62, ty, 3, 6)
        if crown:
            self.dad_crown(x + 5 * k, y - 16 * k, 90 * k)

    # ------------------------------------------------------------------- Die Welt
    def welt(self, w):
        from pigfather import welt as wt
        z, c, rect, t = w.welt, self.canvas, pygame.draw.rect, self.t
        r = lambda col, x, y, ww, h: rect(c, col, (x, round(y * YK), ww, round((y + h) * YK) - round(y * YK)))
        c.fill((14, 18, 44))
        for y in range(0, 16):
            for x in range(y % 2, 24, 2):
                r((18, 23, 54), x * 50, y * 50, 50, 50)
        if z.room == 1:
            h = wt.HEAL
            r((190, 160, 40), h.x, h.y, h.w, h.h)
            r((225, 195, 70), h.x + 15, h.y + 15, h.w - 30, h.h - 30)
            self.glow(600, 400 * YK, 190 + 12 * math.sin(t / 20), (60, 50, 10))
        if z.room == 2:
            r((60, 60, 110), 550, 500, 100, 100)
        if z.room == 9:
            for i in range(5, 0, -1):
                pygame.draw.circle(c, (16 + 6 * (i % 2), 22 + 8 * (i % 2), 60 + 20 * (i % 2)), (600, 375), i * 62)
        for b in z.walls():
            r((116, 128, 176), b.x, b.y, b.w, b.h)
        for b in z.walls():                     # lys kant på toppen gjør dem til klosser
            r((150, 162, 208), b.x, b.y, b.w, min(8, b.h))
        if z.room == 8:
            self.text("DIE WELT", W / 2, 130, self.big, (200, 212, 255), centre=True)
            self.glow(1190, 400 * YK, 120, (80, 60, 20))
        door = (200, 160, 60)
        if z.room == 1 and not z.opened:
            r(door, 550, 0, 100, 50)
            r(BLACK, 592, 14, 16, 22)
        if z.room == 4 and not z.key4:
            r(door, 500, 600, 50, 150)
            r(BLACK, 517, 662, 16, 22)
        if z.room == 3 and not z.key9:
            r(door, 500, 600, 50, 100)
            r(BLACK, 517, 638, 16, 22)
        bob = 4 * math.sin(t / 10)
        for room, have, k in ((4, z.key4, wt.KEY4), (7, z.key9, wt.KEY9)):
            if z.room == room and not have:
                self.glow(k.x + 12, k.y * YK + 12 + bob, 60, (90, 70, 10))
                self.key(k.x, k.y * YK + bob)
        if z.room == 2 and not z.sword:
            s = wt.SWORD
            self.glow(s.x + 10, s.y * YK + 25, 70, (60, 70, 100))
            self.sword(s.x + 10, s.y * YK + 46 + bob, 0, -1)
        # de som følger etter deg, bakerst først
        for n in range(len(z.follow) - 1, -1, -1):
            i = 12 * (n + 1)
            if z.trail:
                x, y = z.trail[min(i, len(z.trail) - 1)]
                self.piglet(x, y * YK - (abs(4 * math.sin(t / 5 + n)) if z.moving else 0), .9)
        for b in z.pigs:
            if b.room == z.room and not b.awake:
                shake = 3 * math.sin(t * 2) if b.stun or b.kind == "dash" and 60 < b.t % 130 < 90 else 0
                self.piglet(b.x + shake, b.y * YK - 2, 1, 1 if z.me.x > b.x else -1, blue=True)
                for k in range(3 - b.hp):       # begynner å huske
                    rect(c, (255, 110, 255), (b.x + 4 + 10 * k, b.y * YK + 2, 8, 8))
        m = z.me
        if z.swing and z.face[1] < 0:
            self.sword(m.x + 18, m.y * YK + 8, *z.face)
        colour = WHITE if w.man.hit and t // 4 % 2 else PINK
        self.walk = self.walk + .35 if z.moving else 0
        self.figure(m.x, m.y * YK - 3, 36, 36, z.face[0] or (1 if t // 200 % 2 else -1), colour, w.man.devil, w.man.crown, True, w.sheep)
        if z.swing and z.face[1] >= 0:
            self.sword(m.x + 18 + 16 * z.face[0], m.y * YK + 18 + 12 * z.face[1], *z.face)
        if z.room == 9:
            self.blue_dad(w, z.boss)
            for o in z.orbs:
                self.glow(o[0], o[1] * YK, 34, (30, 60, 160))
                pygame.draw.circle(c, (140, 175, 255), (o[0], o[1] * YK), 9)
        r((20, 24, 50), 930, 8, 262, 36)
        self.piglet(940, 11, .75)
        self.text(f"{z.saved} / {wt.TOTAL}", 980, 15, self.small, WHITE)
        if z.sword:
            self.sword(1080, 38, 0, -1, .7)
        if z.key9 and not z.opened:
            self.key(1130, 15)

    def key(self, x, y):
        c = self.canvas
        pygame.draw.circle(c, (255, 210, 60), (x + 7, y + 11), 9)
        pygame.draw.circle(c, (40, 40, 70), (x + 7, y + 11), 4)
        pygame.draw.rect(c, (255, 210, 60), (x + 14, y + 8, 18, 6))
        pygame.draw.rect(c, (255, 210, 60), (x + 24, y + 13, 5, 6))

    def sword(self, x, y, fx, fy, k=1.0):
        c, px, py = self.canvas, -fy, fx
        at = lambda a, b: (x + (fx * a + px * b) * k, y + (fy * a + py * b) * k)
        pygame.draw.polygon(c, (225, 232, 255), [at(10, -5), at(40, -5), at(50, 0), at(40, 5), at(10, 5)])
        pygame.draw.polygon(c, (255, 205, 60), [at(7, -11), at(12, -11), at(12, 11), at(7, 11)])
        pygame.draw.polygon(c, (110, 70, 40), [at(-4, -3), at(7, -3), at(7, 3), at(-4, 3)])

    def blue_dad(self, w, b):
        c, x, y, t = self.canvas, b.x, b.y * YK, self.t
        old = w.fate == "mercy"
        if b.state == "wind":
            x += 4 * math.sin(t * 1.7)
            self.glow(x + 65, y + 60, 170, (50, 70, 200))
        self.dad(x, y - 12, 1.3, crown=False, tears=b.state == "lost", blue=b.state != "awake", beard=old)
        if b.state in ("walk", "wind", "dash", "dizzy"):
            for i in range(6):
                pygame.draw.rect(c, BLUE if i < b.hp else (50, 55, 80), (W / 2 - 156 + i * 53, 48, 46, 14))
            self.text("BESTEFAR?" if old else "PAPPA?", W / 2, 12, self.small, WHITE, centre=True)
        if b.state == "dizzy":
            for i in range(4):
                a = t / 9 + i * 1.57
                pygame.draw.circle(c, (255, 230, 90), (x + 65 + 60 * math.cos(a), y - 18 + 12 * math.sin(a)), 6)
        elif b.state == "lost":
            self.sign(["E  show him the photo"], 620, self.small)

    def photo(self, x, y, k):
        r = lambda c, a, b, w, h: pygame.draw.rect(self.canvas, c, (x + a * k, y + b * k, w * k, h * k))
        self.glow(x + 60 * k, y + 50 * k, 90 * k, (70, 60, 30))
        r((120, 80, 40), 0, 0, 120, 100)
        r((150, 205, 235), 7, 7, 106, 86)
        r((90, 170, 80), 7, 72, 106, 21)
        self.dad(x + 18 * k, y + 32 * k, .48 * k)
        self.piglet(x + 78 * k, y + 65 * k, .62 * k)

    def piglet(self, x, y, k=1.0, f=1, blue=False):
        """Liten rosa gris, 36 x 36 ved k = 1."""
        r = lambda c, a, b, w, h: pygame.draw.rect(self.canvas, c, (x + a * k, y + b * k, w * k, h * k))
        foot, skin = ((40, 65, 170), BLUE) if blue else ((190, 0, 190), (255, 110, 255))
        r(foot, 5, 30, 8, 6)
        r(foot, 23, 30, 8, 6)
        r(skin, 0, 2, 36, 29)
        o = 4 * f
        for ex in (9, 21):
            r(WHITE, ex + o, 9, 6, 8)
            r(BLACK, ex + o + 2, 12, 3, 4)
        r((150, 180, 255) if blue else PALE, 10 + o, 19, 16, 8)

    # ------------------------------------------------------- slakteriet, rom 12-14
    def slaughterhouse(self, w):
        c, r, rect = self.canvas, w.room, pygame.draw.rect
        c.fill((26, 16, 20))
        for y in range(0, 700, 50):             # murstein
            for x in range(-(y // 50 % 2) * 50, W, 100):
                rect(c, (36, 22, 27), (x + 2, y + 2, 96, 46))
        if r != 14:
            self.silhouette(w)
        if r != 13:
            for i, x in enumerate((180, 420, 780, 1040)):       # kjøttkroker
                sway = 0 if self.classic else 10 * math.sin(self.t / 40 + i)
                pygame.draw.line(c, (70, 70, 75), (x, 0), (x + sway, 130), 4)
                pygame.draw.arc(c, (120, 120, 125), (x + sway - 14, 122, 28, 34), 3.1, 6.3, 5)
        {12: self.room12, 13: self.room13, 14: self.room14, 15: self.room15, 16: self.room16}[r](w)
        for b in w.cracked.get(r, []) if r != 16 else []:
            self.block(b, (112, 100, 98))
            for y in range(40, 650, 120):
                pygame.draw.lines(c, (45, 38, 38), False, [(b.x + 6, y), (b.x + 24, y + 26), (b.x + 13, y + 48), (b.x + 36, y + 84)], 4)
        if r in wd.DOORS:
            on = r in w.done
            if r != 16:
                rect(c, (70, 70, 78), (1078, 622, 34, 28))
                pygame.draw.line(c, (200, 200, 205), (1095, 624), (1112 if on else 1078, 592), 6)
                pygame.draw.circle(c, (90, 230, 110) if on else (230, 60, 50), (1112 if on else 1078, 590), 8)
            if not on:
                self.gate(1150, 50)

    def gate(self, x, w):
        for i in range(0, int(w), 16):
            pygame.draw.rect(self.canvas, STEEL, (x + i, 0, 9, 650))
        for y in (150, 400, 610):
            pygame.draw.rect(self.canvas, (90, 90, 98), (x, y, w, 12))

    def silhouette(self, w):
        """Slakteren går forbi i bakgrunnen med fangsten sin."""
        p = (w.age + 200 * w.room) % 1000
        if p > 480 or self.classic:
            return
        x, y, dark, rect = -250 + p * 3.5, 330 + 5 * math.sin(self.t / 6), (52, 32, 38), pygame.draw.rect
        for a in ((0, 40, 84, 80), (22, 0, 42, 42), (16, 120, 22, 40), (50, 120, 22, 40), (-34, 60, 40, 12), (-150, 80, 118, 72)):
            rect(self.canvas, dark, (x + a[0], y + a[1], a[2], a[3]))

    def room12(self, w):
        c, rect = self.canvas, pygame.draw.rect
        self.text("THE SLAUGHTERHOUSE", W / 2 + 60, 190, self.big, (150, 40, 40), centre=True)
        self.block(wd.FLOOR, BRICK)
        for x in range(0, W, 46):               # blodspor
            rect(c, (120, 20, 25), (x + 7 * math.sin(x), 652, 30, 6))
        for room, x in wd.DOORS.items():
            done = room in w.done
            rect(c, (60, 44, 46), (x - 8, 500, 106, 150))
            rect(c, (14, 9, 12), (x, 508, 90, 142))
            self.icon(room, x + 45, 455)
            pygame.draw.circle(c, (90, 230, 110) if done else (120, 40, 40), (x + 45, 408), 11)
            if done:
                self.glow(x + 45, 408, 60, (20, 80, 30))
            if x - 10 < w.man.x < x + 90 - w.man.w + 10 and w.man.y > 590:
                rect(c, WHITE, (x + 25, 530, 40, 36))
                self.text("E", x + 34, 532)
        rect(c, (230, 225, 210), (90, 330, 150, 96))        # følgeseddel
        self.halo(165, 360, 18, (230, 225, 210))
        self.text("LEVERES OPP", 165, 392, self.tiny, (90, 20, 20), centre=True)
        if len(w.done) < 3:
            self.gate(1060, 45)
        for i, room in enumerate(wd.DOORS):
            pygame.draw.circle(c, (90, 230, 110) if room in w.done else (120, 40, 40), (1135, 450 + 40 * i), 11)

    def halo(self, x, y, r, inside):
        """Merket til Gud: står på alt kjøttet."""
        pygame.draw.circle(self.canvas, (255, 220, 40), (x, y), r)
        pygame.draw.circle(self.canvas, inside, (x, y), r * .6)

    def icon(self, room, x, y):
        c = self.canvas
        if room == 13:          # kvern
            pygame.draw.polygon(c, STEEL, [(x - 28, y - 20), (x + 28, y - 20), (x + 12, y + 18), (x - 12, y + 18)])
        elif room == 15:        # samlebånd
            pygame.draw.rect(c, STEEL, (x - 34, y, 68, 10))
            pygame.draw.polygon(c, (255, 200, 60), [(x + 20, y - 22), (x + 20, y - 6), (x - 20, y - 14)])
        else:
            self.piglet(x - 18, y - 22)

    def room13(self, w):
        c, rect = self.canvas, pygame.draw.rect
        self.block(wd.Box(0, 0, W, 500), (48, 34, 38))
        for x in range(0, W, 24):
            pygame.draw.polygon(c, (200, 200, 210), [(x, 499), (x + 24, 499), (x + 12, 522)])
        for x0, x1 in ((240, 370), (560, 690), (880, 1010)):
            rect(c, (200, 60, 10), (x0, 700, x1 - x0, 50))
            for x in range(x0, x1, 10):
                h = 6 + (0 if self.classic else 5 * math.sin(self.t / 10 + x / 17))
                rect(c, (255, 150, 30), (x, 700 - h, 10, h + 6))
            self.glow((x0 + x1) / 2, 710, 140, (110, 40, 0))
        for b in wd.FLOOR13:
            self.block(b, BRICK)
        for k in w.crushers:
            if k.h > 500:
                self.block(wd.Box(k.x, 500, k.w, k.h - 510), STEEL)
                for i in range(4):
                    x = k.x + i * k.w / 4
                    pygame.draw.polygon(c, (215, 215, 225), [(x, k.h - 12), (x + k.w / 4, k.h - 12), (x + k.w / 8, k.h)])
            rect(c, (190, 160, 30), (k.x - 4, 494, k.w + 8, 6))

    def room15(self, w):
        c, rect = self.canvas, pygame.draw.rect
        self.block(wd.FLOOR, BRICK)
        for x0, n in wd.BELTS15:
            rect(c, (55, 55, 62), (x0, 650, n, 26))
            shift = 0 if self.classic else self.t * wd.BELT_SPEED % 40
            for i in range(int(n // 40) + 1):
                x = x0 + n - (i * 40 + shift) % n
                pygame.draw.polygon(c, (225, 180, 50), [(min(x0 + n, x + 12), 653), (min(x0 + n, x + 12), 673), (max(x0, x - 6), 663)])
            fx = x0 + n + 20                    # vifte
            pygame.draw.circle(c, (70, 70, 78), (fx, 330), 46)
            for i in range(3):
                a = self.t / 4 + i * 2.1
                pygame.draw.line(c, (170, 170, 180), (fx, 330), (fx + 40 * math.cos(a), 330 + 40 * math.sin(a)), 9)
            for i in range(9 if not self.classic else 0):       # vindstriper
                x = x0 + n - (self.t * 11 + i * 97) % n
                rect(c, (70, 56, 62), (x, 230 + i * 45, min(46, x0 + n - x), 3))
        for k in w.crates:
            self.block(k, (150, 100, 55))
            pygame.draw.line(c, (95, 60, 30), (k.x + 5, k.y + 8), (k.x + 45, k.y + 44), 5)
            pygame.draw.line(c, (95, 60, 30), (k.x + 45, k.y + 8), (k.x + 5, k.y + 44), 5)
            self.halo(k.x + 25, k.y + 25, 14, (120, 78, 42))

    def room16(self, w):
        c, rect = self.canvas, pygame.draw.rect
        self.block(wd.FLOOR, BRICK)
        for b in wd.LEDGES16:
            self.block(b, (110, 78, 60))
        for k in w.cracked[16]:
            self.piglet(k.x + 12, k.y + 23 - abs(5 * math.sin(self.t / 9 + k.x)), f=1 if self.t // 50 % 2 else -1)
            for i in range(5):
                rect(c, STEEL, (k.x + i * 14, k.y, 5, 60))
            rect(c, STEEL, (k.x, k.y, 61, 6))
        for i in range(3 - len(w.cracked[16])):
            self.piglet(990 + 48 * i, 614 - abs(14 * math.sin(self.t / 7 + i)))
        for k in w.saws:
            self.saw(k.x + 22, k.y + 22)

    def lift(self, x, floor):
        rect = pygame.draw.rect
        rect(self.canvas, (70, 70, 78), (x, floor - 170, 95, 170))
        rect(self.canvas, (255, 225, 140), (x + 10, floor - 160, 75, 160))
        self.glow(x + 47, floor - 90, 130, (90, 70, 20))

    def saw(self, x, y):
        pts = []
        for i in range(20):
            a, r = i * math.tau / 20 + self.t / 5, 26 if i % 2 else 19
            pts.append((x + r * math.cos(a), y + r * math.sin(a)))
        pygame.draw.polygon(self.canvas, (205, 205, 215), pts)
        pygame.draw.circle(self.canvas, (110, 30, 30), (x, y), 7)

    def room14(self, w):
        c, rect = self.canvas, pygame.draw.rect
        self.block(wd.FLOOR, BRICK)
        for x in (0, 1170):
            self.block(wd.Box(x, 0, 30, 650), BRICK)
        rect(c, (60, 44, 46), (175, 385, 120, 14))      # hylle med pappa
        if w.finished and w.fate == "mercy":
            self.dad(880, 535, crown=False)
        elif w.fate == "mercy":
            self.dad(185, 285 + 2 * math.sin(self.t / 5), .85, crown=False, tears=True)
            for y in (305, 330, 355):
                rect(c, (190, 160, 110), (182, y, 92, 6))
        elif w.fate:
            self.blit("pig_dead", 120, 195)
        for i in range(3 if 16 in w.done else 0):       # grisene heier
            self.piglet(45 + 46 * i, 614 - abs((20 if w.butcher.state == "stuck" else 5) * math.sin(self.t / 6 + i)))
        if w.finished:                                  # heisen
            self.lift(1075, 650)
            y = 440 + 6 * math.sin(self.t / 12)
            pygame.draw.polygon(c, (255, 225, 140), [(1104, y + 18), (1140, y + 18), (1122, y - 8)])
        b = w.butcher
        self.butcher(b)
        if b.state != "dead":
            for i in range(5):
                rect(c, (200, 30, 30) if i < b.health else (60, 40, 40), (W / 2 - 150 + i * 62, 60, 54, 16))
            self.text("THE BUTCHER", W / 2, 25, self.small, WHITE, centre=True)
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

    # ---------------------------------------------------------------- hovedperson
    def pig(self, w, fx):
        m, c, rect = w.man, self.canvas, pygame.draw.rect
        colour = WHITE if m.hit and (self.classic or self.t // 4 % 2) else DARKRED if m.devil and self.classic else PINK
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
        x, y = m.x + m.w / 2 - ww / 2, m.y + m.h - h
        if m.jump and not m.grounded and not m.clipped:         # vinger når du er i lufta
            flap = 13 * math.sin(self.t / 2.2)
            for d in (-1, 1):
                rx = x + (2 if d < 0 else ww - 2)
                pygame.draw.polygon(c, (235, 235, 255), [(rx, y + 12), (rx, y + 24), (rx + d * 24, y + 10 - flap)])
        self.figure(x, y, ww, h, m.facing, colour, m.devil, m.crown, m.can_charge, w.sheep and not m.devil, torn=(5 - m.health) if w.room == 10 and w.kind == "patricide" else 0)

    def figure(self, x, y, ww, h, f, colour=PINK, suit=False, halo=False, helmet=False, sheep=False, torn=0):
        """Hovedpersonen. Drakta er hjemmelaget: trynet og halen er fortsatt rosa."""
        c, rect = self.canvas, pygame.draw.rect
        dark = lighter(colour, -70)
        body = (225, 223, 217) if sheep else SUIT if suit and colour != WHITE else colour
        shoe = lighter(body, -70)
        legs = 5
        for i, lx in enumerate((.12, .62)):         # bein
            lift = 3 * max(0, math.sin(self.walk * 1.6 + i * math.pi))
            rect(c, shoe, (x + ww * lx, y + h - legs - lift, ww * .26, legs))
        tail = x if f > 0 else x + ww
        pygame.draw.lines(c, dark, False, [(tail, y + h * .45), (tail - f * 5, y + h * .35 + 2 * math.sin(self.t / 5)),
                                           (tail - f * 3, y + h * .25), (tail - f * 8, y + h * .2)], 3)
        for ex in (x + 3, x + ww - 11):             # ører
            pygame.draw.polygon(c, dark, [(ex, y + 1), (ex + 8, y + 1), (ex + 4, y - 7)])
        rect(c, body, (x, y, ww, h - legs))
        cx = x + ww / 2 + f * 5
        if sheep:
            self.wool(x - 3, y - 2, ww + 6, h)
        for i in range(torn if suit else 0):        # rifter i drakta
            rect(c, colour, (x + (5, 24, 2, 28)[i % 4], y + (24, 2, 8, 18)[i % 4], 9, 7))
        if suit or sheep:
            rect(c, colour, (cx - 14, y + 6, 27, h * .52 + 8))       # hull til fjeset
        blink = self.t % 210 < 6
        for d in (-8, 5):
            if blink:
                rect(c, BLACK, (cx + d, y + 13, 5, 2))
            else:
                rect(c, WHITE, (cx + d - 1, y + 9, 7, 8))
                rect(c, BLACK, (cx + d + (3 if f > 0 else 0), y + 11, 3, 5))
        sn = pygame.Rect(cx - 8 + f * 2, y + h * .52, 17, 10)
        rect(c, PALE, sn)
        rect(c, dark, (sn.x + 4, sn.y + 3, 3, 4))
        rect(c, dark, (sn.x + 10, sn.y + 3, 3, 4))
        top = y
        if helmet:
            self.dad_crown(x + ww / 2 - 17, y - 11, 34)
            top -= 9
        if suit:                                    # hårbøyle med horn
            rect(c, (40, 10, 15), (x + 2, top - 2, ww - 4, 4))
            self.horns(x + ww / 2, top, 22)
            top -= 6
        if halo:
            self.blit("crown", x + ww / 2 - 26, top - H * .05)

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
        elif r == 7 and w.costume:
            self.sign(["You can now enter", "where only devils", "are meant to be"], 240, self.font)
        elif r == 7 and w.gift_ready:
            near = abs(m.x - w.gift7.x) < 50 and m.y < wd.L7
            self.sign(["Devil costume", "The zipper is broken. It will not come off."] + (["E  put it on"] if near else []), 250, self.small)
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
        if r == 11 and w.at_hatch:
            self.sign(["E  open the hatch"], 230, self.small)
        elif r == 11 and m.y > 500:
            for x0, x1, t in wd.NOTES11:
                if x0 < m.x + m.w / 2 < x1:
                    self.sign([t], 230, self.small)
        elif r == 6 and w.god_wait == 0:
            self.sign(["E  leave"], 150, self.small)
        elif r == 17 and w.boss.state == "sit" and not w.talk:
            self.sign(["SPACE or SHIFT"], 150, self.small)
        elif r == 28 and not w.talk:
            self.sign(["WASD  move"], 600, self.small)
        elif r == 22 and w.welt.sword and w.welt.saved == 0:
            self.sign(["SPACE  swing.  Wake them up!"], 690, self.small)
        if r == 10 and w.abducted and m.can_charge:
            self.sign(["SHIFT to charge"], 330, self.font)
        elif r == 12 and w.cracked[12]:
            self.sign(["SHIFT to charge", "Pigs go through walls"], 290, self.font)

    # --------------------------------------------------------------------- slutter
    def ending(self, screen, name, fate, title, lines, seconds, more):
        c, rect = self.canvas, pygame.draw.rect
        c.fill((12, 9, 16))
        if name == "satan" and fate == "hitman":
            self.blit("bg6", 0, -190)
            rect(c, (245, 245, 250), (478, 340, 74, 8))
            for i in range(3):
                pygame.draw.lines(c, (190, 50, 50), False, [(486 + 20 * i, 338), (492 + 20 * i, 331), (498 + 20 * i, 338)], 6)
            self.figure(400, 330, 38, 38, 1, halo=True, helmet=True)
            pygame.draw.circle(c, (255, 205, 50), (419, 366), 8)
        elif name in ("satan", "duo"):
            self.blit("bg1", 0, -160)
            self.block(wd.Box(0, 380, W, 40), (70, 45, 30))
            if name == "duo":
                self.dad(560, 265)
                self.figure(690, 342, 38, 38, -1)
            else:
                self.veil((8, 10, 60), 170)
                self.figure(540, 342, 38, 38, 1, suit=True, halo=True, helmet=True)
                if fate == "patricide":
                    self.photo(660, 280, .9)
                else:
                    rect(c, (110, 110, 120), (660, 300, 60, 80))
                    self.text("?", 678, 318, self.font, (50, 50, 60))
                self.glow(640, 90, 150, (20, 45, 150))
                self.dad(615, 50, .5, crown=False, blue=True)
        elif name == "father":
            rect(c, (60, 165, 235), (0, 0, W, 400))
            for i in range(14):
                pygame.draw.circle(c, WHITE, (i * 95, 395 + 12 * math.sin(i * 2)), 62)
            rect(c, (70, 70, 75), (505, 60, 190, 290))      # tronen
            rect(c, (95, 95, 102), (522, 76, 156, 180))
            rect(c, (70, 70, 75), (470, 225, 260, 125))
            self.dad(545, 125, 1.1)
            self.figure(760, 312, 38, 38, -1)
            for i in range(14):
                x = 40 + 58 * i if i < 7 else 830 + 50 * (i - 7)
                self.piglet(x, 305 - abs(26 * math.sin(self.t / 8 + i * 1.3)), f=1 if i < 7 else -1)
        else:                                   # glemt: du er blå selv nå
            c.fill((14, 18, 44))
            rect(c, (116, 128, 176), (0, 330, W, 70))
            rect(c, (150, 162, 208), (0, 330, W, 8))
            for i, x in enumerate((180, 340, 560, 820, 1000)):
                if i == 2:
                    self.glow(x + 18, 310, 120, (40, 60, 160))
                self.piglet(x, 294, blue=True, f=1 if i % 2 else -1)
            self.blit("crown", 552, 262)
        rect(c, (12, 9, 16), (0, 400, W, 350))
        self.text(title, W / 2, 425, self.big, (255, 90, 255), centre=True)
        for i, t in enumerate(lines):
            self.text(t, W / 2, 515 + 34 * i, self.small, WHITE, centre=True)
        self.text(f"{seconds} s", W / 2, 655, self.small, (255, 220, 120), centre=True)
        if self.t % 60 < 42:
            self.text("ENTER: gå videre på overflaten     ESC: meny" if more else "ENTER: meny", W / 2, 700, self.small, (180, 180, 180), centre=True)
        screen.blit(c, (0, 0))
