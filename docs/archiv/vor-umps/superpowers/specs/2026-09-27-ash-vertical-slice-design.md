# Ash – Vertical Slice: Design-Spezifikation

> **Abgelöst am 2026-09-28 durch `2026-09-28-ash-slice-v2-design.md`** (Konzept V1). Tasks 1–5 des zugehörigen Plans sind erledigt; Tasks 6–8 bleiben gültig, der Rest wird durch Plan v2 ersetzt.
> Stand: 2026-09-27 · Status: abgelöst · Autor: Claude mit S7even
> Grundlage: Fragerunde und Brainstorming vom 2026-09-27, Recherche in `docs/unreal-direct-access-research.md`, Asset-Inventar in `docs/reference/asset-inventory.md`, Spike-Test (a) bestanden (Blueprint lesen/schreiben/kompilieren über Unreal MCP).

## 1. Ziel

**Ash** ist ein realistisches 3D-Survival-RPG in düsterer High Fantasy mit Koop für 2 bis 10 Spieler, geplant für Steam (Windows). Der **Vertical Slice** ist der erste vollständige, spielbare Ausschnitt.

**Erfolgskriterium des Slice:** S7even spielt mit 1 bis 3 Freunden **eine Stunde im Koop über Steam** in einem Tal, überlebt, kämpft, baut, steigt auf, erledigt die Prolog-Quest und besiegt den Boss. Es macht Spaß und läuft stabil.

**Zeitrahmen:** 12 Wochen bei mindestens 10 Stunden pro Woche, jede Woche ein spielbarer Stand.

## 2. Rahmenbedingungen

| Punkt | Festlegung |
|---|---|
| Team | S7even (Blueprints, Editor, Assets, Tests) + Claude (Logik, Daten, Skripte, Doku, Git) |
| Engine | Unreal Engine 5.8.3, `G:\Unreal Engine\UE_5.8` |
| Basis | Easy Survival RPG V5 (besessen, Fab), frische Kopie → `G:\Game\Ash` |
| Zugriff für Claude | Epics Unreal MCP + All Toolsets (Blueprint-DSL), Python Remote Execution; Editor-Sprache **Englisch** |
| Programmiersprache | Blueprints. C++ nur, wenn ein System in Blueprints nachweislich zu langsam oder zu fehleranfällig ist (Kandidaten: Statik-Solver, Speichern mit World Partition). Visual Studio Build Tools werden erst dann installiert |
| Versionierung | GitHub, privates Repo `S7even86/Ash`, Git LFS für `.uasset`, `.umap`, Medien. Fremdinhalte, die aus der eigenen Fab-Bibliothek wiederherstellbar sind (Medieval Game Environment, ca. 17 GB), werden nicht versioniert (siehe `README.md`). Wochenstände als Tags `week-NN` |
| Assets | Nur Inhalte aus der eigenen Epic/Fab-Bibliothek (575 Titel, `docs/fab-library/`) gehen ins Spiel. Alles andere ist 🟡 Platzhalter und wird vor Release ersetzt oder gekauft. Liste: `docs/reference/asset-inventory.md` |
| Sprache im Spiel | Deutsch zuerst, Englisch als Quellsprache in den StringTables |
| Code-Konventionen | Englische Bezeichner, Präfix `Ash` für neue Blueprints und Komponenten (`AC_AshTemperature`), Log-Präfix `Ash:` |
| Hardware Referenz | RTX 5080, Ryzen 7 9800X3D, 32 GB; Ziel 60 FPS in 1440p |

## 3. Fundament und Arbeitsweise

