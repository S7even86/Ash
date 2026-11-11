# Entscheidung 0008: Umbauweg der ESRPG-Fenster (Interface Paket 13)

Datum: 2026-10-07 · Status: **entschieden: Weg A (Kind-Klasse + Umbau zur Laufzeit) für alle 20 ESRPG-Widgets der Vorgaben, B nirgends** · Bezug: Plan Paket 13 „Grundsatz: Wie ESRPG-Fenster die Ash-Anordnung bekommen“, Task 2 (Spike), Vorgaben HUD/Fenster/Menüs, `docs/archiv/esrpg/esrpg-intern.md` §6

## Frage
Bekommen die ESRPG-Fenster ihre Ash-Anordnung und -Optik über eine Kind-Klasse von `UI_HUD`, die die geerbten Bauteile zur Laufzeit verschiebt, umfärbt und in Ash-Rahmen hängt (A) – oder müssen einzelne Widgets als Ash-Kopie umgebaut werden (B, Abgleich bei jedem ESRPG-Update)? Prüfstein: die Probe am Inventar, die Tasten bei offenem Fenster, der Mitspieler, und zwei Fälle, die A sprengen könnten (Rasterspalten, Umhängen in einen Rahmen).

## Vorgehen und Messung
Gebaut (Task 2): `BP_AshHUD` (Kind von `BP_HUD_Game`, `HUDWidgetClass = WBP_AshHUD`, Overrides `CreateHUD`/`InitPlayerContainers` mit Eltern-Aufruf), `WBP_AshHUD` (Kind von `UI_HUD`), `BP_AshGameMode.HUDClass = BP_AshHUD`. Probe in `AshBuild`: Inventar links oben (58, 128) 576 × 820, Figur am Mittelanker (768, 128 bei 1920) 690 × 820, Minikarte aus, `Restyle` für Inventar, Figur, Schnellleiste. Prüfung `Tools/check_hud_shell.py` in Play mit 2 Spielern (Listen Server), echte Tasten und echtes Ziehen über den SlateInspector des Unreal MCP; die Zahlen unten stammen aus Lauf C (07.10., letzter 2-Spieler-Lauf; Funktionsprüfungen alle bestanden, Urteil FAILED nur wegen Python-Fehlern einer fremden Sitzung im Log, siehe Task-2-Bericht); Bilder `docs/tests/bilder/interface/hud-leer.png`, `inventar-probe.png`.

| Messung | Ergebnis |
|---|---|
| HUD-Klassen | beide Spieler `BP_AshHUD` mit `WBP_AshHUD`, `AshBuild` 2× im Log |
| Anordnung | Inventar (58, 128, 576 × 820), Figur (−192 am Mittelanker = 768, 128, 690 × 820), Minikarte Collapsed – bei Host und Mitspieler |
| Schrift/Optik | 0 von 21 Textblöcken unter dem Inventar und 0 von 84 unter der Figur in ESRPG-Schrift (inkl. der 18 ESRPG-Fächer darin), keine Magenta-Texte; Schnellleiste: 0 ESRPG-Rahmen, 6 Ash-Kästen |
| Sweep | neu erzeugter `UI_ItemToolTip` nach 0,21 s in Ash-Schrift (Takt 0,25 s); Zeitgeber steht nach dem Schließen (25 → 25 Läufe) |
| ESRPG-Logik | Stapel per ESRPG `SetItem` verschoben → Fach-Anzeige folgt; echtes Ziehen Fach 7 → 8 verschiebt (ESRPG Drag & Drop); Behälter-Fenster öffnet/schließt; Enter öffnet den Chat; Pos1 das Pausenmenü; Todesmenü entsteht |
| Tasten bei offenem Inventar | Fokus auf `WBP_AshHUD`; Q: Fenster bleibt, kein Emote-Menü; J → Tagebuch, I → zurück, I → zu; Tab → zu; Esc → zu; ohne Fenster behandelt das HUD keine Taste |
| Mitspieler | Client öffnet sein Inventar (Fokus, Umbau wirkt), sieht nur sein Test-Item (`Weapon_Club_001`), Host bleibt zu und sieht nur sein Holz |
| **6a Rasterspalten** | `UI_ItemSlotsBox.SlotsPerRow` ist öffentlich: `WBP_AshHUD.SetSlotColumns(Box, 4)` reiht die 18 Fächer sofort auf 4 Spalten um (0,0 · 0,1 · 0,2 · 0,3 · 1,0 …), ein danach folgendes ESRPG `ResizeSlots` legt neue Fächer ebenfalls nach 4 Spalten an (3,2 · 3,3 · 4,0 · 4,1); zurück auf 6 ohne Rest |
| **6b Umhängen** | Inventar per `RemoveFromParent` + `AddChild` in einen `NamedSlot` (eigener Canvas-Slot, gleicher ZOrder) gehängt: die `UI_HUD`-Variable zeigt weiter darauf, die Sichtbarkeits-Bindung wirkt (offen sichtbar, zu Hidden), ESRPG `SetItem` aktualisiert die Fächer, echtes Ziehen Fach 11 → 12 klappt |

