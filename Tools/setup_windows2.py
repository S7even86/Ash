# Interface Task 5 (Paket 13), Fenster Teil 2: führt den Bauplan aus Tools/add_windows2.mjs im laufenden Editor aus – in EINEM
# Python-Lauf (die MCP-Aufrufe einzeln dauerten bei drei parallelen Tasks bis 90 s; BlueprintTools/ObjectTools/UMGToolSet laufen
# hier im Editor-Prozess). Legt die Widgets unter /Game/Ash/UI/Windows an (Variablen, Funktionen, Dispatcher, Elemente, Klicks,
# Graphen in Blueprint-DSL), importiert ST_Ash_UI und ST_AshSpellInfo, kompiliert und speichert NUR die eigenen Assets.
# Aufruf: node Tools/add_windows2.mjs [Widget ...] (schreibt Ash/Saved/ash_windows2_plan.json und ruft dieses Skript).
# Mehrfach ausführbar: vorhandenes bleibt, Funktionskörper und Ereignisgraphen werden geleert und neu geschrieben.
import csv
import io
import json
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
from editor_toolset.toolsets.object import ObjectTools as OT
# im Editor-Prozess wandeln die Werkzeuge Ausnahmen sonst in stille Skriptfehler um (DSL-Fehler gingen 08.10. verloren)
from toolset_registry import tool_raising_exceptions

TAG = "ASH-WIN2"
# Läuft ein fremdes Play (parallel-regeln.md): nur eigene neue Widgets anlegen/kompilieren, keine gemeinsamen Assets (ST_Ash_UI)
PIE = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor()
# Die Blueprint-DSL braucht englische Knotennamen; Prüfläufe anderer Tasks stellen die Kultur zur Laufzeit um (08.10. auf de) –
# hier zurück auf en wie DefaultEngine.ini [Internationalization] (nicht gespeichert)
if str(unreal.InternationalizationLibrary.get_current_language()) != "en":
    print(f"{TAG} Editor-Sprache war {unreal.InternationalizationLibrary.get_current_language()} -> en")
    unreal.InternationalizationLibrary.set_current_culture("en", False)
PLAN = json.load(open("G:/Game/Ash/Saved/ash_windows2_plan.json", encoding="utf-8"))
eal = unreal.EditorAssetLibrary
bel = unreal.BlueprintEditorLibrary
umg = unreal.UMGToolSet.get_default_object()
tools = unreal.AssetToolsHelpers.get_asset_tools()
WIN = "/Game/Ash/UI/Windows"
LOG, ERRORS, SAVE = [], [], []


def log(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(f"{TAG} {s}")


def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t


def load_class(path):
    c = unreal.load_class(None, path) if path.startswith("/Script/") else unreal.load_object(None, path)
    if not c:
        raise RuntimeError(f"Klasse {path} fehlt")
    return c


# ---------- Texte ----------
def import_string_table(st_path, rows):
    name = st_path.rsplit("/", 1)[1]
    st_id = f"{st_path}.{name}"
    if not unreal.load_asset(st_path):
        tools.create_asset(name, st_path.rsplit("/", 1)[0], unreal.StringTable, unreal.StringTableFactory())
        log("angelegt", st_path)
    have = {k: unreal.StringTableLibrary.get_table_entry_source_string(st_id, k) for k in unreal.StringTableLibrary.get_keys_from_string_table(st_id)}
    if have != dict(rows):
        out = io.StringIO()
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["Key", "SourceString"])
        for k, v in rows:
            w.writerow([k, v])
        unreal.load_asset(st_path).modify()
        if not unreal.StringTableLibrary.import_table_from_csv_string(st_id, out.getvalue()):
            raise RuntimeError(f"{TAG}: {st_path} nicht eingelesen")
        log(name, len(rows), "Einträge")
        SAVE.append(st_path)


if PIE:
    log("Play läuft: String Tables werden beim nächsten Lauf ohne Play eingelesen")
ui_rows = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_ui_strings.csv", encoding="utf-8")))
if not PIE:
    import_string_table("/Game/Ash/Core/Localization/ST_Ash_UI", [(r["Key"], r["de"]) for r in ui_rows])
