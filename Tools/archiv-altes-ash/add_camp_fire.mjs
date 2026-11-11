// Dauerfeuer (02.10.2026, Lagerfeuer im Banditenlager, Tools/place_camp_fire.py): Regen löscht Lagerfeuer mit Tag
// "AshDauerfeuer" nicht. Schreibt BP_AshWeatherManager.ExtinguishFireIfOpen neu (sonst gleich wie in Tools/add_paket6.mjs).
// ACHTUNG: Tools/add_paket6.mjs schreibt ExtinguishFireIfOpen ohne diese Ausnahme – nach einem erneuten Lauf dieses Skript
// wieder ausführen. Ablauf: MSYS_NO_PATHCONV=1 node Tools/add_camp_fire.mjs (Editor offen, kein Play), danach
// Tools/place_camp_fire.py (setzt das Feuer und speichert auch den Wettermanager).
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager.BP_AshWeatherManager";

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

const graph = { refPath: `${MANAGER}:ExtinguishFireIfOpen` };
for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
await call("write_graph_dsl", { graph, code: `(fn ExtinguishFireIfOpen (Fire)
  ; Strahl von knapp ueber dem Feuer nach oben; das Feuer selbst zaehlt nicht als Dach.
  ; Dauerfeuer (Tag AshDauerfeuer, z. B. Banditenlager) loescht der Regen nicht.
  (bind burning (Interfaces|BPIInteractionObject|IsTurnedonBPI(Message) :self Fire))
  (if (and burning (not (Actor|ActorHasTag :self Fire :Tag "AshDauerfeuer")))
    (bind loc (Transformation|GetActorLocation :self Fire))
    (bind (hit blocked) (Collision|LineTraceByChannel
      :Start (+ loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 60.0))
      :End (+ loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (Variables|Ash|Tuning|GetFireShelterHeight)))
      :ActorsToIgnore (Utilities|Array|MakeArray Fire)))
    (if (not blocked)
      (Interfaces|BPIInteractionObject|TryTurnOffBPI(Message) :self Fire))))` });
await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: true });
console.log("ASH-CAMPFIRE ExtinguishFireIfOpen:", await call("read_graph_dsl", { graph }));
