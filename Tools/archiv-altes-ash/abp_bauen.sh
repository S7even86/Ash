#!/usr/bin/env bash
# Baut ABP_AshFigur über bewegung_abp.mjs <schritt> und speichert NUR bei Erfolg (14.10.: gescheiterte DSL-Schritte hinterließen
# leere Funktionen, die danach gespeichert wurden). Figur-Blueprint vorher NICHT kompilieren (veralteter Kamera-Baustein -> DSL scheitert).
# Aufruf: Tools/abp_bauen.sh gasp_abp
set -o pipefail
cd /g/Game
out=$(MSYS_NO_PATHCONV=1 timeout 600 node Tools/bewegung_abp.mjs "$@" 2>&1) || { echo "$out" | grep -a "Error" | head -3 | cut -c1-250; echo "ABP-BAU FEHLGESCHLAGEN – nicht gespeichert (Editor neu starten, Nicht speichern)"; exit 1; }
echo "$out" | grep -a "ASH-BEW" | cut -c1-200
# Speichern nur, wenn der Blueprint fehlerfrei kompiliert ist (Abschlussprüfung 14.10., Fund 6)
cat > Ash/Saved/abp_save.py <<'PY'
import unreal
a = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur")
unreal.BlueprintEditorLibrary.compile_blueprint(a)
st = a.get_editor_property("status")
if st == unreal.BlueprintStatus.BS_ERROR:
    unreal.log_warning("[SAVE] NEIN – Kompilierfehler, nicht gespeichert")
else:
    unreal.log_warning("[SAVE] %s (%s)" % (unreal.EditorAssetLibrary.save_loaded_asset(a, only_if_is_dirty=False), st))
PY
erg=$("/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" Tools/ue_remote.py "G:/Game/Ash/Saved/abp_save.py" --project Ash 2>&1 | grep -a "\[SAVE\]")
echo "$erg"
echo "$erg" | grep -q "\[SAVE\] True" || exit 1
