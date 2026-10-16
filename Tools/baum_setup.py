"""Bäume fällen (Plan docs/superpowers/plans/2026-10-16-baeume-faellen.md), Python-Schritte im Ash-Editor (kein Play).
Aufruf: ue_remote.py "G:/Game/Tools/baum_setup.py <teil>" --project Ash
Teile: lesen (nur lesen: Vorgabewerte von BP_Tree_Base, BP_AshTree_Oak und dem Test-Baum Ash_Test_Eiche, Beute-Zeilen Ash_Tree_Oak_*, Boden-Gegenstand BP_Item)
Folgeteile (später): basis, werte, speichern.
Signaturen/Abläufe der ESRPG-Klasse: .superpowers/sdd/2026-10-16-baeume-faellen/esrpg-baum.md"""
import json
import sys
import unreal
sys.stdout.reconfigure(encoding="utf-8")
TAG = "ASH-BAUM"
PART = sys.argv[1] if len(sys.argv) > 1 else "lesen"
ESRPG = "/Game/EasySurvivalRPG/Blueprints/"
TREE_VARS = ["DefaultMesh", "CuttedMesh", "Durability", "MaxDurability", "Destructed", "FullyDestructed", "SpawnedFromInstance", "CanRespawn", "RespawnTime",
             "HitLootHandle", "DestructLootHandle", "DestructTopLootHandle", "FullDestructLootHandle", "HitLootSocketName", "InstancedComponentClass", "SaveID", "Experience"]


def pie():
    return unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor()


def werte(obj, namen, vorsatz):
    for n in namen:
        try:
            v = obj.get_editor_property(n)
            v = v.row_name if isinstance(v, unreal.DataTableRowHandle) else v
        except Exception as e:
            v = f"FEHLER {e}"
        print(f"{TAG} {vorsatz}{n} = {v}")


def teil_lesen():
    for pfad in (ESRPG + "InteractionObjects/Trees/BP_Tree_Base", "/Game/Ash/Items/Resources/BP_AshTree_Oak"):
        print(f"{TAG} --- {pfad.split('/')[-1]} (Vorgabe)")
        werte(unreal.get_default_object(unreal.load_asset(pfad).generated_class()), TREE_VARS, "")
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if a.get_actor_label() == "Ash_Test_Eiche":
            print(f"{TAG} --- Ash_Test_Eiche ({a.get_class().get_name()}) bei {a.get_actor_location()}")
            werte(a, TREE_VARS, "")
            print(f"{TAG} Bauteile: {[c.get_name() for c in a.get_components_by_class(unreal.ActorComponent)]}")
    dt = unreal.load_asset(ESRPG + "DataTables/DT_LootLists")
    for r in json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt)):
        if r["Name"].startswith("Ash_Tree_Oak"):
            print(f"{TAG} Beute {r['Name']}: " + ", ".join(f"{i['ItemHandle']['RowName']} {i['LootChance']:g}x {i['MinAmount']}-{i['MaxAmount']}" for i in r["LootItems"]))
    werte(unreal.get_default_object(unreal.load_asset(ESRPG + "InteractionObjects/Items/BP_Item").generated_class()),
          ["Amount", "SimulatePhysics", "DestroyTime", "CanDecay", "DecayTickTime"], "BP_Item.")


if pie():
    raise RuntimeError(f"{TAG}: Play läuft")
if PART == "lesen":
    teil_lesen()
else:
    raise RuntimeError(f"{TAG}: unbekannter Teil {PART}")
