#!/usr/bin/env python3
"""profil.py z-onboardingu <onboarding.json> <profil.json> | sprawdz <profil.json> | migruj <profil.json>"""
import json, os, re, shutil, sys
from szukaj import WZORY

PORTALE = {"rocketjobs.pl": "Rocket Jobs", "justjoin.it": "Just Join IT", "olx.pl": "OLX", "strony firm": "Strony karier firm"}

def lines(v):
    return [x.strip() for x in str(v or "").replace(",", "\n").split("\n") if x.strip()]

def migrate(p):
    """Stare źródła (nadawcy alertów) -> portale. Niczego nie usuwa: oryginał zostaje w zrodla_stare."""
    if p.get("wyszukiwanie") or "zrodla" not in p:
        return p
    q = {k: v for k, v in p.items() if k != "zrodla"}
    names = [PORTALE.get(x.lower(), x) for x in p["zrodla"]]
    ok = [n for n in names if n in (*PORTALE.values(), "pracuj.pl")]
    with open(WZORY, encoding="utf-8") as f:
        wide = [n for n, t in json.load(f).items() if "miasto" not in t]  # źródła bez własnej listy poszerzają wybór
    q["wyszukiwanie"] = {"portale": list(dict.fromkeys(ok + wide)) if ok else []}  # pusto = wszystkie domyślne
    q["zrodla_stare"] = p["zrodla"]
    return q

def from_onboarding(o, old=None):
    p = migrate(dict(old or {}))
    p.update(imie_nazwisko=o.get("name", ""), email=o.get("email", ""), telefon=o.get("phone", ""),
             miasto=o.get("city", ""), linkedin=o.get("linkedin", ""), jezyki=lines(o.get("langs")),
             role=lines(o.get("roles")))
    w = p.setdefault("wyszukiwanie", {})
    if o.get("sources"):
        w["portale"] = [PORTALE.get(x.lower(), x) for x in o["sources"] if "alerty" not in x]
    if lines(o.get("kw")):
        w["slowa"] = [{"rola": x, "pl": [x], "en": []} for x in dict.fromkeys(p["role"] + lines(o["kw"]))]
    p["filtry"] = {"tryb": o.get("mode", ""), "miasto": o.get("city", ""), "min_stawka": o.get("salary", ""),
                   "umowa": o.get("contract", ""), "wykluczenia": lines(o.get("no")),
                   "pomin_pracodawcow": list(dict.fromkeys(lines(o.get("employer")) + lines(o.get("skip")))), "stretch": o.get("stretch", "Tak") == "Tak"}
    if "goal" in o or "cel" not in p:
        p["cel"] = {"wybrane": [x.strip() for x in str(o.get("goal") or "").split(";") if x.strip()], "opis": o.get("goal_other", "")}
    p["portfolio"] = o.get("portfolio") or p.get("portfolio", "")
    p["tracker"] = {"typ": "notion" if o.get("tracker") == "Notion" else "sheets", "id": p.get("tracker", {}).get("id", "")}
    p["zasady"] = {**p.get("zasady", {}), "followup_dni": int(o.get("days") or 7), "godzina": o.get("run", ""),
                   "aplikowanie": o.get("apply", ""), "fokusy": o.get("focus", "")}
    n = p.get("narzedzia", {})
    p["narzedzia"] = {k: o.get(src) or n.get(k, "") for k, src in
                      (("poczta", "mail"), ("kalendarz", "cal"), ("przegladarka", "browser"))}
    p["folder_wybor"] = o.get("folder") or p.get("folder_wybor", "")
    p["pliki"] = {**p.get("pliki", {}), **{{"cv": "cv", "tpl": "szablon", "photo": "zdjecie"}.get(k, k): v
                  for k, v in (o.get("files") or {}).items()}}
    for k, v in (("fakty", []), ("wyksztalcenie", []), ("kursy", []), ("sciezki", []), ("zawsze_eksponuj", []), ("atuty_i_ryzyka", []),
                 ("wyglad", {}), ("klauzula", {})):
        p.setdefault(k, v)
    return p

def check(p):
    err = [f"brak pola: {k}" for k in ("imie_nazwisko", "email", "role", "fakty", "sciezki") if not p.get(k)]
    if p.get("email") and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]{2,}", p["email"].strip()):
        err.append("niepoprawny e-mail")
    if p.get("imie_nazwisko") and len(p["imie_nazwisko"].split()) < 2:
        err.append("imie_nazwisko: podaj imię i nazwisko")
    ids = [x.get("id") for f in p.get("fakty", []) for x in f.get("punkty", [])]
    if len(ids) != len(set(ids)) or not all(ids):
        err.append("punkty muszą mieć unikalne id")
    used = list(p.get("zawsze_eksponuj", [])) + [i for s in p.get("sciezki", []) for i in s.get("punkty_kluczowe", [])]
    err += [f"nieznane id punktu: {i}" for i in sorted(set(used) - set(ids))]
    for k in ("limit_ofert", "wysylka_dziennie", "limit_nowych_cv", "limit_sprawdzen"):
        v = p.get("zasady", {}).get(k, 1)
        if type(v) is not int or v < 1:
            err.append(f"zasady.{k}: liczba całkowita od 1")
    if (p.get("wyglad") or {}).get("uklad", "podstawowy") not in ("podstawowy", "klasyczny", "nowoczesny", "redakcyjny"):
        err.append("wyglad.uklad: podstawowy, klasyczny, nowoczesny albo redakcyjny")
    days = p.get("zasady", {}).get("dni_wysylki", [1])
    if type(days) is not list or not days or not set(map(str, days)) <= set("1234567"):
        err.append("zasady.dni_wysylki: lista dni 1-7 (1 = poniedziałek)")
    return err

def main(a):
    if a[0] == "z-onboardingu":
        try:
            old = json.load(open(a[2], encoding="utf-8"))
        except FileNotFoundError:
            old = None
        json.dump(from_onboarding(json.load(open(a[1], encoding="utf-8")), old),
                  open(a[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("zapisano", a[2])
    elif a[0] == "sprawdz":
        e = check(json.load(open(a[1], encoding="utf-8")))
        print("\n".join(e) or "profil OK"); sys.exit(bool(e))
    elif a[0] == "migruj":
        p = json.load(open(a[1], encoding="utf-8")); q = migrate(p)
        if q is p:
            print("bez zmian"); return
        backup = a[1] + ".kopia"
        if os.path.exists(backup):
            sys.exit(f"{backup} już istnieje; przenieś go, zanim ponowisz")
        shutil.copy2(a[1], backup)
        json.dump(q, open(a[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("przeniesiono, kopia:", backup)
    else:
        sys.exit(__doc__)

if __name__ == "__main__":
    main(sys.argv[1:])
