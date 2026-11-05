# Plan: U4a „Spiel-Fenster“, Schritte bis zum Handtest

Datum: 2026-11-05 (Nachtmodus, ohne Editor vorbereitet, in H:\ASH nur Dateilisten und Namen aus `.uasset`-Dateien gelesen) · Bezug: [U4-Plan](2026-11-05-u4-fenster.md) (Aufgaben 1–9 und Fragen 1–5), Zuordnung [`Tools/ash_tables/u4a_fenster.csv`](../../../Tools/ash_tables/u4a_fenster.csv)

## Ziel
Inventar, Herstellen (Werkbank, Stationen, Feuer und Ofen), Kiste, HUD und Schnellleiste bekommen in H:\ASH Aufbau und Stil von Ash. Die Logik bleibt bei UMPS, jedes Fenster zeigt nur, was die Client-Ereignisse liefern, und ändert Daten nur über Server-Befehle. Am Ende stehen die Plätze 2–6 auf `L_AshTests` und ein Handtest mit zwei Spielern.

## Voraussetzungen
- Der Handtest von U3a ist bestanden. **Reihenfolge (S7even 06.11.): U4a vorgezogen, startet jetzt vor M0 und vor U3b Teil 1.** (Vorher 05.11.: direkt nach M0.) U3b darf parallel vorbereitet werden, solange nur ein Chat im Editor arbeitet.
- Die Fragen 1–6 sind beantwortet: 1–5 aus dem U4-Plan, 6 neu, siehe unten. Ohne Frage 6 kann Schritt 3 nicht anfangen.
- Editor auf Englisch, MCP auf Port 8000. Play fragt wegen `BP_AIBase` nach. Vor jedem Skript prüfen, ob Play läuft, und beim Beenden das Fenster „Save Content“ prüfen.

### Die Zuordnung (`u4a_fenster.csv`, 61 Zeilen)
| Umfang | Zeilen | Inhalt |
|---|---|---|
| U4a | 37 | Stil und Bausteine (Schritt 1), Rahmen (3), Inventar (4), Herstellen und Feuer (5), Kiste (6), HUD und Schnellleiste (7) |
| U4b | 9 | Menüs, Einstellungen, Koop, Ladebildschirm, Händler, große Karte, Hammer-Menü |
| später | 13 | Tagebuch, Fertigkeiten, Zauber, Dialog, Tod, Schlafen, Berufe, Brunnen |
| entfällt | 2 | Stall (Ställe fallen weg), Stilprobe |

Alle 66 `WBP_Ash*` aus G:\Game stehen in der Liste, dazu die vier Fenster, die neu entstehen (`WBP_AshInventory`, `WBP_AshItemSlot`, `WBP_AshItemTooltip`, `WBP_AshCrafting`). Spalten: `ash_widget`, `rolle`, `umfang`, `aufgabe` (Nummer im U4-Plan), `ersetzt_umps`, `umps_quelle` (Bauteil und Variable), `server_befehl`, `client_ereignis`, `hinweis`.

### Was die Namenslisten bestätigen und was neu ist
- **Bestätigt:**
  - Alle Server-Befehle und Client-Ereignisse aus dem U4-Plan stehen so in `BPC_PlayerInventoryComponent`.
  - Dazu kommen `SERVER Clear Current Storage` (Kiste), `CLIENT Reconstruct Inventory` und `SERVER Unload Ammo`.
  - In `BPC_MasterInventoryComponent` stehen `On Inventory Updated`, `Update slots at indexes in ui` und `Get Local Player Inventory UI`.
  - In `BPC_ChestInventoryComponent` stehen `Open Chest Inventory`, `Close Inventory Menu`, `On Storage Updated` und `Current Opened Storage`.
  - Feuer und Ofen (`BPC_ItemRefinery`) haben `Current Fuel`, `Max Fuel` und `Fuel Types`.
  - Die Werte in `BPC_PlayerStatsComponent` heißen `Maximum Health`, `Hunger`, `Thirst`, `Stamina`, `Current Temperature`, `Max Temperature` und `Is Knocked`.
  - Zeit und Wetter kommen aus `BP_WeatherManager` (`Current Local Time`, `On Weather Changed`).
