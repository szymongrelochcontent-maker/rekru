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
html = open(os.path.join(R, "assets/onboarding.html"), encoding="utf-8").read()
check("języki w polu jednoliniowym rozdziela przecinek, nie nowa linia", "tagName==='INPUT'?', ':" in html)
mk = json.load(open(os.path.join(R, ".claude-plugin/marketplace.json"), encoding="utf-8"))["plugins"][0]
check("repo jest źródłem instalacji pluginu", mk["name"] == json.load(open(os.path.join(R, ".claude-plugin/plugin.json"), encoding="utf-8"))["name"] and mk["source"] == "./")
sys.path.insert(0, os.path.join(R, "scripts")); import tracker as TR
pul = open(os.path.join(R, "assets/pulpit.html"), encoding="utf-8").read()
check("pulpit zna wszystkie statusy i nie zawiera arkusza", all(f"['{s}'," in pul for s in TR.STATUSY) and "spreadsheets/d/1" not in pul)
import datetime as _dt
_d = _dt.date(2026, 12, 27); _w = lambda **k: dict({"status": "CV wysłane", "kontakt": "x@example.com"}, **k)
check("archiwum po 45 dniach", [TR.archived(r, _d) for r in (_w(ostatnia_zmiana="2026-11-11"), _w(ostatnia_zmiana="2026-11-12"), _w(ostatnia_zmiana="2026-09-01", termin="2026-12-28"), _w(), _w(ostatnia_zmiana="2026-09-01", status="Odrzucone"))] == [True, False, False, False, False])
onb_html = open(os.path.join(R, "assets/onboarding.html"), encoding="utf-8").read()
check("klient nie widzi przycisku danych testowych", 'id="demo" type="button" hidden' in onb_html)
check("tracker i pulpit znają link do rozmowy", TR.KOL[-1] == "rozmowa" and "r.rozmowa" in pul)
check("zatrudnienie zamyka rekrutację", not TR.focus([_w(ostatnia_zmiana="2026-12-26", status="Zatrudnienie", termin="2026-12-28")], _d) and not TR.archived(_w(ostatnia_zmiana="2026-09-01", status="Zatrudnienie"), _d))
check("archiwum bez followupów i fokusów", not TR.followups([_w(ostatnia_zmiana="2026-09-01")], _d, 7) and not TR.focus([_w(ostatnia_zmiana="2026-09-01", status="In Progress")], _d))
check("profil testowy poprawny", run("profil.py", "sprawdz", os.path.join(D, "profil.json")).returncode == 0)

order = {"firma": "Alfa", "stanowisko": "Customer Success Manager", "data": "2026-12-23", "jezyk": "pl", "sciezka": "csm", "punkty": ["a2", "a3", "b1"],
         "list": ["Dzień dobry,", "aplikuję na stanowisko Customer Success Manager. Prowadzę portfel 45 klientów biznesowych i skróciłem wdrożenie z 21 do 14 dni.", "Chętnie opowiem więcej w rozmowie.", "Pozdrawiam\nJan Testowy"]}
sys.path.insert(0, os.path.join(R, "scripts")); import tracker as T, datetime as dt
dni = ["2026-08-18", "18.08.2026", "18/08/2026", "08/18/2026", "August 18, 2026", "18 August 2026", "18 sierpnia 2026",
       "18 września 2026", "August 18, 2026 2:30 PM"]
got = [str(T.date(x)) for x in dni]
check("daty w formatach z eksportów", got == ["2026-08-18"] * 7 + ["2026-09-18", "2026-08-18"])
check("dwuznaczna i błędna data nie są zgadywane", T.date("03/04/2026") is None and T.date("31.02.2026") is None and T.date("jutro") is None)
csvp = os.path.join(TMP, "d.csv"); open(csvp, "w", encoding="utf-8").write(
    "firma,stanowisko,status,data_aplikacji,kontakt,termin\nA,CSM,CV wysłane,\"August 1, 2026\",x@a.pl,\nB,CSM,CV wysłane,01.08.2026,x@b.pl,kiedyś\n")
