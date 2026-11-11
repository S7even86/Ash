# Handtest 2 Punkt 7 (S7even 12.10.: „Fackel nur in den Fackelslot, sonst NICHT in der Aktionsleiste“):
# Platz-Regeln der Schnellleiste von BP_AshPlayerCharacter (ESRPG ContainerSlotSettings, je Platz Positiv-/Negativliste; geprüft von
# CheckContainerSlotForItem beim Hinzufügen, Verschieben und Platz-Suchen): Plätze 0–8 (Tasten 1–9) ohne Fackel, Platz 9 (Lichtplatz,
# Taste F) nur Fackel. Aufruf: ue_remote.py "G:/Game/Tools/hotbar_lichtplatz.py"
import re
import unreal

TAG = "ASH-LICHT"
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
LICHT = ["Weapon_Torch"]   # später Laterne dazu
DT = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items.DT_Items'"
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
L = unreal.SubobjectDataBlueprintFunctionLibrary

bp = unreal.load_asset(PLAYER)
comps = {}
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    o = L.get_object_for_blueprint(L.get_data(h), bp)
    if o is not None:
        comps[o.get_name()] = o
hb, eq = comps["HotbarContainer_GEN_VARIABLE"], comps["EquipmentContainer_GEN_VARIABLE"]
if hb.get_outer() != bp.generated_class():
    raise RuntimeError(f"{TAG}: Schnellleisten-Vorlage gehört nicht BP_AshPlayerCharacter – nichts geändert")
proto = eq.get_editor_property("ContainerSlotSettings")[0]   # Vorlage des ESRPG-Strukturtyps (Python kennt STR_ContainerSlotSettings nicht)
txt = proto.export_text()
key = {k: re.search(rf"({k}_\d+_[0-9A-F]+)=", txt).group(1) for k in ("Name", "Description", "Background", "RestrictionQuery", "RestrictionEnabledItems", "RestrictionDisabledItems")}
# Abfrage "irgendein EasyRPG.Items-Kennzeichen" (haben alle 508 Gegenstände); eine leere Abfrage passt in der Platz-Regel auf nichts
LEER = "(TokenStreamVersion=0,TagDictionary=((TagName=\"EasyRPG.Items\")),QueryTokenStream=(0,1,5,1,1,1,0),UserDescription=\"\",AutoDescription=\" ALL(  ANY( EasyRPG.Items ) )\")"
items = "(" + ",".join(f'(DataTable="{DT}",RowName="{r}")' for r in LICHT) + ")"


def slot(name, enabled, disabled):
    e = proto.copy()
    e.import_text(f'({key["Name"]}=INVTEXT("{name}"),{key["Description"]}="",{key["Background"]}=None,{key["RestrictionQuery"]}={LEER},'
                  f'{key["RestrictionEnabledItems"]}={enabled},{key["RestrictionDisabledItems"]}={disabled})')
    return e


want = [slot(f"Platz {i + 1}", "()", items) for i in range(9)] + [slot("Lichtplatz", items, "()")]
hb.modify()
hb.set_editor_property("ContainerSlotSettings", want)
got = hb.get_editor_property("ContainerSlotSettings")
t0, t9 = got[0].export_text(), got[9].export_text()
ok = len(got) == 10 and "Equipment" not in t0 + t9 and "ANY( EasyRPG.Items )" in t0 + t9 and "Weapon_Torch" in t0.split(key["RestrictionDisabledItems"])[1] and "Weapon_Torch" in t9.split(key["RestrictionEnabledItems"])[1].split(key["RestrictionDisabledItems"])[0]
print(TAG, "Regeln", len(got), "ok" if ok else "FALSCH", "| Platz 1:", t0[-300:], "| Lichtplatz:", t9[-300:])
if not ok:
    raise RuntimeError(f"{TAG} FEHLER Regeln nicht übernommen")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
print(TAG, "gespeichert")
