# Asystent rekrutacji (1.2.0)
Wtyczka do Claude, która prowadzi szukanie pracy: znajduje oferty, ocenia dopasowanie, przygotowuje CV i listy, pomaga aplikować, pilnuje statusów i followupów. Do tego pulpit z wszystkimi rekrutacjami na komputer i telefon.

Nic nie wychodzi bez Twojej zgody. Twoje dane zostają w Twoim folderze i na Twoich kontach; w tym repozytorium nie ma niczyich danych.

## Instalacja
Potrzebujesz konta Claude, aplikacji Claude na komputerze i konta Google. Konto GitHub nie jest potrzebne.
1. Wejdź na [claude.ai/plugins](https://claude.ai/plugins) i kliknij **Add**, potem **Add marketplace**.
2. Wpisz `szymongrelochcontent-maker/rekru`.
3. Przy „asystent-rekrutacji” kliknij **Add**.
4. Przy tym źródle włącz **Sync automatically**, żeby dostawać aktualizacje.
5. Otwórz nowy czat w aplikacji Claude na komputerze i napisz: **Skonfiguruj asystenta rekrutacji**.

Dalej prowadzi Cię kreator: dane, CV, podłączenie Google i folder na pliki. Na końcu asystent tworzy Twój arkusz i pulpit.

Claude Code: `/plugin install asystent-rekrutacji --marketplace szymongrelochcontent-maker/rekru`

## Pulpit na komputerze i telefonie
- **Komputer:** otwórz pulpit w aplikacji Claude i kliknij „Zainstaluj na komputerze”.
- **Telefon:** pulpit jest w aplikacji Claude, w zakładce Artifacts. Ikona na ekranie: otwórz go przez claude.ai w Safari lub Chrome i wybierz „Do ekranu początkowego” (iPhone) albo „Dodaj do ekranu głównego” (Android).

Pokazuje etapy, terminy, zapisane oferty i linki do rozmów mailowych. Status zmienisz na liście, a zapis trafi do arkusza. Wpisy bez zmian od ponad 45 dni trafiają do Archiwum.

## Co napisać w czacie
| Chcę | Napisz |
|---|---|
| znaleźć oferty | „znajdź oferty” |
| ocenić ogłoszenie | „oceń ofertę” i link |
| przygotować dokumenty | „dopasuj CV do oferty” |
| aplikować | „aplikuj” albo przycisk „Aplikuj teraz” w pulpicie |
| zobaczyć, co z aplikacjami | „zaktualizuj tracker” |
| przypomnieć się rekruterom | „przygotuj followupy” (powstają tylko szkice) |
| zaplanować tydzień | „fokusy” |

## Klient bez Claude
Możesz prowadzić kogoś, kto nie ma konta Claude. Wypełnia formularz Google, a w panelu na telefonie wybiera oferty, sprawdza CV i zatwierdza każdą aplikację. Napisz: „uruchom panel dla klienta bez Claude”. Panel działa na Twoim koncie Google.

## Ograniczenia
- Poczta: tylko Gmail.
- LinkedIn nie jest przeszukiwany, a Easy Apply klikasz samodzielnie.
- Hasła, CAPTCHA i zgody (RODO) zawsze należą do Ciebie.
- CV ma cztery układy (podstawowy, klasyczny, nowoczesny, redakcyjny) z ustawianą czcionką i kolorem; dowolnego szablonu nie odwzoruje 1:1.
- Układy klasyczny, nowoczesny i redakcyjny używają czcionek z `assets/czcionki` (licencja OFL). PDF ma je w środku, DOCX na komputerze bez tych czcionek pokaże zastępcze.
- List i CV przeczytaj przed wysłaniem: automatyczna kontrola obejmuje liczby, nie opisy.

Szczegóły techniczne: [docs/technicznie.md](docs/technicznie.md).
