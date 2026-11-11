#!/usr/bin/env bash
# Kapitel Bauen (Plan 2026-10-27-bauteile-house-forge, Aufgabe 2): House-Forge-Bauteile Primitiv/Holz/Stein samt Materialien und Texturen
# vom Lager nach Ash. Gleiche Pfade, /XC /XN /XO: nichts wird überschrieben (die 18 Viking-Dateien vom Essen-Umzug bleiben).
# Ash darf offen sein (nur neue Dateien, wie im Essen-Umzug); das Lager muss zu sein. Aufruf: bash Tools/lager_hausteile_kopie.sh
set -e
L="G:/AshLager/AshLager/Content/Vendor/HouseForge_01"; A="G:/Game/Ash/Content/Vendor/HouseForge_01"
export MSYS_NO_PATHCONV=1
for d in Meshes/Primitive Meshes/Wood Meshes/Stone Materials/Primitive Materials/Wood Materials/Stone Textures/Primitive Textures/Wood Textures/Stone Textures/Misc; do
  robocopy "$L/$d" "$A/$d" /E /XC /XN /XO /NJH /NJS /NDL /NFL /NP > /dev/null || [ $? -lt 8 ]
done
robocopy "$L/Materials" "$A/Materials" MM_SolidBase.uasset /XC /XN /XO /NJH /NJS /NFL /NP > /dev/null || [ $? -lt 8 ]
find "$A" -path "*/Viking_Village_Props" -prune -o -name "*.uasset" -print | wc -l
