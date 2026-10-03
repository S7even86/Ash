// Wetter Schritt 1 (03.10.2026, Plan docs/superpowers/plans/2026-10-03-wetter-schritt-1.md): Abfolgen je Jahreszeit und
// Tageszeit, Regenstärke, Neuwurf nach dem Schlafen. Überschreibt Funktionen aus add_paket6.mjs (PickNextWeather,
// SetWeather, GetTemperatureModifier, GetFormattedVariables_BPI, LoadData_BPI), add_fog.mjs (UpdateVisuals),
// add_weather_fx.mjs (GetClockText) und add_sleep_fade.mjs (FinishSkipNight) – nach einem erneuten Lauf jener Skripte
// dieses wieder ausführen. Ablauf: dieses Skript → Tools/setup_weather_control.py → Tools/check_weather_control.py.
// Editor offen, kein Play. Aufruf (Git Bash): MSYS_NO_PATHCONV=1 node Tools/add_weather_control.mjs
// DSL-Regeln wie in add_paket6.mjs: eigene Funktionen mit Rückgabe erst per (bind x (CallFunction|…)) als Anweisung
// aufrufen, dann x benutzen; eine Verzweigung ist immer die letzte Anweisung ihres Blocks.
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const SURVIVAL = "/Game/Ash/Systems/Survival";
const BFL_TEMP = `${SURVIVAL}/BFL_AshTemperature.BFL_AshTemperature`;
const MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager.BP_AshWeatherManager";
const MANAGER_C = `${MANAGER}_C`;
const BFL_WORLD = "/Game/Ash/Core/BFL_AshWorld.BFL_AshWorld";
const DRIVER = "/Game/Ash/Systems/Weather/BP_AshSkyDriver.BP_AshSkyDriver";
const DRIVER_C = `${DRIVER}_C`;
const GAMESTATE = "/Game/Ash/Core/BP_AshGameState.BP_AshGameState";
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
async function writeFn(bp, name, params, code) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else await ensureFn(bp, name, params);
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-WCTRL Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-WCTRL ${short(bp)} kompiliert`); };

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

const T = n => `(Variables|Ash|Tuning|Get${n})`;
const V = n => `(Variables|Default|Get${n})`;
const tune = { category: "Ash|Tuning" };
await ensureVars(MANAGER, [
  ["WeatherTransitions", "float", { container: "ARRAY", ...tune }], ["WeatherTimeFactors", "float", { container: "ARRAY", ...tune }],
  ["MorningStartHour", "float", tune], ["DayStartHour", "float", tune], ["EveningStartHour", "float", tune],
  ["RainStrengthMin", "float", tune], ["RainStrengthMax", "float", tune], ["DrizzleBelow", "float", tune],
  ["HeavyAbove", "float", tune], ["DrizzleName", "string", tune], ["HeavyName", "string", tune],
  ["PrecipStrength", "float", { rep: "Replicated" }]]);
await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: false });

// ---------- Abfolgen (Aufgabe 2) ----------
await writeFn(MANAGER, "TimeBucket", [["Bucket", "int", "out"]], `(fn TimeBucket ()
  ; Abschnitt des Tages fuer die Tageszeit-Faktoren: 0 Nacht, 1 Morgen, 2 Tag, 3 Abend
  (bind t ${V("TimeOfDay")})
  (return (select (and (>= t ${T("MorningStartHour")}) (< t ${T("DayStartHour")})) 1
            (select (and (>= t ${T("DayStartHour")}) (< t ${T("EveningStartHour")})) 2
              (select (and (>= t ${T("EveningStartHour")}) (< t ${T("NightStartHour")})) 3 0)))))`);

const LEN = n => `(Utilities|Array|Length ${T(n)})`;
await writeFn(MANAGER, "TransitionWeight", [["From", "int"], ["To", "int"], ["Weight", "float", "out"]], `(fn TransitionWeight (From To)
  ; Gewicht Wetter From -> To in der aktuellen Jahreszeit mal Tageszeit-Faktor des Ziels; ausserhalb der Liste 0
  (bind bucket (CallFunction|TimeBucket))
  (bind n ${LEN("WeatherStates")})
  (bind s (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${T("SeasonStates")} ${V("Season")}) 0))
  (bind idx (+ (* (+ (* s n) From) n) To))
  (bind tidx (+ (* bucket n) To))
  (bind ok (and (and (>= From 0) (< From n)) (and (and (>= To 0) (< To n)) (and (< idx ${LEN("WeatherTransitions")}) (< tidx ${LEN("WeatherTimeFactors")})))))
  (return (select ok
    (* (Utilities|Array|Get(acopy) ${T("WeatherTransitions")} (Math|Integer|Clamp(Integer) idx 0 (- ${LEN("WeatherTransitions")} 1)))
       (Utilities|Array|Get(acopy) ${T("WeatherTimeFactors")} (Math|Integer|Clamp(Integer) tidx 0 (- ${LEN("WeatherTimeFactors")} 1))))
    0.0)))`);

const PICK_TAIL = "(CallFunction|RollWeatherDuration)";
const writePick = tail => writeFn(MANAGER, "PickNextWeather", [], `(fn PickNextWeather ()
  ; Server: naechstes Wetter aus der Abfolge-Tabelle (Jahreszeit, aktuelles Wetter, Tageszeit). Summe 0 (Tabelle
  ; leer/zu kurz): Wetter bleibt, nur neue Dauer.
  (bind n ${LEN("WeatherStates")})
  (bind from (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${T("WeatherStates")} ${V("WeatherState")}) 0))
  (Variables|Default|SetPickAcc 0.0)
  (for to (range n)
    (bind w (CallFunction|TransitionWeight :From from :To to))
    (Variables|Default|SetPickAcc (+ ${V("PickAcc")} w)))
  (Variables|Default|SetPickRoll (Math|Random|RandomFloatinRange 0.0 ${V("PickAcc")}))
  (Variables|Default|SetPickIndex (select (> ${V("PickAcc")} 0.0) 0 from))
  (Variables|Default|SetPickAcc (select (> ${V("PickAcc")} 0.0) 0.0 -1.0))
  (for to2 (range n)
    (bind w2 (CallFunction|TransitionWeight :From from :To to2))
    (Variables|Default|SetPickAcc (+ ${V("PickAcc")} (select (>= ${V("PickAcc")} 0.0) w2 0.0)))
    (Variables|Default|SetPickIndex (+ ${V("PickIndex")} (select (and (>= ${V("PickAcc")} 0.0) (and (<= ${V("PickAcc")} ${V("PickRoll")}) (< to2 (- n 1)))) 1 0))))
  (Variables|Default|SetWeatherState (Utilities|Array|Get(acopy) ${T("WeatherStates")} ${V("PickIndex")}))
  ${tail})`);
await writePick(PICK_TAIL);
await compile(MANAGER);
console.log("ASH-WCTRL Abfolgen geschrieben");