r = run("tracker.py", "followupy", csvp, "--dzis", "2026-08-20")
check("followup przy dacie opisowej, ostrzeżenie o nieczytelnej", [x["firma"] for x in json.loads(r.stdout)] == ["A"] and "kiedyś" in r.stderr)
base = [{"firma": "Acme", "stanowisko": "CSM", "link": "https://jobs.example.com/apply?id=1"}]
kind = lambda firma, rola, link: T.compare({"firma": firma, "stanowisko": rola, "link": link}, base)[0]
check("inny numer oferty w linku to nie duplikat", kind("Inna", "Analityk", "https://jobs.example.com/apply?id=2") == "nowa")
check("parametry śledzące ignorowane", kind("Acme", "CSM", "https://www.jobs.example.com/apply/?utm_source=x&id=1") == "duplikat")
check("ten sam link, inna rola: do decyzji", kind("Acme", "Analityk", base[0]["link"]) == "do_decyzji")
check("linki LinkedIn z alertu i z przeglądarki", T.url("https://www.linkedin.com/comm/jobs/view/123/?trackingId=a") == T.url("https://linkedin.com/jobs/search/?currentJobId=123"))
full = dict(onb, mail="Gmail", cal="Bez kalendarza", browser="Wypełniam sam", folder="Utwórz folder",
            files={"cv": {"id": "1", "name": "cv.pdf"}, "tpl": {"id": "2", "name": "s.pdf"}})
out2 = os.path.join(TMP, "p2.json"); run("profil.py", "z-onboardingu", tmp("full.json", full), out2); q = json.load(open(out2))
check("onboarding zachowuje narzędzia, folder i pliki", q["narzedzia"] == {"poczta": "Gmail", "kalendarz": "Bez kalendarza", "przegladarka": "Wypełniam sam"} and q["folder_wybor"] == "Utwórz folder" and q["pliki"]["szablon"]["id"] == "2")
run("profil.py", "z-onboardingu", tmp("onb.json", onb), out2); q = json.load(open(out2))
check("ponowny zapis bez tych pól ich nie kasuje", q["narzedzia"]["kalendarz"] == "Bez kalendarza" and q["pliki"]["cv"]["id"] == "1")

g = dict(onb, goal="Przebranżowienie; Pilnie nowa praca (np. po restrukturyzacji)", goal_other="do UX", contract="UoP, UZ, Freelance", employer="Obecna Firma", skip="Inna", portfolio="https://example.com/p")
out3 = os.path.join(TMP, "p3.json"); run("profil.py", "z-onboardingu", tmp("g.json", g), out3); q = json.load(open(out3))
check("cel, forma rozliczenia, portfolio i obecny pracodawca w profilu", q["cel"] == {"wybrane": ["Przebranżowienie", "Pilnie nowa praca (np. po restrukturyzacji)"], "opis": "do UX"} and q["filtry"]["umowa"] == "UoP, UZ, Freelance" and q["filtry"]["pomin_pracodawcow"] == ["Obecna Firma", "Inna"] and q["portfolio"] == "https://example.com/p")
cele = open(os.path.join(R, "references/cele.md"), encoding="utf-8").read(); import re
goals = re.findall(r'name="gl" id="gl\d+" value="([^"]+)"', html)
check("każdy cel z formularza ma zasady", len(goals) == 8 and all(f"| {x.split(' (')[0]} |" in cele for x in goals))
bad = run("profil.py", "sprawdz", tmp("zle.json", {**json.load(open(os.path.join(D, "profil.json"), encoding="utf-8")), "email": "Testowy", "imie_nazwisko": "Jan"}), ok=False)
check("błędny e-mail i samo imię zgłoszone", "niepoprawny e-mail" in bad.stdout and "imię i nazwisko" in bad.stdout)

