#!/usr/bin/env bash
# Startet den Ash-Editor neu (26.10., Charakter-Erstellung: nach ~15 Creator-Builds läuft der Speicher voll).
# Ablauf: alle schmutzigen Pakete speichern, Editor per Python beenden, warten, neu starten, auf die Fernsteuerung warten.
# Aufruf: bash Tools/editor_neustart.sh   (kein Play; Ausgabe endet mit "EDITOR BEREIT" oder "EDITOR FEHLT")
EXE="G:/Unreal Engine/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe"
PROJ="G:/Game/Ash/Ash.uproject"
cd /g/Game || exit 1
if python Tools/ue_remote.py "import unreal; print('PLAY', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())" --timeout 20 2>&1 | grep -q "PLAY True"; then
  echo "Play läuft, kein Neustart"; exit 1
fi
python Tools/ue_remote.py "import unreal
print('gespeichert', unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))
unreal.SystemLibrary.quit_editor()" --timeout 120 2>&1 | grep -a "gespeichert"
for _ in $(seq 1 30); do tasklist 2>/dev/null | grep -q "UnrealEditor.exe" || break; sleep 5; done
if tasklist 2>/dev/null | grep -q "UnrealEditor.exe"; then echo "Editor beendet sich nicht"; exit 1; fi
powershell -NoProfile -Command "Start-Process -FilePath '$EXE' -ArgumentList '\"G:\Game\Ash\Ash.uproject\"'" >/dev/null
for _ in $(seq 1 60); do
  sleep 10
  if python Tools/ue_remote.py "import unreal; print('PLAY', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())" --timeout 20 2>&1 | grep -q "PLAY"; then echo "EDITOR BEREIT"; exit 0; fi
done
echo "EDITOR FEHLT"; exit 1
