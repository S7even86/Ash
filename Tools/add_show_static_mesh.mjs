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

// AC_AshShowStaticMesh (Tools/setup_show_static_mesh.py legt an und hängt an Werkbank/Truhe): ESRPG blendet nach dem Bauen das
// Standmodell aus und zeigt das Skelett (UpdateBuildedMeshes im Eltern-BeginPlay); die Ash-Kinder haben kein Skelett mehr.
// Das Bauteil blendet 0,1 s nach dem Start das Standmodell des Besitzers wieder ein und versteckt das Skelett-Bauteil.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_show_static_mesh.mjs   (Editor offen, kein Play), danach setup_show_static_mesh.py
const BP = "/Game/Ash/Items/AC_AshShowStaticMesh.AC_AshShowStaticMesh";
const blueprint = { refPath: BP };
const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
if (!graphs.includes("ShowMesh")) await call("add_function_graph", { blueprint, graph_name: "ShowMesh" });
{
  const graph = { refPath: `${BP}:ShowMesh` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(fn ShowMesh ()
  ; jeder Rechner, 0,1 s nach BeginPlay (nach ESRPGs UpdateBuildedMeshes): Standmodell an, Skelett-Bauteil aus
  (bind owner (Components|GetOwner))
  (bind sm (Actor|GetComponentByClass :self owner :ComponentClass "/Script/Engine.StaticMeshComponent"))
  (Utilities|IsValid sm
    (:"Is Valid"
      (Development|SetHiddenInGame sm false true)
      (bind sk (Actor|GetComponentByClass :self owner :ComponentClass "/Script/Engine.SkeletalMeshComponent"))
      (Utilities|IsValid sk
        (:"Is Valid"
          (Development|SetHiddenInGame sk true true))))))` });
}
{
  const graph = { refPath: `${BP}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ShowMesh" :Time 0.1 :bLooping false))` });
}
await call("compile_blueprint", { blueprint, warnings_as_errors: false });
console.log("ASH-SHOWMESH fertig – jetzt Tools/setup_show_static_mesh.py (speichern)");
