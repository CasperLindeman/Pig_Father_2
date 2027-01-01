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
| WASD, SPACE, E | gå, sverd og vis bildet i Die Welt |
| ESC, M, F1, F11 | pause, lyd, 2019-grafikk, fullskjerm |

## Oppbygging

- `pigfather/welt.py`: Die Welt, sett ovenfra.
- `pigfather/world.py`: all spillogikk, uten pygame. Rom 1–10 følger fysikken fra 2019, rom 11 er bygget om, rom 12–16 er slakteriet og rom 17 er kampen mot Gud.
- `pigfather/render.py`, `fx.py`, `audio.py`: tegning, effekter og lyd. De leser `World`, men endrer den ikke.
- `pigfather/app.py`: vindu, meny, omstart og rekorder.
- `tools/make_sounds.py`: lager alle lyder og all musikk fra bunnen av (krever ffmpeg).

## Historien (avslører alt)

Gud eier slakteriet, og alt kjøttet går opp til ham. Faren din oppdaget det og stilte seg i veien for slakteren, så Gud
kalte ham Satan. Når han dør eller slipper veggen, kommer slakteren inn. Grisene Gud har spist, går rundt i Die Welt
og har glemt hvem de er.

To ting avgjør møtet med Satan: om du tok på djeveldrakta (glidelåsen er ødelagt, så den sitter fast), og om du har funnet
familiebildet i det hemmelige rommet. Uten drakt kommer du ned ved å gå tilbake til Gud og trykke E.

| | Uten bildet | Med bildet |
|---|---|---|
| Uten drakt | `hitman`: han kjenner deg igjen, du ikke ham | `mercy`: gjenforening |
| Med drakt | `standard`: ingen kjenner noen | `patricide`. Lar du være å slå, revner drakta, og det blir `mercy` |

De fire sluttene:

- `forgotten`: inn døra øverst i rom 4 før du har noen å lete etter
- `satan`: Satan og slakteren er døde. Spillet kan fortsette på overflaten
- `duo`: du og faren din slår Gud, men ikke alle grisene i Die Welt er vekket
- `father`: alle 14 er vekket, og dere slår Gud sammen

## Tester

`python -m unittest`

`tests/golden.json` er opptak av originalen. Testen spiller av de samme tastene i den nye versjonen og
sammenligner posisjon, rom, liv og boss. En bot spiller også gjennom hele spillet.

## Bevisste forskjeller fra 2019 i rom 1–11

- Det hemmelige rommet har vanlig tyngdekraft og gulv, så testen mot originalen stopper der.
- Et skudd kunne stå stille i ett bilde når et annet traff, eller krasje spillet. Det er rettet.
- Å skyte før du hadde gått, krasjet spillet. Det er rettet.
- Når du dør, kan du prøve rommet på nytt. Klokka fortsetter, og bare runder uten å dø teller som rekord.
- Drakta i rom 7 må plukkes opp med E. I 2019 ble du djevel med en gang boksen falt ned.
- Del 2 fra 2019 er bygget om til Die Welt (`pigfather/welt.py`).
- Når møtet med Satan er over, slår slakteren seg gjennom veggen og tar ham med seg.
- Andre gang du er hos Gud, blir du til du trykker E, og da slipper han deg rett ned til Satan. Første gang er tiden som i 2019.

## Nettversjon

`web/` kjører den samme Python-koden i nettleseren med Pyodide. `web/pygame_web.py` erstatter de delene av pygame
som spillet bruker, så ny tegnekode må holde seg til dem eller utvide fila.

```
npm pack pyodide && tar xzf pyodide-*.tgz
python web/build.py package dist
python -m http.server -d dist
```