prof = os.path.join(D, "profil.json"); folder = os.path.join(TMP, "pliki")
r = run("cv.py", prof, tmp("z.json", order), folder); print(r.stdout)
files = sorted(os.listdir(os.path.join(folder, "Customer Success Manager-Alfa")))
check("4 pliki o właściwych nazwach", len(files) == 4 and files[0].startswith("Jan Testowy - Customer Success Manager - Alfa - 2026-12-23 - "))
en = dict(order, stanowiska_en={"f1": "Customer Specialist", "f2": "Consultant"}, kompetencje_en=["customer onboarding", "retention and renewals", "ticket handling", "spreadsheet analysis"], jezyki_en=["Polish (native)", "English B2"], jezyk="en", firma="Zeta", list=["Hello,", "I manage 45 business clients."], podsumowanie="4 years with business clients.",
          punkty_en={"a1": {"etykieta": "Portfolio", "tekst": "I manage 45 business clients"}, "a2": {"etykieta": "Onboarding", "tekst": "cut onboarding from 21 to 14 days"},
                     "a3": {"etykieta": "Knowledge base", "tekst": "wrote 30 help articles"}, "b1": {"etykieta": "Support", "tekst": "phone and email support"}})
run("cv.py", prof, tmp("en.json", en), folder)
import docx
edu = {**json.load(open(prof, encoding="utf-8")), "wyksztalcenie": [{"uczelnia": "Uczelnia Przykładowa", "kierunek": "Zarządzanie", "okres": "2016 – 2019"}], "kursy": ["Kurs Wzorcowy"], "zdjecie": ""}
run("cv.py", tmp("edu.json", edu), tmp("z2.json", dict(order, firma="Edu")), folder)
ed_dir = os.path.join(folder, "Customer Success Manager-Edu"); txt = "\n".join(x.text for f in os.listdir(ed_dir) if f.endswith("CV.docx") for x in docx.Document(os.path.join(ed_dir, f)).paragraphs)
check("CV zawiera wykształcenie i kursy", "Uczelnia Przykładowa, Zarządzanie, 2016 – 2019" in txt and "Kurs Wzorcowy" in txt)
check("EN bez tłumaczenia wykształcenia odrzucone", run("cv.py", tmp("edu.json", edu), tmp("en2.json", en), folder, ok=False).returncode != 0)
for name, bad in (("nowe id faktu", dict(order, punkty=["zzz"])), ("zmyślona liczba", dict(order, list=["Zwiększyłem retencję o 25%."])),
                  ("EN bez tłumaczenia", dict(order, jezyk="en"))):
    check("odrzuca: " + name, run("cv.py", prof, tmp("bad.json", bad), folder, ok=False).returncode != 0)
check("brak danych testowego kandydata poza tests/", all(h.startswith("tests") or h == "assets/onboarding.html" for h in [l.split(":")[0] for l in run("prywatnosc.py", prof, R, ok=False).stdout.splitlines()]))

# układy CV
import re as _re, subprocess as _sp
from docx import Document as _D
if True:  # osobny blok: nie nadpisuje danych dalszych testów
    r = run("cv.py", prof, tmp("z3.json", order), folder, "--propozycje")
    made = sorted(os.listdir(os.path.join(folder, "propozycje-cv")))
    check("propozycje: trzy układy", len([x for x in made if x.endswith(".docx")]) == 3)
    check("propozycje nie trafiają do biblioteki", not os.path.exists(os.path.join(folder, "biblioteka.json")))
    bad = json.load(open(prof, encoding="utf-8")); bad["wyglad"] = {**bad.get("wyglad", {}), "uklad": "kosmiczny"}
    check("nieznany układ odrzucony", run("cv.py", tmp("u.json", bad), tmp("z3.json", order), folder, ok=False).returncode != 0)
    def words(path):
        return set(_re.findall(r"\w{4,}", " ".join(x.text or "" for x in _D(path).element.iter() if x.tag.endswith("}t")).lower()))
    sets = [words(os.path.join(folder, "propozycje-cv", x)) for x in made if x.endswith(".docx")]
    check("wszystkie układy mają tę samą treść", len(sets[0] ^ sets[1] | sets[0] ^ sets[2]) <= 3)
    if __import__("shutil").which("pdftotext"):
        for x in (x for x in made if x.endswith(".pdf")):
            t = _sp.run(["pdftotext", "-raw", os.path.join(folder, "propozycje-cv", x), "-"], capture_output=True, text=True).stdout
            who = json.load(open(prof, encoding="utf-8"))
            check("PDF: tekst do odczytania i po kolei: " + x, t.find(who["imie_nazwisko"]) == 0 and t.find("Podsumowanie") < t.find("Doświadczenie") and all(f["firma"] in t.replace("\n", " ") for f in who["fakty"]))
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
    import uklady as _u
    check("jasny akcent przyciemniony", _u.contrast(_u.readable("F2C14E")) >= 4.5)

