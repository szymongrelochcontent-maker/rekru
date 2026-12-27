---
name: start
description: This skill should be used when the user says "skonfiguruj asystenta rekrutacji", "start rekrutacji", "onboarding", "onboarding gotowy", "ustaw mój profil kandydata", asks how to install, update or share this plugin ("zainstaluj plugin", "zaktualizuj plugin", "wyślij plugin klientowi"), or when no profil.json exists yet.
---
# Konfiguracja
Przeczytaj `${CLAUDE_PLUGIN_ROOT}/references/zasady.md` i `references/profil.md`.
Pytanie o instalację, aktualizację lub przekazanie pluginu: postępuj według `${CLAUDE_PLUGIN_ROOT}/references/instalacja.md` i nie zaczynaj konfiguracji.
Publikowanie (dotyczy każdej strony z `assets/`): skopiuj plik do folderu roboczego jako `index.html`, bo plików z katalogu pluginu nie da się wysłać wprost. Najpierw utwórz artefakt bez `mcp` i `desktop`, dopiero potem ustaw pełne uprawnienia i sprawdź, czy się zapisały. Bez nich strona otwiera się, ale nie zapisuje danych i nie czyta arkusza.
1. Utwórz z `${CLAUDE_PLUGIN_ROOT}/assets/onboarding.html` prywatny artefakt użytkownika (uprawnienia: `db` z regułą `config` tylko dla właściciela, `assets`, `mcp`: Gmail `list_labels`, Google Calendar `list_calendars`, Google Drive `list_recent_files`, Google Sheets `get_spreadsheet`, Notion `notion-get-teams`) i otwórz go. Jeśli już istnieje, użyj istniejącego.
2. Po "onboarding gotowy": odczytaj z bazy artefaktu dokument `config/profile`, zapisz go jako JSON w folderze użytkownika i uruchom `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/profil.py z-onboardingu onboarding.json profil.json`. Pliki z `pliki` w profil.json (CV, szablon, zdjęcie) pobierz po id z assetów artefaktu do tego folderu. Bez artefaktów: zbierz te same pola w rozmowie.
3. Folder wskazuje użytkownik w aplikacji (+, "Add folder"). Nie każ wpisywać ścieżki.
4. Z CV uzupełnij `fakty` (każde osiągnięcie jako osobny punkt z id i krótką etykietą). Liczby przepisuj dokładnie. Uzupełnij też `wyksztalcenie` i `kursy`. Obecny pracodawca z CV, którego nie ma w `pomin_pracodawcow`: zapytaj i dopisz. Rozbieżność między formularzem a CV (kontakt, poziom języka): pokaż i zapytaj, co jest prawdą.
5. Zaproponuj zgodnie z `cel` (`references/cele.md`) 1-3 ścieżki pozycjonowania z ich nagłówkiem i podsumowaniem oraz listę atutów i ryzyk widocznych w CV. Zapisz po akceptacji.
6. Z szablonu odczytaj czcionkę i kolory do `wyglad`. Bez własnego szablonu: układ wybiera kandydat z propozycji (skill dokumenty). Układ nietypowy, którego skrypt nie odwzoruje: powiedz to od razu.
7. `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/profil.py sprawdz profil.json`.
8. Załóż arkusz z kartami Aplikacje, Dokumenty, Kontakty, Rozmowy (nagłówki z `tracker.py naglowki`) i Obserwowane (`firmy.py naglowki`). Ma dotychczasowy tracker: zaimportuj go (skill tracker) ZANIM przejrzysz pierwsze oferty. Potem utwórz pulpit (skill pulpit) i pokaż, jak dodać go na komputer i telefon.
9. Do każdej roli zaproponuj 2-4 słowa kluczowe po polsku i angielsku (`wyszukiwanie.slowa`), bo portale tytułują te same stanowiska różnie. Zapisz po akceptacji i sprawdź `szukaj.py profil.json`. Podaj limity z `references/profil.md` (oferty na przebieg, aplikacje dziennie, nowe CV) i zmień je, jeśli użytkownik chce. Zbuduj po jednym bazowym CV na ścieżkę dopiero przy pierwszej ofercie z tej ścieżki.
10. Sprawdź pocztę, kalendarz, arkusz. Zaproponuj codzienne zadanie (skill codzienne) i utwórz je tylko po zgodzie.
