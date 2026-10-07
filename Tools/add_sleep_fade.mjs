// Übergang beim Durchschlafen (02.10.2026, S7even: "ca. 3–5 Sekunden mit einem Text … schläft"). Blueprint-DSL über MCP.
// Ablauf: Tools/setup_sleep_fade.py → dieses Skript (MSYS_NO_PATHCONV=1 node Tools/add_sleep_fade.mjs) → setup_sleep_fade.py.
//   BP_AshGameState.SkipNight (Server, alle schlafen): statt sofort zu springen merkt der Wettermanager den Beginn
//     (SleepFadeStart, repliziert, Server-Zeit); nach SleepSkipDelay springt FinishSkipNight die Uhr auf den Morgen und
//     weckt alle – dann ist das Bild schwarz.
//   WBP_AshSleepFade (je Fenster, angelegt von WBP_AshSurvivalInfo beim Erscheinen): schwarz mit "Die Nacht vergeht …",
//     blendet über SleepFadeIn ein, hält SleepFadeHold, blendet über SleepFadeOut aus – aus der Server-Zeit gerechnet, also
//     in allen Fenstern gleich, ohne eigene Nachricht an die Mitspieler.
// ACHTUNG: Tools/add_paket6.mjs schreibt SkipNight in der alten Form (sofort) – nach einem erneuten Lauf dieses Skript wieder ausführen.
// Interface Task 3 (07.10.): danach Tools/add_hud.mjs ausführen (Pille in WBP_AshSurvivalInfo, Schrift der Schlafblende Cormorant 29 px).
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const UMG = "UMGToolSet.UMGToolSet";
const OT = "editor_toolset.toolsets.object.ObjectTools";
const MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager.BP_AshWeatherManager";
const GAMESTATE = "/Game/Ash/Core/BP_AshGameState.BP_AshGameState";
const FADE = "/Game/Ash/UI/WBP_AshSleepFade.WBP_AshSleepFade";
const FADE_C = `${FADE}_C`;
const HUD = "/Game/Ash/UI/WBP_AshSurvivalInfo.WBP_AshSurvivalInfo";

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
    for (const [pn, pt, dir] of params) await call("add_function_param", { graph: g, param_name: pn, param_type: pt, input_param: dir !== "out" });
  }
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-SLEEPFADE Funktion ${name} geschrieben`);
}
async function writeEvents(bp, code) {
  const graph = { refPath: `${bp}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-SLEEPFADE EventGraph ${bp.split(".").pop()} geschrieben`);
}
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, opt = {}] of vars) {
    if (have.includes(name)) continue;
    await call("add_variable", { blueprint, name, type_name: type, container_type: null });
    if (opt.rep) await call("set_variable_replication", { blueprint, variable_name: name, replication: opt.rep });
    if (opt.category) await call("set_variable_category", { blueprint, variable_name: name, category: opt.category });
  }
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-SLEEPFADE ${bp.split(".").pop()} kompiliert`); };
const MGR = (fn, extra = "") => `(Class|BPAshWeatherManager|${fn} :self manager${extra})`;

// ---------- 1) Wettermanager: Zeitpunkt und Stellwerte ----------
const tune = { category: "Ash|Tuning" };
await ensureVars(MANAGER, [["SleepFadeStart", "float", { rep: "Replicated" }], ["SleepFadeIn", "float", tune],
  ["SleepFadeHold", "float", tune], ["SleepFadeOut", "float", tune], ["SleepSkipDelay", "float", tune]]);
await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: false });