### 3.1 Projekt
- `G:\Game\Ash\Ash.uproject`: Kopie von `E:\Unreal Projekte Clean\EasySurvivalRPGV5`, umbenannt (Projektdatei, `ProjectName` in `DefaultGame.ini`), Ordner `Content/Ash/` für alles Neue, `Content/EasySurvivalRPG/` bleibt unangetastet, wo möglich. Die genaue Ordnerstruktur unter `Content/` legt S7even fest (Vorschlag: `docs/proposals/2026-09-28-content-struktur.md`); bis dahin werden keine neuen Content-Ordner angelegt. Nicht-Asset-Dateien (CSV, JSON, Notizen, Skripte) liegen nie unter `Content/`, sondern in `Tools/` oder `docs/`.
- Plugins: ModelContextProtocol, AllToolsets, PythonScriptPlugin, OnlineSubsystemSteam, Water, PCG, Landmass, MetaHuman (Plugin + SDK). Deaktiviert: FMOD.
- Config: MCP Auto-Start (Port 8000), Python Remote Execution, `[Internationalization] Language=en`.
- Die Spike-Kopie `G:\Game\Spike\ESRPG` bleibt als Spielwiese und wird nicht versioniert.

### 3.2 Aufgabenteilung
- **Claude:** Blueprint-Logik lesen, schreiben, kompilieren; DataTables und StringTables pflegen (CSV/JSON im Repo unter `Tools/` → Import per Python); Python-Skripte für Massenarbeit; Level-Skripte; Automation-Tests; Doku; Git-Commits.
- **S7even:** Assets aus Fab laden; Landschaft, Siedlung und Arena im Editor gestalten; Meshes und Materialien Items zuweisen; MetaHuman erstellen; wöchentlich spielen und Feedback geben; Ordnerstruktur unter `Content/` festlegen.
- **Ablauf pro Sitzung:** Claude nennt vorab die Assets, die er anfasst. S7even speichert und committet vorher. Nach der Sitzung: Kompilieren ohne Warnungen, Commit.

### 3.3 Aufräumen von ESRPG (Woche 1)
- Schusswaffen, Sprengstoff, Wurfwaffen, moderne Items und tropische Demo-Inhalte werden **deaktiviert** (aus Loot-, Crafting- und Spawn-Tabellen entfernt, Klassen bleiben), nicht gelöscht, damit keine Referenzen brechen.
- `SteamDevAppId` bleibt 480 (Test-ID) bis zum eigenen Steamworks-Konto.

## 4. Systemarchitektur

### 4.1 Übernommen aus ESRPG (Inhalte tauschen, Logik behalten)
Inventar/Hotbar/Ausrüstung · Crafting mit Werkbank, Warteschlange, Haltbarkeit · Hunger/Durst/Ausdauer (`BP_AttributesComponent`) · Bauen mit Snap, Kiste, Bett (`BP_BuildingComponent`) · Nahkampf mit Blocken, Schadenstypen · Gegner-KI (Behavior Trees, Fraktionen) · Tod mit Loot-Bag → Grab · Level, Skilltree, Zauberbuch, Mana · Quests, Dialoge, Journal, Händler · Speichern/Laden, Sessions, Steam, Chat, Karte · StringTables.

### 4.2 Neue Systeme (Blueprints, Ordner `Content/Ash/`)

**Temperatur (`AC_AshTemperature`, am Charakter, repliziert)**
- Eingaben: Basis-Temperatur nach Tageszeit, Wetter-Modifikator, Nähe zu Wärmequellen (Actors mit `BPI_AshHeatSource`, Radius + Stärke), Kleidungs-Isolation (Summe aus Ausrüstungs-Slots), Unterstand (Dach-Trace nach oben).
- Ausgabe: Körpertemperatur 0–100. Unter 30: Debuff „Kalt“ (langsamer, Ausdauer-Regeneration halbiert), unter 15: Schaden pro Sekunde. Werte in `DT_AshTemperature` einstellbar.
- Server berechnet, Client zeigt an (HUD-Thermometer). Tick 1 s.

