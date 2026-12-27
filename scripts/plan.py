#!/usr/bin/env python3
"""plan.py przebieg <tracker.csv> <oferty.json> <profil.json> [--dzis D] - co otworzyć teraz; wszystkie nowe do do_zapisania.csv
   | stan <tracker.csv> <oferty.json> <profil.json> [--dzis D] - czy zapisane nieobsłużone oferty są jeszcze aktualne
   | wysylka <tracker.csv> <profil.json> [--dzis D] - rozkład aplikacji na dni
Oferty: wynik `tracker.py duplikaty` z polami priorytet (0-3, wstępnie po liście) i wygasa."""
import argparse, datetime as dt, json, os, sys
from tracker import archived, compare, date, read, step, write

DOMYSLNE = {"limit_ofert": 10, "wysylka_dziennie": 5, "dni_wysylki": [1, 2, 3, 4, 5], "limit_nowych_cv": 5, "limit_sprawdzen": 10}
STARA = 60  # wynik starszy, bez terminu naboru, nie wyprzedza świeżych
POTWIERDZ = "do potwierdzenia"
SPRAWDZ_CO = 3  # dni między sprawdzeniami tej samej oferty
KOLEJKA, PLAN, SLABA, NIEAKTUALNA = "Kolejka", "Aplikuj (plan)", "Poza filtrem", "Nieaktualna"
OTWARTE = ("Do zastanowienia", "CV przygotowane")

def rules(p):
    return {**DOMYSLNE, **{k: v for k, v in p.get("zasady", {}).items() if k in DOMYSLNE and v not in (None, "", [])}}

def prio(o):
    try:
        n = int(o.get("priorytet"))
    except (TypeError, ValueError):
        n = 1  # nieoceniona: ani na początek, ani do odrzucenia
    return min(n, 1) if age(o) > STARA and not date(o.get("wygasa")) else n

def age(o):
    try:
        return int(o.get("wiek_dni"))
    except (TypeError, ValueError):
        return 0

def unsure(o):
    """Wynik bez daty albo starszy niż 7 dni nie dowodzi, że nabór trwa."""
    return POTWIERDZ in str(o.get("uwagi") or "") or age(o) > 7 or ("wiek_dni" not in o and "sprawdzono" not in o and not date(o.get("wygasa")))

def order(o, today):
    """Najpierw to, co wygasa w ciągu 7 dni, potem priorytet, potem termin."""
    end = date(o.get("wygasa"))
    soon = end is not None and (end - today).days <= 7
    return (0, end, -prio(o), unsure(o)) if soon else (1, -prio(o), unsure(o), end or dt.date.max)

def planned(rows):
    return [r for r in rows if step(r) == PLAN and r.get("status") in OTWARTE]

def expired(o, today):
    end = date(o.get("wygasa"))
    return o.get("archiwalna") is True or (end is not None and end < today)

def fresh(offers, today):
    return [o for o in offers if o.get("wynik") != "duplikat" and not expired(o, today)]

def run(rows, offers, z, today):
    """Zapisywane jest wszystko; limit dotyczy tylko tego, co otwieramy w tym przebiegu."""
    queue = [r for r in rows if step(r) == KOLEJKA and r.get("status") in OTWARTE and not expired(r, today) and not archived(r, today)]
    pool = queue + fresh(offers, today)
    live = sorted((o for o in pool if prio(o) > 0), key=lambda o: order(o, today))
    return live[:z["limit_ofert"]], live[z["limit_ofert"]:]

def to_save(offers, today):
    note = lambda o: "; ".join(x for x in (o.get("uwagi"), POTWIERDZ if unsure(o) and POTWIERDZ not in str(o.get("uwagi")) else "") if x)
    return [{**o, "priorytet": prio(o), "uwagi": note(o), "status": "Do zastanowienia", "kolejny_krok": KOLEJKA if prio(o) > 0 else SLABA,
             "ostatnia_zmiana": today.isoformat(), "sprawdzono": today.isoformat()} for o in fresh(offers, today)]

def state(rows, offers, z, today):
    """Stan zapisanych nieobsłużonych: najpierw za darmo (data, dzisiejsza lista), otwieranie tylko dla reszty."""
    rows = [r for r in rows if r.get("status") in OTWARTE and step(r) not in (NIEAKTUALNA, SLABA) and not archived(r, today)]
    gone = [r for r in rows if expired(r, today)]
    alive = [r for r in rows if not expired(r, today)]
    seen = [r for r in alive if any(compare(o, [r])[0] == "duplikat" for o in offers if not expired(o, today) and not unsure(o))]
    reading = run(rows, offers, z, today)[0]  # te i tak zostaną dziś otwarte
    due = [r for r in alive if not any(r is x for x in seen + reading)
           and (not date(r.get("sprawdzono")) or (today - date(r["sprawdzono"])).days >= SPRAWDZ_CO)]
    due.sort(key=lambda r: (step(r) != PLAN, date(r.get("sprawdzono")) or dt.date.min, date(r.get("wygasa")) or dt.date.max))
    link = [r for r in due if r.get("link")]
    n = z["limit_sprawdzen"]
    return {"nieaktualne": brief(gone), "potwierdzone_z_listy": brief(seen), "do_sprawdzenia": brief(link[:n]),
            "nastepnym_razem": len(link[n:]), "bez_linku": len(due) - len(link)}

def brief(rows):
    return [{k: r[k] for k in ("firma", "stanowisko", "link", "wygasa", "priorytet", "wynik") if r.get(k)} for r in rows]

def schedule(rows, z, today):
    """Rozkłada od nowa wszystkie niewysłane, więc zaległe z wczoraj nie dokładają się ponad limit."""
    todo = sorted((r for r in planned(rows) if not expired(r, today) and not archived(r, today)), key=lambda r: order(r, today))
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
    ap.add_argument("cmd", choices=["przebieg", "stan", "wysylka"]); ap.add_argument("files", nargs="+")
    ap.add_argument("--dzis", default=dt.date.today().isoformat())
    a = ap.parse_args(); today = date(a.dzis)
    if len(a.files) != (2 if a.cmd == "wysylka" else 3) or not today:
        sys.exit(__doc__)
    load = lambda f: json.load(open(f, encoding="utf-8"))
    rows, z = read(a.files[0]), rules(load(a.files[-1]))
    if a.cmd == "wysylka":
        res = schedule(rows, z, today)
    elif a.cmd == "stan":
        res = state(rows, load(a.files[1]), z, today)
    else:
        offers = load(a.files[1]); now, later = run(rows, offers, z, today); save = to_save(offers, today)
        path = os.path.join(os.path.dirname(os.path.abspath(a.files[1])), "do_zapisania.csv"); write(path, save)
        # na ekran tylko to, co potrzebne teraz; pełna lista jest w pliku
        res = {"do_przeczytania": brief(now), "w_kolejce": len(later), "do_zapisania": len(save), "plik": path,
               "poza_filtrem": sum(r["kolejny_krok"] == SLABA for r in save),
               "do_potwierdzenia": sum(POTWIERDZ in r["uwagi"] for r in save),
               "pominiete_wygasle": sum(expired(o, today) for o in offers), "czeka_na_wysylke": sum(not archived(r, today) for r in planned(rows))}
    print(json.dumps(res, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
