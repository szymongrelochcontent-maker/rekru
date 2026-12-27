#!/usr/bin/env python3
"""Baza firm (karta Obserwowane, eksport do CSV): czytamy oferty u źródła, z publicznych list w systemach rekrutacyjnych firm.
firmy.py ucz <firmy.csv> <oferty.json> [--typ T] - dopisuje firmy rozpoznane po linkach ofert
   | pobierz <firmy.csv> <profil.json> <wynik.json> [--dzis D] - czyta listy firm, na które przyszła kolej
   | naglowki"""
import argparse, csv, datetime as dt, json, os, re, sys
import urllib.error, urllib.request, urllib.robotparser
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
from szukaj import settings
from tracker import date, firm, plain, role

KOL = ["firma", "typ", "system", "slug", "strona", "stan", "ostatnio", "trafienia", "sygnal", "kontakt", "uwagi"]
# system: (wzór adresu oferty, publiczna lista JSON albo "" gdy zostaje wyszukiwarka)
SYSTEMY = {
    "greenhouse": (r"^(?:job-)?boards(?:\.eu)?\.greenhouse\.io/([^/?#]+)", "https://boards-api.greenhouse.io/v1/boards/{s}/jobs"),
    "lever": (r"^jobs\.lever\.co/([^/?#]+)", "https://api.lever.co/v0/postings/{s}?mode=json"),
    "lever-eu": (r"^jobs\.eu\.lever\.co/([^/?#]+)", "https://api.eu.lever.co/v0/postings/{s}?mode=json"),
    "ashby": (r"^jobs\.ashbyhq\.com/([^/?#]+)", "https://api.ashbyhq.com/posting-api/job-board/{s}"),
    "recruitee": (r"^([a-z0-9-]+)\.recruitee\.com", "https://{s}.recruitee.com/api/offers/"),
    "workable": (r"^apply\.workable\.com/([^/?#]+)", "https://apply.workable.com/api/v1/widget/accounts/{s}"),
    "smartrecruiters": (r"^jobs\.smartrecruiters\.com/([^/?#]+)", ""),  # robots.txt zabrania czytania listy
    "teamtailor": (r"^([a-z0-9-]+)\.teamtailor\.com", ""),
    "traffit": (r"^([a-z0-9-]+)\.traffit\.com", ""),
}
POZA = {"www", "app", "api", "career", "careers", "jobs", "embed", "blog", "help"}
MIASTA = {"warszawa": ["warsaw"], "krakow": ["cracow"]}  # pozostałe różnią się tylko znakami
SZEROKO = r"\b(poland|polska|europe|europa|eu|emea|cee|worldwide|anywhere|global)\b"
AGENT = "asystent-rekrutacji"

def recognize(link):
    u = urlsplit(link if "//" in str(link) else "//" + str(link or ""))
    s = u.netloc.lower().removeprefix("www.") + u.path
    for name, (pattern, _) in SYSTEMY.items():
        m = re.match(pattern, s, re.I)
        if m and m[1].lower() not in POZA:
            return name, m[1]
    return None, None

def read(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (r.get(k) or "").strip() for k in KOL} for r in csv.DictReader(f)]

def write(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, KOL); w.writeheader(); w.writerows({k: r.get(k, "") for k in KOL} for r in rows)

def learn(rows, offers, kind="pracodawca"):
    """Każda oferta z firmowego systemu dokłada firmę do bazy; znaną firmę bez systemu uzupełnia."""
    new = []
    for o in offers:
        system, slug = recognize(o.get("link"))
        if not system or any((r["system"], r["slug"].lower()) == (system, slug.lower()) for r in rows):
            continue
        same = next((r for r in rows if not r["system"] and firm(r["firma"]) and firm(r["firma"]) == firm(o.get("firma"))), None)
        if same:
            same.update(system=system, slug=slug)
            continue
        r = {**dict.fromkeys(KOL, ""), "firma": o.get("firma") or slug, "typ": kind, "system": system, "slug": slug, "stan": "aktywna"}
        rows.append(r); new.append(r["firma"])
    return new

def due(rows, today):
    """Firmy z trafieniem co 2 dni, pozostałe raz w tygodniu; najdawniej czytane najpierw."""
    out = []
    for r in rows:
        if r["stan"] not in ("", "aktywna") or not SYSTEMY.get(r["system"], ("", ""))[1]:
            continue
        last, hit = date(r["ostatnio"]), int(r["trafienia"] or 0) > 0
        if not last or (today - last).days >= (2 if hit else 7):
            out.append((not hit, last or dt.date.min, r))
    return [r for *_, r in sorted(out, key=lambda x: x[:2])]

def feed(r):
    return SYSTEMY[r["system"]][1].replace("{s}", r["slug"])

def day(v):
    """ISO, 'RRRR-MM-DD gg:mm:ss UTC' albo milisekundy (Lever)."""
    if isinstance(v, (int, float)):
        return dt.datetime.fromtimestamp(v / 1000, dt.timezone.utc).date()
    return date(v)

