#!/usr/bin/env python3
"""biblioteka.py dobierz <profil.json> <folder_cv> <oferty.json> - które gotowe CV pasuje, a gdzie potrzebne jest nowe.
Oferty: [{firma, stanowisko, sciezka, jezyk, konieczne: [id punktów pokrywających wymagania konieczne]}]
Rejestr <folder_cv>/biblioteka.json prowadzi cv.py."""
import hashlib, json, os, sys

MAX_PUNKTOW = 12  # tyle mieści się w CV na 2 strony; dłuższe i tak odrzuci cv.py

def fingerprint(p, path_id, base):
    """Zmiana faktów, ścieżki, kontaktu, wyglądu lub zdjęcia unieważnia gotowe CV."""
    path = next((s for s in p["sciezki"] if s["id"] == path_id), None)
    data = [path] + [p.get(k) for k in ("imie_nazwisko", "email", "telefon", "miasto", "linkedin", "jezyki", "fakty",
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

def match(p, base, folder, offers):
    known = {x["id"] for f in p["fakty"] for x in f["punkty"]}
    paths = {s["id"]: s for s in p["sciezki"]}
    lib = [e for e in load(folder) if e["sciezka"] in paths and os.path.isfile(os.path.join(folder, e["plik"]))
           and e["odcisk"] == fingerprint(p, e["sciezka"], base)]
    ready, new = [], []
    for o in offers:
        need, lang = set(o.get("konieczne", [])), o.get("jezyk", "pl")
        if o["sciezka"] not in paths or need - known:
            sys.exit(f"{o.get('firma')}: nieznana ścieżka lub id punktu: {o['sciezka']} {sorted(need - known)}")
        name = {k: o.get(k, "") for k in ("firma", "stanowisko")}
        fit = [e for e in lib if (e["sciezka"], e["jezyk"]) == (o["sciezka"], lang) and need <= set(e["punkty"])]
        if fit:
            best = min(fit, key=lambda e: len(e["punkty"]))  # najmniej treści nie na temat
            ready.append({**name, "cv": best["id"], "plik": os.path.join(folder, best["plik"])})
            continue
        # jedno nowe CV ma obsłużyć jak najwięcej ofert z tej samej ścieżki
        core = set(paths[o["sciezka"]].get("punkty_kluczowe", [])) | set(p.get("zawsze_eksponuj", []))
        for g in new:
            if (g["sciezka"], g["jezyk"]) == (o["sciezka"], lang) and (
                    need <= set(g["punkty"]) or len(need | set(g["punkty"])) <= MAX_PUNKTOW):
                g["punkty"] += sorted(need - set(g["punkty"])); g["oferty"].append(name)
                break
        else:
            keys = list(dict.fromkeys(paths[o["sciezka"]].get("punkty_kluczowe", []) + sorted(core | need)))
            new.append({"sciezka": o["sciezka"], "jezyk": lang, "punkty": keys, "oferty": [name]})
    new.sort(key=lambda g: -len(g["oferty"]))
    return {"gotowe": ready, "nowe_cv": new}

if __name__ == "__main__":
    if len(sys.argv) != 5 or sys.argv[1] != "dobierz":
        sys.exit(__doc__)
    prof, folder, offers = sys.argv[2:]
    rd = lambda f: json.load(open(f, encoding="utf-8"))
    print(json.dumps(match(rd(prof), os.path.dirname(os.path.abspath(prof)), folder, rd(offers)), ensure_ascii=False, indent=1))
