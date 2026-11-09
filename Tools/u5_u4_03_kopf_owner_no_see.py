# U5 u4.3 (trocken vorbereitet 09.11. nachts, nicht gelaufen): Kopf und Haare in der Ich-Sicht nur für den Besitzer aus, Schatten bleibt.
# UMPS (Set ViewMode) schaltet Brauen/Bart/Haar/Head(Rüstung)/Rucksack per Render In Main Pass – die Gesichts-Komponente nicht (Kamera säße im
# Gesicht). Ash (Plan u4, S7even 09.11.: Kopf nicht verkleinern, Owner No See + Cast Hidden Shadow): Funktion AshHeadForOwner(FirstPerson) in
# ThirdPersonCharacter: FaceComponent, HairComponent, BeardComponent, EyebrowsComponent (+ EyelashesComponent, sobald 6c steht) → SetOwnerNoSee,
# SetCastHiddenShadow true. Aufrufe: 1) in Set ViewMode hinter „Set First Person View“ mit dem Ereignis-Wert, 2) in Update Customization hinter
# UseUnbakedScalpSkin mit Get First Person View (neu angelegte Kopfteile). UMPS-Schleife bleibt unverändert (kein Umbau).
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u4_03_kopf_owner_no_see.py" --project Ash --timeout 120
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
import sys
sys.path.insert(0, "G:/Game/Tools")   # ue_remote führt das Skript im Editor aus; Tools liegt nicht im Pfad
import bt_dsl

TAG = "ASH-U4-03"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
cdo = unreal.get_default_object(bp.generated_class())
TEILE = ["FaceComponent", "HairComponent", "BeardComponent", "EyebrowsComponent"]
try:
    cdo.get_editor_property("EyelashesComponent")
    TEILE.append("EyelashesComponent")
except Exception:  # noqa: BLE001
    print(f"{TAG} Hinweis: EyelashesComponent fehlt (6c offen), Wimpern nicht dabei")


def zeile(var):
    return (f"  (Rendering|SetOwnerNoSee (Variables|Default|Get{var}) FirstPerson)\n"
            f"  (Rendering|SetCastHiddenShadow (Variables|Default|Get{var}) true)\n")


CODE = "(fn AshHeadForOwner (FirstPerson)\n  ; Ich-Sicht (u4.3): Kopfteile nur fuer den Besitzer aus, Schatten bleibt (Owner No See + Cast Hidden Shadow)\n" + "".join(zeile(v) for v in TEILE) + ")"
dsl = bt_dsl.write_fn(bp, "AshHeadForOwner", [("FirstPerson", "bool")], CODE, muss=("SetOwnerNoSee", "SetCastHiddenShadow", TEILE[-1]))
if dsl.count("SetOwnerNoSee") != len(TEILE):
    raise RuntimeError(f"{TAG}: {dsl.count('SetOwnerNoSee')} statt {len(TEILE)} SetOwnerNoSee – NICHT gespeichert\n{dsl}")
print(dsl)

graphen = bt_dsl.graphs(bp)
# 1) Set ViewMode: hinter Set First Person View, Argument = Ereignis-Pin „First Person“ (Pin-Wert nach dem Einhängen verbinden)
eg = graphen["EventGraph"]
if "AshHeadForOwner" not in str(BT.read_graph_dsl(eg)):
    neu, dsl_eg = bt_dsl.hook_after(eg, "SetFirstPersonView", "CallFunction|AshHeadForOwner", (900, 2400))
    # Bool-Eingang mit dem Ereignis-Ausgang „First Person“ verbinden: Quelle = Pin, der auch den Set-First-Person-View-Knoten speist
    sfpv = [k for k in BT.find_nodes(eg, "SetFirstPersonView") if any(len(list(p.connected_pins)) for p in BT.get_node_infos([k])[0].input_pins if str(p.name) in ("execute", "exec"))][0]
    quelle = next(p for p in BT.get_node_infos([sfpv])[0].input_pins if str(p.name).replace(" ", "") in ("FirstPersonView", "NewFirstPersonView", "FirstPerson", "InFirstPerson", "Value"))
    bool_pin = next(p for p in neu.input_pins if str(p.name) == "FirstPerson")
    BT.connect_pins(list(quelle.connected_pins)[0], bool_pin.pin_id)
    print(f"{TAG} Aufruf in Set ViewMode eingehängt")
# 2) Update Customization: hinter UseUnbakedScalpSkin mit Get First Person View
uc = graphen["Update Customization"]
if "AshHeadForOwner" not in str(BT.read_graph_dsl(uc)):
    neu, _ = bt_dsl.hook_after(uc, "UseUnbakedScalpSkin", "CallFunction|AshHeadForOwner", (2200, 1000))
    getter = BT.get_node_infos([BT.create_node(uc, "Class|BPCPlayerComponent|GetFirstPersonView", unreal.IntPoint(1900, 1100))])[0]
    komp = BT.get_node_infos([BT.create_node(uc, "Variables|Default|GetBP_PlayerComponent", unreal.IntPoint(1700, 1100))])[0]
    BT.connect_pins(next(p for p in komp.output_pins if str(p.name) != "self").pin_id, next(p for p in getter.input_pins if str(p.name) in ("self", "Target")).pin_id)
    BT.connect_pins(next(p for p in getter.output_pins if str(p.name) != "self").pin_id, next(p for p in neu.input_pins if str(p.name) == "FirstPerson").pin_id)
    print(f"{TAG} Aufruf in Update Customization eingehängt")
for name in ("EventGraph", "Update Customization"):
    d = str(BT.read_graph_dsl(graphen[name]))
    i = d.find("AshHeadForOwner")
    print(f"{TAG} {name}: …{d[max(0, i - 160):i + 160]}…")
    if i < 0:
        raise RuntimeError(f"{TAG}: Aufruf in {name} fehlt – NICHT gespeichert")
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
if fehler:
    raise RuntimeError(f"{TAG}: Kompilierfehler {fehler} – NICHT gespeichert, Editor ohne Speichern schließen")
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} gespeichert (danach ABP_SPFP_Manny_FirstPerson neu kompilieren); schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
