"""Lager alle lyder og all musikk fra bunnen av. Krever bare Python og ffmpeg.

    python tools/make_sounds.py
"""
import array, math, random, subprocess, tempfile, wave
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "assets/snd"
R = 22050
rnd = random.Random(1)


def save(name, s, ogg=False):
    peak = max(1e-9, max(map(abs, s)))
    pcm = array.array("h", (int(v / peak * 26000) for v in s)).tobytes()
    path = Path(tempfile.mkdtemp()) / "x.wav" if ogg else OUT / f"{name}.wav"
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, R, 0, "NONE", ""))
        w.writeframes(pcm)
    if ogg:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-q:a", "3", OUT / f"{name}.ogg"], check=True)


def tone(f0, f1, dur, kind="square", vol=1.0, decay=4.0, vib=0.0):
    out, ph = [], 0.0
    n = int(R * dur)
    for i in range(n):
        t = i / n
        f = f0 * (f1 / f0) ** t * (1 + vib * math.sin(2 * math.pi * 28 * i / R))
        ph = (ph + f / R) % 1
        v = {"square": 1 if ph < .5 else -1, "saw": 2 * ph - 1, "tri": 4 * abs(ph - .5) - 1,
             "sine": math.sin(2 * math.pi * ph)}[kind]
        out.append(v * vol * math.exp(-decay * t) * min(1, i / 40, (n - i) / 60))
    return out


def noise(dur, vol=1.0, decay=5.0, smooth=0.0):
    out, v, n = [], 0.0, int(R * dur)
    for i in range(n):
        v = smooth * v + (1 - smooth) * rnd.uniform(-1, 1)
        out.append(v * vol * math.exp(-decay * i / n) * min(1, (n - i) / 60))
    return out


def mix(*parts):
    """parts: (start i sekunder, lyd)"""
    out = [0.0] * max(int(t * R) + len(s) for t, s in parts)
    for t, s in parts:
        o = int(t * R)
        for i, v in enumerate(s):
            out[o + i] += v
    return out


def seq(notes, step, **k):
    return mix(*[(i * step, tone(f, f, step * 2.2, **k)) for i, f in enumerate(notes)])


def effects():
    save("jump", tone(260, 620, .16, vol=.5))
    save("land", noise(.09, 1, 6, .85))
    save("shoot", mix((0, tone(900, 180, .2, "saw")), (0, noise(.08, .4))))
    save("wall_hit", mix((0, noise(.14, 1, 6, .5)), (0, tone(160, 80, .14))))
    save("smash", mix((0, noise(.5, 1.2, 5, .7)), (0, tone(120, 35, .4, "tri", 1.2)), (.06, noise(.3, .6, 6, .2))))
    save("hurt", mix((0, tone(720, 300, .28, "saw", 1, 2, .12)), (0, noise(.1, .3))))
    save("oink", mix((0, tone(170, 110, .16, "saw", 1, 2, .3)), (.17, tone(210, 120, .2, "saw", 1, 2, .3))))
    save("torch", mix((0, noise(.35, .5, 4, .6)), (0, tone(440, 660, .25, "tri"))))
    save("wrong", tone(200, 90, .3))
    save("solved", seq([523, 659, 784, 1047, 1319], .09, kind="square"))
    save("pickup", seq([392, 523, 659, 784], .07, kind="square"))
    save("heal", seq([523, 659, 880], .1, kind="sine"))
    save("warp", tone(300, 1400, .22, "sine", 1, 2, .1))
    save("talk", seq([330, 294, 349], .06, kind="tri"))
    save("devil", mix((0, tone(70, 45, 1.2, "saw", 1, 2, .05)), (0, tone(105, 67, 1.2, "saw", .7, 2, .05)), (0, noise(.6, .5, 4, .8))))
    save("charge", mix((0, noise(.3, .8, 3, .75)), (0, tone(130, 380, .24, "saw", .6, 2))))
    save("clang", mix((0, tone(1870, 1850, .25, "tri", .7, 7)), (0, tone(2630, 2600, .2, "sine", .6, 7))))
    save("door", tone(110, 220, .12, "tri", .6))
    save("throw", mix((0, tone(500, 900, .1, "tri")), (.08, tone(500, 900, .1, "tri")), (.16, tone(500, 900, .1, "tri"))))
    save("big_death", mix((0, noise(1.4, 1, 3, .85)), (0, tone(300, 30, 1.4, "saw", .8, 2, .1)), (.5, noise(.8, .8, 4, .5))))
    save("dead", seq([392, 370, 349, 262, 196], .13, kind="square"))


A4 = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(n):
    return 440 * 2 ** ((A4[n[:-1]] + 12 * (int(n[-1]) - 4) - 9) / 12)


def song(name, bpm, lead, bass, drums="", lead_kind="square", lead_vol=.32, bass_vol=.5):
    """En note per åttendedel. '-' holder forrige note, '.' er pause."""
    step = 60 / bpm / 2
    lead, bass = lead.split(), bass.split()
    n = len(lead)
    total = [0.0] * int(R * step * n)

    def lay(at, s):
        o = int(at * step * R)
        for i, v in enumerate(s):
            total[(o + i) % len(total)] += v        # halen går rundt, så løkka er sømløs

    for track, kind, vol in ((lead, lead_kind, lead_vol), (bass, "tri", bass_vol)):
        for i in range(n):
            note = track[i % len(track)]
            if note in ".-":
                continue
            length = 1
            while i + length < n and track[(i + length) % len(track)] == "-":
                length += 1
            lay(i, tone(hz(note), hz(note), step * length * .95, kind, vol, 1.6))
            if kind != "tri":                       # ekko
                lay(i + 1.5, tone(hz(note), hz(note), step * length * .9, "tri", vol * .35, 2.5))
    for i in range(n):
        d = drums[i % len(drums)] if drums else "."
        if d == "k":
            lay(i, tone(130, 40, .13, "sine", .9))
        elif d == "s":
            lay(i, noise(.12, .4, 6, .1))
        elif d == "h":
            lay(i, noise(.04, .16, 6))
    save(name, total, ogg=True)


