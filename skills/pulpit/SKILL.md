---
name: pulpit
description: This skill should be used when the user asks for a "pulpit", "pulpit na telefon", "dashboard", "dashbord", "gdzie są moje rekrutacje", "pokaż wszystkie rekrutacje" or wants the recruitment dashboard as a desktop app.
---
# Pulpit rekrutacji
Jeden prywatny artefakt na użytkownika. Czyta arkusz na żywo, więc nie przepisuj do niego danych ani nie publikuj go od nowa po każdej zmianie statusu.
1. Sprawdź, czy użytkownik ma już artefakt "Pulpit rekrutacji". Ma: otwórz go i przejdź do pkt 4.
2. Utwórz z `${CLAUDE_PLUGIN_ROOT}/assets/pulpit.html` prywatny artefakt. Skopiuj plik do folderu roboczego jako `index.html`, utwórz artefakt z samym `db`, potem ustaw pełne uprawnienia i sprawdź, czy się zapisały: `db` (reguła: `trackery`, odczyt i zapis tylko właściciel), `mcp` (Google Sheets: tylko `get_values` i `update_values`) i `desktop`.
3. Brak arkusza: najpierw skill start (pkt 8). Tracker w Notion: powiedz, że pulpit czyta tylko Google Sheets, i zaproponuj arkusz.
4. Zapisz w bazie artefaktu dokument `trackery/<krótkie-id>`: `{"nazwa": "<imię i nazwisko kandydata>", "arkusz": "<id arkusza>"}`. Kilku kandydatów to kilka dokumentów; pulpit pokaże przełącznik.
5. Powiedz użytkownikowi: przy pierwszym otwarciu zezwól na dostęp do Google Sheets. Aplikacja na komputer: przycisk "Zainstaluj na komputerze" w pulpicie, otwartym w aplikacji Claude na komputerze. Instaluje ją użytkownik. Telefon: zakładka Artifacts w aplikacji Claude albo skrót: claude.ai w Safari lub Chrome > pulpit > "Do ekranu początkowego" / "Dodaj do ekranu głównego". To skrót, nie osobna aplikacja: nie obiecuj powiadomień.
Użytkownik zmienia status wprost na liście. Pulpit zapisuje wtedy w arkuszu status i datę zmiany, a przy "CV wysłane" także następny krok, termin i datę aplikacji, jeśli jej brak. Przy zaplanowanych ofertach jest "Aplikuj teraz": otwiera nowy czat z gotowym poleceniem (skill aplikowanie), użytkownik je wysyła. Nic więcej nie zapisuje; ostatnią zmianę cofa "Cofnij".
