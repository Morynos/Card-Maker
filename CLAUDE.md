# Card-Maker

## Koncept
Karcianka + Autochess (czas rzeczywisty) + Roguelite (alchemia).

Pętla gry:
1. **Alchemia** – gracz warzy karty z `race` i `trait` w kotle; odkryte receptury trafiają do szybkiej produkcji.
2. **Dobór** – gracz dobiera 8 kart z talii (12–15 kart).
3. **Wystawienie** – w ciemno, do 6 kart bez kosztu, na lewą stronę siatki kwadratowej 6×4.
4. **Walka** – 100% automatyczna: ruch przez `AStarGrid2D`, ataki, synergie. Gracz tylko ogląda.
5. **Rozliczenie** – pokonane karty są trwale niszczone, ocalałe wracają do talii z **pełnym HP**.

## Alchemia
- Do warzenia karty potrzebny jest zawsze **1× Papier** (osobny slot bazowy) oraz **od 2 do 4 składników** (kolejność nie ma znaczenia).
- Każda poprawna kombinacja (Papier + 2–4 składniki) daje kartę: albo konkretnego potwora z receptury, albo kartę zastępczą (Homunkulus, lekko skalowany liczbą użytych składników).
- Odkryte receptury trafiają do zakładki **Szybka produkcja** (warzenie jednym kliknięciem).

## Architektura
- Pełne oddzielenie logiki (symulacja walki, synergie, talia, alchemia) od UI.
- Dane w zasobach `.tres`.
- Nowe mechaniki prototypuj w osobnych scenach testowych.
- Pole cechy nazywa się `trait_id` (samo `trait` jest zastrzeżone w GDScript).

## Zasady pracy
- Przed większym zadaniem podaj 1–2 zdania planu i dawaj krótkie statusy przy zmianie etapu.
- Rób tylko to, o co prosi użytkownik; ewentualne inne rzeczy do poprawy wypisz na końcu i ich nie ruszaj.
- Uruchamiaj testy GUT tylko dla zmienionych modułów, raz na końcu. Jasno oznaczaj testy, których nie uruchomiłeś.
- Najpierw działający szkielet (placeholdery), wizualia dopiero w kolejnych iteracjach.
