#!/usr/bin/env python3
"""cv.py <profil.json> <zlecenie.json> <folder> - CV i list (DOCX + PDF). Wymaga python-docx; PDF wymaga LibreOffice.
cv.py <profil.json> <zlecenie.json> <folder> --propozycje - to samo CV we wszystkich układach, w <folder>/propozycje-cv (do wyboru przez kandydata).
Układ: wyglad.uklad w profilu (klasyczny | nowoczesny | redakcyjny | brak = podstawowy).
Pole zlecenia "zakres": "cv" = CV wielokrotnego użytku do biblioteki (bez firmy), "list" = sam list, brak = CV i list pod jedną ofertę."""
import datetime as dt, json, os, re, shutil, subprocess, sys, tempfile
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Twips
import biblioteka, uklady

T = {"pl": ["PODSUMOWANIE", "KLUCZOWE OSIĄGNIĘCIA", "KOMPETENCJE I NARZĘDZIA", "DOŚWIADCZENIE ZAWODOWE", "Języki", "CV", "List motywacyjny", "WYKSZTAŁCENIE", "Kursy"],
     "en": ["SUMMARY", "KEY ACHIEVEMENTS", "SKILLS & TOOLS", "WORK EXPERIENCE", "Languages", "CV (EN)", "Cover letter (EN)", "EDUCATION", "Courses"]}
WIDTH = 10106  # A4 z marginesami 900, w DXA; nigdy procenty

def numbers(text):
    return set(re.findall(r"\d+(?:[.,]\d+)?", re.sub(r"(?<=\d)[ \u00a0](?=\d{3}\b)", "", text)))

def validate(p, z):
    points = {x["id"]: x for f in p["fakty"] for x in f["punkty"]}
    path = next((s for s in p["sciezki"] if s["id"] == z["sciezka"]), None)
    if not path:
        sys.exit("Nieznana ścieżka: " + z["sciezka"])
    chosen = list(dict.fromkeys(z.get("punkty", []) + p.get("zawsze_eksponuj", [])))
    unknown = [i for i in chosen if i not in points]
    if unknown:
        sys.exit("Nieznane id punktów (nie wolno dopisywać faktów): " + ", ".join(unknown))
    if z.get("kompetencje"):
        extra = set(z["kompetencje"]) - set(path.get("kompetencje", []))
        if extra:
            sys.exit("Kompetencje spoza profilu: " + ", ".join(sorted(extra)))
        path = {**path, "kompetencje": z["kompetencje"]}
    lang = z.get("jezyk", "pl")
    if lang == "en" and z.get("zakres") != "list":
        missing = [i for i in chosen if i not in z.get("punkty_en", {})]
        if missing:
            sys.exit("Brak tłumaczenia punktów: " + ", ".join(missing))
        for i in chosen:
            tr = z["punkty_en"][i]
            if numbers(tr["tekst"] + tr.get("etykieta", "")) - numbers(points[i]["tekst"] + points[i].get("etykieta", "")):
                sys.exit("Tłumaczenie dodaje liczbę w punkcie " + i)
        jobs = {f["id"] for f in p["fakty"]} - set(z.get("stanowiska_en", {}))
        if jobs or (path.get("kompetencje") and not z.get("kompetencje_en")) or (p.get("jezyki") and not z.get("jezyki_en")):
            sys.exit("CV po angielsku wymaga stanowiska_en, kompetencje_en i jezyki_en")
        for k in ("wyksztalcenie", "kursy"):
            if len(z.get(k + "_en", [])) != len(p.get(k, [])):
                sys.exit(f"CV po angielsku wymaga {k}_en: tyle samo pozycji co w profilu")
            if numbers(json.dumps(z.get(k + "_en", []), ensure_ascii=False)) - numbers(json.dumps(p.get(k, []), ensure_ascii=False)):
                sys.exit(f"Tłumaczenie dodaje liczbę w {k}")
        path = {**path, "kompetencje": z.get("kompetencje_en", [])}
        points = {**points, **{i: {**points[i], **z["punkty_en"][i]} for i in chosen}}
    known = numbers(json.dumps([p["fakty"], p["sciezki"], p.get("jezyki", [])], ensure_ascii=False)) | set(map(str, z.get("liczby_z_ogloszenia", [])))
    new = numbers(" ".join(z.get("list", []) + [z.get("podsumowanie", "")])) - known
    if new:
        sys.exit("Liczby spoza profilu i ogłoszenia: " + ", ".join(sorted(new)))
    return points, path, chosen, lang

