---
name: dokumenty
description: This skill should be used when the user asks to "przygotuj CV", "napisz list motywacyjny" or "dopasuj CV do oferty".
---
# CV i list
Akcenty w CV dobierz do `cel` z profilu (`references/cele.md`).
1. Wymagana pełna treść ogłoszenia i wynik skilla ocena.
2. **Szablon.** Dla każdej oferty z najbliższego dnia wysyłki rozpisz, co ma być w idealnym CV, zanim zajrzysz do gotowych: {firma, stanowisko, sciezka, jezyk, naglowek, podsumowanie, punkty: [id od najważniejszego], konieczne: [id], kompetencje}. Punkty i kompetencje tylko z profilu, nagłówek i podsumowanie bez nazwy firmy. To sam plan treści: bez DOCX i PDF. Nie dopasowuj szablonu do tego, co już jest w bibliotece. Zapisz wszystkie w `szablony.json`.
3. **Porównanie.** `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/biblioteka.py porownaj profil.json <folder>/CV szablony.json`. Podsumowania skrypt nie ocenia: przeczytaj `podsumowanie_cv` i sprawdź, czy mówi to samo co szablon.
4. **Decyzja** dla każdej oferty:
   - `gotowe`: użyj wskazanego pliku bez zmian. Jeśli podsumowanie mówi o czym innym, potraktuj jak `blisko`.
   - `blisko`: są wszystkie wymagania konieczne, ale różni się nagłówek albo reszta. Pokaż jednym zdaniem różnice i zapytaj: gotowe czy nowe. Wybrane nowe: zleceniem jest szablon tej oferty z `"zakres": "cv"`. Bez odpowiedzi (przebieg automatyczny) zostaw do decyzji, nic nie generuj.
   - `nowe`: utwórz CV ze zlecenia z `nowe_cv` (połączone zbliżone szablony, jedno CV na grupę), folder docelowy `<folder>/CV`. Limit `limit_nowych_cv` jest dzienny; grupy z `nowe_cv_na_jutro` zostają na następny dzień.
   - Pokaż użytkownikowi krótko: oferta, decyzja, zgodność w procentach, czego brakuje.
   - Po zmianie profilu stare CV same przestają pasować. Kandydat ma już dobre CV sprzed pluginu: zaproponuj wzorowanie pierwszego CV ścieżki na nim.
   - CV pod jedną konkretną firmę (bez pola `zakres`) tylko na prośbę użytkownika.
   - **Wybór układu**, raz na kandydata, przed pierwszym CV: `cv.py profil.json zlecenie.json <folder> --propozycje` tworzy to samo CV w układach klasyczny, nowoczesny i redakcyjny (`<folder>/propozycje-cv`). Pokaż PDF-y i doradź: klasyczny do urzędów, finansów i dużych firm; nowoczesny, gdy są osiągnięcia z krótkimi etykietami; redakcyjny do marketingu i mediów. Wybrany wpisz do `wyglad.uklad`. Zmiana układu unieważnia gotowe CV w bibliotece.
5. List jest osobno dla każdej oferty (`"zakres": "list"`) i powstaje dopiero na dzień jej wysyłki. Research firmy (strona, kariera, ogłoszenie) przed listem. Fakty o firmie podawaj tylko sprawdzone.
6. Napisz `zlecenie.json`: {"firma","stanowisko","data","jezyk":"pl|en","sciezka","punkty":[id w kolejności ważności],"podsumowanie"?, "punkty_en"?: {id: {etykieta, tekst}},"list":[akapity],"liczby_z_ogloszenia"?: []}. Punkty CV to id z profilu, więc nie da się dopisać nowych. Po angielsku dodaj `punkty_en`, `stanowiska_en` {id faktu: nazwa}, `kompetencje_en`, `jezyki_en`, `wyksztalcenie_en`, `kursy_en` (jeśli są w profilu) i `podsumowanie` - wierne tłumaczenia.
7. `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cv.py profil.json zlecenie.json <folder>`. Skrypt odrzuca nieznane id i liczby spoza profilu, pilnuje nazw plików i długości (CV do 2 stron, list 1). Udane CV z `"zakres": "cv"` samo dopisuje do `biblioteka.json`.
8. Obejrzyj każdy nowy PDF (`pdftoppm`) przed oddaniem, gotowego CV nie sprawdzaj drugi raz: polskie znaki, łamanie, zdjęcie, klauzula. Porównaj list zdanie po zdaniu z profilem.
9. List w języku ogłoszenia i stylem użytkownika (`styl_pisania`, skill my-writing-style jeśli jest). Przy roli stretch powiedz szczerze, czego brakuje i co się przenosi.
10. Dopisz ścieżki plików do karty Dokumenty, id CV do kolumny `cv` i ustaw status "CV przygotowane". Kalendarz: patrz plan wysyłki w skillu aplikowanie.
