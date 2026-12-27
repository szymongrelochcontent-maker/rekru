# Asystent rekrutacji (0.2.0)
Plugin dla Claude: od alertów o pracy po followupy. **Nie zawiera żadnych danych kandydata** - profil, CV, oferty i tracker zostają w folderze i na kontach użytkownika.

Skille: start, oferty, ocena, dokumenty, aplikowanie, tracker, followup, codzienne, feedback.
Potrzebne: Gmail, Kalendarz Google, Google Sheets (Notion opcjonalnie), przeglądarka, folder na pliki, Python z `python-docx` i `Pillow`, LibreOffice (PDF).

Start: "Skonfiguruj asystenta rekrutacji".

Przed każdym commitem: `python3 scripts/prywatnosc.py <ścieżka do profil.json>`.
Testy (fikcyjny kandydat): `python3 tests/test_plugin.py`.

## Ograniczenia
- CV ma jeden układ z ustawianą czcionką i kolorami; dowolnego szablonu nie odwzoruje 1:1.
- Kontrola faktów w liście obejmuje liczby; zdania opisowe trzeba przeczytać.
- Poczta: tylko Gmail.
