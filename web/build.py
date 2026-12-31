"""Setter sammen nettversjonen: python web/build.py <mappe med npm-pakken pyodide> <ut>

Krever ffmpeg og pygame-ce (for fonten).
"""
import json, shutil, subprocess, sys
from pathlib import Path
import pygame
ROOT = Path(__file__).resolve().parent.parent
PY, OUT = Path(sys.argv[1]), Path(sys.argv[2])
shutil.rmtree(OUT, ignore_errors=True)
for d in ("py", "snd"):
    (OUT / d).mkdir(parents=True)
shutil.copytree(ROOT / "assets/img", OUT / "img")
for f in ("index.html", "play.js"):
    shutil.copy(ROOT / "web" / f, OUT / f)
for f in ("pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"):
    shutil.copy(PY / f, OUT / "py" / f)
shutil.copy(Path(pygame.__file__).parent / "freesansbold.ttf", OUT / "font.ttf")
for f in (ROOT / "assets/snd").iterdir():
    if f.suffix == ".ogg":              # Safari spiller ikke alltid ogg
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, "-q:a", "4", OUT / f"snd/{f.stem}.mp3"], check=True)
    else:
        shutil.copy(f, OUT / "snd" / f.name)
python = {f"pigfather/{p.name}": p.read_text() for p in (ROOT / "pigfather").glob("*.py")}
python |= {p: (ROOT / "web" / p).read_text() for p in ("pygame_web.py", "boot.py")}
(OUT / "game.json").write_text(json.dumps({
    "stdlib": "python_stdlib.zip", "python": python,
    "images": sorted(p.name for p in (OUT / "img").iterdir()),
    "sounds": sorted(p.name for p in (OUT / "snd").iterdir())}))
print(sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file()) // 1000, "kB")
