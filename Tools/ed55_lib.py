# ED55 Hilfen: Knoten-Chirurgie fuer SaveGame-Aufrufe -> BFL_AshSicher (per exec/import laden). Play darf nicht laufen.
import re, sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

BFL = "Class|BFLAshSicher|"
NODE = re.compile(r"K2Node_[A-Za-z]+_\d+")


def _pins(info, out=False):
    return {str(p.name): p for p in (info.output_pins if out else info.input_pins)}


def _nodename(pin_id):
    m = NODE.findall(str(pin_id)); return m[-1] if m else ""


def _slot_art(infos, ipins):
    """Quelle des Slot-Namens: ('lit', Wert) oder ('node', type_id) oder ('', '')."""
    p = ipins["SlotName"]
    cs = list(p.connected_pins)
    if cs:
        return "node", str(infos.get(_nodename(cs[0]), ("", ""))[1].type_id) if _nodename(cs[0]) in infos else ""
    return "lit", str(getattr(p, "value", ""))


def kandidaten(g):
    """Liste der SaveGame-Knoten im Graph mit Entscheidung. Rueckgabe: [(node, info, art, erwartet, slotinfo, ok)]"""
    ns = BT.find_nodes(g, ""); infs = BT.get_node_infos(ns)
    byname = {n.get_name(): (n, i) for n, i in zip(ns, infs)}
    out = []
    for n, i in zip(ns, infs):
        t = str(i.type_id)
        if t not in ("SaveGame|SaveGameToSlot", "SaveGame|LoadGameFromSlot", "SaveGame|DeleteGameInSlot", "SaveGame|AsyncSaveGameToSlot"):
            continue
        ip = _pins(i); op = _pins(i, True)
        art, sl = _slot_art(byname, ip)
        slot_txt = sl
        skip = (art == "lit" and sl in ("SAVE_LocalData",)) or ("GetCustomizationSaveSlotName" in sl)
        erw = "SAV_"
        if t.endswith("LoadGameFromSlot"):
            for c in op["ReturnValue"].connected_pins:
                nm = _nodename(c)
                if nm in byname:
                    ct = str(byname[nm][1].type_id)
                    if "CastToSAV_" in ct:
                        erw = ct.split("CastTo")[-1]
                        if erw in ("SAV_Options", "SAV_Customization"): skip = True
                        break
        out.append((n, i, t.split("|")[-1], erw, slot_txt, not skip))
    return out


def ersetze(g, n, i, neu_id, imap, omap, setze=None, selbst=True):
    pos = unreal.IntPoint(int(i.position.x), int(i.position.y)) if hasattr(i, "position") else unreal.IntPoint(0, 0)
    neu = BT.create_node(g, neu_id, pos)
    ni = BT.get_node_infos([neu])[0]
    nin, nout = _pins(ni), _pins(ni, True)
    oin, oout = _pins(i), _pins(i, True)
    for o, nn in imap.items():
        for c in list(oin[o].connected_pins):
            BT.connect_pins(c, nin[nn].pin_id)
        if not list(oin[o].connected_pins):
            v = getattr(oin[o], "value", None)
            if v not in (None, ""):
                BT.set_pin_value(nin[nn].pin_id, str(v))
    for o, nn in omap.items():
        for c in list(oout[o].connected_pins):
            BT.connect_pins(nout[nn].pin_id, c)
    for k, v in (setze or {}).items():
        BT.set_pin_value(nin[k].pin_id, v)
    if selbst and "WorldContextObject" in nin:
        try:
            s = BT.get_node_infos([BT.create_node(g, "Variables|Getareferencetoself", unreal.IntPoint(int(pos.x) - 200, int(pos.y) + 200))])[0]
            BT.connect_pins(next(iter(s.output_pins)).pin_id, nin["WorldContextObject"].pin_id)
        except Exception as e:  # noqa: BLE001
            print("ED55 Self nicht moeglich:", str(e)[:80])
    BT.delete_node(n)
    return neu


def umstellen(g, trocken=True, nur=None):
    """Alle passenden Knoten im Graph ersetzen (trocken: nur auflisten). Rueckgabe: Zeilen."""
    zeilen = []
    for n, i, art, erw, slot, ok in kandidaten(g):
        zeilen.append(f"{g.get_name()}: {art} {n.get_name()} slot={slot[:60]!r} erw={erw} -> {'UM' if ok else 'bleibt'}")
        if nur is not None and n.get_name() not in nur:
            continue
        if trocken or not ok:
            continue
        if art == "SaveGameToSlot":
            ersetze(g, n, i, BFL + "SicherSpeichern", {"execute": "execute", "SaveGameObject": "Spiel", "SlotName": "Slot"}, {"then": "then", "ReturnValue": "Ok"})
        elif art == "AsyncSaveGameToSlot":
            ersetze(g, n, i, BFL + "SicherSpeichern", {"execute": "execute", "SaveGameObject": "Spiel", "SlotName": "Slot"}, {"Completed": "then", "bSuccess": "Ok"})
        elif art == "LoadGameFromSlot":
            ersetze(g, n, i, BFL + "SicherLaden", {"execute": "execute", "SlotName": "Slot"}, {"then": "then", "ReturnValue": "Ergebnis"}, {"Erwartet": erw})
        elif art == "DeleteGameInSlot":
            ersetze(g, n, i, BFL + "SicherLoeschen", {"execute": "execute", "SlotName": "Slot"}, {"then": "then", "ReturnValue": "Ok"}, selbst=False)
    return zeilen
