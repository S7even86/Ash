# ESRPG ablösen, Stufe 1 und 2 – Bauplan (Entwurf 10.10.2026 nachts)

> Grundlage: `docs/archiv/vor-umps/analysis/2026-10-09-esrpg-widgets-abloesen.md` (Stufen 0–5). **Start erst nach S7evens Ja zur Richtung.**
> Ausführung: selbst bauen (executing-plans), ein Bauer; Editor offen, kein Play bei Skripten; vor jedem Skript Play-Prüfung.

**Ziel:** Laden/Speichern (Stufe 1) und die Herstellen-Liste mit Warteschlange (Stufe 2) sind eigene Ash-Widgets auf ESRPG-Daten.
Die ESRPG-Widgets `UI_LoadGameMenu`, `UI_SaveGameMenu`, `UI_CraftingList`, `UI_CraftingQueue` werden nicht mehr angezeigt und
können danach in eine Löschrunde.

**Was bleibt bei ESRPG:** Spielstände (GameInstance), Rezepte und Herstellen (BP_CraftingComponent, BPI-Befehle am Controller),
Netz. Ash liest Daten und löst Befehle aus – keine eigenen RPCs.

**Was schon erledigt ist (10.10.):** Optik der ESRPG-Vorlagen fest auf Ash (`Tools/restyle_esrpg_templates.mjs`); Einstellungen und
Sitzungen sind bereits Ash-Widgets (`WBP_AshSettings`, `WBP_AshSessions`). Stufe 1 schrumpft damit auf die Spielstand-Listen.

## Task 0 – Schnittstellen nachlesen (nur lesen, ~30 min)

- Mit `read_graph_dsl` in `UI_LoadGameMenu`, `UI_SaveGameMenu`, `UI_GameSave`, `UI_CraftingList`, `UI_CraftingQueue`,
  `UI_QueueBlueprint` die tatsächlich benutzten Aufrufe notieren: Spielstände holen (`GetSingleplayer/MultiplayerGameSavesBPI`),
  Laden, Speichern, Löschen (BPI-Namen), Rezepte holen, Warteschlange holen, Starten, Abbrechen, „Alle“/„10“/„Leeren“.
- Ergebnis als Abschnitt in diesem Plan („Befund Task 0“); bei Abweichungen Plan anpassen, bevor gebaut wird.

## Stufe 1 – Spielstand-Listen (~3 h)

**Task 1 – Widgets** (`Tools/add_menus.mjs`, neuer Schritt `saves`):
- `WBP_AshSaveRow`: Name (Oswald), Datum (Source Sans, TextDim), Löschen-Kreuz mit Rückfrage (`UI_MessageBox` ist jetzt Ash-Optik),
  Auswahl-Rahmen Gold. Ereignis `Chosen`.
- `WBP_AshSaveList`: Kopf (LADEN bzw. SPEICHERN), Liste der Zeilen, beim Speichern Namensfeld, Knöpfe LADEN/SPEICHERN · ZURÜCK,
  Fußzeile mit Tasten. Funktionen `Fill(Mode)`, `Refresh`, `Confirm`.
- Platz: im Band des Hauptmenüs bzw. rechts neben dem Pause-Band, gleiche Breite wie heute.

**Task 2 – Anbinden:**
- `WBP_AshMainMenu.MenuChosen(Load)` und `WBP_AshPauseMenu.MenuChosen(Load/Save)` zeigen `WBP_AshSaveList` statt des ESRPG-Unterfensters;
  das ESRPG-Pausemenü wird für Laden/Speichern nicht mehr eingeblendet.
- Nur der Host lädt/speichert (heutige Regel bleibt), Gäste sehen die Knöpfe gedimmt.

**Task 3 – Prüfen:**
- `check_menus.py`: Teile „Laden Hauptmenü“, „Laden Pause“, „Speichern Pause“ auf die Ash-Liste umstellen (Zeilen da, Auswahl,
  Speichern legt einen Stand an, Löschen fragt nach, Laden startet die Welt); `shot_pause.py`/`shot_menus.py` Kontrollbilder.
- Handtest-Punkte für die Abnahme-Seite.

## Stufe 2 – Herstellen-Liste und Warteschlange (~6–8 h)

**Task 4 – Widgets** (`Tools/add_windows.mjs`, neuer Schritt `recipes`):
- `WBP_AshRecipeRow`: Symbol, Name, Statuszeile (grün „Alle Teile da“ / rot „Holz fehlt 2“), Qualität rechts, Bauteil-Tönung,
  Auswahl-Rahmen. Daten: Rezept-Struktur + `RecipeStatus` (heute in `WBP_AshHUD`, wird übernommen).
- `WBP_AshRecipeList`: Gruppen mit `WBP_AshGroupHeader` (zuklappbar, Zustand wie heute `CollapsedGroups`), Filterzeile
  `WBP_AshInvFilter` oben, Suche. Gruppen-Zuordnung = heutige Funktion `GroupOf`.
- `WBP_AshQueueRow` / `WBP_AshQueue`: Aufträge mit Restzeit-Balken, Abbrechen; Knöpfe ALLE · 10 · LEEREN.

**Task 5 – Anbinden:**
- `LayoutCrafting`/`EnsureFrames`: Ash-Liste und Ash-Warteschlange statt der umgehängten ESRPG-Widgets; Auswahl füllt das vorhandene
  `WBP_AshRecipePanel` (bleibt).
- Aktualisierung ereignisgesteuert (Inventar/Fach geändert, Warteschlange geändert) statt 0,25-s-Takt; wo ESRPG kein Ereignis liefert,
  ein Takt von 0,5 s nur bei offenem Herstellen-Fenster.
- Entfallen: `RegroupRecipes`, `StyleRecipe`, die Herstellen-Teile von `SweepWindow`, `SizeRoot` für die ESRPG-Warteschlange.

**Task 6 – Prüfen:**
- `check_windows.py` (Herstellen von Hand, Werkbank, Lagerfeuer), `check_klappen.py`, `check_crafting.py anzeige/mischen/abbrechen`
  auf die Ash-Widgets umstellen, **bevor** das ESRPG-Widget ausgeblendet wird (Regel aus dem Ablöseplan).
- Kontrollbilder `shot_herstellen.py`, Leistungsvergleich mit `probe_perf.py` (Takte vorher/nachher).
- Handtest-Block auf der Abnahme-Seite.

## Danach

- Löschrunde: `Tools/list_esrpg_unused.py` neu; `UI_LoadGameMenu`, `UI_SaveGameMenu`, `UI_CraftingList`, `UI_CraftingQueue` und
  was nur sie brauchen, nach S7evens Ja löschen (Ablauf wie Runde 1).
- `docs/archiv/esrpg/esrpg-changes.md` und Editor-Anleitung §30/§33 ergänzen.

## Risiken

- ESRPG ruft Herstellen-Widgets auch von sich aus auf (`BPI_HUD_Game`): solche Aufrufe gehen weiter an die (unsichtbaren) ESRPG-Widgets –
  harmlos, solange sie existieren. Erst Stufe 5 nimmt sie ganz weg.
- Stationsfächer (Werkbank, Lagerfeuer) bleiben ESRPG-Widgets bis Stufe 3 (eigenes Fach-Widget, zusammen mit den Gegenstands-BPs).
