"""Metall als Untergrund (S7even 15.10.: „Metallplate kein anderes Fußgeräusch“ -> „mach weiter mit Metall“).
1. sechs Metall-Schritte aus n00dFootsteps (GitHub, MIT, im Lager unter Vendor/n00dFootsteps) liegen in Ash unter
   Vendor/n00dFootsteps/Audio/Footsteps (Datei-Kopie vorher) -> Ton-Datei SC_AshSchritt_Metall (Zufall aus allen sechs),
2. Physik-Material PM_AshMetall mit SurfaceType6 („Metal“, DefaultEngine.ini) in /Game/Ash/Systems/Physik,
3. ESRPG-Tabelle DT_FootstepPresets: in jeder Zeile und Gangart Untergrund „Metal“ -> SC_AshSchritt_Metall (Sicherung der Tabelle
   vorher in Saved/DT_FootstepPresets_vor_metall.csv; Eintrag in docs/esrpg-changes.md).
Zusätzlich nötig (15.10., Handtest): BP_FootstepComponent → NamedSurfaceTypes um "Metal": SurfaceType6 ergänzen (ESRPG sucht über den
Namen) – vor einem Editor-Neustart nur über ObjectTools set_properties möglich (siehe docs/esrpg-changes.md).
Wiederholbar. Aufruf: ue_remote.py "G:/Game/Tools/metall_untergrund.py" --project Ash   (kein Play)"""
import csv
import io
import os
import unreal

ORDNER = "/Game/Ash/Systems/Physik"
WELLEN = "/Game/Vendor/n00dFootsteps/Audio/Footsteps"
CUE, PM = f"{ORDNER}/SC_AshSchritt_Metall", f"{ORDNER}/PM_AshMetall"
TAG = "ASH-METALL"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
ar = unreal.AssetRegistryHelpers.get_asset_registry()
ar.scan_paths_synchronous([WELLEN], True)
wellen = [unreal.load_asset(f"{WELLEN}/A_Footsteps_Metal_{i}") for i in range(1, 7)]
if not all(wellen):
    raise RuntimeError(f"{TAG}: Metall-Töne fehlen in {WELLEN}")
# 1. Ton-Datei mit Zufallswahl
if not eal.does_asset_exist(CUE):
    f = unreal.SoundCueFactoryNew()
    try:
        f.set_editor_property("initial_sound_waves", wellen)   # mehrere Wellen -> Zufalls-Knoten
    except Exception:
        f.set_editor_property("initial_sound_wave", wellen[0])
        print(TAG, "nur eine Welle möglich")
    at.create_asset("SC_AshSchritt_Metall", ORDNER, unreal.SoundCue, f)
cue = unreal.load_asset(CUE)
eal.save_loaded_asset(cue, only_if_is_dirty=False)
# 2. Physik-Material
if not eal.does_asset_exist(PM):
    at.create_asset("PM_AshMetall", ORDNER, unreal.PhysicalMaterial, unreal.PhysicalMaterialFactoryNew())
pm = unreal.load_asset(PM)
# Typ 6 hat erst nach Editor-Neustart den Namen „Metal“ (DefaultEngine.ini); vorher kennt Python ihn nicht -> gesetzt über die
# Editor-Schnittstelle (ObjectTools set_properties {"SurfaceType":"SurfaceType6"}); hier nur nach dem Neustart.
if hasattr(unreal.PhysicalSurface, "SURFACE_TYPE6"):
    pm.set_editor_property("surface_type", unreal.PhysicalSurface.SURFACE_TYPE6)
pm.modify()
eal.save_loaded_asset(pm, only_if_is_dirty=False)
# 3. Schritt-Tabelle
dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_FootstepPresets")
text = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
sicher = unreal.Paths.project_saved_dir() + "DT_FootstepPresets_vor_metall.csv"
if not os.path.exists(sicher):
    open(sicher, "w", encoding="utf-8", newline="").write(text)
rows = list(csv.reader(io.StringIO(text)))
eintrag = f'("Metal", (SurfaceType=SurfaceType6,Sound="/Script/Engine.SoundCue\'{CUE}.SC_AshSchritt_Metall\'"))'
n = 0
for r in rows[1:]:
    if "SurfaceType6" in r[6]:
        continue
    neu = r[6].replace('\'"))),SurfaceEffectData=', '\'")),' + eintrag + '),SurfaceEffectData=')
    n += neu.count("SurfaceType6")
    r[6] = neu
out = io.StringIO()
csv.writer(out, lineterminator=chr(10)).writerows(rows)
unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
eal.save_loaded_asset(dt, only_if_is_dirty=False)
check = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt).count("SurfaceType6")
print(TAG, "Wellen 6, Ton", cue.get_name(), "Dauer", round(cue.get_editor_property("duration"), 2), "PM", pm.get_name(),
      "Tabelle: Metall-Einträge neu", n, "gesamt", check, "Zeilen", len(rows) - 1)
