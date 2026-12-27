#!/usr/bin/env python3
"""tracker.py naglowki | import <stary.csv> <nowy.csv> | duplikaty <tracker.csv> <oferty.json>
   | followupy <tracker.csv> [--dzis D] [--dni N] | fokusy <tracker.csv> [--dzis D]"""
import argparse, csv, datetime as dt, json, re, sys, unicodedata

STATUSY = ["Do zastanowienia", "CV przygotowane", "CV wysłane", "Odpowiedź", "In Progress",
           "Oczekuje na decyzję", "Oferta złożona", "Odrzucone", "Rezygnacja"]
ZAMKNIETE = {"Odrzucone", "Rezygnacja"}
KOL = ["firma", "stanowisko", "status", "link", "widelki", "tryb", "sciezka", "zrodlo", "data_aplikacji",
       "ostatnia_zmiana", "kolejny_krok", "termin", "kontakt", "uwagi"]
# nagłówki z eksportów (np. z Notion) -> kolumny arkusza
MAPA = {"firma": "firma", "company": "firma", "stanowisko": "stanowisko", "rola": "stanowisko", "status": "status",
        "link do oferty": "link", "link": "link", "widelki placowe": "widelki", "widelki": "widelki",
        "tryb pracy": "tryb", "tryb": "tryb", "sciezka pozycjonowania": "sciezka", "sciezka": "sciezka",
        "zrodlo": "zrodlo", "data aplikacji": "data_aplikacji", "data_aplikacji": "data_aplikacji",
        "data ostatniej zmiany": "ostatnia_zmiana", "ostatnia_zmiana": "ostatnia_zmiana",
        "kolejny krok": "kolejny_krok", "kolejny_krok": "kolejny_krok", "termin kolejnego kroku": "termin",
        "termin": "termin", "kontakty": "kontakt", "kontakt": "kontakt", "uwagi": "uwagi"}

def plain(s):
    s = str(s or "").lower().replace("ł", "l")
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).strip()

def firm(s):
    s = re.sub(r"\(.*?\)", " ", plain(s))
    s = re.sub(r"\b(sp\.? z o\.? ?o\.?|s\.a\.|gmbh|ltd|inc|poland|polska|group|sa)(?=\W|$)", " ", s)
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\.(com|ai|io|pl)\b", " ", s))

def role(s):
    s = re.sub(r"\((?:[mfdkxn/ ]+|gn|en|pl)\)|\b[mfk]/[mfkd](/[xnd])?\b", " ", plain(s))
    return set(re.findall(r"[a-z0-9]+", s)) - {"ds", "the", "of", "and", "i"}

def date(s):
    m = re.match(r"\s*(\d{4}-\d\d-\d\d)", str(s or ""))
    return dt.date.fromisoformat(m.group(1)) if m else None

def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return [{MAPA[plain(k)]: (v or "").strip() for k, v in r.items() if plain(k) in MAPA} for r in rows]

def compare(o, rows):
    """duplikat = ta sama firma i rola; do_decyzji = ta sama firma, inna rola lub ten sam link."""
    near = []
    for r in rows:
        if o.get("link") and o["link"].split("?")[0] == r.get("link", "").split("?")[0]:
            return "duplikat", r
        if firm(o.get("firma")) and firm(o.get("firma")) == firm(r.get("firma")):
            a, b = role(o.get("stanowisko")), role(r.get("stanowisko"))
            if a == b:
                return "duplikat", r
            near.append(r)
    return ("do_decyzji", near[0]) if near else ("nowa", None)

def followups(rows, today, days):
    out = []
    for r in rows:
        last = date(r.get("ostatnia_zmiana")) or date(r.get("data_aplikacji"))
        st = r.get("status")
        if st not in ("CV wysłane", "Odpowiedź", "In Progress", "Oczekuje na decyzję") or not last:
            continue
        if not r.get("kontakt"):
            continue  # bez człowieka po drugiej stronie nie ma adresata
        if (date(r.get("termin")) or today) > today:
            continue  # umówiony termin w przyszłości to nie cisza
        if (today - last).days >= days:
            out.append({**r, "dni_ciszy": (today - last).days})
    return out

def focus(rows, today, n=5):
    items = []
    for r in rows:
        if r.get("status") in ZAMKNIETE:
            continue
        t, rank = date(r.get("termin")), STATUSY.index(r.get("status")) if r.get("status") in STATUSY else 0
        near = t is not None and -14 <= (t - today).days <= 7
        if rank >= 3 or near:
            items.append(((0 if near else 1, t or dt.date.max, -rank), r))
    return [r for _, r in sorted(items, key=lambda x: x[0])[:n]]

def write(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, KOL); w.writeheader()
        w.writerows({k: r.get(k, "") for k in KOL} for r in rows)

def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("cmd"); ap.add_argument("files", nargs="*")
    ap.add_argument("--dzis", default=dt.date.today().isoformat()); ap.add_argument("--dni", type=int, default=7)
    a = ap.parse_args(); out = lambda x: print(json.dumps(x, ensure_ascii=False, indent=1))
    today = date(a.dzis)
    if a.cmd == "naglowki":
        print(",".join(KOL))
    elif a.cmd == "import":
        rows, kept, rep, bad = read(a.files[0]), [], [], []
        for r in rows:
            if r.get("status") not in STATUSY:
                bad.append({"firma": r.get("firma"), "status": r.get("status")})
                r["uwagi"] = (r.get("uwagi", "") + f" [stary status: {r.get('status')}]").strip(); r["status"] = STATUSY[0]
            if compare(r, kept)[0] == "duplikat":
                rep.append({"firma": r.get("firma"), "stanowisko": r.get("stanowisko")})
            kept.append(r)  # nic nie usuwamy; powtórki rozstrzyga użytkownik
        write(a.files[1], kept)
        out({"wczytane": len(rows), "zapisane": len(kept), "mozliwe_powtorki": rep, "nieznane_statusy": bad})
    elif a.cmd == "duplikaty":
        rows, seen, res = read(a.files[0]), [], []
        for o in json.load(open(a.files[1], encoding="utf-8")):
            kind, match = compare(o, rows + seen); seen.append(o)
            res.append({**o, "wynik": kind, "pasuje_do": match and {k: match.get(k) for k in ("firma", "stanowisko", "status")}})
        out(res)
    elif a.cmd == "followupy":
        out(followups(read(a.files[0]), today, a.dni))
    elif a.cmd == "fokusy":
        out(focus(read(a.files[0]), today))
    else:
        sys.exit(__doc__)

if __name__ == "__main__":
    main()
