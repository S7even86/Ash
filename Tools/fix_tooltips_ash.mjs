// Roboto raus (Platz 13, 01.11.): tauscht in den fertigen Fenstern nur die Knoten SetToolTipText gegen BFL_AshUI.SetAshTip, alle anderen Knoten bleiben.
// add_windows.mjs erzeugt dieselben Aufrufe (TIP), die Funktionen dort nicht deswegen neu schreiben: Sie tragen Änderungen anderer Skripte.
// Dazu der Designer-Tooltip von BtnFill an Brunnen und Wasserspeicher: SetAshTip ohne Text (übernimmt den Designer-Text) am Beginn von InitContainerWidget_BPI.
// Aufruf (Editor offen, kein Play, Oberfläche Englisch): MSYS_NO_PATHCONV=1 node Tools/fix_tooltips_ash.mjs   Speichert nicht. Wiederholbar.
const url = "http://127.0.0.1:8000/mcp";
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
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c.slice(0, 800)}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const named = (pins, name) => { const p = pins.find(q => q.name === name); if (!p) throw new Error(`Pin ${name} fehlt: ${pins.map(q => q.name)}`); return p; };
const pinId = (node, dir, pins, name) => ({ direction: dir, index_id: pins.findIndex(q => q.name === name), node });

const FENSTER = "/Game/Ash/UI/Windows", UI = "/Game/Ash/UI";
const ZIELE = [[`${FENSTER}/WBP_AshInvFilter.WBP_AshInvFilter`, ["EventGraph", "SetCraftMode"]], [`${FENSTER}/WBP_AshFigure.WBP_AshFigure`, ["EventGraph"]], [`${UI}/WBP_AshHUD.WBP_AshHUD`, ["RefreshSelected"]]];

async function tausche(bp, name) {
  const graph = { refPath: `${bp}:${name}` };
  let zahl = 0;
  for (const n of await call("find_nodes", { graph, title: "" })) {
    const alt = await info(n);
    if (!(alt.input_pins ?? []).some(p => p.name === "InToolTipText")) continue;
    const vor = named(alt.input_pins, "execute").connected_pins ?? [], nach = named(alt.output_pins, "then").connected_pins ?? [];
    const ziel = named(alt.input_pins, "self"), text = named(alt.input_pins, "InToolTipText");
    if (!(ziel.connected_pins ?? []).length) throw new Error(`${name}: SetToolTipText ohne Ziel`);
    await call("delete_node", { node: n });
    const neu = await call("create_node", { graph, type_id: "Class|BFLAshUI|SetAshTip", pos: { x: alt.pos?.x ?? 0, y: alt.pos?.y ?? 0 } });
    const ni = await info(neu);
    const ein = name_ => pinId(neu, "EGPD_Input", ni.input_pins, name_), aus = name_ => pinId(neu, "EGPD_Output", ni.output_pins, name_);
    for (const c of vor) await call("connect_pins", { output_pin: c, input_pin: ein("execute") });
    for (const c of nach) await call("connect_pins", { output_pin: aus("then"), input_pin: c });
    await call("connect_pins", { output_pin: ziel.connected_pins[0], input_pin: ein("Target") });
    if ((text.connected_pins ?? []).length) await call("connect_pins", { output_pin: text.connected_pins[0], input_pin: ein("Tip") });
    else await call("set_pin_value", { pin: ein("Tip"), value: text.value ?? "" });
    zahl++;
  }
  console.log(`ASH-TIP ${bp.split(".").pop()}.${name}: ${zahl} getauscht`);
}

for (const [bp, graphen] of ZIELE) {
  for (const g of graphen) await tausche(bp, g);
  await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false });
}

for (const W of [`${UI}/WBP_AshWellContainer.WBP_AshWellContainer`, `${UI}/WBP_AshWaterStorageContainer.WBP_AshWaterStorageContainer`]) {
  const graph = { refPath: `${W}:InitContainerWidget_BPI` };
  const nodes = await call("find_nodes", { graph, title: "" });
  let schon = false, eintritt = null;
  for (const n of nodes) {
    if (/FunctionEntry/.test(n.refPath)) eintritt = n;
    const i = await info(n);
    if (/VariableGet/.test(n.refPath)) { if (!(i.output_pins ?? []).some(p => (p.connected_pins ?? []).length)) await call("delete_node", { node: n }); continue; }   // Rest eines abgebrochenen Laufs
    if (i.input_pins?.some(p => p.name === "Tip")) {
      if ((named(i.input_pins, "execute").connected_pins ?? []).length) schon = true;
      else await call("delete_node", { node: n });
    }
  }
  if (schon) { console.log(`ASH-TIP ${W.split(".").pop()}: schon drin`); continue; }
  const ei = await info(eintritt);
  const danach = named(ei.output_pins, "then").connected_pins ?? [];
  const neu = await call("create_node", { graph, type_id: "Class|BFLAshUI|SetAshTip", pos: { x: 300, y: -300 } });
  const knopf = await call("create_node", { graph, type_id: `Variables|${W.split(".").pop()}|GetBtnFill`, pos: { x: 0, y: -200 } });
  const [ni, ki] = await call("get_node_infos", { nodes: [neu, knopf] });
  await call("connect_pins", { output_pin: pinId(knopf, "EGPD_Output", ki.output_pins, ki.output_pins[0].name), input_pin: pinId(neu, "EGPD_Input", ni.input_pins, "Target") });
  for (const c of danach) await call("connect_pins", { output_pin: pinId(neu, "EGPD_Output", ni.output_pins, "then"), input_pin: c });
  await call("connect_pins", { output_pin: pinId(eintritt, "EGPD_Output", ei.output_pins, "then"), input_pin: pinId(neu, "EGPD_Input", ni.input_pins, "execute") });
  await call("compile_blueprint", { blueprint: { refPath: W }, warnings_as_errors: false });
  console.log(`ASH-TIP ${W.split(".").pop()}: BtnFill über SetAshTip`);
}
console.log("ASH-TIP fertig");
