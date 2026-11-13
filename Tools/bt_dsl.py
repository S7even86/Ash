# Hilfsmodul (U5, 09.11. nachts, trocken): Funktionen und Variablen per Blueprint-Werkzeug (BT) anlegen und per DSL schreiben – Ersatz für
# writeFn/ensureFn/ensureVars aus den mjs-Skripten (add_figur.mjs, add_first_person.mjs), damit alles über Tools/ue_remote.py läuft.
# Lehren U5 u3 (09.11.): Make-Struct-Argumente positional in Pin-Reihenfolge, benannte Pins (:Name) werden still verworfen; Klassen-Vorsilben
# (Class|X|Fn) ignoriert der Schreiber und bindet gleichnamige Funktionen an fremde Klassen (Ziel-Pin leer → Kompilierfehler); Rückgaben von
# Add-Component-Knoten verwirft er. Darum: nach jedem Schreiben zurücklesen UND kompilieren UND Kompilierfehler im Log zählen (compile_errors).
# Klassen für Variablen/Parameter als UClass übergeben (unreal.X.static_class()), nicht als Python-Typ.
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

LOG = "H:/ASH/Saved/Logs/Ash.log"


def graphs(bp):
    return {g.get_name(): g for g in BT.list_graphs(bp)}


def ensure_fn(bp, name, params=()):
    """params: (Name, Typ, Richtung, Container) – Typ: 'bool'/'int'/'float'/'string'/'name' | UClass | UScriptStruct; Richtung 'in'/'out'."""
    g = graphs(bp).get(name)
    vorhanden = set()
    if g is not None:                      # bestehender Graph: nur fehlende Parameter nachziehen (nach einem Abbruch fehlten sie, 10.11.)
        for k in BT.find_nodes(g, ""):
            if "FunctionEntry" in k.get_name() or "FunctionResult" in k.get_name():
                i = BT.get_node_infos([k])[0]
                vorhanden |= {str(p.name) for p in list(i.output_pins) + list(i.input_pins)}
    else:
        g = BT.add_function_graph(bp, name)
    for p in params:
        if p[0] in vorhanden:
            continue
        pn, pt = p[0], p[1]
        inp = (p[2] if len(p) > 2 else "in") != "out"
        cont = p[3] if len(p) > 3 else None
        if isinstance(cont, str):                                       # Toolset-Enum statt Text (10.11.)
            from editor_toolset.toolsets.blueprint import ContainerType as CT
            cont = getattr(CT, cont)
        if isinstance(pt, str):
            BT.add_function_param(g, pn, pt, inp, cont)
        elif isinstance(pt, unreal.Class):
            BT.add_object_function_param(g, pn, pt, inp, cont)
        else:
            BT.add_struct_function_param(g, pn, pt, inp, cont)
    return g


def compile_errors(bp_name, vorher=0):
    """Kompilierfehler-Zeilen des Blueprints im Editor-Log, ab Index vorher."""
    import glob, os
    neu = max(glob.glob(os.path.dirname(LOG) + "/Ash*.log"), key=os.path.getmtime)   # Ash.log oder Ash_2.log (zweiter Editor), je nachdem welches juenger ist
    with open(neu, encoding="utf-8", errors="ignore") as h:
        zeilen = [z.strip()[:240] for z in h if "LogBlueprint: Error" in z and bp_name in z]
    return zeilen[vorher:], len(zeilen)


def write_fn(bp, name, params, code, muss=()):
    """Funktion neu schreiben (bestehende Knoten außer Ein-/Ausgang löschen), zurücklesen, kompilieren, Fehler zählen. Bricht bei Fehlern ab."""
    g = ensure_fn(bp, name, params)
    for k in BT.find_nodes(g, ""):
        if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name():
            BT.delete_node(k)
    _, n0 = compile_errors(bp.get_name())
    BT.write_graph_dsl(g, code)
    dsl = str(BT.read_graph_dsl(g))
    fehlt = [m for m in muss if m not in dsl]
    BT.compile_blueprint(bp)
    fehler, _ = compile_errors(bp.get_name(), n0)
    if fehlt or fehler:
        raise RuntimeError(f"bt_dsl: {bp.get_name()}.{name} – fehlt {fehlt}, Kompilierfehler {fehler} – NICHT speichern, Editor ohne Speichern schließen\n{dsl}")
    return dsl


