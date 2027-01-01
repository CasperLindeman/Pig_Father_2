"""Lyd. Spillet virker også uten lydkort."""
from pathlib import Path
import pygame

SND = Path(__file__).resolve().parent.parent / "assets/snd"
NAMES = {"wall_break": "smash", "crush": "land", "satan_hit": "wall_hit", "stomp": "oink", "butcher_hit": "smash",
         "satan_dead": "big_death", "butcher_dead": "big_death", "windup": "oink", "room": "door", "door2": "solved", "costume": "throw",
         "free": "oink", "bolt": "shoot", "sheep": "oink", "swing": "throw", "wake": "oink", "ending": "solved"}
VOLUME = {"land": .35, "jump": .45, "door": .4, "torch": .8}


class Audio:
    def __init__(self):
        self.muted, self.song, self.sounds = False, None, {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            for f in SND.glob("*.wav"):
                self.sounds[f.stem] = pygame.mixer.Sound(f)
                self.sounds[f.stem].set_volume(.7 * VOLUME.get(f.stem, .7))
        except pygame.error as err:
            print("Ingen lyd:", err)
            self.sounds = {}
        self.ok = bool(self.sounds)

    def play(self, name):
        s = self.sounds.get(NAMES.get(name, name))
        if s and not self.muted:
            s.play()

    def music(self, song):
        if self.ok and song != self.song:
            self.song = song
            if song:
                pygame.mixer.music.load(SND / f"{song}.ogg")
                pygame.mixer.music.set_volume(0 if self.muted else .4)
                pygame.mixer.music.play(-1, fade_ms=400)
            else:
                pygame.mixer.music.fadeout(400)

    def toggle(self):
        self.muted = not self.muted
        if self.ok:
            pygame.mixer.music.set_volume(0 if self.muted else .4)


def song_for(world):
    r = world.room
    if r == 10:
        return "satan" if world.satan.health3 > 0 and not world.peace else "dark"
    if world.ending:
        return "farm" if world.ending in ("duo", "father") else "heaven"
    if world.night and r < 6:
        return "dark"
    if r == 29 and world.welt.boss.state in ("walk", "wind", "dash", "dizzy"):
        return "butcher"
    if r >= 20:
        return "welt"
    if r == 17:
        return "heaven" if world.boss.state == "sit" else "god"
    if r == 14:
        return "heaven" if world.finished else "butcher"
    return {1: "farm", 3: "farm", 4: "farm", 6: "heaven", 9: "heaven", 11: "home"}.get(r, "dark")
