#!/usr/bin/env python3
"""biblioteka.py porownaj <profil.json> <folder_cv> <szablony.json> - porównuje szablony treści CV z gotowymi CV.
Szablon (jeden na ofertę): {firma, stanowisko, sciezka, jezyk, naglowek, podsumowanie, punkty: [id od najważniejszego],
konieczne: [id pod wymagania konieczne], kompetencje: [ze ścieżki]}
decyzja: gotowe | blisko (konieczne są, reszta się różni) | nowe. Rejestr <folder_cv>/biblioteka.json prowadzi cv.py."""
import datetime as dt, hashlib, json, os, sys
from plan import rules

PROG = 80  # procent elementów szablonu, od którego gotowe CV idzie bez zmian
MAX_PUNKTOW = 12  # tyle mieści się w CV na 2 strony; dłuższe i tak odrzuci cv.py

def fingerprint(p, path_id, base):
    """Zmiana faktów, ścieżki, kontaktu, wyglądu lub zdjęcia unieważnia gotowe CV."""
    path = next((s for s in p["sciezki"] if s["id"] == path_id), None)
    data = [path] + [p.get(k) for k in ("imie_nazwisko", "email", "telefon", "miasto", "linkedin", "jezyki", "fakty", "portfolio", "wyksztalcenie", "kursy",
                                       "zawsze_eksponuj", "wyglad", "klauzula", "zdjecie")]
    h = hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True).encode())
    photo = os.path.join(base, p.get("zdjecie") or "")
    if os.path.isfile(photo):
        h.update(open(photo, "rb").read())
    return h.hexdigest()[:16]

def load(folder):
    try:
        return json.load(open(os.path.join(folder, "biblioteka.json"), encoding="utf-8"))
    except FileNotFoundError:
        return []

def register(folder, entry):
    lib = [e for e in load(folder) if e["id"] != entry["id"]] + [entry]
    with open(os.path.join(folder, "biblioteka.json"), "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False, indent=1)

def check_template(p, t):
    """Szablon korzysta wyłącznie z profilu: nic nowego nie da się tu dopisać."""
    known = {x["id"] for f in p["fakty"] for x in f["punkty"]}
    path = next((s for s in p["sciezki"] if s["id"] == t.get("sciezka")), None)
    who = f"{t.get('firma')} / {t.get('stanowisko')}"
    if not path:
        sys.exit(f"{who}: nieznana ścieżka {t.get('sciezka')}")
    if not t.get("punkty") or not t.get("naglowek"):
        sys.exit(f"{who}: szablon wymaga pól naglowek i punkty; najpierw szablon, potem porównanie")
    bad = (set(t["punkty"]) | set(t.get("konieczne", []))) - known
    bad |= set(t.get("kompetencje", [])) - set(path.get("kompetencje", []))
    if bad:
        sys.exit(f"{who}: tego nie ma w profilu: " + ", ".join(sorted(bad)))
    return {**t, "jezyk": t.get("jezyk", "pl"), "konieczne": t.get("konieczne", []), "kompetencje": t.get("kompetencje", []),
            "punkty": list(dict.fromkeys(t["punkty"] + t.get("konieczne", []) + p.get("zawsze_eksponuj", [])))}

def compare(t, cv):
    """Element po elemencie: co z szablonu jest w gotowym CV, a czego brakuje."""
    plan = [("punkt", x) for x in t["punkty"]] + [("kompetencja", x) for x in t["kompetencje"]]
    has = {("punkt", x) for x in cv["punkty"]} | {("kompetencja", x) for x in cv.get("kompetencje", [])}
    lack = [x for x in plan if x not in has]
    norm = lambda x: " ".join((x or "").lower().split())
    return {"cv": cv["id"], "zgodnosc": round(100 * (len(plan) - len(lack)) / len(plan)),
            "brak_koniecznych": [x for x in t["konieczne"] if x not in cv["punkty"]],
            "brak": [x for _, x in lack], "nadmiar": [x for x in cv["punkty"] if x not in t["punkty"]],
            "naglowek_zgodny": norm(t["naglowek"]) == norm(cv.get("naglowek")),
            "naglowek_cv": cv.get("naglowek", ""), "podsumowanie_cv": cv.get("podsumowanie", "")}

def verdict(c):
    if c["brak_koniecznych"]:
        return "nowe"
    return "gotowe" if c["naglowek_zgodny"] and c["zgodnosc"] >= PROG else "blisko"

def match(p, base, folder, templates):
    paths = {s["id"] for s in p["sciezki"]}
    lib = [e for e in load(folder) if e["sciezka"] in paths and os.path.isfile(os.path.join(folder, e["plik"]))
           and e["odcisk"] == fingerprint(p, e["sciezka"], base)]
    rank = {"gotowe": 0, "blisko": 1, "nowe": 2}
    offers, new = [], []
    for t in (check_template(p, x) for x in templates):
        res = {k: t.get(k, "") for k in ("firma", "stanowisko")}
        # porównanie ze wszystkimi CV w tym języku, także z innych ścieżek
        cmp = sorted(((rank[verdict(c)], -c["zgodnosc"], len(c["nadmiar"]), c, e) for e in lib if e["jezyk"] == t["jezyk"]
                      for c in [compare(t, e)]), key=lambda x: x[:3])
        best = cmp[0] if cmp else None
        res.update(decyzja=verdict(best[3]) if best else "nowe", porownanie=best[3] if best else None)
        if res["decyzja"] != "nowe":
            offers.append({**res, "plik": os.path.join(folder, best[4]["plik"])})
            continue
        for g in new:  # zbliżone szablony dzielą jedno nowe CV
            same = (g["sciezka"], g["jezyk"], g["naglowek"].lower()) == (t["sciezka"], t["jezyk"], t["naglowek"].lower())
            if same and len(set(g["punkty"]) | set(t["punkty"])) <= MAX_PUNKTOW:
                for k in ("punkty", "kompetencje"):
                    g[k] += [x for x in t[k] if x not in g[k]]
                g["oferty"].append(t.get("firma", ""))
                break
        else:
            new.append({**{k: t.get(k, "") for k in ("sciezka", "jezyk", "naglowek", "podsumowanie")}, "zakres": "cv",
                        "punkty": list(t["punkty"]), "kompetencje": list(t["kompetencje"]), "oferty": [t.get("firma", "")]})
        offers.append(res)
    new.sort(key=lambda g: -len(g["oferty"]))
    made = sum(e.get("data") == dt.date.today().isoformat() for e in load(folder))
    left = max(0, rules(p)["limit_nowych_cv"] - made)  # limit dzienny, wspólny dla wszystkich przebiegów
    return {"oferty": offers, "nowe_cv": new[:left], "nowe_cv_na_jutro": new[left:]}

if __name__ == "__main__":
    if len(sys.argv) != 5 or sys.argv[1] != "porownaj":
        sys.exit(__doc__)
    prof, folder, templates = sys.argv[2:]
    rd = lambda f: json.load(open(f, encoding="utf-8"))
    print(json.dumps(match(rd(prof), os.path.dirname(os.path.abspath(prof)), folder, rd(templates)), ensure_ascii=False, indent=1))
