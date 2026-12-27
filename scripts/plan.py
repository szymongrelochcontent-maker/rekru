#!/usr/bin/env python3
"""plan.py przebieg <tracker.csv> <oferty.json> <profil.json> [--dzis D] - które oferty otworzyć teraz, które do kolejki
   | wysylka <tracker.csv> <profil.json> [--dzis D] - rozkład aplikacji na dni
Oferty: wynik `tracker.py duplikaty` z polami priorytet (0-3, wstępnie po liście) i wygasa."""
import argparse, datetime as dt, json, sys
from tracker import date, read, step

DOMYSLNE = {"limit_ofert": 5, "wysylka_dziennie": 3, "dni_wysylki": [1, 2, 3, 4, 5], "limit_nowych_cv": 2}
KOLEJKA, PLAN = "Kolejka", "Aplikuj (plan)"
OTWARTE = ("Do zastanowienia", "CV przygotowane")

def rules(p):
    return {**DOMYSLNE, **{k: v for k, v in p.get("zasady", {}).items() if k in DOMYSLNE and v not in (None, "", [])}}

def prio(o):
    try:
        return int(o.get("priorytet"))
    except (TypeError, ValueError):
        return 1  # nieoceniona: ani na początek, ani do odrzucenia

def order(o, today):
    """Najpierw to, co wygasa w ciągu 7 dni, potem priorytet, potem termin."""
    end = date(o.get("wygasa"))
    soon = end is not None and (end - today).days <= 7
    return (0, end, -prio(o)) if soon else (1, -prio(o), end or dt.date.max)

def planned(rows):
    return [r for r in rows if step(r) == PLAN and r.get("status") in OTWARTE]

def expired(o, today):
    end = date(o.get("wygasa"))
    return end is not None and end < today

def run(rows, offers, z, today):
    """Limit dotyczy też pierwszego uruchomienia i powrotu po przerwie."""
    queue = [r for r in rows if step(r) == KOLEJKA and r.get("status") in OTWARTE]
    pool = queue + [o for o in offers if o.get("wynik") != "duplikat"]
    gone = [o for o in pool if expired(o, today)]
    weak = [o for o in pool if not expired(o, today) and prio(o) <= 0]
    live = sorted((o for o in pool if not expired(o, today) and prio(o) > 0), key=lambda o: order(o, today))
    waiting = len(planned(rows))
    # tydzień wysyłki już czeka: kolejne oferty tylko powiększą zaległości
    n = 0 if waiting >= z["wysylka_dziennie"] * len(z["dni_wysylki"]) else z["limit_ofert"]
    return {"do_przeczytania": live[:n], "kolejka": live[n:], "slabe": weak, "wygasle": gone, "czeka_na_wysylke": waiting,
            "powod": "" if n else "najpierw wysyłka: zaplanowanych aplikacji jest na cały tydzień"}

def schedule(rows, z, today):
    """Rozkłada od nowa wszystkie niewysłane, więc zaległe z wczoraj nie dokładają się ponad limit."""
    todo = sorted((r for r in planned(rows) if not expired(r, today)), key=lambda r: order(r, today))
    left = z["wysylka_dziennie"] - sum(date(r.get("data_aplikacji")) == today for r in rows)
    day, plan, risk = today, {}, []
    for r in todo:
        while left <= 0 or day.isoweekday() not in z["dni_wysylki"]:
            day += dt.timedelta(1); left = z["wysylka_dziennie"]
        left -= 1
        item = {k: r.get(k, "") for k in ("firma", "stanowisko", "link", "wygasa", "sciezka", "cv")}
        plan.setdefault(day.isoformat(), []).append(item)
        if date(r.get("wygasa")) and day > date(r["wygasa"]):
            risk.append({**item, "plan": day.isoformat()})
    return {"dni": plan, "zagrozone": risk, "wygasle": [r.get("firma") for r in planned(rows) if expired(r, today)]}

def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("cmd", choices=["przebieg", "wysylka"]); ap.add_argument("files", nargs="+")
    ap.add_argument("--dzis", default=dt.date.today().isoformat())
    a = ap.parse_args(); today = date(a.dzis)
    if len(a.files) != (3 if a.cmd == "przebieg" else 2) or not today:
        sys.exit(__doc__)
    load = lambda f: json.load(open(f, encoding="utf-8"))
    rows, z = read(a.files[0]), rules(load(a.files[-1]))
    res = run(rows, load(a.files[1]), z, today) if a.cmd == "przebieg" else schedule(rows, z, today)
    print(json.dumps(res, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
