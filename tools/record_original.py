"""Kjører originalen med tilfeldige, faste taster og lagrer hva som skjer.

    python tools/record_original.py <mappe med gammelt Pig_Father-repo>

Skriver tests/golden.json. Trengs bare hvis scenarioene endres.
"""
import json, os, shutil, sys, tempfile
from pathlib import Path
os.environ["SDL_VIDEODRIVER"] = os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tests.scenarios import SCENARIOS, keys

class Done(Exception):
    pass

def main(repo):
    repo = Path(repo)
    tmp = Path(tempfile.mkdtemp())
    for f in (repo / "sprites").iterdir():
        shutil.copy(f, tmp / f.name)
    shutil.copy(tmp / "jumpBord_2.png", tmp / "jumpbord_2.png")
    src = (repo / "src/varriant2.py").read_text(encoding="utf-8")
    src = src.replace(r'os.chdir(r"C:\VScode\metroidvania")', f"os.chdir({str(tmp)!r})")
    code = compile(src, "varriant2.py", "exec")
    K = pygame
    out = {}
    for s in SCENARIOS:
        ns, trace, frame = {"__name__": "orig"}, [], [-1]
        seq = keys(s)

        class Clock:
            def tick(self, fps):
                frame[0] += 1
                m, e = ns["man"], ns["enemy"]
                if frame[0] == 0:
                    ns["room"] = s["room"]
                    m.x, m.y = s["x"], s["y"]
                    m.jump, m.djevel, ns["krone"].isKrone = s["jump"], s["devil"], s["crown"]
                    m.right = True      # originalen krasjer hvis du skyter før du har gått
                    if s.get("weak"):
                        e.health1 = e.health2 = 0
                    return
                bits = sum(1 << i for i, k in enumerate(("kode1", "kode2", "kode3", "kode4", "kode5")) if ns[k])
                trace.append([ns["room"], round(m.x, 4), round(m.y, 4), m.health, int(m.djevel), bits.bit_count(),
                              round(e.x, 4), e.health1, e.health2, e.health3, ns["hindring3"].health,
                              ns["hindring7"].health, ns["hindring7_2"].health])
                if frame[0] >= len(seq) or ns["game2"] or m.health < 1:
                    raise Done

        def pressed():
            i = seq[frame[0]]
            return {K.K_a: i.left, K.K_d: i.right, K.K_w: i.jump, K.K_SPACE: i.shoot, K.K_e: i.use}
        pygame.time.Clock, pygame.key.get_pressed = Clock, pressed
        try:
            exec(code, ns)
        except Done:
            pass
        except ValueError as err:       # originalen fjerner av og til samme skudd to ganger
            print("  originalen krasjet:", err)
        out[s["name"]] = trace[::s.get("every", 5)] + [trace[-1]]
        print(s["name"], len(trace), "bilder, rom", sorted({t[0] for t in trace}), "liv", trace[-1][3])
    (ROOT / "tests/golden.json").write_text(json.dumps(out, separators=(",", ":")))

if __name__ == "__main__":
    main(sys.argv[1])
