// Handtest-Liste 01.11.: AC_AshKampf.DrehTick meldete in den ersten Bildern von Play „Accessed None … GetController“ (Figur noch nicht besessen).
// KampfTick ruft jetzt DrehTickSicher: DrehTick nur, wenn die Figur einen Controller hat. DrehTick selbst bleibt unberührt. Wiederholbar.
// Aufruf: node Tools/fix_drehtick.mjs   (Editor offen, kein Play, danach AC_AshKampf speichern)
import { execFileSync } from "node:child_process";
const T = "editor_toolset.toolsets.blueprint.BlueprintTools";
const env = { ...process.env, MSYS_NO_PATHCONV: "1", MCP_MAX: "400000" };
const roh = (tool, args) => execFileSync("node", ["G:/Game/Tools/mcp_call.mjs", T, tool, JSON.stringify(args)], { env, encoding: "utf8", maxBuffer: 1e8 });
const call = (tool, args) => {
  const o = JSON.parse(roh(tool, args));
  if (o.isError) throw new Error(`${tool}: ${o.content[0].text}`);
  return JSON.parse(o.content[0].text).returnValue;
};
const K = "/Game/Ash/Systems/Combat/AC_AshKampf.AC_AshKampf";
const FIG = "(Variables|Default|GetFigur)";
const sicher = { refPath: `${K}:DrehTickSicher` };
const namen = call("find_nodes", { graph: { refPath: `${K}:KampfTick` }, title: "" });
const infos = namen.map(n => [n, call("get_node_infos", { nodes: [n] })[0]]);
const alt = infos.find(([, i]) => (i.type_id ?? "").split("|").pop() === "DrehTick");
if (!alt) { console.log("ASH-DREHTICK schon umgestellt"); process.exit(0); }
call("add_function_graph", { blueprint: { refPath: K }, graph_name: "DrehTickSicher" });
call("write_graph_dsl", { graph: sicher, code: `(fn DrehTickSicher ()
  ; Figur ohne Controller (erste Bilder von Play, unbesessen): nichts zu drehen
  (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Pawn|GetController :self ${FIG})) "None")
    (CallFunction|DrehTick)))` });
const [n, ni] = alt;
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (ps, name) => ps.findIndex(p => p.name === name);
const neu = call("create_node", { graph: { refPath: `${K}:KampfTick` }, type_id: "CallFunction|DrehTickSicher", pos: { x: 200, y: -400 } });
const nn = call("get_node_infos", { nodes: [neu] })[0];
const vor = ni.input_pins[idx(ni.input_pins, "execute")].connected_pins ?? [];
const nach = ni.output_pins[idx(ni.output_pins, "then")].connected_pins ?? [];
call("delete_node", { node: n });
for (const v of vor) call("connect_pins", { output_pin: v, input_pin: pin(neu, "in", idx(nn.input_pins, "execute")) });
for (const v of nach) call("connect_pins", { output_pin: pin(neu, "out", idx(nn.output_pins, "then")), input_pin: v });
call("compile_blueprint", { blueprint: { refPath: K }, warnings_as_errors: false });
console.log(`ASH-DREHTICK umgestellt, davor ${vor.length}, danach ${nach.length}`);
