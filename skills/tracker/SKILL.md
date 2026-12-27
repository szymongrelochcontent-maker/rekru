---
name: tracker
description: This skill should be used when the user asks "co z moimi aplikacjami", "zaktualizuj tracker", "zaimportuj tracker", "importuj z Notion" or "pokaż statusy".
---
# Tracker
Statusy: `references/statusy.md`. Źródło prawdy: arkusz (lub Notion, jeśli użytkownik wybrał).
Starszy arkusz bez kolumn `priorytet`, `wygasa`, `cv`, `sprawdzono`, `rozmowa`: dopisz je na końcu nagłówka, istniejących nie ruszaj.
Starszy arkusz bez statusu "Zatrudnienie" na liście rozwijanej: dopisz go do listy.
## Import
Wyeksportuj dotychczasową bazę do CSV w folderze użytkownika, uruchom `tracker.py import stary.csv tracker.csv`, pokaż liczby, listę powtórek i nieczytelne daty (dwuznaczne, np. 03/04/2026, rozstrzyga użytkownik), zapisz po zgodzie. Źródła nie zmieniaj.
## Aktualizacja
1. Przeszukaj pocztę szeroko (potwierdzenia, zaproszenia, odmowy, PL i EN) i przeczytaj pełne wątki. Sprawdź też wysłane: użytkownik aplikuje i odpisuje sam.
2. Aplikacja spoza trackera: dodaj ją i zaznacz.
3. Terminy rozmów bierz z kalendarza; rozbieżność z treścią maila pokaż.
4. Status ustawiony przez użytkownika (w pulpicie lub arkuszu) jest nadrzędny: nie cofaj go na podstawie starszego maila. Nowszy mail mówi co innego: pokaż i zapytaj.
5. Przy każdej trwającej rekrutacji wpisz w `rozmowa` link do wątku mailowego (`viewUrl` z Gmaila, nie z pamięci): najpierw rozmowa z człowiekiem, dopiero gdy jej nie ma, potwierdzenie aplikacji. Kilka wątków: najnowszy pierwszy, każdy w nowej linii. Alert o ofercie to nie rozmowa. Pulpit pokazuje to jako "Otwórz rozmowę".
6. Status zmieniaj tylko na podstawie dowodu; zapisz datę ostatniej zmiany, kolejny krok i jego termin.