# limity, plan wysyłki, biblioteka CV
import plan as P
jd = lambda r: json.loads(r.stdout)
flood = [{"firma": f"Firma{i}", "stanowisko": "CSM", "priorytet": 1 + i % 3, "wynik": "nowa"} for i in range(60)]
flood[0].update(wygasa="2026-12-30"); flood[1].update(wygasa="2026-12-01"); flood[2].update(wynik="duplikat"); flood[3].update(priorytet=0)
r = jd(run("plan.py", "przebieg", tr, tmp("flood.json", flood), prof, "--dzis", "2026-12-28"))
saved = T.read(r["plik"])
check("60 ofert: 10 do czytania, wszystkie nowe aktualne zapisane", len(r["do_przeczytania"]) == 10 and len(saved) == 58 and r["w_kolejce"] == 47 and r["poza_filtrem"] == r["pominiete_wygasle"] == 1)
check("wygasająca przed lepiej ocenioną", r["do_przeczytania"][0]["firma"] == "Firma0" and all(o["priorytet"] == 3 for o in r["do_przeczytania"][1:]))
def sheet(name, rows):
    path = os.path.join(TMP, name); T.write(path, rows); return path
qs = sheet("q.csv", saved)
r2 = jd(run("plan.py", "przebieg", qs, tmp("none.json", []), prof, "--dzis", "2026-12-29"))
check("kolejka wraca następnego dnia bez nowych ofert", len(r2["do_przeczytania"]) == 10 and r2["w_kolejce"] == 47 and r2["do_zapisania"] == 0)
L = lambda i: f"https://jobs.example.com/{i}"
st = [{"firma": f"N{i}", "stanowisko": "CSM", "status": "Do zastanowienia", "link": L(i), "sprawdzono": "2026-12-20"} for i in range(16)]
st[0]["wygasa"] = "2026-12-27"; st[1]["sprawdzono"] = "2026-12-27"; st[2]["link"] = ""; st[3]["kolejny_krok"] = "Nieaktualna"; st[4]["status"] = "CV wysłane"
st[15].update(kolejny_krok="JA: Aplikuj (plan)", status="CV przygotowane")
s1 = jd(run("plan.py", "stan", sheet("st.csv", st), tmp("lst.json", [{"firma": "N5", "stanowisko": "CSM", "link": L(5), "wynik": "duplikat", "wiek_dni": 1}, {"firma": "N6", "stanowisko": "CSM", "link": L(6), "wynik": "duplikat"}]), prof, "--dzis", "2026-12-28"))
check("stan: wygasła z datą, potwierdzona z listy bez otwierania", [x["firma"] for x in s1["nieaktualne"]] == ["N0"] and [x["firma"] for x in s1["potwierdzone_z_listy"]] == ["N5"])
chk = [x["firma"] for x in s1["do_sprawdzenia"]]
check("stan: planowane najpierw, bez niedawno sprawdzonych, wysłanych i zamkniętych", chk[0] == "N15" and len(chk) == 10 and not {"N1", "N3", "N4"} & set(chk) and s1["bez_linku"] == 1 and s1["nastepnym_razem"] == 0)
todo = [{"firma": f"P{i}", "stanowisko": "CSM", "status": "CV przygotowane", "kolejny_krok": "JA: Aplikuj (plan)", "priorytet": "2", "termin": "2026-12-20"} for i in range(12)]
todo[7]["wygasa"] = "2027-01-02"
w = jd(run("plan.py", "wysylka", sheet("w.csv", todo), prof, "--dzis", "2026-12-31"))
check("wysyłka po 5 dziennie, bez weekendu, zaległe bez kumulacji", {k: len(v) for k, v in w["dni"].items()} == {"2026-12-31": 5, "2027-01-01": 5, "2027-01-04": 2})
check("wygasająca idzie pierwsza", w["dni"]["2026-12-31"][0]["firma"] == "P7" and not w["zagrozone"])
sent = {"firma": "S", "stanowisko": "x", "status": "CV wysłane", "data_aplikacji": "2026-12-31"}
w = jd(run("plan.py", "wysylka", sheet("w2.csv", todo + [sent] * 5), prof, "--dzis", "2026-12-31"))
check("wysłane dziś zużywają limit", "2026-12-31" not in w["dni"])
w = P.schedule([dict(t, wygasa="2027-01-02") for t in todo], P.rules({}), dt.date(2026, 12, 31))
check("niemieszcząca się przed końcem jest zgłoszona", len(w["zagrozone"]) == 2)
talk = {"firma": "Rozmowa", "stanowisko": "x", "status": "In Progress", "termin": "2027-01-04"}
check("plan wysyłki nie wypycha rozmowy z fokusów", [x["firma"] for x in T.focus(todo + [talk], dt.date(2026, 12, 31))] == ["Rozmowa"])

