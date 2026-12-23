# Lotto Zahlenradar

Web-App für Lotto 6 aus 49. Zeigt alle 49 Zahlen als Tippfeld. Die Rahmenfarbe gibt an, wie oft eine Zahl in den letzten 1, 2 oder 3 Jahren gezogen wurde (rot unter 25 %, gelb bis 50 %, orange bis 75 %, grün bis 100 %, relativ zwischen seltenster und häufigster Zahl).

Wichtig: Jede Ziehung ist unabhängig, jede Zahl hat immer dieselbe Chance von 6 zu 49. Die Farben beschreiben nur die Vergangenheit.

- Daten: 314 Ziehungen vom 29.11.2023 bis 28.11.2026 aus dem öffentlichen [LottoNumberArchive](https://github.com/JohannesFriedrich/LottoNumberArchive), fest in `index.html` eingebaut.
- Installierbar als App (PWA): `manifest.webmanifest`, `sw.js` (offline nutzbar), Icons in `icons/`.
- Hosting: GitHub Pages aus dem Branch `main`, Ordner `/`.

## Daten-Update und gespeicherte Tipps

- `draws.json` wird nach jeder Ziehung (Mi/Sa) automatisch von der GitHub Action `Ziehungen aktualisieren` neu erzeugt (`scripts/update_draws.py`). Die Seite lädt diese Datei beim Start, die in `index.html` eingebauten Daten sind nur die Reserve.
- `data/history.json` enthält alle Ziehungen seit 1955 (gleiches Skript). Damit prüft die App bei der Tippabgabe und bei jedem gespeicherten Tipp, ob und wann die Zahlen schon einmal 4, 5 oder 6 Richtige hatten.
- Gespeicherte Tipps liegen im Browser-Speicher (localStorage) des jeweiligen Geräts.
