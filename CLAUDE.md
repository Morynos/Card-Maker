# Card-Maker

Karcianka 2D w Godot 4.5.

Przy zadaniach związanych z grą załaduj najpierw skill `router` i idź za skillem, który wskaże.

## Reguły ważniejsze niż skille w .claude/skills

- **Godot 4.5.** Skille są pisane pod 4.8. Nie używaj API z 4.6+, np. `Control.offset_transform_*`,
  `Control.pivot_offset_ratio` (ustaw `pivot_offset = size / 2`), `Tween.tween_await()`,
  `change_scene_to_node()`. Nie migruj projektu bez prośby.
- **Grafika sprite'ów powstaje w SpriteKiln**, nie w `create-game-assets` ani `game-visuals`
  (nie są zainstalowane). Jeśli w repo jest `spritekiln.toml`, trzymaj się `AGENTS.md`
  i `.spritekiln/agent/` (najpierw styl, potem assety).
- **Plików wygenerowanych przez SpriteKiln nie edytuj ręcznie** (`out/` oraz wyeksportowane
  atlasy, JSON, SpriteFrames, CanvasTexture i sceny). Zmieniaj spec YAML i eksportuj ponownie.
  Animacje sprite'ów definiuje spec; `AnimationPlayer` i `Tween` są do ruchu kart i UI.
- **Testy tylko w GUT** (`addons/gut`, testy `extends GutTest`). Przykłady z `extends SceneTree`
  w skillach pokazują, co sprawdzić; napisz to jako test GUT.
- **Karty, strefy i przeciąganie:** użyj Card Framework 1.3.1 (`addons/card-framework`) zamiast
  pisać to od zera. Nie aktualizuj go bez zmiany Godota (1.3.2+ wymaga 4.6).
- Nie edytuj kodu w `addons/`.