# szukanie na portalach
sp = {"role": ["Kierownik obsługi klienta"], "miasto": "Zielona Góra", "filtry": {"tryb": "Zdalnie lub hybrydowo"}}
q = jd(run("szukaj.py", tmp("sp.json", sp)))
urls = [x["url"] for x in q["zapytania"]]
check("adresy: polskie znaki, spacje i miasto dwuczłonowe", "https://rocketjobs.pl/oferty-pracy/zielona-gora?keyword=Kierownik+obs%C5%82ugi+klienta" in urls and "https://www.olx.pl/praca/zielona-gora/q-kierownik-obslugi-klienta/" in urls)
check("miasto i zdalnie na każdym portalu, z zapasem", len(q["zapytania"]) == q["wszystkich"] == 18 and all(x["zapas"]["zapytanie"] for x in q["zapytania"]))
big = dict(sp, wyszukiwanie={"slowa": [{"rola": f"R{i}", "pl": [f"r{i} a", f"r{i} b"], "en": [f"r{i} c"]} for i in range(5)], "portale": ["Rocket Jobs", "OLX", "Strony karier firm", "Nieznany", {"nazwa": "Mój", "domeny": ["example.com"]}]})
import szukaj as S
days = [S.today_plan(big, dt.date(2026, 12, 1) + dt.timedelta(i)) for i in range(14)]
ks = lambda d: {(x["portal"], x["zapas"]["zapytanie"]) for x in d["zapytania"]}
check("limit zapytań, a rotacja obejmuje wszystkie", all(len(d["zapytania"]) == 30 for d in days) and len(set.union(*map(ks, days))) == days[0]["wszystkich"] > 30)
check("nieznany portal zgłoszony, własny działa", days[0]["nieznane_portale"] == ["Nieznany"] and any(x["portal"] == "Mój" for x in days[0]["zapytania"]))
only = S.today_plan({"role": ["A"], "miasto": "Łódź", "filtry": {"tryb": "Tylko zdalnie"}}, dt.date(2026, 12, 1))["zapytania"]
check("tylko zdalnie: bez miasta", only and not any("lodz" in (x["url"] or "") for x in only))
sm = {"firma": "Acme Sp. z o.o.", "stanowisko": "Account Management Lead - SMB", "link": "https://a.example.com/1"}
check("ta sama oferta na dwóch portalach mimo innego tytułu", T.compare({"firma": "ACME", "stanowisko": "Account Management Team Lead SMB", "link": "https://b.example.com/9"}, [sm])[0] == "duplikat")
check("podobna, ale inna rola: do decyzji", T.compare({"firma": "ACME", "stanowisko": "Account Management Lead Enterprise"}, [sm])[0] == "do_decyzji")
mix = [{"firma": "Stara", "stanowisko": "CSM", "priorytet": 3, "wiek_dni": 400}, {"firma": "BezDaty", "stanowisko": "CSM", "priorytet": 3}, {"firma": "Swieza", "stanowisko": "CSM", "priorytet": 3, "wiek_dni": 1}, {"firma": "Arch", "stanowisko": "CSM", "priorytet": 3, "archiwalna": True}]
r = jd(run("plan.py", "przebieg", tr, tmp("mix.json", mix), prof, "--dzis", "2026-12-28")); sv = {x["firma"]: x for x in T.read(r["plik"])}
check("świeże przed niepewnymi, stare na końcu, archiwalne pominięte", [x["firma"] for x in r["do_przeczytania"]] == ["Swieza", "BezDaty", "Stara"] and r["pominiete_wygasle"] == 1)
check("niepewne zapisane z oznaczeniem", "do potwierdzenia" in sv["BezDaty"]["uwagi"] and "do potwierdzenia" in sv["Stara"]["uwagi"] and not sv["Swieza"]["uwagi"])
fr = [{"firma": "Minela", "status": "In Progress", "termin": "2026-12-20"}, {"firma": "Bliska", "status": "Do zastanowienia", "termin": "2026-12-30"}, {"firma": "Ruch", "status": "Odpowiedź", "kolejny_krok": "JA: odpisać", "ostatnia_zmiana": "2026-12-27"}]
check("fokusy: ruch użytkownika, bliski termin, dopiero potem miniony", [x["firma"] for x in T.focus(fr, dt.date(2026, 12, 28))] == ["Ruch", "Bliska", "Minela"])
old = {**json.load(open(prof, encoding="utf-8")), "zrodla": ["LinkedIn (alerty e-mail)", "rocketjobs.pl", "Strony firm"]}; op = tmp("old.json", old)
run("profil.py", "migruj", op); nw = json.load(open(op, encoding="utf-8"))
check("migracja starego profilu bez utraty danych", nw["wyszukiwanie"]["portale"] == ["Rocket Jobs", "Strony karier firm", "Systemy rekrutacyjne", "Agencje rekrutacyjne", "theprotocol.it", "Wyszukiwarka"] and nw["zrodla_stare"] == old["zrodla"] and all(nw[k] == v for k, v in old.items() if k != "zrodla") and json.load(open(op + ".kopia", encoding="utf-8")) == old)
check("ponowna migracja nic nie zmienia", "bez zmian" in run("profil.py", "migruj", op).stdout)