**Statik (`AC_AshStructuralIntegrity`, Erweiterung des Bausystems)**
- Jedes Bauteil kennt seine Stützkette: Fundament = Stütze 100 %. Jedes Teil bekommt Stütze = max(Stütze der Nachbarn) − Materialabzug (Holz 20 %, Stein 10 %). Unter 0 % kann es nicht platziert werden, beim Entfernen einer Stütze zerfallen abhängige Teile (verzögert, mit Effekt).
- Berechnung nur beim Platzieren und Entfernen (kein Tick), serverseitig, Ergebnis repliziert. Bau-Ghost färbt sich rot, wenn Stütze fehlt.
- Ausbaustufe später: Gewichtslast, Reparatur.

**Ausweichen (im ESRPG-Kampf ergänzt)**
- Eingabe Taste, Kosten 20 Ausdauer, Richtungs-Rolle (4 Richtungen), Unverwundbarkeit 0,3 s, Abklingzeit 0,8 s. Animationen aus besessenen Paketen (Close Combat Animset) oder GASP; Fallback: Manny-Rolle. Serverseitig validiert.

**First-Person-Kamera**
- Zweite Kamera am Kopf-Socket, Umschalten per Taste (V), Übergang 0,2 s. In FP: Körper mit eigener Sichtbarkeitsregel (Arme sichtbar, Kopf unsichtbar), Waffen an beiden Kameras korrekt, Bau-Vorschau und Interaktions-Trace aus der aktiven Kamera. Kamera-Modus wird gespeichert.

**Koop-Quest-Abstimmung (im ESRPG-Dialogsystem)**
- Dialogantworten mit Flag „Gruppenentscheidung“ öffnen bei allen Spielern ein Abstimmungs-Widget (30 s, Mehrheit, bei Gleichstand entscheidet der Host). Ergebnis setzt die Quest-Variable serverseitig. Für den Slice genau eine solche Entscheidung im Prolog.

**Tag/Nacht und Wetter**
- Migration des UMSP-Wettermanagers (besessen) oder des „Weather System“-Pakets, je nachdem, was in Woche 7 sauberer integriert. Liefert Tageszeit, Wetterzustand (klar, Regen, Nebel) und Temperatur-Modifikator an `AC_AshTemperature`. Server-autoritativ, Clients synchronisiert.

### 4.3 Charakter
- Spielercharakter: **MetaHuman** (MHC 3.1, aus Bibliothek), zunächst 2 Presets (männlich/weiblich) statt Charaktererstellung. ESRPG-Animationen per IK Retargeter vom UE4-Mannequin auf das MetaHuman-Skelett; Anim-BP als Kind des ESRPG-Anim-BP.
- Fallback bei Retargeting-Problemen: UE5 Manny/Quinn mit GASP-Animationen, MetaHuman später.
- LOD-Regel: MetaHuman-LODs aktiv, Haare als Karten-LOD ab LOD2.

### 4.4 Welt
- Karte `L_AshValley` (World Partition), Basis **Medieval Game Environment** (Quixel, WP, Nanite). Tal etwa 1 × 1 km: Siedlung in der Mitte, Wald (Procedural Biomes) rundherum, Fluss (Water-Plugin), Boss-Arena am Talrand (Ruine aus Medieval Dungeon).
- Ressourcen: Bäume, Steine, Beeren, Wildtiere (Animal Variety Pack) über ESRPG-Spawner.
- Siedlung: 2 bis 3 NPCs (MetaHuman-Presets), 1 Händler, Questgeber.
- Gegner: Wolf (Animal Variety Pack), Skelett (Skeleton Knight Modular), Boss Werwolf („Werewolf – Mythical Creature“) oder Skelett-Ritter, je nach Rig-Qualität in Woche 10.

