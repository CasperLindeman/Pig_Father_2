"""Rekorder, lagret i hjemmemappa."""
import json
from pathlib import Path

FILE = Path.home() / ".pig_father_2.json"
RECORD_2019 = 88


def load():
    try:
        return json.loads(FILE.read_text())
    except (OSError, ValueError):
        return {}


def _write(r):
    try:
        FILE.write_text(json.dumps(r))
    except OSError as err:
        print("Fikk ikke lagret rekorden:", err)


def save(seconds, deaths):
    """Bare runder uten å dø teller som rekord, for i 2019 sluttet spillet når du døde."""
    r = load()
    key = "satan" if deaths == 0 else "satan_with_deaths"
    if seconds < r.get(key, 10 ** 9):
        r[key] = seconds
        _write(r)


def save_ending(name, seconds):
    """Beste tid for hver slutt."""
    r = load()
    found = r.setdefault("endings", {})
    if seconds < found.get(name, 10 ** 9):
        found[name] = seconds
        _write(r)
