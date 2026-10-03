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

// ---------- Regenstärke (Aufgabe 3) ----------
// Listen-Zugriff wie add_paket6.mjs: Wert zum aktuellen Zustand, fehlt er in der Liste, gilt 0
const LOOK = (states, state, values) =>
  `(* (Utilities|Array|Get(acopy) ${T(values)} (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${T(states)} ${V(state)}) 0))
      (select (>= (Utilities|Array|FindItem ${T(states)} ${V(state)}) 0) 1.0 0.0))`;
const PRECIP = LOOK("WeatherStates", "WeatherState", "WeatherPrecip");

await writeFn(MANAGER, "RollPrecipStrength", [], `(fn RollPrecipStrength ()
  ; Server: Staerke des Niederschlags fuer das neue Wetter (Niesel- bis Starkregen); ohne Niederschlag 1,0
  (bind roll (Math|Random|RandomFloatinRange ${T("RainStrengthMin")} ${T("RainStrengthMax")}))
  (Variables|Default|SetPrecipStrength (select (> ${PRECIP} 0.0) roll 1.0)))`);

await writeFn(MANAGER, "GetPrecipFactor", [["Factor", "float", "out"]], `(fn GetPrecipFactor ()
  ; Niederschlag des Wetters (0/1) mal Staerke - fuer Regen-/Schneedichte
  (return (* ${PRECIP} ${V("PrecipStrength")})))`);

await writeFn(MANAGER, "SetRainStrength", [["Strength", "float"]], `(fn SetRainStrength (Strength)
  ; Konsole (Host): ke * SetRainStrength 0.3
  (if (Networking|HasAuthority)
    (Variables|Default|SetPrecipStrength (Math|Float|Clamp(Float) Strength 0.0 1.0))
    (else
      (Development|PrintString :InString "Nur im Fenster des Hosts (das Fenster im Editor) - hier aendert der Befehl nichts." :bPrintToScreen true :bPrintToLog true :Duration 6.0))))`);

await writePick("(CallFunction|RollPrecipStrength)\n  (CallFunction|RollWeatherDuration)");

await writeFn(MANAGER, "SetWeather", [["NewState", TAG]], `(fn SetWeather (NewState)
  ; Server: Wetter festlegen (Laden, Test, Konsole) - volle Staerke, damit Handtests sichtbaren Regen zeigen
  (if (Networking|HasAuthority)
    (Variables|Default|SetWeatherState NewState)
    (Variables|Default|SetPrecipStrength 1.0)
    (CallFunction|RollWeatherDuration)
    (else
      (Development|PrintString :InString "Nur im Fenster des Hosts (das Fenster im Editor) - hier aendert der Befehl nichts." :bPrintToScreen true :bPrintToLog true :Duration 6.0))))`);

await writeFn(MANAGER, "GetTemperatureModifier", [["Modifier", "float", "out"]], `(fn GetTemperatureModifier ()
  ; Wetter (Niederschlag nach Staerke: halb bis voll) plus Nacht; AC_AshTemperature zaehlt das zur Basis-Temperatur
  (bind night (CallFunction|IsNight))
  (bind scale (select (> ${PRECIP} 0.0) (+ 0.5 (* 0.5 ${V("PrecipStrength")})) 1.0))
  (return (+ (* ${LOOK("WeatherStates", "WeatherState", "WeatherTempMods")} scale)
             (select night ${T("NightTempMod")} 0.0))))`);