- **Neu (Frage 6):** Eine Schnittstelle `BPI_GetMainUI` gibt es nicht als Datei. `GetMainUI` ist eine Funktion in **`BPI_PlayerController`** mit dem festen Rückgabetyp **`W_HUD`**. Rund 20 Blueprints rufen sie, darunter Inventar, Aufgaben, Dialog, Gefährte, Hammer, Waffen und Spielfigur. Dazu gibt `BPC_MasterInventoryComponent.Get Local Player Inventory UI` fest **`W_Inventory`** zurück und kennt `W_InventoryHUD`. Neue Fenster mit eigenen Klassen müssten all diese Stellen umstellen.
- **Fehlt:** Das Skript `umps_export.py`, das der U4-Plan in Aufgabe 2 nennt, gibt es weder in `G:\Game\Tools` noch in `H:\ASH`. Schritt 2 liest deshalb mit `BT.read_graph_dsl` direkt.

## Aufgaben

### Schritt 1: Stil und Bausteine übernehmen (Aufgabe 1)
- Schritte:
  - `lager_migrate.py` mit Ziel H:\ASH für `Ash/UI/Style` und die 7 ESRPG-freien Bausteine (Zeilen mit `aufgabe = 1`).
  - Mit `setup_ui_style.py` und `render_ui_brushes.py` prüfen, ob die Pinsel vollständig sind, ohne `ST_Ash_UI` neu zu schreiben.
  - Schriften in `lager-lizenzen.md` eintragen, `SubtitleFontName` umstellen.
- Prüfung: `check_vendor_migration.py` grün, kein Verweis auf `/Game/EasySurvivalRPG` oder `AC_Ash*`, alles kompiliert.
- Commit: `s7games/Ash`.

### Schritt 2: Anbindung ablesen (Aufgabe 2, Editor, nur lesen)
- Schritte: `BT.read_graph_dsl` auf `BPC_PlayerInventoryComponent`, `BPC_MasterInventoryComponent`, `BPC_ChestInventoryComponent`, `W_HUD`, `W_InventoryHUD`, `W_Inventory`, `W_ItemSlot`, `W_DragItem`, `W_Hotbar`, `W_Crafting`, `W_Refinery` und `BP_PlayerController` (`GetMainUI`). Achtung: `read_graph_dsl` markiert gelesene Blueprints als ungespeichert, also danach nichts speichern und den Editor ohne Speichern schließen lassen.
- Festhalten:
  - Platznummern und Zieh-Paket
  - wer `W_InventoryHUD` öffnet (Taste, Controller)
  - Kiste öffnen und schließen
  - ob es „Alles nehmen“ schon gibt
  - Grenze von `SERVER Fast Switch`
  - welche Felder von `W_HUD` die rund 20 Aufrufer nutzen (Liste je Aufrufer)
- Prüfung: Für jede U4a-Zeile der CSV sind Quelle, Befehl und Ereignis bestätigt oder berichtigt. Ergebnis nach `docs/reference/umps-fenster-anbindung.md`, CSV nachziehen.
- Commit: G:\Game.

### Schritt 3: Wurzel und Fenster-Ring (Aufgabe 3, nach Frage 6)
- Schritte, wenn **Weg A „Hülle behalten“** gilt:
  - `W_HUD`, `W_InventoryHUD`, `W_Inventory`, `W_Hotbar` und `W_Crafting` bleiben als Klassen bestehen, ebenso ihre Funktionen und Ereignisse.
  - Nur der Designer-Baum wird gegen die Ash-Bausteine getauscht.
  - `WBP_AshWindowFrame` wird zum Rahmen in `W_InventoryHUD`.
  - Die Aufrufer von `GetMainUI` bleiben unverändert.
- Schritte, wenn **Weg B „neue Klassen“** gilt:
  - `WBP_AshHUD` als neue Wurzel.
  - `BPI_PlayerController.GetMainUI` auf den neuen Typ umstellen.
  - Jeden Aufrufer aus der Liste von Schritt 2 einzeln anpassen und nach jedem kompilieren.
- Prüfung: Tab öffnet, Q/E wechselt die Reiter, Esc schließt. Chat, Untertitel und Aufgaben laufen weiter. Zwei Fenster, Fadenkreuz nur einmal (`IsLocalController`).
- Commit: `s7games/Ash`.

