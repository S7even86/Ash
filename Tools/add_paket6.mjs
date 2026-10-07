// Paket 6 (Wetter, Temperatur, Müdigkeit, Schlafen, Lagerfeuer): Blueprint-Logik über Epics Unreal MCP (Blueprint-DSL).
// Editor offen, kein Play. Aufruf (Git Bash): MSYS_NO_PATHCONV=1 node Tools/add_paket6.mjs
// Reihenfolge: Tools/setup_paket6.py (leere Assets) -> dieses Skript (Variablen, Funktionen) -> setup_paket6.py
//   (Standardwerte, Speichern) -> Prüfungen Tools/check_temperature.py, Tools/check_weather.py.
// Mehrfach ausführbar: Funktionen werden jedes Mal neu geschrieben.
// ACHTUNG (04.10.): Tools/add_water.mjs schreibt AC_AshTemperature.StepTemperature und GetFatigueText mit Wasser/Nässe neu –
//   nach einem Lauf dieses Skripts immer `MSYS_NO_PATHCONV=1 node Tools/add_water.mjs` ausführen.
// DSL-Regeln (Ledger Task 3/5/6): eine Verzweigung (if, Cast, IsValid) ist immer die letzte Anweisung ihres Blocks –
//   danach läuft nichts weiter; Graphen mit Eltern-Aufruf nie per DSL neu schreiben; Aufrufe eigener Funktionen mit
//   Rückgabe erst per (bind x (CallFunction|…)) als Anweisung ausführen, dann x benutzen (verschachtelt in einem
//   Ausdruck bleibt der Knoten ohne Ausführung: "was pruned because its Exec pin is not connected").
// Interface Task 3 (07.10.): danach Tools/add_hud.mjs ausführen (baut WBP_AshSurvivalInfo zur Zeit/Wetter-Pille um, schreibt UpdateInfo neu, ergänzt AC_AshTemperature.GetWarmth01).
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
  console.log(`ASH-P6 Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-P6 ${short(bp)} kompiliert`); };

// Gemeinsame Funktion der Bauteile: Status-Effekt an- oder abschalten (owner = DSL-Ausdruck für die Figur).
// Nie doppelt anwenden: ESRPG schaltet einen Tempo-Effekt sonst wieder aus (docs/reference/esrpg-intern.md §2).
const SET_EFFECT_FN = owner => `(fn SetEffect (Handle bWanted)
  (bind has (AbylitySystemLibrary|StatusEffects|DoesActorHasStatusEffectwithHandle :TargetActor ${owner} :StatusEffectHandle Handle))
  (if (and bWanted (not has))
    (bind pawn (Utilities|Casting|CastToPawn :Object ${owner})
      (:then
        (AbylitySystemLibrary|StatusEffects|ApplyStatusEffecttoActor :TargetActor pawn :StatusEffectHandle Handle :InstigatorPawn pawn))
      (:CastFailed))
    (elif (and has (not bWanted))
      (AbylitySystemLibrary|StatusEffects|RemoveStatusEffectfromActorbyHandle :TargetActor ${owner} :StatusEffectHandle Handle))))`;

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

// ---------- 1b) BP_AshSaveActor: Kopie von ESRPG BP_PatrolPoint ohne dessen Wegpunkt-Variablen ----------
// Bleibt: SaveID, GetSaveID_BPI/SetSaveID_BPI, SaveData_BPI (Klasse + Transform + GetFormattedVariables_BPI in den
// Spielstand), LoadData_BPI (reicht den Spielstand an Bauteile weiter). Kinder überschreiben GetFormattedVariables_BPI
// und LoadData_BPI.
const SAVE_ACTOR = "/Game/Ash/Core/BP_AshSaveActor.BP_AshSaveActor";
{
  const have = await call("list_variables", { blueprint: { refPath: SAVE_ACTOR } });
  const drop = ["NextPatrolPoints", "Guard", "MinMoves", "MaxMoves", "MovesRange", "MinWaitTime", "MaxWaitTime"].filter(v => have.includes(v));
  for (const name of drop) await call("remove_variable", { blueprint: { refPath: SAVE_ACTOR }, name });
  if (drop.length) { await compile(SAVE_ACTOR); console.log("ASH-P6 BP_AshSaveActor: Variablen entfernt:", drop.join(", ")); }
}

