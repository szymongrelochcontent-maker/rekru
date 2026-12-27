#!/usr/bin/env python3
"""tracker.py naglowki | import <stary.csv> <nowy.csv> | duplikaty <tracker.csv> <oferty.json>
   | followupy <tracker.csv> [--dzis D] [--dni N] | fokusy <tracker.csv> [--dzis D]"""
import argparse, csv, datetime as dt, json, re, sys, unicodedata
from urllib.parse import parse_qsl, urlencode, urlsplit

STATUSY = ["Do zastanowienia", "CV przygotowane", "CV wysłane", "Odpowiedź", "In Progress",
           "Oczekuje na decyzję", "Oferta złożona", "Zatrudnienie", "Odrzucone", "Rezygnacja"]
ZAMKNIETE = {"Zatrudnienie", "Odrzucone", "Rezygnacja"}
KOL = ["firma", "stanowisko", "status", "link", "widelki", "tryb", "sciezka", "zrodlo", "data_aplikacji",
       "ostatnia_zmiana", "kolejny_krok", "termin", "kontakt", "uwagi",
       "priorytet", "wygasa", "cv", "sprawdzono", "rozmowa"]
# nagłówki z eksportów (np. z Notion) -> kolumny arkusza
MAPA = {"firma": "firma", "company": "firma", "stanowisko": "stanowisko", "rola": "stanowisko", "status": "status",
        "link do oferty": "link", "link": "link", "widelki placowe": "widelki", "widelki": "widelki",
        "tryb pracy": "tryb", "tryb": "tryb", "sciezka pozycjonowania": "sciezka", "sciezka": "sciezka",
        "zrodlo": "zrodlo", "data aplikacji": "data_aplikacji", "data_aplikacji": "data_aplikacji",
        "data ostatniej zmiany": "ostatnia_zmiana", "ostatnia_zmiana": "ostatnia_zmiana",
        "kolejny krok": "kolejny_krok", "kolejny_krok": "kolejny_krok", "termin kolejnego kroku": "termin",
        "termin": "termin", "kontakty": "kontakt", "kontakt": "kontakt", "uwagi": "uwagi",
        "priorytet": "priorytet", "wygasa": "wygasa", "cv": "cv", "sprawdzono": "sprawdzono", "rozmowa": "rozmowa"}

def plain(s):
    s = str(s or "").lower().replace("ł", "l")
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).strip()

def firm(s):
    s = re.sub(r"\(.*?\)", " ", plain(s))
    s = re.sub(r"\b(sp\.? z o\.? ?o\.?|s\.a\.|gmbh|ltd|inc|poland|polska|group|sa)(?=\W|$)", " ", s)
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\.(com|ai|io|pl)\b", " ", s))

def role(s):
    s = re.sub(r"\((?:[mfdkxn/ ]+|gn|en|pl)\)|\b[mfk]/[mfkd](/[xnd])?\b", " ", plain(s))
    t = {"lead" if x == "leader" else x for x in re.findall(r"[a-z0-9]+", s)} - {"ds", "the", "of", "and", "i"}
    return t - {"team"} if "lead" in t else t  # "Team Lead", "Team Leader" i "Lead" to na portalach ta sama rola

MIESIACE = {n: i for names in (
    "january february march april may june july august september october november december",
    "jan feb mar apr may jun jul aug sep oct nov dec",
    "stycznia lutego marca kwietnia maja czerwca lipca sierpnia wrzesnia pazdziernika listopada grudnia",
    "sty lut mar kwi maj cze lip sie wrz paz lis gru") for i, n in enumerate(names.split(), 1)}
MIESIACE["sept"] = 9

def date(s):
    """Data z arkusza lub eksportu. None, gdy pusta, nieczytelna albo dwuznaczna (03/04/2026)."""
    t = plain(s)
    y = m = d = None
    if x := re.match(r"(\d{4})-(\d\d?)-(\d\d?)", t):
        y, m, d = map(int, x.groups())
    elif x := re.match(r"(\d\d?)\.(\d\d?)\.(\d{4})", t):
        d, m, y = map(int, x.groups())
    elif x := re.match(r"(\d\d?)/(\d\d?)/(\d{4})", t):
        a, b, y = map(int, x.groups())
        if a > 12 or a == b:
            d, m = a, b
        elif b > 12:
            m, d = a, b
    elif x := re.match(r"(\d\d?) ([a-z]+)\.?,? (\d{4})", t):
        d, m, y = int(x[1]), MIESIACE.get(x[2]), int(x[3])
    elif x := re.match(r"([a-z]+)\.? (\d\d?),? (\d{4})", t):
        m, d, y = MIESIACE.get(x[1]), int(x[2]), int(x[3])
    try:
        return dt.date(y, m, d)
    except (TypeError, ValueError):
        return None

DATY = ("data_aplikacji", "ostatnia_zmiana", "termin", "wygasa", "sprawdzono")

def bad_dates(rows):
    return [{"firma": r.get("firma"), "pole": k, "wartosc": r[k]}
            for r in rows for k in DATY if r.get(k) and not date(r[k])]

SLEDZACE = {"refid", "trackingid", "trk", "trkemail", "lipi", "midtoken", "midsig", "eid", "otptoken",
            "gclid", "fbclid", "gh_src"}

def url(s):
    """Link bez parametrów śledzących; parametry wskazujące ofertę zostają."""
    s = str(s or "").strip()
    if not s:
        return ""
    u = urlsplit(s if "//" in s else "//" + s)
    host = u.netloc.lower().removeprefix("www.")
    q = [(k, v) for k, v in parse_qsl(u.query, keep_blank_values=True)
         if not k.lower().startswith("utm_") and k.lower() not in SLEDZACE]
    if host.endswith("linkedin.com"):
        job = re.search(r"/jobs/view/(?:[^/]*?-)?(\d+)", u.path)
        job = job[1] if job else dict(q).get("currentJobId")
        if job:
            return "linkedin:" + job
    return host + u.path.rstrip("/") + ("?" + urlencode(sorted(q)) if q else "")

