# Bericht: Kapitel U1 „Probe“ (UMPS-Umzug)

Datum: 2026-11-04 · Bezug: [Übergabe U1](2026-11-04-umps-u1-uebergabe.md), [Entscheidung 0011](../decisions/0011-umps-als-grundlage.md) · Handtest: [Liste](../tests/2026-11-04-umps-u1-holzwand-handtest.md), [Seite](https://claude.ai/artifact/AxkeS1nLCqGLhC75Cmq6kr)

Stand: **fertig.** Handtest mit zwei Spielern (Listen Server) nach drei Runden bestanden, 9 von 9. Entscheidung 0011 ist damit endgültig.

## Gebaut
Alles in `H:\ASH` (kein Git, deshalb keine Commits; Unterlagen in G:\Game).
- **Projekt eingerichtet:** `Ash.uproject` mit MCP-, AllToolsets- und Python-Plugin, MCP-Port 8000 (`Config/DefaultEditorPerProjectUserSettings.ini`), Python-Fernsteuerung (`Config/DefaultEngine.ini`), `ProjectName=Ash` (`Config/DefaultGame.ini`).
- **Willkommens-Seite weg:** `W_WelcomeInfo` schließt sich beim Start sofort selbst (gleicher Ablauf wie der Continue-Knopf, ohne 10 s Warten). Play startet direkt im Spiel.
- **House Forge:** aus der ZIP in Downloads nach `/Game/Vendor/HouseForge_01` (720 Dateien). Weiterleitungen aufgeräumt, die Demo-Karte `Showcase` neu gespeichert, Content-Wurzel wieder sauber.
- **Timber Wall** unter `/Game/Ash/Buildings/Wood/Wall/`:
  - `BP_AshWall_Wood` (Kind von UMPS `BP_WoodenWallPart`) und `BP_AshWallGhost_Wood` (Kind von `BP_Ghost_WallPart`). Beide setzen im Aufbau-Skript `SM_Wood_Wall` und schieben es um 150 cm zur Mitte. House Forge und UMPS haben beide ein 300-cm-Raster, deshalb gelten die UMPS-Andockpunkte unverändert.
  - Gegenstand `Ash_Build_Wall` („Timber Wall“) in `DT_ItemData`, Rezept in `DT_Crafting_Workbench`: Wood 4, Wooden Stick 1, Cloth 1 (Ash-Kosten 4 Holz, 1 Stroh, 1 Faser auf die nächsten UMPS-Rohstoffe umgelegt).
  - Rückgabe beim Abriss: neue Funktion `AshRefund` im UMPS-Bauplan `BP_Holdable_BuildingPlan`, eingehängt vor `DestroyActor` in `SERVERDestroyBuilding`. Teile mit dem Tag `Ash_Build_Wall` geben eine Timber Wall zurück (`Add Item or Drop`). Die Wand trägt das Tag.
- **Kurzprobe:** Play mit einem Spieler, Wand und Rohstoffe per Skript ins Inventar gelegt, ohne Fehler im Log. Setzen, Client, Abriss, Speichern und Laden prüft der Handtest.

## Entscheidungen
- **Setzen mit der UMPS-Technik** (Vorschau, Einrasten, Speichern), gefüttert mit einem Gegenstand. UMPS macht das schon so: Gegenstand → Werkbank → Schnellleiste → `BP_Holdable_Building` → Vorschau-Klasse → fertige Klasse. Die Ash-Andockpunkte hingen am ESRPG-Bausystem. Sie gehen als Punktlisten („Get Wall Locations“ usw.) in die Ash-Klassen über, sobald Formen von UMPS abweichen. Sonderregeln aus Ash (Decke als Balkon, Dach braucht zwei Halter, Nachbarbox) kommen einzeln nach.
- **Bewegung:** UMPS nutzt kein Motion Matching, der Charakter (`ABP_Human`) läuft über State Machines. GASP wäre ein eigenes Kapitel.
- **Ordner (S7even):** Alles Platzierbare unter `/Game/Ash/Buildings/`, Hausteile nach `Wood`/`Stone`/`Thatch` mit Unterordner je Form (`Wood/Wall`). Stationen unter `Buildings/CraftingStations/<Station>/` mit eigenen `Meshes`, `Textures` usw. Fremdpakete unter `/Game/Vendor/`. Die Content-Wurzel bleibt so leer wie möglich.
- **Git (S7even):** H:\ASH bekommt später einen eigenen Git-Account. Ein Umzug der ganzen Hülle (docs, Tools, Gedächtnis) nach H: kommt erst, wenn U1 und die Erfahrung damit überzeugen.
- **Steam-Test mit dem Freund** gehört nicht zu U1.

## Gelernt
- **`DT_ItemData` nie über `fill_from_csv_string` mit Rohwerten:** Der CSV-Import macht aus `Hide Mesh=(Skin Color)` ein `(Hair)` (4 Jacken). Mit Anführungszeichen (`("Skin Color")`) stimmt es. Immer vom Plattenstand ausgehen und alle alten Zeilen vergleichen.
- **JSON-Weg ebenso ungeeignet:** Die Spalte `Name` wird vom Zeilennamen überschrieben, wie bei ESRPG.
- **MCP-Port:** Startet der neue Editor, bevor der alte ganz zu ist, bekommt er Port 8000 nicht (`HttpListener unable to bind`) und schreibt in `Ash_2.log`. Python-Fernsteuerung läuft trotzdem, und die Blueprint-Werkzeuge gehen auch aus Python (`from editor_toolset.toolsets.blueprint import BlueprintTools`).
- **Komponenten an Kindklassen** kommen über MCP nicht heran (kein Vorlagen-Objekt). Modell und Lage im Aufbau-Skript setzen ist der kürzere Weg.
- **DSL:** Objekt-Eingänge einer neuen Funktion mit `add_object_function_param` anlegen, sonst verschwindet der Eingang. Tags eines fremden Actors liest man über `Actor|ActorHasTag`, nicht über `GetTags`.
- **Großes Verschieben** (Karte mit vielen Verweisen) läuft länger als die 5 Minuten, die der MCP-Aufruf wartet. Der Editor arbeitet trotzdem weiter.

## Fehler
- **Handtest Runde 1 (04.11. nachmittags):** Punkt 1 passt. Punkt 2: Name zeigte den rohen Ausdruck `NSLOCTEXT(...)`, weil `Name` in UMPS ein reines Textfeld ist, jetzt „Timber Wall“. Punkte 3–5: Die Wand wurde verbraucht, stand aber nicht da. Ursache: Bei der fertigen UMPS-Wand ist das Modell die Wurzel des Actors, mein Versatz im Aufbau-Skript schob die ganze Wand an die Weltposition (0, 150, 0). Jetzt eigene Kind-Komponente `AshMesh` mit Versatz, die Wurzel ohne Modell. Dazu: Die Spieler starten an zufälligen PlayerStarts, deshalb stellt der Test-Helfer jetzt jeden Spieler neben den Helfer am `PlayerStart`.
- **Handtest Runde 2:** 4, 5 und 9 passen. Punkte 6 und 7, der Abriss, trafen nur das Fundament: `AshMesh` hatte die Standard-Kollision (BlockAllDynamic, WorldDynamic), die UMPS-Teile haben eigene Einstellungen (Custom, WorldStatic). Jetzt ist die BodyInstance 1:1 von der UMPS-Wand übernommen. Punkt 8: UMPS speichert automatisch (`BPC_ServerSaveSystem`, jedes gesetzte Teil sofort, Datei `Saved/SaveGames/DefaultServerSave.sav`), es gibt kein Speichern-Menü. Im Spielstand standen 14 Timber Walls. Die Wände aus Runde 1 stehen darin am Weltursprung und können beim Laden dort wieder auftauchen.
- Hartes Beenden des Editors und `reload_packages` wurden zu Recht blockiert (CLAUDE.md). Den Editor beendet man über File → Exit mit „Don't Save“, wenn nur gelesene UMPS-Blueprints markiert sind.
- Der erste Hilfsagent wurde beim Abbruch mitgestoppt, das Lesen lief danach im Haupt-Chat.

## Offen
- Handtest (9 Punkte, zwei Spieler, Listen Server, Network Emulation „Average“).
- **Zeit:** rund 4 Stunden mit drei Handtest-Runden (etwa 11:20 bis 15:15), weit unter den 5 Tagen der Schätzung. Die Schätzung im Entwurf bleibt.
- Rückbau erledigt (S7even 04.11.): Test-Helfer `BP_AshU1TestKit` samt Actor auf `L_Showcase` und Ordner `/Game/Ash/Dev` entfernt. Der Test-Spielstand mit allen Test-Wänden ist als `Saved/SaveGames/DefaultServerSave.sav.u1test_beiseite` umbenannt, UMPS legt beim nächsten Play einen neuen, leeren an.
- Zum Abreißen verlangt UMPS einen eigenen Cupboard in der Nähe. Ob das so bleibt (passt zur Ash-Regel „Fahne zum Bauen“), entscheidet S7even.
- Die Rückgabe ist je Teil fest verdrahtet (Tag = Gegenstands-ID). Für viele Teile später allgemein über die Gegenstandstabelle lösen.
- Icon: die Timber Wall nutzt noch das UMPS-Bild `T_WoodenWall`.
- Umbenennen des UMPS-Bestands (z. B. Plugin `UMSEDialogueEditor`) ist Aufgabe von U2.