spell_rows = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_spell_info.csv", encoding="utf-8")))
spell_st = [("_ids", ",".join(r["SpellID"] for r in spell_rows))]
for r in spell_rows:
    spell_st += [(f'{r["SpellID"]}.{k}', v) for k, v in r.items() if k != "SpellID"]
# eigenes Asset, vom laufenden Spiel nicht benutzt: auch während Play
import_string_table("/Game/Ash/Core/Localization/ST_AshSpellInfo", spell_st)

# ---------- Widgets ----------
def widget_bp(name, parent):
    path = f"{WIN}/{name}"
    have = unreal.load_asset(path)   # does_asset_exist meldet während Play/Kulturwechsel fälschlich „fehlt“
    if have:
        return have, path
    fac = unreal.WidgetBlueprintFactory()
    fac.set_editor_property("parent_class", load_class(parent) if parent else unreal.UserWidget.static_class())
    bp = tools.create_asset(name, WIN, unreal.WidgetBlueprint, fac)
    if not bp:
        raise RuntimeError(f"{path} nicht angelegt")
    log("angelegt", path)
    return bp, path


def widgets(bp):
    return {str(w.get_editor_property("widget_name")): w for w in umg.call_method("GetWidgets", (bp,)).widgets}


def build_tree(bp, spec):
    ws = widgets(bp)
    for entry in spec:
        cls, name, parent, props, slot, is_var = (list(entry) + [None, None, None])[:6]
        if name not in ws:
            klass = load_class(cls if cls.startswith("/") else f"/Script/UMG.{cls}")
            pw = ws[parent].get_editor_property("widget") if parent else None
            umg.call_method("AddWidget", (bp, klass, name, pw, -1))
            ws = widgets(bp)
        w = ws.get(name)
        if not w:
            raise RuntimeError(f"Element {name} nicht angelegt")
        if props:
            OT.set_properties(w.get_editor_property("widget"), json.dumps(props))
        s = w.get_editor_property("slot")
        if slot and s:
            OT.set_properties(s, json.dumps(slot))
        if is_var:
            umg.call_method("ToggleWidgetAsVariable", (bp, w.get_editor_property("widget"), True))
    umg.call_method("CompileWidgetBlueprint", (bp,))


def find_pin(node, name, direction):
    for p in BT._list_pins(node, direction):
        if str(p.get_pin_name()) == name:
            return p
    raise RuntimeError(f"Pin {name} fehlt an {node.get_name()}")


def write_fn(bp, name, code):
    with tool_raising_exceptions():
        _write_fn(bp, name, code)


def _write_fn(bp, name, code):
    g = BT.get_graph(bp, name)
    for n in BT.find_nodes(g, ""):
        if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
            BT.delete_node(n)
    BT.write_graph_dsl(g, code)


def write_events(bp, code, clicks):
    with tool_raising_exceptions():
        _write_events(bp, code, clicks)


def _write_events(bp, code, clicks):
    # Ereignisgraph eines EIGENEN Widgets neu; gebundene Klicks (ComponentBoundEvent) bleiben und werden einmal mit
    # CallFunction|<Klick-Funktion> verbunden (die DSL kennt keine OnClicked-Ereignisse zum Anlegen)
    g = BT.get_graph(bp, "EventGraph")
    for n in BT.find_nodes(g, ""):
        c = n.get_class().get_name()
        if "ComponentBoundEvent" in c:
            continue
        if c == "K2Node_CallFunction" and any(f"|{fn}" in str(BT.get_node_infos([n])[0]) or f"{fn}\"" in str(BT.get_node_infos([n])[0]) for _, fn in clicks):
            continue
        BT.delete_node(n)
    BT.write_graph_dsl(g, code)
    OUT, IN = unreal.EdGraphPinDirection.EGPD_OUTPUT, unreal.EdGraphPinDirection.EGPD_INPUT
    for i, (w, fn) in enumerate(clicks):
        ev = bound_event(bp, w)
        if not ev:
            umg.call_method("BindToEventProperty", (bp, "OnClicked", w, unreal.Button.static_class()))
            ev = bound_event(bp, w)
        if not ev:
            raise RuntimeError(f"OnClicked({w}) nicht angelegt")
        then = find_pin(ev, "then", OUT)
        if then.list_connected_pins():
            continue
        fnode = BT.create_node(g, f"CallFunction|{fn}", unreal.IntPoint(600, 1200 + 160 * i))
        if not then.try_create_connection(find_pin(fnode, "execute", IN)):
            raise RuntimeError(f"OnClicked({w}) -> {fn} nicht verbunden")