Befunde, die den Weg prägen (Details in `esrpg-intern.md` §6):
1. **`GetRootWidget`/`GetWidgetFromName` sind nicht Blueprint-aufrufbar.** Einstieg in ESRPG-UserWidgets über eine bekannte Widget-Variable je Klasse (`BFL_AshUI.EntryOf`, 80 Klassen) und `FindRoot` (GetParent bis zur Wurzel); `Restyle` steigt damit auch in verschachtelte ESRPG-Elemente (Fächer, Knöpfe). Für Klassen ohne Eintrag (Ash-Kopien) gibt es `RestyleUserWidget(Widget, bekanntes Kind)`. Nicht umfärbbar: `UI_DraggedItem` (keine Widget-Variable) – das gezogene Fach-Bild bleibt ESRPG, bis Task 4 es ersetzt oder die Optik dort passt.
2. **Fensterzustand per Wächter statt `OnVisibilityChanged`.** ESRPG zeigt seine Fenster über Property-Bindungen an Zustands-Bools; `OnVisibilityChanged` feuert dabei nie (gemessen: 0 Ereignisse). `WBP_AshHUD.WatchWindows` liest alle 0,1 s die Bools (Vorrang Gespräch, Handel, Behälter, Inventar, Tagebuch, Karte) und ruft bei Wechsel `SetWindow`. Herstellen an Stationen und Bauen (Hammer-Menü) bekommen ihren Zustand mit Task 4/5.
3. **Fokus und Tasten.** `UI_HUD` ist nicht fokussierbar (ESRPG: Tasten gingen am HUD vorbei). `WBP_AshHUD` schaltet `IsFocusable` zur Laufzeit ein (der Klassen-Standardwert kommt bei der Instanz nicht an) und fängt in `OnPreviewKeyDown` die Fenstertasten ab (`HandleKey`, Tabelle `KeyActions`). Nicht behandelte Tasten laufen weiter an ESRPG (gemessen mit Pos1 bei offenem Inventar → Pausenmenü; die Zahlen für Dialog-Antworten sind ebenfalls keine Navigationstasten, nicht eigens gemessen) – **außer Tab und Pfeiltasten**: ein fokussierbares Widget macht daraus Slate-Navigation (Fokus springt weg, ESRPG bekommt nichts). Darum schließt Tab das Fenster selbst (wie ESRPG `ToggleHUD` bei offenem HUD), Pfeiltasten werden bei offenem Fenster geschluckt. Ohne offenes Fenster behandelt das HUD keine Taste (Q/E bleiben Spielmechaniken).
4. **`SetVisibility` ersetzt eine Bindung dauerhaft** (Minikarte): für Teile, die Ash ganz ersetzt, gewollt; für ESRPG-Fenster nie `SetVisibility` setzen, sondern Deckkraft/Canvas-Slot (so `SetCinematic`).
5. **ESRPG setzt Canvas-Größen selbst** (`CraftingList` in `OpenCrafting`/`OpenContainer`) – die Ash-Anordnung wird in `SetWindow` nach jedem Öffnen neu gesetzt (Task 4).
6. **Probe-Rahmen 576 px ist für 6 ESRPG-Fächer à 96 px zu schmal** (die 6. Spalte wird abgeschnitten, Bild `inventar-probe.png`) – Task 4 stellt über `SetSlotColumns` auf 5 Spalten oder setzt die Fachgröße.

