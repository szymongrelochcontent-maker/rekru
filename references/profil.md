# profil.json (w folderze użytkownika, nie w pluginie)
- imie_nazwisko, email, telefon, miasto, linkedin, jezyki[]
- role[], filtry{tryb, miasto, min_stawka, umowa, wykluczenia[], pomin_pracodawcow[], stretch: true|false}
- sciezki[]: {id, nazwa, dla_jakich_rol, naglowek, podsumowanie, punkty_kluczowe[id], kompetencje[]}. Liczbę i nazwy ścieżek definiuje kandydat.
- fakty[]: {id, firma, stanowisko, okres, punkty[]: {id, etykieta, tekst}}
- zawsze_eksponuj[]: id punktów, które mają być w każdym CV
- atuty_i_ryzyka[]: {cecha, gdzie_eksponowac, gdzie_lagodzic}
- zrodla[] (nadawcy alertów), folder, tracker{typ: sheets|notion, id}
- wyglad{czcionka, akcent, tlo, belka}, zdjecie, klauzula{pl, en}, styl_pisania
- zasady{followup_dni, godzina, aplikowanie, fokusy}
