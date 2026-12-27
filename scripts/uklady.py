"""Trzy układy CV i listu (wyglad.uklad): klasyczny, nowoczesny, redakcyjny. Używa ich cv.py; treść jest ta sama, zmienia się tylko wygląd."""
import io, os, tempfile
from docx import Document
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Emu, Pt, RGBColor, Twips

CZCIONKI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "czcionki")
UKLADY = {  # czcionka, czcionka nagłówków, akcent, margines boczny (DXA), największy rozmiar nazwiska
    "klasyczny": ("Source Serif 4", "Source Serif 4", "1F3A5F", 1080, 28),
    "nowoczesny": ("Figtree", "Figtree", "0F5C55", 840, 31),
    "redakcyjny": ("Libre Franklin", "Bricolage Grotesque", "B3261E", 840, 60)}
S = {"pl": dict(sum="Podsumowanie", key="Najważniejsze osiągnięcia", ach="Osiągnięcia", job="Doświadczenie", skill="Umiejętności", lang="Języki", edu="Wykształcenie", course="Kursy"),
     "en": dict(sum="Summary", key="Key achievements", ach="Achievements", job="Experience", skill="Skills", lang="Languages", edu="Education", course="Courses")}
SZARY, CZARNY, STRONA = "4D545E", "17191D", 11906

def contrast(h):
    """Kontrast koloru z bielą (WCAG)."""
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = (v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4 for v in c)
    return 1.05 / (.2126 * r + .7152 * g + .0722 * b + .05)

def readable(h):
    """Zbyt jasny akcent przyciemnia, aż da się go czytać na bieli i biały tekst na nim."""
    h = h.lstrip("#").upper()
    while contrast(h) < 4.5:
        h = "".join(f"{int(int(h[i:i + 2], 16) * .92):02X}" for i in (0, 2, 4))
    return h

def nbsp(text):
    """Jednoliterowe słowa nie zostają na końcu wiersza."""
    out = []
    for w in text.split(" "):
        glue = out and len(out[-1].split("\u00a0")[-1]) == 1 and out[-1][-1].lower() in "iaowzu"
        if glue:
            out[-1] += "\u00a0" + w
        else:
            out.append(w)
    return " ".join(out)

def fit(text, family, size, width):
    """Największy rozmiar, przy którym nazwisko mieści się w jednym wierszu (width w DXA)."""
    try:
        from PIL import ImageFont
        file = next(f for f in os.listdir(CZCIONKI) if f.startswith(family.replace(" ", "")) and "Bold" in f)
        natural = ImageFont.truetype(os.path.join(CZCIONKI, file), 100).getlength(text) / 100
    except Exception:
        natural = len(text) * .62
    return max(18, min(size, int(width / 20 * .97 / natural)))

def half(pt):
    return round(pt * 2) / 2  # Word zna tylko połówki punktu

def font_env():
    """Środowisko dla LibreOffice, w którym widać czcionki z pluginu bez instalowania ich w systemie."""
    d = tempfile.mkdtemp(); conf = os.path.join(d, "fonts.conf")
    with open(conf, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
                f'<include ignore_missing="yes">/etc/fonts/fonts.conf</include><dir>{CZCIONKI}</dir><cachedir>{d}</cachedir></fontconfig>')
    return {**os.environ, "FONTCONFIG_FILE": conf}

