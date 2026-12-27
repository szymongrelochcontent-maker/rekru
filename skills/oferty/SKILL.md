---
name: oferty
description: This skill should be used when the user asks to "znajdź oferty", "przeszukaj portale" or "co nowego w ofertach".
---
# Oferty
Czytaj `profil.json`, `references/zasady.md` i `references/cele.md` (cel zmienia `priorytet` i zakres ról). Brak profilu: skill start.
Źródłem są portale, strony karier firm i wyszukiwarka. Alerty i newslettery z poczty nie są źródłem ofert.
1. `szukaj.py profil.json --dzis RRRR-MM-DD` daje zapytania na dziś (ważne codziennie, reszta rotuje). Stary profil z `zrodla`: najpierw `profil.py migruj profil.json`. Jeśli role nie mają odmian PL i EN w `wyszukiwanie.slowa`, zaproponuj je i zapisz po zgodzie. Licz wszystkie wywołania; razem najwyżej `limit_wywolan`, a na czytanie i sprawdzanie zostaw 20.
2. Dla każdego zapytania:
   - Jest `url`: otwórz listę. To najlepsze źródło, bo zwykle podaje, ile dni zostało. Kolejne strony (`strona`) do `limit_stron`, tylko gdy na poprzedniej były pasujące nowe oferty; dalsze strony to często zupełnie inne stanowiska.
   - Lista się nie otwiera (błąd, blokada, brak zgody): nie ponawiaj i nie próbuj innych adresów tego portalu w tym przebiegu. Resztę jego zapytań zrób przez `zapas`: wyszukiwarka zawężona do `domeny`. Zapisz to do raportu. Nie obchodź blokad, logowania ani CAPTCHA. LinkedIna nie przeszukuj.
   - Brak `url`: od razu `zapas`.
   - Dwa kolejne zapytania na portalu bez niczego nowego: pomiń jego pozostałe zapytania w tym przebiegu.
3. Wynik wyszukiwarki to trop, nie oferta. Z listy wyników w portalu lub profilu firmy wypisz pojedyncze ogłoszenia. Z agregatora (Indeed, Jooble) weź nazwę firmy i rolę, a link znajdź u źródła. Dla każdej oferty zapisz do `oferty.json`: firma, stanowisko, tryb, widelki, link, zrodlo, wygasa ("zostało N dni" przelicz na datę) oraz:
   - `wiek_dni`: z daty publikacji, "Page age" albo daty kopii strony. Brak daty: pomiń pole, nie zgaduj.
   - `archiwalna`: true, gdy strona mówi "Archiwalne", "oferta wygasła" lub podobnie.
   - `priorytet` z samego opisu, bez otwierania: 3 pasuje do roli i filtrów, 2 prawdopodobnie, 1 niejasne, 0 łamie twardy filtr albo jest z zupełnie innej dziedziny niż szukane role.
   Liczby zapisywanych ofert nie ograniczaj.
   **Baza firm.** Wyeksportuj kartę Obserwowane do `firmy.csv` (brak karty: załóż ją z `firmy.py naglowki`), a potem:
   - `firmy.py ucz firmy.csv oferty.json`: firmy z dzisiejszych wyników zostają w bazie.
   - `firmy.py pobierz firmy.csv profil.json oferty_firm.json --dzis RRRR-MM-DD`: czyta oferty prosto z publicznych list firm, od razu tylko pasujące. Nie zużywa to limitu wywołań. Dołącz wynik do `oferty.json`.
   - `do_pobrania_recznie`: powłoka nie ma dostępu do sieci. Otwórz te adresy narzędziem do pobierania stron, wypisz pasujące oferty (`wiek_dni` z daty kopii) i wpisz `ostatnio`. Powiedz użytkownikowi raz, że te listy będą czytane bez limitu, gdy doda hosty z `scripts/firmy.py` do dozwolonych w ustawieniach (Capabilities).
   - Zapisz bazę z powrotem do karty. Oferta z wyszukiwarki, której nie ma na świeżej liście tej samej firmy: `archiwalna`: true.
4. Zanim cokolwiek nazwiesz nowym: wyeksportuj arkusz do CSV i uruchom `tracker.py duplikaty tracker.csv oferty.json`. `duplikat` pomiń, ale uzupełnij w istniejącym wierszu brakujący link, widełki lub termin; `do_decyzji` pokaż użytkownikowi.
5. Stan i podział (oba polecenia na tym samym eksporcie arkusza i `oferty_z_wynikiem.json`):
   - `plan.py stan tracker.csv oferty_z_wynikiem.json profil.json --dzis RRRR-MM-DD`: zapisane nieobsłużone oferty. `nieaktualne`: krok "Nieaktualna" i powód w uwagach. `potwierdzone_z_listy`: wpisz dzisiejszą datę w `sprawdzono`, bez otwierania. `do_sprawdzenia`: otwórz link i sprawdź tylko, czy nabór trwa; wpisz `sprawdzono`, a nowy termin do `wygasa`. Zakończony: "Nieaktualna". Strona się nie otwiera: to nie dowód, że nabór się skończył: zapisz w uwagach "nie udało się sprawdzić", a w `sprawdzono` datę próby, żeby nie blokowała kolejnych.
   - `plan.py przebieg tracker.csv oferty_z_wynikiem.json profil.json --dzis RRRR-MM-DD`: dopisz do arkusza WSZYSTKIE wiersze z `do_zapisania.csv`, zanim zaczniesz czytać. Potem otwierasz tylko `do_przeczytania`; reszta sama wróci w kolejnych przebiegach.
6. Dla `do_przeczytania` pobierz pełną treść ogłoszenia (link, strona pracodawcy, przeglądarka użytkownika). Nie obchodź blokad. Fragment z wyszukiwarki to nie treść: status "Do zastanowienia", uwaga "brak treści".
7. Sprawdź, czy ogłoszenie jest aktualne: termin, przycisk aplikowania, data. Potwierdzone: usuń z uwag "do potwierdzenia". Bez potwierdzenia werdykt najwyżej Do decyzji. Oceń (skill ocena). Uzupełnij wiersz w arkuszu o ocenę i `sprawdzono`. Usuń krok "Kolejka"; przy werdykcie Aplikuj wpisz krok "Aplikuj (plan)".
8. Rozłóż wysyłkę: `plan.py wysylka` (skill aplikowanie).
9. Podsumuj krótko: oferty przeczytane w tym przebiegu, a o reszcie jedno zdanie z liczbami (zapisane, w kolejce, nieaktualne, niesprawdzone, bez treści) oraz dla każdego portalu: sposób (lista czy wyszukiwarka), znalezione, nowe. Podaj, ile zapytań zostało na kolejne dni i co się nie otworzyło. Nie wypisuj kolejki, chyba że użytkownik poprosi.