### 4.5 Datenfluss
- Alle Inhalte in DataTables/StringTables: `DT_Items`, `DT_CraftingLists`, `DT_Skills`, `DT_Abilities`, `DT_Dialogues`, `DT_Quests` (ESRPG-Schemata), neu `DT_AshTemperature`, `DT_AshBuildingMaterials`.
- Quelle im Repo: `Tools/ash_tables/*.csv` und `*.json` (Export per `Tools/archiv-altes-ash/export_tables.py`), Änderungen per Python bzw. MCP `DataTableTools.set_rows` (Claude). Änderungen im Editor werden zurück exportiert, bevor committet wird. Diese Dateien liegen bewusst nicht unter `Content/`, weil der Editor dort jede CSV zum Import als DataTable anbietet.
- Texte: StringTables `ST_Ash_*` mit Spalten `de` (führend) und `en`.

### 4.6 Fehlerbehandlung und Logging
- Neue Komponenten loggen mit `LogAsh`, Präfix `Ash:`; Fehlerfälle (fehlende Referenzen, ungültige Tabellenwerte) brechen nicht ab, sondern melden und nutzen Standardwerte.
- Claude liest das Output Log über `EditorToolset.LogsToolset`.

## 5. Roadmap (12 Wochen)

Jede Woche endet mit einem Commit, Tag `week-NN`, einer Test-Checkliste für S7even und einem Koop-Check mit zwei Fenstern (ab Woche 1).

### Phase 0: Fundament
| Woche | Arbeitspakete | Spielbar am Ende |
|---|---|---|
| 1 | Projekt „Ash“ anlegen und umbenennen · GitHub + LFS · ESRPG aufräumen (3.3) · Steam-Koop mit zwei Fenstern lokal | ESRPG-Demo läuft als „Ash“, Koop lokal bestätigt |
| 2 | **Spike (b):** WP-Umstellung an Map-Kopie, Speichern/Laden prüfen, Entscheidung WP vs. Level Streaming · Medieval Game Environment ins Projekt · `L_AshValley` angelegt | Lauf durch das Quixel-Dorf mit ESRPG-Charakter |

### Phase 1: Erster spielbarer Kern
| Woche | Arbeitspakete | Spielbar am Ende |
|---|---|---|
| 3 | MetaHuman-Presets · Retargeting · Anim-BP · **First-Person-Kamera** | MetaHuman im Tal, beide Kameras |
| 4 | **Überleben + Sammeln + Crafting:** Hunger/Durst aktiv · `AC_AshTemperature` · Lagerfeuer als Wärmequelle · Ressourcen im Tal · Werkbank · 5 Werkzeuge/Waffen aus Holz/Stein | Survival-Loop |
| 5 | **Kampf + Gegner:** Ausweichen · Wolf und Skelett mit KI · Grab | Kämpfen, sterben, Grab holen |
| 6 | **Bauen:** Holz-Bauteile (Fundament, Wand, Tür, Dach, Treppe) · `AC_AshStructuralIntegrity` · Kiste · Bett als Spawn · Koop-Test aller drei Systeme | **Erster vollständiger Stand** |

### Phase 2: Welt und RPG
| Woche | Arbeitspakete | Spielbar am Ende |
|---|---|---|
| 7 | Tag/Nacht + Wetter · Kopplung an Temperatur · Fackel | Nachts kalt, Regen, Licht wichtig |
| 8 | Level + Mini-Skilltree (3 Zweige à 3 Skills) · 2 Zauber (Feuerball, Heilung) mit Mega-Magic-VFX · Mana | Aufsteigen, Feuerball |
| 9 | Siedlung mit NPCs und Händler · Prolog-Quest (3 Schritte) mit Textdialog · **Koop-Abstimmung** · Texte deutsch | Quest annehmen und abschließen |

### Phase 3: Boss, Politur, Freundes-Test
| Woche | Arbeitspakete | Spielbar am Ende |
|---|---|---|
| 10 | Dritter Gegnertyp · **Boss** mit 2 Phasen · Arena · Belohnung (einzigartiges Item) | Boss besiegen |
| 11 | Beitritt über Steam-Freundesliste · Speichern im Koop · Performance-Pass (Nanite, Lumen, LODs, HLOD) · Automation-Tests grün | Koop stabil über Steam |
| 12 | Hauptmenü, Einstellungen (Grafik, Ton, Tasten) · Bugfix · **Test mit 1–3 Freunden, eine Stunde** | **Vertical Slice fertig** |

