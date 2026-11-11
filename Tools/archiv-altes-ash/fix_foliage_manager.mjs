// ESRPG BP_FoliageManagerComponent für World Partition (02.10.2026, Befund Tools/check_foliage_resources.py):
// ESRPG merkt sich genau einen InstancedFoliageActor (den letzten gefundenen). Mit World Partition hat jede 32-m-Zelle
// ihren eigenen (L_AshValley: 924) → beim Mitspieler verschwand die gemalte Pflanze nicht (doppelter Baum) und eine nicht
// gefällte Pflanze kam nach 60 s nicht zurück (für immer weg).
// Neu (nur diese zwei Funktionen, Signatur gleich):
//   RemoveInstanceInTransform: sucht in allen Foliage-Actors.
//   AddInstanceInTransform: legt die Instanz im Foliage-Actor der Zelle an, die den Ort enthält (Zellmitte ±1600 cm);
//     gibt es keinen (Karte ohne World Partition, ein einziger Foliage-Actor), im ersten mit diesem Bauteil.
// Sicherung: Ash/Saved/VendorBackup/2026-10-02/BP_FoliageManagerComponent.uasset; Eintrag docs/esrpg-changes.md.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/fix_foliage_manager.mjs (Editor offen, kein Play), danach speichern
// (Tools/setup_foliage_resources.py speichert es mit).
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const FM = "/Game/EasySurvivalRPG/Blueprints/Components/BP_FoliageManagerComponent.BP_FoliageManagerComponent";
const IFA = "/Script/Foliage.InstancedFoliageActor";
const HALF_CELL = "1600.0";   // halbe Zellgröße der Foliage-Partition (World Settings: 3200 cm)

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
async function rewrite(name, code) {
  const graph = { refPath: `${FM}:${name}` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-FOLFIX ${name}:\n${await call("read_graph_dsl", { graph })}`);
}
const ADD_TO = comp => `(Components|InstancedStaticMesh|AddInstance ${comp} Transform true)`;

await rewrite("RemoveInstanceInTransform", `(fn RemoveInstanceInTransform (InstancedClass Transform)
  ; Ash 02.10.: in allen Foliage-Actors suchen (World Partition: einer je Zelle), nicht nur im gemerkten
  (Variables|Default|SetLocalTransform Transform)
  (for ifa (Actor|GetAllActorsOfClass "${IFA}")
    (for comp (Actor|GetComponentsByClass ifa InstancedClass)
      (if (== (Utilities|GetClass comp) InstancedClass)
        (for idx (Components|InstancedStaticMesh|GetInstancesOverlappingSphere comp (.location Transform))
          (if (Class|BPInstancedComponentBase|CheckEqualTransforms comp (Components|InstancedStaticMesh|GetInstanceTransform comp idx true) (Variables|Default|GetLocalTransform) 5.0)
            (Class|BPInstancedComponentBase|RemoveInstanceDelayed comp idx)
            (return true)))))))`);

await rewrite("AddInstanceInTransform", `(fn AddInstanceInTransform (InstancedClass Transform)
  ; Ash 02.10.: Instanz im Foliage-Actor der Zelle anlegen, die den Ort enthaelt (World Partition);
  ; sonst im ersten Foliage-Actor mit diesem Bauteil (Karte ohne World Partition)
  (bind ifas (Actor|GetAllActorsOfClass "${IFA}"))
  (for ifa ifas
    (bind d (- (.location Transform) (Transformation|GetActorLocation ifa)))
    (if (and (<= (Math|Float|Absolute(Float) (.x d)) ${HALF_CELL}) (and (<= (Math|Float|Absolute(Float) (.y d)) ${HALF_CELL}) (<= (Math|Float|Absolute(Float) (.z d)) ${HALF_CELL})))
      (for comp (Actor|GetComponentsByClass ifa InstancedClass)
        (if (== (Utilities|GetClass comp) InstancedClass)
          ${ADD_TO("comp")}
          (return true)))))
  (for ifa2 ifas
    (for comp2 (Actor|GetComponentsByClass ifa2 InstancedClass)
      (if (== (Utilities|GetClass comp2) InstancedClass)
        ${ADD_TO("comp2")}
        (return true)))))`);
await call("compile_blueprint", { blueprint: { refPath: FM }, warnings_as_errors: false });
console.log("ASH-FOLFIX kompiliert");
