# Card-Maker

## Koncept
Karcianka + Autochess (czas rzeczywisty) + Roguelite (alchemia).

Pętla gry:
1. **Alchemia** – gracz warzy karty z `race` i `trait` w kotle; odkryte receptury trafiają do szybkiej produkcji.
2. **Talia** – na mecz gracz buduje talię dokładnie 30 kart (kopie dozwolone); przeciwnik też ma 30.
3. **Mecz** – zawsze 3 rundy, za wygraną rundę jest punkt. W każdej rundzie:
   - **Dobór** – obie strony dobierają 8 kart (plus premie synergii); karty niezagrane zostają na ręce.
   - **Wystawienie** – w ciemno, do 6 kart bez kosztu, na lewą stronę siatki kwadratowej 6×4.
   - **Walka** – 100% automatyczna: ruch przez `AStarGrid2D`, ataki, synergie. Gracz tylko ogląda.
   - **Rozliczenie** – karty użyte i pokonane idą na stos odrzuconych (wyjątek: Sługusy od progu 4 zostają na planszy).
4. **Wyprawa** (wyjście przez drzwi) gra jeszcze starymi zasadami: jedna walka talią z bazy, pokonane karty są trwale
   niszczone, ocalałe wracają do talii z **pełnym HP**.

## Alchemia
- Do warzenia karty potrzebny jest zawsze **1× Papier** (osobny slot bazowy) oraz **od 2 do 4 składników** (kolejność nie ma znaczenia).
- Każda poprawna kombinacja (Papier + 2–4 składniki) daje kartę: albo konkretnego potwora z receptury, albo kartę zastępczą (Homunkulus, lekko skalowany liczbą użytych składników).
- Odkryte receptury trafiają do zakładki **Szybka produkcja** (warzenie jednym kliknięciem).

## Architektura
- Pełne oddzielenie logiki (symulacja walki, synergie, talia, alchemia) od UI.
- Dane w zasobach `.tres`.
- Nowe mechaniki prototypuj w osobnych scenach testowych.
- Pole cechy nazywa się `trait_id` (samo `trait` jest zastrzeżone w GDScript).
- Klasy karty są w `unit_classes` (kilka naraz); starsze karty mają jedną w `unit_class`. Czytaj przez `get_unit_classes()`.

## Zasady pracy
- Przed większym zadaniem podaj 1–2 zdania planu i dawaj krótkie statusy przy zmianie etapu.
- Rób tylko to, o co prosi użytkownik; ewentualne inne rzeczy do poprawy wypisz na końcu i ich nie ruszaj.
- Uruchamiaj testy GUT tylko dla zmienionych modułów, raz na końcu. Jasno oznaczaj testy, których nie uruchomiłeś.
- Najpierw działający szkielet (placeholdery), wizualia dopiero w kolejnych iteracjach.

<!-- spritekiln:begin (generated from docs/agent by spritekiln; edit the sources, not this block) -->
## SpriteKiln assets
Sprites in this project are made with SpriteKiln: a YAML spec (skeleton, SDF primitives, materials, palette,
animations) is rendered into animated 8-direction pixel art (atlas + JSON + normal/emissive maps).

Read before working on an asset: `.spritekiln/agent/workflow.md` (commands and the working loop), `.spritekiln/agent/style.md` (the
project's art style) and `.spritekiln/agent/spec.md` (the spec format). Then, as needed: `.spritekiln/agent/modeling.md`,
`.spritekiln/agent/splash-to-model.md`, `.spritekiln/agent/animation.md`, `.spritekiln/agent/art-direction.md` and `.spritekiln/agent/recipe.md` (the modeler → art
director → animator recipe).

Rules that matter:
- Art style first: run `spritekiln style` before the first asset of a session. If no style is recorded,
  interview the user with the questions of `.spritekiln/agent/style.md` and record the answers before generating
  anything. Follow the recorded style in every asset; change it only when the user explicitly asks.
- Run `spritekiln validate <spec>` after every edit; problems come with file:line:column.
- Iterate with `spritekiln pose <spec> --dirs all` (about 1 s per direction); `spritekiln render` only at the end.
  After an edit to a model you have already seen whole, `--changes` shows only the directions that changed.
- Tie each `must_keep` trait of the `brief` to its parts in `review.keep`: QA then says where it stops reading.
- Judge a clip's motion on `spritekiln arcs <spec> --anim <clip>` before its contact sheet.
- A character's head and hair are decided in its `brief.head` and judged up close with
  `spritekiln pose <spec> --focus head --dirs all`: on a normal preview a face is a few pixels.
- Never call something visual good without looking at the PNG. If you cannot see images, use the numbers of
  `spritekiln review` (value, contrast, pixels per material, IoU) and `qa.json`.
- Keep the camera pitch, light and `camera.scale` shared by every asset of the game.
- Outputs under `out/` are generated: never edit them.
- `spritekiln export <spec>` hands a render to the engine configured in `spritekiln.toml`.
- With an MCP client, `spritekiln mcp` serves these operations as tools that return images and JSON.

Claude Code: skills `spritekiln`, `spritekiln-splash-to-model`, `spritekiln-animation`; agents `character-modeler`, `animator`, `pixel-art-director` (see `recipe.md` for the order; send an art director's fixes to the agent that made the model or the clips, with SendMessage, instead of starting a new one).
<!-- spritekiln:end -->