def parse(system, data):
    """Różne formaty -> (stanowisko, miejsce, zdalnie, link, opublikowano, koniec naboru)."""
    if system == "greenhouse":
        return [(j["title"], (j.get("location") or {}).get("name", ""), False, j["absolute_url"], j.get("first_published"), j.get("application_deadline")) for j in data["jobs"]]
    if system.startswith("lever"):
        return [(j["text"], " / ".join((j.get("categories") or {}).get("allLocations") or [(j.get("categories") or {}).get("location") or ""]),
                 j.get("workplaceType") == "remote", j["hostedUrl"], j.get("createdAt"), None) for j in data]
    if system == "ashby":
        return [(j["title"], " / ".join([j.get("location") or ""] + [x.get("location", "") for x in j.get("secondaryLocations") or []]),
                 bool(j.get("isRemote")), j["jobUrl"], j.get("publishedAt"), None) for j in data["jobs"] if j.get("isListed", True)]
    if system == "recruitee":
        return [(j.get("title") or j.get("position") or j.get("slug"), j.get("location") or "", bool(j.get("remote")), j["careers_url"], j.get("published_at"), j.get("close_at"))
                for j in data["offers"] if j.get("status", "published") == "published"]
    if system == "workable":
        return [(j["title"], ", ".join(x for x in (j.get("city"), j.get("country")) if x), bool(j.get("telecommuting")), j.get("url") or j.get("shortlink"), j.get("published_on"), None) for j in data["jobs"]]
    raise ValueError(system)

def fits_place(place, remote, w):
    t = plain(place)
    cities = [c for x in w["lokalizacje"] for c in [plain(x)] + MIASTA.get(plain(x), [])]
    if any(re.search(rf"\b{re.escape(c)}\b", t) for c in cities):
        return True
    remote = remote or bool(re.search(r"remote|zdaln", t))
    bare = not re.sub(r"remote|zdalnie|praca zdalna|[^a-z]", "", t)
    return bool(w["zdalnie"] and remote and (bare or re.search(SZEROKO, t)))

def fits_role(title, w):
    words = [role(x) for s in w["slowa"] for x in s.get("pl", []) + s.get("en", [])]
    return any(x and x <= role(title) for x in words)

def offers_of(r, data, w, today):
    out, all_ = [], parse(r["system"], data)
    for title, place, remote, link, published, end in all_:
        if fits_role(title, w) and fits_place(place, remote, w):
            o = {"firma": r["firma"], "stanowisko": title, "tryb": "zdalnie" if remote else "", "link": link, "zrodlo": "Lista firmy",
                 "wiek_dni": 0, "uwagi": f"miejsce: {place}" + (f"; opublikowano {day(published)}" if day(published) else "")}
            if day(end):
                o["wygasa"] = day(end).isoformat()
            out.append(o)
    return out, len(all_)

ROBOTS = {}
def allowed(url):
    host = "{0.scheme}://{0.netloc}".format(urlsplit(url))
    if host not in ROBOTS:
        rp = urllib.robotparser.RobotFileParser()
        try:
            with urllib.request.urlopen(urllib.request.Request(host + "/robots.txt", headers={"User-Agent": AGENT}), timeout=15) as f:
                rp.parse(f.read().decode("utf-8", "ignore").splitlines())
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                rp.disallow_all = True
            else:
                rp.allow_all = True
        ROBOTS[host] = rp
    return ROBOTS[host].can_fetch(AGENT, url)

def get(r):
    try:
        if not allowed(feed(r)):
            return "zakaz", None
        with urllib.request.urlopen(urllib.request.Request(feed(r), headers={"User-Agent": AGENT}), timeout=25) as f:
            return "ok", json.load(f)
    except urllib.error.HTTPError as e:
        return ("brak" if e.code in (404, 410) else "blad"), None
    except (OSError, ValueError):
        return "siec", None  # brak dostępu z powłoki: adres idzie do narzędzia pobierania stron

def fetch_all(rows, p, today, getter=get):
    w = settings(p)[0]
    queue, found, hand, bad = due(rows, today), [], [], []
    with ThreadPoolExecutor(8) as ex:
        results = list(ex.map(getter, queue[:300]))
    read_n = jobs = 0
    for r, (state, data) in zip(queue, results):
        if state == "ok":
            try:
                got, n = offers_of(r, data, w, today)
            except (KeyError, TypeError, ValueError, AttributeError):
                bad.append(f"{r['firma']}: nieznany format"); continue
            read_n += 1; jobs += n; found += got
            r["ostatnio"], r["trafienia"] = today.isoformat(), str(int(r["trafienia"] or 0) + len(got))
        elif state == "brak":
            r["stan"] = "zły adres"; bad.append(f"{r['firma']}: lista nie istnieje")
        elif state == "siec":
            hand.append({"firma": r["firma"], "url": feed(r)})
        else:
            bad.append(f"{r['firma']}: {'robots.txt zabrania' if state == 'zakaz' else 'błąd serwera'}")
    n = w["limit_firm"]
    return found, {"przeczytane_firmy": read_n, "wszystkie_ogloszenia": jobs, "pasujace": len(found), "do_pobrania_recznie": hand[:n],
                   "na_kolejne_dni": len(hand[n:]) + len(queue[300:]), "problemy": bad}

def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("cmd", choices=["ucz", "pobierz", "naglowki"]); ap.add_argument("files", nargs="*")
    ap.add_argument("--typ", default="pracodawca"); ap.add_argument("--dzis", default=dt.date.today().isoformat())
    a = ap.parse_args(); today = date(a.dzis)
    if a.cmd == "naglowki":
        print(",".join(KOL)); return
    if len(a.files) != (2 if a.cmd == "ucz" else 3) or not today:
        sys.exit(__doc__)
    rows = read(a.files[0])
    with open(a.files[1], encoding="utf-8") as f:
        data = json.load(f)
    if a.cmd == "ucz":
        res = {"nowe_firmy": learn(rows, data, a.typ), "razem": len(rows)}
    else:
        found, res = fetch_all(rows, data, today)
        with open(a.files[2], "w", encoding="utf-8") as f:
            json.dump(found, f, ensure_ascii=False, indent=1)
    write(a.files[0], rows)
    print(json.dumps(res, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
