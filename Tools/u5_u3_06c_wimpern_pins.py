# U5 u3 Schritt 6c Wimpern per Pin-Chirurgie (10.11. 00:50, nach Fehlschlag der DSL-Fassung – Schreiber band Aufrufe an fremde Klassen):
# Variable EyelashesComponent (GroomComponent), Funktion UpdateEyelashes aus einzeln gesetzten Knoten:
#   Entry → IsValid(EyelashesComponent) → [Is Not Valid] AddGroomComponent (manuell anhängen) → SetEyelashesComponent → ↓
#                                        → [Is Valid] ───────────────────────────────────────────────────────────→ SetGroomAsset (Eyelashes_S_Sparse K1)
#   → SetBindingAsset (Eyelashes_S_Sparse_Binding K1) → AttachComponentToComponent (an FaceComponent, SnapToTarget).
# Aufruf hinter UseUnbakedScalpSkin im Metahuman-Zweig von Update Customization (bt_dsl.hook_after). Kompilierfehler im Log zählen, 0 nötig.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_06c_wimpern_pins.py" --project Ash --timeout 180
import csv
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
import sys
sys.path.insert(0, "G:/Game/Tools")   # ue_remote führt das Skript im Editor aus; Tools liegt nicht im Pfad
import bt_dsl
import importlib
importlib.reload(bt_dsl)   # der Editor hält das Modul im Speicher; Änderungen sonst erst nach Editor-Neustart (10.11.)

