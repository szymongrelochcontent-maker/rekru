/**
 * Rekrutacje dla klientów bez Claude.
 * 1. Uruchom funkcję  uruchom        (tworzy foldery, listę klientów i formularz)
 * 2. Wdróż > Nowe wdrożenie > Aplikacja internetowa: "Wykonaj jako: ja", "Kto ma dostęp: każdy"
 * 3. Otwórz raz adres wdrożenia. Skrypt zapamięta go i wstawi linki do paneli.
 * Test: uruchom funkcję  klientProbny.
 */
const FOLDER = ''; // id folderu na Dysku; puste = skrypt utworzy nowy
const FIRMA = '';
const KONTAKT = '';
const PRZECHOWYWANIE = 'przez czas współpracy i do 6 miesięcy po jej zakończeniu';
const INFO_O_DANYCH =
  'Administratorem Twoich danych jest ' + FIRMA + ' (' + KONTAKT + '). Używam ich, żeby przygotować CV, znaleźć oferty i wysłać aplikacje, które zatwierdzisz ' +
  '(art. 6 ust. 1 lit. b RODO). Dane trzymam na Dysku Google, a treści przygotowuję z pomocą AI (Claude firmy Anthropic), więc mogą być przetwarzane także poza EOG. ' +
  'Pracodawcom przekazuję je dopiero po Twojej zgodzie na konkretną aplikację. Przechowuję je ' + PRZECHOWYWANIE + '. ' +
  'Możesz poprosić o dostęp do danych, poprawienie, usunięcie, ograniczenie przetwarzania lub przeniesienie oraz złożyć skargę do Prezesa UODO. ' +
  'Podanie danych jest dobrowolne, ale bez nich nie przygotuję CV. Nie wpisuj numeru PESEL, numeru dokumentu ani informacji o zdrowiu.';

// Pierwsze 19 kolumn jest takich samych jak w pluginie "asystent-rekrutacji".
const KOL = ['firma', 'stanowisko', 'status', 'link', 'widelki', 'tryb', 'sciezka', 'zrodlo', 'data_aplikacji', 'ostatnia_zmiana', 'kolejny_krok', 'termin',
  'kontakt', 'uwagi', 'priorytet', 'wygasa', 'cv', 'sprawdzono', 'rozmowa',
  'id', 'krok_klienta', 'opis_dla_klienta', 'decyzja', 'decyzja_data', 'cv_plik', 'list_plik', 'zgoda_data', 'powiadomiono'];
