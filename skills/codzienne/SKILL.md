---
name: codzienne
description: This skill should be used for the scheduled daily recruitment run, or when the user asks for "codzienny przebieg", "fokusy", "co mam dziś zrobić" or "plan na tydzień".
---
# Codzienny przebieg
1. tracker (aktualizacja) 2. followup 3. oferty (stan zapisanych, zapis wszystkich nowych, czytanie w limicie `limit_ofert`) i plan wysyłki, dokumenty tylko na najbliższy dzień wysyłki 4. raz w tygodniu skill obserwowane (nowe firmy, agencje, sygnały) 5. `tracker.py fokusy tracker.csv --dzis RRRR-MM-DD` 6. kalendarz: terminy z pkt 5, bez duplikatów (przy `narzedzia.kalendarz` = "Bez kalendarza" pomiń i wypisz terminy w raporcie).
Ostrzeżenia o nieczytelnych datach z `tracker.py` pokaż w raporcie i zaproponuj poprawki.
Raport krótki: najpierw to, co ma termin, potem dzisiejsza porcja wysyłki, potem nowe oferty (do `limit_ofert`), na końcu jedno zdanie o kolejce i zaległościach.
Pierwsze uruchomienie albo przerwa ponad 7 dni: zacznij od statusów i terminów. Limity zostają te same; kolejka rozejdzie się w następnych dniach.
Zaległe "Do zastanowienia" i "CV przygotowane" starsze niż 30 dni zaproponuj do zamknięcia jedną listą; zamyka użytkownik.
Harmonogram: utwórz zadanie z godziną z `zasady.godzina` tylko po zgodzie. Zadanie nie wysyła niczego na zewnątrz.
"Fokusy" to tutaj do 5 najpilniejszych działań na tydzień; jeśli użytkownik rozumie je inaczej, zapisz jego definicję w profilu.