// ---------- 2) Anzeige WBP_AshSleepFade ----------
{
  const tree = await call("GetWidgets", { widgetBlueprint: { refPath: FADE } }, UMG);
  const find = n => tree.widgets.find(w => w.widgetName === n);
  let root = find("Root") ?? await call("AddWidget", { widgetBlueprint: { refPath: FADE }, widgetClass: { refPath: "/Script/UMG.Overlay" }, widgetDisplayName: "Root", parentWidget: null }, UMG);
  let shade = find("Shade") ?? await call("AddWidget", { widgetBlueprint: { refPath: FADE }, widgetClass: { refPath: "/Script/UMG.Border" }, widgetDisplayName: "Shade", parentWidget: root.widget }, UMG);
  let text = find("SleepText") ?? await call("AddWidget", { widgetBlueprint: { refPath: FADE }, widgetClass: { refPath: "/Script/UMG.TextBlock" }, widgetDisplayName: "SleepText", parentWidget: root.widget }, UMG);
  await call("set_properties", { instance: root.widget, values: JSON.stringify({ visibility: "HitTestInvisible" }) }, OT);
  await call("set_properties", { instance: shade.widget, values: JSON.stringify({ brushColor: { r: 0, g: 0, b: 0, a: 1 } }) }, OT);
  await call("set_properties", { instance: shade.slot, values: JSON.stringify({ horizontalAlignment: "HAlign_Fill", verticalAlignment: "VAlign_Fill" }) }, OT);
  await call("set_properties", { instance: text.widget, values: JSON.stringify({ text: "Die Nacht vergeht …", justification: "Center",
    shadowOffset: { x: 1.5, y: 1.5 }, shadowColorAndOpacity: { r: 0, g: 0, b: 0, a: 0.85 } }) }, OT);
  try {
    await call("set_properties", { instance: text.widget, values: JSON.stringify({ font: { size: 34 } }) }, OT);
  } catch (e) { console.log("ASH-SLEEPFADE Schriftgröße nicht gesetzt:", String(e).slice(0, 200)); }
  await call("set_properties", { instance: text.slot, values: JSON.stringify({ horizontalAlignment: "HAlign_Center", verticalAlignment: "VAlign_Center" }) }, OT);
  await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: FADE } }, UMG);
  console.log("ASH-SLEEPFADE Aufbau WBP_AshSleepFade fertig");
}
const C01 = x => `(Math|Float|Clamp(Float) ${x} 0.0 1.0)`;
await writeFn(FADE, "UpdateFade", [], `(fn UpdateFade ()
  ; Deckkraft aus der Server-Zeit seit SleepFadeStart: einblenden, halten, ausblenden (sonst 0)
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (bind gs (Game|GetGameState))
  (Utilities|IsValid manager
    (:"Is Valid"
      (Utilities|IsValid gs
        (:"Is Valid"
          (bind t (- (GameState|GetServerWorldTimeSeconds :self gs) ${MGR("GetSleepFadeStart")}))
          (bind total (+ (+ ${MGR("GetSleepFadeIn")} ${MGR("GetSleepFadeHold")}) ${MGR("GetSleepFadeOut")}))
          (bind up ${C01(`(/ t (Math|Float|Max(Float) ${MGR("GetSleepFadeIn")} 0.01))`)})
          (bind down ${C01(`(/ (- total t) (Math|Float|Max(Float) ${MGR("GetSleepFadeOut")} 0.01))`)})
          ; SleepFadeStart 0 = noch nie geschlafen (sonst zeigte jedes Einloggen die Abblende, Befund 03.10.)
          (Widget|SetRenderOpacity :self self :InOpacity (* (Math|Float|Min(Float) up down) (select (> ${MGR("GetSleepFadeStart")} 0.0) 1.0 0.0))))
        (:"Is Not Valid")))
    (:"Is Not Valid"
      (Widget|SetRenderOpacity :self self :InOpacity 0.0))))`);
await writeEvents(FADE, `(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (CallFunction|UpdateFade))`);
await compile(FADE);

// ---------- 3) Anzeige oben rechts legt die Abblende mit an ----------
await writeEvents(HUD, `(event UserInterface|EventConstruct
  ; je Fenster genau eine Schlaf-Abblende (ueber allem, faengt keine Eingaben)
  (bind old (Widget|GetAllWidgetsOfClass :WidgetClass "${FADE_C}" :TopLevelOnly true))
  (for w old
    (Widget|RemovefromParent :self w))
  (bind fade (UserInterface|CreateWidget :Class "${FADE_C}" :OwningPlayer (Widget|GetOwningPlayer)))
  (UserInterface|Viewport|AddtoViewport :self fade :ZOrder 100))`);
await compile(HUD);

// ---------- 4) GameState: Nacht mit Übergang überspringen ----------
await ensureVars(GAMESTATE, [["SkipPending", "bool"]]);
await call("compile_blueprint", { blueprint: { refPath: GAMESTATE }, warnings_as_errors: false });
await writeFn(GAMESTATE, "SkipNight", [], `(fn SkipNight ()
  ; alle schlafen (Server): wenn es Abend/Nacht ist, Bild in allen Fenstern abblenden (SleepFadeStart) und nach
  ; SleepSkipDelay die Uhr auf den Morgen stellen und alle wecken (FinishSkipNight) - dann ist das Bild schwarz
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (Utilities|IsValid manager
    (:"Is Valid"
      (bind can (Class|BPAshWeatherManager|CanSleepThroughNight :self manager))
      (if (and can (not (Variables|Default|GetSkipPending)))
        (Variables|Default|SetSkipPending true)
        (Class|BPAshWeatherManager|SetSleepFadeStart :self manager :SleepFadeStart (GameState|GetServerWorldTimeSeconds :self self))
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "FinishSkipNight" :Time ${MGR("GetSleepSkipDelay")} :bLooping false)))
    (:"Is Not Valid")))`);
// ACHTUNG: Tools/add_weather_control.mjs schreibt FinishSkipNight neu (Wetter-Wurf nach dem Schlafen) – nach einem erneuten Lauf dieses Skripts add_weather_control.mjs wieder ausführen.
await writeFn(GAMESTATE, "FinishSkipNight", [], `(fn FinishSkipNight ()
  (Variables|Default|SetSkipPending false)
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (Utilities|IsValid manager
    (:"Is Valid"
      (bind hours (Class|BPAshWeatherManager|SkipToMorning :self manager))
      (for ps (Variables|GameState|GetPlayerArray)
        (CallFunction|WakePlayer :PlayerState ps :Hours hours)))
    (:"Is Not Valid")))`);
await compile(GAMESTATE);
await compile(MANAGER);
console.log("ASH-SLEEPFADE fertig – jetzt Tools/setup_sleep_fade.py erneut");