## 6. Qualität und Test
- **Wöchentliche Checkliste** (5–10 Punkte) von Claude, Feedback von S7even im Chat.
- **Vor jeder Übergabe:** alle Blueprints kompilieren mit Warnungen als Fehler; Karte lädt; Automation-Tests für Temperatur-Formel, Statik-Regel, Ausweich-Fenster, Abstimmungslogik (über `AutomationTestToolset`, Blueprint-Functional-Tests).
- **Koop-Regel:** Nichts ist fertig, bevor es mit Host und Client lief.
- **Performance:** 60 FPS in 1440p auf dem Referenzrechner; Profiling in Woche 11.
- **Git:** ein Commit pro Arbeitspaket, aussagekräftige Nachrichten, Tag pro Woche.

## 7. Risiken und Alternativen
| Risiko | Woche | Plan B |
|---|---|---|
| WP bricht ESRPG-Speichersystem | 2 | Level Streaming für den Slice, WP nach dem Slice |
| MetaHuman-Retargeting hakt oder Performance | 3 | Manny/Quinn + GASP, MetaHuman später |
| Statik zu komplex | 6 | Nur Abstandsregel zum Fundament, kein Einsturz |
| Epics MCP-Werkzeuge reichen nicht (experimentell) | laufend | Python über `execute_python_code`; Community-MCP (VibeUE) mit Build Tools |
| Fab-Paket nicht für 5.8 freigegeben („Add to Project“ blockiert) | 2, 3 | Über Zwischenprojekt der letzten freigegebenen Version migrieren |
| Keine Tester | 12 | Test mit zwei Instanzen; Freunde später |

## 8. Nicht im Slice (Phase 4 und später)
Reittiere · Boote · Klettern/Gleiten · Jahreszeiten · Basen-Überfälle · Farming, Angeln, Zähmen (ESRPG-Grundlagen vorhanden) · weitere Völker · Charaktererstellung mit Reglern · große Hauptquest · Dedicated Server · weitere Biome · Voxel-Terraforming (nur nach eigenem Spike) · Sprachausgabe · Steam-Shopseite.

## 9. Offene Punkte (eigene Brainstormings)
- Alleinstellungsmerkmal (USP)
- Weitere spielbare Völker
- Lore und Mythologie, Ursache der Verderbnis
- Endgültiger Spieltitel für Steam (Arbeitstitel „Ash“)
- Ordnerstruktur unter `Content/` (Vorschlag: `docs/proposals/2026-09-28-content-struktur.md`)

Vorschläge zu den ersten drei Punkten: `docs/archiv/vor-umps/brainstorming/2026-09-28-vorschlaege.md`.

## 10. Änderungen nach der Abnahme
| Datum | Änderung | Grund |
|---|---|---|
| 2026-09-27 | Versionierung GitHub statt Azure DevOps | Azure DevOps verlangt für neue Organisationen ein Azure-Abonnement mit Kreditkarte |
| 2026-09-27 | World Partition bestätigt, Regel „Speicher-Actors nicht räumlich laden“ | Spike Task 5, `docs/decisions/0001-world-partition.md` |
| 2026-09-28 | Quixel-Inhalte direkt nach `Ash/Content` kopiert und nicht versioniert | 17 GB, aus Fab/`I:` wiederherstellbar, GitHub-LFS-Kontingent |
| 2026-09-28 | Tabellen-Quelle `Tools/ash_tables/` statt `Content/Ash/Data/`; keine Nicht-Asset-Dateien unter `Content/` | Editor bot die CSV zum Import an; S7even will die Content-Struktur selbst festlegen |