// ---------- 1c) Himmels-Treiber ----------
// Ein Actor je Karte, der das Sichtbare stellt; der Wettermanager ruft auf jedem Rechner je Bild ApplySky.
// Grundfassung (Testkarte, jede Karte mit Engine-Himmel): dreht das Richtungslicht als Sonne (6–18 Uhr) bzw. Mond,
// stellt die Helligkeit und den Höhennebel. Im Tal übernimmt BP_AshSkyDriver_MGE die Grundwerte aus der MGE-Tageszeit.
// Der Manager kennt nur diese Klasse – kein Verweis auf Hersteller-Inhalte.
{
  await ensureVars(DRIVER, [
    ["SunLight", { class: "/Script/Engine.DirectionalLight" }], ["FogActor", { class: "/Script/Engine.ExponentialHeightFog" }],
    ["SunYaw", "float", { category: "Ash|Tuning" }], ["DayIntensity", "float", { category: "Ash|Tuning" }],
    ["MoonIntensity", "float", { category: "Ash|Tuning" }], ["OvercastSunLoss", "float", { category: "Ash|Tuning" }],
    ["BaseFogDensity", "float"]]);
  await call("compile_blueprint", { blueprint: { refPath: DRIVER }, warnings_as_errors: false });
  const FOGC = `(Actor|GetComponentbyClass :self (Variables|Default|GetFogActor) :ComponentClass "/Script/Engine.ExponentialHeightFogComponent")`;
  const SUNC = `(Class|Light|GetLightComponent :self (Variables|Default|GetSunLight))`;

  await writeFn(DRIVER, "RememberFog", [], `(fn RememberFog ()
  ; Nebeldichte der Karte = Grundwert bei klarem Wetter
  (Utilities|IsValid (Variables|Default|GetFogActor)
    (:"Is Valid"
      (Variables|Default|SetBaseFogDensity (Class|ExponentialHeightFogComponent|GetFogDensity :self ${FOGC})))
    (:"Is Not Valid")))`);

  await writeFn(DRIVER, "FindSkyActors", [], `(fn FindSkyActors ()
  ; Sonne und Nebel der Karte merken (fehlt eines, bleibt der Verweis leer und der Teil wird uebersprungen)
  (bind sun (Actor|GetActorOfClass :ActorClass "/Script/Engine.DirectionalLight"))
  (Variables|Default|SetSunLight sun)
  (bind fog (Actor|GetActorOfClass :ActorClass "/Script/Engine.ExponentialHeightFog"))
  (Variables|Default|SetFogActor fog)
  (CallFunction|RememberFog))`);

  await writeFn(DRIVER, "ResetFog", [], `(fn ResetFog ()
  (Utilities|IsValid (Variables|Default|GetFogActor)
    (:"Is Valid"
      (Rendering|Components|ExponentialHeightFog|SetFogDensity :self ${FOGC} :Value (Variables|Default|GetBaseFogDensity)))
    (:"Is Not Valid")))`);

  await writeFn(DRIVER, "UpdateBase", [["TimeOfDay", "float"]], `(fn UpdateBase (TimeOfDay)
  ; Grundwerte zur Uhrzeit, ohne Wetter. Sonne: geht um 6 auf, steht um 12 senkrecht, geht um 18 unter; danach derselbe
  ; Bogen als Mond (Mitternacht senkrecht). angle = Hoehe auf dem Bogen (0 Aufgang, 90 oben, 180 Untergang).
  ; Nahe am Horizont wird das Licht ausgeblendet. Kinder (MGE) ueberschreiben diese Funktion.
  (bind day (and (>= TimeOfDay 6.0) (< TimeOfDay 18.0)))
  (bind angle (- (* (/ (- TimeOfDay 6.0) 24.0) 360.0) (select day 0.0 180.0)))
  (CallFunction|ResetFog)
  (Utilities|IsValid (Variables|Default|GetSunLight)
    (:"Is Valid"
      (Transformation|SetActorRotation :self (Variables|Default|GetSunLight)
        :NewRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch (- 0.0 angle) :Yaw (Variables|Ash|Tuning|GetSunYaw)))
      (Rendering|Components|Light|SetIntensity :self ${SUNC}
        :NewIntensity (* (select day (Variables|Ash|Tuning|GetDayIntensity) (Variables|Ash|Tuning|GetMoonIntensity))
                         (Math|Float|Clamp(Float) (* (Math|Trig|Sin(Degrees) angle) 4.0) 0.0 1.0)))
      ; Mond (S7even 30.09.: „sieht aus wie die Sonne“): kuehles Licht und fast keine Scheibe am Himmel
      (Rendering|Components|Light|SetLightColor :self ${SUNC}
        :NewLightColor (select day (Utilities|Struct|MakeLinearColor :R 1.0 :G 1.0 :B 1.0 :A 1.0) (Utilities|Struct|MakeLinearColor :R 0.55 :G 0.65 :B 1.0 :A 1.0)))
      (Rendering|Lighting|SetAtmosphereSunDiskColorScale
        :self (Actor|GetComponentbyClass :self (Variables|Default|GetSunLight) :ComponentClass "/Script/Engine.DirectionalLightComponent")
        :NewValue (select day (Utilities|Struct|MakeLinearColor :R 1.0 :G 1.0 :B 1.0 :A 1.0) (Utilities|Struct|MakeLinearColor :R 0.02 :G 0.02 :B 0.03 :A 1.0))))
    (:"Is Not Valid")))`);

  await writeFn(DRIVER, "AddFog", [["FogAdd", "float"]], `(fn AddFog (FogAdd)
  (Utilities|IsValid (Variables|Default|GetFogActor)
    (:"Is Valid"
      (Rendering|Components|ExponentialHeightFog|SetFogDensity :self ${FOGC}
        :Value (+ (Class|ExponentialHeightFogComponent|GetFogDensity :self ${FOGC}) FogAdd)))
    (:"Is Not Valid")))`);

  await writeFn(DRIVER, "ApplyWeatherOnTop", [["FogAdd", "float"], ["Overcast", "float"]], `(fn ApplyWeatherOnTop (FogAdd Overcast)
  ; Wetter auf die Grundwerte: mehr Nebel, Bewoelkung daempft das Licht
  (CallFunction|AddFog :FogAdd FogAdd)
  (Utilities|IsValid (Variables|Default|GetSunLight)
    (:"Is Valid"
      (Rendering|Components|Light|SetIntensity :self ${SUNC}
        :NewIntensity (* (Class|LightComponentBase|GetIntensity :self ${SUNC}) (- 1.0 (* Overcast (Variables|Ash|Tuning|GetOvercastSunLoss))))))
    (:"Is Not Valid")))`);

  await writeFn(DRIVER, "ApplySky", [["TimeOfDay", "float"], ["FogAdd", "float"], ["Overcast", "float"]], `(fn ApplySky (TimeOfDay FogAdd Overcast)
  (CallFunction|UpdateBase :TimeOfDay TimeOfDay)
  (CallFunction|ApplyWeatherOnTop :FogAdd FogAdd :Overcast Overcast))`);

  {
    const graph = { refPath: `${DRIVER}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (CallFunction|FindSkyActors))` });
  }
  await compile(DRIVER);
}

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
    ["PickRoll", "float"], ["PickAcc", "float"], ["PickIndex", "int"],
    ["SaveVars", "string", { container: "ARRAY" }],
    ["WeatherFogAdd", "float", { container: "ARRAY", category: "Ash|Tuning" }],
    ["WeatherOvercast", "float", { container: "ARRAY", category: "Ash|Tuning" }],
    ["VisualBlendSpeed", "float", { category: "Ash|Tuning" }],
    ["SkyDriver", { class: DRIVER_C }], ["FogBlend", "float"], ["OvercastBlend", "float"]]);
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

  // ACHTUNG: Tools/add_weather_control.mjs schreibt diese Funktion neu (Regenstärke, Wetter Schritt 1) – nach einem erneuten Lauf dieses Skripts add_weather_control.mjs wieder ausführen.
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

  // ACHTUNG: Tools/add_weather_control.mjs schreibt PickNextWeather (Abfolgen je Jahreszeit/Tageszeit) neu – nach einem erneuten Lauf dieses Skripts add_weather_control.mjs wieder ausführen.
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

  // ACHTUNG: Tools/add_weather_control.mjs schreibt diese Funktion neu (Regenstärke, Wetter Schritt 1) – nach einem erneuten Lauf dieses Skripts add_weather_control.mjs wieder ausführen.
  await writeFn(MANAGER, "SetWeather", [["NewState", TAG]], `(fn SetWeather (NewState)
  ; Server: Wetter festlegen (Ereignisse, Laden, Test); es haelt so lange wie ein gezogenes Wetter dieser Art.
  ; Beim Mitspieler (Konsole im falschen Fenster): Hinweis statt stiller Wirkungslosigkeit
  (if (Networking|HasAuthority)
    (Variables|Default|SetWeatherState NewState)
    (CallFunction|RollWeatherDuration)
    (else
      (Development|PrintString :InString "Nur im Fenster des Hosts (das Fenster im Editor) - hier aendert der Befehl nichts." :bPrintToScreen true :bPrintToLog true :Duration 6.0))))`);

  await writeFn(MANAGER, "SetWeatherIndex", [["Index", "int"]], `(fn SetWeatherIndex (Index)
  ; Server: Wetter nach Platz in der Liste (0 klar, 1 Nebel, 2 Regen) - fuer die Konsole: ke * SetWeatherIndex 2
  (CallFunction|SetWeather :NewState (Utilities|Array|Get(acopy) (Variables|Ash|Tuning|GetWeatherStates)
    (Math|Integer|Clamp(Integer) Index 0 (- (Utilities|Array|Length (Variables|Ash|Tuning|GetWeatherStates)) 1)))))`);

  await writeFn(MANAGER, "SetTimeOfDay", [["NewTime", "float"]], `(fn SetTimeOfDay (NewTime)
  ; Server: Uhr stellen (Laden, Test); die volle Stunde gilt als schon gemeldet
  (if (Networking|HasAuthority)
    (Variables|Default|SetTimeOfDay (Math|Float|%(Float) NewTime 24.0))
    (Variables|Default|SetLastHour (Math|Float|Floor (Variables|Default|GetTimeOfDay)))
    (else
      (Development|PrintString :InString "Nur im Fenster des Hosts (das Fenster im Editor) - hier aendert der Befehl nichts." :bPrintToScreen true :bPrintToLog true :Duration 6.0))))`);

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

  await writeFn(MANAGER, "FindSkyDriver", [], `(fn FindSkyDriver ()
  (bind driver (Actor|GetActorOfClass :ActorClass "${DRIVER_C}"))
  (Variables|Default|SetSkyDriver driver))`);

  await writeFn(MANAGER, "UpdateVisuals", [["DeltaSeconds", "float"]], `(fn UpdateVisuals (DeltaSeconds)
  ; Jeder Rechner, jedes Bild: Nebel und Bewoelkung weich zum Wert des aktuellen Wetters ueberblenden und dem
  ; Himmels-Treiber der Karte geben. Ohne Treiber in der Karte passiert nichts (naechstes Bild erneut suchen).
  (Variables|Default|SetFogBlend (Math|Interpolation|FInterpTo :Current (Variables|Default|GetFogBlend)
    :Target ${lookup("WeatherStates", "WeatherState", "WeatherFogAdd")} :DeltaTime DeltaSeconds :InterpSpeed (Variables|Ash|Tuning|GetVisualBlendSpeed)))
  (Variables|Default|SetOvercastBlend (Math|Interpolation|FInterpTo :Current (Variables|Default|GetOvercastBlend)
    :Target ${lookup("WeatherStates", "WeatherState", "WeatherOvercast")} :DeltaTime DeltaSeconds :InterpSpeed (Variables|Ash|Tuning|GetVisualBlendSpeed)))
  (Utilities|IsValid (Variables|Default|GetSkyDriver)
    (:"Is Valid"
      (Class|BPAshSkyDriver|ApplySky :self (Variables|Default|GetSkyDriver) :TimeOfDay (Variables|Default|GetTimeOfDay)
        :FogAdd (Variables|Default|GetFogBlend) :Overcast (Variables|Default|GetOvercastBlend)))
    (:"Is Not Valid"
      (CallFunction|FindSkyDriver))))`);

  await writeFn(MANAGER, "ServerClockStep", [["DeltaSeconds", "float"]], `(fn ServerClockStep (DeltaSeconds)
  ; 24 Stunden in DayLengthMinutes Minuten Echtzeit. Erst den Tag zaehlen, dann die Uhr stellen (beides rechnet mit der
  ; alten Uhrzeit), dann Stunde und Wetter pruefen.
  (bind newTime (+ (Variables|Default|GetTimeOfDay) (* DeltaSeconds (/ 24.0 (* (Math|Float|Max(Float) (Variables|Ash|Tuning|GetDayLengthMinutes) 0.1) 60.0)))))
  (Variables|Default|SetDayCount (+ (Variables|Default|GetDayCount) (select (>= newTime 24.0) 1 0)))
  (Variables|Default|SetTimeOfDay (Math|Float|%(Float) newTime 24.0))
  (Variables|Default|SetWeatherSecondsLeft (- (Variables|Default|GetWeatherSecondsLeft) DeltaSeconds))
  (CallFunction|CheckHour)
  (CallFunction|CheckWeather)
  (CallFunction|UpdateVisuals :DeltaSeconds DeltaSeconds))`);

  await writeFn(MANAGER, "ClientClockStep", [["DeltaSeconds", "float"]], `(fn ClientClockStep (DeltaSeconds)
  ; Mitspieler: Uhr zwischen zwei Server-Meldungen weiterlaufen lassen (die Meldung ueberschreibt den Wert)
  (Variables|Default|SetTimeOfDay (Math|Float|%(Float)
    (+ (Variables|Default|GetTimeOfDay) (* DeltaSeconds (/ 24.0 (* (Math|Float|Max(Float) (Variables|Ash|Tuning|GetDayLengthMinutes) 0.1) 60.0))))
    24.0))
  (CallFunction|UpdateVisuals :DeltaSeconds DeltaSeconds))`);

  // Speichern/Laden über ESRPG (Elternklasse BP_AshSaveActor, feste negative SaveID): Uhr, Tag, Wetter als Texte
  // "Name_/_Wert". Das Wetter als Platz in der Liste WeatherStates (Blueprints können aus einem Namen keinen Tag machen).
  // ACHTUNG: Tools/add_weather_control.mjs schreibt diese Funktion neu (Regenstärke, Wetter Schritt 1) – nach einem erneuten Lauf dieses Skripts add_weather_control.mjs wieder ausführen.
  await writeFn(MANAGER, "GetFormattedVariables_BPI", [], `(fn GetFormattedVariables_BPI ()
  (Utilities|Array|Clear (Variables|Default|GetSaveVars))
  (Utilities|Array|Add (Variables|Default|GetSaveVars) (SaveLibrary|Conversions|Float|FormatFloatVariabletoString "TimeOfDay" (Variables|Default|GetTimeOfDay)))
  (Utilities|Array|Add (Variables|Default|GetSaveVars) (SaveLibrary|Conversions|Integer|FormatIntegerVariabletoString "DayCount" (Variables|Default|GetDayCount)))
  (Utilities|Array|Add (Variables|Default|GetSaveVars) (SaveLibrary|Conversions|Integer|FormatIntegerVariabletoString "WeatherIndex"
    (Utilities|Array|FindItem (Variables|Ash|Tuning|GetWeatherStates) (Variables|Default|GetWeatherState))))
  (Utilities|Array|Add (Variables|Default|GetSaveVars) (SaveLibrary|Conversions|Float|FormatFloatVariabletoString "WeatherSecondsLeft" (Variables|Default|GetWeatherSecondsLeft)))
  (return (Variables|Default|GetSaveVars)))`);

  // ACHTUNG: Tools/add_weather_control.mjs schreibt diese Funktion neu (Regenstärke, Wetter Schritt 1) – nach einem erneuten Lauf dieses Skripts add_weather_control.mjs wieder ausführen.
  await writeFn(MANAGER, "LoadData_BPI", [], `(fn LoadData_BPI (SaveData)
  ; Fehlt der Eintrag (alter Spielstand, neues Spiel), bleibt alles wie es ist. Immer "true": ein "false" meldet ESRPG
  ; als Fehler in roter Schrift.
  (bind (found data) (Interfaces|BPIGameSave|Load|GetActorSaveDataBPI(Message) SaveData (Variables|SaveSystem|GetSaveID)))
  (if found
    (bind (cls transform vars) (Utilities|Struct|BreakSTRSaveDataActor data))
    (bind (okTime time) (SaveLibrary|Conversions|Float|GetFormattedVariableFloatValue vars "TimeOfDay"))
    (bind (okDay day) (SaveLibrary|Conversions|Integer|GetFormattedVariableIntegerValue vars "DayCount"))
    (bind (okWeather weather) (SaveLibrary|Conversions|Integer|GetFormattedVariableIntegerValue vars "WeatherIndex"))
    (bind (okLeft left) (SaveLibrary|Conversions|Float|GetFormattedVariableFloatValue vars "WeatherSecondsLeft"))
    (Variables|Default|SetTimeOfDay (select okTime time (Variables|Default|GetTimeOfDay)))
    (Variables|Default|SetLastHour (Math|Float|Floor (Variables|Default|GetTimeOfDay)))
    (Variables|Default|SetDayCount (select okDay day (Variables|Default|GetDayCount)))
    (Variables|Default|SetWeatherState
      (select (and okWeather (and (>= weather 0) (< weather (Utilities|Array|Length (Variables|Ash|Tuning|GetWeatherStates)))))
        (Utilities|Array|Get(acopy) (Variables|Ash|Tuning|GetWeatherStates) (Math|Integer|Max(Integer) weather 0))
        (Variables|Default|GetWeatherState)))
    (Variables|Default|SetWeatherSecondsLeft (select okLeft left (Variables|Default|GetWeatherSecondsLeft)))
    (return true)
    (else
      (return true))))`);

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

