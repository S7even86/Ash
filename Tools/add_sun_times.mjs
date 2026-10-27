// Tag und Nacht nach echter Sonne (27.10.2026, Kapitel 12 Aufgabe 2, S7even: „Echte Sonne nach Datum und Breite“).
// Blueprint-DSL über Epics Unreal MCP. Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_sun_times.mjs, danach
// Tools/setup_sun_times.py (Werte, Speichern).
// Der Wettermanager kennt je Jahreszeit Sonnenaufgang und -untergang (SeasonSunrise/SeasonSunset, berechnet für 51° N,
// 10° O, Mitteleuropäische Zeit mit Sommerzeit, je Monatsmitte – dieselbe Rechnung wie UDS mit „Simulate Real Sun“).
// Daraus folgen Nacht (Temperatur), Tagesabschnitte (Wetterwechsel), das Schlaf-Fenster und die Aufwachzeit.
// ACHTUNG: Tools/add_paket6.mjs und Tools/add_weather_control.mjs schreiben IsNight, TimeBucket, CanSleepThroughNight und
// SkipToMorning mit festen Uhrzeiten – nach einem erneuten Lauf dieser Skripte dieses Skript wieder ausführen.
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager.BP_AshWeatherManager";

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
  const back = await call("read_graph_dsl", { graph });  // Rücklesen: write_graph_dsl kann still leer bleiben
  if (!/Variables|CallFunction/.test(back)) throw new Error(`${name}: nach dem Schreiben leer`);
  console.log(`ASH-SUN Funktion ${name} geschrieben`);
}
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, opt = {}] of vars) {
    if (have.includes(name)) continue;
    await call("add_variable", { blueprint, name, type_name: type, container_type: opt.container ?? null });
    await call("set_variable_category", { blueprint, variable_name: name, category: "Ash|Tuning" });
  }
}
const T = n => `(Variables|Ash|Tuning|Get${n})`;
const V = n => `(Variables|Default|Get${n})`;
// Wert zur aktuellen Jahreszeit (Muster lookup in Tools/add_paket6.mjs; fehlt die Jahreszeit, gilt Index 0)
const SEASON = values => `(Utilities|Array|Get(acopy) ${T(values)} (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${T("SeasonStates")} ${V("Season")}) 0))`;

// erst die vier Funktionen leeren (sie riefen in einer ersten Fassung die Get-Funktionen auf), dann die Get-Funktionen weg
for (const fn of ["IsNight", "TimeBucket", "CanSleepThroughNight", "SkipToMorning"])
  for (const n of await call("find_nodes", { graph: { refPath: `${MANAGER}:${fn}` }, title: "" }))
    if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
await ensureVars(MANAGER, [
  ["SeasonSunrise", "float", { container: "ARRAY" }], ["SeasonSunset", "float", { container: "ARRAY" }],
  ["NightAfterSunset", "float"], ["NightBeforeSunrise", "float"], ["MorningLength", "float"], ["EveningLead", "float"],
  ["SleepAfterSunset", "float"]]);
await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: false });

// Sonnenzeit direkt nachschlagen (eigene Get-Funktionen wären nicht rein und würden ohne Ausführungs-Pin verworfen)
for (const fn of ["GetSunriseHour", "GetSunsetHour"])
  if ((await graphNames(MANAGER)).includes(fn)) await call("remove_function_graph", { blueprint: { refPath: MANAGER }, graph_name: fn });
const RISE = SEASON("SeasonSunrise"), SET = SEASON("SeasonSunset");

await writeFn(MANAGER, "IsNight", [["bNight", "bool", "out"]], `(fn IsNight ()
  ; Nacht = dunkel: ab Sonnenuntergang + NightAfterSunset bis Sonnenaufgang - NightBeforeSunrise (Herbst etwa 19-7 Uhr)
  (return (or (>= ${V("TimeOfDay")} (+ ${SET} ${T("NightAfterSunset")}))
              (< ${V("TimeOfDay")} (- ${RISE} ${T("NightBeforeSunrise")})))))`);

await writeFn(MANAGER, "TimeBucket", [["Bucket", "int", "out"]], `(fn TimeBucket ()
  ; Abschnitt des Tages fuer die Tageszeit-Faktoren: 0 Nacht, 1 Morgen, 2 Tag, 3 Abend - nach der Sonne der Jahreszeit
  (bind t ${V("TimeOfDay")})
  (bind rise ${RISE})
  (bind sunset ${SET})
  (bind dawn (- rise ${T("NightBeforeSunrise")}))
  (bind dusk (+ sunset ${T("NightAfterSunset")}))
  (return (select (and (>= t dawn) (< t (+ rise ${T("MorningLength")}))) 1
            (select (and (>= t (+ rise ${T("MorningLength")})) (< t (- sunset ${T("EveningLead")}))) 2
              (select (and (>= t (- sunset ${T("EveningLead")})) (< t dusk)) 3 0)))))`);

