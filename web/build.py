"""Setter sammen nettversjonen: python web/build.py <mappe med npm-pakken pyodide> <ut>

Krever ffmpeg og pygame-ce (for fonten).
"""
import json, shutil, subprocess, sys, zipfile
from pathlib import Path
import pygame
# Modulene i standardbiblioteket som spillet og pyodide bruker. De sendes som ren tekst, for
# siden får ikke dele zip-filer med alle. play.js lager zip-fila Python vil ha.
PACKAGES = """asyncio collections compression concurrent encodings importlib json logging pathlib
re string sysconfig zipfile _pyodide pyodide""".split()
MODULES = """__future__ _collections_abc _colorize _opcode_metadata _py_warnings _sitebuiltins _ssl _weakrefset abc
annotationlib ast base64 bisect bz2 codecs codeop contextlib contextvars copy copyreg dataclasses dis
enum fnmatch functools genericpath glob heapq inspect io keyword linecache locale lzma ntpath opcode
operator os posixpath random reprlib selectors shutil signal site socket ssl stat struct subprocess
tempfile textwrap threading token tokenize traceback types typing warnings weakref zipimport""".split()

ROOT = Path(__file__).resolve().parent.parent
PY, OUT = Path(sys.argv[1]), Path(sys.argv[2])
shutil.rmtree(OUT, ignore_errors=True)
for d in ("py", "snd"):
    (OUT / d).mkdir(parents=True)
shutil.copytree(ROOT / "assets/img", OUT / "img")
for f in ("index.html", "play.js"):
    shutil.copy(ROOT / "web" / f, OUT / f)
for f in ("pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "pyodide-lock.json"):
    shutil.copy(PY / f, OUT / "py" / f)
shutil.copy(Path(pygame.__file__).parent / "freesansbold.ttf", OUT / "font.ttf")
for f in (ROOT / "assets/snd").iterdir():
    if f.suffix == ".ogg":              # Safari spiller ikke alltid ogg
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, "-q:a", "4", OUT / f"snd/{f.stem}.mp3"], check=True)
    else:
        shutil.copy(f, OUT / "snd" / f.name)
python = {f"pigfather/{p.name}": p.read_text() for p in (ROOT / "pigfather").glob("*.py")}
python |= {p: (ROOT / "web" / p).read_text() for p in ("pygame_web.py", "boot.py")}
with zipfile.ZipFile(PY / "python_stdlib.zip") as z:
    stdlib = {n: z.read(n).decode() for n in z.namelist() if n.endswith(".py")
              and (n.split("/")[0] in PACKAGES or n[:-3] in MODULES or n.startswith("_sysconfigdata"))}
(OUT / "py/stdlib.json").write_text(json.dumps(stdlib))
(OUT / "game.json").write_text(json.dumps({
    "python": python,
    "images": sorted(p.name for p in (OUT / "img").iterdir()),
    "sounds": sorted(p.name for p in (OUT / "snd").iterdir())}))
print(sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file()) // 1000, "kB")
