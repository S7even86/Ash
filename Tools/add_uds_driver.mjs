// Logik von BP_AshSkyDriver_UDS (27.10.2026, Himmel und Wetter aus Ultra Dynamic Sky, Kapitel 12 Aufgabe 1). Blueprint-DSL
// über Epics Unreal MCP. Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_uds_driver.mjs [suchen]
//   "suchen": legt nur Klasse und Variablen an und zeigt die Knoten-Kennungen von UDS/UDW (Variablen mit Leerzeichen).
// Der Wettermanager führt (S7even 27.10.): Er blendet die Werte selbst über und ruft jedes Bild auf jedem Rechner
// ApplySky / ApplyPrecipitation / ApplyGroundFog. Der Treiber schreibt sie als "Manual Override" in UDW und die Uhrzeit in
// UDS – keine Wetter-Vorlagen, kein Zufallswetter und keine Zeit-Animation von UDS (sonst führten zwei Systeme).
// Danach Tools/setup_uds_driver.py (Standardwerte, Speichern, Karte).
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const DIR = "/Game/Ash/Systems/Weather";
const DRV = `${DIR}/BP_AshSkyDriver_UDS.BP_AshSkyDriver_UDS`;
const PARENT_C = `${DIR}/BP_AshSkyDriver.BP_AshSkyDriver_C`;
const UDS_C = "/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky.Ultra_Dynamic_Sky_C";
const UDW_C = "/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather.Ultra_Dynamic_Weather_C";
const MANAGER_C = "/Game/Ash/Systems/Weather/BP_AshWeatherManager.BP_AshWeatherManager_C";
const SEARCH = process.argv[2] === "suchen";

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
  // Rücklesen (Peer-Warnung 26.10.: write_graph_dsl kann still leer bleiben)
  const back = await call("read_graph_dsl", { graph });
  if (!/UltraDynamic|CallFunction|Variables/.test(back)) throw new Error(`${name}: nach dem Schreiben leer`);
  console.log(`ASH-UDSDRV Funktion ${name} geschrieben`);
}
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, opt = {}] of vars) {
    if (have.includes(name)) continue;
    if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type: opt.container ?? null });
    else await call("add_object_variable", { blueprint, name, object_class: { refPath: type.class }, container_type: null });
    if (opt.category) await call("set_variable_category", { blueprint, variable_name: name, category: opt.category });
  }
}

// 1) Klasse anlegen (Kind von BP_AshSkyDriver: dessen Sonne/Nebel/Wolken bleiben ungenutzt, alle drei Aufrufe sind überschrieben)
const assets = await call("list_graphs", { blueprint: { refPath: DRV } }).catch(() => null);
if (!assets) {
  await call("create", { folder_path: DIR, asset_name: "BP_AshSkyDriver_UDS", asset_type: { refPath: PARENT_C } });
  console.log("ASH-UDSDRV angelegt");
}
const parent = await call("get_parent", { blueprint: { refPath: DRV } });
if (!JSON.stringify(parent).includes("BP_AshSkyDriver_C")) await call("set_parent", { blueprint: { refPath: DRV }, parent_class: { refPath: PARENT_C } });

const tune = { category: "Ash|Tuning" };
await ensureVars(DRV, [
  ["UDS", { class: UDS_C }], ["UDW", { class: UDW_C }],
  ["CloudScale", "float", tune], ["FogScale", "float", tune], ["FogBase", "float", tune], ["PrecipScale", "float", tune],
  ["SeasonMonth", "int", { container: "ARRAY", ...tune }], ["SeasonDay", "int", tune], ["LastSeasonIndex", "int"],
  ["Manager", { class: MANAGER_C }], ["AuroraChance", "float", tune], ["AuroraStrength", "float", tune], ["AuroraMaxOvercast", "float", tune],
  ["SkyFog", "float"], ["LastScreenDrops", "int"], ["MorningFogUDS", "float", tune], ["MorningFogRainCut", "float", tune],
  ["EveningFogUDS", "float", tune], ["EveningFogChance", "float", tune], ["EveningFogRise", "float", tune], ["EveningFogEnd", "float", tune],
  ["EveningFogFade", "float", tune]]);
await call("compile_blueprint", { blueprint: { refPath: DRV }, warnings_as_errors: false });

