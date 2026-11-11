// Meldungen bleiben nicht mehr stehen (Handtest S7even 07.10.: gelbe Meldungen aus dem Werkbank-Fenster blieben auf dem Bildschirm).
// Ursache: ESRPG UI_EventMessage verschwindet erst am Ende seiner Einblend-Animation (ShowAnimationEnds -> OnRemoved); entsteht die
// Meldung bei offenem Fenster (HUD ausgeblendet), läuft die Animation nie (gemessen: 11 Meldungen, IsAnimationPlaying false, Zeit 0).
// Abhilfe in ESRPG UI_EventMessage (Eintrag docs/esrpg-changes.md): nach PlayAnimation im Ereignis StartShowAnimation ein Zeitgeber
// 5,5 s -> ShowAnimationEnds (Welt-Zeitgeber laufen auch für unsichtbare Widgets). Doppelt ausgelöst schadet nicht:
// UI_HUD.EventMessageRemoved = RemoveFromParent + RemoveItem. Einfügen per Knoten (der Ereignis-Graph geht per DSL nicht verlustfrei).
// Editor offen, kein Play. Aufruf (Git Bash): MSYS_NO_PATHCONV=1 node Tools/add_message_expire.mjs   (mehrfach ausführbar)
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
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const W = "/Game/EasySurvivalRPG/Blueprints/UserInterface/Elements/UI_EventMessage.UI_EventMessage";
const graph = { refPath: `${W}:EventGraph` };
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };

if ((await call("find_nodes", { graph, title: "SetTimerbyFunctionName" })).length) {
  console.log("ASH-MSGEXPIRE Zeitgeber schon da");
} else {
  const play = (await call("find_nodes", { graph, title: "PlayAnimation" }))[0];
  if (!play) throw new Error("PlayAnimation-Knoten nicht gefunden");
  const timer = await call("create_node", { graph, type_id: "Utilities|Time|SetTimerbyFunctionName", pos: { x: 900, y: 300 } });
  const pi = await info(play), ti = await info(timer);
  await call("connect_pins", { output_pin: pin(play, "out", idx(pi.output_pins, "then")), input_pin: pin(timer, "in", idx(ti.input_pins, "execute")) });
  await call("set_pin_value", { pin: pin(timer, "in", idx(ti.input_pins, "FunctionName")), value: "ShowAnimationEnds" });
  await call("set_pin_value", { pin: pin(timer, "in", idx(ti.input_pins, "Time")), value: "5.5" });
  console.log("ASH-MSGEXPIRE Zeitgeber 5,5 s -> ShowAnimationEnds eingefügt");
}
await call("compile_blueprint", { blueprint: { refPath: W }, warnings_as_errors: true });
console.log(await call("read_graph_dsl", { graph }));
