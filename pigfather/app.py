"""Vindu, meny, pause og hovedløkke."""
import copy
import math
import pygame
from pigfather import records
from pigfather.audio import Audio, song_for
from pigfather.fx import Fx
from pigfather.render import Renderer
from pigfather.world import World, Input, W, H

# tittel og tekst for hver slutt
ENDINGS = {
    "runaway": ("RØMLINGEN", ["Du flyr fra alt sammen, gjennom døra helt øverst.",
                              "Et sted under deg venter noen fortsatt på at du skal komme hjem."]),
    "hitman": ("GUDS LEIEMORDER", ["Gud gir deg en medalje. Så spiser han frokost.",
                                   "Den døde kjente deg igjen. Hva var det med det bildet?"]),
    "standard": ("SATAN ER DØD", ["Satan er død, og slakteren også.",
                                  "Men hvem var det egentlig som bestilte alt kjøttet?"]),
    "patricide": ("FADERMORDEREN", ["Du visste hvem han var. Han visste ikke hvem du var.",
                                    "Kanskje finnes det en vei tilbake for ham, bak døra helt øverst."]),
    "mercy": ("HJEM", ["Pappa er hjemme, og det er nok for deg.",
                       "I morgen får en annen gris glorie."]),
    "home": ("LABYRINTEN", ["Et sted bak døra går faren din rundt og leter etter deg.", "Fortsettes i del 2."]),
    "father": ("PIG FATHER", ["Gud falt gjennom sitt eget hull, rett ned i kvernen.",
                              "Nå er himmelen åpen for alle griser."]),
}


def read_keys():
    k = pygame.key.get_pressed()
    return Input(left=k[pygame.K_a] or k[pygame.K_LEFT], right=k[pygame.K_d] or k[pygame.K_RIGHT],
                 jump=k[pygame.K_w] or k[pygame.K_UP], shoot=k[pygame.K_SPACE], use=k[pygame.K_e],
                 charge=k[pygame.K_LSHIFT] or k[pygame.K_RSHIFT], costume=k[pygame.K_q])


