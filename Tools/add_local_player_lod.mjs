// Paket 2 Nacharbeit: BP_AshPlayerCharacter – eigene Spielfigur immer volle Detailstufe (LOD 0).
// Ursache (Test Woche 3, 29./30.09.): Die Spielkamera (Federarm 300 cm) liegt genau an der LOD-0/1-Grenze des MetaHumans.
// Beim Loslaufen fällt die Kamera durch ihre Verzögerung auf ~360 cm zurück -> Körper/Gesicht LOD 1 -> die Haare sitzen
// auf den Wurzelpunkten des gröberen Gesichts und sehen sichtbar anders aus ("Haar-Mesh verschiebt sich", nur eigene Ansicht).
// Lösung: Funktion UpdateLocalPlayerLOD setzt MH_LODSync.ForcedLOD = lokal gesteuert ? 0 : -1 (Automatik),
// aufgerufen von "Event Controller Changed" (Server und besitzender Client; keine ESRPG-Elternklasse nutzt dieses Ereignis).
// Mehrfach ausführbar: legt nur an, was fehlt. Aufruf: node Tools/add_local_player_lod.mjs  (Editor + MCP-Server laufen,
// keine Play-Sitzung). Danach kompilieren und speichern (Tools/ue_remote.py mit compile/save) – das Skript tut das am Ende selbst.
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const BP = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";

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
  if (res.json.result?.isError) throw new Error(`${tool}: ${c}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}

// 1) Funktion
const FN = `(fn UpdateLocalPlayerLOD ()
  ; Eigene Spielfigur immer LOD 0 (Kamera 300 cm liegt an der LOD-0/1-Grenze, Kamera-Verzoegerung schiebt sie darueber).
  ; Andere Spieler: -1 = automatische Detailstufe.
  (Class|LODSyncComponent|SetForcedLOD :self (Variables|Default|GetMHLODSync) :ForcedLOD (select (Pawn|IsLocallyControlled) 0 -1)))`;
const fnGraph = `${BP}:UpdateLocalPlayerLOD`;
let fnDsl = "";
try { fnDsl = await call("read_graph_dsl", { graph: { refPath: fnGraph } }); } catch { fnDsl = ""; }
if (!fnDsl || !fnDsl.includes("SetForcedLOD")) {
  if (!fnDsl) await call("add_function_graph", { blueprint: { refPath: BP }, graph_name: "UpdateLocalPlayerLOD" });
  await call("write_graph_dsl", { graph: { refPath: fnGraph }, code: FN });
  console.log("ASH-LOCALLOD Funktion UpdateLocalPlayerLOD angelegt");
} else {
  console.log("ASH-LOCALLOD Funktion vorhanden");
}

// 2) Ereignis Controller Changed -> UpdateLocalPlayerLOD
const eg = await call("read_graph_dsl", { graph: { refPath: `${BP}:EventGraph` } });
if (!eg.includes("EventReceiveControllerChanged")) {
  const ev = await call("add_event", { blueprint: { refPath: BP }, event_name: "ReceiveControllerChanged", position: { x: 0, y: 900 } });
  const cn = await call("create_node", { graph: { refPath: `${BP}:EventGraph` }, type_id: "CallFunction|UpdateLocalPlayerLOD", pos: { x: 400, y: 900 } });
  // Ereignis-Pins: 0 OutputDelegate, 1 then; Aufruf-Pins: 0 execute
  await call("connect_pins", { output_pin: { direction: "EGPD_Output", index_id: 1, node: ev }, input_pin: { direction: "EGPD_Input", index_id: 0, node: cn } });
  console.log("ASH-LOCALLOD Ereignis Controller Changed angelegt und verbunden");
} else if (!eg.match(/EventReceiveControllerChanged[^)]*\)\s*\(CallFunction\|UpdateLocalPlayerLOD\)/)) {
  throw new Error("ASH-LOCALLOD: Ereignis vorhanden, ruft aber UpdateLocalPlayerLOD nicht auf – bitte prüfen");
} else {
  console.log("ASH-LOCALLOD Ereignis vorhanden und verbunden");
}

// 3) Kompilieren und speichern
await call("compile_blueprint", { blueprint: { refPath: BP } });
console.log("ASH-LOCALLOD kompiliert; Speichern: EditorAssetLibrary.save_loaded_asset (Tools/ue_remote.py) oder im Editor");
