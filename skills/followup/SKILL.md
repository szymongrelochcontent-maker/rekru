---
name: followup
description: This skill should be used when the user asks to "przygotuj followupy", "przypomnij rekruterom", or during the daily run.
---
# Followupy (zawsze szkic, nigdy wysyłka)
1. `tracker.py followupy tracker.csv --dzis RRRR-MM-DD --dni <followup_dni>` daje kandydatów.
2. Dla każdego otwórz wątek: piłeczka musi być po stronie firmy. Jeśli użytkownik ma coś dosłać, to jego zadanie, nie followup.
3. Pomiń, gdy jest już szkic albo wysłany followup z ostatnich `followup_dni` dni, albo brak kontaktu z człowiekiem.
4. Krótka, konkretna odpowiedź w istniejącym wątku, w stylu użytkownika. Zapisz jako szkic.
5. Odnotuj w arkuszu (bez zmiany statusu). Stare szkice do zamkniętych procesów wskaż do usunięcia.