// UpdateVisuals wie Tools/add_fog.mjs, Regen-/Schnee-Ziel = GetPrecipFactor (Wetter × Stärke)
await writeFn(MANAGER, "UpdateVisuals", [["DeltaSeconds", "float"]], `(fn UpdateVisuals (DeltaSeconds)
  ; Jeder Rechner, jedes Bild: Nebel, Bodennebel, Bewoelkung, Regen und Schnee weich zum Wert des aktuellen Wetters
  ; ueberblenden und dem Himmels-Treiber der Karte geben. Ohne Treiber in der Karte passiert nichts (naechstes Bild erneut).
  (bind air (CallFunction|GetBaseTemperature))
  (bind snowing (CallFunction|IsSnowing))
  (bind precip (CallFunction|GetPrecipFactor))
  (Variables|Default|SetFogBlend (Math|Interpolation|FInterpTo :Current (Variables|Default|GetFogBlend)
    :Target ${LOOK("WeatherStates", "WeatherState", "WeatherFogAdd")} :DeltaTime DeltaSeconds :InterpSpeed ${T("VisualBlendSpeed")}))
  (Variables|Default|SetGroundFogBlend (Math|Interpolation|FInterpTo :Current ${V("GroundFogBlend")}
    :Target ${LOOK("WeatherStates", "WeatherState", "WeatherGroundFog")} :DeltaTime DeltaSeconds :InterpSpeed ${T("VisualBlendSpeed")}))
  (Variables|Default|SetOvercastBlend (Math|Interpolation|FInterpTo :Current (Variables|Default|GetOvercastBlend)
    :Target ${LOOK("WeatherStates", "WeatherState", "WeatherOvercast")} :DeltaTime DeltaSeconds :InterpSpeed ${T("VisualBlendSpeed")}))
  (Variables|Default|SetRainBlend (Math|Interpolation|FInterpTo :Current ${V("RainBlend")}
    :Target (select snowing 0.0 precip) :DeltaTime DeltaSeconds :InterpSpeed ${T("VisualBlendSpeed")}))
  (Variables|Default|SetSnowBlend (Math|Interpolation|FInterpTo :Current ${V("SnowBlend")}
    :Target (select snowing precip 0.0) :DeltaTime DeltaSeconds :InterpSpeed ${T("VisualBlendSpeed")}))
  (bind seasonIndex (Utilities|Array|FindItem ${T("SeasonStates")} ${V("Season")}))
  (Utilities|IsValid (Variables|Default|GetSkyDriver)
    (:"Is Valid"
      (Class|BPAshSkyDriver|ApplySky :self (Variables|Default|GetSkyDriver) :TimeOfDay (Variables|Default|GetTimeOfDay)
        :FogAdd (Variables|Default|GetFogBlend) :Overcast (Variables|Default|GetOvercastBlend))
      (Class|BPAshSkyDriver|ApplyPrecipitation :self (Variables|Default|GetSkyDriver) :Rain ${V("RainBlend")} :Snow ${V("SnowBlend")}
        :AirTemp air :DeltaSeconds DeltaSeconds)
      (Class|BPAshSkyDriver|ApplyGroundFog :self (Variables|Default|GetSkyDriver) :TimeOfDay (Variables|Default|GetTimeOfDay)
        :WeatherFog ${V("GroundFogBlend")} :Rain (+ ${V("RainBlend")} ${V("SnowBlend")}) :SeasonIndex seasonIndex
        :Day ${V("DayCount")} :DeltaSeconds DeltaSeconds))
    (:"Is Not Valid"
      (CallFunction|FindSkyDriver))))`);

// Uhr-Zeile wie Tools/add_weather_fx.mjs; Regen je nach Stärke "Nieselregen" / "Regen" / "Starkregen"
const S = (a, b) => `(Utilities|String|Append ${a} ${b})`;
const HOUR = "(Math|Float|Floor (Variables|Default|GetTimeOfDay))";
const MIN = `(Math|Float|Floor (* (- (Variables|Default|GetTimeOfDay) (Math|Conversions|ToFloat(Integer) ${HOUR})) 60.0))`;
const BASENAME = `(Utilities|Array|Get(acopy) (Variables|Ash|Tuning|GetWeatherNames) (Math|Integer|Max(Integer) (Utilities|Array|FindItem (Variables|Ash|Tuning|GetWeatherStates) (Variables|Default|GetWeatherState)) 0))`;
const RAINNAME = `(select (< ${V("PrecipStrength")} ${T("DrizzleBelow")}) ${T("DrizzleName")}
  (select (> ${V("PrecipStrength")} ${T("HeavyAbove")}) ${T("HeavyName")} ${BASENAME}))`;
const WNAME = `(select snowing ${T("SnowName")} (select (> ${PRECIP} 0.0) ${RAINNAME} ${BASENAME}))`;
await writeFn(MANAGER, "GetClockText", [["ClockText", "string", "out"]], `(fn GetClockText ()
  (bind snowing (CallFunction|IsSnowing))
  (return ${S(S(S(S(S(S(S('"Tag "', "(Utilities|String|ToString(Integer) (Variables|Default|GetDayCount))"), '", "'),
    `(Utilities|String|ToString(Integer) ${HOUR})`), `(select (< ${MIN} 10) ":0" ":")`),
    `(Utilities|String|ToString(Integer) ${MIN})`), '" – "'), WNAME)}))`);