### Schritt 4: Inventar (Aufgabe 4)
- Schritte:
  - Raster mit 5 Spalten aus `Inventory and Slots`.
  - `WBP_AshItemSlot` mit Ziehen (`SERVER Swap Items`), Teilen (`SERVER Split Stack`), Fallenlassen (`SERVER Drop Item`) und Benutzen (`SERVER Use Item`).
  - Tooltip, Filter und Suche, Wertekasten, Figur mit den Ausrüstungsplätzen nach Frage 3 (`SERVER Apply Armor`, `CLIENT Update Armor`).
  - Für Nässe und Müdigkeit ist Platz vorgesehen, aber ausgeblendet.
  - Aufbau nach Fassung 3 (S7even 05.11., [Vorgabe](../../proposals/2026-10-08-interface-fassung2/inventar.md) Abschnitt „Fassung 3“): links Rucksack und „In der Nähe“ (`W_NearbyLoot`-Daten), Mitte echte Figur (Render-Ziel wie `W_ArmorPanel`), rechts Name und Werte; Knöpfe Fallenlassen, Alles fallenlassen, Zerstören, Sortieren; Aufklappmenü per Rechtsklick (`W_Inventory_ItemOptions`).
- Prüfung:
  - Ziehen, Teilen, Fallenlassen und Benutzen bei Gastgeber und Gast mit Network Emulation „Average“. Nichts springt oder verdoppelt sich.
  - Ausrüstung an und ab, die Werte ändern sich.
  - Filter dunkelt ab.
- Commit: `s7games/Ash`.

### Schritt 5: Herstellen, Stationen, Feuer und Ofen (Aufgabe 5)
- Schritte:
  - `WBP_AshCrafting` mit den Reitern Herstellen, Reparieren und Lager.
  - Rezepte aus der „Crafting Data Table“ der Station, gruppiert nach Frage 4. Die Gruppen kommen aus `ash_recipe_info.csv`, Spalte `Group`, über `DT_AshRecipeInfo`, angelegt mit `apply_slice.py`.
  - Statuszeile „Alle Teile da“ oder „Leder fehlt 1“.
  - Warteschlange, angeheftetes Rezept.
  - Feuer und Ofen mit Brennstoffleiste (`Current Fuel` / `Max Fuel`) und Lager (`SERVER Add Refinery Item`, `CLIENT Refresh Refinery`).
  - Aufbau nach Fassung 4 (S7even 05.11., [Vorgabe](../../proposals/2026-10-08-interface-fassung2/herstellen.md) Abschnitt „Fassung 4“); Ash-Gruppen nach Frage 4.
- Prüfung:
  - An Werkbank, einer Ash-Station aus U3a und am Lagerfeuer je ein Rezept herstellen. Die Zutaten werden abgezogen.
  - Zwei Spieler an derselben Station, kein Auftrag geht verloren.
- Commit: `s7games/Ash`.

### Schritt 6: Kiste (Aufgabe 6)
- Schritte:
  - Kistenfenster nach Fassung 3 (S7even 05.11., [Vorgabe](../../proposals/2026-10-08-interface-fassung2/kiste.md) Abschnitt „Fassung 3“): Rucksack links, Behälter rechts, gleich groß; Knöpfe als Reihe unten im Behälter-Kasten.
  - Öffnen über `CLIENT Open Chest Inventory`, schließen über `Close Inventory Menu`.
  - „Alles nehmen“ und „Alles einlagern“: Wenn Schritt 2 keinen Befehl findet, kommt `SERVER AshTransferAll` mit einer Schleife über `SERVER Swap Items` dazu.
- Prüfung: Hin und her ziehen, „Alles nehmen“, beide Spieler an derselben Kiste. Nichts verdoppelt sich, nach Speichern und Laden ist alles gleich.
- Commit: `s7games/Ash`.

### Schritt 7: HUD und Schnellleiste (Aufgabe 7)
- Schritte:
  - Lebensanzeige nach HUD-Vorgabe §1a (S7even 05.11.): Siegel, Lebens- und Ausdauerlinie, Rauten statt Statuskreise.
  - Zustände aus `DT_CharacterEffects`.
  - Kompass und Zeit/Wetter.
  - Quest-Block aus `BPC_MissionComponent`.
  - Log aus `CLIENT Add Notification`.
  - Werkzeugkasten aus `BPC_HoldableComponent`.
  - Tastenhinweise, Hinweis, Zielpunkt, Setz-Hinweis.
  - Schnellleiste nach Frage 2: Bei 9 + 1 kommen drei Eingaben (`IA_Slot_07` bis `09`) und ein Lichtplatz dazu, die Grenze in `SERVER Fast Switch` wird angehoben.
  - Aussehen nach HUD-Vorgabe §1 und §1a (Schnellleiste bestätigt S7even 05.11.): echte Gegenstandsbilder, Brennleiste unter dem Lichtplatz, in allen Fenstern gleich.
  - Die übrigen UMPS-Teile hängen in der Wurzel.
  - Prüfungen nach dem Muster von `check_hud.py` und `check_windows.py` aus G:\Game, auf UMPS umgestellt.