await writeFn(MANAGER, "CanSleepThroughNight", [["bCan", "bool", "out"]], `(fn CanSleepThroughNight ()
  ; von Sonnenuntergang + SleepAfterSunset bis Sonnenaufgang
  (return (or (>= ${V("TimeOfDay")} (+ ${SET} ${T("SleepAfterSunset")}))
              (< ${V("TimeOfDay")} ${RISE}))))`);

await writeFn(MANAGER, "SkipToMorning", [["Hours", "float", "out"]], `(fn SkipToMorning ()
  ; Server: Zeit bis Sonnenaufgang der Jahreszeit ueberspringen, liefert die uebersprungenen Stunden. Der Tag zaehlt
  ; weiter, wenn dabei Mitternacht ueberschritten wird. Das laufende Wetter altert um die uebersprungene Zeit.
  (bind wake ${RISE})
  (if (Networking|HasAuthority)
    (Variables|Default|SetSkipHours (Math|Float|%(Float) (+ (- wake ${V("TimeOfDay")}) 24.0) 24.0))
    (Variables|Default|SetDayCount (+ ${V("DayCount")} (select (> ${V("TimeOfDay")} wake) 1 0)))
    (Variables|Default|SetTimeOfDay wake)
    (Variables|Default|SetLastHour (Math|Float|Floor ${V("TimeOfDay")}))
    (Variables|Default|SetWeatherSecondsLeft
      (- ${V("WeatherSecondsLeft")} (* ${V("SkipHours")} (* ${T("DayLengthMinutes")} 2.5))))
    (return ${V("SkipHours")})
    (else
      (return 0.0))))`);

await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: true });
console.log("ASH-SUN kompiliert – jetzt Tools/setup_sun_times.py");

// ---------- Lange Dämmerung (H5: Morgen- und Abenddämmerung zusammen etwa 6–8 echte Minuten) ----------
// In der Dämmerung (Sonnenaufgang - NightBeforeSunrise bis + TwilightSunSide, Sonnenuntergang - TwilightSunSide bis
// + NightAfterSunset) läuft die Uhr um TwilightSlowdown langsamer. Server und Mitspieler rechnen gleich.
// ACHTUNG: schreibt ServerClockStep und ClientClockStep aus Tools/add_paket6.mjs neu (nur der Zeitschritt ist anders).
await ensureVars(MANAGER, [["TwilightSunSide", "float"], ["TwilightSlowdown", "float"]]);
await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: false });
const TOD = V("TimeOfDay");
const TWILIGHT = `(or (and (>= ${TOD} (- ${RISE} ${T("NightBeforeSunrise")})) (< ${TOD} (+ ${RISE} ${T("TwilightSunSide")})))
                    (and (>= ${TOD} (- ${SET} ${T("TwilightSunSide")})) (< ${TOD} (+ ${SET} ${T("NightAfterSunset")}))))`;
const STEP = `(/ (* DeltaSeconds (/ 24.0 (* (Math|Float|Max(Float) ${T("DayLengthMinutes")} 0.1) 60.0)))
               (select ${TWILIGHT} (Math|Float|Max(Float) ${T("TwilightSlowdown")} 0.1) 1.0))`;
await writeFn(MANAGER, "ServerClockStep", [["DeltaSeconds", "float"]], `(fn ServerClockStep (DeltaSeconds)
  ; 24 Stunden in DayLengthMinutes Minuten Echtzeit, in der Daemmerung langsamer. Erst den Tag zaehlen, dann die Uhr
  ; stellen (beides rechnet mit der alten Uhrzeit), dann Stunde und Wetter pruefen.
  (bind newTime (+ ${TOD} ${STEP}))
  (Variables|Default|SetDayCount (+ ${V("DayCount")} (select (>= newTime 24.0) 1 0)))
  (Variables|Default|SetTimeOfDay (Math|Float|%(Float) newTime 24.0))
  (Variables|Default|SetWeatherSecondsLeft (- ${V("WeatherSecondsLeft")} DeltaSeconds))
  (CallFunction|CheckHour)
  (CallFunction|CheckWeather)
  (CallFunction|UpdateVisuals :DeltaSeconds DeltaSeconds))`);
await writeFn(MANAGER, "ClientClockStep", [["DeltaSeconds", "float"]], `(fn ClientClockStep (DeltaSeconds)
  ; Mitspieler: Uhr zwischen zwei Server-Meldungen weiterlaufen lassen (die Meldung ueberschreibt den Wert)
  (Variables|Default|SetTimeOfDay (Math|Float|%(Float) (+ ${TOD} ${STEP}) 24.0))
  (CallFunction|UpdateVisuals :DeltaSeconds DeltaSeconds))`);
await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: true });
console.log("ASH-SUN Daemmerung kompiliert");
