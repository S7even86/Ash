// Test-Befehl (S7even 09.10.): im Spiel Konsole `ke * AshTestBeruf Holz 2` setzt den Beruf der eigenen Figur sofort auf die
// Stufe (Erfahrung = Schwelle der Stufe aus AC_AshProfessions.LevelThresholds) und lernt dabei alle Rezepte bis dahin
// (SetProfessionXP -> LearnLevels, Meldung „Holz: Stufe 2“). Berufe: Holz, Leder, Schmieden; Stufe 1–5. Nur die selbst
// gesteuerte Figur (IsLocallyControlled). Im Koop im Fenster des Gastgebers eingeben (der Server speichert die Werte).
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_test_beruf.mjs   (Editor offen, kein Play)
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
async function call(tool, args) {
  const res = await rpc({ jsonrpc: "2.0", id: id++, method: "tools/call", params: { name: "call_tool", arguments: { toolset_name: BT, tool_name: tool, arguments: args } } }, init.session);
  const c = res.json.result?.content?.[0]?.text ?? JSON.stringify(res.json.error);
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const BP = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const NAME = "AshTestBeruf";
const graph = { refPath: `${BP}:${NAME}` };
const have = (await call("list_graphs", { blueprint: { refPath: BP } })).map(g => g.refPath.split(":").pop());
if (have.includes(NAME)) {
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
} else {
  const g = await call("add_function_graph", { blueprint: { refPath: BP }, graph_name: NAME });
  await call("add_function_param", { graph: g, param_name: "Beruf", param_type: "name", input_param: true });
  await call("add_function_param", { graph: g, param_name: "Stufe", param_type: "int", input_param: true });
}
await call("write_graph_dsl", { graph, code: `(fn AshTestBeruf (Beruf Stufe)
  ; nur Test: Beruf der eigenen Figur auf eine Stufe setzen (Erfahrung = Schwelle der Stufe), Rezepte bis dahin lernen
  (if (Pawn|IsLocallyControlled)
    (bind p (Utilities|Casting|CastToAC_AshProfessions :Object (Actor|GetComponentByClass :ComponentClass "/Game/Ash/Systems/Crafting/AC_AshProfessions.AC_AshProfessions_C"))
      (:then
        (bind th (Class|ACAshProfessions|GetLevelThresholds :self p))
        (bind i (Math|Integer|Clamp(Integer) (- Stufe 1) 0 (- (Utilities|Array|Length th) 1)))
        (Class|ACAshProfessions|SetProfessionXP :self p :Profession Beruf :NewXP (Utilities|Array|Get(acopy) th i)))
      (:CastFailed))))` });
await call("compile_blueprint", { blueprint: { refPath: BP }, warnings_as_errors: true });
console.log("ASH-TESTBERUF fertig");
