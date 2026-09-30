// Paket 2 Nacharbeit: BP_AshPlayerCharacter – grobe Gesichts-Stufen ohne aufgemalte Haare.
// Ursache (Test Woche 3, 30.09.): Der „Optimized“-Zusammenbau hat nur die Original-Gesichts-LODs 1/3/5/7. Ab Original-LOD2
// malt Epic die Frisur in die Kopfhaut-Texturen (T_Head_LOD3_*, T_Head_LOD5to7_*; WI_Hair_S_BrushCut GroomTextureMinLOD=2),
// passend zu Haar-Karten/Helm (Epic-Zuordnung 1,3,5,7). Wir zeigen auf allen Stufen echte Haare (Zuordnung 1,1,1,1,
// Entscheidung S7even „Weg A“) -> dort lagen echte über aufgemalten Haaren (dunkler, dichter, „verschoben“, ab ca. 3,3 m).
// Lösung: Funktion UseUnbakedScalpSkin gibt den Slots head_LOD3/head_LOD57 des Gesichts die Haut von head_LOD1 (ohne Haare);
// per Slot-Name, gilt für jedes MetaHuman-Gesicht (auch MH_Ash_F). Aufruf im Konstruktions-Skript nach SetupMetaHuman.
// Mehrfach ausführbar: legt nur an, was fehlt. Aufruf: node Tools/add_unbaked_scalp_skin.mjs (Editor + MCP-Server, kein Play),
// danach kompilieren/speichern (macht das Skript: compile_blueprint; Speichern über Tools/ue_remote.py save_loaded_asset).
// Prüfung: python Tools/ue_remote.py G:/Game/Tools/check_player_hair.py -> Log „ASH-HAIRCHECK PASSED“.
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
const skin0 = `(Rendering|Material|GetMaterial :self (Variables|Default|GetMHFace) :ElementIndex (Rendering|Material|GetMaterialIndex :self (Variables|Default|GetMHFace) :MaterialSlotName "head_LOD1_shader_shader"))`;
const FN = `(fn UseUnbakedScalpSkin ()
  ; Grobe Gesichts-Stufen (Original-LOD3, LOD5-7) haben die Frisur in die Kopfhaut gemalt (fuer Epics Haar-Karten/Helm).
  ; Wir zeigen dort echte Haare (LODSync-Zuordnung 1,1,1,1) -> Haut der Stufe 0 ohne aufgemalte Haare verwenden.
  (Rendering|Material|SetMaterialbyName :self (Variables|Default|GetMHFace) :MaterialSlotName "head_LOD3_shader_shader" :Material ${skin0})
  (Rendering|Material|SetMaterialbyName :self (Variables|Default|GetMHFace) :MaterialSlotName "head_LOD57_shader_shader" :Material ${skin0}))`;
const fnGraph = `${BP}:UseUnbakedScalpSkin`;
let fnDsl = "";
try { fnDsl = await call("read_graph_dsl", { graph: { refPath: fnGraph } }); } catch { fnDsl = ""; }
if (!fnDsl || !fnDsl.includes("head_LOD57_shader_shader")) {
  if (!fnDsl) await call("add_function_graph", { blueprint: { refPath: BP }, graph_name: "UseUnbakedScalpSkin" });
  await call("write_graph_dsl", { graph: { refPath: fnGraph }, code: FN });
  console.log("ASH-SCALP Funktion UseUnbakedScalpSkin angelegt");
} else {
  console.log("ASH-SCALP Funktion vorhanden");
}

// 2) Aufruf im Konstruktions-Skript nach SetupMetaHuman
const csGraph = `${BP}:UserConstructionScript`;
const cs = await call("read_graph_dsl", { graph: { refPath: csGraph } });
if (!cs.includes("UseUnbakedScalpSkin")) {
  // Ganzes Skript per DSL neu schreiben geht nicht („|Parent:ConstructionScript does not exist“) -> Knoten anhängen
  if (!/\(\|Parent:ConstructionScript\)\s*\(CallFunction\|SetupMetaHuman\)\)\s*$/.test(cs)) throw new Error("ASH-SCALP: Konstruktions-Skript unerwartet:\n" + cs);
  const [setup] = await call("find_nodes", { graph: { refPath: csGraph }, title: "SetupMetaHuman" });
  const cn = await call("create_node", { graph: { refPath: csGraph }, type_id: "CallFunction|UseUnbakedScalpSkin", pos: { x: 900, y: 0 } });
  // SetupMetaHuman-Pins: Ausgang 0 then; Aufruf-Pins: Eingang 0 execute
  await call("connect_pins", { output_pin: { direction: "EGPD_Output", index_id: 0, node: setup }, input_pin: { direction: "EGPD_Input", index_id: 0, node: cn } });
  console.log("ASH-SCALP Aufruf im Konstruktions-Skript ergänzt");
} else {
  console.log("ASH-SCALP Aufruf vorhanden");
}
console.log(await call("read_graph_dsl", { graph: { refPath: fnGraph } }));
console.log(await call("read_graph_dsl", { graph: { refPath: csGraph } }));

// 3) Kompilieren (Speichern separat)
await call("compile_blueprint", { blueprint: { refPath: BP } });
console.log("ASH-SCALP kompiliert");
