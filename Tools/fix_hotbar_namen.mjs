// Handtest-Liste 01.11. (S7even: „nur aktiver Platz“): Namen unter der Schnellleiste liefen in 81 px ineinander. Jetzt steht nur der Name des
// aktiven Platzes da, in 360 px mittig unter dem Platz. Build und Refresh bleiben unberührt (Rückübersetzung wäre verlustbehaftet, add_hud-Schritt zu groß):
// NamenLayout läuft nach Build, NurAktiver leert die übrigen Namen nach Refresh (SlowTick) und gleich beim Platzwechsel (AshAfterSelectedItem).
// Wiederholbar. Aufruf: node Tools/fix_hotbar_namen.mjs   (Editor offen, kein Play, Oberfläche Englisch, danach beide Widgets speichern)
import { execFileSync } from "node:child_process";
const T = "editor_toolset.toolsets.blueprint.BlueprintTools";
const env = { ...process.env, MSYS_NO_PATHCONV: "1", MCP_MAX: "400000" };
const call = (tool, args) => {
  const o = JSON.parse(execFileSync("node", ["G:/Game/Tools/mcp_call.mjs", T, tool, JSON.stringify(args)], { env, encoding: "utf8", maxBuffer: 1e8 }));
  if (o.isError) throw new Error(`${tool}: ${o.content[0].text}`);
  return JSON.parse(o.content[0].text).returnValue;
};
const B = "/Game/Ash/UI/HUD/WBP_AshHotbarLabels.WBP_AshHotbarLabels";
const HUD = "/Game/Ash/UI/WBP_AshHUD.WBP_AshHUD";
const namen = bp => call("list_graphs", { blueprint: { refPath: bp } }).map(g => g.refPath.split(":").pop());
const infos = graph => call("find_nodes", { graph, title: "" }).map(n => [n, call("get_node_infos", { nodes: [n] })[0]]);
const ende = i => (i.type_id ?? "").split("|").pop();
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (ps, name) => ps.findIndex(p => p.name === name);

function schreibe(bp, name, params, code) {
  const graph = { refPath: `${bp}:${name}` };
  if (!namen(bp).includes(name)) {
    call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
    for (const [pn, pt] of params) call("add_function_param", { graph, param_name: pn, param_type: pt, input_param: true });
  }
  for (const n of call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) call("delete_node", { node: n });
  call("write_graph_dsl", { graph, code });
}

// neuer Aufruf direkt hinter einem vorhandenen Knoten (nach ihm folgende Knoten laufen danach weiter)
function dahinter(graph, zielTyp, neuTyp) {
  const k = infos(graph);
  if (k.find(([, i]) => ende(i) === neuTyp.split("|").pop())) return;
  const [n, ni] = k.find(([, i]) => (i.type_id ?? "") === zielTyp || ende(i) === zielTyp.split("|").pop());
  const neu = call("create_node", { graph, type_id: neuTyp, pos: { x: 300, y: 600 } });
  const nn = call("get_node_infos", { nodes: [neu] })[0];
  const aus = pin(n, "out", idx(ni.output_pins, "then"));
  const folgende = ni.output_pins[idx(ni.output_pins, "then")].connected_pins ?? [];
  for (const f of folgende) call("break_pins", { output_pin: aus, input_pin: f });
  call("connect_pins", { output_pin: aus, input_pin: pin(neu, "in", idx(nn.input_pins, "execute")) });
  for (const f of folgende) call("connect_pins", { output_pin: pin(neu, "out", idx(nn.output_pins, "then")), input_pin: f });
}

// der frühere Zweizeilen-Versuch (NamenUmbruch) kommt wieder heraus
const eg = { refPath: `${B}:EventGraph` };
const altKnoten = infos(eg).find(([, i]) => ende(i) === "NamenUmbruch");
if (altKnoten) call("delete_node", { node: altKnoten[0] });
if (namen(B).includes("NamenUmbruch")) call("remove_function_graph", { blueprint: { refPath: B }, graph_name: "NamenUmbruch" });

schreibe(B, "NamenLayout", [], `(fn NamenLayout ()
  ; breites Feld mittig unter dem Platz; Lichtplatz steht in Spalte 10 (eine Lücke davor)
  (for i (range 10)
    (bind slot (Slot|SlotasCanvasSlot :Widget (Utilities|Array|Get(acopy) (Variables|Default|GetNames) i)))
    (Layout|CanvasSlot|SetSize :self slot :InSize (Math|Vector2D|MakeVector2D 360.0 21.0))
    (Layout|CanvasSlot|SetPosition :self slot :InPosition (Math|Vector2D|MakeVector2D (- (* (Math|Conversions|ToFloat(Integer) (select (< i 9) i 10)) 81.0) 139.5) 82.0))))`);
schreibe(B, "NurAktiver", [["Aktiv", "int"]], `(fn NurAktiver (Aktiv)
  (for i (range 10)
    (if (not (== i Aktiv))
      (Widget|SetText(Text) :self (Utilities|Array|Get(acopy) (Variables|Default|GetNames) i) :InText (Utilities|Text|ToText(String) "")))))`);
dahinter(eg, "CallFunction|Build", "CallFunction|NamenLayout");
call("compile_blueprint", { blueprint: { refPath: B }, warnings_as_errors: true });

schreibe(HUD, "AshAktiverName", [], `(fn AshAktiverName ()
  (bind aktiv (CallFunction|SelectedSlot))
  (bind labels (Variables|Default|GetWBPAshHotbarLabels))
  (Class|WBPAshHotbarLabels|Refresh :self labels :Bar (Variables|UI_HUD|GetHotBar))
  (Class|WBPAshHotbarLabels|NurAktiver :self labels :Aktiv aktiv))`);
dahinter({ refPath: `${HUD}:SlowTick` }, "Class|WBPAshHotbarLabels|Refresh", "CallFunction|AshAktiverName");
dahinter({ refPath: `${HUD}:AshAfterSelectedItem` }, "Class|WBPAshToolBox|SetItem", "CallFunction|AshAktiverName");
// 02.11. Handtest S7even „werden noch alle namen angezeigt“: dahinter() traf in SlowTick den ersten Refresh-Knoten (WBP_AshParty), der eigene Refresh der Namen kam danach und
// schrieb alle Namen wieder hin. AshAktiverName ruft Refresh selbst, der Aufruf in SlowTick fällt weg. Erkennung über den Eingang Bar, den nur dieser Refresh hat.
{
  const st = { refPath: `${HUD}:SlowTick` };
  const treffer = infos(st).find(([, i]) => ende(i) === "Refresh" && i.input_pins.some(p => p.name === "Bar"));
  if (treffer) {
    const [n, i] = treffer;
    const vorher = i.input_pins[idx(i.input_pins, "execute")].connected_pins ?? [];
    const nachher = i.output_pins[idx(i.output_pins, "then")].connected_pins ?? [];
    call("delete_node", { node: n });
    for (const v of vorher) for (const f of nachher) call("connect_pins", { output_pin: v, input_pin: f });
  }
}
call("compile_blueprint", { blueprint: { refPath: HUD }, warnings_as_errors: false });
console.log("ASH-HOTBARNAMEN fertig");