const KROKI = ['Wybór', 'Przygotowuję', 'Zatwierdzenie', 'Zatwierdzone', 'Wysłane', 'Nie chcę'];
const STATUSY = ['Do zastanowienia', 'CV przygotowane', 'CV wysłane', 'Odpowiedź', 'In Progress', 'Oczekuje na decyzję', 'Oferta złożona', 'Zatrudnienie', 'Odrzucone', 'Rezygnacja'];
const KARTY = {
  Aplikacje: KOL,
  Pytania: ['id_oferty', 'nr', 'pytanie', 'wymagane', 'odpowiedz', 'zmieniono'],
  Zgody: ['data', 'id_oferty', 'firma', 'stanowisko', 'cv_plik', 'cv_nazwa', 'cv_zmieniono', 'list_plik', 'odpowiedzi', 'odcisk'],
  Zgloszenia: ['data', 'id_oferty', 'firma', 'rodzaj', 'tresc', 'obsluzone'],
  Onboarding: ['data', 'pytanie', 'odpowiedz'],
  Dokumenty: ['firma', 'stanowisko', 'rodzaj', 'jezyk', 'data', 'folder'],
  Kontakty: ['firma', 'osoba', 'rola', 'email', 'uwagi'],
  Rozmowy: ['firma', 'data', 'etap', 'z_kim', 'wynik', 'notatki']
};
const KLIENCI = ['imie_nazwisko', 'email', 'aktywny', 'link_do_panelu', 'arkusz', 'folder', 'folder_dla_klienta', 'folder_od_klienta', 'klucz', 'utworzono'];
const MAX_PLIK = 10 * 1024 * 1024;
const TYPY = { pdf: 'application/pdf', docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', jpg: 'image/jpeg', jpeg: 'image/jpeg', png: 'image/png' };

/* ---------- Uruchomienie ---------- */
/** Funkcje bez "_" na końcu są widoczne z przeglądarki klienta, dlatego administracyjne działają tylko dla właściciela. */
function tylkoJa_() {
  const ja = Session.getEffectiveUser().getEmail(), kto = Session.getActiveUser().getEmail();
  if (!ja || kto !== ja) throw new Error('Brak dostępu.');
}
function uruchom() {
  tylkoJa_();
  if (!FIRMA || !KONTAKT) throw new Error('Wpisz na górze pliku FIRMA i KONTAKT.');
  const p = PropertiesService.getScriptProperties();
  if (!p.getProperty('folder')) p.setProperty('folder', (FOLDER ? DriveApp.getFolderById(FOLDER) : DriveApp.createFolder('Rekrutacje - klienci bez Claude')).getId());
  const root = DriveApp.getFolderById(p.getProperty('folder'));
  if (!p.getProperty('lista')) {
    const ss = SpreadsheetApp.create('Lista klientów'); przygotuj_(ss, { Klienci: KLIENCI });
    DriveApp.getFileById(ss.getId()).moveTo(root); p.setProperty('lista', ss.getId());
  }
  if (!p.getProperty('formularz')) {
    const f = formularz_(); DriveApp.getFileById(f.getId()).moveTo(root); p.setProperty('formularz', f.getId());
  }
  if (!ScriptApp.getProjectTriggers().some(t => t.getHandlerFunction() === 'poFormularzu'))
    ScriptApp.newTrigger('poFormularzu').forForm(FormApp.openById(p.getProperty('formularz'))).onFormSubmit().create();
  adresy();
}
function adresy() {
  tylkoJa_();
  const p = PropertiesService.getScriptProperties(), f = FormApp.openById(p.getProperty('formularz'));
  Logger.log('Formularz dla klienta: ' + f.getPublishedUrl());
  Logger.log('Edycja formularza: ' + f.getEditUrl());
  Logger.log('Lista klientów: ' + SpreadsheetApp.openById(p.getProperty('lista')).getUrl());
  Logger.log('Folder: ' + DriveApp.getFolderById(p.getProperty('folder')).getUrl());
  Logger.log('Adres paneli: ' + (p.getProperty('adres') || 'jeszcze nieznany. Wdróż aplikację internetową i otwórz jej adres jeden raz.'));
}
/** Opcjonalnie: raz na godzinę mail do klienta, gdy coś czeka na decyzję. Wyłączysz przez wylaczPowiadomienia. */
function wlaczPowiadomienia() { tylkoJa_(); wylaczPowiadomienia(); ScriptApp.newTrigger('powiadomKlientow').timeBased().everyHours(1).create(); }
function wylaczPowiadomienia() { tylkoJa_(); ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction() === 'powiadomKlientow').forEach(t => ScriptApp.deleteTrigger(t)); }

function przygotuj_(ss, karty) {
  Object.keys(karty).forEach((n, i) => {
    let s = ss.getSheetByName(n); if (!s) s = i === 0 ? ss.getSheets()[0].setName(n) : ss.insertSheet(n);
    const k = karty[n]; if (s.getMaxColumns() < k.length) s.insertColumnsAfter(s.getMaxColumns(), k.length - s.getMaxColumns());
    s.getRange(1, 1, 1, k.length).setValues([k]).setFontWeight('bold').setBackground('#3a1b2b').setFontColor('#ffffff'); s.setFrozenRows(1);
    if (n === 'Aplikacje') {
      const list = (kol, v) => s.getRange(2, k.indexOf(kol) + 1, 998, 1).setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(v, true).build());
      list('status', STATUSY); list('krok_klienta', KROKI);
    }
  });
}