class App:
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 2, 512)
        pygame.init()
        self.screen = pygame.display.set_mode((W, H), pygame.SCALED | pygame.RESIZABLE)
        pygame.display.set_caption("Pig Father 2")
        self.r, self.audio = Renderer(), Audio()
        self.best = records.load()
        self.new_game()
        self.scene = "menu"

    def new_game(self):
        self.w, self.fx, self.scene = World(), Fx(), "play"
        self.tapped = False
        self.checkpoint = copy.deepcopy(self.w)

    def retry(self):
        """Tilbake til da du kom inn i rommet, med fullt liv. Klokka fortsetter."""
        ticks, total, deaths = self.w.ticks, self.w.total, self.w.deaths + 1
        self.w = copy.deepcopy(self.checkpoint)
        self.w.ticks, self.w.total, self.w.deaths = ticks, total, deaths
        m = self.w.man
        m.health, m.hit, m.cooldown, m.bounce = 5, False, 0, False
        self.w.bullets.clear()
        self.fx, self.scene = Fx(), "play"

    def key(self, k):
        if k == pygame.K_m:
            self.audio.toggle()
        elif k == pygame.K_F1:
            self.r.classic = not self.r.classic
        elif k == pygame.K_F11:
            pygame.display.toggle_fullscreen()
        elif self.scene == "menu":
            if k in (pygame.K_RETURN, pygame.K_SPACE):
                self.new_game()
            elif k == pygame.K_ESCAPE:
                return False
        elif self.scene == "dead":
            if k in (pygame.K_RETURN, pygame.K_r):
                self.retry()
            elif k == pygame.K_ESCAPE:
                self.scene = "menu"
        elif self.scene == "ending":
            if k == pygame.K_RETURN and self.more():
                self.w.ending, self.scene = "", "play"
            elif k in (pygame.K_RETURN, pygame.K_ESCAPE):
                self.scene = "menu"
        elif self.scene == "pause":
            if k == pygame.K_ESCAPE:
                self.scene = "play"
            elif k == pygame.K_q:
                self.scene = "menu"
        elif k == pygame.K_ESCAPE:
            self.scene = "pause"
        elif k == pygame.K_q:
            self.tapped = True              # også trykk som er kortere enn ett bilde
        return True

    def more(self):
        """Etter disse sluttene kan du gå videre og finne resten av sannheten."""
        return self.w.ending in ("hitman", "standard", "patricide")

    def update(self, inp):
        w = self.w
        if self.scene == "play":
            inp.costume = inp.costume or self.tapped
            self.tapped = False
            w.step(inp)
            for name, _, _ in w.events:
                self.audio.play(name)
                if name == "room":
                    self.checkpoint = copy.deepcopy(w)
                elif name == "satan_dead":
                    records.save(w.seconds, w.deaths)
                    self.best = records.load()
                elif name == "ending":
                    records.save_ending(w.ending, w.total // 60)
                    self.best = records.load()
                    self.scene = "ending"
                elif name == "dead":
                    self.scene = "dead"
            self.fx.handle(w.events, w)
            self.audio.music(song_for(w))
        elif self.scene == "menu":
            self.audio.music("farm")
        if self.scene != "pause":
            self.fx.step(w)

    def draw(self):
        r = self.r
        if self.scene == "menu":
            self.draw_menu()
            return
        if self.scene == "ending":
            r.t = self.fx.t
            r.ending(self.screen, self.w.ending, *ENDINGS[self.w.ending], self.w.total // 60, self.more())
            return
        r.draw(self.screen, self.w, self.fx)
        if self.scene in ("pause", "dead"):
            veil = pygame.Surface((W, H))
            veil.set_alpha(150)
            self.screen.blit(veil, (0, 0))
            dead = self.scene == "dead"
            self.line("YOU DIED" if dead else "PAUSED", 250, r.big, (230, 30, 30) if dead else (255, 255, 255))
            self.line("ENTER to try the room again" if dead else "ESC to continue", 360)
            self.line("ESC for the menu" if dead else "Q for the menu", 410)

    def line(self, s, y, font=None, colour=(255, 255, 255)):
        t = (font or self.r.font).render(s, True, colour)
        self.screen.blit(t, (W / 2 - t.get_width() / 2, y))

    def draw_menu(self):
        r, t = self.r, self.fx.t
        self.screen.blit(r.img["bg1"], (0, 0))
        self.screen.blit(r.img["floor1"], (0, H * .865))
        veil = pygame.Surface((W, H))
        veil.set_alpha(110)
        self.screen.blit(veil, (0, 0))
        y = 190 + 6 * math.sin(t / 25)
        for d, col in ((5, (60, 0, 60)), (0, (255, 60, 255))):
            self.line("PIG FATHER 2", y + d, r.big, col)
        crown = pygame.transform.scale_by(r.img["crown"], 2)
        self.screen.blit(crown, (W / 2 - crown.get_width() / 2, y - 80))
        if t % 60 < 42:
            self.line("ENTER to play", 330)
        self.line("A D  move     W  jump     SPACE  shoot     E  use     SHIFT  charge", 450, r.small)
        self.line("Q  costume     ESC  pause     M  sound     F1  2019 graphics     F11  fullscreen", 490, r.small)
        mine = self.best.get("satan")
        found = self.best.get("endings", {})
        self.line(f"Endings  {len(found)} / {len(ENDINGS)}", 610, r.small)
        self.line(f"Killing Satan:  {records.RECORD_2019} s in 2019     {f'{mine} s now' if mine else 'no record here yet'}", 570, r.small, (255, 220, 120))
        names = [f"{t.capitalize()} {found[n]} s" if n in found else "? ? ?" for n, (t, _) in ENDINGS.items()]
        for i, part in enumerate((names[:4], names[4:])):
            self.line("      ".join(part), 645 + 34 * i, r.small, (220, 190, 230))

    def run(self):
        clock, running = pygame.time.Clock(), True
        while running:
            for e in pygame.event.get():
                if e.type == pygame.QUIT or e.type == pygame.KEYDOWN and not self.key(e.key):
                    running = False
            self.update(read_keys())
            self.draw()
            pygame.display.flip()
            clock.tick(60)
        pygame.quit()
