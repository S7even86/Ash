# ESRPG-Schrift und -Design: wo es in Ash noch hängt (14.10.2026)

Auftrag S7even (13./14.10. nachts): „Schrift prüfen. Wo hängen noch alte ESRPG-Schriften und Designs.“
Gemessen per Asset-Registry (Abhängigkeiten aller Ash-Widgets/-Blueprints/-Materialien auf `/Game/EasySurvivalRPG/…` UI/Schrift/Textur),
Werkzeug: Skript-Muster in `Ash/Saved/esrpg_ui_reste.txt` (volle Liste). Nichts geändert – erst ansehen, dann tauschen.

## 1. ESRPG-Schrift direkt in Ash-Fenstern (`F_ESRPG__RU_EN__Font`)

| Ash-Widget | Was |
|---|---|
| `UI/WBP_AshLumenOption` | Einstellung Lumen |
| `UI/WBP_AshProfessions` | Berufe |
| `UI/WBP_AshWaterStorageContainer` | Wasser-Behälter (+ ESRPG-Symbol `T_Icon_Jar`) |
| `UI/WBP_AshWellContainer` | Brunnen |
| `UI/WBP_AshWorkbenchContainer` | Werkbank-Fach |
| `UI/Windows/WBP_AshStyleProbe` | Stil-Probe (+ ESRPG-Rahmen `T_UI_Button_LongFrame_001`) – vermutlich nur Testfenster |

**ERLEDIGT 14.10.:** 12 Textstellen in den ersten 5 Fenstern auf `F_AshSourceSans` „Regular“ (Größe unverändert), Werkzeug `Tools/archiv-altes-ash/ui_schrift_tausch.mjs` (`pruefen` = nur zählen); Abhängigkeit auf `F_ESRPG` ist weg. Stil-Probe bewusst nicht angefasst. **Noch ansehen:** passt Regular überall (Überschriften evtl. `F_AshOswald`)?

## 2. ESRPG-Bausteine, die in Ash-Fenstern noch eingebettet sind (Design)

- **`WBP_AshHUD`**: 27 ESRPG-Elemente (u. a. `UI_ActiveQuest`, `UI_Blueprint`, `UI_Button`, `UI_CategorySelector`, `UI_EventMessage`, `UI_ItemSlot` …).
- **Menüs**: `WBP_AshMainMenu`, `WBP_AshPauseMenu`, `WBP_AshSessions`, `WBP_AshDeathMenu` nutzen `UI_Button`, `UI_MessageBox`,
  `UI_LoadGameMenu`/`UI_SaveGameMenu`, `UI_SessionsMenu`, `UI_DeathMenu`.
- **Schnellleiste**: `WBP_AshHotbarLabels` → `UI_Hotbar`, `UI_ItemSlot`, `UI_ItemSlotsBox`.
- **Ladebild**: `WBP_AshLoadingScreen` und `BP_AshGameInstance` → `UI_LoadingScreen`.
- **Welt-Anzeige**: `WBP_AshWorldCharacterState` → `UI_WorldCharacterState`.
- **`Core/BFL_AshUI`** verweist auf ~80 ESRPG-UI-Elemente (Bibliothek – meist Klassen-Verweise, nicht sichtbar).

Diese ESRPG-Elemente bringen ihre eigene Schrift (`F_ESRPG__RU_EN__Font`) und Rahmen mit. Wo sie sichtbar sind (Knöpfe, Fächer,
Meldungen, Schnellleiste), sieht man also weiter ESRPG-Design, auch wenn das Ash-Fenster drumherum neu ist.

## Vorschlag (Reihenfolge)

1. Die 6 Fenster aus Abschnitt 1 auf Ash-Schrift umstellen (schnell, sichtbar).
2. `UI_Button` durch einen Ash-Knopf ersetzen (steckt in fast allen Menüs) – größter Effekt.
3. `UI_ItemSlot`/`UI_ItemSlotsBox`/`UI_Hotbar` (Inventar, Schnellleiste, Fächer) – größter Brocken, eigener Plan.
4. Meldungen (`UI_EventMessage`, `UI_MessageBox`), Ladebild, Welt-Anzeige.
