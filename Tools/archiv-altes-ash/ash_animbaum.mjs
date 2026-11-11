// AnimGraph als Baum ab der Ausgangs-Pose rückwärts ausgeben (nur lesen) – wo wird was eingemischt?
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/ash_animbaum.mjs <ABP-Pfad ohne .Name> [Tiefe=8]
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
const [bp, tiefe = "8"] = process.argv.slice(2);
const graph = { refPath: `${bp}.${bp.split("/").pop()}:AnimGraph` };
const cache = new Map();
const info = async n => { if (!cache.has(n.refPath)) cache.set(n.refPath, (await call("get_node_infos", { nodes: [n] }))[0]); return cache.get(n.refPath); };
const nodes = await call("find_nodes", { graph, title: "" });
const root = nodes.find(n => /AnimGraphNode_Root/.test(n.refPath));
const seen = new Set();
async function zeig(n, d, pinName) {
  const i = await info(n);
  const name = n.refPath.split(".").pop();
  const werte = (i.input_pins || []).filter(p => p.value && !p.connected_pins?.length && !/Pose|execute/.test(p.name)).map(p => `${p.name}=${p.value}`).join(" ").slice(0, 90);
  console.log(`${"  ".repeat(d)}${pinName ? pinName + " <- " : ""}${i.type_id || name} [${name}] ${werte}`);
  if (seen.has(n.refPath) || d >= +tiefe) { if (seen.has(n.refPath)) console.log(`${"  ".repeat(d + 1)}(schon gezeigt)`); return; }
  seen.add(n.refPath);
  for (const p of i.input_pins || []) for (const c of p.connected_pins || []) await zeig(c.node, d + 1, p.name);
  // Zwischenspeicher: Usecachedpose'X' -> dem SaveCachedPose-Knoten mit demselben Namen folgen (15.10.)
  const cp = (i.type_id || "").match(/Usecachedpose'(.+)'/);
  if (cp) for (const s of nodes.filter(x => /SaveCachedPose/.test(x.refPath)))
    if (((await info(s)).type_id || "").includes(`'${cp[1]}'`)) await zeig(s, d + 1, "Speicher");
}
await zeig(root, 0, "");