def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return [{MAPA[plain(k)]: (v or "").strip() for k, v in r.items() if plain(k) in MAPA} for r in rows]

def compare(o, rows):
    """duplikat = ta sama firma i rola albo ten sam link; do_decyzji = ta sama firma z inną rolą
    albo ten sam link z inną rolą (np. ogólna strona kariery)."""
    near = []
    for r in rows:
        a, b = role(o.get("stanowisko")), role(r.get("stanowisko"))
        same_link = bool(url(o.get("link"))) and url(o.get("link")) == url(r.get("link"))
        same_firm = bool(firm(o.get("firma"))) and firm(o.get("firma")) == firm(r.get("firma"))
        if (same_link and (a == b or not a or not b)) or (same_firm and a == b):
            return "duplikat", r
        if same_link or same_firm:
            near.append(r)
    return ("do_decyzji", near[0]) if near else ("nowa", None)

def step(r):
    """Kolejny krok bez oznaczenia, czyj to ruch ("JA: Kolejka" = "Kolejka")."""
    return re.sub(r"^(JA|FIRMA):\s*", "", r.get("kolejny_krok") or "").strip()

ARCHIWUM = 45  # dni bez zmian; status w arkuszu zostaje, wpis wraca po każdej zmianie

def archived(r, today):
    """Otwarty wpis bez zmian dłużej niż ARCHIWUM dni. Przyszły lub niedawny termin go zatrzymuje; bez żadnej daty nie wiadomo."""
    if r.get("status") in ZAMKNIETE:
        return False
    days = [d for d in (date(r.get(k)) for k in ("ostatnia_zmiana", "termin", "wygasa")) if d]
    if not date(r.get("ostatnia_zmiana")) and date(r.get("data_aplikacji")):
        days.append(date(r["data_aplikacji"]))
    return bool(days) and (today - max(days)).days > ARCHIWUM

def followups(rows, today, days):
    out = []
    for r in rows:
        last = date(r.get("ostatnia_zmiana")) or date(r.get("data_aplikacji"))
        st = r.get("status")
        if st not in ("CV wysłane", "Odpowiedź", "In Progress", "Oczekuje na decyzję") or not last or archived(r, today):
            continue
        if not r.get("kontakt"):
            continue  # bez człowieka po drugiej stronie nie ma adresata
        if r.get("termin") and not date(r["termin"]):
            continue  # nie wiadomo, czy termin już minął; zgłaszane w ostrzeżeniu
        if (date(r.get("termin")) or today) > today:
            continue  # umówiony termin w przyszłości to nie cisza
        if (today - last).days >= days:
            out.append({**r, "dni_ciszy": (today - last).days})
    return out

def focus(rows, today, n=5):
    items = []
    for r in rows:
        if r.get("status") in ZAMKNIETE or archived(r, today):
            continue
        if step(r) in ("Aplikuj (plan)", "Kolejka", "Nieaktualna", "Poza filtrem") and r.get("status") in STATUSY[:2]:
            continue  # ma własny plan (plan.py wysylka); nie wypycha rozmów z fokusów
        t, rank = date(r.get("termin")), STATUSY.index(r.get("status")) if r.get("status") in STATUSY else 0
        near = t is not None and 0 <= (t - today).days <= 7
        last = date(r.get("ostatnia_zmiana"))
        mine = str(r.get("kolejny_krok") or "").startswith("JA:") and rank >= 3 and (not last or (today - last).days <= 45)
        if rank >= 3 or near:
            # ruch użytkownika, potem bliski termin, potem reszta; miniony termin nie daje pierwszeństwa
            items.append(((0 if mine else 1 if near else 2, t if near else dt.date.max, -rank), r))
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
            for k in DATY:
                if date(r.get(k)):
                    r[k] = date(r[k]).isoformat()  # nieczytelne zostają bez zmian
            if r.get("status") not in STATUSY:
                bad.append({"firma": r.get("firma"), "status": r.get("status")})
                r["uwagi"] = (r.get("uwagi", "") + f" [stary status: {r.get('status')}]").strip(); r["status"] = STATUSY[0]
            if compare(r, kept)[0] == "duplikat":
                rep.append({"firma": r.get("firma"), "stanowisko": r.get("stanowisko")})
            kept.append(r)  # nic nie usuwamy; powtórki rozstrzyga użytkownik
        write(a.files[1], kept)
        out({"wczytane": len(rows), "zapisane": len(kept), "mozliwe_powtorki": rep, "nieznane_statusy": bad,
             "nieczytelne_daty": bad_dates(kept)})
    elif a.cmd == "duplikaty":
        rows, seen, res = read(a.files[0]), [], []
        for o in json.load(open(a.files[1], encoding="utf-8")):
            kind, match = compare(o, rows + seen); seen.append(o)
            res.append({**o, "wynik": kind, "pasuje_do": match and {k: match.get(k) for k in ("firma", "stanowisko", "status")}})
        out(res)
    elif a.cmd in ("followupy", "fokusy"):
        rows = read(a.files[0])
        for x in bad_dates(rows):
            print(f"UWAGA nieczytelna data: {x['firma']}, {x['pole']} = {x['wartosc']}", file=sys.stderr)
        out(followups(rows, today, a.dni) if a.cmd == "followupy" else focus(rows, today))
    else:
        sys.exit(__doc__)

if __name__ == "__main__":
    main()