def bound_event(bp, widget):
    for n in BT.find_nodes(BT.get_graph(bp, "EventGraph"), ""):
        if "ComponentBoundEvent" in n.get_class().get_name() and f"OnClicked({widget})" in str(BT.get_node_infos([n])[0]):
            return n


def add_blend_fn(bp):
    # WBP_AshDeathScreen.AddBlend(Weight): PP.AddOrUpdateBlendable(M_AshDeathDesaturate, Weight) – der Knotentyp ist in der DSL
    # mehrdeutig (Kamera, Volumen, Komponente), darum von Hand mit declaring_class = PostProcessComponent
    with tool_raising_exceptions():
        g = BT.get_graph(bp, "AddBlend")
        for n in BT.find_nodes(g, ""):
            if not any(k in n.get_class().get_name() for k in ("FunctionEntry", "FunctionResult")):
                BT.delete_node(n)
        entry = [n for n in BT.find_nodes(g, "") if "FunctionEntry" in n.get_class().get_name()][0]
        getpp = BT.create_node(g, "Variables|Default|GetPP", unreal.IntPoint(200, 200))
        call = BT.create_node(g, "Rendering|AddorUpdateBlendable", unreal.IntPoint(450, 0), unreal.PostProcessComponent.static_class())
        OUT, IN = unreal.EdGraphPinDirection.EGPD_OUTPUT, unreal.EdGraphPinDirection.EGPD_INPUT
        ok = [find_pin(entry, "then", OUT).try_create_connection(find_pin(call, "execute", IN)),
              BT._list_pins(getpp, OUT)[0].try_create_connection(find_pin(call, "self", IN)),
              find_pin(entry, "Weight", OUT).try_create_connection(find_pin(call, "InWeight", IN))]
        find_pin(call, "InBlendableObject", IN).set_pin_value(f"{WIN}/M_AshDeathDesaturate.M_AshDeathDesaturate")
        if not all(ok):
            raise RuntimeError(f"AddBlend verbunden: {ok}")


# ---------- Entsättigung beim Tod: Post-Process-Material (PostProcessComponent ist nicht blueprintfähig) ----------
# M_AshDeathDesaturate: Szene (PostProcessInput0) zu 80 % entsättigt (= ColorSaturation 0,2); WBP_AshDeathScreen hängt es als
# Blendable an einen zur Laufzeit erzeugten, unbegrenzten PostProcessComponent am Kameramanager (Gewicht 0 -> 1 in 0,5 s).
MAT_PATH = f"{WIN}/M_AshDeathDesaturate"
try:
    mel = unreal.MaterialEditingLibrary
    if not unreal.load_asset(MAT_PATH):
        mat = tools.create_asset("M_AshDeathDesaturate", WIN, unreal.Material, unreal.MaterialFactoryNew())
        mat.set_editor_property("material_domain", unreal.MaterialDomain.MD_POST_PROCESS)
        st = mel.create_material_expression(mat, unreal.MaterialExpressionSceneTexture, -700, 0)
        st.set_editor_property("scene_texture_id", unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0)
        de = mel.create_material_expression(mat, unreal.MaterialExpressionDesaturation, -350, 0)
        de.set_editor_property("luminance_factors", unreal.LinearColor(0.3, 0.59, 0.11, 0.0))
        c = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -600, 250)
        c.set_editor_property("r", 0.8)
        ok = [mel.connect_material_expressions(st, "Color", de, ""), mel.connect_material_expressions(c, "", de, "Fraction"),
              mel.connect_material_property(de, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)]
        if not all(ok):
            raise RuntimeError(f"Material-Verbindungen {ok}")
        mel.recompile_material(mat)
        log("angelegt", MAT_PATH)
    SAVE.append(MAT_PATH)