class Doc:
    def __init__(self, look):
        self.look = {"czcionka": "Georgia", "akcent": "2F4B7C", "tlo": "", "belka": "E9ECF2", **look}
        self.d = d = Document()
        s = d.sections[0]
        s.page_width, s.page_height = Twips(11906), Twips(16838)
        s.left_margin = s.right_margin = Twips(900); s.top_margin = s.bottom_margin = Twips(720)
        st = d.styles["Normal"]; st.font.name = self.look["czcionka"]; st.font.size = Pt(10)
        st.paragraph_format.space_after = Pt(2)
        if self.look["tlo"]:
            bg = OxmlElement("w:background"); bg.set(qn("w:color"), self.look["tlo"]); d.element.insert(0, bg)
            flag = OxmlElement("w:displayBackgroundShape"); d.settings.element.insert(0, flag)
    def p(self, text="", size=None, bold=False, italic=False, color=None, align=None, cell=None, lead=None, style=None):
        par = (cell or self.d).add_paragraph(style=style)
        if align is not None:
            par.alignment = align
        if lead:
            par.add_run(lead + ": ").bold = True
        r = par.add_run(text); r.bold = bold; r.italic = italic
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = RGBColor.from_string(color)
        return par
    def bar(self, text):
        par = self.p(text, 10, bold=True, color=self.look["akcent"])
        par.paragraph_format.space_before = Pt(8); par.paragraph_format.keep_with_next = True
        shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:fill"), self.look["belka"])
        par._p.get_or_add_pPr().insert(0, shd)
    def table(self, widths):
        t = self.d.add_table(rows=1, cols=len(widths)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        for col, cell, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), t.rows[0].cells, widths):
            col.set(qn("w:w"), str(w)); cell.width = Twips(w)
        cells = t.rows[0].cells
        for c in cells:
            c.paragraphs[0]._p.getparent().remove(c.paragraphs[0]._p)
        return cells
    def header(self, person, tagline, photo):
        contact = "  |  ".join(x for x in (person.get("telefon"), person.get("email"), person.get("miasto"), person.get("linkedin"), person.get("portfolio")) if x)
        if photo and os.path.exists(photo):
            left, right = self.table([7883, 2223])
            self.p(person["imie_nazwisko"], 22, bold=True, cell=left)
            self.p(tagline, 11, color=self.look["akcent"], cell=left)
            self.p(cell=right, align=A.RIGHT).runs[0].add_picture(round_photo(photo), width=Twips(1900))
        else:
            self.p(person["imie_nazwisko"], 22, bold=True); self.p(tagline, 11, color=self.look["akcent"])
        self.p(contact, 9, color="666666", align=A.CENTER)

def round_photo(path):
    from PIL import Image, ImageDraw, ImageOps
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB"); side = min(im.size)
    im = ImageOps.fit(im, (side, side)).resize((600, 600)).convert("RGBA")
    mask = Image.new("L", (1800, 1800), 0); ImageDraw.Draw(mask).ellipse((0, 0, 1800, 1800), fill=255)
    im.putalpha(mask.resize((600, 600)))
    out = os.path.join(tempfile.mkdtemp(), "foto.png"); im.save(out)
    return out

def content(p, z, points, path, chosen, lang):
    """Treść CV dla układów z uklady.py; te same reguły co w cv_doc."""
    en = lang == "en"
    key = [i for i in chosen if i in path.get("punkty_kluczowe", [])][:4]
    jobs = [{"firma": f["firma"], "stanowisko": z["stanowiska_en"][f["id"]] if en else f["stanowisko"],
             "okres": f["okres"].replace("obecnie", "present") if en else f["okres"],
             "punkty": [points[i] for i in chosen if i in {x["id"] for x in f["punkty"]} and i not in key]} for f in p["fakty"]]
    src = z if en else p; end = "_en" if en else ""
    return {**person(p, z, path), "podsumowanie": z.get("podsumowanie") or path["podsumowanie"], "kluczowe": [points[i] for i in key], "praca": jobs,
            "kompetencje": path.get("kompetencje", []), "jezyki": src.get("jezyki" + end, []), "wyksztalcenie": src.get("wyksztalcenie" + end, []),
            "kursy": src.get("kursy" + end, []), "klauzula": p.get("klauzula", {}).get(lang)}

