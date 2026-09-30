// Paket 6 (Wetter, Temperatur, Müdigkeit, Schlafen, Lagerfeuer): Blueprint-Logik über Epics Unreal MCP (Blueprint-DSL).
// Editor offen, kein Play. Aufruf (Git Bash): MSYS_NO_PATHCONV=1 node Tools/add_paket6.mjs
// Reihenfolge: Tools/setup_paket6.py (leere Assets) -> dieses Skript (Variablen, Funktionen) -> setup_paket6.py
//   (Standardwerte, Speichern) -> Prüfungen Tools/check_temperature.py, Tools/check_weather.py.
// Mehrfach ausführbar: Funktionen werden jedes Mal neu geschrieben.
// DSL-Regeln (Ledger Task 3/5/6): eine Verzweigung (if, Cast, IsValid) ist immer die letzte Anweisung ihres Blocks –
//   danach läuft nichts weiter; Graphen mit Eltern-Aufruf nie per DSL neu schreiben; Aufrufe eigener Funktionen mit
//   Rückgabe erst per (bind x (CallFunction|…)) als Anweisung ausführen, dann x benutzen (verschachtelt in einem
//   Ausdruck bleibt der Knoten ohne Ausführung: "was pruned because its Exec pin is not connected").
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const SURVIVAL = "/Game/Ash/Systems/Survival";
const BFL_TEMP = `${SURVIVAL}/BFL_AshTemperature.BFL_AshTemperature`;
const MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager.BP_AshWeatherManager";
const MANAGER_C = `${MANAGER}_C`;
const BFL_WORLD = "/Game/Ash/Core/BFL_AshWorld.BFL_AshWorld";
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
  console.log(`ASH-P6 Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-P6 ${short(bp)} kompiliert`); };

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
// Dispatcher anlegen, falls er fehlt. params: [Name, Typ] wie bei ensureVars.
async function ensureDispatcher(bp, have, name, params) {
  if (have.includes(name)) return;
  const g = await call("add_event_dispatcher", { blueprint: { refPath: bp }, name });
  for (const [pn, pt] of params) {
    if (typeof pt === "string") await call("add_function_param", { graph: g, param_name: pn, param_type: pt, input_param: true });
    else await call("add_struct_function_param", { graph: g, param_name: pn, struct_type: pt, input_param: true });
  }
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

// ---------- 1) Temperatur-Formel ----------
// 50 = neutral (15 °C ohne Wetter, Kleidung, Feuer). Je Grad unter 15 °C 1,5 Punkte weniger; Wärmequellen zählen voll,
// Isolation halb, ein Dach über dem Kopf 10 Punkte. Schwellen (kalt < 30, frierend < 15) liegen in AC_AshTemperature.
await writeFn(BFL_TEMP, "CalcBodyTemperature",
  [["BaseTemp", "float"], ["WeatherMod", "float"], ["HeatFromSources", "float"], ["Insulation", "float"], ["bSheltered", "bool"], ["Temperature", "float", "out"]],
  `(fn CalcBodyTemperature (BaseTemp WeatherMod HeatFromSources Insulation bSheltered)
  (return (Math|Float|Clamp(Float)
    (+ (+ (+ 50.0 (* (- (+ BaseTemp WeatherMod) 15.0) 1.5)) HeatFromSources) (+ (* Insulation 0.5) (select bSheltered 10.0 0.0)))
    0.0 100.0)))`);
await compile(BFL_TEMP);

// ---------- 2) Wettermanager ----------
// Ein Actor je Welt, vom BP_AshGameState auf dem Server erzeugt und an alle repliziert. Er hält die Spielzeit
// (TimeOfDay 0–24, DayCount), die Jahreszeit und das Wetter. Die Uhr läuft auf jedem Rechner mit (flüssige Sonne), der
// Server gibt den Takt vor (Replikation 1×/s). Zustände sind GameplayTags (Ash.Weather.*, Ash.Season.*), die Stellwerte
// je Wetter/Jahreszeit stehen in gleich langen Listen (Standardwerte: Tools/setup_paket6.py).
// Andere Blueprints lesen TimeOfDay, DayCount, Season, WeatherState direkt (öffentliche Variablen).
{
  const have = await ensureVars(MANAGER, [
    ["TimeOfDay", "float", { rep: "Replicated" }], ["DayCount", "int", { rep: "Replicated" }],
    ["Season", TAG, { rep: "Replicated" }], ["WeatherState", TAG, { rep: "RepNotify" }],
    ["DayLengthMinutes", "float", { category: "Ash|Tuning" }], ["MorningHour", "float", { category: "Ash|Tuning" }],
    ["NightStartHour", "float", { category: "Ash|Tuning" }], ["NightEndHour", "float", { category: "Ash|Tuning" }],
    ["NightTempMod", "float", { category: "Ash|Tuning" }],
    ["WeatherStates", TAG, { container: "ARRAY", category: "Ash|Tuning" }],
    ["WeatherWeights", "float", { container: "ARRAY", category: "Ash|Tuning" }],
    ["WeatherTempMods", "float", { container: "ARRAY", category: "Ash|Tuning" }],
    ["WeatherMinMinutes", "float", { container: "ARRAY", category: "Ash|Tuning" }],
    ["WeatherMaxMinutes", "float", { container: "ARRAY", category: "Ash|Tuning" }],
    ["SeasonStates", TAG, { container: "ARRAY", category: "Ash|Tuning" }],
    ["SeasonDayTemps", "float", { container: "ARRAY", category: "Ash|Tuning" }],
    ["SeasonNightTemps", "float", { container: "ARRAY", category: "Ash|Tuning" }],
    ["SeasonGrowth", "float", { container: "ARRAY", category: "Ash|Tuning" }],
    ["WeatherSecondsLeft", "float"], ["LastHour", "int"], ["SkipHours", "float"],
    ["PickRoll", "float"], ["PickAcc", "float"], ["PickIndex", "int"]]);
  await ensureDispatcher(MANAGER, have, "OnHourPassed", [["Hour", "int"]]);
  await ensureDispatcher(MANAGER, have, "OnWeatherChanged", [["NewState", TAG]]);
  await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: false });

  // Listen-Zugriff: Wert zur aktuellen Jahreszeit bzw. zum aktuellen Wetter; fehlt der Zustand in der Liste, gilt 0
  // (Index auf 0 begrenzt, damit der Array-Knoten nicht mit -1 warnt).
  const lookup = (states, state, values) =>
    `(* (Utilities|Array|Get(acopy) (Variables|Ash|Tuning|Get${values}) (Math|Integer|Max(Integer) (Utilities|Array|FindItem (Variables|Ash|Tuning|Get${states}) (Variables|Default|Get${state})) 0))
        (select (>= (Utilities|Array|FindItem (Variables|Ash|Tuning|Get${states}) (Variables|Default|Get${state})) 0) 1.0 0.0))`;

  await writeFn(MANAGER, "IsNight", [["bNight", "bool", "out"]], `(fn IsNight ()
  ; Nacht = NightStartHour (22) bis NightEndHour (6)
  (return (or (>= (Variables|Default|GetTimeOfDay) (Variables|Ash|Tuning|GetNightStartHour))
              (< (Variables|Default|GetTimeOfDay) (Variables|Ash|Tuning|GetNightEndHour)))))`);

  await writeFn(MANAGER, "GetTemperatureModifier", [["Modifier", "float", "out"]], `(fn GetTemperatureModifier ()
  ; Wetter (klar 0, Nebel -3, Regen -6) plus Nacht (-8); AC_AshTemperature zaehlt das zur Basis-Temperatur
  (bind night (CallFunction|IsNight))
  (return (+ ${lookup("WeatherStates", "WeatherState", "WeatherTempMods")}
             (select night (Variables|Ash|Tuning|GetNightTempMod) 0.0))))`);

  await writeFn(MANAGER, "GetBaseTemperature", [["Celsius", "float", "out"]], `(fn GetBaseTemperature ()
  ; Luft-Temperatur der Jahreszeit in Grad Celsius, tags und nachts (Herbst 12 / 4)
  (bind night (CallFunction|IsNight))
  (return (select night
            ${lookup("SeasonStates", "Season", "SeasonNightTemps")}
            ${lookup("SeasonStates", "Season", "SeasonDayTemps")})))`);

  await writeFn(MANAGER, "GetGrowthFactor", [["Factor", "float", "out"]], `(fn GetGrowthFactor ()
  ; Wachstum von Pflanzen je Jahreszeit (Herbst 0,7) – Verbraucher folgen in Teil 2
  (return ${lookup("SeasonStates", "Season", "SeasonGrowth")}))`);

  await writeFn(MANAGER, "SumWeights", [["Total", "float", "out"]], `(fn SumWeights ()
  (Variables|Default|SetPickAcc 0.0)
  (for w (Variables|Ash|Tuning|GetWeatherWeights)
    (Variables|Default|SetPickAcc (+ (Variables|Default|GetPickAcc) w)))
  (return (Variables|Default|GetPickAcc)))`);

  await writeFn(MANAGER, "RollWeatherDuration", [], `(fn RollWeatherDuration ()
  ; Dauer des aktuellen Wetters in Sekunden Echtzeit (Liste in Minuten)
  (Variables|Default|SetWeatherSecondsLeft
    (* 60.0 (Math|Random|RandomFloatinRange
      ${lookup("WeatherStates", "WeatherState", "WeatherMinMinutes")}
      ${lookup("WeatherStates", "WeatherState", "WeatherMaxMinutes")}))))`);

  await writeFn(MANAGER, "PickNextWeather", [], `(fn PickNextWeather ()
  ; Server: naechstes Wetter nach Gewicht ziehen. Der Wurf wird gemerkt (der Zufalls-Knoten wuerfelt sonst bei jeder
  ; Benutzung neu); gewaehlt ist der erste Eintrag, dessen aufgelaufenes Gewicht ueber dem Wurf liegt.
  (bind total (CallFunction|SumWeights))
  (Variables|Default|SetPickRoll (Math|Random|RandomFloatinRange 0.0 total))
  (Variables|Default|SetPickAcc 0.0)
  (Variables|Default|SetPickIndex 0)
  (for i (range (Utilities|Array|Length (Variables|Ash|Tuning|GetWeatherWeights)))
    (Variables|Default|SetPickAcc (+ (Variables|Default|GetPickAcc) (Utilities|Array|Get(acopy) (Variables|Ash|Tuning|GetWeatherWeights) i)))
    (Variables|Default|SetPickIndex
      (+ (Variables|Default|GetPickIndex)
         (select (and (<= (Variables|Default|GetPickAcc) (Variables|Default|GetPickRoll))
                      (< i (- (Utilities|Array|Length (Variables|Ash|Tuning|GetWeatherWeights)) 1))) 1 0))))
  (Variables|Default|SetWeatherState (Utilities|Array|Get(acopy) (Variables|Ash|Tuning|GetWeatherStates) (Variables|Default|GetPickIndex)))
  (CallFunction|RollWeatherDuration))`);

  await writeFn(MANAGER, "SetWeather", [["NewState", TAG]], `(fn SetWeather (NewState)
  ; Server: Wetter festlegen (Ereignisse, Laden, Test); es haelt so lange wie ein gezogenes Wetter dieser Art
  (if (Networking|HasAuthority)
    (Variables|Default|SetWeatherState NewState)
    (CallFunction|RollWeatherDuration)))`);

  await writeFn(MANAGER, "SetTimeOfDay", [["NewTime", "float"]], `(fn SetTimeOfDay (NewTime)
  ; Server: Uhr stellen (Laden, Test); die volle Stunde gilt als schon gemeldet
  (if (Networking|HasAuthority)
    (Variables|Default|SetTimeOfDay (Math|Float|%(Float) NewTime 24.0))
    (Variables|Default|SetLastHour (Math|Float|Floor (Variables|Default|GetTimeOfDay)))))`);

  await writeFn(MANAGER, "SkipToMorning", [["Hours", "float", "out"]], `(fn SkipToMorning ()
  ; Server: Zeit bis MorningHour (6 Uhr) ueberspringen, liefert die uebersprungenen Stunden. Der Tag zaehlt weiter, wenn
  ; dabei Mitternacht ueberschritten wird (Start nach 6 Uhr). Das laufende Wetter altert um die uebersprungene Zeit.
  (if (Networking|HasAuthority)
    (Variables|Default|SetSkipHours (Math|Float|%(Float) (+ (- (Variables|Ash|Tuning|GetMorningHour) (Variables|Default|GetTimeOfDay)) 24.0) 24.0))
    (Variables|Default|SetDayCount (+ (Variables|Default|GetDayCount) (select (> (Variables|Default|GetTimeOfDay) (Variables|Ash|Tuning|GetMorningHour)) 1 0)))
    (Variables|Default|SetTimeOfDay (Variables|Ash|Tuning|GetMorningHour))
    (Variables|Default|SetLastHour (Math|Float|Floor (Variables|Default|GetTimeOfDay)))
    (Variables|Default|SetWeatherSecondsLeft
      (- (Variables|Default|GetWeatherSecondsLeft) (* (Variables|Default|GetSkipHours) (* (Variables|Ash|Tuning|GetDayLengthMinutes) 2.5))))
    (return (Variables|Default|GetSkipHours))
    (else
      (return 0.0))))`);

  await writeFn(MANAGER, "CheckHour", [], `(fn CheckHour ()
  ; Server: volle Stunde erreicht -> OnHourPassed (Muedigkeit, spaeter Spawner)
  (if (!= (Math|Float|Floor (Variables|Default|GetTimeOfDay)) (Variables|Default|GetLastHour))
    (Variables|Default|SetLastHour (Math|Float|Floor (Variables|Default|GetTimeOfDay)))
    (Default|CallOnHourPassed :Hour (Variables|Default|GetLastHour))))`);

  await writeFn(MANAGER, "CheckWeather", [], `(fn CheckWeather ()
  (if (<= (Variables|Default|GetWeatherSecondsLeft) 0.0)
    (CallFunction|PickNextWeather)))`);

  await writeFn(MANAGER, "ServerClockStep", [["DeltaSeconds", "float"]], `(fn ServerClockStep (DeltaSeconds)
  ; 24 Stunden in DayLengthMinutes Minuten Echtzeit. Erst den Tag zaehlen, dann die Uhr stellen (beides rechnet mit der
  ; alten Uhrzeit), dann Stunde und Wetter pruefen.
  (bind newTime (+ (Variables|Default|GetTimeOfDay) (* DeltaSeconds (/ 24.0 (* (Math|Float|Max(Float) (Variables|Ash|Tuning|GetDayLengthMinutes) 0.1) 60.0)))))
  (Variables|Default|SetDayCount (+ (Variables|Default|GetDayCount) (select (>= newTime 24.0) 1 0)))
  (Variables|Default|SetTimeOfDay (Math|Float|%(Float) newTime 24.0))
  (Variables|Default|SetWeatherSecondsLeft (- (Variables|Default|GetWeatherSecondsLeft) DeltaSeconds))
  (CallFunction|CheckHour)
  (CallFunction|CheckWeather))`);

  await writeFn(MANAGER, "ClientClockStep", [["DeltaSeconds", "float"]], `(fn ClientClockStep (DeltaSeconds)
  ; Mitspieler: Uhr zwischen zwei Server-Meldungen weiterlaufen lassen (die Meldung ueberschreibt den Wert)
  (Variables|Default|SetTimeOfDay (Math|Float|%(Float)
    (+ (Variables|Default|GetTimeOfDay) (* DeltaSeconds (/ 24.0 (* (Math|Float|Max(Float) (Variables|Ash|Tuning|GetDayLengthMinutes) 0.1) 60.0))))
    24.0)))`);

  await writeFn(MANAGER, "OnRep_WeatherState", [], `(fn OnRep_WeatherState ()
  ; laeuft auf jedem Rechner, wenn sich das Wetter aendert
  (Default|CallOnWeatherChanged :NewState (Variables|Default|GetWeatherState)))`);

  {
    const graph = { refPath: `${MANAGER}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (if (Networking|HasAuthority)
    (Variables|Default|SetLastHour (Math|Float|Floor (Variables|Default|GetTimeOfDay)))
    (CallFunction|RollWeatherDuration)))

(event EventTick (DeltaSeconds)
  (if (Networking|HasAuthority)
    (CallFunction|ServerClockStep :DeltaSeconds DeltaSeconds)
    (else
      (CallFunction|ClientClockStep :DeltaSeconds DeltaSeconds))))` });
  }
  await compile(MANAGER);
}

