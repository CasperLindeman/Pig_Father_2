"""Rom 1-10 skal oppføre seg som originalen fra 2019."""
import json
import unittest
from pathlib import Path
from pigfather.world import World
from tests.scenarios import SCENARIOS, keys

GOLDEN = json.loads((Path(__file__).parent / "golden.json").read_text())


def state(w):
    m, e = w.man, w.satan
    return [w.room, round(m.x, 4), round(m.y, 4), m.health, int(m.devil), w.code, round(e.x, 4),
            e.health1, e.health2, e.health3, w.wall3.health, w.rope7.health, w.rope7b.health]


def run(s):
    w = World(room=s["room"], rules_2019=True)
    m = w.man
    m.x, m.y, m.jump, m.devil, m.crown = s["x"], s["y"], s["jump"], s["devil"], s["crown"]
    if s.get("weak"):
        w.satan.health1 = w.satan.health2 = 0
    trace = []
    for i in keys(s):
        w.step(i)
        trace.append(state(w))
        if m.health < 1 or w.door2:
            break
    return trace


class Original(unittest.TestCase):
    def test_same_as_original(self):
        for s in SCENARIOS:
            with self.subTest(s["name"]):
                gold, mine = GOLDEN[s["name"]], run(s)
                every = s.get("every", 5)
                for i, g in enumerate(gold[:-1]):
                    if g[0] == 11:          # det hemmelige rommet er bygget om
                        break
                    self.assertLess(i * every, len(mine), "stoppet for tidlig")
                    now, prev = mine[i * every], mine[max(0, i * every - 1)]
                    self.assertEqual(now[:4] + now[5:7], g[:4] + g[5:7], f"bilde {i * every}")
                    # Originalen hoppet over et skudd i ett bilde når et annet traff. Det er
                    # rettet her, så treff kan komme ett bilde tidligere enn i 2019.
                    for a, b, c in zip(now[4:5] + now[7:], prev[4:5] + prev[7:], g[4:5] + g[7:]):
                        self.assertIn(c, (a, b), f"bilde {i * every}")


if __name__ == "__main__":
    unittest.main()