// Speichern/Laden wie Tools/add_paket6.mjs, dazu die Regenstärke (alter Spielstand ohne Eintrag: 1,0)
await writeFn(MANAGER, "GetFormattedVariables_BPI", [], `(fn GetFormattedVariables_BPI ()
  (Utilities|Array|Clear (Variables|Default|GetSaveVars))
  (Utilities|Array|Add (Variables|Default|GetSaveVars) (SaveLibrary|Conversions|Float|FormatFloatVariabletoString "TimeOfDay" (Variables|Default|GetTimeOfDay)))
  (Utilities|Array|Add (Variables|Default|GetSaveVars) (SaveLibrary|Conversions|Integer|FormatIntegerVariabletoString "DayCount" (Variables|Default|GetDayCount)))
  (Utilities|Array|Add (Variables|Default|GetSaveVars) (SaveLibrary|Conversions|Integer|FormatIntegerVariabletoString "WeatherIndex"
    (Utilities|Array|FindItem (Variables|Ash|Tuning|GetWeatherStates) (Variables|Default|GetWeatherState))))
  (Utilities|Array|Add (Variables|Default|GetSaveVars) (SaveLibrary|Conversions|Float|FormatFloatVariabletoString "WeatherSecondsLeft" (Variables|Default|GetWeatherSecondsLeft)))
  (Utilities|Array|Add (Variables|Default|GetSaveVars) (SaveLibrary|Conversions|Float|FormatFloatVariabletoString "PrecipStrength" ${V("PrecipStrength")}))
  (return (Variables|Default|GetSaveVars)))`);

await writeFn(MANAGER, "LoadData_BPI", [], `(fn LoadData_BPI (SaveData)
  ; Fehlt der Eintrag (alter Spielstand, neues Spiel), bleibt alles wie es ist; Regenstaerke dann 1,0. Immer "true":
  ; ein "false" meldet ESRPG als Fehler in roter Schrift.
  (bind (found data) (Interfaces|BPIGameSave|Load|GetActorSaveDataBPI(Message) SaveData (Variables|SaveSystem|GetSaveID)))
  (if found
    (bind (cls transform vars) (Utilities|Struct|BreakSTRSaveDataActor data))
    (bind (okTime time) (SaveLibrary|Conversions|Float|GetFormattedVariableFloatValue vars "TimeOfDay"))
    (bind (okDay day) (SaveLibrary|Conversions|Integer|GetFormattedVariableIntegerValue vars "DayCount"))
    (bind (okWeather weather) (SaveLibrary|Conversions|Integer|GetFormattedVariableIntegerValue vars "WeatherIndex"))
    (bind (okLeft left) (SaveLibrary|Conversions|Float|GetFormattedVariableFloatValue vars "WeatherSecondsLeft"))
    (bind (okStrength strength) (SaveLibrary|Conversions|Float|GetFormattedVariableFloatValue vars "PrecipStrength"))
    (Variables|Default|SetTimeOfDay (select okTime time (Variables|Default|GetTimeOfDay)))
    (Variables|Default|SetLastHour (Math|Float|Floor (Variables|Default|GetTimeOfDay)))
    (Variables|Default|SetDayCount (select okDay day (Variables|Default|GetDayCount)))
    (Variables|Default|SetWeatherState
      (select (and okWeather (and (>= weather 0) (< weather (Utilities|Array|Length (Variables|Ash|Tuning|GetWeatherStates)))))
        (Utilities|Array|Get(acopy) (Variables|Ash|Tuning|GetWeatherStates) (Math|Integer|Max(Integer) weather 0))
        (Variables|Default|GetWeatherState)))
    (Variables|Default|SetWeatherSecondsLeft (select okLeft left (Variables|Default|GetWeatherSecondsLeft)))
    (Variables|Default|SetPrecipStrength (select okStrength strength 1.0))
    (return true)
    (else
      (return true))))`);
await compile(MANAGER);
console.log("ASH-WCTRL Abfolgen und Regenstaerke geschrieben");

// ---------- Neues Wetter nach dem Durchschlafen (Aufgabe 4) ----------
// ACHTUNG: überschreibt FinishSkipNight aus Tools/add_sleep_fade.mjs (gleicher Ablauf, dazu der Wetter-Wurf).
await writeFn(GAMESTATE, "FinishSkipNight", [], `(fn FinishSkipNight ()
  ; alle schlafen: Uhr auf den Morgen, alle wecken, Wetter fuer den Morgen neu bestimmen (Fragerunde Wetter E3)
  (Variables|Default|SetSkipPending false)
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (Utilities|IsValid manager
    (:"Is Valid"
      (bind hours (Class|BPAshWeatherManager|SkipToMorning :self manager))
      (for ps (Variables|GameState|GetPlayerArray)
        (CallFunction|WakePlayer :PlayerState ps :Hours hours))
      (Class|BPAshWeatherManager|PickNextWeather :self manager))
    (:"Is Not Valid")))`);
await compile(GAMESTATE);
console.log("ASH-WCTRL Neuwurf nach dem Schlafen geschrieben");