// ---------- 3) Zugriff und Erzeugen ----------
await writeFn(BFL_WORLD, "GetWeatherManager", [["Manager", { class: MANAGER_C }, "out"]], `(fn GetWeatherManager ()
  ; Der Wettermanager dieser Welt oder nichts (Karte ohne BP_AshGameState bzw. beim Mitspieler noch nicht angekommen)
  (bind manager (Actor|GetActorOfClass :ActorClass "${MANAGER_C}"))
  (return manager))`);
await compile(BFL_WORLD);

await writeFn(GAMESTATE, "SpawnWeatherManager", [], `(fn SpawnWeatherManager ()
  ; Server: genau ein Wettermanager je Welt
  (if (Networking|HasAuthority)
    (Game|SpawnActorfromClass :Class "${MANAGER_C}" :SpawnTransform (Math|Transform|MakeTransform) :CollisionHandlingOverride "AlwaysSpawn")))`);
{
  // Ereignis-Graph nie per DSL neu schreiben (Eltern-Aufrufe) -> BeginPlay-Knoten holen und den Aufruf anhängen
  const graph = { refPath: `${GAMESTATE}:EventGraph` };
  if (!(await call("find_nodes", { graph, title: "SpawnWeatherManager" })).length) {
    const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
    const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
    const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt`); return i; };
    const ev = await call("add_event", { blueprint: { refPath: GAMESTATE }, event_name: "ReceiveBeginPlay", position: { x: 0, y: 0 } });
    const fn = await call("create_node", { graph, type_id: "CallFunction|SpawnWeatherManager", pos: { x: 500, y: 0 } });
    const ei = await info(ev), fi = await info(fn);
    console.log("ASH-P6 BeginPlay-Knoten:", JSON.stringify(ei).slice(0, 400));
    await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
    console.log("ASH-P6 BP_AshGameState: BeginPlay -> SpawnWeatherManager verdrahtet");
  }
}
await compile(GAMESTATE);
console.log(await call("read_graph_dsl", { graph: { refPath: `${GAMESTATE}:EventGraph` } }));

console.log("ASH-P6 fertig – jetzt Tools/setup_paket6.py (Standardwerte, Speichern), dann die Prüfungen");
