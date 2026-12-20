"""Schreibt die Lotto-6aus49-Ziehungen der letzten gut 3 Jahre nach draws.json
([datum, [6 zahlen], superzahl]) und alle Ziehungen seit 1955 nach
data/history.json ([datum, [6 zahlen], superzahl oder null]).

Quelle: LottOrakel-Data (wird nach jeder Ziehung binnen ~15 Minuten von lotto.de
übernommen und geprüft). Reserve: LottoNumberArchive."""
import json, urllib.request, datetime, sys

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "lotto-zahlenradar"})
    return json.load(urllib.request.urlopen(req, timeout=60))

def from_orakel():
    rows = get("https://raw.githubusercontent.com/enoks/LottOrakel-Data/main/draws.json")
    return {r["date"]: (sorted(r["numbers"]), r["superzahl"]) for r in rows}

def from_archive():
    rows = get("https://raw.githubusercontent.com/JohannesFriedrich/LottoNumberArchive/master/Lottonumbers_tidy_complete.json")
    out = {}
    for r in rows:
        d = datetime.datetime.strptime(r["date"], "%d.%m.%Y").date().isoformat()
        n, s = out.get(d, ([], None))
        if r["variable"] == "Lottozahl":
            n = n + [int(r["value"])]
        elif r["variable"] == "Superzahl":
            s = int(r["value"])
        out[d] = (sorted(n), s)
    return out

draws = {}
for src in (from_archive, from_orakel):  # neuere Quelle überschreibt
    try:
        draws.update(src())
        print(f"{src.__name__}: ok")
    except Exception as e:
        print(f"::warning::{src.__name__}: {e}")

ok6 = lambda v: len(set(v[0])) == 6 and all(1 <= x <= 49 for x in v[0])
valid = {d: v for d, v in draws.items() if ok6(v) and v[1] is not None and 0 <= v[1] <= 9}
if not valid:
    sys.exit("Keine Daten")
latest = max(valid)
cut = (datetime.date.fromisoformat(latest) - datetime.timedelta(days=3 * 365 + 30)).isoformat()
out = [[d, v[0], v[1]] for d, v in sorted(valid.items()) if d >= cut]
if len(out) < 300:
    sys.exit(f"Zu wenige Ziehungen ({len(out)}), draws.json bleibt unverändert")
with open("draws.json", "w") as f:
    json.dump(out, f, separators=(",", ":"))
print(f"{len(out)} Ziehungen, letzte: {out[-1][0]}")

# Gesamtes Archiv für die Prüfung „Hatte dieser Tipp schon einmal 5 oder 6 Richtige?“
hist = [[d, v[0], v[1] if v[1] is not None and 0 <= v[1] <= 9 else None]
        for d, v in sorted(draws.items()) if ok6(v)]
if len(hist) >= 4000:
    with open("data/history.json", "w") as f:
        json.dump(hist, f, separators=(",", ":"))
    print(f"history: {len(hist)} Ziehungen seit {hist[0][0]}")
else:
    print(f"::warning::history: nur {len(hist)} Ziehungen, data/history.json bleibt unverändert")
