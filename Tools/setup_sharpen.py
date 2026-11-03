# Werkzeug-Leiter Task 6 (Plan docs/superpowers/plans/2026-10-11-werkzeug-leiter.md): Schärfen am Schleifstein.
#  - DT_StatusEffects.Effect_AshSharpened: +10 % Nahkampfschaden (Damage.Melee% 0,10), lange Laufzeit – beendet wird er von AC_AshSharpen
#  - /Game/Ash/Systems/Combat/AC_AshSharpen (ActorComponent, Logik aus Tools/add_sharpen.mjs) als Bauteil AshSharpen an BP_AshPlayerCharacter
# Reihenfolge: dieses Skript -> node Tools/add_sharpen.mjs -> dieses Skript erneut (Werte). Wiederholbar.
# Aufruf (Ash-Editor offen, kein Play): ue_remote.py "G:/Game/Tools/setup_sharpen.py" --timeout 300
import os
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-SHARPEN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
COMP = "/Game/Ash/Systems/Combat/AC_AshSharpen"
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
EFFECTS_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_StatusEffects.DT_StatusEffects'"

# Effekt
eff = Table("DT_StatusEffects")
row = dict(eff.before["Effect_MagicShield"])
row.update({"Handle": f'(DataTable="{EFFECTS_REF}",RowName="Effect_AshSharpened")',
            "Name": text("Effect_AshSharpened.Name", "Geschärft"),
            "Description": text("Effect_AshSharpened.Desc", "Frisch geschärfte Klinge: +10 % Nahkampfschaden für die nächsten 50 Treffer."),
            "Icon": "/Script/Engine.Texture2D'/Game/Ash/UI/Icons/T_AshIcon_Ash_Build_Grindstone.T_AshIcon_Ash_Build_Grindstone'",
            "EffectClass": "/Script/Engine.BlueprintGeneratedClass'/Game/EasySurvivalRPG/Blueprints/Abilities/StatusEffects/Base/BP_StatusEffect_Base.BP_StatusEffect_Base_C'",
            "EffectAttributes": "()", "Duration": "86400.000000", "MaxStack": "1",   # Basisklasse: nur Werte, kein Schild-Effekt
            "CharacterAttributes": '((GameplayTag=(TagName="EasyRPG.Attributes.DamageSystem.Damage.Melee%"),Value=' + f'{schaden("Effect_AshSharpened", "Damage.Melee%"):.6f}' + '))'})
eff.upsert("Effect_AshSharpened", row)
eff.commit()

# Bauteil
if not eal.does_asset_exist(COMP):
    f = unreal.BlueprintFactory()
    f.set_editor_property("parent_class", unreal.ActorComponent)
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("AC_AshSharpen", "/Game/Ash/Systems/Combat", None, f)
comp_bp = unreal.load_asset(COMP)
eal.save_loaded_asset(comp_bp, only_if_is_dirty=False)
player = unreal.load_asset(PLAYER)
handles = {}
for h in sds.k2_gather_subobject_data_for_blueprint(player):
    o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
    if o is not None:
        handles.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), h)
if "AshSharpen" not in handles:
    root = sds.k2_gather_subobject_data_for_blueprint(player)[0]
    h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=comp_bp.generated_class(), blueprint_context=player))
    if not fail.is_empty():
        raise RuntimeError(f"{TAG}: AshSharpen nicht angehängt ({fail})")
    sds.rename_subobject(h, unreal.Text("AshSharpen"))
    handles["AshSharpen"] = h
tpl = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(handles["AshSharpen"]), player)
try:
    tpl.set_editor_property("HitsPerSharpen", schaden("AC_AshSharpen", "HitsPerSharpen"))
    tpl.set_editor_property("SharpWords", ["Sword", "Axe", "Hatchet", "Knife", "Spear"])
    tpl.set_editor_property("NoSharpWords", ["Club", "Pickaxe", "Hammer", "Mallet"])
    state = "Werte gesetzt"
except Exception:
    state = "Variablen fehlen noch – erst node Tools/add_sharpen.mjs, dann dieses Skript erneut"
unreal.BlueprintEditorLibrary.compile_blueprint(player)
print(f"{TAG} BP_AshPlayerCharacter gespeichert {eal.save_loaded_asset(player, only_if_is_dirty=False)}, {state}")
