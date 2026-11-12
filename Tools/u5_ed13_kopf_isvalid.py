# ed13 (12.11.): AshHeadForOwner warf bei jedem Set ViewMode "Accessed None" (Face/Hair/Beard/Eyebrows/Eyelashes Component). Wurzel: diese Variablen
# werden erst in Update Customization / UpdateEyelashes angelegt (Bart/Brauen nur, wenn die Figur sie hat) und sind davor oder dauerhaft leer.
# Fix: Hilfsfunktion AshOwnerNoSee(Comp, FirstPerson) mit IsValid-Wache; AshHeadForOwner ruft sie je Kopfteil. Aufrufer bleiben unveraendert.
# Aufruf: Tools/hm_ue.sh "G:/Game/Tools/u5_ed13_kopf_isvalid.py" 300 1
import unreal
import sys
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
import importlib
importlib.reload(bt_dsl)

TAG = "ASH-ED13"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft - erst beenden")
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
TEILE = ["FaceComponent", "HairComponent", "BeardComponent", "EyebrowsComponent", "EyelashesComponent"]

HELFER = '''(fn AshOwnerNoSee (Comp FirstPerson)
  (Utilities|IsValid Comp
    (:"Is Valid"
      (Rendering|SetOwnerNoSee Comp FirstPerson)
      (Rendering|SetCastHiddenShadow Comp true))
    (:"Is Not Valid")))'''
bt_dsl.write_fn(bp, "AshOwnerNoSee", [("Comp", unreal.PrimitiveComponent.static_class()), ("FirstPerson", "bool")], HELFER, muss=("IsValid", "SetOwnerNoSee"))
CODE = "(fn AshHeadForOwner (FirstPerson)\n" + "".join(f"  (CallFunction|AshOwnerNoSee :Comp (Variables|Default|Get{v}) :FirstPerson FirstPerson)\n" for v in TEILE) + ")"
dsl = bt_dsl.write_fn(bp, "AshHeadForOwner", [("FirstPerson", "bool")], CODE, muss=("AshOwnerNoSee", TEILE[-1]))
if dsl.count("AshOwnerNoSee") != len(TEILE):
    raise RuntimeError(f"{TAG}: {dsl.count('AshOwnerNoSee')} Aufrufe statt {len(TEILE)} - NICHT gespeichert\n{dsl}")
print(dsl)
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} gespeichert; schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
