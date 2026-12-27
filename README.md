# Asystent rekrutacji (0.2.3)
Plugin dla Claude: od alertów o pracy po followupy. **Nie zawiera żadnych danych kandydata** - profil, CV, oferty i tracker zostają w folderze i na kontach użytkownika.

Skille: start, oferty, ocena, dokumenty, aplikowanie, tracker, followup, codzienne, feedback.
Potrzebne: Gmail, Kalendarz Google, Google Sheets (Notion opcjonalnie), przeglądarka, folder na pliki, Python z `python-docx` i `Pillow`, LibreOffice (PDF).

Start: "Skonfiguruj asystenta rekrutacji".

Przed każdym commitem: `python3 scripts/prywatnosc.py <ścieżka do profil.json>`.
Testy (fikcyjny kandydat): `python3 tests/test_plugin.py`.

## Tempo i zużycie
Jeden przebieg otwiera najwyżej 5 ofert, reszta czeka w kolejce. Aplikacje są rozkładane po 3 dziennie w dni robocze. CV są wielokrotnego użytku: dla oferty powstaje najpierw szablon treści, potem porównanie z gotowymi CV, a nowy plik dopiero, gdy żadne nie pasuje. Limity zmienia się w `zasady` w profil.json.

## Ograniczenia
- CV ma jeden układ z ustawianą czcionką i kolorami; dowolnego szablonu nie odwzoruje 1:1.
- Kontrola faktów w liście obejmuje liczby; zdania opisowe trzeba przeczytać.
- Poczta: tylko Gmail.