/* ---------- Klienci ---------- */
function zalozKlienta_(imie, email) {
  const p = PropertiesService.getScriptProperties(), lista = SpreadsheetApp.openById(p.getProperty('lista')).getSheetByName('Klienci');
  const nazwa = String(imie).replace(/[\\\/:*?"<>|]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 80) || 'Klient bez nazwy';
  const dom = DriveApp.getFolderById(p.getProperty('folder')).createFolder(nazwa);
  const dla = dom.createFolder('Dla klienta - CV i listy'), od = dom.createFolder('Od klienta'); dom.createFolder('Prywatne - profil i notatki');
  const ss = SpreadsheetApp.create('Rekrutacje - ' + nazwa); przygotuj_(ss, KARTY); DriveApp.getFileById(ss.getId()).moveTo(dom);
  const klucz = (Utilities.getUuid() + Utilities.getUuid()).replace(/-/g, '');
  lista.appendRow([txt_(nazwa), txt_(email), 'TAK', link_(klucz), ss.getUrl(), dom.getUrl(), dla.getUrl(), od.getUrl(), klucz, teraz_()]);
  return { ss: ss, link: link_(klucz), klucz: klucz, dom: dom, dla: dla };
}
function link_(klucz) { const a = PropertiesService.getScriptProperties().getProperty('adres'); return a ? a + '?k=' + klucz : 'najpierw wdróż aplikację'; }

function poFormularzu(e) {
  if (!e || !e.response || typeof e.response.getItemResponses !== 'function') throw new Error('Brak dostępu.');
  const odp = e.response.getItemResponses().map(r => [r.getItem().getTitle(), [].concat(r.getResponse()).join(', ')]);
  const po = t => (odp.find(x => x[0] === t) || [])[1] || '', imie = po('Imię i nazwisko'), email = po('E-mail do aplikacji').trim().toLowerCase();
  const lock = LockService.getScriptLock(); lock.waitLock(30000);
  let ss, link, nowy = false;
  try {
    const jest = klienci_().find(k => k.email.toLowerCase() === email);
    if (jest) { ss = SpreadsheetApp.openByUrl(jest.arkusz); link = jest.link_do_panelu; }
    else { const k = zalozKlienta_(imie, email); ss = k.ss; link = k.link; nowy = true; }
    const d = teraz_(), o = ss.getSheetByName('Onboarding');
    o.getRange(o.getLastRow() + 1, 1, odp.length, 3).setValues(odp.map(x => [d, txt_(x[0]), txt_(x[1])]));
  } finally { lock.releaseLock(); }
  doMnie_((nowy ? 'Nowy klient: ' : 'Ponowny formularz: ') + imie, 'Arkusz: ' + ss.getUrl() + '\nPanel do wysłania klientowi: ' + link +
    (nowy ? '' : '\n\nTen e-mail był już na liście. Upewnij się, że to ta sama osoba.'));
}

function klienci_() { return wiersze_(SpreadsheetApp.openById(PropertiesService.getScriptProperties().getProperty('lista')).getSheetByName('Klienci')); }
function klient_(klucz) {
  if (!/^[0-9a-f]{64}$/.test(String(klucz || ''))) throw new Error('Ten link jest nieprawidłowy.');
  const k = klienci_().find(x => x.klucz === klucz);
  if (!k || k.aktywny !== 'TAK') throw new Error('Ten link jest nieaktywny. Napisz do mnie: ' + KONTAKT);
  return k;
}

/* ---------- Narzędzia ---------- */
function czas_() { return Utilities.formatDate(new Date(), 'Europe/Warsaw', 'yyyy-MM-dd HH:mm:ss'); }
function dzis_() { return "'" + czas_().slice(0, 10); }
function teraz_() { return "'" + czas_(); }
/** Apostrof na początku: Arkusze nie zamienią tekstu klienta na formułę, liczbę ani datę. */
function txt_(v) { const s = String(v == null ? '' : v).slice(0, 5000); return s ? "'" + s : ''; }
function wiersze_(s) {
  const v = s.getDataRange().getDisplayValues(), k = v.shift() || [];
  return v.map((r, i) => { const o = { _w: i + 2 }; k.forEach((n, j) => { if (n) o[n] = String(r[j] || '').trim(); }); return o; }).filter(o => k.some(n => n && o[n]));
}
function zapisz_(s, w, zmiany) {
  const k = s.getRange(1, 1, 1, s.getLastColumn()).getDisplayValues()[0];
  Object.keys(zmiany).forEach(n => { const i = k.indexOf(n); if (i < 0) throw new Error('W arkuszu brakuje kolumny ' + n); s.getRange(w, i + 1).setValue(zmiany[n]); });
}
function idPliku_(v) { const m = String(v || '').match(/[-\w]{25,}/); return m ? m[0] : ''; }
function doMnie_(temat, tresc) { try { MailApp.sendEmail(Session.getEffectiveUser().getEmail(), '[Rekrutacje] ' + String(temat).replace(/\s+/g, ' ').slice(0, 150), tresc); } catch (e) { console.error(e); } }

/** Pliki oferty, tylko gdy leżą w folderze tego klienta "Dla klienta". */
function plik_(k, v) {
  const id = idPliku_(v); if (!id) return null;
  let f; try { f = DriveApp.getFileById(id); } catch (e) { return null; }
  const baza = idPliku_(k.folder_dla_klienta); let kolej = [f.getParents()];
  for (let g = 0; g < 4 && kolej.length; g++) {
    const dalej = [];
    for (const it of kolej) while (it.hasNext()) { const r = it.next(); if (r.getId() === baza) return f; dalej.push(r.getParents()); }
    kolej = dalej;
  }
  return null;
}
function opisPliku_(k, v) { const f = plik_(k, v); return f ? { id: f.getId(), nazwa: f.getName(), zmieniono: f.getLastUpdated().getTime(), url: f.getUrl() } : null; }
function odcisk_(o, cv, list, pyt) {
  const t = JSON.stringify([o.id, o.firma, o.stanowisko, o.link, cv && [cv.id, cv.zmieniono], list && [list.id, list.zmieniono], pyt.map(q => [q.nr, q.pytanie, q.wymagane])]);
  return Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, t, Utilities.Charset.UTF_8).map(b => ('0' + (b & 255).toString(16)).slice(-2)).join('').slice(0, 24);
}

/* ---------- Panel ---------- */
function doGet(e) {
  const a = ScriptApp.getService().getUrl(), p = PropertiesService.getScriptProperties();
  if (a && /\/exec$/.test(a) && p.getProperty('adres') !== a) { p.setProperty('adres', a); odswiezLinki_(); }
  const t = HtmlService.createTemplateFromFile('Panel'); t.klucz = JSON.stringify(String((e && e.parameter && e.parameter.k) || '').replace(/[^0-9a-f]/g, '').slice(0, 64)); t.kontakt = KONTAKT;
  return t.evaluate().setTitle('Twoja rekrutacja').addMetaTag('viewport', 'width=device-width, initial-scale=1');
}
function odswiezLinki_() {
  const id = PropertiesService.getScriptProperties().getProperty('lista'); if (!id) return;
  const s = SpreadsheetApp.openById(id).getSheetByName('Klienci'); wiersze_(s).forEach(k => zapisz_(s, k._w, { link_do_panelu: link_(k.klucz) }));
}

function panelDane(klucz) {
  const k = klient_(klucz), ss = SpreadsheetApp.openByUrl(k.arkusz), pyt = wiersze_(ss.getSheetByName('Pytania'));
  const w = { imie: k.imie_nazwisko.split(' ')[0], wybor: [], zatwierdz: [], przygotowuje: [], toku: [], koniec: [] };
  wiersze_(ss.getSheetByName('Aplikacje')).forEach(o => {
    if (!o.id || KROKI.indexOf(o.krok_klienta) < 0) return;
    const d = { id: o.id, firma: o.firma, stanowisko: o.stanowisko, widelki: o.widelki, tryb: o.tryb, wygasa: o.wygasa, opis: o.opis_dla_klienta, link: /^https:\/\//.test(o.link) ? o.link : '' };
    if (o.krok_klienta === 'Wybór') w.wybor.push(d);
    else if (o.krok_klienta === 'Zatwierdzenie') {
      const q = pyt.filter(x => x.id_oferty === o.id), cv = opisPliku_(k, o.cv_plik), list = opisPliku_(k, o.list_plik);
      d.cv = cv; d.list = list; d.wersja = odcisk_(o, cv, list, q);
      d.pytania = q.map(x => ({ nr: x.nr, pytanie: x.pytanie, wymagane: x.wymagane === 'TAK', odpowiedz: x.odpowiedz })); w.zatwierdz.push(d);
    } else if (o.krok_klienta === 'Przygotowuję' || o.krok_klienta === 'Zatwierdzone') { d.etap = o.krok_klienta; w.przygotowuje.push(d); }
    else if (o.krok_klienta === 'Wysłane') {
      d.etap = o.status; d.wyslano = o.data_aplikacji; d.termin = o.termin;
      (['Zatrudnienie', 'Odrzucone', 'Rezygnacja'].indexOf(o.status) >= 0 ? w.koniec : w.toku).push(d);
    }
  });
  const kiedy = x => /^\d{4}-\d\d-\d\d/.test(x.wygasa) ? x.wygasa : '9999'; w.wybor.sort((a, b) => kiedy(a) < kiedy(b) ? -1 : 1); w.zatwierdz.sort((a, b) => kiedy(a) < kiedy(b) ? -1 : 1);
  return w;
}
/** Wspólna oprawa zapisu: blokada, właściwy klient, oferta na oczekiwanym etapie. */
function zmien_(klucz, id, krok, fn) {
  const k = klient_(klucz), lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const ss = SpreadsheetApp.openByUrl(k.arkusz), s = ss.getSheetByName('Aplikacje'), o = wiersze_(s).find(x => x.id === String(id));
    if (!o || (krok && o.krok_klienta !== krok)) throw new Error('Ta oferta zmieniła się w międzyczasie. Odśwież panel.');
    const w = fn(k, ss, s, o); SpreadsheetApp.flush(); return w || true;
  } finally { lock.releaseLock(); }
}
function panelWybor(klucz, id, chce, powod) {
  return zmien_(klucz, id, 'Wybór', (k, ss, s, o) => {
    zapisz_(s, o._w, { krok_klienta: chce === true ? 'Przygotowuję' : 'Nie chcę', decyzja: txt_(chce === true ? 'Chcę' : 'Nie chcę' + (powod ? ': ' + String(powod).slice(0, 500) : '')), decyzja_data: teraz_(), ostatnia_zmiana: dzis_() });
    if (chce === true) doMnie_(k.imie_nazwisko + ' chce aplikować: ' + o.firma, o.stanowisko + '\n' + o.link + '\n' + k.arkusz);
  });
}
function panelZatwierdz(klucz, id, odpowiedzi, wersja) {
  return zmien_(klucz, id, 'Zatwierdzenie', (k, ss, s, o) => {
    const ps = ss.getSheetByName('Pytania'), q = wiersze_(ps).filter(x => x.id_oferty === o.id), cv = opisPliku_(k, o.cv_plik), list = opisPliku_(k, o.list_plik);
    if (!cv) throw new Error('Nie widzę pliku CV. Nic nie zostało zatwierdzone, napisz do mnie.');
    if (wersja !== odcisk_(o, cv, list, q)) throw new Error('CV albo pytania zmieniły się od otwarcia panelu. Odśwież i sprawdź jeszcze raz.');
    const odp = q.map(x => ({ q: x, a: String((odpowiedzi || {})[x.nr] || '').trim().slice(0, 3000) }));
    if (odp.some(x => x.q.wymagane === 'TAK' && !x.a)) throw new Error('Odpowiedz na wszystkie pytania z gwiazdką.');
    const d = teraz_();
    odp.forEach(x => zapisz_(ps, x.q._w, { odpowiedz: txt_(x.a), zmieniono: d }));
    ss.getSheetByName('Zgody').appendRow([d, txt_(o.id), txt_(o.firma), txt_(o.stanowisko), cv.id, txt_(cv.nazwa), new Date(cv.zmieniono).toISOString(), list ? list.id : '', txt_(odp.map(x => x.q.pytanie + ' -> ' + x.a).join('\n')), txt_(wersja)]);
    zapisz_(s, o._w, { krok_klienta: 'Zatwierdzone', zgoda_data: d, ostatnia_zmiana: dzis_() });
    doMnie_('ZGODA: ' + k.imie_nazwisko + ', ' + o.firma, 'Można wysłać: ' + o.stanowisko + '\n' + o.link + '\nCV: ' + cv.url + '\n' + k.arkusz);
  });
}
function panelPoprawki(klucz, id, tresc) {
  if (!String(tresc || '').trim()) throw new Error('Napisz, co poprawić.');
  return zmien_(klucz, id, 'Zatwierdzenie', (k, ss, s, o) => {
    ss.getSheetByName('Zgloszenia').appendRow([teraz_(), txt_(o.id), txt_(o.firma), 'Poprawki', txt_(tresc), '']);
    zapisz_(s, o._w, { krok_klienta: 'Przygotowuję', ostatnia_zmiana: dzis_() }); doMnie_('Poprawki: ' + k.imie_nazwisko + ', ' + o.firma, String(tresc).slice(0, 3000) + '\n\n' + k.arkusz);
  });
}
function panelZglos(klucz, id, rodzaj, tresc) {
  if (['Zaproszenie na rozmowę', 'Pytanie od firmy', 'Odmowa', 'Oferta pracy', 'Rezygnuję'].indexOf(rodzaj) < 0) throw new Error('Wybierz, co się wydarzyło.');
  return zmien_(klucz, id, 'Wysłane', (k, ss, s, o) => {
    ss.getSheetByName('Zgloszenia').appendRow([teraz_(), txt_(o.id), txt_(o.firma), rodzaj, txt_(tresc), '']);
    doMnie_(rodzaj + ': ' + k.imie_nazwisko + ', ' + o.firma, String(tresc || '').slice(0, 3000) + '\n\n' + k.arkusz);
  });
}
function panelWgraj(klucz, nazwa, dane) {
  const k = klient_(klucz), n = String(nazwa || '').replace(/[^\p{L}\p{N}._ -]/gu, ' ').trim().slice(-100), typ = TYPY[(n.split('.').pop() || '').toLowerCase()];
  if (!typ) throw new Error('Wyślij plik PDF, DOCX, JPG lub PNG.');
  if (String(dane).length > MAX_PLIK * 1.4) throw new Error('Plik ma ponad 10 MB.');
  const od = DriveApp.getFolderById(idPliku_(k.folder_od_klienta)); let ile = 0; const it = od.getFiles(); while (it.hasNext()) { it.next(); if (++ile >= 40) throw new Error('Masz już 40 plików. Napisz do mnie.'); }
  const f = od.createFile(Utilities.newBlob(Utilities.base64Decode(dane), typ, czas_().slice(0, 16).replace(':', '.') + ' ' + n));
  doMnie_('Plik od: ' + k.imie_nazwisko, f.getName() + '\n' + f.getUrl()); return true;
}
/** Zwraca plik klientowi bez konta Google. Tylko pliki przypięte do jego ofert. */
function panelPlik(klucz, id) {
  const k = klient_(klucz), jest = wiersze_(SpreadsheetApp.openByUrl(k.arkusz).getSheetByName('Aplikacje')).some(o => ['Zatwierdzenie', 'Zatwierdzone', 'Wysłane'].indexOf(o.krok_klienta) >= 0 && [idPliku_(o.cv_plik), idPliku_(o.list_plik)].indexOf(id) >= 0);
  const f = jest && plik_(k, id); if (!f) throw new Error('Nie znalazłem tego pliku.');
  const b = f.getBlob(); return { nazwa: f.getName(), typ: b.getContentType(), dane: Utilities.base64Encode(b.getBytes()) };
}

function powiadomKlientow(e) {
  if (!ScriptApp.getProjectTriggers().some(t => t.getHandlerFunction() === 'powiadomKlientow' && e && t.getUniqueId() === e.triggerUid)) tylkoJa_();
  klienci_().filter(k => k.aktywny === 'TAK' && /@/.test(k.email) && /^https/.test(k.link_do_panelu)).forEach(k => {
    try {
      const s = SpreadsheetApp.openByUrl(k.arkusz).getSheetByName('Aplikacje');
      const nowe = wiersze_(s).filter(o => o.id && ['Wybór', 'Zatwierdzenie'].indexOf(o.krok_klienta) >= 0 && o.powiadomiono !== o.krok_klienta); if (!nowe.length) return;
      MailApp.sendEmail(k.email, 'Coś czeka na Twoją decyzję (' + nowe.length + ')', 'Cześć ' + k.imie_nazwisko.split(' ')[0] + ',\n\nw panelu czeka: ' + nowe.length + '. Im szybciej odpowiesz, tym większa szansa, że oferta będzie jeszcze aktualna.\n\n' + k.link_do_panelu + '\n\nNie przesyłaj nikomu tego linku, daje dostęp do Twojej rekrutacji.\n\n' + FIRMA, { name: FIRMA });
      nowe.forEach(o => zapisz_(s, o._w, { powiadomiono: o.krok_klienta }));
    } catch (e) { console.error(k.imie_nazwisko + ': ' + e); }
  });
}

/* ---------- Klient próbny (zmyślone dane) ---------- */
function klientProbny() {
  tylkoJa_();
  const jest = klienci_().find(x => x.imie_nazwisko === 'Test Testowa');
  const k = jest ? { ss: SpreadsheetApp.openByUrl(jest.arkusz), link: jest.link_do_panelu, dla: DriveApp.getFolderById(idPliku_(jest.folder_dla_klienta)) } : zalozKlienta_('Test Testowa', '');
  if (jest) ['Aplikacje', 'Pytania', 'Zgody', 'Zgloszenia'].forEach(n => { const a = k.ss.getSheetByName(n); a.getRange(2, 1, a.getMaxRows() - 1, a.getMaxColumns()).clearContent(); });
  const s = k.ss.getSheetByName('Aplikacje'), cv = k.dla.createFile(Utilities.newBlob('<h1>Test Testowa</h1><p>Przykładowe CV. To tylko test.</p>', 'text/html', 'cv.html').getAs('application/pdf').setName('CV - Test Testowa.pdf'));
  const dodaj = o => s.appendRow(KOL.map(n => o[n] || ''));
  dodaj({ id: 'T-1', firma: 'Przykładowa Firma A', stanowisko: 'Specjalistka ds. obsługi klienta', status: 'Do zastanowienia', widelki: '7000-9000 zł brutto', tryb: 'Zdalnie', krok_klienta: 'Wybór', opis_dla_klienta: 'Pasuje do Twojego doświadczenia. Minus: dyżur w co czwartą sobotę.', link: 'https://example.com/oferta-a', wygasa: "'2027-01-10" });
  dodaj({ id: 'T-2', firma: 'Przykładowa Firma B', stanowisko: 'Koordynatorka biura', status: 'CV przygotowane', tryb: 'Hybrydowo', krok_klienta: 'Zatwierdzenie', cv_plik: cv.getUrl(), link: 'https://example.com/oferta-b' });
  dodaj({ id: 'T-3', firma: 'Przykładowa Firma C', stanowisko: 'Asystentka zarządu', status: 'CV wysłane', krok_klienta: 'Wysłane', data_aplikacji: "'2026-12-20", link: 'https://example.com/oferta-c' });
  const p = k.ss.getSheetByName('Pytania'); p.appendRow(['T-2', 1, 'Od kiedy możesz zacząć?', 'TAK', 'od lutego', '']); p.appendRow(['T-2', 2, 'Czy zgadzasz się na udział w przyszłych rekrutacjach tej firmy?', 'TAK', '', '']);
  Logger.log('Panel próbny: ' + k.link);
}

/* ---------- Formularz ---------- */
/** Uruchom raz, jeśli formularz już istnieje: dodaje podglądy układów CV nad pytaniem o styl. Ponowne uruchomienie podmienia obrazki. */
function pokazUkladyCV() { tylkoJa_(); wstawUklady_(FormApp.openById(PropertiesService.getScriptProperties().getProperty('formularz'))); }
function wstawUklady_(f) {
  if (typeof UKLADY_CV === 'undefined') { Logger.log('Brak pliku Uklady: formularz bez podglądów CV.'); return; }
  const tytul = n => 'Układ CV: ' + n, nazwy = Object.keys(UKLADY_CV), pytanie = f.getItems().find(i => i.getTitle() === 'Jaki styl CV do Ciebie pasuje?');
  if (!pytanie) throw new Error('W formularzu nie ma pytania o styl CV.');
  f.getItems().filter(i => nazwy.some(n => i.getTitle() === tytul(n))).forEach(i => f.deleteItem(i));
  nazwy.forEach(n => {
    const o = f.addImageItem().setTitle(tytul(n)).setHelpText('Przykład. Osoba i firmy są zmyślone.').setWidth(600)
      .setImage(Utilities.newBlob(Utilities.base64Decode(UKLADY_CV[n]), 'image/png', n + '.png'));
    f.moveItem(o.getIndex(), f.getItems().find(i => i.getTitle() === 'Jaki styl CV do Ciebie pasuje?').getIndex());
  });
}
function formularz_() {
  const f = FormApp.create('Opowiedz mi o swojej pracy');
  f.setDescription('Na tej podstawie przygotuję Twoje CV i zacznę szukać ofert. Pisz zwykłymi zdaniami, jak do znajomego. W telefonie możesz podyktować odpowiedzi mikrofonem na klawiaturze.')
    .setProgressBar(true).setShowLinkToRespondAgain(false).setAllowResponseEdits(false).setCollectEmail(false)
    .setConfirmationMessage('Dziękuję, mam Twoje odpowiedzi. Odezwę się z pytaniami uzupełniającymi i linkiem do Twojego panelu. Stare CV i zdjęcie dodasz w panelu.');
  const t = (n, r, h) => f.addTextItem().setTitle(n).setRequired(!!r).setHelpText(h || ''), a = (n, r, h) => f.addParagraphTextItem().setTitle(n).setRequired(!!r).setHelpText(h || '');
  const w = (n, v, r, h) => f.addMultipleChoiceItem().setTitle(n).setChoiceValues(v).setRequired(!!r).setHelpText(h || ''), s = (n, h) => f.addPageBreakItem().setTitle(n).setHelpText(h || '');
  t('Imię i nazwisko', true);
  t('E-mail do aplikacji', true, 'Trafi do CV. Na ten adres będą odpisywać firmy.').setValidation(FormApp.createTextValidation().requireTextIsEmail().setHelpText('Wpisz poprawny adres e-mail.').build());
  t('Telefon', true); t('Miasto', true); t('Link do profilu LinkedIn lub portfolio');
  s('Czego szukasz', 'Dzięki temu nie będę pokazywać ofert, które odpadają na starcie.');
  w('Dlaczego szukasz pracy?', ['Chcę zmienić zawód lub branżę', 'Chcę awansować', 'Chcę więcej zarabiać', 'Chcę robić dalej to samo, w innej firmie', 'Pilnie potrzebuję pracy', 'Wracam po przerwie', 'Inny powód, opiszę go na końcu'], true);
  a('Jakie stanowiska Cię interesują?', true, 'Wpisz jedno w linii.');
  w('Tryb pracy', ['Tylko zdalnie', 'Hybrydowo lub zdalnie', 'Stacjonarnie', 'Bez znaczenia'], true);
  f.addCheckboxItem().setTitle('Jaka umowa wchodzi w grę?').setHelpText('Możesz zaznaczyć kilka.').setChoiceValues(['Umowa o pracę', 'Umowa zlecenie', 'B2B', 'Freelance']).setRequired(true);
  t('Ile chcesz zarabiać?', true, 'Np. od 8000 zł brutto miesięcznie. Podam tę kwotę w formularzach, jeśli ją zatwierdzisz.');
  t('Od kiedy możesz zacząć i jaki masz okres wypowiedzenia?', true);
  a('Czego na pewno nie chcesz?', false, 'Branże, zadania, godziny pracy, konkretne firmy. Wpisz też obecną firmę, jeśli nie ma się dowiedzieć, że szukasz pracy.');
  s('Obecna lub ostatnia praca', 'To najważniejsza część. Im więcej konkretów, tym lepsze CV. Podawaj tylko to, co potwierdzisz na rozmowie.');
  t('Firma (obecna lub ostatnia)', true); t('Stanowisko (obecne lub ostatnie)', true); t('Od kiedy do kiedy (obecna lub ostatnia praca)', true, 'Np. 03.2022 - obecnie');
  a('Co robisz na co dzień?', true, 'Opisz zwykły dzień: zadania, narzędzia, z kim pracujesz.'); a('Co udało Ci się poprawić, zbudować albo uratować?');
  a('Jakie liczby to pokazują?', false, 'Ilu klientów, ile osób w zespole, jaki budżet, o ile szybciej. Szacunki też pomagają, dopisz wtedy „około”.');
  s('Wcześniejsze doświadczenie', 'Jeśli to Twoja pierwsza praca, przejdź dalej.');
  t('Firma (poprzednia)'); t('Stanowisko (poprzednie)'); t('Od kiedy do kiedy (poprzednia praca)'); a('Zadania, efekty i liczby (poprzednia praca)');
  a('Wcześniejsze prace, staże, wolontariat, własne projekty', false, 'Dla każdej: firma, stanowisko, daty i jedno lub dwa zdania o tym, co było ważne.');
  s('Wykształcenie i umiejętności'); a('Szkoła lub uczelnia, kierunek, lata', true); a('Kursy i certyfikaty'); t('Języki i poziom', true, 'Np. polski ojczysty, angielski B2'); a('Programy i narzędzia, które znasz'); a('Za co chwalą Cię inni w pracy?');
  s('Twoje CV'); w('Jaki styl CV do Ciebie pasuje?', ['Nie wiem, zaproponuj', 'Klasyczny: spokojny, jedna kolumna', 'Nowoczesny: mocny nagłówek i kolor', 'Redakcyjny: wyrazista typografia, dużo światła']);
  w('Zdjęcie w CV', ['Bez zdjęcia', 'Ze zdjęciem, dodam je w panelu']); w('Język CV', ['Polski', 'Angielski', 'Polski i angielski']);
  w('Zgoda na udział w przyszłych rekrutacjach danej firmy', ['Pytaj mnie za każdym razem', 'Nie zgadzam się', 'Zgadzam się'], false, 'Wiele formularzy o to pyta. Zgoda jest dobrowolna.');
  a('Co jeszcze powinienem wiedzieć?');
  s('Twoje dane', INFO_O_DANYCH); f.addCheckboxItem().setTitle('Potwierdzenia').setChoiceValues(['Znam informację o przetwarzaniu moich danych', 'Podane informacje są prawdziwe']).setRequired(true)
    .setValidation(FormApp.createCheckboxValidation().requireSelectExactly(2).setHelpText('Zaznacz oba potwierdzenia.').build());
  wstawUklady_(f);
  try { f.setPublished(true); } catch (e) { Logger.log('Opublikuj formularz ręcznie przyciskiem Opublikuj.'); }
  return f;
}
