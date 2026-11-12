# ed36 Punkt 4: BPC_PlayerComponent.ApplyArmorMeshes ruft am Ende LoadPlayerCustomization (Paket-Weg: setzt Haar/Bart aus der Paket-Vorlage BuzzCut/Stubble auf die MetaHuman-Figur).
# Behebung: danach AC_AshFigur.FigurLaden erneut (eigener Code bzw. Standard), ueber die neue Funktion AshFigurNachziehen. Speichert NICHT.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED36-FIX4"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset("/Game/Ash/Core/Components/BPC_PlayerComponent")
ACP = '"/Game/Ash/Characters/Player/Figur/AC_AshFigur.AC_AshFigur_C"'
F = f"""(fn AshFigurNachziehen ()
  (bind ac (Utilities|Casting|CastToAC_AshFigur (Actor|GetComponentByClass (Components|GetOwner) {ACP})))
  (Class|ACAshFigur|FigurLaden :self ac))"""
bt_dsl.ensure_fn(b, "AshFigurNachziehen", [])
BT.compile_blueprint(b, True)
print(TAG, bt_dsl.write_fn(b, "AshFigurNachziehen", [], F, muss=("FigurLaden", "GetComponentByClass")).replace(chr(10), " | "))
g = next(gr for n, gr in bt_dsl.graphs(b).items() if n.replace(" ", "") == "ApplyArmorMeshes")
neu, dsl = bt_dsl.hook_after(g, "LoadPlayerCustomization", "CallFunction|AshFigurNachziehen", pos=(9000, 9000))
BT.compile_blueprint(b)
print(TAG, "Ende ApplyArmorMeshes:", dsl.replace(chr(10), " | ")[-700:])
print(TAG, "status", b.get_editor_property("status"), "ungespeichert")
