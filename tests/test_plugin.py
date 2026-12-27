import csv, json, os, subprocess, sys, tempfile, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, "tests", "dane")
TMP = tempfile.mkdtemp(); fails = []

def run(script, *a, ok=True):
    r = subprocess.run([sys.executable, os.path.join(R, "scripts", script), *a], capture_output=True, text=True)
    if ok and r.returncode: fails.append(f"{script} {a[0]}: {r.stderr or r.stdout}")
    return r

def check(name, cond):
    print(("OK   " if cond else "BŁĄD ") + name)
    if not cond: fails.append(name)

def tmp(name, obj):
    p = os.path.join(TMP, name); json.dump(obj, open(p, "w", encoding="utf-8"), ensure_ascii=False); return p

tr = os.path.join(TMP, "tracker.csv")
rep = json.loads(run("tracker.py", "import", os.path.join(D, "stary-tracker.csv"), tr).stdout)
check("import zachowuje wszystkie wiersze", rep["zapisane"] == 5)
check("stary status zgłoszony, nie zgubiony", rep["nieznane_statusy"] == [{"firma": "Epsilon", "status": "Wysłane"}])
offers = [{"firma": "Alfa", "stanowisko": "Customer Success Manager", "link": ""},
          {"firma": "Beta", "stanowisko": "Account Manager"},
          {"firma": "Gamma", "stanowisko": "Head of Support"},
          {"firma": "Zeta", "stanowisko": "Customer Success Manager"},
          {"firma": "Zeta Sp. z o.o.", "stanowisko": "Customer Success Manager (m/f/d)"}]
res = [x["wynik"] for x in json.loads(run("tracker.py", "duplikaty", tr, tmp("o.json", offers)).stdout)]
check("duplikaty " + str(res), res == ["duplikat", "duplikat", "do_decyzji", "nowa", "duplikat"])
f = [x["firma"] for x in json.loads(run("tracker.py", "followupy", tr, "--dzis", "2026-12-23").stdout)]
check("followup tylko tam, gdzie cisza i jest adresat " + str(f), f == ["Beta (Account Manager)"])
fo = [x["firma"] for x in json.loads(run("tracker.py", "fokusy", tr, "--dzis", "2026-12-23").stdout)]
check("fokusy: najpierw termin, bez zamkniętych " + str(fo), fo == ["Gamma"])

onb = {"name": "Jan Testowy", "email": "j@example.com", "roles": "CSM\nTeam Leader", "skip": "Obecna Firma", "stretch": "Nie", "days": "5", "tracker": "Google Sheets"}
out = os.path.join(TMP, "p.json"); run("profil.py", "z-onboardingu", tmp("onb.json", onb), out); p = json.load(open(out))
check("onboarding -> profil", p["role"] == ["CSM", "Team Leader"] and p["filtry"]["pomin_pracodawcow"] == ["Obecna Firma"] and p["filtry"]["stretch"] is False and p["zasady"]["followup_dni"] == 5)
check("profil testowy poprawny", run("profil.py", "sprawdz", os.path.join(D, "profil.json")).returncode == 0)

order = {"firma": "Alfa", "stanowisko": "Customer Success Manager", "data": "2026-12-23", "jezyk": "pl", "sciezka": "csm", "punkty": ["a2", "a3", "b1"],
         "list": ["Dzień dobry,", "aplikuję na stanowisko Customer Success Manager. Prowadzę portfel 45 klientów biznesowych i skróciłem wdrożenie z 21 do 14 dni.", "Chętnie opowiem więcej w rozmowie.", "Pozdrawiam\nJan Testowy"]}
prof = os.path.join(D, "profil.json"); folder = os.path.join(TMP, "pliki")
r = run("cv.py", prof, tmp("z.json", order), folder); print(r.stdout)
files = sorted(os.listdir(os.path.join(folder, "Customer Success Manager-Alfa")))
check("4 pliki o właściwych nazwach", len(files) == 4 and files[0].startswith("Jan Testowy - Customer Success Manager - Alfa - 2026-12-23 - "))
en = dict(order, stanowiska_en={"f1": "Customer Specialist", "f2": "Consultant"}, kompetencje_en=["customer onboarding", "retention and renewals", "ticket handling", "spreadsheet analysis"], jezyki_en=["Polish (native)", "English B2"], jezyk="en", firma="Zeta", list=["Hello,", "I manage 45 business clients."], podsumowanie="4 years with business clients.",
          punkty_en={"a1": {"etykieta": "Portfolio", "tekst": "I manage 45 business clients"}, "a2": {"etykieta": "Onboarding", "tekst": "cut onboarding from 21 to 14 days"},
                     "a3": {"etykieta": "Knowledge base", "tekst": "wrote 30 help articles"}, "b1": {"etykieta": "Support", "tekst": "phone and email support"}})
run("cv.py", prof, tmp("en.json", en), folder)
for name, bad in (("nowe id faktu", dict(order, punkty=["zzz"])), ("zmyślona liczba", dict(order, list=["Zwiększyłem retencję o 25%."])),
                  ("EN bez tłumaczenia", dict(order, jezyk="en"))):
    check("odrzuca: " + name, run("cv.py", prof, tmp("bad.json", bad), folder, ok=False).returncode != 0)
check("brak danych testowego kandydata poza tests/", all(h.startswith("tests") or h == "assets/onboarding.html" for h in [l.split(":")[0] for l in run("prywatnosc.py", prof, R, ok=False).stdout.splitlines()]))
shutil.copytree(folder, "/tmp/test-cv", dirs_exist_ok=True)
print("\nWYNIK:", "wszystko przeszło" if not fails else fails); sys.exit(bool(fails))