def person(p, z, path):
    photo = p.get("zdjecie")
    return {"imie": p["imie_nazwisko"], "naglowek": z.get("naglowek") or path.get("naglowek") or path["nazwa"],
            "kontakt": [p[k] for k in ("miasto", "telefon", "email", "linkedin", "portfolio") if p.get(k)],
            "zdjecie": round_photo(photo) if photo and os.path.exists(photo) else None}

def layout(p, scale=1):
    name = p.get("wyglad", {}).get("uklad") or "podstawowy"
    if name not in ("podstawowy", *uklady.UKLADY):
        sys.exit(f"Nieznany układ CV: {name}. Dostępne: podstawowy, " + ", ".join(uklady.UKLADY))
    return None if name == "podstawowy" else uklady.Uklad(name, p["wyglad"], scale)

def cv_doc(p, z, points, path, chosen, lang, scale=1):
    if u := layout(p, scale):
        return u.cv(content(p, z, points, path, chosen, lang), lang)
    d, t = Doc(p.get("wyglad", {})), T[lang]
    d.header(p, z.get("naglowek") or path.get("naglowek") or path["nazwa"], p.get("zdjecie"))
    d.bar(t[0]); d.p(z.get("podsumowanie") or path["podsumowanie"], align=A.JUSTIFY)
    key = [i for i in chosen if i in path.get("punkty_kluczowe", [])][:4]
    if key:
        d.bar(t[1])
        for i in key:
            d.p(points[i]["tekst"], lead=points[i].get("etykieta"), style="List Bullet")
    skills = path.get("kompetencje", [])
    langs = z.get("jezyki_en", []) if lang == "en" else p.get("jezyki", [])
    if skills or langs:
        d.bar(t[2]); l, r = d.table([5053, 5053])
        half = (len(skills) + 1) // 2
        for cell, chunk in ((l, skills[:half]), (r, skills[half:])):
            for s in chunk or [""]:
                d.p(s, cell=cell, style="List Bullet" if s else None)
        d.p(", ".join(langs), lead=t[4])
    d.bar(t[3])
    for f in p["fakty"]:  # pełna historia zatrudnienia, punkty tylko wybrane
        title = z["stanowiska_en"][f["id"]] if lang == "en" else f["stanowisko"]
        d.p(f"{title} — {f['firma']}", bold=True, align=A.CENTER).paragraph_format.keep_with_next = True
        d.p(f["okres"].replace("obecnie", "present") if lang == "en" else f["okres"], 9, italic=True, color="666666", align=A.CENTER)
        own = {x["id"] for x in f["punkty"]}
        for i in [i for i in chosen if i in own and i not in key]:
            d.p(points[i]["tekst"], lead=points[i].get("etykieta"), style="List Bullet")
    edu, courses = ((z if lang == "en" else p).get(k + ("_en" if lang == "en" else ""), []) for k in ("wyksztalcenie", "kursy"))
    if edu or courses:
        d.bar(t[7])
        for x in edu:
            d.p(", ".join(v for v in (x.get("uczelnia"), x.get("kierunek"), x.get("okres")) if v), bold=True)
            if x.get("opis"):
                d.p(x["opis"])
        if courses:
            d.p(", ".join(courses), lead=t[8])
    if p.get("klauzula", {}).get(lang):
        d.p(p["klauzula"][lang], 8, italic=True, color="666666", align=A.CENTER)
    return d.d

def letter_doc(p, z, path, lang):
    if u := layout(p):
        return u.letter(person(p, z, path), f"{z['firma']}, {z['stanowisko']}, {z['data']}", z["list"])
    d = Doc(p.get("wyglad", {}))
    d.header(p, z.get("naglowek") or path.get("naglowek") or path["nazwa"], None)
    d.p(f"{z['firma']} — {z['stanowisko']}    {z['data']}", 9, color="666666", align=A.RIGHT)
    for text in z["list"]:
        d.p(text, 10.5).paragraph_format.space_after = Pt(9)
    return d.d

def to_pdf(docx, folder):
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe:
        print("UWAGA: brak LibreOffice, powstał tylko DOCX (wyeksportuj PDF z Worda/Pages)."); return None
    subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", folder, docx], check=True, capture_output=True, env=uklady.font_env())
    return docx[:-5] + ".pdf"

def pages(pdf):
    if not (pdf and shutil.which("pdfinfo")):
        return None
    return int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))

