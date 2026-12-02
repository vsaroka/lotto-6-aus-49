"""Lädt die Lotto-6aus49-Ziehungen aus dem öffentlichen LottoNumberArchive
und schreibt die letzten gut 3 Jahre nach draws.json ([datum, [6 zahlen], superzahl])."""
import json, urllib.request, datetime, collections, sys

URL = "https://raw.githubusercontent.com/JohannesFriedrich/LottoNumberArchive/master/Lottonumbers_tidy_complete.json"
rows = json.load(urllib.request.urlopen(URL, timeout=60))
draws = collections.defaultdict(lambda: {"n": [], "s": None})
for r in rows:
    d = datetime.datetime.strptime(r["date"], "%d.%m.%Y").date()
    if r["variable"] == "Lottozahl":
        draws[d]["n"].append(int(r["value"]))
    elif r["variable"] == "Superzahl":
        draws[d]["s"] = int(r["value"])
latest = max(draws)
cut = latest - datetime.timedelta(days=3 * 365 + 30)
out = [[d.isoformat(), sorted(v["n"]), v["s"]] for d, v in sorted(draws.items())
       if d >= cut and len(v["n"]) == 6 and v["s"] is not None]
if len(out) < 300:
    sys.exit(f"Zu wenige Ziehungen ({len(out)}), draws.json bleibt unverändert")
with open("draws.json", "w") as f:
    json.dump(out, f, separators=(",", ":"))
print(f"{len(out)} Ziehungen, letzte: {out[-1][0]}")
