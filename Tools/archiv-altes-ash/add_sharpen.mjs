// Werkzeug-Leiter Task 6 (Plan docs/superpowers/plans/2026-10-11-werkzeug-leiter.md): Schärfen am Schleifstein (S7even 11.10.:
// +10 % Schaden für die nächsten 50 Treffer, kostenlos, stapelt nicht; nur Klinge/Spitze).
//  AC_AshSharpen (Bauteil AshSharpen am Spieler, legt Tools/setup_sharpen.py an):
//   Sharpen (Server): Waffe im gewählten Schnellleisten-Platz prüfen (Name enthält ein SharpWords-Wort, keins aus NoSharpWords),
//     Effekt Effect_AshSharpened (Damage.Melee% 0,10) geben/erneuern, Waffe + Haltbarkeit merken, alle 0,5 s CheckSharp.
//   CheckSharp: jeder Nahkampf-Treffer kostet die Waffe 1 Haltbarkeit (ESRPG TraceDealDamage -> TryToChangeItemDurability) –
//     nach HitsPerSharpen verbrauchten Punkten, bei anderer Waffe im Platz oder anderem gewählten Platz endet der Effekt.
//     (Ein Treffer-Haken direkt geht nicht: ESRPG TryToChangeItemDurability ist ein Ereignis, die DSL kann den Eltern-Aufruf nicht anlegen.)
//  BP_AshGrindstone: E (TryInteract_BPI, Server) -> AshGrindInteract -> AshSharpen.Sharpen; Hinweis „Klinge schärfen“.
// Aufruf (Git Bash, Editor offen, kein Play): MSYS_NO_PATHCONV=1 node Tools/add_sharpen.mjs   danach setup_sharpen.py erneut
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const SH = "/Game/Ash/Systems/Combat/AC_AshSharpen.AC_AshSharpen";
const SH_C = "/Game/Ash/Systems/Combat/AC_AshSharpen.AC_AshSharpen_C";
const GRIND = "/Game/Ash/Items/Grindstone/BP_AshGrindstone.BP_AshGrindstone";
const PLAYER_C = "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player.BP_Character_Player_C";
const EFFECTS = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_StatusEffects.DT_StatusEffects";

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
    await call("set_variable_category", { blueprint: { refPath: bp }, variable_name: name, category: "Ash" });
  }
}
async function writeFn(bp, name, params, code) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else {
    const g = await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
    for (const [pn, pt, dir] of params) {
      if (typeof pt === "string") await call("add_function_param", { graph: g, param_name: pn, param_type: pt, input_param: dir !== "out" });
      else await call("add_object_function_param", { graph: g, param_name: pn, object_class: { refPath: pt.class }, input_param: dir !== "out" });
    }
  }
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-SHARPEN ${bp.split(".").pop()}.${name} geschrieben`);
}
const V = n => `(Variables|Ash|Get${n})`;
const S = (n, v) => `(Variables|Ash|Set${n} ${v})`;
const EFFECT = `(Utilities|Struct|MakeDataTableRowHandle :DataTable "${EFFECTS}" :RowName "Effect_AshSharpened")`;
const PAWN = `(Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))`;

await ensureVars(SH, [["HitsPerSharpen", "float"], ["SharpWords", "string", { container: "ARRAY" }], ["NoSharpWords", "string", { container: "ARRAY" }],
  ["SharpItem", "name"], ["SharpSlot", "int"], ["SharpDur0", "float"], ["Active", "bool"], ["TmpOk", "bool"]]);
await call("compile_blueprint", { blueprint: { refPath: SH }, warnings_as_errors: false }).catch(e => console.log("ASH-SHARPEN Vorab:", e.message.slice(0, 120)));

await writeFn(SH, "CanSharpen", [["ItemID", "name"], ["bOk", "bool", "out"]], `(fn CanSharpen (ItemID)
  ; Klinge oder Spitze? Name enthält ein Wort aus SharpWords und keins aus NoSharpWords (Keule trägt in ESRPG das Schwert-Kennzeichen)
  ${S("TmpOk", "false")}
  (for w ${V("SharpWords")}
    (if (Utilities|String|Contains :SearchIn (Utilities|String|ToString(Name) :InName ItemID) :Substring w)
      ${S("TmpOk", "true")}))
  (for w2 ${V("NoSharpWords")}
    (if (Utilities|String|Contains :SearchIn (Utilities|String|ToString(Name) :InName ItemID) :Substring w2)
      ${S("TmpOk", "false")}))
  (return ${V("TmpOk")}))`);

await writeFn(SH, "Sharpen", [["bDone", "bool", "out"]], `(fn Sharpen ()
  ; Server: Waffe im gewählten Platz schärfen (Effekt neu, Zähler neu)
  (bind pawn ${PAWN}
    (:then
      (bind hb (Class|BPCharacterPlayer|GetHotbarContainer :self pawn))
      (bind slot (Class|BPHotbarComponent|GetSelectedItemSlot :self hb))
      (bind item (Container|Items|GetItem :self hb :Slot slot))
      (bind ok (CallFunction|CanSharpen :ItemID (ItemsLibrary|Property|GetItemID :Item item)))
      (if ok
        (AbylitySystemLibrary|StatusEffects|RemoveStatusEffectfromActorbyHandle :TargetActor pawn :StatusEffectHandle ${EFFECT})
        (AbylitySystemLibrary|StatusEffects|ApplyStatusEffecttoActor :TargetActor pawn :StatusEffectHandle ${EFFECT} :InstigatorPawn pawn)
        ${S("SharpItem", "(ItemsLibrary|Property|GetItemID :Item item)")}
        ${S("SharpSlot", "slot")}
        ${S("SharpDur0", "(ItemsLibrary|Property|GetItemDurability :Item item)")}
        ${S("Active", "true")}
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "CheckSharp" :Time 0.5 :bLooping true)
        (return true)
        (else
          (return false))))
    (:CastFailed
      (return false))))`);

await writeFn(SH, "CheckSharp", [], `(fn CheckSharp ()
  ; Server: stumpf nach HitsPerSharpen Treffern (= verbrauchte Haltbarkeit) oder wenn die geschärfte Waffe nicht mehr in der Hand ist
  (bind pawn ${PAWN}
    (:then
      (bind hb (Class|BPCharacterPlayer|GetHotbarContainer :self pawn))
      (bind item (Container|Items|GetItem :self hb :Slot ${V("SharpSlot")}))
      (if (or (or (!= (ItemsLibrary|Property|GetItemID :Item item) ${V("SharpItem")})
                  (!= (Class|BPHotbarComponent|GetSelectedItemSlot :self hb) ${V("SharpSlot")}))
              (>= (- ${V("SharpDur0")} (ItemsLibrary|Property|GetItemDurability :Item item)) ${V("HitsPerSharpen")}))
        (AbylitySystemLibrary|StatusEffects|RemoveStatusEffectfromActorbyHandle :TargetActor pawn :StatusEffectHandle ${EFFECT})
        ${S("Active", "false")}
        (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "CheckSharp")))
    (:CastFailed)))`);
await call("compile_blueprint", { blueprint: { refPath: SH }, warnings_as_errors: true });
console.log("ASH-SHARPEN AC_AshSharpen kompiliert");

// ---- Schleifstein: E = schärfen
await writeFn(GRIND, "AshGrindInteract", [["PlayerController", { class: "/Script/Engine.PlayerController" }]], `(fn AshGrindInteract (PlayerController)
  ; Server: die Figur dieses Spielers schärft ihre gewählte Waffe
  (bind pawn (Pawn|GetControlledPawn :self PlayerController))
  (Utilities|IsValid pawn
    (:"Is Valid"
      (bind sh (Utilities|Casting|CastToAC_AshSharpen :Object (Actor|GetComponentbyClass :self pawn :ComponentClass "${SH_C}"))
        (:then
          (bind done (Class|ACAshSharpen|Sharpen :self sh)))
        (:CastFailed)))
    (:"Is Not Valid")))`);
{
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt`); return i; };
  const graph = { refPath: `${GRIND}:EventGraph` };
  if (!(await call("find_nodes", { graph, title: "AshGrindInteract" })).length) {
    const ev = await call("add_event", { blueprint: { refPath: GRIND }, event_name: "TryInteract_BPI", position: { x: 0, y: 600 } });
    const fn = await call("create_node", { graph, type_id: "CallFunction|AshGrindInteract", pos: { x: 450, y: 600 } });
    const ei = await info(ev), fi = await info(fn);
    await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
    await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "PlayerController")), input_pin: pin(fn, "in", idx(fi.input_pins, "PlayerController")) });
    console.log("ASH-SHARPEN BP_AshGrindstone: TryInteract_BPI -> AshGrindInteract verdrahtet");
  }
  for (const [g, code] of [["GetInteractionText_BPI", `(fn GetInteractionText_BPI (PlayerController)
  (return (Utilities|Text|ToText(String) "Klinge schärfen")))`], ["CheckCanInteract_BPI", `(fn CheckCanInteract_BPI (PlayerController)
  (return true))`]]) {
    if (!(await graphNames(GRIND)).includes(g)) await call("add_function_graph", { blueprint: { refPath: GRIND }, graph_name: g });
    await call("write_graph_dsl", { graph: { refPath: `${GRIND}:${g}` }, code });
  }
}
await call("compile_blueprint", { blueprint: { refPath: GRIND }, warnings_as_errors: true });
console.log("ASH-SHARPEN BP_AshGrindstone kompiliert");
for (const g of ["Sharpen", "CheckSharp"]) console.log(`ASH-SHARPEN ${g}:\n` + await call("read_graph_dsl", { graph: { refPath: `${SH}:${g}` } }));
console.log("ASH-SHARPEN fertig – jetzt Tools/setup_sharpen.py erneut");
