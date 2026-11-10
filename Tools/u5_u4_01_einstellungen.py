# U5 u4.1 (trocken vorbereitet 09.11. nachts, nicht gelaufen): Ich-Sicht-Einstellungen in H:\ASH ablesen und setzen.
#  - Taste für den Sichtwechsel: UMPS IA_ChangeView in IMC_Default (/Game/Ash/Core/Input/Player/) → Soll V (Ash, Entscheidung 02.10.).
#  - Blickfeld: UMPS „Get Camera FOV“ liest das Blickfeld aus dem örtlichen Spielstand (Video-Einstellung); Ash will 90 in der Ich-Sicht.
#    Hier nur ablesen (Standardwert der FollowCamera-Vorlage und der Video-Vorgabe); gesetzt wird mit --setzen (Kamera-Vorlage 90).
#  - SPFP (UMPS-Ich-Sicht-Bauteil): Default Aim FOV ablesen, nichts ändern (Arm-Modell kommt in u4.4 aus).
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u4_01_einstellungen.py [--setzen]" --project Ash --timeout 60
import sys
import unreal

TAG = "ASH-U4-01"
SETZEN = "--setzen" in sys.argv
eal = unreal.EditorAssetLibrary
imc = unreal.load_asset("/Game/Ash/Core/Input/Player/IMC_Default")
ia = unreal.load_asset("/Game/Ash/Core/Input/Player/IA_ChangeView")
mappings = list(imc.default_key_mappings.mappings)        # 5.8: Zuordnungen liegen in default_key_mappings.mappings (10.11.)
tasten = [str(m.key.get_editor_property("key_name")) for m in mappings if m.action == ia]
print(f"{TAG} IMC_Default {len(mappings)} Zuordnungen; IA_ChangeView Tasten: {tasten}")
if SETZEN and "V" not in tasten:
    for m in mappings:
        if m.action == ia:
            imc.unmap_key(ia, m.key)
    imc.map_key(ia, unreal.Key(key_name="V"))
    eal.save_loaded_asset(imc, only_if_is_dirty=False)
    jetzt = [str(m.key.get_editor_property("key_name")) for m in imc.default_key_mappings.mappings if m.action == ia]
    print(f"{TAG} IA_ChangeView → V gesetzt ({jetzt}), IMC_Default gespeichert")

bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    o = lib.get_object(d)
    if o and str(lib.get_variable_name(d)) == "FollowCamera":
        print(f"{TAG} FollowCamera-Vorlage FOV {o.get_editor_property('field_of_view')}")
        if SETZEN and abs(o.get_editor_property("field_of_view") - 90.0) > 0.01:
            o.set_editor_property("field_of_view", 90.0)
            unreal.BlueprintEditorLibrary.compile_blueprint(bp)
            eal.save_loaded_asset(bp, only_if_is_dirty=False)
            print(f"{TAG} FollowCamera FOV → 90 (Hinweis: UMPS „Get Camera FOV“ überblendet zur Video-Vorgabe; Standardwert dort in u4 prüfen)")
    if o and "SPFP" in o.get_class().get_name():
        print(f"{TAG} SPFP-Bauteil {lib.get_variable_name(d)}: Default Aim FOV {o.get_editor_property('Default Aim FOV')}, Aim FOV Percentage {o.get_editor_property('Aim FOV Percentage')}")
print(f"{TAG} schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
