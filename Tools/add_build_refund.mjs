// Zerstören gibt Rohstoffe zurück (S7even 07.10., Hausteile als Gegenstände): Hammer „Aufheben“ gibt das Teil zurück
// (Pickup-Handle, Tools/ash_tables/apply_build_items.py), „Zerstören“ die Zutaten seines Rezepts (Inventar, sonst vor die Füße).
// ESRPG-Änderung in BP_BuildingComponent (Eintrag docs/esrpg-changes.md): neue Funktion AshRefundDestruct, ein Aufruf in
// TryDestruct (läuft auf dem Server) nach der Besitz-Prüfung und vor CompleteRemove. Schaden durch Gegner gibt nichts.
// Zuordnung Bauzeile -> Rezept: Variablen AshRefundRows/AshRefundRecipes, danach Tools/setup_build_refund.py (build_refund.json).
// Editor offen, kein Play, Oberfläche Englisch. Aufruf (Git Bash): MSYS_NO_PATHCONV=1 node Tools/add_build_refund.mjs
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
const graphNames = async bp => (await call("list_graphs", { blueprint: { refPath: bp } })).map(g => g.refPath.split(":").pop());
async function writeFn(bp, name, params, code) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else {
    const g = await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
    for (const [pn, pt] of params) await call("add_object_function_param", { graph: g, param_name: pn, object_class: { refPath: pt }, input_param: true });
  }
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-REFUND Funktion ${name} geschrieben`);
}

const BC = "/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent.BP_BuildingComponent";
const BASE_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Base/BP_Building_BaseObject.BP_Building_BaseObject_C";
const RECIPES = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints.DT_Blueprints";
// Listen-Variablen (gleich lang, Standardwerte setzt Tools/setup_build_refund.py aus build_refund.json)
const have = await call("list_variables", { blueprint: { refPath: BC } });
for (const v of ["AshRefundRows", "AshRefundRecipes"])
  if (!have.includes(v)) await call("add_variable", { blueprint: { refPath: BC }, name: v, type_name: "name", container_type: "array" });

// 1.11. (S7even, Platz 12): Inhalt eines zerstörten Bauteils mit Behälter (Stall, Truhe, Trog) fällt als Beutel, leere Behälter hinterlassen nichts
await writeFn(BC, "AshAbrissBeutel", [["TargetObject", BASE_C]], `(fn AshAbrissBeutel (TargetObject)
  (Utilities|Casting|CastToBP_ContainerComponent :Object (Actor|GetComponentByClass :self TargetObject :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent.BP_ContainerComponent_C")
    (:then
      (bind cc (Utilities|Casting|CastToBP_ContainerComponent :Object (Actor|GetComponentByClass :self TargetObject :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent.BP_ContainerComponent_C")))
      (bind items (Container|Items|GetValidItems cc))
      (if (Utilities|Array|IsValidIndex items 0)
        (bind sack (Game|SpawnActorfromClass :Class "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer.BP_LootContainer_C"
          :SpawnTransform (Math|Transform|MakeTransform :Location (+ (Transformation|GetActorLocation :self TargetObject) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 50.0)))
          :CollisionHandlingOverride "AlwaysSpawn"))
        (LootContainer|AddRealItemsToContainer sack items)))
    (:CastFailed)))`);
await writeFn(BC, "AshRefundDestruct", [["TargetObject", BASE_C]], `(fn AshRefundDestruct (TargetObject)
  ; Server: Zutaten des Rezepts der zerstörten Bauzeile an den Spieler (Inventar, sonst vor die Füße)
  ; 28.10. Ziel merken: BP_Building_BaseObject.AshEinsturzErstatten überspringt es (Variable AshLetztesZiel: setup_einsturz_erstattung.py)
  (Variables|Default|SetAshLetztesZiel TargetObject)
  (CallFunction|AshAbrissBeutel :TargetObject TargetObject)
  (bind (dt row) (Utilities|Struct|BreakDataTableRowHandle (Class|BPBuildingBaseObject|GetBuildingObjectHandle :self TargetObject)))
  (bind idx (Utilities|Array|FindItem (Variables|Default|GetAshRefundRows) row))
  (if (>= idx 0)
    (bind bp (ItemsLibrary|Utility|Other|GetBlueprintFromHandle :BlueprintHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${RECIPES}" :RowName (Utilities|Array|Get(acopy) (Variables|Default|GetAshRefundRecipes) idx))))
    (bind (bid nm d ic res req rt xp tags) (Utilities|Struct|BreakSTRBlueprint bp))
    (bind ch (Utilities|Casting|CastToBP_Character_Player :Object (Pawn|GetControlledPawn :self (Variables|State|GetPlayerController)))
      (:then
        (Container|Items|TryAddItemsorDrop :self (Class|BPCharacterPlayer|GetInventoryContainer :self ch) :Items req))
      (:CastFailed))))`);

// TryDestruct wie ESRPG (gelesen 07.10.), nur die Zeile AshRefundDestruct vor CompleteRemove ergänzt
await writeFn(BC, "TryDestruct", [], `(fn TryDestruct (TargetObject)
  (bind _self self)
  (bind _localbuildingobject (Variables|Default|GetLocalBuildingObject))
  (bind _output_get (Variables|Default|SetLocalBuildingObject TargetObject))
  (Utilities|IsValid _output_get
    (:"Is Valid"
      (bind _result (BuildingObject|Base|CheckClaim _output_get (Variables|State|GetPlayerController)))
      (if _result
        (CallFunction|AshRefundDestruct :TargetObject _output_get)
        (BuildingObject|Remove|CompleteRemove _output_get (Variables|State|GetPlayerController) true)
        (CallFunction|SendBuildingMessage(Client) :BuildingMode "NewEnumerator4" :InteractionResult true :Message "NSLOCTEXT(\\"[4B348E4E414B62E0465AF8893D6FD261]\\", \\"E0DEB5994307DF9C63B20E821791BB26\\", \\"Destruction completed!\\")")
        (Dispatchers|CallOnBuildingInteractionCompleted :BuildingComponent _self :BuildingMode "NewEnumerator4" :BuildingObject _localbuildingobject)
        (Dispatchers|CallOnDestructionCompleted :BuildingComponent _self :BuildingObject _localbuildingobject)
        (return true)
        (else
          (CallFunction|SendBuildingMessage(Client) :BuildingMode "NewEnumerator4" :InteractionResult false :Message "NSLOCTEXT(\\"[4B348E4E414B62E0465AF8893D6FD261]\\", \\"19C27088490B45A87EC136BF6614F9BC\\", \\"You can\\'t destruct the target object.\\")")
          (return false))))
    (:"Is Not Valid")))`);
await call("compile_blueprint", { blueprint: { refPath: BC }, warnings_as_errors: true });
console.log("ASH-REFUND BP_BuildingComponent kompiliert");
const back = await call("read_graph_dsl", { graph: { refPath: `${BC}:TryDestruct` } });
console.log(back);