except Exception as e:
    ERRORS.append(f"M_AshDeathDesaturate: {e}")

only = PLAN.get("only") or []
for a in PLAN["assets"]:
    name = a["name"]
    if only and name not in only:
        continue
    try:
        bp, path = widget_bp(name, a.get("parent"))
        SAVE.append(path)
        have = [str(n) for n in bel.list_member_variable_names(bp)]
        for vn, t in a.get("vars", []):
            if vn not in have and not bel.add_member_variable(bp, vn, pin(t)):
                raise RuntimeError(f"Variable {vn} nicht angelegt")
        for dn, params in a.get("dispatchers", []):
            if dn not in have:
                g = BT.add_event_dispatcher(bp, dn)
                for pn, pt in params:
                    BT.add_function_param(g, pn, pt, True)
        for fname, pure, ins, outs in a.get("funcs", []):
            if bel.find_graph(bp, fname):
                continue
            ed = unreal.BlueprintGraphEditor.get_graph_editor(bel.add_function_graph(bp, fname))
            ed.set_is_pure_function(pure)
            for n, t in ins:
                ed.add_graph_input_parameter(n, pin(t))
            for n, t in outs:
                ed.add_graph_output_parameter(n, pin(t))
        if a.get("tree"):
            build_tree(bp, a["tree"])
        calls = {}
        for dn, _ in a.get("dispatchers", []):
            ids = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(BT.get_graph(bp, "EventGraph"), dn, [])]
            call = [i for i in ids if "Call" in i]
            calls[dn] = call[0] if call else ""
            log(name, "Dispatcher", dn, ids[:5])

        def sub(code):
            for dn, cid in calls.items():
                code = code.replace(f"%CALL_{dn}%", cid)
            return code
        for fname, code in a.get("graphs", []):
            try:
                write_fn(bp, fname, sub(code))
            except Exception as e:
                ERRORS.append(f"{name}.{fname}: {str(e)[:1500]}")
                open(f"G:/Game/Ash/Saved/ash_w2_{name}_{fname}.dsl", "w", encoding="utf-8").write(sub(code))
        if name == "WBP_AshDeathScreen":
            try:
                add_blend_fn(bp)
            except Exception as e:
                ERRORS.append(f"{name}.AddBlend: {str(e)[-600:]}")
        if a.get("eventgraph"):
            try:
                write_events(bp, sub(a["eventgraph"]), a.get("clicks", []))
            except Exception as e:
                ERRORS.append(f"{name}.EventGraph: {str(e)[:1500]}")
                open(f"G:/Game/Ash/Saved/ash_w2_{name}_EventGraph.dsl", "w", encoding="utf-8").write(sub(a["eventgraph"]))
        try:
            with tool_raising_exceptions():
                BT.compile_blueprint(bp, True)
            log(name, "kompiliert")
        except Exception as e:
            ERRORS.append(f"{name} kompiliert nicht: {str(e)[:1500]}")
    except Exception as e:
        ERRORS.append(f"{name}: {str(e)[:1500]}")

# ---------- Phase B (nur mit Datei hud-frei und ohne Play): Todesmenü-Klasse im HUD, DescribeCondition in BFL_AshUI ----------
if PLAN.get("phaseB"):
    import os
    if PIE or not os.path.exists("G:/Game/.superpowers/sdd/2026-10-07-ash-interface-paket13/hud-frei"):
        ERRORS.append("Phase B übersprungen: Play läuft oder hud-frei fehlt")
    else:
        try:
            hud_bp = unreal.load_asset("/Game/Ash/Core/BP_AshHUD")
            cdo = unreal.get_default_object(bel.generated_class(hud_bp))
            want = bel.generated_class(unreal.load_asset(f"{WIN}/WBP_AshDeathMenu"))
            if cdo.get_editor_property("DeathMenuWidgetClass") != want:
                cdo.set_editor_property("DeathMenuWidgetClass", want)
                hud_bp.modify()
                log("BP_AshHUD.DeathMenuWidgetClass = WBP_AshDeathMenu")
            SAVE.append("/Game/Ash/Core/BP_AshHUD")
        except Exception as e:
            ERRORS.append(f"BP_AshHUD.DeathMenuWidgetClass: {e}")
        try:
            bfl = unreal.load_asset("/Game/Ash/Core/BFL_AshUI")
            if not bel.find_graph(bfl, "DescribeCondition"):   # nur anhängen (parallel-regeln.md)
                ed = unreal.BlueprintGraphEditor.get_graph_editor(bel.add_function_graph(bfl, "DescribeCondition"))
                ed.set_is_pure_function(True)
                ed.add_graph_input_parameter("ConditionsID", pin('(PinCategory="string")'))
                ed.add_graph_output_parameter("Description", pin('(PinCategory="text")'))
            write_fn(bfl, "DescribeCondition", PLAN["describeCondition"])
            with tool_raising_exceptions():
                BT.compile_blueprint(bfl, True)
            log("BFL_AshUI.DescribeCondition geschrieben und kompiliert")
            SAVE.append("/Game/Ash/Core/BFL_AshUI")
        except Exception as e:
            ERRORS.append(f"BFL_AshUI.DescribeCondition: {str(e)[-800:]}")