def ensure_vars(bp, vars_):
    """vars_: (Name, Typ, {'container': 'ARRAY', 'category': …, 'rep': …}) – Typ wie bei ensure_fn."""
    cdo = unreal.get_default_object(bp.generated_class())
    for v in vars_:
        name, typ = v[0], v[1]
        opt = v[2] if len(v) > 2 else {}
        try:
            cdo.get_editor_property(name)
            vorhanden = True
        except Exception:  # noqa: BLE001
            vorhanden = False
        if not vorhanden:
            cont = opt.get("container")
            if isinstance(cont, str):                                   # Toolset erwartet sein eigenes Enum (10.11.)
                from editor_toolset.toolsets.blueprint import ContainerType as CT
                cont = getattr(CT, cont)
            if isinstance(typ, str):
                BT.add_variable(bp, name, typ, container_type=cont)   # 4. Positionsparameter ist graph (10.11.)
            elif isinstance(typ, unreal.Class):
                BT.add_object_variable(bp, name, typ, container_type=cont)
            else:
                BT.add_struct_variable(bp, name, typ, container_type=cont)
            if opt.get("category"):
                BT.set_variable_category(bp, name, opt["category"])
        if opt.get("rep"):
            rep = opt["rep"]
            try:
                BT.set_variable_replication(bp, name, rep)
            except TypeError:                                           # Enum statt Text (BlueprintVariableReplication.REPLICATED)
                BT.set_variable_replication(bp, name, getattr(unreal.BlueprintVariableReplication, {"Replicated": "REPLICATED", "RepNotify": "REP_NOTIFY"}.get(rep, rep)))
    BT.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    for v in vars_:
        cdo.get_editor_property(v[0])     # wirft, wenn die Variable fehlt


def hook_after(g, such, neuer_knoten_typ, pos=(2400, 600)):
    """Einen Aufruf-Knoten hinter den eindeutigen Knoten `such` in die Exec-Kette hängen (Pin-Chirurgie wie 6b/6c). Gibt die DSL zurück."""
    alle = BT.find_nodes(g, "")                              # find_nodes(Name) findet Engine-/Klassen-Funktionen nicht → type_id der Knoten-Infos (10.11.)
    kn = [k for k, info in zip(alle, BT.get_node_infos(alle))
          if (such in str(getattr(info, "type_id", "")) or such in k.get_name())
          and any(str(p.name) in ("execute", "exec") and len(list(p.connected_pins)) > 0 for p in info.input_pins)]
    if len(kn) != 1:
        raise RuntimeError(f"bt_dsl: Knoten {such} nicht eindeutig ({len(kn)})")
    info = BT.get_node_infos(kn)[0]
    then = next(p for p in info.output_pins if str(p.name) == "then")
    ziele = list(then.connected_pins)
    if len(ziele) != 1:
        raise RuntimeError(f"bt_dsl: then-Pin von {such} hat {len(ziele)} Verbindungen")
    neu = BT.get_node_infos([BT.create_node(g, neuer_knoten_typ, unreal.IntPoint(*pos))])[0]
    exe = next(p for p in neu.input_pins if str(p.name) in ("execute", "exec"))
    neu_then = next(p for p in neu.output_pins if str(p.name) == "then")
    BT.break_pins(then.pin_id, ziele[0])
    BT.connect_pins(then.pin_id, exe.pin_id)
    BT.connect_pins(neu_then.pin_id, ziele[0])
    return neu, str(BT.read_graph_dsl(g))
