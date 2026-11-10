# U5 u4.3b (10.11. 01:10): Aufräumen nach doppeltem Einhängen von AshHeadForOwner (die DSL-Rücklese des EventGraphs zeigt den Aufruf nicht,
# darum lief das Einhängen zweimal). Ziel je Graph genau ein Aufruf in der Kette: EventGraph Set First Person View → AshHeadForOwner → Message;
# Update Customization UseUnbakedScalpSkin → AshHeadForOwner(Get First Person View) → Folgeknoten. Verwaiste Getter löschen, fremde
# Verbindungen eines verwaisten Getters trennen. Kompilieren, 0 Fehler, speichern. Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u4_03b_aufraeumen.py" --project Ash --timeout 120
import sys
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
import importlib
importlib.reload(bt_dsl)

TAG = "ASH-U4-03b"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
gr = bt_dsl.graphs(bp)


def knoten(g, teil):
    alle = BT.find_nodes(g, "")
    return [(k, info) for k, info in zip(alle, BT.get_node_infos(alle)) if teil in str(getattr(info, "type_id", ""))]


def pin(info, name, aus=False):
    return next(p for p in (info.output_pins if aus else info.input_pins) if str(p.name) == name)


def kette_kuerzen(g, name):
    """Mehrere AshHeadForOwner hintereinander → nur der erste bleibt; sein then übernimmt das Ziel des letzten."""
    rufe = knoten(g, "AshHeadForOwner")
    if len(rufe) <= 1:
        print(f"{TAG} {name}: {len(rufe)} Aufruf, nichts zu kürzen")
        return
    namen = {k.get_name() for k, _ in rufe}
    # erster = der, dessen execute NICHT von einem AshHeadForOwner kommt
    erster = next((k, i) for k, i in rufe if not any(str(c.node).split(".")[-1].rstrip("'") in namen for c in pin(i, "execute").connected_pins))
    letzter = next((k, i) for k, i in rufe if not any(str(c.node).split(".")[-1].rstrip("'") in namen for c in pin(i, "then", True).connected_pins))
    ziel = list(pin(letzter[1], "then", True).connected_pins)
    for k, i in rufe:
        if k.get_name() != erster[0].get_name():
            BT.delete_node(k)
    if ziel:
        BT.connect_pins(pin(erster[1], "then", True).pin_id, ziel[0])
    print(f"{TAG} {name}: {len(rufe) - 1} doppelte Aufrufe gelöscht, Kette geschlossen → {[str(c.node).split('.')[-1][:24] for c in ziel]}")


kette_kuerzen(gr["EventGraph"], "EventGraph")
kette_kuerzen(gr["Update Customization"], "Update Customization")
# verwaiste GetFirstPersonView-Getter in Update Customization (self unverbunden oder Ausgang nicht am AshHeadForOwner)
uc = gr["Update Customization"]
rufe = {k.get_name() for k, _ in knoten(uc, "AshHeadForOwner")}
for k, info in knoten(uc, "GetFirstPersonView"):
    aus = list(pin(info, "First Person View", True).connected_pins)
    selbst = list(pin(info, "self").connected_pins)
    ziele = [str(c.node).split(".")[-1].rstrip("'") for c in aus]
    if not selbst or not any(z in rufe for z in ziele):
        for c in aus:
            BT.break_pins(pin(info, "First Person View", True).pin_id, c)
            print(f"{TAG} Verbindung {k.get_name()} → {str(c.node).split('.')[-1][:30]} getrennt")
        BT.delete_node(k)
        print(f"{TAG} verwaister Getter {k.get_name()} gelöscht")
for name in ("EventGraph", "Update Customization"):
    r = knoten(gr[name], "AshHeadForOwner")
    print(f"{TAG} {name}: {len(r)} Aufruf(e); Bool verbunden: {[len(list(pin(i, 'FirstPerson').connected_pins)) for _, i in r]}")
    if len(r) != 1 or not all(len(list(pin(i, "FirstPerson").connected_pins)) == 1 for _, i in r):
        raise RuntimeError(f"{TAG}: {name} nicht sauber – NICHT gespeichert")
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
if fehler:
    raise RuntimeError(f"{TAG}: Kompilierfehler {fehler} – NICHT gespeichert")
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} gespeichert; schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
