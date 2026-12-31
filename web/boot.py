"""Kobler App til nettleseren. play.js kaller frame() 60 ganger i sekundet."""
import json
import pygame_web as pg
from pigfather import records
from pigfather.app import App, read_keys

app = App()


def key(code, down):
    if down:
        if code not in pg.pressed:
            pg.pressed.add(code)
            app.key(code)
            if app.scene == "menu" and code == pg.K_ESCAPE:
                return                    # det er ikke noe vindu å lukke her
    else:
        pg.pressed.discard(code)


def blur():
    pg.pressed.clear()
    if app.scene == "play" and not app.w.finished:
        app.scene = "pause"


def frame(steps):
    for _ in range(steps):
        app.update(read_keys())
    app.draw()
    out = json.dumps(pg.OPS)
    pg.OPS.clear()
    return out


def saved():
    return records.FILE.read_text() if records.FILE.exists() else ""


def status():
    return json.dumps([app.scene, app.w.room, app.w.man.x, app.w.man.y, app.w.man.health])
