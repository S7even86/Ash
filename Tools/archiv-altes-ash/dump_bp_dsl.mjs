// Liest alle Graphen eines oder mehrerer Blueprints als DSL in eine Textdatei (nur lesen, ändert nichts).
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/dump_bp_dsl.mjs <Ausgabedatei> /Game/Pfad/BP_A /Game/Pfad/BP_B ...
import { writeFileSync } from "node:fs";
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
async function rpc(body, session) {
  const r = await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", ...(session ? { "mcp-session-id": session } : {}) }, body: JSON.stringify(body) });
  const text = await r.text(); const m = text.match(/data: (.*)/);
  return { session: r.headers.get("mcp-session-id"), json: JSON.parse(m ? m[1] : text) };
}
const init = await rpc({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "ash-cli", version: "1" } } });
let id = 10;
async function call(tool, args) {
  const res = await rpc({ jsonrpc: "2.0", id: id++, method: "tools/call", params: { name: "call_tool", arguments: { toolset_name: BT, tool_name: tool, arguments: args } } }, init.session);
  const c = res.json.result?.content?.[0]?.text ?? JSON.stringify(res.json.error);
  if (res.json.result?.isError || res.json.error) return `FEHLER ${tool}: ${c.slice(0, 300)}`;
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const [out, ...paths] = process.argv.slice(2);
let text = "";
for (const p of paths) {
  const name = p.split("/").pop();
  const bp = { refPath: `${p}.${name}` };
  const parent = await call("get_parent", { blueprint: bp });
  const vars = await call("list_variables", { blueprint: bp });
  text += `\n######## ${name}  (Eltern: ${parent?.refPath ?? JSON.stringify(parent)})\n# Variablen: ${JSON.stringify(vars)}\n`;
  const graphs = await call("list_graphs", { blueprint: bp });
  for (const g of Array.isArray(graphs) ? graphs : []) {
    const dsl = await call("read_graph_dsl", { graph: g });
    text += `\n--- ${g.refPath.split(":").pop()}\n${typeof dsl === "string" ? dsl : JSON.stringify(dsl)}\n`;
  }
}
writeFileSync(out, text);
console.log(`geschrieben: ${out} (${text.length} Zeichen)`);
