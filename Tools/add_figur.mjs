// Charakter-Erstellung (Plan docs/superpowers/plans/2026-10-25-charakter-erstellung-teil1.md): Logik von AC_AshFigur (Bauteil
// „AshFigur“ an BP_AshPlayerCharacter, angelegt mit Tools/setup_combat_components.py AC_AshFigur), SG_AshFigur (setup_figur.py sg)
// und die Felder in BP_AshPlayerState. Muster Tools/add_kleidung.mjs.
// Teile: vars (Aufgabe 1) | logik (Aufgabe 3: Init, FindeTeil, FindeFarbe, FindeBindung, Anwenden, SetzeFigurLokal, OnRep)
//        | datei (Aufgabe 4: Figur-Datei, NamePruefen, Server-Ereignis, BeginPlay-/AshAfterRespawn-Anhänge)
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_figur.mjs <vars|logik|datei ...> [--only Funktion1,Funktion2]   (Editor offen, kein Play)
// Feldfolge der Wahl (Index = Feld), gleich in apply_figur.py / check_figur.py / add_figur_menu.mjs:
export const FELDER = ["Kopf", "Hautton", "Haar", "Haarfarbe", "Bart", "Bartfarbe", "Brauen", "Augenfarbe", "Narbe", "Taetowierung", "Sommersprossen", "Alter", "Schmutz"];
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const TAG = "ASH-FIGUR";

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
const ONLY = process.argv.includes("--only") ? process.argv[process.argv.indexOf("--only") + 1].split(",") : null;

async function ensureFn(bp, name, params) {
  if ((await graphNames(bp)).includes(name)) return;
  const graph = await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
  for (const [pn, pt, dir] of params) {
    const input_param = dir !== "out";
    if (typeof pt === "string") await call("add_function_param", { graph, param_name: pn, param_type: pt, input_param });
    else if (pt.class) await call("add_object_function_param", { graph, param_name: pn, object_class: { refPath: pt.class }, input_param });
    else await call("add_struct_function_param", { graph, param_name: pn, struct_type: pt, input_param });
  }
}
async function writeFn(bp, name, params, code) {
  if (ONLY && !ONLY.includes(name)) return;
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else await ensureFn(bp, name, params);
  await call("write_graph_dsl", { graph, code });
  console.log(`${TAG} Funktion ${name} geschrieben`);
}
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, opt = {}] of vars) {
    if (!have.includes(name)) {
      const container_type = opt.container ?? null;
      if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type });
      else if (type.class) await call("add_object_variable", { blueprint, name, object_class: { refPath: type.class }, container_type });
      else await call("add_struct_variable", { blueprint, name, struct_type: type, container_type });
      if (opt.category) await call("set_variable_category", { blueprint, variable_name: name, category: opt.category });
      console.log(`${TAG} Variable ${bp.split(".").pop()}.${name}`);
    }
    if (opt.rep) await call("set_variable_replication", { blueprint, variable_name: name, replication: opt.rep });
  }
}

const FOLDER = "/Game/Ash/Characters/Player/Figur";
const AC = `${FOLDER}/AC_AshFigur.AC_AshFigur`;
const SG = `${FOLDER}/SG_AshFigur.SG_AshFigur`;
const PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const PSTATE = "/Game/Ash/Core/BP_AshPlayerState.BP_AshPlayerState";
const SKC = { class: "/Script/Engine.SkeletalMeshComponent" }, GRC = { class: "/Script/HairStrandsCore.GroomComponent" };
const OBJ = { class: "/Script/CoreUObject.Object" };
const COLOR = { refPath: "/Script/CoreUObject.LinearColor" };
const AR = o => ({ container: "ARRAY", ...o });
const daten = { category: "Ash|Figur|Listen" };
const STEPS = process.argv.slice(2).filter(a => !a.startsWith("--") && a !== (ONLY || []).join(","));
const step = s => STEPS.includes(s);

if (step("vars")) {
  await ensureVars(AC, [
    // Wahl des Spielers (Feldfolge FELDER) und Name – repliziert, OnRep_Wahl wendet an
    ["Wahl", "name", AR({ rep: "RepNotify", category: "Ash|Figur" })], ["FigurName", "string", { rep: "Replicated", category: "Ash|Figur" }],
    ["Vorschau", "bool", { category: "Ash|Figur" }],
    // Listen aus den CSV (apply_figur.py), gleiche Reihenfolge je Gruppe
    ["TeileArt", "name", AR(daten)], ["TeileZeile", "name", AR(daten)], ["TeileName", "string", AR(daten)], ["TeileGeschlecht", "name", AR(daten)], ["TeileAsset", OBJ, AR(daten)],
    ["FarbenArt", "name", AR(daten)], ["FarbenZeile", "name", AR(daten)], ["FarbenName", "string", AR(daten)], ["FarbenFarbe", COLOR, AR(daten)], ["FarbenP1", "float", AR(daten)], ["FarbenP2", "float", AR(daten)],
    ["BindKopf", "name", AR(daten)], ["BindGroom", "name", AR(daten)], ["BindAsset", OBJ, AR(daten)], ["BindGroomAsset", OBJ, AR(daten)],
    // Laufzeit-Verweise (Init)
    ["Face", SKC], ["Body", SKC], ["Hair", GRC], ["Beard", GRC], ["Brows", GRC], ["Bereit", "bool"]]);
  await call("compile_blueprint", { blueprint: { refPath: AC }, warnings_as_errors: false });
  await ensureVars(SG, [["Wahl", "name", AR({})], ["FigurName", "string"], ["Version", "int"]]);
  await call("compile_blueprint", { blueprint: { refPath: SG }, warnings_as_errors: false });
  await ensureVars(PSTATE, [["AshFigurWahl", "name", AR({ rep: "Replicated", category: "Ash|Figur" })], ["AshFigurName", "string", { rep: "Replicated", category: "Ash|Figur" }], ["AshFigurGesetzt", "bool", { rep: "Replicated", category: "Ash|Figur" }]]);
  await call("compile_blueprint", { blueprint: { refPath: PSTATE }, warnings_as_errors: false });
  console.log(`${TAG} vars AC`, (await call("list_variables", { blueprint: { refPath: AC } })).length, "SG", (await call("list_variables", { blueprint: { refPath: SG } })).length, "PS", (await call("list_variables", { blueprint: { refPath: PSTATE } })).length);
}
