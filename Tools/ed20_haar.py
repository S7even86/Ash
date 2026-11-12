# ed20 (12.11.): BP_CharacterView - Vorschau-Grooms uebernehmen die Material-Instanzen (Haarfarbe) der Spielfigur.
# Ursache: Die Vorschau-Grooms tragen die Konstant-Materialien des Groom-Assets (hairMelanin 0.85/0.495 = blond/braun), die Spielfigur hat dynamische Instanzen (hairMelanin 1.0 = dunkel).
# Zuordnung ueber das Groom-Asset (gleiches Asset = gleiche Rolle). Aufruf: hm_ue.sh "G:/Game/Tools/ed20_haar.py bauen|speichern"   (Play darf nicht laufen)
import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

TAG = "ED20-HAAR"
MODUS = sys.argv[1] if len(sys.argv) > 1 else "bauen"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
PFAD = "/Game/Ash/Core/Others/BP_CharacterView"
bp = unreal.load_asset(PFAD)


def block(v):
    return (f"  (bind _d{v} (Utilities|Casting|CastToGroomComponent (Variables|Default|Get{v}Component)))\n"
            f"  (for _s{v} (Actor|GetComponentsByClass (Game|GetPlayerCharacter 0) \"/Script/HairStrandsCore.GroomComponent\")\n"
            f"    (bind _g{v} (Utilities|Casting|CastToGroomComponent _s{v}))\n"
            f"    (if (== (Class|GroomComponent|GetGroomAsset _g{v}) (Class|GroomComponent|GetGroomAsset _d{v}))\n"
            f"      (for _i{v} (range 3)\n"
            f"        (Rendering|Material|SetMaterial _d{v} _i{v} (Rendering|Material|GetMaterial _g{v} _i{v})))))\n")


if MODUS == "bauen":
    code = "(fn GroomMaterialAusFigur ()\n" + "".join(block(v) for v in ("Hair", "Beard", "Eyebrows")) + ")"
    print(TAG, bt_dsl.write_fn(bp, "GroomMaterialAusFigur", (), code, muss=("SetMaterial", "GetMaterial", "GetComponentsByClass")))
    g = BT.get_graph(bp, "Load Customization")
    if "GroomMaterialAusFigur" not in str(BT.read_graph_dsl(g)):
        alle = BT.find_nodes(g, "")
        kn = [k for k, i in zip(alle, BT.get_node_infos(alle)) if "GroomLodFrei" in str(getattr(i, "type_id", ""))]
        assert len(kn) == 1, len(kn)
        then = next(p for p in BT.get_node_infos(kn)[0].output_pins if str(p.name) == "then")
        assert len(list(then.connected_pins)) == 0
        neu = BT.get_node_infos([BT.create_node(g, "CallFunction|GroomMaterialAusFigur", unreal.IntPoint(4400, 600))])[0]
        BT.connect_pins(then.pin_id, next(p for p in neu.input_pins if str(p.name) in ("execute", "exec")).pin_id)
        print(TAG, "eingehaengt", "GroomMaterialAusFigur" in str(BT.read_graph_dsl(g)))
    BT.compile_blueprint(bp)
    print(TAG, "Fehler", bt_dsl.compile_errors("BP_CharacterView")[0][-3:])
if MODUS == "speichern":
    print(TAG, "gespeichert", unreal.EditorAssetLibrary.save_asset(PFAD, only_if_is_dirty=False))
