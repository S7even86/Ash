// Blueprint lesen (nur lesen): Graphen auflisten oder einen Graphen als DSL ausgeben.
// Aufruf (Git Bash): MSYS_NO_PATHCONV=1 node Tools/ash_dsl_read.mjs <Blueprint-Pfad ohne .Name> [Graph]
//   ohne Graph: Liste der Graphen;  mit Graph: dessen DSL.  Editor offen.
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
const [bpPath, graph] = process.argv.slice(2);
const bp = `${bpPath}.${bpPath.split("/").pop()}`;
if (!graph) console.log((await call("list_graphs", { blueprint: { refPath: bp } })).map(g => g.refPath.split(":").pop()).join(String.fromCharCode(10)));
else console.log(await call("read_graph_dsl", { graph: { refPath: `${bp}:${graph}` } }));
