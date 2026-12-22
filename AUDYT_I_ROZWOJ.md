# Cyklia — audyt i kierunki rozwoju (23.12.2026)

## Wdrożone poprawki

- Dla par: 18 tematów, 85 pytań (12 × 5 istniejących oraz 25 nowych), dowolny wybór tematu w danym dniu, niezależne zapisy i status ukończenia przez każdą osobę. Nowe tematy: libido i potrzeby, wsparcie, zaufanie i granice, randki, rozwój, współpraca. Wstecz, pomijanie, jawne zapisanie, odświeżanie wyniku; brak kar za różnice.
- Pytania o osobę: „Ja” u jednej i „Druga osoba” u drugiej oznaczają zgodność. Odpowiedzi na pozostałe pytania są porównywane bez odwracania. Wynik opisuje podobieństwo, a nie jakość relacji.
- Zachowane klasyczne quizy i odpowiedzi. Nowa tabela powstaje automatycznie przez init_db; nie usuwamy danych po aktualizacji.
- Potrzeby: wspólny posiłek, bliskość, czułość bez seksu, rozmowa o libido, przestrzeń bez dotyku, brak presji, odpoczynek, wysłuchanie. Tylko ręcznie wybrane potrzeby i wiadomość są udostępniane. Libido dziennika pozostaje prywatne. Nie przekazujemy nowych potrzeb modelowi AI; faza cyklu nie jest wskaźnikiem zgody.
- Dziennik: „Obfite” w krwawieniu; pięć opcji libido (w tym brak ochoty i bardzo wysokie). Szybki zapis intymnych obserwacji na Starcie odczytuje i zapisuje wybrany dzień, nie dzisiejszy; błąd zapisu jest widoczny.
- Kalendarz: X ma własną kolumnę, 44 × 44 px i uwzględnia safe area; nie nachodzi na zakładki Miesiąc/Rok.
- Widok partnera: nie pokazuje wprost oznaczeń dni płodnych i owulacji w tygodniu po wyłączeniu udostępniania; ukrywa bezpośrednią informację o przerwie w tabletkach po wyłączeniu tabletek. Pozostałe dane cyklu mogą pośrednio zdradzać jego etap — to nie pełny tryb prywatny.

## Sprawdzenie i ograniczenia

- Lokalnie: produkcyjna kompilacja Vite, testy JS metryk (2), testy Pythona bez zależności webowych (6), kompilacja składni.
- GitHub Actions: instalacja zależności, pełne testy backendu (w tym nowe testy API i izolacji tematów, obu perspektyw, tokenu, prywatności), testy JS, build PWA. Warunkiem scalenia jest powodzenie CI.
- Smoke test API obejmuje zdrowie, konto, kalendarz, cykle, dziennik, statystyki, inspiracje, artykuły, partnera, quizy, katalog antykoncepcji i sesje asystenta. Nie oznacza pełnego testu manualnego wszystkich scenariuszy.
- Do sprawdzenia na prawdziwym telefonie po wdrożeniu: X przy wcięciu ekranu, kalendarz miesiąc/rok, oba widoki quizu oraz przeładownie PWA; nie testowano kont rzeczywistych, konfiguracji PythonAnywhere ani usług zewnętrznych (AI, push). Nie zmieniano harmonogramu antykoncepcji.

## Propozycje kolejnych funkcji (nie wdrożone)

| Priorytet | Funkcja | Korzyść |
|---|---|---|
| P1 | Dwustronny check-in dla par | Partner też może zaznaczyć nastrój i potrzeby, bez automatycznego udostępniania dziennika. |
| P1 | Prywatność granularna i podgląd linku | Użytkowniczka widzi dokładnie, co widzi partner; osobny przełącznik danych cyklu i wygasanie linku. |
| P1 | Użytkowe wyszukiwanie i filtrowanie dziennika | Odnajdywanie dni z objawem, obserwacjami albo własną notatką. |
| P1 | Własne przypomnienia | Indywidualne godziny i przypomnienia o dzienniku lub wizytach, z wyłączaniem. |
| P2 | Historia quizów i rozmowy | Powrót do dawnych tematów, zapis pomysłów na rozmowę; zgoda obu na przechowywanie wyników. |
| P2 | Wspólna lista randek | Pomysły, budżet, czas i głosowanie, bez domysłów na podstawie fazy cyklu. |
| P2 | Ulubione i własne objawy | Szybki dostęp do najczęściej notowanych, własne etykiety, możliwość ukrycia niepotrzebnych. |
| P2 | Trendy i raport dla lekarza | Wykresy krwawienia, snu i stresu z możliwością wyboru zakresu i eksportu. |
| P2 | Kopia danych oraz dostępność | Eksport danych, większy kontrast, obsługa klawiaturą i testy mobilne. |
| P3 | Biblioteka pytań otwartych | Tematy do rozmowy bez procentów i porównywania. |

## Wdrożenie

Na PythonAnywhere: `cd ~/cyklia && git pull --ff-only origin main`, następnie Web → Reload. Skompilowany frontend jest dołączony do repozytorium przez CI. Przed aktualizacją produkcji warto wykonać kopię bazy SQLite.


## Wynik CI i bezpieczeństwo zależności

- GitHub Actions: pełne testy backendu, testy JS, kompilacja PWA i zapis zmian zakończone sukcesem (run 51194365450).
- npm zgłosił 15 podatności w drzewie zależności: 1 niską, 8 umiarkowanych, 4 wysokie i 2 krytyczne. Nie przesądza to o dostępności podatności w produkcyjnym frontendzie. Priorytet P0: przeanalizować `npm audit`, aktualizować zależności etapami i powtórzyć testy; nie uruchamiać automatycznie wymuszonej aktualizacji.
