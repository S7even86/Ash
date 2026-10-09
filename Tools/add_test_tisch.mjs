// Testgelände (Roadmap Schritt B, S7even 08.10.): Logik für BP_AshTestTisch (angelegt von Tools/setup_test_tisch.py).
//   AshRefill (jeder Rechner, bei Start und alle RespawnSeconds s): AshSpawnSlot für jeden Eintrag in Items. Aufräumen läuft
//   überall (ESRPG repliziert die Lage von BP_Item nicht, jeder Rechner rechnet eigene Physik), neu legen nur der Server.
//   AshSpawnSlot(Index): liegt ein ESRPG-Gegenstand BP_Item derselben DT_Items-Zeile beim Tisch (250 cm um die Mitte), wird
//   seine Physik ausgeschaltet und er mit der Unterkante auf seinen Platz der Tischplatte gestellt (ESRPG lässt Gegenstände
//   mit Physik fallen); neue erscheinen 20 cm über der Platte (TableHeight), damit sie nicht im Tisch stecken, und werden
//   1 s später aufgeräumt (AshTidy, einmaliger Zeitgeber); sonst legt ESRPG ihn neu
//   (BP_GameInstance.SpawnItems, Eintrag Items[Index] als STR_Item). Plätze nebeneinander entlang der Tisch-Längsachse (Y),
//   Abstand Spacing, Höhe TableHeight. Aufgehobenes kommt also nach höchstens RespawnSeconds wieder, für beide Spieler.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_test_tisch.mjs   (Editor offen, kein Play)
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
const BP = "/Game/Ash/Dev/Testgelaende/BP_AshTestTisch.BP_AshTestTisch";
const ITEM = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item.BP_Item_C";
const graphNames = async () => (await call("list_graphs", { blueprint: { refPath: BP } })).map(g => g.refPath.split(":").pop());

async function writeFn(name, params, code) {
  const graph = { refPath: `${BP}:${name}` };
  if ((await graphNames()).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else {
    const g = await call("add_function_graph", { blueprint: { refPath: BP }, graph_name: name });
    for (const [pn, pt] of params) await call("add_function_param", { graph: g, param_name: pn, param_type: pt, input_param: true });
  }
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-TESTTISCH Funktion ${name} geschrieben`);
}

await call("add_variable", { blueprint: { refPath: BP }, name: "Found", type_name: "bool", container_type: null }).catch(() => {});

await writeFn("AshSpawnSlot", [["Index", "int"]], `(fn AshSpawnSlot (Index)
  ; Eintrag Index: fehlt seine Sorte auf dem Tisch, über die GameInstance (ESRPG SpawnItems) auf seinen Platz legen
  (bind items (Variables|Default|GetItems))
  (bind n (Utilities|Array|Length items))
  (bind sp (Variables|Default|GetSpacing))
  (bind off (- (* (Math|Conversions|ToFloat(Integer) Index) sp) (/ (* (Math|Conversions|ToFloat(Integer) (- n 1)) sp) 2.0)))
  (bind loc (Math|Transform|TransformLocation :T (Transformation|GetActorTransform)
              :Location (Math|Vector|MakeVector :X 0.0 :Y off :Z (Variables|Default|GetTableHeight))))
  ; liegt ein Gegenstand dieser Sorte (gleiche DT_Items-Zeile) beim Tisch (250 cm um die Mitte)? Dann Physik aus und zurück auf
  ; seinen Platz (ESRPG lässt neue Gegenstände mit Physik fallen, sie verrollten oder fielen durch den Boden)
  (bind (h a c du de) (Utilities|Struct|BreakSTRItem (Utilities|Array|Get(acopy) items Index)))
  (bind (dt want) (Utilities|Struct|BreakDataTableRowHandle h))
  (bind center (Transformation|GetActorLocation))
  (Variables|Default|SetFound false)
  (for x (Actor|GetAllActorsOfClass :ActorClass "${ITEM}")
    (bind (dt2 row2) (Utilities|Struct|BreakDataTableRowHandle (Class|BPItem|GetItemHandle :self x)))
    (if (and (not (Variables|Default|GetFound))
             (and (== row2 want) (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self x) center) 250.0)))
      (Variables|Default|SetFound true)
      (Physics|SetSimulatePhysics :self (Class|BPItem|GetStaticMesh :self x) :bSimulate false)
      ; Unterkante des Gegenstands genau auf die Tischplatte (TableHeight liegt 20 cm darüber, damit nichts im Tisch erscheint)
      (bind xl (Transformation|GetActorLocation :self x))
      (bind (org ext) (Collision|GetActorBounds :self x :bOnlyCollidingComponents false :bIncludeFromChildActors false))
      (bind restZ (+ (- (.z loc) 20.0) (- (.z xl) (- (.z org) (.z ext)))))
      (Transformation|SetActorLocation :self x :NewLocation (Math|Vector|MakeVector :X (.x loc) :Y (.y loc) :Z restZ)
        :bSweep false :bTeleport true)))
  ; neu legen nur der Server; aufräumen (oben) jeder Rechner, denn ESRPG gleicht die Lage der Gegenstände nicht ab
  (if (and (not (Variables|Default|GetFound)) (Networking|HasAuthority))
    (Utilities|Array|Clear (Variables|Default|GetTmp))
    (Utilities|Array|Add (Variables|Default|GetTmp) (Utilities|Array|Get(acopy) items Index))
    (bind gi (Utilities|Casting|CastToBP_GameInstance :Object (Game|GetGameInstance))
      (:then
        (Game|SpawnItems :self gi :Items (Variables|Default|GetTmp) :Location loc :MinRange 0.0 :MaxRange 0.0 :MinHeight 0.0 :MaxHeight 0.0)
        ; 1 s später aufräumen (Physik aus, auf den Platz), bevor er weit wegrollt
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshTidy" :Time 1.0 :bLooping false))
      (:CastFailed))))`);

await writeFn("AshTidy", [], `(fn AshTidy ()
  (CallFunction|AshRefill))`);

await writeFn("AshRefill", [], `(fn AshRefill ()
  (for i (range (Utilities|Array|Length (Variables|Default|GetItems)))
    (CallFunction|AshSpawnSlot :Index i)))`);

{
  const graph = { refPath: `${BP}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (CallFunction|AshRefill)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshRefill" :Time (Variables|Default|GetRespawnSeconds) :bLooping true))` });
}
await call("compile_blueprint", { blueprint: { refPath: BP }, warnings_as_errors: true });
await call("save_asset", { asset: { refPath: BP } }).catch(e => console.log("ASH-TESTTISCH save_asset:", e.message.slice(0, 200)));
console.log("ASH-TESTTISCH fertig");