TAG = "ASH-U3-06c"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
VAR = "EyelashesComponent"
zeile = next(r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8")) if r["kopf"] == "Kopf_K1" and r["groom"] == "Wimpern")
GROOM = zeile["asset"]
BINDUNG = GROOM + "_Binding"
for p in (GROOM, BINDUNG):
    if not eal.does_asset_exist(p):
        raise RuntimeError(f"{TAG}: fehlt {p}")
ref = lambda pfad: f"{pfad}.{pfad.rsplit('/', 1)[1]}"

bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
bt_dsl.ensure_vars(bp, [(VAR, unreal.GroomComponent.static_class(), {"category": "Default"})])
print(f"{TAG} Variable {VAR} vorhanden")
graphen = bt_dsl.graphs(bp)
if "UpdateEyelashes" in graphen:
    BT.remove_function_graph(bp, "UpdateEyelashes")      # Rest einer alten Fassung weg, neu aufbauen
g = BT.add_function_graph(bp, "UpdateEyelashes")


def knoten(typ, x, y):
    k = BT.create_node(g, typ, unreal.IntPoint(x, y))
    return k, BT.get_node_infos([k])[0]


def pin(info, *namen, aus=False):
    pins = info.output_pins if aus else info.input_pins
    for n in namen:
        for p in pins:
            if str(p.name).replace(" ", "").lower() == n.replace(" ", "").lower():
                return p
    raise RuntimeError(f"{TAG}: Pin {namen} nicht gefunden; vorhanden {[str(p.name) for p in pins]}")


entry = next(k for k in BT.find_nodes(g, "") if "FunctionEntry" in k.get_name())
e_info = BT.get_node_infos([entry])[0]
e_then = pin(e_info, "then", aus=True)

_, g1 = knoten(f"Variables|Default|Get{VAR}", -300, 100)
k_valid, valid = knoten("Utilities|IsValid", 0, 0)
BT.connect_pins(pin(g1, VAR, aus=True).pin_id, pin(valid, "InputObject", "Object", "Input Object").pin_id)
BT.connect_pins(e_then.pin_id, pin(valid, "execute", "exec").pin_id)

k_add, add = knoten("AddComponent|Rendering|AddGroomComponent", 300, 300)
BT.set_pin_value(pin(add, "bManualAttachment", "ManualAttachment").pin_id, "true")
BT.connect_pins(pin(valid, "IsNotValid", "Is Not Valid", aus=True).pin_id, pin(add, "execute", "exec").pin_id)
k_set, setv = knoten(f"Variables|Default|Set{VAR}", 600, 300)
BT.connect_pins(pin(add, "ReturnValue", aus=True).pin_id, pin(setv, VAR).pin_id)
BT.connect_pins(pin(add, "then", aus=True).pin_id, pin(setv, "execute", "exec").pin_id)

_, g2 = knoten(f"Variables|Default|Get{VAR}", 700, 150)
k_groom, groom = knoten("Class|GroomComponent|SetGroomAsset", 900, 0)
BT.connect_pins(pin(g2, VAR, aus=True).pin_id, pin(groom, "self", "Target").pin_id)
BT.set_pin_value(pin(groom, "GroomAsset", "Asset").pin_id, ref(GROOM))
BT.connect_pins(pin(valid, "IsValid", "Is Valid", aus=True).pin_id, pin(groom, "execute", "exec").pin_id)
BT.connect_pins(pin(setv, "then", aus=True).pin_id, pin(groom, "execute", "exec").pin_id)

_, g3 = knoten(f"Variables|Default|Get{VAR}", 1000, 300)
k_bind, bind = knoten("Groom|SetBindingAsset", 1200, 0)
BT.connect_pins(pin(g3, VAR, aus=True).pin_id, pin(bind, "self", "Target").pin_id)
BT.set_pin_value(pin(bind, "InBinding", "Binding", "BindingAsset").pin_id, ref(BINDUNG))
BT.connect_pins(pin(groom, "then", aus=True).pin_id, pin(bind, "execute", "exec").pin_id)

_, g4 = knoten(f"Variables|Default|Get{VAR}", 1300, 300)
_, gf = knoten("Variables|Default|GetFaceComponent", 1300, 450)
k_att, att = knoten("Transformation|AttachComponentToComponent", 1500, 0)
BT.connect_pins(pin(g4, VAR, aus=True).pin_id, pin(att, "self", "Target").pin_id)
BT.connect_pins(pin(gf, "FaceComponent", aus=True).pin_id, pin(att, "Parent").pin_id)
for r in ("LocationRule", "RotationRule", "ScaleRule"):
    BT.set_pin_value(pin(att, r).pin_id, "SnapToTarget")
BT.connect_pins(pin(bind, "then", aus=True).pin_id, pin(att, "execute", "exec").pin_id)

dsl = str(BT.read_graph_dsl(g))
print(dsl)
for muss in ("IsValid", "AddGroomComponent", f"Set{VAR}", "SetGroomAsset", "SetBindingAsset", "AttachComponentToComponent", "Eyelashes_S_Sparse"):
    if muss not in dsl:
        raise RuntimeError(f"{TAG}: {muss} fehlt in der DSL – NICHT gespeichert, Editor ohne Speichern schließen")
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
if fehler:
    raise RuntimeError(f"{TAG}: Kompilierfehler {fehler} – NICHT gespeichert, Editor ohne Speichern schließen")
print(f"{TAG} UpdateEyelashes kompiliert ohne Fehler")

uc = bt_dsl.graphs(bp)["Update Customization"]
if "UpdateEyelashes" not in str(BT.read_graph_dsl(uc)):
    bt_dsl.hook_after(uc, "UseUnbakedScalpSkin", "CallFunction|UpdateEyelashes", (2200, 800))
d = str(BT.read_graph_dsl(uc))
i = d.find("UpdateEyelashes")
print(d[max(0, i - 160):i + 220])
if i < 0 or d.count("UseUnbakedScalpSkin") != 1:
    raise RuntimeError(f"{TAG}: Aufruf-Kette unerwartet – NICHT gespeichert")
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
if fehler:
    raise RuntimeError(f"{TAG}: Kompilierfehler nach dem Einhängen {fehler} – NICHT gespeichert")
eal.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} gespeichert; schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
