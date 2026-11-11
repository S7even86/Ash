// Kapitel 15 Farming (Plan docs/superpowers/plans/2026-10-28-farming.md): Graphen der drei Ash-Bauteile, die Tools/farming_klassen.py
// an die Kindklassen der ESRPG-Beete, -Pflanzen und des Komposters hängt. Die ESRPG-Klassen selbst bleiben unverändert: die Bauteile
// lesen und setzen nur deren Variablen, alles auf dem Server in einem eigenen Takt.
//   pflanze  AC_AshPlant: Nachwachs-Sorten (CanRespawn) stehen nach der Ernte sofort wieder auf 51 % Wachstum (Stufe 1) und wachsen
//            mit Wasser neu heran. Behebt ESRPG: ungedüngt nie nachgewachsen, gedüngt nach 7,5 s, sofort reif, nach dem Laden für
//            immer abgeerntet (ESRPG speichert GrowthTime und IsCollected selbst; ESRPGs eigener Nachwachs-Timer ist über
//            RespawnTime 1e9 stillgelegt).
//   beet     AC_AshCropPlot: ein Gieß-Treffer (ESRPG fest +30 s) füllt ein Viertel des Beets (MaxWateredTime = ½ Spieltag);
//            ESRPG zieht weiter 1 s je Sekunde ab.
//   kompost  AC_AshCompost: 3 verdorbenes Fleisch oder 10 Fasern -> nach ½ Spieltag 1 Dünger im Behälter.
// Aufruf: node Tools/add_farming.mjs [pflanze,beet,kompost]   (Editor offen, kein Play; danach farming_klassen.py-Assets speichern)
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const DIR = "/Game/Ash/Systems/Farming";
const PLANT = `${DIR}/AC_AshPlant.AC_AshPlant`;
const PLOT = `${DIR}/AC_AshCropPlot.AC_AshCropPlot`;
const COMPOST = `${DIR}/AC_AshCompost.AC_AshCompost`;
const nur = (process.argv[2] || "pflanze,beet,kompost").split(",");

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
const short = bp => bp.split(".").pop();
async function ensureVars(bp, vars) {
  const have = await call("list_variables", { blueprint: { refPath: bp } });
  for (const [name, type] of vars) if (!have.includes(name)) await call("add_variable", { blueprint: { refPath: bp }, name, type_name: type, container_type: null });
}
async function writeFn(bp, name, code, params = []) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else {
    const g = await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
    for (const [pn, pt, dir] of params) {
      const input_param = dir !== "out";
      if (typeof pt === "string") await call("add_function_param", { graph: g, param_name: pn, param_type: pt, input_param });
      else await call("add_object_function_param", { graph: g, param_name: pn, object_class: { refPath: pt.class }, input_param });
    }
  }
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-FARM Funktion ${short(bp)}.${name} geschrieben`);
}
async function writeEvents(bp, code) {
  const graph = { refPath: `${bp}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-FARM ${short(bp)} EventGraph geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-FARM ${short(bp)} kompiliert`); };
// Takt nur auf dem Server (ESRPG rechnet Wachstum und Nässe ebenfalls nur dort)
const BEGIN = (fn, sek) => `(event EventBeginPlay
  (if (Networking|HasAuthority :self (Components|GetOwner))
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "${fn}" :Time ${sek} :bLooping true)))`;

if (nur.includes("pflanze")) {
  await writeFn(PLANT, "AshTakt", `(fn AshTakt ()
  ; abgeerntete Nachwachs-Sorte: zurück auf Stufe 1 (51 %), ESRPGs Tick lässt sie mit Wasser weiterwachsen
  (bind p (Utilities|Casting|CastToBP_Building_Plant_Base :Object (Components|GetOwner))
    (:then
      (if (and (Class|BPBuildingPlantBase|GetIsCollected :self p) (Class|BPBuildingPlantBase|GetCanRespawn :self p))
        (Class|BPBuildingPlantBase|SetGrowthTime :self p :GrowthTime (* (Class|BPBuildingPlantBase|GetMaxGrowthTime :self p) 0.51))
        (Class|BPBuildingPlantBase|SetIsCollected :self p :IsCollected false)))
    (:CastFailed)))`);
  await writeEvents(PLANT, BEGIN("AshTakt", 1.0));
  await compile(PLANT);
}

if (nur.includes("beet")) {
  await ensureVars(PLOT, [["AshLetzteNaesse", "real"], ["AshBereit", "bool"]]);
  await writeFn(PLOT, "AshTakt", `(fn AshTakt ()
  ; jeder Anstieg der Nässe kommt von einem Gieß-Treffer (ESRPG fest +30 s): auf ein Viertel des vollen Beets hochrechnen.
  ; Der erste Takt merkt sich nur den Stand (geladene Nässe zählt nicht als Treffer).
  (bind b (Utilities|Casting|CastToBP_Building_CropPlot_Base :Object (Components|GetOwner))
    (:then
      (bind w (Class|BPBuildingCropPlotBase|GetWateredTime :self b))
      (bind voll (Class|BPBuildingCropPlotBase|GetMaxWateredTime :self b))
      (if (and (Variables|Default|GetAshBereit) (> w (+ (Variables|Default|GetAshLetzteNaesse) 1.0)))
        (Class|BPBuildingCropPlotBase|SetWateredTime :self b :WateredTime (Math|Float|Min(float) (+ (Variables|Default|GetAshLetzteNaesse) (* (- w (Variables|Default|GetAshLetzteNaesse)) (/ (* voll 0.25) 30.0))) voll)))
      (Variables|Default|SetAshLetzteNaesse (Class|BPBuildingCropPlotBase|GetWateredTime :self b))
      (Variables|Default|SetAshBereit true))
    (:CastFailed)))`);
  await writeEvents(PLOT, BEGIN("AshTakt", 0.25));
  await compile(PLOT);
}

if (nur.includes("kompost")) {
  const DT_ITEMS = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items.DT_Items";
  const CONT_C = "/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent.BP_ContainerComponent_C";
  const ITEM = (row, n) => `(Utilities|Struct|MakeSTRItem (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS}" :RowName "${row}") ${n} -1 -1.0 -1.0)`;
  // Zutaten je Dünger: 3 verdorbenes Fleisch, sonst 10 Fasern; Dauer = ½ Spieltag (AshDauer, gesetzt von farming_klassen.py)
  await ensureVars(COMPOST, [["AshRest", "real"], ["AshDauer", "real"]]);
  await writeFn(COMPOST, "AshTakt", `(fn AshTakt ()
  ; läuft nur, solange Zutaten für einen Dünger drin liegen; ist die Zeit um, Zutaten heraus, Dünger hinein (kein Platz: warten)
  (bind c (Utilities|Casting|CastToBP_ContainerComponent :Object (Actor|GetComponentbyClass :self (Components|GetOwner) :ComponentClass "${CONT_C}"))
    (:then
      (bind fleisch (Utilities|Array|MakeArray ${ITEM("Usable_SpoiledMeat", 3)}))
      (bind fasern (Utilities|Array|MakeArray ${ITEM("Component_Fiber", 10)}))
      (bind hatF (Container|Items|CheckRequiredItems :self c :RequiredItems fleisch))
      (bind hatS (Container|Items|CheckRequiredItems :self c :RequiredItems fasern))
      (if (not (or hatF hatS))
        (Variables|Default|SetAshRest (Variables|Default|GetAshDauer))
        (elif (> (Variables|Default|GetAshRest) 1.0)
          (Variables|Default|SetAshRest (- (Variables|Default|GetAshRest) 1.0))
          (elif (Container|Items|TryAddItem :self c :Item (ItemsLibrary|Utility|MakeItems|MakeItembyHandle :ItemHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS}" :RowName "Component_Fertilizer") :Amount 1 :Charges -1 :Durability -1 :Decay -1))
            (Container|Items|RemoveRequiredItems :self c :RequiredItems (select hatF fleisch fasern))
            (Variables|Default|SetAshRest (Variables|Default|GetAshDauer))))))
    (:CastFailed)))`);
  await writeEvents(COMPOST, BEGIN("AshTakt", 1.0));
  await compile(COMPOST);
}

