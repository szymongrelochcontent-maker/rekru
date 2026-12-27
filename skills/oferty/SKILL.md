---
name: oferty
description: This skill should be used when the user asks to "znajdź oferty", "przejrzyj alerty" or "co nowego w ofertach".
---
# Oferty
Czytaj `profil.json` i `references/zasady.md`. Brak profilu: skill start.
1. W poczcie użytkownika (tylko odczyt) szukaj od ostatniego przebiegu (domyślnie `newer_than:14d`) po nadawcach alertów dla pozycji z `zrodla` (LinkedIn: jobalerts-noreply@linkedin.com, jobs-noreply@linkedin.com; rocketjobs.pl, pracuj.pl, justjoin.it, nofluffjobs.com: from:<domena>; "Strony firm": wyszukiwarka i strony kariery). Uwzględnij też bezpośrednie maile od rekruterów i źródła wskazane przez użytkownika. Nie zakładaj etykiet.
2. Najpierw sama lista, bez otwierania ogłoszeń: firma, stanowisko, miejsce i tryb, widełki, link, `wygasa`. Zacznij od najnowszych; po przerwie nie nadrabiaj wszystkiego, najwyżej 14 dni wstecz. Napisz, ile pominąłeś. Każdej ofercie daj `priorytet` z samej listy: 3 pasuje do roli i filtrów, 2 prawdopodobnie, 1 niejasne, 0 łamie twardy filtr.
3. Zanim cokolwiek nazwiesz nowym: wyeksportuj arkusz do CSV i uruchom `tracker.py duplikaty tracker.csv oferty.json`. `duplikat` pomiń, `do_decyzji` pokaż użytkownikowi.
4. `plan.py przebieg tracker.csv oferty_z_wynikiem.json profil.json --dzis RRRR-MM-DD` dzieli je na:
   - `do_przeczytania`: tylko te otwierasz w tym przebiegu.
   - `kolejka`: zapisz w arkuszu ze statusem "Do zastanowienia", krokiem "Kolejka", priorytetem i `wygasa`. Same wrócą w kolejnym przebiegu.
   - `slabe`, `wygasle`: podaj tylko liczbę; te, które są już w arkuszu, dostają uwagę i pusty kolejny krok.
   - `powod` niepusty: dziś nie otwieraj nowych, pokaż plan wysyłki.
5. Dla `do_przeczytania` pobierz pełną treść ogłoszenia (link, strona pracodawcy, przeglądarka użytkownika). Nie obchodź blokad. Fragment z wyszukiwarki to nie treść: status "Do zastanowienia", uwaga "brak treści".
6. Sprawdź, czy ogłoszenie jest aktualne. Oceń (skill ocena). Zapisz do arkusza z linkiem i oceną. Usuń krok "Kolejka"; przy werdykcie Aplikuj wpisz krok "Aplikuj (plan)".
7. Rozłóż wysyłkę: `plan.py wysylka` (skill aplikowanie).
8. Podsumuj krótko: oferty przeczytane w tym przebiegu, a o reszcie jedno zdanie z liczbami (w kolejce, odrzucone, bez treści). Nie wypisuj kolejki, chyba że użytkownik poprosi.
