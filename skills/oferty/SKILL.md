---
name: oferty
description: This skill should be used when the user asks to "znajdź oferty", "przejrzyj alerty" or "co nowego w ofertach".
---
# Oferty
Czytaj `profil.json` i `references/zasady.md`. Brak profilu: skill start.
1. W poczcie użytkownika (tylko odczyt) szukaj od ostatniego przebiegu (domyślnie `newer_than:14d`) po nadawcach alertów dla pozycji z `zrodla` (LinkedIn: jobalerts-noreply@linkedin.com, jobs-noreply@linkedin.com; rocketjobs.pl, pracuj.pl, justjoin.it, nofluffjobs.com: from:<domena>; "Strony firm": wyszukiwarka i strony kariery). Uwzględnij też bezpośrednie maile od rekruterów i źródła wskazane przez użytkownika. Nie zakładaj etykiet.
2. Najpierw sama lista, bez otwierania ogłoszeń: firma, stanowisko, miejsce i tryb, widełki, link, `wygasa`. Zacznij od najnowszych; po przerwie cofnij się do ostatniego przebiegu. Liczby ofert na liście nie ograniczaj; stron, których nie udało się przejrzeć, nie przemilczaj. Każdej ofercie daj `priorytet` z samej listy: 3 pasuje do roli i filtrów, 2 prawdopodobnie, 1 niejasne, 0 łamie twardy filtr.
3. Zanim cokolwiek nazwiesz nowym: wyeksportuj arkusz do CSV i uruchom `tracker.py duplikaty tracker.csv oferty.json`. `duplikat` pomiń, `do_decyzji` pokaż użytkownikowi.
4. Stan i podział (oba polecenia na tym samym eksporcie arkusza i `oferty_z_wynikiem.json`):
   - `plan.py stan tracker.csv oferty_z_wynikiem.json profil.json --dzis RRRR-MM-DD`: zapisane nieobsłużone oferty. `nieaktualne`: krok "Nieaktualna" i powód w uwagach. `potwierdzone_z_listy`: wpisz dzisiejszą datę w `sprawdzono`, bez otwierania. `do_sprawdzenia`: otwórz link i sprawdź tylko, czy nabór trwa; wpisz `sprawdzono`, a nowy termin do `wygasa`. Zakończony: "Nieaktualna". Strona się nie otwiera: to nie dowód, że nabór się skończył: zapisz w uwagach "nie udało się sprawdzić", a w `sprawdzono` datę próby, żeby nie blokowała kolejnych.
   - `plan.py przebieg tracker.csv oferty_z_wynikiem.json profil.json --dzis RRRR-MM-DD`: dopisz do arkusza WSZYSTKIE wiersze z `do_zapisania.csv`, zanim zaczniesz czytać. Potem otwierasz tylko `do_przeczytania`; reszta sama wróci w kolejnych przebiegach.
5. Dla `do_przeczytania` pobierz pełną treść ogłoszenia (link, strona pracodawcy, przeglądarka użytkownika). Nie obchodź blokad. Fragment z wyszukiwarki to nie treść: status "Do zastanowienia", uwaga "brak treści".
6. Sprawdź, czy ogłoszenie jest aktualne. Oceń (skill ocena). Uzupełnij wiersz w arkuszu o ocenę i `sprawdzono`. Usuń krok "Kolejka"; przy werdykcie Aplikuj wpisz krok "Aplikuj (plan)".
7. Rozłóż wysyłkę: `plan.py wysylka` (skill aplikowanie).
8. Podsumuj krótko: oferty przeczytane w tym przebiegu, a o reszcie jedno zdanie z liczbami (zapisane, w kolejce, nieaktualne, niesprawdzone, bez treści). Nie wypisuj kolejki, chyba że użytkownik poprosi.