# baza firm
import firmy as F
links = {"https://job-boards.greenhouse.io/acme/jobs/1": ("greenhouse", "acme"), "https://jobs.lever.co/beta/x-1": ("lever", "beta"), "https://jobs.ashbyhq.com/Gamma/2": ("ashby", "Gamma"),
         "https://delta.recruitee.com/o/csm": ("recruitee", "delta"), "https://apply.workable.com/eps/j/3/": ("workable", "eps"), "https://www.recruitee.com/": (None, None), "https://example.com/praca": (None, None)}
check("rozpoznaje system firmy po linku", all(F.recognize(k) == v for k, v in links.items()))
fp = os.path.join(TMP, "firmy.csv"); F.write(fp, [{"firma": "Delta Sp. z o.o.", "typ": "startup", "stan": "aktywna"}])
of = [{"firma": n, "link": k} for n, k in zip(["Acme", "Beta", "Gamma", "Delta", "Eps"], links)]
r = jd(run("firmy.py", "ucz", fp, tmp("of.json", of + of))); fr = F.read(fp)
check("baza rośnie bez powtórek i uzupełnia znaną firmę", r["razem"] == 5 and len(r["nowe_firmy"]) == 4 and fr[0]["system"] == "recruitee" and fr[0]["typ"] == "startup")
G = lambda t, l: {"title": t, "location": {"name": l}, "absolute_url": "https://job-boards.greenhouse.io/acme/jobs/9", "first_published": "2026-12-01T10:00:00-05:00", "application_deadline": "2027-01-10T00:00:00Z"}
data = {"acme": {"jobs": [G("Senior Customer Success Manager", "Warsaw, Poland"), G("Customer Success Manager", "Vienna"), G("Accountant", "Warsaw")]},
        "beta": [{"text": "Customer Success Manager", "categories": {"location": "Berlin", "allLocations": ["Berlin", "Warszawa"]}, "workplaceType": "hybrid", "hostedUrl": "https://jobs.lever.co/beta/1", "createdAt": 1796000000000}],
        "Gamma": {"jobs": [{"title": "Customer Success Manager", "location": "Remote - Germany", "isRemote": True, "jobUrl": "https://jobs.ashbyhq.com/Gamma/1"}, {"title": "Customer Success Manager DACH", "location": "Remote", "secondaryLocations": [{"location": "Poland"}], "isRemote": True, "jobUrl": "https://jobs.ashbyhq.com/Gamma/2", "publishedAt": "2026-12-20T00:00:00Z"}]},
        "delta": {"offers": [{"title": "Kierownik obsługi klienta", "location": "Warszawa, Poland", "careers_url": "https://delta.recruitee.com/o/k", "published_at": "2026-12-18 15:10:32 UTC", "close_at": None, "status": "published"}]}}