def music():
    song("farm", 132,
         "G4 - B4 D5 E5 D5 B4 - A4 - C5 E5 D5 - B4 - G4 - B4 D5 G5 - E5 D5 C5 B4 A4 B4 G4 - . . "
         "E5 - E5 G5 E5 D5 B4 - C5 - C5 E5 D5 B4 A4 - B4 - D5 G5 F#5 E5 D5 B4 A4 C5 B4 A4 G4 - . .",
         "G2 D3 G2 D3 G2 D3 G2 D3 C3 G2 C3 G2 G2 D3 G2 D3 G2 D3 G2 D3 E3 B2 E3 B2 D3 A2 D3 A2 G2 D3 G2 B2",
         "khshkhsh")
    song("dark", 92,
         "A3 - - C4 - - E4 - D#4 - - - B3 - - - A3 - - C4 - - F4 - E4 - - - - - . . "
         "D4 - - F4 - - A4 - G#4 - - - E4 - - - C4 - B3 - G#3 - B3 - A3 - - - - - . .",
         "A2 - - - A2 - - - B2 - - - B2 - - - F2 - - - F2 - - - E2 - - - E2 - - - "
         "D2 - - - D2 - - - E2 - - - E2 - - - F2 - - - E2 - - - A2 - - - A2 - - -",
         "k.......", "tri", .45)
    song("heaven", 84,
         "C5 E5 G5 C6 G5 E5 F5 A5 C6 F5 C5 A4 G4 B4 D5 G5 D5 B4 C5 E5 G5 E5 C5 G4 "
         "A4 C5 E5 A5 E5 C5 F4 A4 C5 F5 C5 A4 D5 F5 A5 G5 F5 D5 C5 - - - - -",
         "C3 - - - - - F2 - - - - - G2 - - - - - C3 - - - - - A2 - - - - - F2 - - - - - G2 - - - - - C3 - - - - -",
         "", "sine", .4)
    song("satan", 164,
         "E4 E4 . E4 G4 - E4 - A#4 - A4 - G4 - E4 - E4 E4 . E4 G4 - B4 - D5 C#5 C5 B4 A#4 - A4 - "
         "E5 - D5 - B4 - A#4 A4 G4 - A4 - A#4 - B4 - E5 E5 . E5 D5 - B4 - A#4 A4 G4 F#4 F4 - E4 -",
         "E2 E2 E3 E2 E2 E2 E3 E2 G2 G2 G3 G2 A#2 A#2 A2 A2",
         "khshkkshkhshkksk", "saw", .3)
    song("butcher", 148,
         "D4 - F4 D4 G#4 - G4 F4 D4 - F4 D4 A4 - G#4 G4 D4 - F4 D4 G#4 - A4 C5 D5 - C5 A4 G#4 G4 F4 E4 "
         "A#4 - A#4 A4 G4 - F4 - A4 - A4 G4 F4 - E4 - D4 F4 A4 D5 C5 A4 G#4 G4 F4 E4 D#4 E4 D4 - . .",
         "D2 D2 D3 D2 D2 C3 D2 A2 D2 D2 D3 D2 F2 F2 G2 G#2",
         "k.shk.shkkshk.ss", "square", .3)

    song("god", 156,
         "C5 - G4 C5 E5 - D5 C5 A4 - F4 A4 C5 - B4 A4 G4 - E4 G4 B4 - D5 B4 C5 - E5 G5 F5 E5 D5 B4 "
         "C5 - G4 C5 E5 - G5 E5 F5 - A5 F5 E5 D5 C5 D5 G#4 - B4 D5 F5 - E5 D5 C5 D5 E5 G5 C5 - . .",
         "C2 C3 C2 G2 C2 C3 E2 G2 F2 F3 F2 A2 F2 F3 G2 A2 G2 G3 G2 B2 G2 G3 D2 G2 C2 C3 E2 G2 G2 G3 B2 G2",
         "k.shkkshk.shk.ss", "square", .3)
    song("home", 76,
         "E4 - G4 - B4 - A4 G4 E4 - - - D4 - - - C4 - E4 - G4 - F#4 E4 D4 - - - - - . . "
         "E4 - G4 - B4 - D5 B4 A4 - - - G4 - - - F#4 - A4 - G4 - E4 D4 E4 - - - - - . .",
         "E2 - B2 - E3 - - - C2 - G2 - C3 - - - A2 - E3 - A3 - - - B2 - F#3 - B3 - - -",
         "", "tri", .45)

    song("welt", 72,
         "A4 - - E4 - - C5 - B4 - - - G4 - - - F4 - - C4 - - A4 - G4 - - - E4 - - - "
         "D4 - - A4 - - F4 - E4 - - B4 - - G#4 - A4 - - - E4 - - - A4 - - - - - . .",
         "A2 - E3 - A3 - E3 - G2 - D3 - G3 - D3 - F2 - C3 - F3 - C3 - C2 - G2 - C3 - G2 - "
         "D2 - A2 - D3 - A2 - E2 - B2 - E3 - B2 - A2 - E3 - C3 - E3 - A2 - - - - - . .",
         "", "sine", .5)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    effects()
    music()
    print(*sorted(p.name for p in OUT.iterdir()))
