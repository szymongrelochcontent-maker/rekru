---
name: aplikowanie
description: This skill should be used when the user says "aplikuj", "wyślij aplikację", "wypełnij formularz" or "zaplanuj wysyłkę".
---
# Aplikowanie
## Plan wysyłki
`plan.py wysylka tracker.csv profil.json --dzis RRRR-MM-DD` rozkłada oferty z krokiem "Aplikuj (plan)": najpierw wygasające, potem najlepiej dopasowane, najwyżej `wysylka_dziennie` w dni z `dni_wysylki`. Zaległe przelicza od nowa, więc nie kumulują się w jeden dzień.
- Wpisz datę do `termin`. W kalendarzu jeden wpis na dzień: "Aplikacje (N)" z listą firm, linków i plików; istniejący aktualizuj, nie dodawaj drugiego.
- `zagrozone` (oferta wygaśnie przed swoim dniem): pokaż i zapytaj, czy przesunąć ją do przodu.
- Tuż przed przygotowaniem dokumentów sprawdź, czy oferta nadal jest aktualna.
- Dokumenty przygotuj tylko na najbliższy dzień wysyłki, nie na cały plan.
- Pokaż dzisiejszą porcję i jedno zdanie o reszcie. Użytkownik może zmienić kolejność lub limit.
## Aplikuj teraz
Przycisk w pulpicie otwiera czat z poleceniem dla jednej zaplanowanej oferty. Zajmij się nią od razu, bez czekania na jej `termin`: sprawdź, czy jest aktualna i niewysłana, przygotuj brakujące pliki (skill dokumenty) i przejdź do Wysłania. To przyspiesza kolejność, ale nie jest zgodą na wysłanie: pkt 5 obowiązuje.
## Wysłanie
1. Tylko dla oferty z gotowymi plikami. Sprawdź w arkuszu i poczcie, czy nie była już wysłana.
2. Wypełnij formularz w przeglądarce. Pól opcjonalnych typu "napisz coś o sobie" nie zostawiaj pustych.
3. Sprawdź TRZY razy: (a) każde pole z profilem, (b) limity znaków z licznika pod polem, (c) pola ukryte za przełącznikami i kolejne kroki formularza.
4. Zgody, załączenie pliku (jeśli przeglądarka nie pozwala), hasła i CAPTCHA należą do użytkownika.
5. Pokaż, co i dokąd poleci. Wyślij dopiero po wyraźnej zgodzie na tę aplikację. Ustawienie "tylko przygotowuję" kończy się przed wysłaniem.
6. LinkedIn Easy Apply klika użytkownik.
7. "CV wysłane" i data aplikacji dopiero po potwierdzeniu. Usuń wtedy krok "Aplikuj (plan)" i termin.

Narzędzie do formularzy bierz z `narzedzia.przegladarka` w profil.json; przy "Wypełniam sam" przygotuj tylko materiały i odpowiedzi.