# ---------- Phase B in WBP_AshHUD (--hud): nur neue Funktionen/Variablen/Konsolen-Ereignisse; bei Kompilierfehler zurückbauen ----------
if PLAN.get("hud"):
    import os
    H = PLAN["hud"]
    if PIE or not os.path.exists("G:/Game/.superpowers/sdd/2026-10-07-ash-interface-paket13/hud-frei"):
        ERRORS.append("HUD-Teil übersprungen: Play läuft oder hud-frei fehlt")
    else:
        hud = unreal.load_asset("/Game/Ash/UI/WBP_AshHUD")
        added = []
        try:
            have = [str(n) for n in bel.list_member_variable_names(hud)]
            for vn, t in H["vars"]:
                if vn not in have and not bel.add_member_variable(hud, vn, pin(t)):
                    raise RuntimeError(f"Variable {vn}")
            for fname, pure, ins, outs in H["funcs"]:
                if bel.find_graph(hud, fname):
                    continue
                ed = unreal.BlueprintGraphEditor.get_graph_editor(bel.add_function_graph(hud, fname))
                added.append(fname)
                for n, t in ins:
                    ed.add_graph_input_parameter(n, pin(t))
            for fname, code in H["graphs"]:
                write_fn(hud, fname, code)
            with tool_raising_exceptions():
                eg = BT.get_graph(hud, "EventGraph")
                for i, (ev, fn) in enumerate(H["events"]):
                    n = BT.add_event(hud, ev, unreal.IntPoint(-2000, 6000 + 200 * i))
                    then = find_pin(n, "then", unreal.EdGraphPinDirection.EGPD_OUTPUT)
                    if not then.list_connected_pins():
                        f = BT.create_node(eg, f"CallFunction|{fn}", unreal.IntPoint(-1600, 6000 + 200 * i))
                        if not then.try_create_connection(find_pin(f, "execute", unreal.EdGraphPinDirection.EGPD_INPUT)):
                            raise RuntimeError(f"{ev} -> {fn} nicht verbunden")
                BT.compile_blueprint(hud, True)
            log("WBP_AshHUD: ShowVision, VisionEnd, ShowVoteBox, AshTestVision, AshTestVote angehängt und kompiliert")
            SAVE.append("/Game/Ash/UI/WBP_AshHUD")
        except Exception as e:
            ERRORS.append(f"WBP_AshHUD (zurückgebaut): {str(e)[-900:]}")
            for fname in added:
                g = bel.find_graph(hud, fname)
                if g:
                    bel.remove_function_graph(hud, fname)
            try:
                eg = BT.get_graph(hud, "EventGraph")
                for n in BT.find_nodes(eg, "AshTest"):
                    info = str(BT.get_node_infos([n])[0])
                    if "AshTestVision" in info or "AshTestVote" in info:
                        BT.delete_node(n)
                bel.compile_blueprint(hud)
            except Exception as e2:
                ERRORS.append(f"Rückbau WBP_AshHUD: {e2}")

