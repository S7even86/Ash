#!/usr/bin/env bash
# Lager (14.10., Kapitel 2): neue Faustkampf-Quellen auf Datei-Ebene ins Lager kopieren – nie überschreiben (robocopy /XC /XN /XO).
# Pfade bleiben wie im Quellprojekt (/Game/FightAnimations, /Game/Hyper/..., /Game/MocapCMU-InPlace/...), sonst finden die Animationen
# ihr Skelett nicht. Danach: ue_remote.py Tools/lager_kampf_holen.py (Mixamo-FBX) und Tools/lager_faust_karte.py (Karte neu).
L="G:/AshLager/AshLager/Content"
FAP="F:/UnrealAssets/Animations/Fight Animations Pack (5.0)/FAP50/FightAnimations/FightAnimations/Content/FightAnimations"
HY="F:/UnrealAssets/Templates/Hyper/Hyper Combat Framework v2 5.1/Hyper Combat Framework v2 5.1/Content/Hyper/Locomotion/Chars/Mannequin_UE5"
CMU="F:/UnrealAssets/Animations/MocapCMU_InPlaceV2-417/MocapCMU_InPlaceV2-417/MocapCMU_InPlaceV2-417/MocapCMU_InPlaceV2/Content/MocapCMU-InPlace"
kopie() { MSYS_NO_PATHCONV=1 robocopy "$1" "$2" ${3:-/E} /XC /XN /XO /NFL /NDL /NJH /NJS /NP > /dev/null; echo "$(basename "$2"): robocopy $? (1 = kopiert, 0 = schon da, ab 8 Fehler)"; }
kopie "$FAP" "$L/FightAnimations"
for d in Meshes Anims/Locomotion/Fists_Light Anims/Locomotion/HeavyHitReact Anims/Locomotion/Unarmed; do
  kopie "$HY/$d" "$L/Hyper/Locomotion/Chars/Mannequin_UE5/$d"
done
# CMU: nur die Box-/Schlag-Clips (Index cmu-mocap-index-text.txt: 02_05 punch/strike, 13_17/18, 14_01-03, 15_13, 17_10 boxing, 56_03-06 throw punches)
for n in 002_05 013_17 013_18 014_01 014_02 014_03 015_13 017_10 056_03 056_04 056_05 056_06; do
  f=$(find "$CMU" -name "$n.uasset" | head -1)
  rel=$(dirname "${f#$CMU/}")
  mkdir -p "$L/MocapCMU-InPlace/$rel"
  [ -f "$L/MocapCMU-InPlace/$rel/$n.uasset" ] || cp "$f" "$L/MocapCMU-InPlace/$rel/"
done
echo "CMU: $(find "$L/MocapCMU-InPlace" -name '*.uasset' | wc -l) Dateien"
