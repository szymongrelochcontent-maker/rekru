#!/usr/bin/env python3
"""szukaj.py <profil.json> [--dzis D] - plan zapytań na dziś: adres listy na portalu i zapasowe zapytanie do wyszukiwarki.
Portale: nazwy z assets/portale.json albo własne wpisy w tym samym formacie w wyszukiwanie.portale."""
import argparse, datetime as dt, json, os, sys
from urllib.parse import quote, quote_plus
from tracker import date, plain

WZORY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "portale.json")
DOMYSLNE = {"limit_list": 30, "limit_stron": 3, "limit_wywolan": 70, "limit_firm": 10}

def slug(s):
    return "-".join(plain(s).replace("/", " ").split())

def settings(p):
    """Profil bez sekcji wyszukiwanie też działa: frazy z ról, miasto i tryb z filtrów."""
    w, f = dict(p.get("wyszukiwanie") or {}), p.get("filtry", {})
    with open(WZORY, encoding="utf-8") as h:
        known = json.load(h)
    w["portale"] = w.get("portale") or list(known)
    w["slowa"] = w.get("slowa") or [{"rola": r, "pl": [r], "en": []} for r in p.get("role", [])]
    if w.get("lokalizacje") is None:
        w["lokalizacje"] = [x for x in [f.get("miasto") or p.get("miasto")] if x and f.get("tryb") != "Tylko zdalnie"]
    if w.get("zdalnie") is None:
        w["zdalnie"] = "zdaln" in plain(f.get("tryb") or "zdalnie")
    for k, v in DOMYSLNE.items():
        w[k] = w.get(k) or v
    portals, unknown = [], []
    for x in w["portale"]:
        if isinstance(x, dict):
            portals.append((x["nazwa"], x))
        elif x in known:
            portals.append((x, known[x]))
        else:
            unknown.append(x)
    return w, portals, unknown

def queries(p):
    w, portals, unknown = settings(p)
    places = list(w["lokalizacje"]) + ([None] if w["zdalnie"] else [])
    out, seen = [], set()
    depth = max([len(s.get("pl", []) + s.get("en", [])) for s in w["slowa"]] or [0])
    # najpierw główna fraza każdej roli wszędzie, potem kolejne odmiany
    for i in range(depth):
        for s in w["slowa"]:
            words = [(x, "pl") for x in s.get("pl", [])] + [(x, "en") for x in s.get("en", [])]
            if i >= len(words):
                continue
            word = words[i][0]
            for place in places:
                for name, t in portals:
                    if t.get("tylko") == "en" and words[i][1] != "en" and s.get("en"):
                        continue
                    key = (name, plain(word), plain(place))
                    if key in seen:
                        continue
                    seen.add(key)
                    url = t.get("miasto" if place else "zdalnie")
                    for a, b in (("{miasto}", slug(place or "")), ("{fraza+}", quote_plus(word)), ("{fraza%}", quote(word)), ("{fraza-}", slug(word))):
                        url = url and url.replace(a, b)
                    remote = "remote Poland" if t.get("tylko") == "en" else "praca zdalna"
                    out.append({"portal": name, "rola": s.get("rola", word), "url": url, "strona": t.get("strona"),
                                "zapas": {"zapytanie": f"{word} {place or remote}" + ("" if t.get("domeny") else " oferta pracy"), "domeny": t.get("domeny", [])}})
    return out, w, unknown

def today_plan(p, today):
    """Połowa limitu to stałe, najważniejsze zapytania; druga połowa zmienia się co dzień, aż przejdzie wszystkie."""
    q, w, unknown = queries(p)
    n = w["limit_list"]
    if len(q) > n:
        fixed, rest = q[:n // 2], q[n // 2:]
        k = n - len(fixed)
        start = today.toordinal() * k % len(rest)
        q_now = fixed + [rest[(start + i) % len(rest)] for i in range(min(k, len(rest)))]
    else:
        q_now = q
    return {"zapytania": q_now, "wszystkich": len(q), "na_kolejne_dni": len(q) - len(q_now),
            "limit_stron": w["limit_stron"], "limit_wywolan": w["limit_wywolan"], "nieznane_portale": unknown}

def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("profil"); ap.add_argument("--dzis", default=dt.date.today().isoformat())
    a = ap.parse_args()
    with open(a.profil, encoding="utf-8") as f:
        res = today_plan(json.load(f), date(a.dzis))
    if not res["zapytania"]:
        sys.exit("Brak zapytań: uzupełnij role albo wyszukiwanie.slowa oraz lokalizacje w profil.json")
    print(json.dumps(res, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
