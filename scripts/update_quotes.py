"""Holt die Gewinnquoten der letzten Ziehung und den Jackpot der nächsten Runde
von lotto.de und schreibt sie nach quotes.json. Die Rohantwort landet in
data/lotto-last.json, damit sich der Parser bei Formatänderungen anpassen lässt."""
import json, os, sys, urllib.request, datetime

URL = "https://www.lotto.de/api/stats/entities.lotto/last"
HEAD = {"Accept": "application/json", "User-Agent": "Mozilla/5.0 (lotto-zahlenradar)"}

def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=HEAD), timeout=30))

try:
    raw = get(URL)
except Exception as e:
    print(f"::warning::lotto.de nicht erreichbar: {e}")
    sys.exit(0)
os.makedirs("data", exist_ok=True)
with open("data/lotto-last.json", "w") as f:
    json.dump(raw, f, ensure_ascii=False, indent=1, sort_keys=True)

def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{path}[{i}]")
    else:
        yield path, o

def berlin_date(ms):
    return (datetime.datetime.utcfromtimestamp(ms / 1000) + datetime.timedelta(hours=2)).date().isoformat()

out = {"source": "lotto.de", "fetched": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ")}
try:
    out["date"] = berlin_date(raw["drawDate"])
    out["numbers"] = sorted(n["drawNumber"] for n in raw["drawNumbersCollection"])
    out["superzahl"] = raw["superNumber"]
except Exception as e:
    print(f"::warning::Ziehung nicht lesbar: {e}")

# Gewinnklassen: Liste von Objekten mit Klassennummer, Gewinnerzahl und Quote.
classes = []
for key, val in raw.items() if isinstance(raw, dict) else []:
    if isinstance(val, list) and val and isinstance(val[0], dict) and any("class" in k.lower() or "odds" in k.lower() or "quot" in k.lower() for k in json.dumps(val[0]).split('"')):
        for item in val:
            flat = dict((p.lower(), v) for p, v in walk(item))
            def pick(*words):
                for p, v in flat.items():
                    if isinstance(v, (int, float)) and all(w in p for w in words):
                        return v
            k = pick("class", "number") or pick("rank") or pick("class")
            w = pick("winner") or pick("number", "of")
            q = pick("odds") or pick("quot") or pick("amount") or pick("prize")
            if k is not None and 1 <= int(k) <= 9:
                classes.append({"klasse": int(k),
                                "gewinner": None if w is None else int(w),
                                "quote": None if q is None else float(q)})
        if classes:
            print(f"Gewinnklassen aus Feld '{key}'")
            break
if classes:
    out["classes"] = sorted(classes, key=lambda c: c["klasse"])

for p, v in walk(raw):
    pl = p.lower()
    if "jackpot" in pl and isinstance(v, (int, float)) and v > 0:
        out.setdefault("jackpot_fields", {})[p] = v
    if "next" in pl and "date" in pl and isinstance(v, (int, float)):
        out["next_date"] = berlin_date(v)

# Jackpot der nächsten Ziehung: jackpotNew (bzw. jackpotCurrently) auf oberster Ebene.
for key in ("jackpotNew", "jackpotCurrently"):
    v = raw.get(key) if isinstance(raw, dict) else None
    if isinstance(v, (int, float)) and v > 0:
        out["next_jackpot"] = float(v)
        break

# Alte Quoten behalten, bis die neuen da sind (lotto.de liefert sie erst am Folgetag).
if "classes" not in out and os.path.exists("quotes.json"):
    try:
        old = json.load(open("quotes.json"))
        if old.get("classes"):
            out = {**old, "next_jackpot": out.get("next_jackpot", old.get("next_jackpot")), "fetched": out["fetched"]}
            if out.get("next_jackpot") is None:
                out.pop("next_jackpot")
    except Exception:
        pass

with open("quotes.json", "w") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False)[:2000])
