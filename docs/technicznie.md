# Technicznie
Skille: start, oferty, ocena, obserwowane, dokumenty, aplikowanie, tracker, followup, codzienne, feedback, pulpit, klient-bez-claude.
Narzędzia: Gmail, Kalendarz Google, Google Sheets (Notion opcjonalnie jako tracker, ale pulpit czyta tylko Google Sheets), przeglądarka, folder na pliki, Python z `python-docx` i `Pillow`, LibreOffice (PDF).

Przed każdym commitem: `python3 scripts/prywatnosc.py <ścieżka do profil.json>`.
Testy (fikcyjny kandydat): `python3 tests/test_plugin.py`. Dane testowe w kreatorze: dopisz `#test` do adresu.
Każda zmiana na `main` trafia do wszystkich, którzy włączyli automatyczne aktualizacje. Najpierw sprawdź ją na gałęzi i podbij `version` w `.claude-plugin/plugin.json`.

## Szukanie ofert
Portale i słowa kluczowe są w profilu, wzory adresów w `assets/portale.json`. Plan zapytań na dziś: `python3 scripts/szukaj.py profil.json`. Gdy lista portalu się nie otwiera, plugin szuka tych samych ofert wyszukiwarką zawężoną do jego domeny. Wyniki bez daty lub starsze niż 7 dni są oznaczane "do potwierdzenia". Poczta służy tylko do statusów.

## Baza firm
Każda znaleziona oferta z firmowego systemu rekrutacyjnego dopisuje firmę do karty Obserwowane. Potem `scripts/firmy.py` czyta jej publiczną listę ofert u źródła (Greenhouse, Lever, Ashby, Recruitee, Workable), z poszanowaniem robots.txt. Czytanie wprost wymaga dostępu do: boards-api.greenhouse.io, api.lever.co, api.eu.lever.co, api.ashbyhq.com, *.recruitee.com, apply.workable.com. Bez niego plugin otwiera do 10 list na przebieg narzędziem do pobierania stron. Firmy bez ogłoszeń: sygnały i pojedyncze szkice wiadomości, nigdy wysyłka hurtowa.

## Tempo i zużycie
Zapisywane są wszystkie znalezione oferty. Jeden przebieg otwiera najwyżej 10, reszta czeka w kolejce. Obsługa: do 5 aplikacji i do 5 nowych CV dziennie, w dni robocze. Zapisane nieobsłużone oferty są sprawdzane, czy nadal są aktualne (do 10 otwarć na przebieg). CV są wielokrotnego użytku: dla oferty powstaje najpierw szablon treści, potem porównanie z gotowymi CV, a nowy plik dopiero, gdy żadne nie pasuje. Limity zmienia się w `zasady` w profil.json.

## Klient bez Claude
`assets/klient-bez-claude/`: aplikacja Google Apps Script (formularz, foldery, arkusz klienta, panel). Funkcje bez `_` na końcu są dostępne z przeglądarki klienta, dlatego administracyjne sprawdzają właściciela. Test na atrapie usług Google: `node tests/test_panel.js`.