## Ergebnis
Kein Fall verlangt eine Kopie: Anordnung, Ausblenden, Umfärben, Umhängen in Rahmen, Rasterspalten und Tasten gehen alle am Original, ESRPG-Logik (Fächer, Ziehen, Behälter, Chat, Pause, Tod, Mitspieler) läuft unverändert.

| # | ESRPG-Widget | Weg | Grund |
|---|---|---|---|
| 1 | `UI_HUD` | A | Kind `WBP_AshHUD`, Umbau in `AshBuild` (gemessen) |
| 2 | `UI_CharacterState` | A | Variable `CharacterStateBar`: ausblenden/verschieben über den Canvas-Slot, Ash-Vitals daneben (Task 3) |
| 3 | `UI_Hotbar` | A | umgefärbt gemessen (0 ESRPG-Rahmen), Fächer bleiben ESRPG |
| 4 | `UI_Inventory` | A | Anordnung, Schrift, Ziehen, Umhängen (6b) und Spalten (6a) gemessen |
| 5 | `UI_Character` | A | Anordnung und Schrift gemessen (84 Textblöcke) |
| 6 | `UI_Journal` | A | Bindung an `JournalIsOpen` wie Inventar; Umhängen in Rahmen übertragbar (6b), Taste J gemessen |
| 7 | `UI_Map` | A | Bindung an `MapIsOpen`, wie Tagebuch; Kartenbild bleibt ESRPG-Render-Target |
| 8 | `UI_CraftingList` | A | Canvas-Slot; ESRPG setzt die Größe beim Öffnen selbst → Ash setzt sie in `SetWindow` neu |
| 9 | `UI_LootContainer` | A | Behälter-Fenster gemessen; je Behälterklasse neu erzeugt → `SetWindow`/Sweep färbt es (EntryOf kennt `UI_LootContainer` und die `UI_Container_*`) |
| 10 | `UI_Dialogue` | A | Antworten (`UI_DialogueReply`) dynamisch → Sweep; Zahlentasten sind keine Navigationstasten und gehen an ESRPG (Prüfung mit Dialog in Task 5) |
| 11 | `UI_TradeList` | A | Bindung an `TradeIsOpen`, Canvas-Slot, Einträge dynamisch → Sweep |
| 12 | `UI_MalletMenu` (statt `UI_BuildingMenu`) | A | Radialmenü über `SetVisibility`; Ash-Rahmen `WBP_AshMalletMenu` legt sich darüber (Task 5) |
| 13 | `UI_DeathMenu` | A | Klasse über `BP_AshHUD.DeathMenuWidgetClass` (Kind `WBP_AshDeathMenu`, Task 5); Anlegen gemessen |
| 14 | `UI_SpellBook` | A | steckt in `UI_Character` (Reiter „MAgic“); wird per Umhängen (6b) Reiter im Inventar (Task 4/5) |
| 15 | `UI_MainMenu` | A | Kind `WBP_AshMainMenu` in eigener Menükarte (Task 6); EntryOf kennt die Klasse |
| 16 | `UI_PauseMenu` | A | Klasse über `BP_AshHUD.PauseMenuWidgetClass` (Kind `WBP_AshPauseMenu`, Task 6); Öffnen gemessen |
| 17 | `UI_GameSettings` | A | Kind `WBP_AshSettings` (Task 6); Restyle über EntryOf |
| 18 | `UI_SessionsMenu` | A | Kind `WBP_AshSessions` (Task 6) |
| 19 | `UI_MessageBox` | A | dynamisch erzeugt → im Sweep |
| 20 | `UI_WorldCharacterState` | A | Kind `WBP_AshWorldCharacterState` über die Widget-Klasse an `BP_Character_Base` (Task 3) |