wp = {"wyszukiwanie": {"slowa": [{"rola": "CSM", "pl": ["kierownik obsługi klienta"], "en": ["customer success manager"]}], "lokalizacje": ["Warszawa"], "zdalnie": True}}
got, info = F.fetch_all(fr, wp, dt.date(2026, 12, 27), lambda r: ("ok", data[r["slug"]]) if r["slug"] in data else ("siec", None))
by = {x["link"]: x for x in got}
check("listy firm: tylko pasująca rola i miejsce", sorted(by) == ["https://delta.recruitee.com/o/k", "https://job-boards.greenhouse.io/acme/jobs/9", "https://jobs.ashbyhq.com/Gamma/2", "https://jobs.lever.co/beta/1"] and len(got) == 4)
check("oferta z listy firmy jest świeża i ma termin", by["https://job-boards.greenhouse.io/acme/jobs/9"]["wygasa"] == "2027-01-10" and all(x["wiek_dni"] == 0 for x in got))
check("bez sieci adres trafia do pobrania ręcznie", [x["firma"] for x in info["do_pobrania_recznie"]] == ["Eps"])
later = lambda d: {x["firma"] for x in F.due(fr, dt.date(2026, 12, 27) + dt.timedelta(d))}
check("firma z trafieniem co 2 dni, nieprzeczytana od razu", later(1) == {"Eps"} and len(later(2)) == 5)
fr[1]["trafienia"] = "0"
check("firma bez trafień raz w tygodniu", "Acme" not in later(6) and "Acme" in later(7))
_, bad = F.fetch_all(fr, wp, dt.date(2027, 1, 20), lambda r: ("brak", None) if r["slug"] == "acme" else ("ok", {"cos": 1}))
check("zły adres i nieznany format zgłoszone, bez awarii", fr[1]["stan"] == "zły adres" and len(bad["problemy"]) == 5)