// testhilfe: Funktionen für Tools/check_farming.py (Python kann im Play keine Actors erzeugen und keine Blueprint-Variablen setzen)
if (nur.includes("testhilfe")) {
  const BFL = "/Game/Ash/Dev/Farming/BFL_AshFarmTest.BFL_AshFarmTest";
  const DT_ITEMS = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items.DT_Items";
  const CONT_C = "/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent.BP_ContainerComponent_C";
  const ACTOR = { class: "/Script/Engine.Actor" };
  const CONT = `(Utilities|Casting|CastToBP_ContainerComponent :Object (Actor|GetComponentbyClass :self A :ComponentClass "${CONT_C}"))`;
  // Erzeugen geht in einer Funktionsbibliothek nicht (Unreal sperrt SpawnActor dort) -> die Prüfung nimmt den Konsolenbefehl summon
  // per summon erzeugte Bauobjekte sind Bau-Vorschauen (Built false): wie ESRPG FinishBuild fertig bauen
  await writeFn(BFL, "FertigBauen", `(fn FertigBauen (A PC)
  (bind b (Utilities|Casting|CastToBP_Building_BaseObject :Object A)
    (:then
      (Class|BPBuildingBaseObject|SetBuilt :self b :Built true)
      (bind ok (BuildingObject|Base|CompleteBuild :self b :PlayerController PC)))
    (:CastFailed)))`, [["A", ACTOR], ["PC", { class: "/Script/Engine.PlayerController" }]]);
  await writeFn(BFL, "SetPlant", `(fn SetPlant (P Plot Growth Collected)
  (bind p (Utilities|Casting|CastToBP_Building_Plant_Base :Object P)
    (:then
      (Class|BPBuildingPlantBase|SetCropPlot :self p :CropPlot (Utilities|Casting|CastToBP_Building_CropPlot_Base :Object Plot))
      (Class|BPBuildingPlantBase|SetGrowthTime :self p :GrowthTime Growth)
      (Class|BPBuildingPlantBase|SetIsCollected :self p :IsCollected Collected))
    (:CastFailed)))`, [["P", ACTOR], ["Plot", ACTOR], ["Growth", "real"], ["Collected", "bool"]]);
  await writeFn(BFL, "Harvest", `(fn Harvest (P PC)
  (bind p (Utilities|Casting|CastToBP_Building_Plant_Base :Object P)
    (:then
      (Plant|CollectPlant :self p :PlayerController PC))
    (:CastFailed)))`, [["P", ACTOR], ["PC", { class: "/Script/Engine.PlayerController" }]]);
  await writeFn(BFL, "SetWater", `(fn SetWater (Plot W)
  (bind b (Utilities|Casting|CastToBP_Building_CropPlot_Base :Object Plot)
    (:then
      (Class|BPBuildingCropPlotBase|SetWateredTime :self b :WateredTime W))
    (:CastFailed)))`, [["Plot", ACTOR], ["W", "real"]]);
  await writeFn(BFL, "AddItem", `(fn AddItem (A Row Amount)
  (bind c ${CONT}
    (:then
      (bind ok (Container|Items|TryAddItem :self c :Item (ItemsLibrary|Utility|MakeItems|MakeItembyHandle :ItemHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS}" :RowName Row) :Amount Amount :Charges -1 :Durability -1 :Decay -1)))
      (return ok))
    (:CastFailed
      (return false))))`, [["A", ACTOR], ["Row", "name"], ["Amount", "int"], ["Ok", "bool", "out"]]);
  await writeFn(BFL, "ItemCount", `(fn ItemCount (A Row)
  (bind c ${CONT}
    (:then
      (bind (n f) (Utilities|Map|Find (Container|Items|GetItemList :self c) Row))
      (return n))
    (:CastFailed
      (return -1))))`, [["A", ACTOR], ["Row", "name"], ["N", "int", "out"]]);
  await writeFn(BFL, "SetCompostRest", `(fn SetCompostRest (A R)
  (bind k (Utilities|Casting|CastToAC_AshCompost :Object (Actor|GetComponentbyClass :self A :ComponentClass "${COMPOST}_C"))
    (:then
      (Class|ACAshCompost|SetAshRest :self k :AshRest R))
    (:CastFailed)))`, [["A", ACTOR], ["R", "real"]]);
  await compile(BFL);
}
