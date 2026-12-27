# Asystent rekrutacji (0.3.0)
Plugin dla Claude: od szukania ofert na portalach po followupy. **Nie zawiera żadnych danych kandydata** - profil, CV, oferty i tracker zostają w folderze i na kontach użytkownika.

Skille: start, oferty, ocena, dokumenty, aplikowanie, tracker, followup, codzienne, feedback.
Potrzebne: Gmail, Kalendarz Google, Google Sheets (Notion opcjonalnie), przeglądarka, folder na pliki, Python z `python-docx` i `Pillow`, LibreOffice (PDF).

Start: "Skonfiguruj asystenta rekrutacji".

Przed każdym commitem: `python3 scripts/prywatnosc.py <ścieżka do profil.json>`.
Testy (fikcyjny kandydat): `python3 tests/test_plugin.py`.

## Szukanie ofert
Portale i słowa kluczowe są w profilu, wzory adresów w `assets/portale.json`. Plan zapytań na dziś: `python3 scripts/szukaj.py profil.json`. Gdy lista portalu się nie otwiera, plugin szuka tych samych ofert wyszukiwarką zawężoną do jego domeny. Wyniki bez daty lub starsze niż 7 dni są oznaczane "do potwierdzenia". Poczta służy tylko do statusów. LinkedIn nie jest przeszukiwany.

## Tempo i zużycie
Zapisywane są wszystkie znalezione oferty. Jeden przebieg otwiera najwyżej 10, reszta czeka w kolejce. Obsługa: do 5 aplikacji i do 5 nowych CV dziennie, w dni robocze. Zapisane nieobsłużone oferty są sprawdzane, czy nadal są aktualne (do 10 otwarć na przebieg). CV są wielokrotnego użytku: dla oferty powstaje najpierw szablon treści, potem porównanie z gotowymi CV, a nowy plik dopiero, gdy żadne nie pasuje. Limity zmienia się w `zasady` w profil.json.

## Ograniczenia
- CV ma jeden układ z ustawianą czcionką i kolorami; dowolnego szablonu nie odwzoruje 1:1.
- Kontrola faktów w liście obejmuje liczby; zdania opisowe trzeba przeczytać.
- Poczta: tylko Gmail.
