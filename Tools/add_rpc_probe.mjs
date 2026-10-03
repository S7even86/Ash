// Paket 7a Task 1 (Spike, wird danach entfernt): Probe fuer einen Server-Befehl am Spieler.
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const SURVIVAL = "/Game/Ash/Systems/Survival";
const BFL_TEMP = `${SURVIVAL}/BFL_AshTemperature.BFL_AshTemperature`;
const MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager.BP_AshWeatherManager";
const MANAGER_C = `${MANAGER}_C`;
const BFL_WORLD = "/Game/Ash/Core/BFL_AshWorld.BFL_AshWorld";
const DRIVER = "/Game/Ash/Systems/Weather/BP_AshSkyDriver.BP_AshSkyDriver";
const DRIVER_C = `${DRIVER}_C`;
const GAMESTATE = "/Game/Ash/Core/BP_AshGameState.BP_AshGameState";
const TAG = { refPath: "/Script/GameplayTags.GameplayTag" };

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
const graphNames = async bp => (await call("list_graphs", { blueprint: { refPath: bp } })).map(g => g.refPath.split(":").pop());
const short = bp => bp.split(".").pop();

// Funktion (neu) schreiben. params: [Name, Typ] = Eingang, [Name, Typ, "out"] = Rückgabe.
// Vorhandene Funktion: Knoten bis auf Eingang/Rückgabe-Definition löschen – Entfernen und neu Anlegen in einer Sitzung
// vergibt sonst den Namen <Name>_0.
async function writeFn(bp, name, params, code) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else await ensureFn(bp, name, params);
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-WCTRL Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-WCTRL ${short(bp)} kompiliert`); };

// Variablen anlegen, falls sie fehlen. Eintrag: [Name, Typ, {container, rep, category}]; Typ = Grundtyp als Text
// ('float', 'int', 'bool' …), {refPath: Struct} oder {class: Klassenpfad} für Objekt-Verweise.
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, opt = {}] of vars) {
    if (have.includes(name)) continue;
    const container_type = opt.container ?? null;
    if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type });
    else if (type.class) await call("add_object_variable", { blueprint, name, object_class: { refPath: type.class }, container_type });
    else await call("add_struct_variable", { blueprint, name, struct_type: type, container_type });
    if (opt.rep) await call("set_variable_replication", { blueprint, variable_name: name, replication: opt.rep });
    if (opt.category) await call("set_variable_category", { blueprint, variable_name: name, category: opt.category });
  }
  return have;
}

// Rückgabe/Eingang mit Struct- oder Objekt-Typ an einer schon angelegten Funktion ergänzen (writeFn kann nur Grundtypen)
async function ensureFn(bp, name, params) {
  if ((await graphNames(bp)).includes(name)) return;
  const graph = await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
  for (const [pn, pt, dir] of params) {
    const input_param = dir !== "out";
    if (typeof pt === "string") await call("add_function_param", { graph, param_name: pn, param_type: pt, input_param });
    else if (pt.class) await call("add_object_function_param", { graph, param_name: pn, object_class: { refPath: pt.class }, input_param });
    else await call("add_struct_function_param", { graph, param_name: pn, struct_type: pt, input_param });
  }
}

const CH = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
const REMOVE = process.argv[2] === "remove";
const graph = { refPath: `${CH}:EventGraph` };
if (REMOVE) {
  // Reihenfolge: erst die Aufrufer (Funktionen), dann das Ereignis – sonst bleibt ein Aufruf ohne Ziel (Kompilierfehler,
  // der beim nächsten Play einen blockierenden Dialog öffnet; 04.10. so passiert)
  for (const f of ["AshRpcProbe", "AshRpcProbeNow"]) if ((await graphNames(CH)).includes(f)) await call("remove_function_graph", { blueprint: { refPath: CH }, graph_name: f });
  for (const t of ["AshServerRpcProbe", "AshRpcCountUp"]) for (const n of await call("find_nodes", { graph, title: t })) await call("delete_node", { node: n });
  if ((await graphNames(CH)).includes("AshRpcCountUp")) await call("remove_function_graph", { blueprint: { refPath: CH }, graph_name: "AshRpcCountUp" });
  if ((await call("list_variables", { blueprint: { refPath: CH } })).includes("AshRpcCount")) await call("remove_variable", { blueprint: { refPath: CH }, name: "AshRpcCount" });
  await call("compile_blueprint", { blueprint: { refPath: CH }, warnings_as_errors: false });
  console.log("ASH-RPC Probe entfernt");
} else {
  await ensureVars(CH, [["AshRpcCount", "int"]]);
  await writeFn(CH, "AshRpcCountUp", [], `(fn AshRpcCountUp ()
  (Variables|Default|SetAshRpcCount (+ (Variables|Default|GetAshRpcCount) 1)))`);
  if (!(await call("find_nodes", { graph, title: "AshServerRpcProbe" })).length) {
    const ev = await call("add_event", { blueprint: { refPath: CH }, event_name: "AshServerRpcProbe", position: { x: 0, y: 2400 } });
    const fn = await call("create_node", { graph, type_id: "CallFunction|AshRpcCountUp", pos: { x: 400, y: 2400 } });
    const ei = await info(ev), fi = await info(fn);
    await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
    console.log("ASH-RPC Ereignis AshServerRpcProbe angelegt");
  }
  await call("compile_blueprint", { blueprint: { refPath: CH }, warnings_as_errors: false });
  // Python-Aufrufe laufen ausserhalb des Netz-Zusammenhangs des Client-Fensters -> Server-Befehle kommen nicht an.
  // Darum startet AshRpcProbe nur einen Timer; AshRpcProbeNow schickt den Befehl im normalen Spielablauf.
  await writeFn(CH, "AshRpcProbeNow", [], `(fn AshRpcProbeNow ()
  (CallFunction|AshServerRpcProbe))`);
  await writeFn(CH, "AshRpcProbe", [], `(fn AshRpcProbe ()
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshRpcProbeNow" :Time 0.1 :bLooping false))`);
  await compile(CH);
  console.log("ASH-RPC Probe gebaut");
}