## Entscheidung
1. **Weg A für alle 20 Widgets.** Keine neue Kopie eines ESRPG-Widgets; Paket 13 baut Kind-Klassen, Laufzeit-Umbau und Ash-Rahmen. (Die schon bestehende Kopie `WBP_AshWorkbenchContainer` aus dem Herstellen-Paket bleibt, sie gehört nicht zu den 20 und wird über `RestyleUserWidget` gefärbt.)
2. **Rahmen dürfen ESRPG-Fenster umhängen** (`RemoveFromParent` + `AddChild` in einen `NamedSlot` von `WBP_AshWindowFrame`, Task 4) – Variablen, Bindungen, Fach-Aktualisierung und Ziehen bleiben intakt. Dabei den ZOrder des alten Canvas-Slots übernehmen (über `UI_ItemDropBorder` liegen bleiben). Grenze der Messung 6b: gemessen wurde ein zur Laufzeit erzeugter `NamedSlot` direkt im Canvas von `WBP_AshHUD`, nicht der Slot eines eigenen UserWidgets `WBP_AshWindowFrame` – Task 4 wiederholt die Prüfung mit dem echten Rahmen.
3. **Fensterzustand nur über den Wächter** (`WatchWindows` 0,1 s → `SetWindow`), nicht über `OnVisibilityChanged`.
4. **Tasten:** `WBP_AshHUD` ist zur Laufzeit fokussierbar; Esc und Tab schließen, Q/E Reiter (Task 4), I/K/J/M eigenes Fenster zu oder wechseln (`OpenWindowByKey`, wie ESRPG über `BPI_Player`), Pfeiltasten werden bei offenem Fenster geschluckt, alles andere geht an ESRPG.
5. **Schritt 6a:** Spaltenzahlen über `SetSlotColumns` (ESRPG `SlotsPerRow`), kein eigenes Raster.

## Folgen
- Task 3 ersetzt in `AshBuild` die Abschnitte Anordnung/Ausblenden durch die HUD-Vorgabe; `AshStyleHUD` nimmt die übrigen HUD-Teile dazu.
- Task 4 baut `WBP_AshWindowFrame` (NamedSlot), setzt `Frames`, hängt die Fenster in `SetWindow` in ihre Rahmen, setzt die Anordnung nach jedem Öffnen neu (wegen ESRPG-`SetSize`), stellt das Inventar auf 5 Spalten oder kleinere Fächer und füllt `NextTab`. `Frames` ist heute `Map<E_AshWindow, UserWidget>`; Task 4 darf den Werttyp auf `WBP_AshWindowFrame` verengen.
- Task 5 belegt `Bauen` (Hammer-Menü) und `Herstellen` (Stationen) im Wächter und ersetzt `OpenSkills` durch das Öffnen von `WBP_AshSkillsWindow` (Taste K; heute HUD-Meldung „Fertigkeiten kommen mit Paket 9“).
- ESRPG-Update: nur die Designer-Namen in `esrpg-intern.md` §6 und die Tabelle `ENTRY` (`Tools/add_ui_style.mjs`) abgleichen; `BFL_AshUI` kompiliert nicht mehr, wenn eine Einstiegs-Variable fehlt.
- Kein ESRPG-Asset geändert (`docs/archiv/esrpg/esrpg-changes.md` ohne neue Zeile); geändert wurde nur unser `BP_AshGameMode.HUDClass`.

## Kosten bei Irrtum
Gering: fällt später ein Fenster doch an A, lässt sich genau dieses eine als Kopie (B) nachziehen, ohne die übrigen zu berühren – `WBP_AshHUD` greift nur über Variablen und Canvas-Slots zu.