class Uklad:
    def __init__(self, name, look, scale=1):
        self.name, self.k, self.air = name, scale, 1 + (scale - 1) * 4  # większe pismo dostaje też więcej światła
        font, head, accent, self.margin, self.big = UKLADY[name]
        self.font = look.get("czcionka") or font
        self.head = look.get("czcionka") or head
        self.accent = readable(look.get("akcent") or accent)
        self.width = STRONA - 2 * self.margin
        self.d = d = Document(); s = d.sections[0]
        s.page_width, s.page_height = Twips(STRONA), Twips(16838)
        s.left_margin = s.right_margin = Twips(self.margin); s.top_margin = Twips(740); s.bottom_margin = Twips(640)
        st = d.styles["Normal"]; st.font.name = self.font; st.font.size = Pt(half(10.5 * scale)); st.font.color.rgb = RGBColor.from_string(CZARNY)
        st.paragraph_format.space_after = Pt(2); st.paragraph_format.line_spacing = 1.12
        self.solid = False  # w długiej tabeli LibreOffice przez keep_with_next przenosi całość na następną stronę
        self.at = d  # bieżące miejsce: dokument albo komórka
    def p(self, text="", size=None, bold=False, color=None, font=None, before=0, after=None, style=None, lead=None, lead_color=None, keep=False):
        par = self.at.add_paragraph(style=style); f = par.paragraph_format
        keep = keep and not self.solid; f.space_before = Pt(before * self.air); f.keep_with_next = keep
        if after is not None:
            f.space_after = Pt(after * self.air)
        for t, b, c in ((lead and lead + ": ", True, lead_color), (text, bold, color)):
            if t:
                r = par.add_run(nbsp(t) if t is text else t); r.bold = b
                if size:
                    r.font.size = Pt(half(size * (self.k if size < 18 else 1)))
                if c:
                    r.font.color.rgb = RGBColor.from_string(c)
                if font:
                    r.font.name = font
        return par
    def li(self, text, lead=None, lead_color=None):
        par = self.p(text, style="List Bullet", lead=lead, lead_color=lead_color, after=1.5)
        par.paragraph_format.left_indent = Pt(13); par.paragraph_format.first_line_indent = Pt(-13)
        par.paragraph_format.tab_stops.add_tab_stop(Pt(13))
    def level(self, par, n=0):
        o = OxmlElement("w:outlineLvl"); o.set(qn("w:val"), str(n)); par._p.get_or_add_pPr().append(o)
        return par
    def border(self, par, edge, size, color, space=3):
        ppr = par._p.get_or_add_pPr()
        ppr.insert_element_before(parse_xml(f'<w:pBdr {nsdecls("w")}><w:{edge} w:val="single" w:sz="{size}" w:space="{space}" w:color="{color}"/></w:pBdr>'),
                                  "w:shd", "w:tabs", "w:suppressAutoHyphens", "w:spacing", "w:ind", "w:contextualSpacing", "w:jc", "w:outlineLvl", "w:rPr")
        return par
    def row(self, widths, indent=0, pad=0, fill=None, top=None):
        """Jednowierszowa tabela bez ramek; zwraca puste komórki."""
        t = self.d.add_table(rows=1, cols=len(widths)); t.autofit = False; pr = t._tbl.tblPr
        for x in (f'<w:tblInd {nsdecls("w")} w:w="{indent}" w:type="dxa"/>',
                  f'<w:tblCellMar {nsdecls("w")}><w:left w:w="{pad}" w:type="dxa"/><w:right w:w="{pad}" w:type="dxa"/></w:tblCellMar>'):
            pr.insert_element_before(parse_xml(x), *(["w:tblBorders", "w:shd"] if "tblInd" in x else []), "w:tblLayout", *(["w:tblCellMar"] if "tblInd" in x else []), "w:tblLook")
        lay = pr.find(qn("w:tblLayout"))  # kolejność ze schematu: tblLayout przed tblCellMar
        mar = pr.find(qn("w:tblCellMar"))
        if lay is not None and list(pr).index(lay) > list(pr).index(mar):
            pr.remove(mar); lay.addnext(mar)
        for col, c, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), t.rows[0].cells, widths):
            col.set(qn("w:w"), str(w)); c.width = Twips(w); tc = c._tc.get_or_add_tcPr()
            if top:
                tc.append(parse_xml(f'<w:tcBorders {nsdecls("w")}><w:top w:val="single" w:sz="{top}" w:space="0" w:color="{CZARNY}"/></w:tcBorders>'))
            if fill:
                tc.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill}"/>'))
            if top:
                tc.append(parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="130" w:type="dxa"/></w:tcMar>'))
            c._tc.remove(c.paragraphs[0]._p)
        return t.rows[0].cells
    def gap(self, pt):
        """Odstęp po tabeli; Word wymaga akapitu między tabelami."""
        self.at = self.d; par = self.p(after=0); f = par.paragraph_format; f.line_spacing = Pt(pt * (self.air if pt > 2 else 1))
        par.paragraph_format.line_spacing_rule = 4  # dokładnie
        return par
    def strip(self, par, height):
        """Pasek koloru od górnej krawędzi strony do nagłówka, za tekstem."""
        from PIL import Image
        b = io.BytesIO(); Image.new("RGB", (8, 8), "#" + self.accent).save(b, "PNG"); b.seek(0)
        par.add_run().add_picture(b, Twips(STRONA), Twips(height)); inline = par._p.find(".//" + qn("wp:inline"))
        a = parse_xml(f'<wp:anchor {nsdecls("wp")} distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="1" behindDoc="1" locked="1" layoutInCell="0" allowOverlap="1">'
                      '<wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionH>'
                      '<wp:positionV relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionV>'
                      f'<wp:extent cx="{Emu(Twips(STRONA))}" cy="{Emu(Twips(height))}"/><wp:wrapNone/></wp:anchor>')
        for child in list(inline):
            if child.tag in (qn("wp:docPr"), qn("wp:cNvGraphicFramePr"), qn("a:graphic")):
                a.append(child)
        inline.getparent().replace(inline, a)
    def header(self, c):
        photo = c["zdjecie"]; side = 1700 if photo else 0
        size = fit(c["imie"], self.head, self.big, self.width - side)
        band = self.name == "nowoczesny"; white = "FFFFFF"
        if band:
            s = self.d.sections[0]; s.top_margin = Twips(560)
            self.strip(self.gap(1), 640)
            w = [STRONA - self.margin - side, self.margin + side + 30] if photo else [STRONA + 30]
            cells = self.row(w, indent=-self.margin, fill=self.accent)
            for i, cell in enumerate(cells):
                tc = cell._tc.get_or_add_tcPr()
                tc.append(parse_xml(f'<w:tcMar {nsdecls("w")}><w:left w:w="{self.margin if i == 0 else 0}" w:type="dxa"/><w:right w:w="{0 if photo and i == 0 else self.margin}" w:type="dxa"/></w:tcMar>'))
        elif photo:
            cells = self.row([self.width - side, side])
        else:
            cells = None
        self.at = cells[0] if cells else self.d
        self.level(self.p(c["imie"], size, True, white if band else CZARNY, self.head, after=2)).paragraph_format.line_spacing = 1
        if self.name == "redakcyjny":  # duże nazwisko: litery ciaśniej
            self.at.paragraphs[-1].runs[0]._r.get_or_add_rPr().insert_element_before(parse_xml(f'<w:spacing {nsdecls("w")} w:val="-{int(size * .5)}"/>'), "w:sz")
        big = {"klasyczny": 13, "nowoczesny": 14, "redakcyjny": 17}[self.name]
        self.p(c["naglowek"], big, band, white if band else self.accent, self.head, after=4)
        self.p("  ·  ".join(c["kontakt"]), 10, color=white if band else SZARY, after=18 if band else 6)
        if photo:
            self.at = cells[1]; par = self.p(after=0); par.alignment = 2
            par.add_run().add_picture(photo, width=Twips(1500))
        self.at = self.d
        if cells:
            self.gap(14 if band else 4)
    def h(self, text, before=12):
        rule = self.name == "klasyczny"
        par = self.level(self.p(text, 13, True, CZARNY if self.name == "redakcyjny" else self.accent, self.head, before, 5 if rule else 3, keep=True), 1)
        return self.border(par, "bottom", 6, CZARNY) if rule else par
    def clause(self, c):
        if c["klauzula"]:
            self.at = self.d; self.p(c["klauzula"], 8.5, color=SZARY, before=12)
    def edu(self, c):
        for x in c["wyksztalcenie"]:
            rest = ", ".join(v for v in (x.get("uczelnia"), x.get("okres")) if v)
            if x.get("kierunek"):
                self.p(x["kierunek"], bold=True, after=0)
            if rest:
                self.p(rest)
            if x.get("opis"):
                self.p(x["opis"], color=SZARY)
        if c["kursy"]:
            self.p(", ".join(c["kursy"]), lead=self.s["course"])

    def cv(self, c, lang):
        self.s = S[lang]; self.header(c); getattr(self, self.name)(c); self.clause(c)
        return self.d
    def klasyczny(self, c):
        s = self.s
        self.h(s["sum"], 6); self.p(c["podsumowanie"])
        if c["kluczowe"]:
            self.h(s["key"])
            for x in c["kluczowe"]:
                self.li(x["tekst"], x.get("etykieta"))
        self.h(s["job"])
        for i, j in enumerate(c["praca"]):
            par = self.p(j["stanowisko"], 11, True, before=7 if i else 0, after=0, keep=True)
            par.paragraph_format.tab_stops.add_tab_stop(Twips(self.width), WD_TAB_ALIGNMENT.RIGHT)
            r = par.add_run("\t" + j["okres"]); r.font.color.rgb = RGBColor.from_string(SZARY)
            self.p(j["firma"], color=SZARY, keep=bool(j["punkty"]))
            for x in j["punkty"]:
                self.li(x["tekst"], x.get("etykieta"))
        if c["kompetencje"] or c["jezyki"]:
            self.h(s["skill"])
            if c["kompetencje"]:
                self.p(", ".join(c["kompetencje"]))
            if c["jezyki"]:
                self.p(", ".join(c["jezyki"]), lead=s["lang"])
        if c["wyksztalcenie"] or c["kursy"]:
            self.h(s["edu"]); self.edu(c)
    def nowoczesny(self, c):
        s = self.s; side = 2940; gut = 500
        main, _, aside = self.row([self.width - side - gut, gut, side])
        _.add_paragraph(); self.at = main; self.solid = True
        self.h(s["sum"], 0); self.p(c["podsumowanie"])
        self.h(s["job"])
        for i, j in enumerate(c["praca"]):
            self.p(j["stanowisko"], 11.5, True, before=7 if i else 0, after=0, keep=True)
            self.p(f"{j['firma']}  ·  {j['okres']}", color=SZARY, keep=bool(j["punkty"]))
            for x in j["punkty"]:
                self.li(x["tekst"], x.get("etykieta"))
        if c["wyksztalcenie"] or c["kursy"]:
            self.h(s["edu"]); self.edu(c)
        self.at = aside; first = 0
        if c["kluczowe"]:
            self.h(s["ach"], first); first = 12
            for x in c["kluczowe"]:
                if x.get("etykieta"):
                    self.p(x["etykieta"], 14, True, after=0, keep=True).paragraph_format.line_spacing = 1
                self.p(x["tekst"], 10, after=8)
        for name, items in ((s["skill"], c["kompetencje"]), (s["lang"], c["jezyki"])):
            if items:
                self.h(name, first); first = 12
                for x in items:
                    self.p(x, after=1)
        if not first:
            self.p()
        self.solid = False; self.gap(2)
    def redakcyjny(self, c):
        s = self.s; left = 2550; w = [left, self.width - left]; bars = [18]
        def section(name):
            a, b = self.row(w, top=bars.pop() if bars else 6); self.at = a; self.h(name, 0); self.at = b
        section(s["sum"]); self.p(c["podsumowanie"], 12); self.gap(9)
        if c["kluczowe"]:
            section(s["ach"])
            for x in c["kluczowe"]:
                self.li(x["tekst"], x.get("etykieta"), self.accent)
            self.gap(9)
        section(s["job"]); self.p(after=0).paragraph_format.line_spacing = .8
        for j in c["praca"]:
            self.gap(2); a, b = self.row(w)
            self.at = a; self.p(j["okres"], color=SZARY, before=1)
            self.at = b; self.p(j["stanowisko"], 11.5, True, after=0, keep=True); self.p(j["firma"], color=SZARY, keep=bool(j["punkty"]))
            for x in j["punkty"]:
                self.li(x["tekst"], x.get("etykieta"))
        self.gap(9)
        if c["kompetencje"] or c["jezyki"]:
            section(s["skill"])
            if c["kompetencje"]:
                self.p(", ".join(c["kompetencje"]))
            if c["jezyki"]:
                self.p(", ".join(c["jezyki"]), lead=s["lang"])
            self.gap(9)
        if c["wyksztalcenie"] or c["kursy"]:
            section(s["edu"]); self.edu(c); self.gap(4)

    def letter(self, c, line, paragraphs):
        self.header({**c, "zdjecie": None})
        par = self.p(line, 10, color=SZARY, before=10, after=14)
        if self.name == "redakcyjny":
            self.border(par, "top", 18, CZARNY, 8)
        elif self.name == "klasyczny":
            self.border(par, "top", 6, CZARNY, 8)
        for t in paragraphs:
            self.p(t, 11, after=9)
        return self.d
