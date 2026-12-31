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
| SHIFT | storm, når du har kronen |
| Q | drakt av og på, når du har funnet den |
| ESC, M, F1, F11 | pause, lyd, 2019-grafikk, fullskjerm |

## Oppbygging

- `pigfather/world.py`: all spillogikk, uten pygame. Rom 1–10 følger fysikken fra 2019, rom 11 er bygget om, rom 12–16 er slakteriet og rom 17 er kampen mot Gud.
- `pigfather/render.py`, `fx.py`, `audio.py`: tegning, effekter og lyd. De leser `World`, men endrer den ikke.
- `pigfather/app.py`: vindu, meny, omstart og rekorder.
- `tools/make_sounds.py`: lager alle lyder og all musikk fra bunnen av (krever ffmpeg).

## Historien (avslører alt)

To ting avgjør møtet med Satan: om du har djeveldrakta på, og om du har funnet familiebildet i det hemmelige rommet.

| | Uten bildet | Med bildet |
|---|---|---|
| Uten drakt | `hitman`: han kjenner deg igjen, du ikke ham | `mercy`: gjenforening |
| Med drakt | `standard`: ingen kjenner noen | `patricide`, eller ta av drakta midt i kampen for `mercy` |

Gud eier slakteriet, og alt kjøttet går opp til ham. Faren din oppdaget det og stilte seg i veien for slakteren,
så Gud kalte ham Satan. Når han dør eller slipper veggen, kommer slakteren inn. Etter gjenforeningen går heisen til
Gud: gå hjem gjennom hullet (`mercy`), eller slå til og ta ham sammen (`father`, den ekte slutten).

I tillegg finnes `runaway` (døra øverst i rom 4 før du har møtt Satan) og `home` (samme dør etterpå, med bildet).

## Tester

`python -m unittest`

`tests/golden.json` er opptak av originalen. Testen spiller av de samme tastene i den nye versjonen og
sammenligner posisjon, rom, liv og boss. En bot spiller også gjennom hele spillet.

## Bevisste forskjeller fra 2019 i rom 1–11

- Det hemmelige rommet har vanlig tyngdekraft og gulv, så testen mot originalen stopper der.
- Et skudd kunne stå stille i ett bilde når et annet traff, eller krasje spillet. Det er rettet.
- Å skyte før du hadde gått, krasjet spillet. Det er rettet.
- Når du dør, kan du prøve rommet på nytt. Klokka fortsetter, og bare runder uten å dø teller som rekord.
- Døra til del 2 (øverst til høyre i rom 4) gir en slutt. Selve del 2 er ikke overført ennå.
- Når møtet med Satan er over, slår slakteren seg gjennom veggen og tar ham med seg.
- Andre gang du er hos Gud, blir du til du trykker E. Første gang er tiden som i 2019.

## Nettversjon

`web/` kjører den samme Python-koden i nettleseren med Pyodide. `web/pygame_web.py` erstatter de delene av pygame
som spillet bruker, så ny tegnekode må holde seg til dem eller utvide fila.

```
npm pack pyodide && tar xzf pyodide-*.tgz
python web/build.py package dist
python -m http.server -d dist
```
