# Pig Father 2

Oppfølgeren til [Pig Father](https://github.com/CasperLindeman/Pig_Father) fra 2019. Originalen ligger urørt i sitt eget repo.

```
pip install -r requirements.txt
python main.py
```

Har du vanlig `pygame` installert, kjør `pip uninstall pygame` først. De to pakkene kolliderer.

| Tast | Gjør |
|---|---|
| A / D | gå |
| W | hopp (hold inne for å hoppe på nytt i lufta) |
| SPACE | skyt |
| E | bruk |
| SHIFT | storm, når du har lært det |
| ESC, M, F1, F11 | pause, lyd, 2019-grafikk, fullskjerm |

## Oppbygging

- `pigfather/world.py`: all spillogikk, uten pygame. Rom 1–11 følger fysikken fra 2019, rom 12–14 er nye.
- `pigfather/render.py`, `fx.py`, `audio.py`: tegning, effekter og lyd. De leser `World`, men endrer den ikke.
- `pigfather/app.py`: vindu, meny, omstart og rekorder.
- `tools/make_sounds.py`: lager alle lyder og all musikk fra bunnen av (krever ffmpeg).

## Tester

`python -m unittest`

`tests/golden.json` er opptak av originalen. Testen spiller av de samme tastene i den nye versjonen og
sammenligner posisjon, rom, liv og boss. En bot spiller også gjennom hele spillet.

## Bevisste forskjeller fra 2019 i rom 1–11

- Et skudd kunne stå stille i ett bilde når et annet traff, eller krasje spillet. Det er rettet.
- Å skyte før du hadde gått, krasjet spillet. Det er rettet.
- Når du dør, kan du prøve rommet på nytt. Klokka fortsetter, og bare runder uten å dø teller som rekord.
- Døra til del 2 (øverst til høyre i rom 4) viser en melding. Del 2 er ikke overført ennå.
- Veggen til høyre i Satans rom forsvinner når han er død.

## Nettversjon

`web/` kjører den samme Python-koden i nettleseren med Pyodide. `web/pygame_web.py` erstatter de delene av pygame
som spillet bruker, så ny tegnekode må holde seg til dem eller utvide fila.

```
npm pack pyodide && tar xzf pyodide-*.tgz
python web/build.py package dist
python -m http.server -d dist
```
