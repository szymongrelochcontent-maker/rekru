---
name: oferty
description: This skill should be used when the user asks to "znajdź oferty", "przejrzyj alerty" or "co nowego w ofertach".
---
# Oferty
Czytaj `profil.json` i `references/zasady.md`. Brak profilu: skill start.
1. W poczcie użytkownika (tylko odczyt) szukaj od ostatniego przebiegu (domyślnie `newer_than:14d`) po nadawcach alertów dla pozycji z `zrodla` (LinkedIn: jobalerts-noreply@linkedin.com, jobs-noreply@linkedin.com; rocketjobs.pl, pracuj.pl, justjoin.it, nofluffjobs.com: from:<domena>; "Strony firm": wyszukiwarka i strony kariery). Uwzględnij też bezpośrednie maile od rekruterów i źródła wskazane przez użytkownika. Nie zakładaj etykiet.
2. Otwórz KAŻDY wątek w całości; jeden mail to często wiele ofert. Wypisz: firma, stanowisko, miejsce i tryb, widełki, link. Jeśli wyników jest więcej stron, przejdź wszystkie albo napisz, ile pominąłeś.
3. Zanim cokolwiek nazwiesz nowym: wyeksportuj arkusz do CSV i uruchom `tracker.py duplikaty tracker.csv oferty.json`. `duplikat` pomiń, `do_decyzji` pokaż użytkownikowi.
4. Dla nowych pobierz pełną treść ogłoszenia (link, strona pracodawcy, przeglądarka użytkownika). Nie obchodź blokad. Fragment z wyszukiwarki to nie treść: status "Do zastanowienia", uwaga "brak treści".
5. Sprawdź, czy ogłoszenie jest aktualne. Oceń (skill ocena). Zapisz każdą ofertę do arkusza z linkiem i oceną.
6. Podsumuj: znalezione, nowe, do aplikowania, do decyzji, bez treści.