- Prüfung:
  - Jeder Wert bewegt sich: Hunger durch Warten, Leben durch Fallschaden, Temperatur in der Zone.
  - Die Plätze 1 bis 9 wählen, das Gehaltene stimmt bei Gastgeber und Gast (`CLIENT Set Holdable Index`).
  - HUD-Dichte Voll, Schlank, Aus.
- Commit: `s7games/Ash`.

### Schritt 8: Ersetzte UMPS-Fenster raus (Aufgabe 8)
- Schritte:
  - Löschliste aus der Spalte `ersetzt_umps` der U4a-Zeilen, mit Verweis-Prüfung im Editor. Bei Weg A bleiben die Hüllen-Klassen stehen, dann sind es nur die Unterfenster, die nicht mehr gebraucht werden.
  - Jede Datei vorher mit `git ls-files` prüfen.
  - Liste gesammelt am Schluss zur Freigabe vorlegen.
- Prüfung: Nach Löschen und Neustart keine neuen Kompilierfehler, Play ohne leere Stellen.
- Commit: `s7games/Ash`.

### Schritt 9: Testkarte und Handtest (Aufgabe 9)
- Schritte: Auf `L_AshTests` neben Platz 1, mit blauen Schildern, Prüfpunkten `AshT_<n>_<Name>_P` und Kisten:

  | Platz | Inhalt |
  |---|---|
  | 2 Inventory | Kiste mit Rohstoffen, Werkzeug, Kleidung und Essen aus U3a |
  | 3 Crafting | Werkbank und eine Ash-Station, Kiste mit allen Zutaten für je zwei Rezepte |
  | 4 Chest | eine volle und eine leere Kiste |
  | 5 HUD | Temperatur-Zone, Wasser, Kante für Fallschaden, Fackel für den Lichtplatz |
  | 6 Fire | Lagerfeuer und Ofen mit Brennstoff und Rohfleisch |

  Wenn U3b schon Plätze B1–B9 belegt hat, rücken die Fenster-Plätze daneben. Die Raum-Übersicht für H:\ASH (angelegt in U3b Schritt 8) wird nachgezogen. Handtest-Seite als Artifact mit Urteils-Knöpfen, Text deutsch, Spielnamen englisch.
- Prüfung: Handtest mit zwei Spielern (Listen Server, Network Emulation „Average“) bestanden.
- Commit: `s7games/Ash`, Handtest-Liste in G:\Game.

## Abschluss
- Bericht nach `docs/analysis/`, Zeile in `docs/STAND.md`, Kapitel-Stand in `docs/ROADMAP.md`, Push `s7games/Ash` (vorher LFS prüfen, siehe [LFS-Grenze](../../analysis/2026-11-05-lfs-grenze.md)).
- Schätzung: 4–5 Tage wie im U4-Plan. Mit Weg B kommt etwa ein Tag dazu, für rund 20 Aufrufer.

## Neue Frage für den Morgen
6. **Wurzel der Fenster: Hülle behalten oder neue Klassen?** `GetMainUI` gibt fest `W_HUD` zurück, das Inventar fest `W_Inventory`, und rund 20 Blueprints hängen daran.
   - Vorschlag: **Weg A, Hülle behalten.** Die UMPS-Klassen bleiben als Hülle, nur ihr Inhalt wird gegen den Ash-Aufbau getauscht. Das ist sicherer im Koop, weil keine Server- oder Ereignis-Verdrahtung angefasst wird, und rund einen Tag schneller. Die Namen `W_*` tragen keine Paket-Spur. Umbenennen auf `WBP_Ash*` geht später in einem Rutsch mit Weiterleitungen.
   - Weg B, neue Klassen, wäre sauberer getrennt, kostet aber jeden der rund 20 Aufrufer einzeln.
   - **Antwort S7even 05.11. abends:** Weg A „Hülle behalten“.