if (SEARCH) {
  if (!(await graphNames(DRV)).includes("AshUdsProbe")) await call("add_function_graph", { blueprint: { refPath: DRV }, graph_name: "AshUdsProbe" });
  const graph = { refPath: `${DRV}:AshUdsProbe` };
  for (const q of ["UltraDynamicWeather|Set", "UltraDynamicSky|SetTime", "UltraDynamicSky|SetAnimate"])
    console.log(q, "=>", JSON.stringify(await call("find_node_types", { graph, type_id_filter: q, context_pins: [] })).slice(0, 3000));
  process.exit(0);
}

// 2) Logik. Werte des Managers: Uhrzeit 0–24 h, Bewölkung/Regen/Schnee 0–1, FogAdd = Nebeldichte obendrauf (klein).
// UDS: Uhrzeit 0–2400, UDW: 0–10. Pin-Namen mit Leerzeichen in Anführungszeichen.
const V = n => `(Variables|Default|Get${n})`;
const T = n => `(Variables|Ash|Tuning|Get${n})`;
const W = (name, value) => `(Class|UltraDynamicWeather|Set${name.replace(/ /g, "")} :self ${V("UDW")} :"${name}" ${value})`;
await writeFn(DRV, "FindUDS", [], `(fn FindUDS ()
  ; Himmel und Wetter der Karte merken; UDW zeigt ab jetzt nur noch unsere Werte (Manual Override), UDS laeuft nicht selbst
  (Variables|Default|SetUDS (Actor|GetActorOfClass :ActorClass "${UDS_C}"))
  (Variables|Default|SetUDW (Actor|GetActorOfClass :ActorClass "${UDW_C}"))
  (Variables|Default|SetManager (Actor|GetActorOfClass :ActorClass "${MANAGER_C}"))
  (Utilities|IsValid ${V("UDW")}
    (:"Is Valid"
      ${W("Cloud Coverage - Manual Override", "true")}
      ${W("Rain - Manual Override", "true")}
      ${W("Snow - Manual Override", "true")}
      ${W("Fog - Manual Override", "true")}
      (Utilities|IsValid ${V("UDS")}
        (:"Is Valid" (Class|UltraDynamicSky|SetAnimateTimeOfDay :self ${V("UDS")} :"Animate Time of Day" false))
        (:"Is Not Valid")))
    (:"Is Not Valid")))`);

// Polarlicht (H8: selten): etwa jede zwoelfte klare Nacht (Wurf = Betrag eines Sinus, Anteil ≈ 2/π·asin(AuroraChance)). Ob eine Nacht eine Polarlicht-Nacht ist, folgt
// aus der Tageszahl des Wettermanagers (Tag, an dem die Nacht beginnt) – gleich auf allen Rechnern ohne Replikation.
// Bei Bewoelkung ueber AuroraMaxOvercast ist es weg; tagsueber blendet UDS es selbst aus.
const NIGHTDAY = `(- (Class|BPAshWeatherManager|GetDayCount :self ${V("Manager")}) (select (< TimeOfDay 12.0) 1 0))`;
const ROLL = `(Math|Float|Absolute(Float) (Math|Trig|Sin(Degrees) (* (Math|Conversions|ToFloat(Integer) ${NIGHTDAY}) 137.508)))`;
await writeFn(DRV, "ApplyAuroraUDS", [["TimeOfDay", "float"], ["Overcast", "float"]], `(fn ApplyAuroraUDS (TimeOfDay Overcast)
  (Utilities|IsValid ${V("Manager")}
    (:"Is Valid"
      (Class|UltraDynamicSky|SetAuroraIntensity :self ${V("UDS")} :"Aurora Intensity"
        (select (and (< ${ROLL} ${T("AuroraChance")}) (< Overcast ${T("AuroraMaxOvercast")})) ${T("AuroraStrength")} 0.0)))
    (:"Is Not Valid")))`);

await writeFn(DRV, "ApplySkyUDS", [["TimeOfDay", "float"], ["FogAdd", "float"], ["Overcast", "float"]], `(fn ApplySkyUDS (TimeOfDay FogAdd Overcast)
  (Utilities|IsValid ${V("UDW")}
    (:"Is Valid"
      (Class|UltraDynamicSky|SetTimeOfDay :self ${V("UDS")} :"Time of Day" (* TimeOfDay 100.0))
      ${W("Cloud Coverage", `(* Overcast ${T("CloudScale")})`)}
      (Variables|Default|SetSkyFog (+ ${T("FogBase")} (* FogAdd ${T("FogScale")})))
      (CallFunction|ApplyAuroraUDS :TimeOfDay TimeOfDay :Overcast Overcast))
    (:"Is Not Valid" (CallFunction|FindUDS))))`);

