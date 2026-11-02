// Glasflasche (02.11.): schreibt nur BFL_AshUI.StyleSlot neu, Wortlaut aus Tools/add_windows.mjs (dort steht die eine Quelle; der ganze Schritt bfl würde alle Funktionen neu schreiben).
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_flaschen_symbol.mjs   (Editor offen, kein Play). Speichern danach nur BFL_AshUI, siehe Tools/glasflasche_tabelle.py speichern.
import { readFileSync } from "node:fs";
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
async function call(tool, args) {
  const res = await rpc({ jsonrpc: "2.0", id: id++, method: "tools/call", params: { name: "call_tool", arguments: { toolset_name: BT, tool_name: tool, arguments: args } } }, init.session);
  const c = res.json.result?.content?.[0]?.text ?? JSON.stringify(res.json.error);
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const BFL = "/Game/Ash/Core/BFL_AshUI.BFL_AshUI";
const m = readFileSync("G:/Game/Tools/add_windows.mjs", "utf8").match(/writeFn\(BFL, "StyleSlot", `([\s\S]*?)`\);/);
if (!m || m[1].includes("${")) throw new Error("StyleSlot in add_windows.mjs nicht gefunden");
const graph = { refPath: `${BFL}:StyleSlot` };
const alt = await call("find_nodes", { graph, title: "" });
for (const n of alt) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
await call("write_graph_dsl", { graph, code: m[1] });
await call("compile_blueprint", { blueprint: { refPath: BFL }, warnings_as_errors: true });
console.log(`ASH-FLASCHE StyleSlot neu geschrieben (vorher ${alt.length} Knoten), übersetzt`);
