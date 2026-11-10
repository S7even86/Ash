# U5 u4.3d (10.11. 01:20): Exec-Ketten um AshHeadForOwner schließen. Nach dem Aufräumen (03b, Namensvergleich mit Adress-Anhang) blieb je Graph
# der Aufruf OHNE Exec-Eingang stehen: EventGraph Set First Person View (VariableSet_1).then → ∅, Update Customization UseUnbakedScalpSkin.then → ∅.
# Hier: Vorgänger (then ohne Verbindung) → AshHeadForOwner.execute; AshHeadForOwner.then → Nachfolger prüfen (Message bzw. Attach-Knoten).
# Kompilieren, 0 Fehler, speichern. Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u4_03d_ketten.py" --project Ash --timeout 120
import re
import sys
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
import importlib
importlib.reload(bt_dsl)

TAG = "ASH-U4-03d"
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
gr = bt_dsl.graphs(bp)
nv = lambda c: (re.search(r"(K2Node_\w+?_\d+)", str(c.node)) or [None, None])[1]


def pin(info, name, aus=False):
    return next(p for p in (info.output_pins if aus else info.input_pins) if str(p.name) == name)


def schliessen(gname, vorgaenger_typ, nachfolger_typ):
    g = gr[gname]
    alle = BT.find_nodes(g, "")
    infos = BT.get_node_infos(alle)
    rufe = [(k, i) for k, i in zip(alle, infos) if "AshHeadForOwner" in str(getattr(i, "type_id", ""))]
    if len(rufe) != 1:
        raise RuntimeError(f"{TAG}: {gname}: {len(rufe)} Aufrufe")
    k, info = rufe[0]
    exe, then = pin(info, "execute"), pin(info, "then", True)
    print(f"{TAG} {gname}: {k.get_name()} execute ← {[nv(c) for c in exe.connected_pins]} | then → {[nv(c) for c in then.connected_pins]}")
    if not list(exe.connected_pins):
        # Vorgänger: Knoten des Typs mit freiem then (in der Kette unterbrochen)
        vor = [(kk, i) for kk, i in zip(alle, infos) if str(getattr(i, "type_id", "")).endswith(vorgaenger_typ)
               and any(str(p.name) in ("execute", "exec") and list(p.connected_pins) for p in i.input_pins)
               and not list(pin(i, "then", True).connected_pins)]
        if len(vor) > 1:                                     # Server-Zwilling (SERVER Set ViewMode) hat ebenfalls ein freies then → den Knoten des lokalen Ereignisses nehmen
            vor = [v for v in vor if v[0].get_name() == "K2Node_VariableSet_1"] or vor[:1]
        if len(vor) != 1:
            raise RuntimeError(f"{TAG}: {gname}: Vorgänger {vorgaenger_typ} mit freiem then nicht eindeutig ({len(vor)}: {[kk.get_name() for kk, _ in vor]})")
        BT.connect_pins(pin(vor[0][1], "then", True).pin_id, exe.pin_id)
        print(f"{TAG} {gname}: {vor[0][0].get_name()}.then → {k.get_name()}.execute verbunden")
    if not list(then.connected_pins):
        nach = [(kk, i) for kk, i in zip(alle, infos) if str(getattr(i, "type_id", "")).endswith(nachfolger_typ)
                and not any(list(p.connected_pins) for p in i.input_pins if str(p.name) in ("execute", "exec"))]
        if len(nach) != 1:
            raise RuntimeError(f"{TAG}: {gname}: Nachfolger {nachfolger_typ} ohne Exec-Eingang nicht eindeutig ({len(nach)})")
        BT.connect_pins(then.pin_id, pin(nach[0][1], "execute").pin_id)
        print(f"{TAG} {gname}: {k.get_name()}.then → {nach[0][0].get_name()} verbunden")


schliessen("EventGraph", "SetFirstPersonView", "BPI_PlayerController_ReplicateViewmode")
schliessen("Update Customization", "UseUnbakedScalpSkin", "AttachComponentToComponent")
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
if fehler:
    raise RuntimeError(f"{TAG}: Kompilierfehler {fehler} – NICHT gespeichert")
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} gespeichert; schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
