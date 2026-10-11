# GASP-Einbau (Mischform) – Aufbau und Wiederherstellung

Bauplan: [2026-10-11-gasp-bewegung-mischform.md](../superpowers/plans/2026-10-11-gasp-bewegung-mischform.md).
Probe davor: [2026-10-11-gasp-probe-bericht.md](../analysis/2026-10-11-gasp-probe-bericht.md) (Zweig `spike-gasp`).

## Herkunft

- Epic **Game Animation Sample (GASP) 5.8**, Fab `880e319a-a59e-4ed2-b268-b32dac7fa016`, Standard-Lizenz, Kennzeichen „NoAI“
  (nur im Spiel nutzen, nicht als KI-Trainingsmaterial).
- Kopie zum Umziehen: `G:/UnrealProjects/GASP_Umzug` (unverändertes Original). Umzug headless mit
  `UnrealEditor-Cmd.exe G:/UnrealProjects/GASP_Umzug/<Projekt>.uproject -run=pythonscript -script="G:/Game/Tools/gasp_move_vendor.py" -unattended -nullrhi`
  (Zweig `spike-gasp`), danach Ordner `Content/Vendor/GASP` nach `G:/Game/Ash/Content/Vendor/GASP` kopieren.
- `Ash/Content/Vendor/` ist **git-ignoriert** – GASP liegt nicht im Repo. Alle Anpassungen daran sind Skripte (unten).

## Patches an Vendor/GASP (Reihenfolge, nach jedem Wiederherstellen)

1. `ue_remote.py "G:/Game/Tools/gasp_vendor_patch.py" --project Ash` – GASP-Enum `E_Stance` → `E_GASPStance`
   (ESRPG hat ein gleichnamiges Enum; DSL-Kennung war mehrdeutig).
2. `node Tools/gasp_bewegung.mjs gehirn figur` – `SandboxCharacter_CMC_ABP.Update_PropertiesFromCharacter` liest die Werte direkt aus
   der Figur (Tempo, Beschleunigung, Boden/Luft, Ducken, Drehart aus `AshGASPRotationMode`). Die Chooser-Tabellen verlangen genau
   diese Klasse, eine Kopie geht nicht.

## Projekt-Einstellungen

- Plugins in `Ash.uproject`: PoseSearch, Chooser, BlendStack, AnimationWarping, MotionWarping, AnimationLocomotionLibrary,
  CurveExpression, DrawDebugLibrary an; **Mover und MovieSceneAnimMixer stehen auf aus** (11.10.: GASPs ABP kompiliert ohne sie,
  Prüfung `grundlage` PASSED; beim Laden nur Linker-Warnungen „Failed to find script package … Mover/MovieSceneAnimMixer“).
- Konsolenvariablen in `Config/DefaultEngine.ini` Abschnitt `[/Script/Engine.DataDrivenConsoleVariableSettings]` (GASPs `DDCvar.*`).