lib = os.path.join(TMP, "CV"); os.makedirs(lib); myprof = os.path.join(TMP, "prof.json"); shutil.copy(prof, myprof); shutil.copy(os.path.join(D, "foto.png"), TMP)
tpl = lambda **k: {"firma": "X", "stanowisko": "CSM", "sciezka": "csm", "jezyk": "pl", "naglowek": "CUSTOMER SUCCESS MANAGER", "podsumowanie": "", "punkty": ["a1", "a2"], "konieczne": ["a2"], "kompetencje": ["onboarding klientów"], **k}
cmpr = lambda ts, ok=True: run("biblioteka.py", "porownaj", myprof, lib, tmp("s.json", ts), ok=ok)
ten = [tpl(firma=f"F{i}", punkty=["a1", "a2"] if i % 2 else ["a1", "a3"], konieczne=["a2"] if i % 2 else ["a3"]) for i in range(10)]
m = jd(cmpr(ten))
check("same szablony nie tworzą plików", os.listdir(lib) == [] and all(o["decyzja"] == "nowe" for o in m["oferty"]))
check("10 zbliżonych szablonów = jedno nowe CV", len(m["nowe_cv"]) == 1 and len(m["nowe_cv"][0]["oferty"]) == 10)
run("cv.py", myprof, tmp("lib.json", m["nowe_cv"][0]), lib)
check("CV z biblioteki bez nazwy firmy", os.path.exists(os.path.join(lib, "csm-pl-1", "Jan Testowy - CV.pdf")) and len(os.listdir(os.path.join(lib, "csm-pl-1"))) == 2)
m = jd(cmpr(ten))
check("po porównaniu 10 gotowych, 0 nowych", all(o["decyzja"] == "gotowe" and o["porownanie"]["zgodnosc"] == 100 for o in m["oferty"]) and not m["nowe_cv"])
one = lambda **k: jd(cmpr([tpl(**k)]))["oferty"][0]
check("inny nagłówek: blisko, do decyzji", one(naglowek="TEAM LEADER")["decyzja"] == "blisko")
o = one(kompetencje=["onboarding klientów", "analiza w arkuszach", "praca ze zgłoszeniami"])
check("mniejsze braki: blisko, z listą różnic", o["decyzja"] == "blisko" and o["porownanie"]["brak"] == ["analiza w arkuszach", "praca ze zgłoszeniami"])
check("brak koniecznego lub inny język: nowe", one(konieczne=["b1"])["decyzja"] == one(jezyk="en")["decyzja"] == "nowe" and one(konieczne=["b1"])["porownanie"]["brak_koniecznych"] == ["b1"])
check("szablon spoza profilu lub bez treści odrzucony", all(cmpr([tpl(**k)], ok=False).returncode for k in ({"punkty": ["zzz"]}, {"kompetencje": ["pilotaż"]}, {"punkty": []})))
check("CV z kompetencją spoza profilu odrzucone", run("cv.py", myprof, tmp("k.json", {"zakres": "cv", "sciezka": "csm", "punkty": ["a1"], "kompetencje": ["pilotaż"]}), lib, ok=False).returncode != 0)
run("cv.py", myprof, tmp("l.json", {k: v for k, v in dict(order, zakres="list", firma="Omega").items() if k != "punkty"}), folder)
check("sam list bez kolejnego CV", len(os.listdir(os.path.join(folder, "Customer Success Manager-Omega"))) == 2)
lg = json.load(open(os.path.join(lib, "biblioteka.json"), encoding="utf-8"))
json.dump(lg + [{**lg[0], "id": f"csm-pl-{i}"} for i in range(2, 5)], open(os.path.join(lib, "biblioteka.json"), "w", encoding="utf-8"))
m = jd(cmpr([tpl(jezyk="en"), tpl(jezyk="en", naglowek="ACCOUNT MANAGER")]))
check("5 nowych CV dziennie, reszta na jutro", len(m["nowe_cv"]) == 1 and len(m["nowe_cv_na_jutro"]) == 1)
changed = json.load(open(myprof, encoding="utf-8")); changed["telefon"] = "+48 111 111 111"; json.dump(changed, open(myprof, "w", encoding="utf-8"))
check("zmiana profilu unieważnia gotowe CV", one()["decyzja"] == "nowe")
lim = dict(changed, zasady={"limit_ofert": 2, "wysylka_dziennie": 0})
check("własny limit działa, zły jest zgłaszany", P.rules(lim)["limit_ofert"] == 2 and run("profil.py", "sprawdz", tmp("lim.json", lim), ok=False).returncode == 1)
shutil.copytree(folder, "/tmp/test-cv", dirs_exist_ok=True)
print("\nWYNIK:", "wszystko przeszło" if not fails else fails); sys.exit(bool(fails))
