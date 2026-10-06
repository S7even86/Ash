# Ash

Realistisches 3D-Survival-RPG in düsterer High Fantasy mit Koop für 2 bis 10 Spieler, Unreal Engine 5.8, Ziel Steam (Windows). Arbeitstitel „Ash“.

Aktuelles Ziel ist der **Vertical Slice**: ein Tal, eine Stunde Koop mit Freunden über Steam. Details in der [Spezifikation](docs/superpowers/specs/2026-09-27-ash-vertical-slice-design.md) und im [Umsetzungsplan](docs/superpowers/plans/2026-09-27-ash-phase0-phase1.md).

## Aufbau des Repos

| Ordner | Inhalt |
|---|---|
| `Ash/` | Unreal-Projekt (`Ash.uproject`), Basis: Easy Survival RPG V5 |
| `Ash/Content/EasySurvivalRPG/` | Vorlage Easy Survival RPG V5 (Fab-Lizenz), wird erweitert, nicht umgebaut |
| `Ash/Content/Ash/` | Eigene Inhalte nach Spec v2 §3.1 (`Core/`, `Systems/`, `Characters/`, `Items/`, `World/Maps/L_AshValley`, `UI/`, `Shared/`, `Dev/`) |
| `Ash/Content/Vendor/` | Fremde Pakete; `MedievalGameEnvironment/` (Quixel-Dorf) ist nicht im Repo |
| `Tools/` | Python- und Node-Skripte für den Editor, Tabellen-Exporte (`ash_tables/`), Listen |
| `docs/` | Spezifikation, Plan, Entscheidungen, Tests, Recherchen, Asset-Inventar, Fab-Bibliothek |

Nicht im Repo (per `.gitignore`): `Saved/`, `Intermediate/`, `DerivedDataCache/`, `Binaries/`, der Ordner `Spike/` und die **Inhalte des Medieval Game Environment** (siehe unten).

## Auf einem neuen Rechner einrichten

1. **Unreal Engine 5.8.3** über den Epic Games Launcher installieren.
2. **Git** und **Git LFS** installieren, dann `git lfs install`.
3. Repo klonen (privat, GitHub-Zugang nötig):
   ```bash
   git clone https://github.com/S7even86/Ash.git G:/Game
   ```
4. **Medieval Game Environment wiederherstellen** (etwa 17 GB, bewusst nicht im Repo, weil aus der eigenen Fab-Bibliothek jederzeit neu ladbar):
   - Quelle A: vorhandene Kopie `I:\MedievalGameEnvironment\Content`
   - Quelle B: Fab-Bibliothek → „Medieval Game Environment“ (Quixel) → als Projekt herunterladen, dessen `Content`-Ordner nehmen
   - Seit dem 28.09. liegt das Paket unter `Content/Vendor/MedievalGameEnvironment/`. Die 13 Ordner aus dem Quixel-`Content`-Ordner dorthin kopieren, die ausgelagerten Actors der Demokarte in den passenden `__ExternalActors__`-Ordner:
     ```powershell
     robocopy "I:\MedievalGameEnvironment\Content" "G:\Game\Ash\Content\Vendor\MedievalGameEnvironment" /E /XO /XD __ExternalActors__ __ExternalObjects__
     robocopy "I:\MedievalGameEnvironment\Content\__ExternalActors__\Maps" "G:\Game\Ash\Content\__ExternalActors__\Vendor\MedievalGameEnvironment\Maps" /E /XO
     ```
   - Die Quixel-Dateien enthalten intern noch die alten Pfade (`/Game/Megascans/…`). Die `[CoreRedirects]` in `Ash/Config/DefaultEngine.ini` leiten sie beim Laden auf `Vendor/` um, ein Umzugs-Skript ist nicht nötig. (Auf einem zweiten Rechner noch nicht ausprobiert.)
   - Das Paket braucht die Plugins **AudioModulation** und **Soundscape** (in `Ash.uproject` aktiv).
   - Nach dem Kopieren einmal im laufenden Editor `Tools/fix_vendor_collision.py` ausführen (Kollision für Böden, Wege, Mauern und die Ernte-Kräuter; sonst fallen Gegenstände durch). Der Editor speichert danach viele Foliage-Actors von `L_AshValley` neu – diese Änderungen **nicht** committen (`git checkout` bei geschlossenem Editor), sie sind inhaltlich gleich.
5. `G:\Game\Ash\Ash.uproject` öffnen (Engine 5.8), erster Start kompiliert Shader (10 bis 30 Minuten).

Ohne Schritt 4 öffnet sich das Projekt, aber `L_AshValley` zeigt fehlende Meshes und Materialien.

## Mit Claude arbeiten

- Claude steuert den Editor über Epics **Unreal MCP** (Plugin `ModelContextProtocol` + `AllToolsets`, Server `http://127.0.0.1:8000/mcp`, Konfiguration in `.mcp.json`) und über **Python Remote Execution** (`Tools/ue_remote.py`).
- Die Editor-Sprache muss **Englisch** sein (in `Ash/Config/DefaultEngine.ini` gesetzt), sonst liefert die Blueprint-Text-Sprache (DSL) leeren Text.
- Vor jeder Sitzung: im Editor alles speichern und committen.
- Im Spiel im Editor: **Esc beendet die Vorschau**, das ESRPG-Pausemenü liegt auf **Pos1**.
- **ESRPG-Wissen:** zuerst in [docs/reference/esrpg-v4-doku.md](docs/reference/esrpg-v4-doku.md) (komplette Doku-Zusammenfassung in eigenen Worten) und [docs/reference/esrpg-v5-doku.md](docs/reference/esrpg-v5-doku.md) (V5-Neuerungen) nachschlagen, dann [docs/reference/esrpg-intern.md](docs/reference/esrpg-intern.md) (Blueprint-Befunde), statt aus den Blueprints zu raten. Die Original-Doku ist eine persönliche, wasserzeichen-geschützte Kopie: nie wörtlich übernehmen, nur eigene Worte und Bezeichner.

## Regeln

- Nur Assets aus der eigenen Epic/Fab-Bibliothek gehen ins fertige Spiel; alles andere ist 🟡 Platzhalter ([Asset-Inventar](docs/asset-inventory.md), [Bibliothek](docs/fab-library/owned-titles_2026-09-27.csv)).
- Keine CSV-, JSON- oder Notiz-Dateien unter `Ash/Content/` (der Editor bietet sie sonst zum Import an). Ordnerstruktur: Spec v2 §3.1 (eigene Inhalte unter `Ash/`, Fremdes unter `Vendor/`, ESRPG bleibt unter `EasySurvivalRPG/`).
- Änderungen an ESRPG-Assets immer in [docs/esrpg-changes.md](docs/esrpg-changes.md) eintragen.
- Karten sind World-Partition-Karten; Actors mit Spielzustand (Speicher-Interface) werden nicht räumlich geladen ([Entscheidung 0001](docs/decisions/0001-world-partition.md)).
- Ein Commit pro Arbeitspaket, Wochenstände als Tag `week-NN`.
