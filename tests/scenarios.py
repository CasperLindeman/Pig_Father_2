"""Faste scenarioer som kjøres i både originalen og den nye versjonen."""
import random
from pigfather.world import Input, World

START = {1: (450, 600), 2: (1100, 600), 3: (60, 600), 4: (75, 450), 5: (600, 450), 6: (600, 520),
         7: (900, 650), 8: (60, 650), 9: (600, 100), 10: (50, 600), 11: (1100, 400)}
SCENARIOS = []
for _room, (_x, _y) in START.items():
    for _seed in range(4):
        SCENARIOS.append(dict(name=f"room{_room}-{_seed}", room=_room, x=_x, y=_y, seed=_seed, n=900,
                              jump=_seed > 0, crown=_seed > 0, devil=_seed > 1, weak=_seed == 3))
# boten løser alt i del 1 fram til Satan
SCENARIOS.append(dict(name="part1", room=1, x=450, y=611.25, jump=False, crown=False, devil=False, plan="part1"))
# snarveien til del 2: sveve med W inne, over muren i rom 3
SCENARIOS.append(dict(name="hover", room=2, x=940, y=125, jump=True, crown=False, devil=False, plan="hover"))
# Satan uten krone: hopp på hodet til han dør
SCENARIOS.append(dict(name="stomp", room=10, x=400, y=100, jump=True, crown=True, devil=True, weak=True, plan="stomp"))


def keys(s):
    if "plan" in s:
        from tests.bot import Bot
        bot = Bot(World(rules_2019=True))
        if s["plan"] == "part1":
            return bot.part1()
        m = bot.w.man
        bot.w.room, m.x, m.y, m.jump = s["room"], s["x"], s["y"], True
        if s["plan"] == "stomp":
            e = bot.w.satan
            e.health1 = e.health2 = 0
            bot.until(lambda w: e.health3 <= 0, bot.stomp, 9000)
            for _ in range(200):        # liket kan man fortsatt sprette på
                bot.do(left=True)
            return bot.log
        bot.go(lambda w: w.room == 3, -1, lambda w: True)
        bot.go(lambda w: w.door2, 1, lambda w: True)
        return bot.log
    n = s["n"]
    rnd, out, cur = random.Random(s["seed"] * 100 + s["room"]), [], Input()
    while len(out) < n:
        d = rnd.random()
        cur = Input(left=d < 0.4, right=d >= 0.45, jump=rnd.random() < 0.55,
                    shoot=rnd.random() < 0.6, use=rnd.random() < 0.4)
        out += [cur] * rnd.randint(5, 90)
    return out[:n]