await writeFn(DRV, "ApplyPrecipitationUDS", [["Rain", "float"], ["Snow", "float"], ["AirTemp", "float"], ["DeltaSeconds", "float"]], `(fn ApplyPrecipitationUDS (Rain Snow AirTemp DeltaSeconds)
  ; Boden-Naesse wie bisher (unsere MPC, Aufgabe 5 baut die Bruecke zu UDW); Teilchen, Spritzer, Ringe und Bildschirmtropfen
  ; kommen von UDW (Teilchen stossen an Daechern an: Particle Collision Mode = Simple Collision)
  (CallFunction|UpdateGround :Rain Rain :Snow Snow :AirTemp AirTemp :DeltaSeconds DeltaSeconds)
  (Utilities|IsValid ${V("UDW")}
    (:"Is Valid"
      ${W("Rain", `(* Rain ${T("PrecipScale")})`)}
      ${W("Snow", `(* Snow ${T("PrecipScale")})`)}
      ; Bildschirmtropfen von UDW nach der Grafik-Einstellung „Bildschirmtropfen“ (D5; GetAshValue will den Zeilen-Schluessel set_drops) –
      ; nur bei Aenderung setzen (der Setzer von UDW meldet die Aenderung und baut die Tropfen neu auf)
      (bind drops (select (> (Class|BFLAshSettings|GetAshValue :Key "set_drops") 0.5) 1 0))
      (if (!= drops ${V("LastScreenDrops")})
        (Variables|Default|SetLastScreenDrops drops)
        ${W("Enable Screen Droplets", "(== drops 1)")}))
    (:"Is Not Valid")))`);

// Jahreszeit -> Datum fuer die echte Sonne und den Mond von UDS (S7even 27.10.: „Echte Sonne nach Datum und Breite“).
// SeasonMonth je Jahreszeit (Fruehling, Sommer, Herbst, Winter), Monatsmitte – passend zu SeasonSunrise/-Sunset im Manager.
await writeFn(DRV, "ApplySeasonUDS", [["SeasonIndex", "int"]], `(fn ApplySeasonUDS (SeasonIndex)
  (Utilities|IsValid ${V("UDS")}
    (:"Is Valid"
      (if (!= SeasonIndex ${V("LastSeasonIndex")})
        (Variables|Default|SetLastSeasonIndex SeasonIndex)
        (Class|UltraDynamicSky|SetMonth :self ${V("UDS")} :Month (Utilities|Array|Get(acopy) ${T("SeasonMonth")} (Math|Integer|Max(Integer) SeasonIndex 0)))
        (Class|UltraDynamicSky|SetDay :self ${V("UDS")} :Day ${T("SeasonDay")})))
    (:"Is Not Valid")))`);

// Abendnebel (Aufgabe 3, B4): steigt ab Sonnenuntergang (Zeit aus dem Wettermanager, SeasonSunset) ueber EveningFogRise
// Stunden an, haelt bis EveningFogEnd Stunden nach Sonnenuntergang und ist EveningFogFade Stunden spaeter weg. Eigener Tageswuerfel
// (anders als beim Morgennebel), Haeufigkeit EveningFogChance x MorningSeason der Jahreszeit (Elternklasse).
const CLAMP01 = x => `(Math|Float|Clamp(Float) ${x} 0.0 1.0)`;
await writeFn(DRV, "EveningFogFactor", [["TimeOfDay", "float"], ["Day", "int"], ["SeasonIndex", "int"], ["Factor", "float", "out"]], `(fn EveningFogFactor (TimeOfDay Day SeasonIndex)
  (Utilities|IsValid ${V("Manager")}
    (:"Is Valid"
      (bind sunset (Utilities|Array|Get(acopy) (Class|BPAshWeatherManager|GetSeasonSunset :self ${V("Manager")}) (Math|Integer|Max(Integer) SeasonIndex 0)))
      (bind up ${CLAMP01(`(/ (- TimeOfDay sunset) (Math|Float|Max(Float) ${T("EveningFogRise")} 0.01))`)})
      (bind down ${CLAMP01(`(/ (- (+ sunset (+ ${T("EveningFogEnd")} ${T("EveningFogFade")})) TimeOfDay) (Math|Float|Max(Float) ${T("EveningFogFade")} 0.01))`)})
      (bind roll (Math|Float|Fraction (* (Math|Trig|Sin(Radians) (+ (* (Math|Conversions|ToFloat(Integer) Day) 7.233) 1.3)) 24634.635)))
      (bind season (Utilities|Array|Get(acopy) ${T("MorningSeason")} (Math|Integer|Clamp(Integer) SeasonIndex 0 (- (Utilities|Array|Length ${T("MorningSeason")}) 1))))
      (return (* (Math|Float|Min(Float) up down) (select (< roll (* ${T("EveningFogChance")} season)) 1.0 0.0))))
    (:"Is Not Valid"
      (return 0.0))))`);

