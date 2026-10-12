// Waffen-Halterungen (Plan docs/superpowers/plans/2026-10-13-halterungen.md, Spec docs/superpowers/specs/2026-10-13-halterungen-design.md).
// AC_AshHolster (Bauteil „AshHolster“ an BP_AshPlayerCharacter, angelegt mit Tools/setup_combat_components.py AC_AshHolster):
//   Server (Takt, Autorität): Wechsel des Hand-Gegenstands erkennen -> Plätze belegen (0 Hüfte links, 1 Hüfte rechts, 2 Rücken),
//     Modell + Lage zum Hand-Knochen merken, Wechsel-Daten übertragen; alle 0,5 s Abgleich mit der Schnellleiste.
//   Jeder Rechner (Takt): Zieh-/Wegsteck-Animation als Montage (Kanal UpperBody), Modelle an Halterung/Hand zu den Griff-Zeiten
//     umblenden, Hand-Ziel (IK) für Hüft-Plätze an ABP_AshFigur (AshIKZiel/AshIKAlpha).
// Daten (Zieh-Animationen, Griff-Zeiten, Platz-Posen, Art je Gegenstand): Tools/bewegung_setup.py halterung_daten.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_holster.mjs <vars|server|anzeige ...>   (Editor offen, kein Play)
//   → Tools/setup_combat.py (Werte, Speichern). Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_dodge.mjs (Editor offen, kein Play)
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const TAG = { refPath: "/Script/GameplayTags.GameplayTag" };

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

// Funktion (neu) schreiben. params: [Name, Typ] = Eingang, [Name, Typ, "out"] = Rückgabe.
// Vorhandene Funktion: Knoten bis auf Eingang/Rückgabe-Definition löschen – Entfernen und neu Anlegen in einer Sitzung
// vergibt sonst den Namen <Name>_0.
// --only Name1,Name2: nur diese Funktionen neu schreiben; der Ereignis-Graph (Server-Ereignisse mit den per UI gesetzten
// Kennzeichen „Run on Server“) bleibt dann unberührt – sonst müsste Tools/ash_rpc.mjs erneut laufen.
const ONLY = process.argv.includes("--only") ? process.argv[process.argv.indexOf("--only") + 1].split(",") : null;
async function writeFn(bp, name, params, code) {
  if (ONLY && !ONLY.includes(name)) return;
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else await ensureFn(bp, name, params);
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-HOLSTER Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-HOLSTER ${short(bp)} kompiliert`); };

// Variablen anlegen, falls sie fehlen. Eintrag: [Name, Typ, {container, rep, category}]; Typ = Grundtyp als Text
// ('float', 'int', 'bool' …), {refPath: Struct} oder {class: Klassenpfad} für Objekt-Verweise.
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, opt = {}] of vars) {
    if (have.includes(name)) continue;
    const container_type = opt.container ?? null;
    if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type });
    else if (type.class) await call("add_object_variable", { blueprint, name, object_class: { refPath: type.class }, container_type });
    else await call("add_struct_variable", { blueprint, name, struct_type: type, container_type });
    if (opt.rep) await call("set_variable_replication", { blueprint, variable_name: name, replication: opt.rep });
    if (opt.category) await call("set_variable_category", { blueprint, variable_name: name, category: opt.category });
  }
  return have;
}

// Rückgabe/Eingang mit Struct- oder Objekt-Typ an einer schon angelegten Funktion ergänzen (writeFn kann nur Grundtypen)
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

const H = "/Game/Ash/Systems/Combat/AC_AshHolster.AC_AshHolster";
const STEPS = process.argv.slice(2).filter(a => !a.startsWith("--") && a !== (ONLY || []).join(","));
const step = s => STEPS.includes(s);
const SM = { class: "/Script/Engine.StaticMesh" }, XF = { refPath: "/Script/CoreUObject.Transform" };
const AR = o => ({ container: "ARRAY", ...o });
const daten = { category: "Ash|Halterung" }, rep = { rep: "Replicated" };

if (step("vars")) {
  await ensureVars(H, [
    // Daten (bewegung_setup.py halterung_daten)
    ["ZiehAnims", { class: "/Script/Engine.AnimSequence" }, AR(daten)], ["ZiehGriff", "float", AR(daten)], ["ZiehLaenge", "float", AR(daten)],
    ["SlotPose", XF, AR(daten)], ["ArtNamen", "string", AR(daten)], ["ArtWerte", "int", AR(daten)],
    ["ZiehRate", "float", daten], ["WechselDauer", "float", daten], ["HueftIK", "float", daten],
    // übertragen (Server setzt)
    ["SlotMesh", SM, AR(rep)], ["SlotRel", XF, AR(rep)], ["SlotBone", "name", AR(rep)], ["Wechsel", "int", rep],
    ["AltMesh", SM, rep], ["AltRel", XF, rep], ["AltBone", "name", rep], ["AltArt", "int", rep], ["AltNach", "int", rep],
    ["NeuArt", "int", rep], ["NeuVon", "int", rep],
    // nur Server
    ["SlotID", "name", AR({})], ["HandKlasse", "string"], ["HandMesh", SM], ["HandRel", XF], ["HandBone", "name"], ["HandID", "name"],
    ["HandArt", "int"], ["AbgleichZeit", "float"],
    // jeder Rechner
    ["Teile", { class: "/Script/Engine.StaticMeshComponent" }, AR({})], ["ZeigeMesh", SM, AR({})], ["ZeigeRel", XF, AR({})], ["ZeigeBone", "name", AR({})],
    ["LetzterWechsel", "int"], ["T0", "float"], ["TAblage", "float"], ["TZiehStart", "float"], ["TGriff", "float"], ["Rate", "float"],
    ["ZiehOffen", "bool"], ["Zeigen", "bool"], ["ZeigenZeit", "float"], ["Versteckt", { class: "/Script/Engine.Actor" }]]);
  await call("compile_blueprint", { blueprint: { refPath: H }, warnings_as_errors: false });
  console.log("ASH-HOLSTER vars", (await call("list_variables", { blueprint: { refPath: H } })).length);
}
