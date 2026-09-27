# Ash

Realistisches 3D-Survival-RPG in düsterer High Fantasy mit Koop für 2 bis 10 Spieler, Unreal Engine 5.8, Ziel Steam (Windows). Arbeitstitel „Ash“.

Aktuelles Ziel ist der **Vertical Slice**: ein Tal, eine Stunde Koop mit Freunden über Steam. Details in der [Spezifikation](docs/superpowers/specs/2026-09-27-ash-vertical-slice-design.md) und im [Umsetzungsplan](docs/superpowers/plans/2026-09-27-ash-phase0-phase1.md).

## Aufbau des Repos

| Ordner | Inhalt |
|---|---|
| `Ash/` | Unreal-Projekt (`Ash.uproject`), Basis: Easy Survival RPG V5 |
| `Ash/Content/EasySurvivalRPG/` | Vorlage Easy Survival RPG V5 (Fab-Lizenz), wird erweitert, nicht umgebaut |
| `Ash/Content/Ash/` | Eigene Inhalte (Karten, später Blueprints, Daten) |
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
   - Den **Inhalt** dieses `Content`-Ordners nach `G:\Game\Ash\Content` kopieren (Ordner `Audio`, `Blueprints`, `Cinematics`, `Effects`, `Environment`, `Maps`, `Materials`, `Megascans`, `Meshes`, `MSPresets`, `PhysMat`, `Textures`, `ThirdParty`, `__ExternalActors__`, `__ExternalObjects__`). Vorhandene Dateien nicht überschreiben:
     ```powershell
     robocopy "I:\MedievalGameEnvironment\Content" "G:\Game\Ash\Content" /E /XO
     ```
5. `G:\Game\Ash\Ash.uproject` öffnen (Engine 5.8), erster Start kompiliert Shader (10 bis 30 Minuten).

Ohne Schritt 4 öffnet sich das Projekt, aber `L_AshValley` zeigt fehlende Meshes und Materialien.

## Mit Claude arbeiten

- Claude steuert den Editor über Epics **Unreal MCP** (Plugin `ModelContextProtocol` + `AllToolsets`, Server `http://127.0.0.1:8000/mcp`, Konfiguration in `.mcp.json`) und über **Python Remote Execution** (`Tools/ue_remote.py`).
- Die Editor-Sprache muss **Englisch** sein (in `Ash/Config/DefaultEngine.ini` gesetzt), sonst liefert die Blueprint-Text-Sprache (DSL) leeren Text.
- Vor jeder Sitzung: im Editor alles speichern und committen.
- Im Spiel im Editor: **Esc beendet die Vorschau**, das ESRPG-Pausemenü liegt auf **Pos1**.

## Regeln

- Nur Assets aus der eigenen Epic/Fab-Bibliothek gehen ins fertige Spiel; alles andere ist 🟡 Platzhalter ([Asset-Inventar](docs/asset-inventory.md), [Bibliothek](docs/fab-library/owned-titles_2026-09-27.csv)).
- Keine CSV-, JSON- oder Notiz-Dateien unter `Ash/Content/` (der Editor bietet sie sonst zum Import an). Die Ordnerstruktur unter `Content/` wird noch festgelegt: [Vorschlag](docs/proposals/2026-09-28-content-struktur.md).
- Karten sind World-Partition-Karten; Actors mit Spielzustand (Speicher-Interface) werden nicht räumlich geladen ([Entscheidung 0001](docs/decisions/0001-world-partition.md)).
- Ein Commit pro Arbeitspaket, Wochenstände als Tag `week-NN`.