# ---------- Fix-Runde 1 (--fix1): WBP_AshHUD – neue Funktionen + Einschübe in CurrentWindow/OpenWindowByKey/OpenSkills ----------
if PLAN.get("fix1"):
    import os
    F = PLAN["fix1"]
    if PIE or not os.path.exists("G:/Game/.superpowers/sdd/2026-10-07-ash-interface-paket13/hud-frei"):
        ERRORS.append("Fix-Runde 1 übersprungen: Play läuft oder hud-frei fehlt")
    else:
        # Action AshSkills = K im Speicher (DefaultInput.ini wirkt erst nach einem Neustart); nicht gespeichert
        try:
            ins = unreal.InputSettings.get_input_settings()
            if not any(str(m.get_editor_property("action_name")) == "AshSkills" for m in ins.get_editor_property("action_mappings")):
                m = unreal.InputActionKeyMapping()
                m.set_editor_property("action_name", "AshSkills")
                k = unreal.Key()
                k.import_text("K")
                m.set_editor_property("key", k)
                ins.add_action_mapping(m, True)
                log("Action AshSkills = K im Speicher")
        except Exception as e:
            ERRORS.append(f"AshSkills im Speicher: {e}")
        hud = unreal.load_asset("/Game/Ash/UI/WBP_AshHUD")
        added = []
        try:
            have = [str(n) for n in bel.list_member_variable_names(hud)]
            for vn, t in F["vars"]:
                if vn not in have and not bel.add_member_variable(hud, vn, pin(t)):
                    raise RuntimeError(f"Variable {vn}")
            for fname in F["funcs"]:
                if not bel.find_graph(hud, fname):
                    bel.add_function_graph(hud, fname)
                    added.append(fname)
            BT.compile_blueprint(hud, False)
            for fname, code in F["graphs"]:
                write_fn(hud, fname, code)
            with tool_raising_exceptions():
                g = BT.get_graph(hud, F["bindKey"][0])
                nodes = BT.find_nodes(g, "")
                listen = [n for n in nodes if "listenforinputaction" in str(BT.get_node_infos([n])[0]).lower()]
                dele = [n for n in nodes if "CreateDelegate" in n.get_class().get_name()]
                if not listen or not dele:
                    raise RuntimeError(f"Tastenbindung: Knoten fehlen {[n.get_class().get_name() for n in nodes]}")
                cb = find_pin(listen[0], "Callback", unreal.EdGraphPinDirection.EGPD_INPUT)
                if not cb.list_connected_pins():
                    outp = BT._list_pins(dele[0], unreal.EdGraphPinDirection.EGPD_OUTPUT)[0]
                    if not outp.try_create_connection(cb):
                        raise RuntimeError("CreateEvent -> Callback nicht verbunden")
                BT.set_create_event_function(dele[0], F["bindKey"][1])
                BT.compile_blueprint(hud, True)
            log("WBP_AshHUD Fix-Runde 1: AshSync, AshBuild2, AshBindKeys (K), AshSleepNote, OpenSkills + Einschübe CurrentWindow/OpenWindowByKey kompiliert")
            SAVE.append("/Game/Ash/UI/WBP_AshHUD")
        except Exception as e:
            ERRORS.append(f"WBP_AshHUD Fix-Runde 1 (zurückgebaut): {str(e)[-1200:]}")
            for fname, code in F["restore"].items():
                try:
                    write_fn(hud, fname, code)
                except Exception as e2:
                    ERRORS.append(f"Rückbau {fname}: {str(e2)[-300:]}")
            for fname in added:
                if bel.find_graph(hud, fname):
                    bel.remove_function_graph(hud, fname)
            try:
                bel.compile_blueprint(hud)
            except Exception as e3:
                ERRORS.append(f"Rückbau kompilieren: {e3}")

for p in dict.fromkeys(SAVE):
    a = unreal.load_asset(p)
    if a:
        a.modify()
        eal.save_asset(p, only_if_is_dirty=False)
log("gespeichert:", len(dict.fromkeys(SAVE)), "Assets")
for e in ERRORS:
    log("FEHLER", e)
open("G:/Game/Ash/Saved/ash_windows2_result.txt", "w", encoding="utf-8").write("\n".join(LOG))
log("ERGEBNIS", "OK" if not ERRORS else f"{len(ERRORS)} Fehler")
