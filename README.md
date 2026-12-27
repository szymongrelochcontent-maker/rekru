# Asystent rekrutacji (0.8.0)
Plugin dla Claude: od szukania ofert na portalach po followupy. **Nie zawiera żadnych danych kandydata** - profil, CV, oferty i tracker zostają w folderze i na kontach użytkownika.

Skille: start, oferty, ocena, obserwowane, dokumenty, aplikowanie, tracker, followup, codzienne, feedback, pulpit.
Potrzebne: Gmail, Kalendarz Google, Google Sheets (Notion opcjonalnie), przeglądarka, folder na pliki, Python z `python-docx` i `Pillow`, LibreOffice (PDF).

## Instalacja
Zawsze z tego repo, nie z pliku .zip, bo tylko wtedy działają aktualizacje. W Claude: Plugins > Add > Add marketplace > `szymongrelochcontent-maker/rekru`, dodaj "asystent-rekrutacji" i włącz "Sync automatically". Konto GitHub nie jest potrzebne. Szczegóły i Claude Code: `references/instalacja.md`.

Start: "Skonfiguruj asystenta rekrutacji".

Przed każdym commitem: `python3 scripts/prywatnosc.py <ścieżka do profil.json>`.
Testy (fikcyjny kandydat): `python3 tests/test_plugin.py`.

## Pulpit
`assets/pulpit.html` to prywatny artefakt czytający arkusz na żywo: etapy rekrutacji, terminy na 14 dni, zapisane oferty i szczegóły każdej aplikacji. Można go zainstalować jako aplikację z poziomu aplikacji Claude na komputerze. Status zmienia się na liście, a zapis trafia do arkusza (z cofnięciem). Przy trwających rekrutacjach jest link do rozmowy mailowej. Wpisy bez zmian od ponad 45 dni trafiają do Archiwum.

## Szukanie ofert
Portale i słowa kluczowe są w profilu, wzory adresów w `assets/portale.json`. Plan zapytań na dziś: `python3 scripts/szukaj.py profil.json`. Gdy lista portalu się nie otwiera, plugin szuka tych samych ofert wyszukiwarką zawężoną do jego domeny. Wyniki bez daty lub starsze niż 7 dni są oznaczane "do potwierdzenia". Poczta służy tylko do statusów. LinkedIn nie jest przeszukiwany.

## Baza firm
Każda znaleziona oferta z firmowego systemu rekrutacyjnego dopisuje firmę do karty Obserwowane. Potem `scripts/firmy.py` czyta jej publiczną listę ofert u źródła (Greenhouse, Lever, Ashby, Recruitee, Workable), z poszanowaniem robots.txt. Czytanie wprost wymaga dostępu do: boards-api.greenhouse.io, api.lever.co, api.eu.lever.co, api.ashbyhq.com, *.recruitee.com, apply.workable.com. Bez niego plugin otwiera do 10 list na przebieg narzędziem do pobierania stron. Firmy bez ogłoszeń: sygnały i pojedyncze szkice wiadomości, nigdy wysyłka hurtowa.

## Tempo i zużycie
Zapisywane są wszystkie znalezione oferty. Jeden przebieg otwiera najwyżej 10, reszta czeka w kolejce. Obsługa: do 5 aplikacji i do 5 nowych CV dziennie, w dni robocze. Zapisane nieobsłużone oferty są sprawdzane, czy nadal są aktualne (do 10 otwarć na przebieg). CV są wielokrotnego użytku: dla oferty powstaje najpierw szablon treści, potem porównanie z gotowymi CV, a nowy plik dopiero, gdy żadne nie pasuje. Limity zmienia się w `zasady` w profil.json.

## Ograniczenia
- CV ma jeden układ z ustawianą czcionką i kolorami; dowolnego szablonu nie odwzoruje 1:1.
- Kontrola faktów w liście obejmuje liczby; zdania opisowe trzeba przeczytać.
- Poczta: tylko Gmail.
