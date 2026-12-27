# Instalacja i aktualizacje
Źródło: publiczne repo `szymongrelochcontent-maker/rekru`, gałąź `main`. Instaluj i aktualizuj zawsze z repo, nie z pliku .zip: wersja z pliku nie dostaje aktualizacji. Konto GitHub nie jest potrzebne.

## Aplikacja Claude (web i komputer)
Dodanie pluginu należy do użytkownika. Nie twierdź, że zrobiłeś to za niego; poprowadź go krok po kroku:
1. Plugins (claude.ai/plugins) > Add > Add marketplace.
2. Wpisz `szymongrelochcontent-maker/rekru`.
3. Przy "asystent-rekrutacji" kliknij Add.
4. Przy tym repo włącz "Sync automatically". Bez tego aktualizację pobiera "Check for updates".
5. W nowym czacie napisz: "Skonfiguruj asystenta rekrutacji".

## Claude Code
Na prośbę użytkownika o instalację uruchom:
`claude plugin marketplace add szymongrelochcontent-maker/rekru`
`claude plugin install asystent-rekrutacji@rekru`
Aktualizacja: `claude plugin marketplace update rekru`, potem `claude plugin update asystent-rekrutacji@rekru`.

## Plugin wgrany wcześniej z pliku
Najpierw dodaj wersję z repo, potem użytkownik usuwa starą (menu pluginu > Remove), żeby nie działały dwie naraz. Profil, CV i tracker zostają: są w folderze i na kontach użytkownika.

## Gdy instalacja się nie uda
Podaj treść błędu. Nie kopiuj plików pluginu ręcznie i nie proponuj .zip bez zgody użytkownika.