// Morgennebel (Aufgabe 3, B4): MorningFogFactor der Elternklasse (Zeitfenster MorningStart-MorningEnd, Tageswuerfel aus der
// Tageszahl, je Jahreszeit) mal MorningFogUDS kommt auf den Wetter-Nebel aus ApplySkyUDS; Regen nimmt ihn weg. Der Wettermanager
// ruft ApplyGroundFog im selben Bild nach ApplySky, deshalb wird der Nebel erst hier an UDW gegeben.
await writeFn(DRV, "ApplyGroundFogUDS", [["TimeOfDay", "float"], ["WeatherFog", "float"], ["Rain", "float"], ["SeasonIndex", "int"], ["Day", "int"], ["DeltaSeconds", "float"]],
  `(fn ApplyGroundFogUDS (TimeOfDay WeatherFog Rain SeasonIndex Day DeltaSeconds)
  (CallFunction|ApplySeasonUDS :SeasonIndex SeasonIndex)
  (bind morning (CallFunction|MorningFogFactor :TimeOfDay TimeOfDay :Day Day :SeasonIndex SeasonIndex))
  (bind evening (CallFunction|EveningFogFactor :TimeOfDay TimeOfDay :Day Day :SeasonIndex SeasonIndex))
  (bind dry (Math|Float|Clamp(Float) (- 1.0 (* Rain ${T("MorningFogRainCut")})) 0.0 1.0))
  (bind ground (Math|Float|Max(Float) (* morning ${T("MorningFogUDS")}) (* evening ${T("EveningFogUDS")})))
  (Utilities|IsValid ${V("UDW")}
    (:"Is Valid"
      ${W("Fog", `(Math|Float|Clamp(Float) (+ ${V("SkyFog")} (* ground dry)) 0.0 10.0)`)})
    (:"Is Not Valid")))`);

// Ereignisse der Elternklasse -> eigene Funktionen (Muster Tools/add_dvs_driver.mjs). ApplyGroundFog -> Jahreszeit und
// Morgennebel; der Bodennebel des Grund-Treibers (Nebel-Actor, Schwaden) bleibt aus, UDS bringt seinen eigenen Nebel.
async function wireEvent(eventName, fnName, params) {
  const graph = { refPath: `${DRV}:EventGraph` };
  if (fnName && (await call("find_nodes", { graph, title: fnName })).length) return;
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt`); return i; };
  const y = 600 + 300 * (await call("find_nodes", { graph, title: "" })).length;
  const ev = await call("add_event", { blueprint: { refPath: DRV }, event_name: eventName, position: { x: 0, y } });
  if (!fnName) return console.log(`ASH-UDSDRV Ereignis ${eventName} leer`);
  const fn = await call("create_node", { graph, type_id: `CallFunction|${fnName}`, pos: { x: 450, y } });
  const ei = await info(ev), fi = await info(fn);
  await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
  for (const p of params) await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, p)), input_pin: pin(fn, "in", idx(fi.input_pins, p)) });
  console.log(`ASH-UDSDRV Ereignis ${eventName} -> ${fnName} verdrahtet`);
}
await wireEvent("ApplySky", "ApplySkyUDS", ["TimeOfDay", "FogAdd", "Overcast"]);
await wireEvent("ApplyPrecipitation", "ApplyPrecipitationUDS", ["Rain", "Snow", "AirTemp", "DeltaSeconds"]);
{ // ApplyGroundFog hing bis 27.10. direkt an ApplySeasonUDS – den Aufruf im Ereignis-Graph entfernen, dann neu verdrahten
  const graph = { refPath: `${DRV}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "ApplySeasonUDS" })) await call("delete_node", { node: n });
}
await wireEvent("ApplyGroundFog", "ApplyGroundFogUDS", ["TimeOfDay", "WeatherFog", "Rain", "SeasonIndex", "Day", "DeltaSeconds"]);
if ((await graphNames(DRV)).includes("AshUdsProbe")) await call("remove_function_graph", { blueprint: { refPath: DRV }, graph_name: "AshUdsProbe" });
await call("compile_blueprint", { blueprint: { refPath: DRV }, warnings_as_errors: true });
console.log("ASH-UDSDRV kompiliert – jetzt Tools/setup_uds_driver.py (Standardwerte, Speichern)");
