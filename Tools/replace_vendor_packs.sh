#!/usr/bin/env bash
# Ersetzt kaputte Vendor-Packs in Ash durch die frisch aus Fab geholten und im Lager am Stück einsortierten (04.10.).
# Ash UND Lager müssen geschlossen sein. Alte Ash-Fassung wandert nach Ash/Saved/VendorBackup/2026-10-04/kaputt/<Pack>.
# Übernommen werden nur die Unterordner, die Ash schon hatte; keine Karten (*.umap, *_BuiltData).
# Aufruf (Git Bash): Tools/replace_vendor_packs.sh Pack1 [Pack2 ...]
set -e
LAGER=/g/AshLager/AshLager/Content/Vendor
ASH=/g/Game/Ash/Content/Vendor
BAK=/g/Game/Ash/Saved/VendorBackup/2026-10-04/kaputt
if tasklist | grep -qi "UnrealEditor.exe"; then echo "ABBRUCH: Unreal läuft noch"; exit 2; fi
mkdir -p "$BAK"
for p in "$@"; do
  [ -d "$LAGER/$p" ] || { echo "ABBRUCH: $LAGER/$p fehlt"; exit 2; }
  subs=$(ls "$ASH/$p")
  [ -d "$BAK/$p" ] && { echo "ABBRUCH: Sicherung $BAK/$p gibt es schon"; exit 2; }
  mv "$ASH/$p" "$BAK/$p"
  mkdir -p "$ASH/$p"
  for s in $subs; do
    [ -d "$LAGER/$p/$s" ] || { echo "WARNUNG: $p/$s fehlt im Lager"; continue; }
    robocopy "$(cygpath -w "$LAGER/$p/$s")" "$(cygpath -w "$ASH/$p/$s")" /E /XF *.umap *_BuiltData.uasset /NFL /NDL /NJH /NJS /NP >/dev/null || [ $? -lt 8 ]
  done
  echo "$p: vorher $(find "$BAK/$p" -name '*.uasset' | wc -l), jetzt $(find "$ASH/$p" -name '*.uasset' | wc -l) Assets"
done
