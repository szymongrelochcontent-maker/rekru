---
name: dokumenty
description: This skill should be used when the user asks to "przygotuj CV", "napisz list motywacyjny" or "dopasuj CV do oferty".
---
# CV i list
1. Wymagana pełna treść ogłoszenia i wynik skilla ocena.
2. Najpierw gotowe CV. Dla wszystkich ofert z najbliższego dnia wysyłki naraz: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/biblioteka.py dobierz profil.json <folder>/CV oferty.json`, gdzie oferta to {firma, stanowisko, sciezka, jezyk, konieczne}.
   - `gotowe`: użyj wskazanego pliku bez zmian. Nie twórz kopii ani wersji z nazwą firmy.
   - `nowe_cv`: jedno CV na grupę, nie na ofertę. Najwyżej `limit_nowych_cv` na przebieg, od największej grupy; reszta czeka na następny. Zlecenie z `"zakres": "cv"`, `punkty` z wyniku, bez nazwy firmy w nagłówku i podsumowaniu; folder docelowy `<folder>/CV`.
   - Po zmianie profilu stare CV same przestają pasować. Kandydat ma już dobre CV sprzed pluginu: zaproponuj wzorowanie pierwszego CV ścieżki na nim.
   - CV pod jedną konkretną firmę (bez pola `zakres`) tylko na prośbę użytkownika.
3. List jest osobno dla każdej oferty (`"zakres": "list"`) i powstaje dopiero na dzień jej wysyłki. Research firmy (strona, kariera, ogłoszenie) przed listem. Fakty o firmie podawaj tylko sprawdzone.
4. Napisz `zlecenie.json`: {"firma","stanowisko","data","jezyk":"pl|en","sciezka","punkty":[id w kolejności ważności],"podsumowanie"?, "punkty_en"?: {id: {etykieta, tekst}},"list":[akapity],"liczby_z_ogloszenia"?: []}. Punkty CV to id z profilu, więc nie da się dopisać nowych. Po angielsku dodaj `punkty_en`, `stanowiska_en` {id faktu: nazwa}, `kompetencje_en`, `jezyki_en` i `podsumowanie` - wierne tłumaczenia.
5. `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cv.py profil.json zlecenie.json <folder>`. Skrypt odrzuca nieznane id i liczby spoza profilu, pilnuje nazw plików i długości (CV do 2 stron, list 1). Udane CV z `"zakres": "cv"` samo dopisuje do `biblioteka.json`.
6. Obejrzyj każdy nowy PDF (gotowego CV nie sprawdzaj drugi raz) (`pdftoppm`) przed oddaniem: polskie znaki, łamanie, zdjęcie, klauzula. Porównaj list zdanie po zdaniu z profilem.
7. List w języku ogłoszenia i stylem użytkownika (`styl_pisania`, skill my-writing-style jeśli jest). Przy roli stretch powiedz szczerze, czego brakuje i co się przenosi.
8. Dopisz ścieżki plików do karty Dokumenty, id CV do kolumny `cv` i ustaw status "CV przygotowane". Kalendarz: patrz plan wysyłki w skillu aplikowanie.
