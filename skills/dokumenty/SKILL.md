---
name: dokumenty
description: This skill should be used when the user asks to "przygotuj CV", "napisz list motywacyjny" or "dopasuj CV do oferty".
---
# CV i list
1. Wymagana pełna treść ogłoszenia i wynik skilla ocena.
2. Sprawdź w karcie Dokumenty, czy jest aktualne CV dla tej ścieżki; wtedy zmieniaj tylko to, czego wymaga oferta.
3. Research firmy (strona, kariera, ogłoszenie) przed listem. Fakty o firmie podawaj tylko sprawdzone.
4. Napisz `zlecenie.json`: {"firma","stanowisko","data","jezyk":"pl|en","sciezka","punkty":[id w kolejności ważności],"podsumowanie"?, "punkty_en"?: {id: {etykieta, tekst}},"list":[akapity],"liczby_z_ogloszenia"?: []}. Punkty CV to id z profilu, więc nie da się dopisać nowych. Po angielsku dodaj `punkty_en`, `stanowiska_en` {id faktu: nazwa}, `kompetencje_en`, `jezyki_en` i `podsumowanie` - wierne tłumaczenia.
5. `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/cv.py profil.json zlecenie.json <folder>`. Skrypt odrzuca nieznane id i liczby spoza profilu, pilnuje nazw plików i długości (CV do 2 stron, list 1).
6. Obejrzyj PDF (`pdftoppm`) przed oddaniem: polskie znaki, łamanie, zdjęcie, klauzula. Porównaj list zdanie po zdaniu z profilem.
7. List w języku ogłoszenia i stylem użytkownika (`styl_pisania`, skill my-writing-style jeśli jest). Przy roli stretch powiedz szczerze, czego brakuje i co się przenosi.
8. Dopisz ścieżki plików do karty Dokumenty i ustaw status "CV przygotowane". Dodaj w kalendarzu "Aplikuj: [Firma] – [Stanowisko]" z linkiem i ścieżką, jeśli takiego wpisu nie ma.
