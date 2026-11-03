# Einmalig (03.11., Nachtest Pfosten, S7even: Wooden Beam 3 m ist doppelt zum Pfeiler): löscht ihn aus DT_BuildingObjects, DT_Items und DT_Blueprints.
# Vorher Listen und Kisten neu einspielen (apply_crafting_lists.py, apply_loot.py Ash_Debug_Bauteile_Holz). Klasse und Symbol bleiben (Löschliste an S7even).
# Ablauf wie Tools/ash_tables/kopfband_weg.py. Aufruf: ue_remote.py "G:/Game/Tools/ash_tables/balken3_weg.py" --project Ash --timeout 120
import re
src = open("G:/Game/Tools/ash_tables/kopfband_weg.py", encoding="utf-8").read()
src = src.replace('TAG = "ASH-KOPFBANDWEG"', 'TAG = "ASH-BALKEN3WEG"').replace("_Kopfband_", "_Balken3_")
a, b = src.index("WEG = {"), src.index("for name, zeilen in WEG.items():")
src = src[:a] + '''WEG = {"DT_BuildingObjects": ["Building_Ash_Holz_PillarBeam3"], "DT_Items": ["Ash_Build_PillarBeam3"], "DT_Blueprints": ["Ash_Recipe_Build_PillarBeam3"]}
MUSTER = re.compile(r"(?<!AshIcon_)\\b(Building_Ash_Holz_|Ash_Build_|Ash_Recipe_Build_)PillarBeam3\\b")
''' + src[b:]
exec(src)
