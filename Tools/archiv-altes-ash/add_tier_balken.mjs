// Platz 12, 1.11. (S7even): Tiere zeigen den Balken nur bei Treffer oder Zielaufschaltung. Schreibt nur AC_AshLockOn.UpdateBarsLocal neu (Quelle: add_lockon.mjs), danach Tools/setup_tier_balken.py.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_tier_balken.mjs   (Editor offen, kein Play)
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
const LO = "/Game/Ash/Systems/Combat/AC_AshLockOn.AC_AshLockOn";
const BASE = "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Base.BP_Character_Base_C";
const T = n => `(Variables|Ash|Combat|Get${n})`;
const V = n => `(Variables|Default|Get${n})`;
const quelle = readFileSync("G:/Game/Tools/add_lockon.mjs", "utf8");
const m = quelle.match(/await writeFn\(LO, "UpdateBarsLocal", \[\], `([\s\S]*?)`\);/);
const code = eval("`" + m[1] + "`");
const graph = { refPath: `${LO}:UpdateBarsLocal` };
for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
await call("write_graph_dsl", { graph, code });
await call("compile_blueprint", { blueprint: { refPath: LO }, warnings_as_errors: true });
console.log("ASH-TIERBALKEN UpdateBarsLocal geschrieben");
