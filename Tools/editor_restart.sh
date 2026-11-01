#!/usr/bin/env bash
# Startet den Ash-Editor nach einem Absturz von selbst neu (S7even 08.10.: „Falls ein Absturz kommt, starte das Projekt von selbst wieder“).
# Ablauf: wartet, bis kein UnrealEditor.exe mehr läuft (höchstens 3 min), schließt den Absturz-Melder, löscht die Autosaves
# (sonst fragt der Editor „Restore Packages“ – wir stellen nie wieder her), startet den Editor, wartet bis Python Remote Execution
# antwortet (höchstens 8 min) und prüft, dass L_AshTests_V2 offen ist (sonst wird sie geladen). Exit 0 = Editor steht, 1 = Fehler.
# Aufruf (Git Bash, Repo-Wurzel):  bash Tools/editor_restart.sh [Kartenname, Standard L_AshTests_V2]
MAP="${1:-L_AshTests_V2}"
ENGINE="G:/Unreal Engine/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe"
PROJECT="G:/Game/Ash/Ash.uproject"
log(){ echo "ASH-RESTART $(date '+%H:%M:%S') $*"; }

for _ in $(seq 1 36); do
  if tasklist 2>/dev/null | grep -qi "UnrealEditor.exe"; then
    # Läuft noch ein Ash-Editor, der antwortet? Dann nichts tun.
    if timeout 20 python G:/Game/Tools/ue_remote.py "import unreal; print('ASH-PING')" --project Ash 2>/dev/null | grep -q ASH-PING; then
      log "Editor läuft und antwortet – kein Neustart nötig"; exit 0
    fi
    log "UnrealEditor.exe läuft noch (beendet sich wohl gerade) – warte"; sleep 5
  else
    break
  fi
done
taskkill //IM CrashReportClientEditor.exe //F >/dev/null 2>&1 && log "Absturz-Melder geschlossen"
if [ -d G:/Game/Ash/Saved/Autosaves ]; then
  rm -rf G:/Game/Ash/Saved/Autosaves/* && log "Autosaves geleert (kein Restore-Dialog)"
fi
log "starte Editor: $PROJECT"
cmd //c start "" "$(cygpath -w "$ENGINE")" "$(cygpath -w "$PROJECT")"
for i in $(seq 1 96); do
  sleep 5
  if timeout 20 python G:/Game/Tools/ue_remote.py "import unreal; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); print('ASH-UP', w.get_name())" --project Ash 2>/dev/null | grep -q ASH-UP; then
    current=$(timeout 20 python G:/Game/Tools/ue_remote.py "import unreal; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); print('ASH-MAP', w.get_name())" --project Ash 2>/dev/null | grep ASH-MAP | awk '{print $2}')
    log "Editor antwortet, Karte: $current"
    if [ "$current" != "$MAP" ]; then
      log "lade $MAP"
      timeout 300 python G:/Game/Tools/ue_remote.py "import unreal; unreal.EditorLoadingAndSavingUtils.load_map('/Game/Ash/Dev/Maps/$MAP'); print('ASH-LOADED')" --project Ash --timeout 300 2>/dev/null | grep -q ASH-LOADED || { log "Karte $MAP konnte nicht geladen werden"; exit 1; }
    fi
    log "bereit"; exit 0
  fi
  [ $((i % 6)) -eq 0 ] && log "warte auf den Editor ($((i*5)) s)"
done
log "Editor antwortet nach 8 min nicht"; exit 1
