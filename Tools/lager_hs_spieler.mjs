// Lager: Combat-Master-Figuren BP_HS1_Player / BP_HS2_Player / BP_PS_Player (S7even 25.10., Tools/lager_hs_spieler.py) – das Schwert hängt im Aufbau-Skript am
// Schwert-Sockel des Pakets (V1 „hand_r插槽“, V2 S_SwordR). Grund: Die Kopie der BCD-Figur hängt es an S_SwordV3_R, und weder der Sockel einer
// Komponente noch Name/Knochen eines Modell-Sockels lassen sich per Python setzen. Lager-Editor offen (Port 8001), kein Play.
// Aufruf: node Tools/lager_hs_spieler.mjs 1|2|PS   (nach lager_hs_spieler.py <n> figur). Kopf aus lager_bcd_spieler.mjs.
const url = "http://127.0.0.1:8001/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
async function rpc(body, session) {
  const r = await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", ...(session ? { "mcp-session-id": session } : {}) }, body: JSON.stringify(body) });
  const text = await r.text(); const m = text.match(/data: (.*)/);
  return { session: r.headers.get("mcp-session-id"), json: JSON.parse(m ? m[1] : text) };
}
const init = await rpc({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "ash-cli", version: "1" } } });
await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", "mcp-session-id": init.session }, body: JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }) });
let id = 10;
async function call(tool, args, toolset = BT) {
  const res = await rpc({ jsonrpc: "2.0", id: id++, method: "tools/call", params: { name: "call_tool", arguments: { toolset_name: toolset, tool_name: tool, arguments: args } } }, init.session);
  const c = res.json.result?.content?.[0]?.text ?? JSON.stringify(res.json.error);
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
const link = async (a, ao, an, b, bi, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ao.output_pins, an)), input_pin: pin(b, "in", idx(bi.input_pins, bn)) });
const graphNames = async bp => (await call("list_graphs", { blueprint: { refPath: bp } })).map(g => g.refPath.split(":").pop());
async function writeFn(bp, name, code, params = []) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else {
    await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
    for (const [pn, pt] of params) await call("add_function_param", { graph, param_name: pn, param_type: pt, input_param: true });
  }
  await call("write_graph_dsl", { graph, code });
}
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, container_type = null] of vars) {
    if (have.includes(name)) continue;
    if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type });
    else await call("add_object_variable", { blueprint, name, object_class: { refPath: type.class }, container_type });
  }
}
const compile = async bp => console.log("compile", bp.split(".").pop(), JSON.stringify(await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false })));

const N = process.argv[2];
const SOCKEL = { 1: "hand_r插槽", 2: "S_SwordR", PS: "S_SwordR" }[N];
const TAG = N === "PS" ? "PS" : `HS${N}`;
if (!SOCKEL) throw new Error("Aufruf: node Tools/lager_hs_spieler.mjs 1|2|PS");
const BP = `/Game/BCD_Spieler/${TAG}/BP_${TAG}_Player.BP_${TAG}_Player`;
await writeFn(BP, "UserConstructionScript", `(fn ConstructionScript ()
  (Transformation|AttachComponentToComponent :self (Variables|Default|GetStaticMesh) :Parent (Variables|Character|GetMesh) :SocketName "${SOCKEL}"
    :LocationRule "SnapToTarget" :RotationRule "SnapToTarget" :ScaleRule "KeepRelative" :bWeldSimulatedBodies false))`);
await compile(BP);
console.log(await call("read_graph_dsl", { graph: { refPath: `${BP}:UserConstructionScript` } }));