// ---------- 4) Temperatur der Spielfigur ----------
// Bauteil an BP_AshPlayerCharacter. Der Server rechnet einmal je Sekunde den Zielwert (Formel in BFL_AshTemperature)
// aus Jahreszeit + Wetter + Nacht (Wettermanager), Lagerfeuern in der Nähe, Kleidung (Isolation) und Dach; die
// Körpertemperatur nähert sich dem Ziel mit ChangePerSecond. Unter ColdBelow "kalt" (Effekt Ash_Cold: langsamer), unter
// FreezingBelow "frierend" (zusätzlich Ash_Freezing: Schaden). BodyTemperature und TemperatureState replizieren.
// Wärmequelle ist vorerst jedes brennende ESRPG-Lagerfeuer (BP_Building_Campfire.TurnedOn) – keine ESRPG-Änderung.
const TEMP = `${SURVIVAL}/AC_AshTemperature.AC_AshTemperature`;
const HANDLE = { refPath: "/Script/Engine.DataTableRowHandle" };
const CAMPFIRE_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Campfire.BP_Building_Campfire_C";
const ATTRIBUTES_C = "/Game/EasySurvivalRPG/Blueprints/Components/BP_AttributesComponent.BP_AttributesComponent_C";
const IO = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/";
{
  const have = await ensureVars(TEMP, [
    ["BodyTemperature", "float", { rep: "RepNotify" }], ["TemperatureState", TAG, { rep: "Replicated" }],
    ["TargetTemperature", "float"], ["TemperatureLevel", "int"], ["HeatAcc", "float"], ["bWarnedNoManager", "bool"],
    ["StateTags", TAG, { container: "ARRAY", category: "Ash|Tuning" }],
    ["ColdBelow", "float", { category: "Ash|Tuning" }], ["FreezingBelow", "float", { category: "Ash|Tuning" }],
    ["ChangePerSecond", "float", { category: "Ash|Tuning" }], ["NoManagerBaseTemp", "float", { category: "Ash|Tuning" }],
    ["HeatRadius", "float", { category: "Ash|Tuning" }], ["HeatStrength", "float", { category: "Ash|Tuning" }],
    ["ShelterHeight", "float", { category: "Ash|Tuning" }],
    ["TorchHeat", "float", { category: "Ash|Tuning" }], ["TorchRadius", "float", { category: "Ash|Tuning" }],
    ["HandTorchHeat", "float", { category: "Ash|Tuning" }], ["HandTorchRadius", "float", { category: "Ash|Tuning" }],
    ["ColdEffect", HANDLE, { category: "Ash|Tuning" }], ["FreezingEffect", HANDLE, { category: "Ash|Tuning" }]]);
  await ensureDispatcher(TEMP, have, "OnTemperatureStateChanged", [["State", TAG]]);
  await call("compile_blueprint", { blueprint: { refPath: TEMP }, warnings_as_errors: false });
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const OWNER = "(Components|GetOwner)";

  // Wärmequellen (S7even 30.09.: „jede Art von Feuer“): Lagerfeuer und Ofen (HeatStrength/HeatRadius), Stand-,
  // Wand- und geworfene Fackel (TorchHeat/TorchRadius), Fackel in der Hand (HandTorchHeat/HandTorchRadius; gibt es nur,
  // solange sie ausgewählt ist, und brennt dann immer). Gebäude brennen, wenn ESRPG IsTurnedOn_BPI meldet.
  const HEAT_SOURCES = [
    [`${IO}BuildingObjects/Placeable/BP_Building_Campfire.BP_Building_Campfire_C`, "HeatStrength", "HeatRadius", true],
    [`${IO}BuildingObjects/Placeable/BP_Building_Furnace.BP_Building_Furnace_C`, "HeatStrength", "HeatRadius", true],
    [`${IO}BuildingObjects/Decorations/Torches/BP_Building_StandingTorch.BP_Building_StandingTorch_C`, "TorchHeat", "TorchRadius", true],
    [`${IO}BuildingObjects/Decorations/Torches/BP_Building_WallTorch.BP_Building_WallTorch_C`, "TorchHeat", "TorchRadius", true],
    [`${IO}Projectiles/Presets/BP_Projectile_Item_Torch.BP_Projectile_Item_Torch_C`, "TorchHeat", "TorchRadius", false],
    [`${IO}UsableItems/Presets/Torch/BP_UsableItem_Torch.BP_UsableItem_Torch_C`, "HandTorchHeat", "HandTorchRadius", false]];
  await writeFn(TEMP, "AddHeat", [["Source", { class: "/Script/Engine.Actor" }], ["bBurning", "bool"], ["Strength", "float"], ["Radius", "float"]], `(fn AddHeat (Source bBurning Strength Radius)
  ; brennend: Strength direkt an der Quelle, linear auf 0 bis Radius
  (Variables|Default|SetHeatAcc (+ (Variables|Default|GetHeatAcc)
    (select bBurning
      (* Strength (Math|Float|Max(Float) 0.0 (- 1.0 (/
        (Math|Vector|Distance(Vector) :V1 (Transformation|GetActorLocation :self Source) :V2 (Transformation|GetActorLocation :self ${OWNER}))
        (Math|Float|Max(Float) Radius 1.0)))))
      0.0))))`);
  await writeFn(TEMP, "GetHeatFromSources", [["Heat", "float", "out"]], `(fn GetHeatFromSources ()
  ; Summe ueber alle Feuer in der Welt (Liste im Skript Tools/add_paket6.mjs)
  (Variables|Default|SetHeatAcc 0.0)
${HEAT_SOURCES.map(([cls, strength, radius, iface], i) => `  (bind src${i} (Actor|GetAllActorsOfClass :ActorClass "${cls}"))
  (for x${i} src${i}
${iface ? `    (bind on${i} (Interfaces|BPIInteractionObject|IsTurnedonBPI(Message) :self x${i}))
    (CallFunction|AddHeat :Source x${i} :bBurning on${i} :Strength ${T(strength)} :Radius ${T(radius)}))` :
`    (CallFunction|AddHeat :Source x${i} :bBurning true :Strength ${T(strength)} :Radius ${T(radius)}))`}`).join("\n")}
  (return (Variables|Default|GetHeatAcc)))`);

  await writeFn(TEMP, "GetInsulation", [["Insulation", "float", "out"]], `(fn GetInsulation ()
  ; Isolation der angelegten Kleidung: ESRPG summiert den Kennwert Ash.Attributes.Insulation ueber die Ausruestung
  (bind attributes (Actor|GetComponentbyClass :self ${OWNER} :ComponentClass "${ATTRIBUTES_C}"))
  (Utilities|IsValid attributes
    (:"Is Valid"
      (return (Class|BPAttributesComponent|GetAttributeValue :self attributes
        :Attribute (GameplayTags|MakeLiteralGameplayTag "(TagName=\\"Ash.Attributes.Insulation\\")"))))
    (:"Is Not Valid"
      (return 0.0))))`);

  await writeFn(TEMP, "IsSheltered", [["bSheltered", "bool", "out"]], `(fn IsSheltered ()
  ; Dach ueber dem Kopf: Strahl von 1 m ueber der Figurenmitte nach oben bis ShelterHeight (die eigene Figur zaehlt nicht)
  (bind loc (Transformation|GetActorLocation :self ${OWNER}))
  (bind (hit blocked) (Collision|LineTraceByChannel
    :Start (+ loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 100.0))
    :End (+ loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z ${T("ShelterHeight")}))))
  (return blocked))`);

  await writeFn(TEMP, "SetEffect", [["Handle", HANDLE], ["bWanted", "bool"]], SET_EFFECT_FN(OWNER));

  await writeFn(TEMP, "ReconcileEffects", [], `(fn ReconcileEffects ()
  ; jede Sekunde abgleichen (nach dem Laden bringt ESRPG gespeicherte Effekte von selbst zurueck)
  (CallFunction|SetEffect :Handle ${T("ColdEffect")} :bWanted (>= (Variables|Default|GetTemperatureLevel) 1))
  (CallFunction|SetEffect :Handle ${T("FreezingEffect")} :bWanted (>= (Variables|Default|GetTemperatureLevel) 2)))`);

  await writeFn(TEMP, "UpdateState", [], `(fn UpdateState ()
  ; Stufe 0 normal, 1 kalt, 2 frierend
  (bind level (select (< (Variables|Default|GetBodyTemperature) ${T("FreezingBelow")}) 2
                (select (< (Variables|Default|GetBodyTemperature) ${T("ColdBelow")}) 1 0)))
  (if (!= level (Variables|Default|GetTemperatureLevel))
    (Variables|Default|SetTemperatureLevel level)
    (Variables|Default|SetTemperatureState (Utilities|Array|Get(acopy) ${T("StateTags")} (Variables|Default|GetTemperatureLevel)))
    (Default|CallOnTemperatureStateChanged :State (Variables|Default|GetTemperatureState))))`);

  await writeFn(TEMP, "StepTemperature", [["BaseTemp", "float"], ["WeatherMod", "float"]], `(fn StepTemperature (BaseTemp WeatherMod)
  (bind heat (CallFunction|GetHeatFromSources))
  (bind insulation (CallFunction|GetInsulation))
  (bind sheltered (CallFunction|IsSheltered))
  (bind target (Class|BFLAshTemperature|CalcBodyTemperature :BaseTemp BaseTemp :WeatherMod WeatherMod :HeatFromSources heat :Insulation insulation :bSheltered sheltered))
  (Variables|Default|SetTargetTemperature target)
  (Variables|Default|SetBodyTemperature (Math|Interpolation|FInterptoConstant :Current (Variables|Default|GetBodyTemperature)
    :Target (Variables|Default|GetTargetTemperature) :DeltaTime 1.0 :InterpSpeed ${T("ChangePerSecond")}))
  (CallFunction|UpdateState)
  (CallFunction|ReconcileEffects))`);

  await writeFn(TEMP, "WarnNoManager", [], `(fn WarnNoManager ()
  (if (not (Variables|Default|GetWarnedNoManager))
    (Variables|Default|SetWarnedNoManager true)
    (Development|PrintString :InString "Ash: no weather manager - Temperatur rechnet mit fester Luft-Temperatur und ohne Wetter" :bPrintToScreen false :bPrintToLog true)))`);

  await writeFn(TEMP, "ServerTick", [], `(fn ServerTick ()
  ; einmal je Sekunde auf dem Server (Timer aus BeginPlay). Karte ohne Wettermanager: feste Luft-Temperatur, kein Wetter.
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (Utilities|IsValid manager
    (:"Is Valid"
      (bind base (Class|BPAshWeatherManager|GetBaseTemperature :self manager))
      (bind mod (Class|BPAshWeatherManager|GetTemperatureModifier :self manager))
      (CallFunction|StepTemperature :BaseTemp base :WeatherMod mod))
    (:"Is Not Valid"
      (CallFunction|WarnNoManager)
      (CallFunction|StepTemperature :BaseTemp ${T("NoManagerBaseTemp")} :WeatherMod 0.0))))`);

  await writeFn(TEMP, "ForceBodyTemperature", [["NewValue", "float"]], `(fn ForceBodyTemperature (NewValue)
  ; Server: Wert setzen (Laden, Test, spaeter Traenke)
  (if (Networking|HasAuthority :self ${OWNER})
    (Variables|Default|SetBodyTemperature (Math|Float|Clamp(Float) NewValue 0.0 100.0))
    (else
      (Development|PrintString :InString "Nur im Fenster des Hosts (das Fenster im Editor) - hier aendert der Befehl nichts." :bPrintToScreen true :bPrintToLog true :Duration 6.0))))`);

  {
    const graph = { refPath: `${TEMP}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (if (Networking|HasAuthority :self ${OWNER})
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ServerTick" :Time 1.0 :bLooping true)))` });
  }
  await compile(TEMP);
}

