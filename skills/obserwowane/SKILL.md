---
name: obserwowane
description: This skill should be used when the user asks to "rozszerz źródła ofert", "znajdź startupy", "obserwuj firmę", "agencje rekrutacyjne", "firmy bez ogłoszeń" or during the weekly part of the recruitment run.
---
# Baza firm i firmy bez ogłoszeń
Karta `Obserwowane` w arkuszu (nagłówki: `firmy.py naglowki`). Jedna firma = jeden wiersz. `typ`: pracodawca, startup, agencja rekrutacyjna, agencja marketingowa, fundusz. `stan`: aktywna, pominięta, zły adres. Firm z `pomin_pracodawcow` nie dodawaj.
## Jak baza rośnie
1. Sama: po każdym szukaniu `firmy.py ucz firmy.csv oferty.json` dopisuje firmy rozpoznane po linkach. Tego nie trzeba zatwierdzać.
2. Raz w tygodniu do 5 wyszukiwań: portfele i tablice funduszy VC, zestawienia startupów, wiadomości o rundach i nowych biurach, agencje z branży użytkownika. Dla firmy pasującej do profilu znajdź stronę kariery i adres listy ofert. Nie zgaduj adresu: wpisz go dopiero, gdy go widzisz.
3. Firma wskazana przez użytkownika: od razu.
## Agencje rekrutacyjne
- Oferty agencji zapisuj jak inne, z uwagą "agencja: nazwa". Klient ukryty: werdykt najwyżej Do decyzji i pytanie do użytkownika, czy nie aplikował już do tej firmy. Podobny opis w ogłoszeniu pracodawcy zaznacz jako możliwą powtórkę.
- Mniej znaną agencję sprawdź w rejestrze KRAZ (stor.praca.gov.pl), zanim użytkownik wyśle jej dane.
- Zaproponuj 3-5 agencji i po jednym konkretnym rekruterze z oficjalnej strony. Wiadomość tylko jako szkic.
## Firmy bez ogłoszeń
1. Raz w tygodniu sprawdź sygnały dla najwyżej 5 firm bez pasującej oferty: runda finansowania, nowy rynek, nowe biuro, pierwsze osoby w dziale użytkownika. Zapisz `sygnal` z datą i linkiem.
2. Przy świeżym sygnale (do 90 dni) zaproponuj kontakt. Szkic do jednej osoby: co widać w firmie, co z `fakty` jej pomoże, jedno pytanie. Bez udawania, że trwa rekrutacja.
3. Kontakt tylko publiczny i służbowy, ze strony firmy. Nie zgaduj adresów e-mail i nie zbieraj ich hurtem.
4. Zawsze szkic, wysyła użytkownik. Jedna wiadomość na firmę, najwyżej jedno przypomnienie. Liczy się do `wysylka_dziennie`.
5. Po zgodzie na kontakt dodaj wiersz w Aplikacjach: stanowisko "Kontakt bezpośredni", krok "JA: wysłać wiadomość".