def cv_files(p, z, points, path, chosen, lang, docx, folder):
    """Zapisuje CV i PDF. Nowe układy: krótka treść dostaje większe pismo, o ile nie przybywa przez to stron."""
    def make(scale):
        cv_doc(p, z, points, path, chosen, lang, scale).save(docx); pdf = to_pdf(docx, folder)
        return pdf, pages(pdf)
    pdf, n = make(1)
    if n and p.get("wyglad", {}).get("uklad", "podstawowy") != "podstawowy":
        for scale in (1.14, 1.07, 1):
            pdf, m = make(scale)
            if m <= n:
                break
    return pdf, n

def proposals(p, z, points, path, chosen, lang, out, base):
    """CV w każdym układzie. Nie trafia do biblioteki: wybrany układ wpisz do profilu i wtedy generuj właściwe CV."""
    folder = os.path.join(out, "propozycje-cv"); os.makedirs(folder, exist_ok=True); long = []
    for name in uklady.UKLADY:
        look = {k: v for k, v in p.get("wyglad", {}).items() if k not in ("czcionka", "akcent")}
        docx = os.path.join(folder, f"{base} - {name}.docx")
        pdf, n = cv_files({**p, "wyglad": {**look, "uklad": name}}, z, points, path, chosen, lang, docx, folder); print(pdf or docx, f"stron: {n}" if n else "")
        if n and n > 2:
            long.append(f"{name}: {n} stron, limit 2")
    if long:
        sys.exit("Za długie - skróć treść, nie zmniejszaj czcionki: " + "; ".join(long))

def main(profile, order, out, *flags):
    p, z = (json.load(open(f, encoding="utf-8")) for f in (profile, order))
    points, path, chosen, lang = validate(p, z)
    safe = lambda s: re.sub(r"\s+", " ", re.sub(r"[^\w .-]", " ", s)).strip()
    if p.get("zdjecie") and not os.path.isabs(p["zdjecie"]):
        p["zdjecie"] = os.path.join(os.path.dirname(os.path.abspath(profile)), p["zdjecie"])
    if "--propozycje" in flags:
        return proposals(p, z, points, path, chosen, lang, out, safe(p["imie_nazwisko"]))
    scope = z.get("zakres")
    if scope == "cv":  # nazwa pliku bez firmy: ten sam plik idzie do wielu firm
        nr = 1 + max([int(e["id"].rsplit("-", 1)[1]) for e in biblioteka.load(out)] or [0])
        ident = f"{safe(z['sciezka'])}-{lang}-{nr}"
        folder, base = os.path.join(out, ident), safe(p["imie_nazwisko"])
    else:
        folder = os.path.join(out, f"{safe(z['stanowisko'])}-{safe(z['firma'])}")
        base = " - ".join(safe(x) for x in (p["imie_nazwisko"], z["stanowisko"], z["firma"], z["data"]))
    os.makedirs(folder, exist_ok=True)
    long, made, parts = [], "", []
    if scope != "list":
        parts.append((T[lang][5], None, 2))
    if scope != "cv":
        parts.append((T[lang][6], letter_doc(p, z, path, lang), 1))
    for kind, doc, limit in parts:
        docx = os.path.join(folder, f"{base} - {kind}.docx")
        if doc:
            doc.save(docx); pdf = to_pdf(docx, folder); n = pages(pdf)
        else:
            pdf, n = cv_files(p, z, points, path, chosen, lang, docx, folder)
        made = made or pdf or docx; print(docx); print(pdf or "", f"stron: {n}" if n else "")
        if n and n > limit:
            long.append(f"{kind}: {n} stron, limit {limit}")
    if long:
        sys.exit("Za długie - skróć treść, nie zmniejszaj czcionki: " + "; ".join(long))
    if scope == "cv":  # do biblioteki trafia tylko CV, które przeszło kontrolę
        raw = json.load(open(profile, encoding="utf-8"))
        biblioteka.register(out, {"id": ident, "sciezka": z["sciezka"], "jezyk": lang, "punkty": chosen,
                                  "naglowek": z.get("naglowek") or path.get("naglowek") or path["nazwa"],
                                  "podsumowanie": z.get("podsumowanie") or path["podsumowanie"],
                                  "kompetencje": z.get("kompetencje") or next(s for s in raw["sciezki"] if s["id"] == z["sciezka"]).get("kompetencje", []), "data": dt.date.today().isoformat(),
                                  "plik": os.path.relpath(made, out),
                                  "odcisk": biblioteka.fingerprint(raw, z["sciezka"], os.path.dirname(os.path.abspath(profile)))})
        print("biblioteka:", ident)

if __name__ == "__main__":
    main(*sys.argv[1:])
