// Eingangs-Pins aller Knoten eines Graphen ausgeben (nur lesen) – für DSL-Aufrufe mit benannten Eingängen.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/ash_pins.mjs <Blueprint-Pfad ohne .Name> <Graph> [Filter]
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
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const [bp, g, filter = ""] = process.argv.slice(2);
const graph = { refPath: `${bp}.${bp.split("/").pop()}:${g}` };
for (const n of await call("find_nodes", { graph, title: "" })) {
  if (!n.refPath.includes(filter)) continue;
  const i = (await call("get_node_infos", { nodes: [n] }))[0];
  console.log(i.type_id ?? n.refPath.split(".").pop(), "| ein:", (i.input_pins || []).map(p => p.name).join(", "), "| aus:", (i.output_pins || []).map(p => p.name).join(", "));
  // ASH_LINKS=1: Verbindungen der Ausgänge mit ausgeben (Ziel-Knoten)
  if (process.env.ASH_LINKS) for (const o of i.output_pins || []) for (const c of o.connected_pins || []) {
    const t = (await call("get_node_infos", { nodes: [c.node] }))[0];
    console.log("   ", o.name, "->", t.type_id ?? c.node.refPath.split(".").pop());
  }
}
