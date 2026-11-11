// Werkzeug-Leiter Task 5 (Plan docs/superpowers/plans/2026-10-11-werkzeug-leiter.md): Stationsstufen wie in Valheim.
//  1) AC_AshProfessions: Variable RecipeList3 + LearnRecipe neu (Text wird aus Tools/add_crafting.mjs gelesen, damit beide gleich bleiben –
//     add_crafting.mjs NICHT komplett neu laufen lassen: danach müssten add_hud/Fenster-Kette nachziehen).
//  2) AC_AshStationLevel (ActorComponent, legt Tools/setup_station_level.py an): zählt jede Sekunde die Erweiterungen (Klassennamen-Teile aus
//     Needs, der Reihe nach, im Umkreis Radius) und schaltet die Rezeptliste der Station auf LevelLists[Stufe-1] (Anvil/Anvil2/Anvil3).
//     Läuft auf Server und Mitspielern gleich (Erweiterungen sind replizierte Bauteile), daher keine Replikation nötig.
// Aufruf (Git Bash, Editor offen, kein Play): MSYS_NO_PATHCONV=1 node Tools/add_station_level.mjs   danach setup_station_level.py erneut
import { readFileSync } from "node:fs";
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const PROF = "/Game/Ash/Systems/Crafting/AC_AshProfessions.AC_AshProfessions";
const LEVEL = "/Game/Ash/Systems/Crafting/AC_AshStationLevel.AC_AshStationLevel";
const LISTS = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_CraftingLists.DT_CraftingLists";
const RECIPES = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints.DT_Blueprints";
const EXT_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Decorations/Pots/BP_Building_Pot_2.BP_Building_Pot_2_C";
const CRAFT_C = "/Game/EasySurvivalRPG/Blueprints/Components/BP_CraftingComponent.BP_CraftingComponent_C";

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
async function ensureVars(bp, vars) {
  const have = await call("list_variables", { blueprint: { refPath: bp } });
  for (const [name, type, opt = {}] of vars) {
    if (have.includes(name)) continue;
    await call("add_variable", { blueprint: { refPath: bp }, name, type_name: type, container_type: opt.container ?? null });
    if (opt.category) await call("set_variable_category", { blueprint: { refPath: bp }, variable_name: name, category: opt.category });
  }
}
async function writeFn(bp, name, params, code) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else {
    const g = await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
    for (const [pn, pt, dir] of params) await call("add_function_param", { graph: g, param_name: pn, param_type: pt, input_param: dir !== "out" });
  }
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-STATIONLEVEL ${bp.split(".").pop()}.${name} geschrieben`);
}

// ---- 1) AC_AshProfessions: dritte Rezeptliste
await ensureVars(PROF, [["RecipeList3", "name", { container: "ARRAY", category: "Ash|Tuning" }]]);
{
  const src = readFileSync(new URL("./add_crafting.mjs", import.meta.url), "utf-8");
  const m = src.match(/await writeFn\(PROF, "LearnRecipe", [^`]*`([\s\S]*?)`\);/);
  if (!m || !m[1].includes("RecipeList3")) throw new Error("LearnRecipe (mit RecipeList3) nicht in add_crafting.mjs gefunden");
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const GET = (arr, i) => `(Utilities|Array|Get(acopy) ${T(arr)} ${i})`;
  const OWNER = "(Components|GetOwner)";
  const CTRL = "(Pawn|GetController :self pawn)";
  const HANDLE = (table, row) => `(Utilities|Struct|MakeDataTableRowHandle :DataTable "${table}" :RowName ${row})`;
  const code = new Function("T", "GET", "OWNER", "CTRL", "HANDLE", "LISTS", "RECIPES", "return `" + m[1] + "`;")(T, GET, OWNER, CTRL, HANDLE, LISTS, RECIPES);
  await writeFn(PROF, "LearnRecipe", [["RecipeName", "name"], ["bOk", "bool", "out"]], code);
  await call("compile_blueprint", { blueprint: { refPath: PROF }, warnings_as_errors: true });
  console.log("ASH-STATIONLEVEL AC_AshProfessions kompiliert");
}

// ---- 2) AC_AshStationLevel
const V = n => `(Variables|Ash|Get${n})`;
await ensureVars(LEVEL, [
  ["LevelLists", "name", { container: "ARRAY", category: "Ash" }], ["Needs", "name", { container: "ARRAY", category: "Ash" }],
  ["Radius", "float", { category: "Ash" }], ["Level", "int", { category: "Ash" }], ["Stopped", "bool", { category: "Ash" }]]);
await call("compile_blueprint", { blueprint: { refPath: LEVEL }, warnings_as_errors: false }).catch(e => console.log("ASH-STATIONLEVEL Vorab:", e.message.slice(0, 120)));
await writeFn(LEVEL, "HasNear", [["Tag", "name"], ["bNear", "bool", "out"]], `(fn HasNear (Tag)
  ; steht eine Erweiterung dieses Typs im Umkreis Radius der Station? Erkannt am Klassennamen (BP_Ash<Tag>), denn ESRPG
  ; überschreibt die Actor-Tags jedes Bauteils im Aufbau-Skript (Prüfung 11.10.). Alle Erweiterungen erben von der ESRPG-Deko Pot_2.
  (for a (Actor|GetAllActorsOfClass :ActorClass "${EXT_C}")
    (if (and (Utilities|String|Contains :SearchIn (Utilities|GetClassDisplayName :Class (Utilities|GetClass :Object a)) :Substring (Utilities|String|ToString(Name) :InName Tag))
             (<= (Transformation|GetDistanceTo :self (Components|GetOwner) :OtherActor a) ${V("Radius")}))
      (return true)))
  (return false))`);
await writeFn(LEVEL, "UpdateLevel", [], `(fn UpdateLevel ()
  ; Stufe = 1 + Anzahl der Erweiterungen in Reihenfolge (Löschtrog vor Blasebalg); Liste der Station umschalten
  (Variables|Ash|SetLevel 1)
  (Variables|Ash|SetStopped false)
  (for need ${V("Needs")}
    (if (and (not ${V("Stopped")}) (CallFunction|HasNear :Tag need))
      (Variables|Ash|SetLevel (+ ${V("Level")} 1))
      (else
        (Variables|Ash|SetStopped true))))
  (bind craft (Utilities|Casting|CastToBP_CraftingComponent :Object (Actor|GetComponentbyClass :self (Components|GetOwner) :ComponentClass "${CRAFT_C}"))
    (:then
      (Class|BPCraftingComponent|SetCraftingListHandle :self craft
        :CraftingListHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${LISTS}" :RowName (Utilities|Array|Get(acopy) ${V("LevelLists")} (- ${V("Level")} 1)))))
    (:CastFailed)))`);
{
  const graph = { refPath: `${LEVEL}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay ()
  ; sofort und dann jede Sekunde (Erweiterung gesetzt/abgebaut wirkt beim nächsten Öffnen)
  (CallFunction|UpdateLevel)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "UpdateLevel" :Time 1.0 :bLooping true))` });
}
await call("compile_blueprint", { blueprint: { refPath: LEVEL }, warnings_as_errors: true });
for (const g of ["HasNear", "UpdateLevel", "EventGraph"]) console.log(`ASH-STATIONLEVEL ${g}:\n` + await call("read_graph_dsl", { graph: { refPath: `${LEVEL}:${g}` } }));
console.log("ASH-STATIONLEVEL fertig – jetzt Tools/setup_station_level.py erneut");
