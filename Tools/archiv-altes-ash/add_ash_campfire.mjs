// Feuerschaden in jedem Lagerfeuer (03.10.2026, Tools/setup_ash_campfire.py legt BP_AshCampfire + Kugel FireDamage an).
// Server, alle FireDamageInterval Sekunden: brennt das Feuer (ESRPG TurnedOn), bekommt jede Figur in der Kugel
// FireDamagePerSecond × Intervall Feuerschaden über das ESRPG-Schadenssystem; FireDamageOnlyPlayers = nur Spielerfiguren.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_ash_campfire.mjs (Editor offen, kein Play), danach setup_ash_campfire.py erneut.
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const FIRE = "/Game/Ash/Items/BP_AshCampfire.BP_AshCampfire";
const FIRE_DMG = "/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Fire.BP_DamageType_Fire_C";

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
const blueprint = { refPath: FIRE };
const have = await call("list_variables", { blueprint });
for (const [name, type] of [["FireDamagePerSecond", "float"], ["FireDamageInterval", "float"], ["FireDamageOnlyPlayers", "bool"]]) {
  if (have.includes(name)) continue;
  await call("add_variable", { blueprint, name, type_name: type, container_type: null });
  await call("set_variable_category", { blueprint, variable_name: name, category: "Ash" });
}
// (ein halb geschriebener FireDamageTick aus einem abgebrochenen Lauf verhindert das Kompilieren – wird gleich neu geschrieben)
await call("compile_blueprint", { blueprint, warnings_as_errors: false }).catch(e => console.log("ASH-CAMPFIREBP Vorab-Kompilieren:", e.message.slice(0, 150)));

const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
if (!graphs.includes("FireDamageTick")) await call("add_function_graph", { blueprint, graph_name: "FireDamageTick" });
{
  const graph = { refPath: `${FIRE}:FireDamageTick` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(fn FireDamageTick ()
  ; Server, alle FireDamageInterval s: wer im brennenden Feuer steht, verbrennt sich (ESRPG-Schadenssystem, Feuer)
  (if (Variables|State|GetTurnedOn)
    (for actor (Collision|GetOverlappingActors)
      (bind pawn (Utilities|Casting|CastToPawn :Object actor)
        (:then
          (if (or (not (Variables|Ash|GetFireDamageOnlyPlayers)) (Pawn|IsPlayerControlled :self pawn))
            ; Schaden-Daten: Schaden, Art, kritisch, Block brechen, Animation unterbrechen, Zahl anzeigen, Reaktion zeigen
            (DamageSystemLibrary|ApplyDamage|ApplyAdvancedPointDamage :DamagedActor pawn
              :DamageData (Utilities|Struct|MakeSTRDamageData (* (Variables|Ash|GetFireDamagePerSecond) (Variables|Ash|GetFireDamageInterval)) "${FIRE_DMG}" false false false false true)
              :HitFromDirection "0, 0, 0" :DamageCauser self)))
        (:CastFailed)))))` });
  // "GetOverlappingActors" gibt es am Actor und an der Komponente unter gleichem Namen; die DSL nimmt den Actor (ganzes
  // Lagerfeuer inkl. Bau-Kollisionskästen). Knoten auf die Komponente umstellen und die Kugel FireDamage anschließen.
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const infos = await call("get_node_infos", { nodes: await call("find_nodes", { graph, title: "" }) });
  const ov = infos.find(n => /GetOverlappingActors/.test(n.type_id));
  // neuer Knoten der Komponente (declaring_class), Ausgänge des alten übernehmen, alten löschen
  const comp = await call("create_node", { graph, type_id: "Collision|GetOverlappingActors", pos: { x: -100, y: 300 },
    declaring_class: { refPath: "/Script/Engine.PrimitiveComponent" } });
  const getter = await call("create_node", { graph, type_id: "Variables|Default|GetFireDamage", pos: { x: -400, y: 300 } });
  const [ci] = await call("get_node_infos", { nodes: [comp] });
  console.log("ASH-CAMPFIREBP Komponenten-Knoten:", ci.input_pins.map(p => `${p.name}:${p.type_id}`).join(", "), "→", ci.output_pins.map(p => p.name).join(", "));
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt`); return i; };
  await call("connect_pins", { output_pin: pin(getter, "out", 0), input_pin: pin(comp, "in", idx(ci.input_pins, "self")) });
  // ohne Klassen-Filter (Liste von Actors, die Schleife erwartet diesen Typ); gefiltert wird über den Cast auf Pawn
  const outOld = ov.output_pins.find(p => p.connected_pins.length);
  for (const target of outOld.connected_pins)
    await call("connect_pins", { output_pin: pin(comp, "out", idx(ci.output_pins, outOld.name)), input_pin: target });
  await call("delete_node", { node: ov.node });
  console.log("ASH-CAMPFIREBP FireDamageTick:\n" + await call("read_graph_dsl", { graph }));
}
{
  // Ereignis-Graph des Kinds: KEIN eigenes BeginPlay (die DSL kann den Eltern-Aufruf nicht anlegen, und ohne ihn liefe das
  // ESRPG-BeginPlay – Behälter, Brennstoff, Anzünden – nicht). Stattdessen startet das Betreten der Kugel den Schadens-Timer.
  const graph = { refPath: `${FIRE}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/K2Node_ComponentBoundEvent/.test(n.refPath)) await call("delete_node", { node: n });
  if (!(await call("find_nodes", { graph, title: "" })).length)
    await call("add_component_bound_event", { component: { refPath: "/Game/Ash/Items/BP_AshCampfire.BP_AshCampfire_C:FireDamage_GEN_VARIABLE" },
      event_name: "OnComponentBeginOverlap", graph });
  await call("write_graph_dsl", { graph, code: `(event OnComponentBeginOverlap(FireDamage) (OverlappedComponent OtherActor OtherComp OtherBodyIndex bFromSweep SweepResult)
  ; jemand tritt ins Feuer: Server zaehlt ab jetzt alle FireDamageInterval s den Schaden (FireDamageTick prueft, wer noch drin ist)
  (if (Networking|HasAuthority)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "FireDamageTick" :Time (Variables|Ash|GetFireDamageInterval) :bLooping true)))` });
  console.log("ASH-CAMPFIREBP EventGraph: " + await call("read_graph_dsl", { graph }));
}
await call("compile_blueprint", { blueprint, warnings_as_errors: true });
console.log("ASH-CAMPFIREBP kompiliert – jetzt Tools/setup_ash_campfire.py erneut");