// ---------- 5) Müdigkeit und Schlafen ----------
// AC_AshFatigue (Bauteil „AshFatigue“ an der Spielfigur): Müdigkeit 0–100, +PerHour je wacher Spielstunde; über
// ExhaustedAbove der Effekt Ash_Exhausted. Schlafen: ToggleSleep (vom Bett/der Schlafrolle auf dem Server) legt die Figur
// schlafen (ESRPG FallAsleep: Schlaf-Animation, Kapsel aus; zusätzlich Bewegung aus) und meldet es dem BP_AshGameState.
// Schlafen alle verbundenen Spieler und ist es Abend/Nacht, springt die Uhr auf den Morgen und alle wachen erholt auf
// (Erholung = Stunden × SleepRecoveryPerHour × Güte des Schlafplatzes). Wer allein schläft, erholt sich je Stunde.
// Aufstehen: Bewegen. Der eigene Rechner schickt dafür die ESRPG-Interaktion mit dem Schlafplatz an den Server
// (TryInteract(Server) am BP_InteractionComponent) – eigene Server-Ereignisse lassen sich per MCP nicht anlegen.
const FATIGUE = `${SURVIVAL}/AC_AshFatigue.AC_AshFatigue`;
const FATIGUE_C = `${FATIGUE}_C`;
const BEDROLL = "/Game/Ash/Items/BP_AshBedroll.BP_AshBedroll";
const BED = "/Game/Ash/Items/BP_AshBed.BP_AshBed";
{
  // --- Wettermanager: darf die Nacht übersprungen werden? ---
  await ensureVars(MANAGER, [["SleepFromHour", "float", { category: "Ash|Tuning" }], ["RainState", TAG, { category: "Ash|Tuning" }]]);
  await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: false });
  await writeFn(MANAGER, "CanSleepThroughNight", [["bCan", "bool", "out"]], `(fn CanSleepThroughNight ()
  ; von SleepFromHour (20 Uhr) bis MorningHour (6 Uhr)
  (return (or (>= (Variables|Default|GetTimeOfDay) (Variables|Ash|Tuning|GetSleepFromHour))
              (< (Variables|Default|GetTimeOfDay) (Variables|Ash|Tuning|GetMorningHour)))))`);
  await compile(MANAGER);

  // --- Bauteil ---
  const have = await ensureVars(FATIGUE, [
    ["Fatigue", "float", { rep: "RepNotify" }], ["bSleeping", "bool", { rep: "RepNotify" }],
    ["SleepBed", { class: "/Script/Engine.Actor" }, { rep: "Replicated" }], ["SleepQuality", "float"],
    ["LastHourSeen", "int"], ["bWakeRequested", "bool"],
    ["PerHour", "float", { category: "Ash|Tuning" }], ["SleepRecoveryPerHour", "float", { category: "Ash|Tuning" }],
    ["ExhaustedAbove", "float", { category: "Ash|Tuning" }], ["ExhaustedEffect", HANDLE, { category: "Ash|Tuning" }]]);
  await ensureDispatcher(FATIGUE, have, "OnSleepingChanged", [["bNowSleeping", "bool"]]);
  await call("compile_blueprint", { blueprint: { refPath: FATIGUE }, warnings_as_errors: false });
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const OWNER = "(Components|GetOwner)";

  // Bauteil und GameState rufen sich gegenseitig: die Funktion des GameState zuerst leer anlegen, damit ihr Knoten existiert
  await ensureFn(GAMESTATE, "RegisterSleeping", [["PlayerState", { class: "/Script/Engine.PlayerState" }], ["bNowSleeping", "bool"]]);
  await call("compile_blueprint", { blueprint: { refPath: GAMESTATE }, warnings_as_errors: false });

  await writeFn(FATIGUE, "AddFatigue", [["Delta", "float"]], `(fn AddFatigue (Delta)
  (Variables|Default|SetFatigue (Math|Float|Clamp(Float) (+ (Variables|Default|GetFatigue) Delta) 0.0 100.0)))`);

  await writeFn(FATIGUE, "ForceFatigue", [["NewValue", "float"]], `(fn ForceFatigue (NewValue)
  ; Server: Wert setzen (Laden, Test)
  (if (Networking|HasAuthority :self ${OWNER})
    (Variables|Default|SetFatigue (Math|Float|Clamp(Float) NewValue 0.0 100.0))
    (else
      (Development|PrintString :InString "Nur im Fenster des Hosts (das Fenster im Editor) - hier aendert der Befehl nichts." :bPrintToScreen true :bPrintToLog true :Duration 6.0))))`);

  await writeFn(FATIGUE, "OnSlept", [["Hours", "float"]], `(fn OnSlept (Hours)
  ; Server: so viele Stunden wurden beim gemeinsamen Schlafen uebersprungen. Die naechste volle Stunde zaehlt nicht mit.
  (if (Networking|HasAuthority :self ${OWNER})
    (CallFunction|AddFatigue :Delta (- 0.0 (* Hours (* ${T("SleepRecoveryPerHour")} (Variables|Default|GetSleepQuality)))))
    (Variables|Default|SetLastHourSeen -1)))`);

  await writeFn(FATIGUE, "SetEffect", [["Handle", HANDLE], ["bWanted", "bool"]], SET_EFFECT_FN(OWNER));

  await writeFn(FATIGUE, "HourPassed", [["bCount", "bool"]], `(fn HourPassed (bCount)
  ; eine volle Spielstunde: wach +PerHour, schlafend (ohne Zeitsprung) Erholung nach Guete des Schlafplatzes
  (if bCount
    (CallFunction|AddFatigue :Delta (select (Variables|Default|GetSleeping)
      (- 0.0 (* ${T("SleepRecoveryPerHour")} (Variables|Default|GetSleepQuality)))
      ${T("PerHour")}))))`);

  await writeFn(FATIGUE, "CheckHour", [["Hour", "int"]], `(fn CheckHour (Hour)
  ; LastHourSeen -1 = noch keine Stunde gesehen (Spielstart, nach dem Schlafen): merken, nicht zaehlen
  (if (!= Hour (Variables|Default|GetLastHourSeen))
    (CallFunction|HourPassed :bCount (>= (Variables|Default|GetLastHourSeen) 0))
    (Variables|Default|SetLastHourSeen Hour)))`);

  await writeFn(FATIGUE, "ServerTick", [], `(fn ServerTick ()
  ; einmal je Sekunde auf dem Server: Effekt abgleichen, volle Stunden der Spieluhr zaehlen
  (CallFunction|SetEffect :Handle ${T("ExhaustedEffect")} :bWanted (> (Variables|Default|GetFatigue) ${T("ExhaustedAbove")}))
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (Utilities|IsValid manager
    (:"Is Valid"
      (CallFunction|CheckHour :Hour (Math|Float|Floor (Class|BPAshWeatherManager|GetTimeOfDay :self manager))))
    (:"Is Not Valid")))`);

  await writeFn(FATIGUE, "NotifyGameState", [["bNowSleeping", "bool"]], `(fn NotifyGameState (bNowSleeping)
  (bind gs (Utilities|Casting|CastToBP_AshGameState :Object (Game|GetGameState))
    (:then
      (bind pawn (Utilities|Casting|CastToPawn :Object ${OWNER})
        (:then
          (Class|BPAshGameState|RegisterSleeping :self gs :PlayerState (Class|Pawn|GetPlayerState :self pawn) :bNowSleeping bNowSleeping))
        (:CastFailed)))
    (:CastFailed)))`);

  await writeFn(FATIGUE, "StartSleep", [["Bed", { class: "/Script/Engine.Actor" }], ["Quality", "float"]], `(fn StartSleep (Bed Quality)
  (Variables|Default|SetSleepQuality Quality)
  (Variables|Default|SetSleepBed Bed)
  (Variables|Default|SetSleeping true)
  (Interfaces|BPIPlayerCharacter|Interactions|FallAsleepBPI(Message) :self ${OWNER})
  (CallFunction|NotifyGameState :bNowSleeping true))`);

  await writeFn(FATIGUE, "StopSleep", [], `(fn StopSleep ()
  (if (Variables|Default|GetSleeping)
    (Variables|Default|SetSleeping false)
    (Interfaces|BPIPlayerCharacter|Interactions|WakeUpBPI(Message) :self ${OWNER})
    (CallFunction|NotifyGameState :bNowSleeping false)))`);

  await writeFn(FATIGUE, "ToggleSleep", [["Bed", { class: "/Script/Engine.Actor" }], ["Quality", "float"]], `(fn ToggleSleep (Bed Quality)
  ; Server: hinlegen oder aufstehen (Aufruf vom Bett / von der Schlafrolle)
  (if (Networking|HasAuthority :self ${OWNER})
    (if (Variables|Default|GetSleeping)
      (CallFunction|StopSleep)
      (else
        (CallFunction|StartSleep :Bed Bed :Quality Quality)))))`);

  await writeFn(FATIGUE, "OnRep_bSleeping", [], `(fn OnRep_bSleeping ()
  ; jeder Rechner: Bewegung aus/an (ESRPG sperrt beim Schlafen keine Eingaben), Aufsteh-Wunsch zuruecksetzen
  (Variables|Default|SetWakeRequested false)
  (Default|CallOnSleepingChanged :bNowSleeping (Variables|Default|GetSleeping))
  (bind ch (Utilities|Casting|CastToCharacter :Object ${OWNER})
    (:then
      (if (Variables|Default|GetSleeping)
        (Pawn|Components|CharacterMovement|DisableMovement :self (Class|Character|GetCharacterMovement :self ch))
        (else
          (Pawn|Components|CharacterMovement|SetMovementMode :self (Class|Character|GetCharacterMovement :self ch) :NewMovementMode "MOVE_Walking"))))
    (:CastFailed)))`);

  await writeFn(FATIGUE, "RequestWake", [["Pawn", { class: "/Script/Engine.Pawn" }]], `(fn RequestWake (Pawn)
  ; eigener Rechner: einmal je Schlaf die Interaktion mit dem Schlafplatz an den Server schicken (= aufstehen)
  (Variables|Default|SetWakeRequested true)
  (bind pc (Utilities|Casting|CastToBP_PlayerController :Object (Pawn|GetController :self Pawn))
    (:then
      (Utilities|IsValid (Variables|Default|GetSleepBed)
        (:"Is Valid"
          (Class|BPInteractionComponent|TryInteract(Server) :self (Class|BPPlayerController|GetInteractionComponent :self pc)
            :Release true :TargetActor (Variables|Default|GetSleepBed)))
        (:"Is Not Valid")))
    (:CastFailed)))`);

  await writeFn(FATIGUE, "CheckWakeInput", [], `(fn CheckWakeInput ()
  (bind pawn (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (if (and (Pawn|IsLocallyControlled :self pawn)
               (and (not (Variables|Default|GetWakeRequested))
                    (> (Math|Vector|VectorLength (Pawn|Input|GetLastMovementInputVector :self pawn)) 0.1)))
        (CallFunction|RequestWake :Pawn pawn)))
    (:CastFailed)))`);

  {
    const graph = { refPath: `${FATIGUE}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (if (Networking|HasAuthority :self ${OWNER})
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ServerTick" :Time 1.0 :bLooping true)))

(event EventTick (DeltaSeconds)
  (if (Variables|Default|GetSleeping)
    (CallFunction|CheckWakeInput)))` });
  }
  await compile(FATIGUE);

  // --- GameState: wer schläft, und springt die Nacht? ---
  await ensureVars(GAMESTATE, [["SleepingPlayers", { class: "/Script/Engine.PlayerState" }, { container: "ARRAY" }], ["SleepCount", "int"]]);
  await call("compile_blueprint", { blueprint: { refPath: GAMESTATE }, warnings_as_errors: false });

  await writeFn(GAMESTATE, "WakePlayer", [["PlayerState", { class: "/Script/Engine.PlayerState" }], ["Hours", "float"]], `(fn WakePlayer (PlayerState Hours)
  (bind pawn (PlayerState|GetPawn :self PlayerState))
  (Utilities|IsValid pawn
    (:"Is Valid"
      (bind fatigue (Utilities|Casting|CastToAC_AshFatigue :Object (Actor|GetComponentbyClass :self pawn :ComponentClass "${FATIGUE_C}"))
        (:then
          (Class|ACAshFatigue|OnSlept :self fatigue :Hours Hours)
          (Class|ACAshFatigue|StopSleep :self fatigue))
        (:CastFailed)))
    (:"Is Not Valid")))`);

  // SkipNight wird seit 02.10. von Tools/add_sleep_fade.mjs mit Übergang (Abblende, Text) geschrieben – nach diesem Skript
  // add_sleep_fade.mjs erneut ausführen.
  await writeFn(GAMESTATE, "SkipNight", [], `(fn SkipNight ()
  ; alle schlafen: wenn es Abend/Nacht ist, Uhr auf den Morgen und alle erholt wecken
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (Utilities|IsValid manager
    (:"Is Valid"
      (bind can (Class|BPAshWeatherManager|CanSleepThroughNight :self manager))
      (if can
        (bind hours (Class|BPAshWeatherManager|SkipToMorning :self manager))
        (for ps (Variables|GameState|GetPlayerArray)
          (CallFunction|WakePlayer :PlayerState ps :Hours hours))))
    (:"Is Not Valid")))`);

  await writeFn(GAMESTATE, "CheckAllAsleep", [], `(fn CheckAllAsleep ()
  ; zaehlt nur verbundene Spieler (PlayerArray): wer die Sitzung verlaesst, haelt die anderen nicht wach.
  ; Laeuft auch alle 2 s per Timer.
  (Variables|Default|SetSleepCount 0)
  (for ps (Variables|GameState|GetPlayerArray)
    (Variables|Default|SetSleepCount (+ (Variables|Default|GetSleepCount)
      (select (Utilities|Array|ContainsItem (Variables|Default|GetSleepingPlayers) ps) 1 0))))
  (if (and (> (Variables|Default|GetSleepCount) 0)
           (>= (Variables|Default|GetSleepCount) (Utilities|Array|Length (Variables|GameState|GetPlayerArray))))
    (CallFunction|SkipNight)))`);

  await writeFn(GAMESTATE, "SetSleepingEntry", [["PlayerState", { class: "/Script/Engine.PlayerState" }], ["bNowSleeping", "bool"]], `(fn SetSleepingEntry (PlayerState bNowSleeping)
  (if bNowSleeping
    (Utilities|Array|AddUnique (Variables|Default|GetSleepingPlayers) PlayerState)
    (else
      (Utilities|Array|RemoveItem (Variables|Default|GetSleepingPlayers) PlayerState))))`);

  await writeFn(GAMESTATE, "RegisterSleeping", [["PlayerState", { class: "/Script/Engine.PlayerState" }], ["bNowSleeping", "bool"]], `(fn RegisterSleeping (PlayerState bNowSleeping)
  ; Server: Spieler legt sich hin / steht auf
  (if (Networking|HasAuthority)
    (CallFunction|SetSleepingEntry :PlayerState PlayerState :bNowSleeping bNowSleeping)
    (CallFunction|CheckAllAsleep)))`);

  await writeFn(GAMESTATE, "SpawnWeatherManager", [], `(fn SpawnWeatherManager ()
  ; Server: genau ein Wettermanager je Welt; dazu der Timer, der prueft, ob alle schlafen
  (if (Networking|HasAuthority)
    (Game|SpawnActorfromClass :Class "${MANAGER_C}" :SpawnTransform (Math|Transform|MakeTransform) :CollisionHandlingOverride "AlwaysSpawn")
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "CheckAllAsleep" :Time 2.0 :bLooping true)))`);
  await compile(GAMESTATE);
  await compile(FATIGUE);

  // --- Schlafplätze: E = hinlegen/aufstehen ---
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt`); return i; };
  async function wireInteract(bp, fnName) {
    // Ereignis TryInteract_BPI (läuft auf dem Server) -> Funktion; Ereignis-Graphen nie per DSL neu schreiben
    const graph = { refPath: `${bp}:EventGraph` };
    if ((await call("find_nodes", { graph, title: fnName })).length) return;
    const ev = await call("add_event", { blueprint: { refPath: bp }, event_name: "TryInteract_BPI", position: { x: 0, y: 600 } });
    const fn = await call("create_node", { graph, type_id: `CallFunction|${fnName}`, pos: { x: 450, y: 600 } });
    const ei = await info(ev), fi = await info(fn);
    await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
    await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "PlayerController")), input_pin: pin(fn, "in", idx(fi.input_pins, "PlayerController")) });
    console.log(`ASH-P6 ${short(bp)}: TryInteract_BPI -> ${fnName} verdrahtet`);
  }
  const SLEEP_FN = `(fn AshSleepInteract (PlayerController)
  ; Server: die Figur dieses Spielers hinlegen bzw. aufstehen lassen
  (bind pawn (Pawn|GetControlledPawn :self PlayerController))
  (Utilities|IsValid pawn
    (:"Is Valid"
      (bind fatigue (Utilities|Casting|CastToAC_AshFatigue :Object (Actor|GetComponentbyClass :self pawn :ComponentClass "${FATIGUE_C}"))
        (:then
          (Class|ACAshFatigue|ToggleSleep :self fatigue :Bed self :Quality (Variables|Ash|GetBedQuality)))
        (:CastFailed)))
    (:"Is Not Valid")))`;
  const PC = { class: "/Script/Engine.PlayerController" };

  // Schlafrolle: E = schlafen
  await writeFn(BEDROLL, "AshSleepInteract", [["PlayerController", PC]], SLEEP_FN);
  await writeFn(BEDROLL, "GetInteractionText_BPI", [], `(fn GetInteractionText_BPI (PlayerController)
  (return "NSLOCTEXT(\\"Ash\\", \\"Bed.Sleep\\", \\"Schlafen\\")"))`);
  await wireInteract(BEDROLL, "AshSleepInteract");
  await compile(BEDROLL);

  // Bett: wer es noch nicht besitzt, nimmt es (wie ESRPG); der Besitzer schläft darin. Freigeben nur noch per Abbau.
  await ensureVars(BED, [["BedQuality", "float", { category: "Ash" }]]);
  await call("compile_blueprint", { blueprint: { refPath: BED }, warnings_as_errors: false });
  await writeFn(BED, "AshSleepInteract", [["PlayerController", PC]], SLEEP_FN);
  await writeFn(BED, "AshBedInteract", [["PlayerController", PC]], `(fn AshBedInteract (PlayerController)
  (bind owner (Interfaces|BPIOwnership|CheckPlayerIsOwnerBPI :PlayerController PlayerController))
  (if owner
    (CallFunction|AshSleepInteract :PlayerController PlayerController)
    (else
      (Interfaces|BPIOwnership|AddOwnerBPI :PlayerController PlayerController))))`);
  await writeFn(BED, "GetInteractionText_BPI", [], `(fn GetInteractionText_BPI (PlayerController)
  (bind owner (Interfaces|BPIOwnership|CheckPlayerIsOwnerBPI :PlayerController PlayerController))
  (return (select owner "NSLOCTEXT(\\"Ash\\", \\"Bed.Sleep\\", \\"Schlafen\\")" "NSLOCTEXT(\\"Ash\\", \\"Bed.Take\\", \\"Bett nehmen\\")")))`);
  await wireInteract(BED, "AshBedInteract");
  await compile(BED);
}

// ---------- 6) Regen löscht Lagerfeuer ----------
// ACHTUNG: Tools/add_camp_fire.mjs schreibt ExtinguishFireIfOpen mit Ausnahme für Dauerfeuer (Tag AshDauerfeuer) neu –
// nach einem erneuten Lauf dieses Skripts add_camp_fire.mjs wieder ausführen.
// Server, alle 10 s: bei Regen geht jedes brennende ESRPG-Lagerfeuer ohne Dach aus (TryTurnOff_BPI wie der Aus-Knopf).
// Der Brennstoff des laufenden Durchgangs ist dann verbraucht; zündet man es im Regen neu an, brennt es bis zur
// nächsten Prüfung.
{
  await ensureVars(MANAGER, [["FireShelterHeight", "float", { category: "Ash|Tuning" }]]);
  await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: false });

  // Lagerfeuer, Ofen, Stand- und Wandfackel; brennt es (IsTurnedOn_BPI) und ist kein Dach darüber, geht es aus
  const RAIN_FIRES = [
    "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Campfire.BP_Building_Campfire_C",
    "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Furnace.BP_Building_Furnace_C",
    "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Decorations/Torches/BP_Building_StandingTorch.BP_Building_StandingTorch_C",
    "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Decorations/Torches/BP_Building_WallTorch.BP_Building_WallTorch_C"];
  // (die erste Fassung ExtinguishIfOpen nahm nur Lagerfeuer an; ein vorhandener Eingang ändert seinen Typ nicht -> neue Funktion)
  if ((await graphNames(MANAGER)).includes("ExtinguishIfOpen")) await call("remove_function_graph", { blueprint: { refPath: MANAGER }, graph_name: "ExtinguishIfOpen" });
  await writeFn(MANAGER, "ExtinguishFireIfOpen", [["Fire", { class: "/Script/Engine.Actor" }]], `(fn ExtinguishFireIfOpen (Fire)
  ; Strahl von knapp ueber dem Feuer nach oben; das Feuer selbst zaehlt nicht als Dach
  (bind burning (Interfaces|BPIInteractionObject|IsTurnedonBPI(Message) :self Fire))
  (if burning
    (bind loc (Transformation|GetActorLocation :self Fire))
    (bind (hit blocked) (Collision|LineTraceByChannel
      :Start (+ loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 60.0))
      :End (+ loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (Variables|Ash|Tuning|GetFireShelterHeight)))
      :ActorsToIgnore (Utilities|Array|MakeArray Fire)))
    (if (not blocked)
      (Interfaces|BPIInteractionObject|TryTurnOffBPI(Message) :self Fire))))`);

  await writeFn(MANAGER, "ExtinguishFiresInRain", [], `(fn ExtinguishFiresInRain ()
  (if (GameplayTags|MatchesTag :TagOne (Variables|Default|GetWeatherState) :TagTwo (Variables|Ash|Tuning|GetRainState) :bExactMatch true)
${RAIN_FIRES.map((cls, i) => `    (bind fires${i} (Actor|GetAllActorsOfClass :ActorClass "${cls}"))
    (for fire${i} fires${i}
      (CallFunction|ExtinguishFireIfOpen :Fire fire${i}))`).join("\n")}))`);

  {
    const graph = { refPath: `${MANAGER}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (if (Networking|HasAuthority)
    (Variables|Default|SetLastHour (Math|Float|Floor (Variables|Default|GetTimeOfDay)))
    (CallFunction|RollWeatherDuration)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ExtinguishFiresInRain" :Time 10.0 :bLooping true)))

(event EventTick (DeltaSeconds)
  (if (Networking|HasAuthority)
    (CallFunction|ServerClockStep :DeltaSeconds DeltaSeconds)
    (else
      (CallFunction|ClientClockStep :DeltaSeconds DeltaSeconds))))` });
  }
  await compile(MANAGER);
}

// ---------- 7) Anzeige oben rechts ----------
// WBP_AshSurvivalInfo: drei Zeilen (Tag/Uhrzeit/Wetter, Temperatur, Müdigkeit). Das Temperatur-Bauteil der eigenen Figur
// legt die Anzeige an (erst wenn die Figur lokal gesteuert wird) und füllt sie in jedem Bild; endet die Figur (Tod,
// Abmelden), verschwindet die Anzeige mit ihr. Kein Eingriff in das ESRPG-HUD.
const HUD = "/Game/Ash/UI/WBP_AshSurvivalInfo.WBP_AshSurvivalInfo";
const HUD_C = `${HUD}_C`;
const UMG = "UMGToolSet.UMGToolSet";
const OT = "editor_toolset.toolsets.object.ObjectTools";
{
  // --- Aufbau der Anzeige ---
  const tree = await call("GetWidgets", { widgetBlueprint: { refPath: HUD } }, UMG);
  const names = tree.widgets.map(w => w.widgetName);
  let box = tree.widgets.find(w => w.widgetName === "InfoBox")?.widget;
  if (!box) box = (await call("AddWidget", { widgetBlueprint: { refPath: HUD }, widgetClass: { refPath: "/Script/UMG.VerticalBox" }, widgetDisplayName: "InfoBox", parentWidget: null }, UMG)).widget;
  for (const name of ["ClockText", "TempText", "FatigueText"]) {
    let w = tree.widgets.find(x => x.widgetName === name);
    if (!w) w = await call("AddWidget", { widgetBlueprint: { refPath: HUD }, widgetClass: { refPath: "/Script/UMG.TextBlock" }, widgetDisplayName: name, parentWidget: box }, UMG);
    await call("ToggleWidgetAsVariable", { widgetBlueprint: { refPath: HUD }, widget: w.widget, bIsVariable: true }, UMG);
    // rechtsbündig, mit Schatten (lesbar vor hellem Himmel)
    await call("set_properties", { instance: w.widget, values: JSON.stringify({
      text: "", justification: "Right", shadowOffset: { x: 1.5, y: 1.5 }, shadowColorAndOpacity: { r: 0, g: 0, b: 0, a: 0.85 } }) }, OT);
    await call("set_properties", { instance: w.slot, values: JSON.stringify({ horizontalAlignment: "HAlign_Right",
      padding: { left: 0, top: name === "ClockText" ? 125 : 2, right: 28, bottom: 0 } }) }, OT);
  }
  await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: HUD } }, UMG);

  await writeFn(HUD, "UpdateInfo", [["Clock", "string"], ["Temperature", "string"], ["Fatigue", "string"]], `(fn UpdateInfo (Clock Temperature Fatigue)
  (Widget|SetText(Text) :self (Variables|WBP_AshSurvivalInfo|GetClockText) :InText (Utilities|Text|ToText(String) Clock))
  (Widget|SetText(Text) :self (Variables|WBP_AshSurvivalInfo|GetTempText) :InText (Utilities|Text|ToText(String) Temperature))
  (Widget|SetText(Text) :self (Variables|WBP_AshSurvivalInfo|GetFatigueText) :InText (Utilities|Text|ToText(String) Fatigue)))`);
  await compile(HUD);

  // --- Wettermanager: Uhr-Zeile "Tag 3, 22:05 – Regen" ---
  await ensureVars(MANAGER, [["WeatherNames", "string", { container: "ARRAY", category: "Ash|Tuning" }]]);
  await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: false });
  const S = (a, b) => `(Utilities|String|Append ${a} ${b})`;
  const HOUR = "(Math|Float|Floor (Variables|Default|GetTimeOfDay))";
  const MIN = `(Math|Float|Floor (* (- (Variables|Default|GetTimeOfDay) (Math|Conversions|ToFloat(Integer) ${HOUR})) 60.0))`;
  const WNAME = `(Utilities|Array|Get(acopy) (Variables|Ash|Tuning|GetWeatherNames) (Math|Integer|Max(Integer) (Utilities|Array|FindItem (Variables|Ash|Tuning|GetWeatherStates) (Variables|Default|GetWeatherState)) 0))`;
  await writeFn(MANAGER, "GetClockText", [["ClockText", "string", "out"]], `(fn GetClockText ()
  (return ${S(S(S(S(S(S(S('"Tag "', "(Utilities|String|ToString(Integer) (Variables|Default|GetDayCount))"), '", "'),
    `(Utilities|String|ToString(Integer) ${HOUR})`), `(select (< ${MIN} 10) ":0" ":")`),
    `(Utilities|String|ToString(Integer) ${MIN})`), '" – "'), WNAME)}))`);
  await compile(MANAGER);

  // --- Temperatur-Bauteil: Anzeige anlegen und füllen ---
  await ensureVars(TEMP, [["HudWidget", { class: HUD_C }], ["StateNames", "string", { container: "ARRAY", category: "Ash|Tuning" }]]);
  await call("compile_blueprint", { blueprint: { refPath: TEMP }, warnings_as_errors: false });
  const OWNER = "(Components|GetOwner)";
  const ROUND = x => `(Utilities|String|ToString(Integer) (Math|Float|Round ${x}))`;
  const T = n => `(Variables|Ash|Tuning|Get${n})`;

  await writeFn(TEMP, "CreateHud", [["Pawn", { class: "/Script/Engine.Pawn" }]], `(fn CreateHud (Pawn)
  ; bildschirmfuellend im Hintergrund; die Zeilen stehen rechtsbuendig oben (Abstaende in den Zeilen der Anzeige).
  ; Verankern auf einen Punkt (SetAnchorsInViewport) ging nicht: die Anzeige bekam dann die Groesse 0.
  (bind pc (Utilities|Casting|CastToPlayerController :Object (Pawn|GetController :self Pawn))
    (:then
      ; Reste anderer Figuren dieses Spielers entfernen (je Fenster genau eine Anzeige)
      (bind old (Widget|GetAllWidgetsOfClass :WidgetClass "${HUD_C}" :TopLevelOnly true))
      (for w old
        (Widget|RemovefromParent :self w))
      (bind widget (UserInterface|CreateWidget :Class "${HUD_C}" :OwningPlayer pc))
      (Variables|Default|SetHudWidget widget)
      (UserInterface|Viewport|AddtoViewport :self widget :ZOrder -10))
    (:CastFailed)))`);

  await writeFn(TEMP, "GetFatigueText", [["Text", "string", "out"]], `(fn GetFatigueText ()
  (bind fatigue (Utilities|Casting|CastToAC_AshFatigue :Object (Actor|GetComponentbyClass :self ${OWNER} :ComponentClass "${FATIGUE_C}"))
    (:then
      (return ${S('"Müdigkeit "', ROUND("(Class|ACAshFatigue|GetFatigue :self fatigue)"))}))
    (:CastFailed
      (return ""))))`);

  await writeFn(TEMP, "GetClockText", [["Text", "string", "out"]], `(fn GetClockText ()
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (Utilities|IsValid manager
    (:"Is Valid"
      (bind clock (Class|BPAshWeatherManager|GetClockText :self manager))
      (return clock))
    (:"Is Not Valid"
      (return ""))))`);

  // Temperatur in °C (S7even 30.09.: „was soll 46 bedeuten?“): Luft = Temperatur der Jahreszeit tags/nachts (Herbst
  // 12 / 4 °C); gefühlt = der Körperwert zurückgerechnet (Umkehrung der Formel: 15 + (Wert − 50) / 1,5) – enthält
  // Wetter (Nässe, Nebel), Nachtkälte, Feuer, Kleidung und Dach.
  await writeFn(TEMP, "GetAirTemperature", [["Celsius", "float", "out"]], `(fn GetAirTemperature ()
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (Utilities|IsValid manager
    (:"Is Valid"
      (bind base (Class|BPAshWeatherManager|GetBaseTemperature :self manager))
      (return base))
    (:"Is Not Valid"
      (return ${T("NoManagerBaseTemp")}))))`);

  await writeFn(TEMP, "PushHud", [], `(fn PushHud ()
  ; Stufe aus dem replizierten Zustand (der Mitspieler kennt TemperatureLevel nicht)
  (bind clock (CallFunction|GetClockText))
  (bind tired (CallFunction|GetFatigueText))
  (bind air (CallFunction|GetAirTemperature))
  (Class|WBPAshSurvivalInfo|UpdateInfo :self (Variables|Default|GetHudWidget) :Clock clock
    :Temperature ${S(S(S(S(S('"Luft "', ROUND("air")), '" °C · gefühlt "'),
      ROUND("(+ 15.0 (/ (- (Variables|Default|GetBodyTemperature) 50.0) 1.5))")), '" °C"'),
      `(Utilities|Array|Get(acopy) (Variables|Ash|Tuning|GetStateNames) (Math|Integer|Max(Integer) (Utilities|Array|FindItem (Variables|Ash|Tuning|GetStateTags) (Variables|Default|GetTemperatureState)) 0))`)}
    :Fatigue tired))`);

  await writeFn(TEMP, "EnsureHudShown", [], `(fn EnsureHudShown ()
  ; dieselbe Figur wird wieder gesteuert: Anzeige zurueck auf den Bildschirm
  (if (not (Appearance|IsinViewport :self (Variables|Default|GetHudWidget)))
    (UserInterface|Viewport|AddtoViewport :self (Variables|Default|GetHudWidget) :ZOrder -10)))`);

  await writeFn(TEMP, "UpdateHud", [], `(fn UpdateHud ()
  ; Nur die gesteuerte Figur zeigt ihre Anzeige. Verliert sie die Steuerung (Tod: ESRPG laesst den Koerper liegen,
  ; der Spieler bekommt eine neue Figur), nimmt sie ihre Anzeige vom Bildschirm – sonst lagen zwei uebereinander.
  (bind pawn (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (if (Pawn|IsLocallyControlled :self pawn)
        (Utilities|IsValid (Variables|Default|GetHudWidget)
          (:"Is Valid"
            (CallFunction|EnsureHudShown)
            (CallFunction|PushHud))
          (:"Is Not Valid"
            (CallFunction|CreateHud :Pawn pawn)))
        (else
          (CallFunction|RemoveHud))))
    (:CastFailed)))`);

  await writeFn(TEMP, "RemoveHud", [], `(fn RemoveHud ()
  (Utilities|IsValid (Variables|Default|GetHudWidget)
    (:"Is Valid"
      (if (Appearance|IsinViewport :self (Variables|Default|GetHudWidget))
        (Widget|RemovefromParent :self (Variables|Default|GetHudWidget))))
    (:"Is Not Valid")))`);

  {
    const graph = { refPath: `${TEMP}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (if (Networking|HasAuthority :self ${OWNER})
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ServerTick" :Time 1.0 :bLooping true)))

(event EventTick (DeltaSeconds)
  (CallFunction|UpdateHud))

(event EventEndPlay (EndPlayReason)
  (CallFunction|RemoveHud))` });
  }
  await compile(TEMP);
}

// ---------- 8) Himmels-Treiber fürs Tal (MGE-Tageszeit) ----------
// Kind von BP_AshSkyDriver: die Grundwerte zur Uhrzeit (Sonne, Himmel, Nebel, Wolken) stellt MGE BP_TimeOfDay, das
// dafür angehalten wird ("Frozen") und die Uhrzeit vom Wettermanager bekommt. Wetter (Nebel, Bewölkung) legt die
// Elternklasse danach obendrauf. Nur diese Klasse verweist auf Hersteller-Inhalt; sie steht nur im Tal.
const DRIVER_MGE = "/Game/Ash/Systems/Weather/BP_AshSkyDriver_MGE.BP_AshSkyDriver_MGE";
const TOD_C = "/Game/Vendor/MedievalGameEnvironment/Blueprints/BP_TimeOfDay.BP_TimeOfDay_C";
{
  await ensureVars(DRIVER_MGE, [["TimeOfDayActor", { class: TOD_C }]]);
  await call("compile_blueprint", { blueprint: { refPath: DRIVER_MGE }, warnings_as_errors: false });

  await writeFn(DRIVER_MGE, "FindTimeOfDay", [], `(fn FindTimeOfDay ()
  (bind tod (Actor|GetActorOfClass :ActorClass "${TOD_C}"))
  (Variables|Default|SetTimeOfDayActor tod)
  (Utilities|IsValid tod
    (:"Is Valid"
      (Class|BPTimeOfDay|SetTimeOfDayMode :self tod :Selection "Frozen"))
    (:"Is Not Valid")))`);

  // UpdateBase hat keine Rückgabe -> lässt sich nur als Ereignis überschreiben (wie SetAimingCamera in Paket 3)
  await writeFn(DRIVER_MGE, "UpdateBaseFromMGE", [["TimeOfDay", "float"]], `(fn UpdateBaseFromMGE (TimeOfDay)
  (Utilities|IsValid (Variables|Default|GetTimeOfDayActor)
    (:"Is Valid"
      (Class|BPTimeOfDay|SetTimeOfDayTime :self (Variables|Default|GetTimeOfDayActor) :Time TimeOfDay))
    (:"Is Not Valid"
      (CallFunction|FindTimeOfDay))))`);
  {
    const graph = { refPath: `${DRIVER_MGE}:EventGraph` };
    if (!(await call("find_nodes", { graph, title: "UpdateBaseFromMGE" })).length) {
      const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
      const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
      const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt`); return i; };
      const ev = await call("add_event", { blueprint: { refPath: DRIVER_MGE }, event_name: "UpdateBase", position: { x: 0, y: 600 } });
      const fn = await call("create_node", { graph, type_id: "CallFunction|UpdateBaseFromMGE", pos: { x: 450, y: 600 } });
      const ei = await info(ev), fi = await info(fn);
      await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
      await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "TimeOfDay")), input_pin: pin(fn, "in", idx(fi.input_pins, "TimeOfDay")) });
      console.log("ASH-P6 BP_AshSkyDriver_MGE: Ereignis UpdateBase -> UpdateBaseFromMGE verdrahtet");
    }
  }
  await compile(DRIVER_MGE);
}

console.log("ASH-P6 fertig – jetzt Tools/setup_paket6.py (Standardwerte, Speichern), dann die Prüfungen");
