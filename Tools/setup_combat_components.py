# Bauteile für Paket 7a (Kampf) anlegen und an die Spielfigur hängen: AC_AshLockOn (Task 4), AC_AshDodge (Task 6).
# Ordner /Game/Ash/Systems/Combat (Spec §3.1 / Plan Task 7). Logik schreiben Tools/add_lockon.mjs bzw. Tools/add_dodge.mjs,
# Werte Tools/setup_combat.py. Mehrfach ausführbar (vorhandene bleiben). Aufruf mit den gewünschten Namen:
#   (AC_AshKampf: Tools/add_kampf.mjs, Kampf 14.10.)
#   Tools/ue_remote.py "G:/Game/Tools/setup_combat_components.py AC_AshLockOn" --timeout 120   (Editor offen, kein Play)
import sys
import unreal

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-COMBATCOMP: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
FOLDER = "/Game/Ash/Systems/Combat"
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
NAMES = {"AC_AshLockOn": "AshLockOn", "AC_AshDodge": "AshDodge", "AC_AshHolster": "AshHolster", "AC_AshKampf": "AshKampf", "AC_AshWerkzeug": "AshWerkzeug", "AC_AshBogen": "AshBogen", "AC_AshKleidung": "AshKleidung", "AC_AshFigur": "AshFigur"}   # Figur 25.10. abends: Tools/add_figur.mjs, Ordner Player/Figur   # Kleidung 25.10.: liegt unter /Game/Ash/Characters/Player/Kleidung (ORDNER)   # Werkzeuge 15.10.: Tools/add_werkzeug.mjs   # Halterungen 13.10.: Tools/add_holster.mjs
ORDNER = {"AC_AshKleidung": "/Game/Ash/Characters/Player/Kleidung", "AC_AshFigur": "/Game/Ash/Characters/Player/Figur"}   # abweichende Ablage je Bauteil
wanted = [a for a in sys.argv[1:] if a in NAMES] or list(NAMES)
for asset in wanted:
    ordner = ORDNER.get(asset, FOLDER)
    path = f"{ordner}/{asset}"
    if not eal.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.ActorComponent)
        tools.create_asset(asset, ordner, None, f)
        print("ASH-COMBATCOMP angelegt", path)
    comp = unreal.load_asset(path)
    unreal.BlueprintEditorLibrary.compile_blueprint(comp)
    comp.modify()
    eal.save_loaded_asset(comp, only_if_is_dirty=False)
    bp = unreal.load_asset(PLAYER)
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    names = [sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h)).get_name().replace("_GEN_VARIABLE", "")
             for h in handles if sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))]
    if NAMES[asset] in names:
        print("ASH-COMBATCOMP schon an der Figur", NAMES[asset])
        continue
    params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=comp.generated_class(), blueprint_context=bp)
    handle, fail = sds.add_new_subobject(params)
    if not sdl.is_handle_valid(handle):
        raise RuntimeError(f"ASH-COMBATCOMP: {NAMES[asset]} nicht angelegt: {fail}")
    sds.rename_subobject(handle, unreal.Text(NAMES[asset]))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    print(f"ASH-COMBATCOMP Bauteil {NAMES[asset]} angehängt, gespeichert:", eal.save_loaded_asset(bp, only_if_is_dirty=False))
