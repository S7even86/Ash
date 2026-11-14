# ed65 Hilfen (zusaetzlich zu ed64_lib): Aufruf-Knoten per exaktem type_id ersetzen.
def ersetze_exakt(g, typ_alt, typ_neu):
    """Alle Aufruf-Knoten mit type_id == typ_alt in Graph g durch typ_neu ersetzen (execute, self, then und gleichnamige Eingaben uebernommen). Gibt Anzahl zurueck."""
    alle = BT.find_nodes(g, "")
    infos = BT.get_node_infos(alle)
    n = 0
    for k, ai in zip(alle, infos):
        if str(getattr(ai, "type_id", "")) != typ_alt:
            continue
        pos = ai.position
        neu = BT.get_node_infos([BT.create_node(g, typ_neu, unreal.IntPoint(int(pos.x) + 40, int(pos.y) + 40))])[0]
        def pin(info, name, out=False):
            return next((p for p in (info.output_pins if out else info.input_pins) if str(p.name) == name), None)
        for out in (False, True):
            for p in (ai.output_pins if out else ai.input_pins):
                q = pin(neu, str(p.name), out)
                if q is None:
                    continue
                for c in list(p.connected_pins):
                    BT.break_pins(p.pin_id, c)
                    if out:
                        BT.connect_pins(q.pin_id, c)
                    else:
                        BT.connect_pins(c, q.pin_id)
                if not out and not list(p.connected_pins):
                    try:
                        v = str(BT.get_pin_value(p.pin_id))
                        if v not in ("", "None"):
                            BT.set_pin_value(q.pin_id, v)
                    except Exception:
                        pass
        BT.delete_node(k)
        n += 1
    return n
