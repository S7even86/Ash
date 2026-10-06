// Wetter sichtbar machen (01.10.2026, Nacharbeit Paket 6): Niederschlag, Nässe und Schnee am Boden, Bildschirmtropfen,
// dichtere Wolken bei Regen, Schnee statt Regen bei Kälte. Blueprint-Logik über Epics Unreal MCP (Blueprint-DSL).
// Editor offen, kein Play. Aufruf (Git Bash): MSYS_NO_PATHCONV=1 node Tools/add_weather_fx.mjs
// Reihenfolge: Tools/setup_weather_fx.py (Effekt-Assets) -> dieses Skript -> Tools/add_fog.mjs -> Tools/setup_weather_fx.py erneut
//   (Standardwerte, Bildschirm-Tropfen-Bauteil, Speichern) -> Prüfung Tools/check_weather_fx.py.
// Mehrfach ausführbar: Funktionen werden jedes Mal neu geschrieben.
// Aufbau:
//   BP_AshWeatherManager (jeder Rechner, jedes Bild): Regen- und Schnee-Stärke 0–1 weich überblenden; Schnee statt Regen,
//     wenn die Luft der Jahreszeit höchstens SnowBelowCelsius hat; beides an den Himmels-Treiber geben.
//   BP_AshSkyDriver (Karte): Regen/Schnee-Partikel (NS_AshRain/NS_AshSnow) an der Kamera des eigenen Spielers, aus, wenn
//     ein Dach darüber ist; Nässe baut sich auf und trocknet, Schnee bleibt liegen und schmilzt über der Schmelz-
//     Temperatur (DVS MPC_SnowandRain → Boden-Materialien, siehe Tools/setup_weather_ground.py); Bildschirmtropfen
//     (Bauteil ScreenRain, DVS MI_RainEffect) nur bei Regen ohne Dach; bei Bewölkung Wolken-Parameter der Karte und
//     grauer, dunstiger Himmel (Atmosphäre: weniger Rayleigh, mehr Mie).
// DSL-Regeln wie in Tools/add_paket6.mjs (Verzweigung immer zuletzt, eigene Funktionen mit Rückgabe erst binden).
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager.BP_AshWeatherManager";
const DRIVER = "/Game/Ash/Systems/Weather/BP_AshSkyDriver.BP_AshSkyDriver";
const DRIVER_C = `${DRIVER}_C`;
const FX = "/Game/Ash/Systems/Weather/FX";
const MPC_GROUND = "/Game/Vendor/DynamicVolumetricSky/Materials/MaterialFunctions/MPC_SnowandRain.MPC_SnowandRain";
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
// --only Name1,Name2: nur diese Funktionen neu schreiben (andere Skripte überschreiben später Funktionen dieses Skripts,
// z. B. add_weather_control.mjs GetClockText – ein voller Lauf würde deren Stand zurücksetzen)
const ONLY = process.argv.includes("--only") ? process.argv[process.argv.indexOf("--only") + 1].split(",") : null;
async function writeFn(bp, name, params, code) {
  if (ONLY && !ONLY.includes(name)) return;
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else await ensureFn(bp, name, params);
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-WFX Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-WFX ${short(bp)} kompiliert`); };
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
const T = n => `(Variables|Ash|Tuning|Get${n})`;
const V = n => `(Variables|Default|Get${n})`;
const VEC = (x, y, z) => `(Math|Vector|MakeVector :X ${x} :Y ${y} :Z ${z})`;

// ---------- 1) Himmels-Treiber ----------
{
  const tune = { category: "Ash|Tuning" };
  await ensureVars(DRIVER, [
    ["RainSpawnMax", "float", tune], ["SnowSpawnMax", "float", tune], ["RainFallSpeed", "float", tune],
    ["WetUpSeconds", "float", tune], ["DrySeconds", "float", tune], ["SnowUpSeconds", "float", tune],
    ["SnowMeltSeconds", "float", tune], ["MeltAboveCelsius", "float", tune], ["RoofTraceHeight", "float", tune],
    ["ScreenRainWeight", "float", tune], ["ScreenDrizzleBelow", "float", tune], ["ScreenHeavyAbove", "float", tune],
    ["CloudMPC", { class: "/Script/Engine.MaterialParameterCollection" }, tune], ["CloudParam", "name", tune],
    ["CloudClearValue", "float", tune], ["CloudOvercastValue", "float", tune],
    ["RainFX", { class: "/Script/Niagara.NiagaraComponent" }], ["SnowFX", { class: "/Script/Niagara.NiagaraComponent" }],
    ["Wetness", "float"], ["SnowCover", "float"], ["Covered", "bool"],
    ["RainRate", "float"], ["SnowRate", "float"], ["ScreenWeight", "float"],
    ["OvercastRayleighLoss", "float", tune], ["OvercastMieGain", "float", tune],
    ["SkyAtmo", { class: "/Script/Engine.SkyAtmosphere" }],
    ["BaseRayleigh", "float"], ["LastRayleigh", "float"], ["BaseMie", "float"], ["LastMie", "float"]]);
  await call("compile_blueprint", { blueprint: { refPath: DRIVER }, warnings_as_errors: false });

  await writeFn(DRIVER, "EnsureFX", [], `(fn EnsureFX ()
  ; Regen- und Schnee-Partikel einmal je Rechner anlegen (Spawnrate 0 = nichts zu sehen, bis Wetter kommt)
  (Utilities|IsValid (Variables|Default|GetRainFX)
    (:"Is Valid")
    (:"Is Not Valid"
      (bind rain (Niagara|SpawnSystematLocation :SystemTemplate "${FX}/NS_AshRain.NS_AshRain" :Location ${VEC("0.0", "0.0", "0.0")} :bAutoDestroy false :bAutoActivate true))
      (Variables|Default|SetRainFX rain)
      (bind snow (Niagara|SpawnSystematLocation :SystemTemplate "${FX}/NS_AshSnow.NS_AshSnow" :Location ${VEC("0.0", "0.0", "0.0")} :bAutoDestroy false :bAutoActivate true))
      (Variables|Default|SetSnowFX snow))))`);

  await writeFn(DRIVER, "UpdateGround", [["Rain", "float"], ["Snow", "float"], ["AirTemp", "float"], ["DeltaSeconds", "float"]], `(fn UpdateGround (Rain Snow AirTemp DeltaSeconds)
  ; Naesse: steigt bei Regen in WetUpSeconds auf 1 und trocknet danach in DrySeconds. Schnee: legt sich bei Schneefall in
  ; SnowUpSeconds, bleibt liegen und schmilzt erst, wenn die Luft waermer als MeltAboveCelsius ist (in SnowMeltSeconds).
  ; Die Boden-Materialien lesen RainAmount (nass, nicht unter Schnee) und SnowAmount aus MPC_SnowandRain.
  (bind wetTarget (select (> Rain 0.05) 1.0 0.0))
  (Variables|Default|SetWetness (Math|Interpolation|FInterptoConstant :Current ${V("Wetness")} :Target wetTarget :DeltaTime DeltaSeconds
    :InterpSpeed (/ 1.0 (Math|Float|Max(Float) (select (> wetTarget ${V("Wetness")}) ${T("WetUpSeconds")} ${T("DrySeconds")}) 1.0))))
  (bind snowTarget (select (> Snow 0.05) 1.0 (select (> AirTemp ${T("MeltAboveCelsius")}) 0.0 ${V("SnowCover")})))
  (Variables|Default|SetSnowCover (Math|Interpolation|FInterptoConstant :Current ${V("SnowCover")} :Target snowTarget :DeltaTime DeltaSeconds
    :InterpSpeed (/ 1.0 (Math|Float|Max(Float) (select (> snowTarget ${V("SnowCover")}) ${T("SnowUpSeconds")} ${T("SnowMeltSeconds")}) 1.0))))
  (Rendering|Material|SetScalarParameterValue "${MPC_GROUND}" "RainAmount" (* ${V("Wetness")} (- 1.0 ${V("SnowCover")})))
  (Rendering|Material|SetScalarParameterValue "${MPC_GROUND}" "SnowAmount" ${V("SnowCover")}))`);

  await writeFn(DRIVER, "ApplyPrecipitation", [["Rain", "float"], ["Snow", "float"], ["AirTemp", "float"], ["DeltaSeconds", "float"]], `(fn ApplyPrecipitation (Rain Snow AirTemp DeltaSeconds)
  ; Jeder Rechner, jedes Bild (vom Wettermanager): Rain/Snow = Staerke 0-1, AirTemp = Luft der Jahreszeit in Grad.
  ; Partikel an der Kamera des eigenen Spielers; ein Dach ueber der Kamera (Strahl nach oben, eigene Figur zaehlt nicht)
  ; schaltet Partikel und Bildschirmtropfen ab. Ohne eigenen Spieler (Server ohne Fenster) nur der Boden.
  (CallFunction|EnsureFX)
  (CallFunction|UpdateGround :Rain Rain :Snow Snow :AirTemp AirTemp :DeltaSeconds DeltaSeconds)
  (bind pcm (Game|GetPlayerCameraManager :PlayerIndex 0))
  (Utilities|IsValid pcm
    (:"Is Valid"
      (bind cam (Camera|GetCameraLocation :self pcm))
      (bind (hit covered) (Collision|LineTraceByChannel
        :Start (+ cam ${VEC("0.0", "0.0", "40.0")})
        :End (+ cam (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z ${T("RoofTraceHeight")}))
        :ActorsToIgnore (Utilities|Array|MakeArray (Game|GetPlayerPawn :PlayerIndex 0))))
      (Variables|Default|SetCovered covered)
      ; Handtest 06.10. (ws3: Starkregen sah nicht stark aus): Rate = Stärke^1,5 × Max – Nieselregen (0,3) bleibt dünn,
      ; Starkregen (1,0) bekommt die volle, höhere Rate (RainSpawnMax 60000 auf 110 × 110 m)
      (Variables|Default|SetRainRate (* (* (* Rain (Math|Float|Sqrt Rain)) ${T("RainSpawnMax")}) (select covered 0.0 1.0)))
      (Variables|Default|SetSnowRate (* (* Snow ${T("SnowSpawnMax")}) (select covered 0.0 1.0)))
      (Variables|Default|SetScreenWeight (* (* Rain ${T("ScreenRainWeight")}) (select covered 0.0 1.0)))
      (Transformation|SetWorldLocation :self ${V("RainFX")} :NewLocation cam)
      (Transformation|SetWorldLocation :self ${V("SnowFX")} :NewLocation cam)
      (Niagara|SetNiagaraVariable(Float) :self ${V("RainFX")} :InVariableName "RainSpawnRate" :InValue ${V("RainRate")})
      (Niagara|SetNiagaraVariable(Vector3) :self ${V("RainFX")} :InVariableName "Velocity"
        :InValue (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (- 0.0 ${T("RainFallSpeed")})))
      (Niagara|SetNiagaraVariable(Float) :self ${V("SnowFX")} :InVariableName "SnowSpawnRate" :InValue ${V("SnowRate")})
      ; Bildschirmtropfen-Bauteil ueber seinen Tag (die DVS-Kindklasse hat weitere Nachbearbeitungs-Bauteile, 02.10.)
      (Class|PostProcessComponent|SetBlendWeight
        :self (Utilities|Array|Get(acopy) (Actor|GetComponentsbyTag :ComponentClass "/Script/Engine.PostProcessComponent" :Tag "AshScreenRain") 0)
        :BlendWeight ${V("ScreenWeight")})
      ; Handtest 04.10. (ws2: bei Nieselregen gleich viele Bildschirmtropfen): das Bauteil-Gewicht ändert die Tropfenmenge
      ; nicht -> je Regenstufe (wie die Anzeige) eine Kopie von MI_RainEffect mit eigenem RainPower (klein = viele Tropfen,
      ; Fotovergleich 04.10.), nur die passende mit Gewicht 1
      ; je Stufe ein eigenes Bauteil (Tags AshScreenRainLight/Medium/Heavy, Tools/setup_weather_fx.py) – Gewicht = Tropfen-
      ; Gewicht dieses Bildes, wenn die Stufe passt, sonst 0
      (Class|PostProcessComponent|SetBlendWeight
        :self (Utilities|Array|Get(acopy) (Actor|GetComponentsbyTag :ComponentClass "/Script/Engine.PostProcessComponent" :Tag "AshScreenRainLight") 0)
        :BlendWeight (select (< Rain ${T("ScreenDrizzleBelow")}) ${V("ScreenWeight")} 0.0))
      (Class|PostProcessComponent|SetBlendWeight
        :self (Utilities|Array|Get(acopy) (Actor|GetComponentsbyTag :ComponentClass "/Script/Engine.PostProcessComponent" :Tag "AshScreenRainMedium") 0)
        :BlendWeight (select (and (>= Rain ${T("ScreenDrizzleBelow")}) (<= Rain ${T("ScreenHeavyAbove")})) ${V("ScreenWeight")} 0.0))
      (Class|PostProcessComponent|SetBlendWeight
        :self (Utilities|Array|Get(acopy) (Actor|GetComponentsbyTag :ComponentClass "/Script/Engine.PostProcessComponent" :Tag "AshScreenRainHeavy") 0)
        :BlendWeight (select (> Rain ${T("ScreenHeavyAbove")}) ${V("ScreenWeight")} 0.0)))
    (:"Is Not Valid")))`);

  await writeFn(DRIVER, "ApplyClouds", [["Overcast", "float"]], `(fn ApplyClouds (Overcast)
  ; Wolken der Karte bei Bewoelkung verdichten (Parameter-Sammlung + Name + Werte stellt die Kind-Klasse der Karte ein,
  ; z. B. MGE GPC_VolClouds). Bei klarem Wetter bleibt der Wert der Karte (ihrer Tageszeit) unberuehrt.
  (Utilities|IsValid ${T("CloudMPC")}
    (:"Is Valid"
      (if (> Overcast 0.01)
        (Rendering|Material|SetScalarParameterValue ${T("CloudMPC")} ${T("CloudParam")}
          (Math|Float|Lerp :A ${T("CloudClearValue")} :B ${T("CloudOvercastValue")} :Alpha Overcast))))
    (:"Is Not Valid")))`);

  // Bewoelkter Himmel ueber die Atmosphaere: weniger Blau (Rayleigh), mehr Dunst (Mie). Grundwert = was die Karte in
  // diesem Bild eingestellt hat (MGE-Tageszeit schreibt Mie je Uhrzeit neu); steht dort noch unser letzter Wert, hat sie
  // nichts neu geschrieben und der gemerkte Grundwert gilt weiter (sonst wuerde sich die Wirkung von Bild zu Bild aufaddieren).
  const ATMO = (name, getter, setter, factor) => `
      (Variables|Default|SetBase${name} (select (Math|Float|NearlyEqual(Float) :A (Class|SkyAtmosphereComponent|${getter} :self comp) :B ${V("Last" + name)} :ErrorTolerance 0.000001)
        ${V("Base" + name)} (Class|SkyAtmosphereComponent|${getter} :self comp)))
      (Variables|Default|SetLast${name} (* ${V("Base" + name)} ${factor}))
      (Rendering|${setter} :self comp :NewValue ${V("Last" + name)})`;
  await writeFn(DRIVER, "ApplyAtmosphere", [["Overcast", "float"]], `(fn ApplyAtmosphere (Overcast)
  (Utilities|IsValid ${V("SkyAtmo")}
    (:"Is Valid"
      (bind comp (Actor|GetComponentbyClass :self ${V("SkyAtmo")} :ComponentClass "/Script/Engine.SkyAtmosphereComponent"))${ATMO("Rayleigh", "GetRayleighScatteringScale", "SetRayleighScatteringScale", `(- 1.0 (* Overcast ${T("OvercastRayleighLoss")}))`)}${ATMO("Mie", "GetMieScatteringScale", "SetMieScatteringScale", `(+ 1.0 (* Overcast ${T("OvercastMieGain")}))`)})
    (:"Is Not Valid"
      (Variables|Default|SetSkyAtmo (Actor|GetActorOfClass :ActorClass "/Script/Engine.SkyAtmosphere")))))`);

  const SUNC = `(Class|Light|GetLightComponent :self (Variables|Default|GetSunLight))`;
  await writeFn(DRIVER, "ApplyWeatherOnTop", [["FogAdd", "float"], ["Overcast", "float"]], `(fn ApplyWeatherOnTop (FogAdd Overcast)
  ; Wetter auf die Grundwerte: mehr Nebel, dichtere Wolken, Bewoelkung daempft das Licht
  (CallFunction|AddFog :FogAdd FogAdd)
  (CallFunction|ApplyClouds :Overcast Overcast)
  (CallFunction|ApplyAtmosphere :Overcast Overcast)
  (Utilities|IsValid (Variables|Default|GetSunLight)
    (:"Is Valid"
      (Rendering|Components|Light|SetIntensity :self ${SUNC}
        :NewIntensity (* (Class|LightComponentBase|GetIntensity :self ${SUNC}) (- 1.0 (* Overcast (Variables|Ash|Tuning|GetOvercastSunLoss))))))
    (:"Is Not Valid")))`);
  await compile(DRIVER);
}

// ---------- 2) Wettermanager ----------
{
  const tune = { category: "Ash|Tuning" };
  await ensureVars(MANAGER, [
    ["WeatherPrecip", "float", { container: "ARRAY", category: "Ash|Tuning" }],
    ["SnowBelowCelsius", "float", tune], ["SnowName", "string", tune],
    ["RainBlend", "float"], ["SnowBlend", "float"]]);
  await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: false });
  const lookup = (states, state, values) =>
    `(* (Utilities|Array|Get(acopy) (Variables|Ash|Tuning|Get${values}) (Math|Integer|Max(Integer) (Utilities|Array|FindItem (Variables|Ash|Tuning|Get${states}) (Variables|Default|Get${state})) 0))
        (select (>= (Utilities|Array|FindItem (Variables|Ash|Tuning|Get${states}) (Variables|Default|Get${state})) 0) 1.0 0.0))`;
  const PRECIP = lookup("WeatherStates", "WeatherState", "WeatherPrecip");

  await writeFn(MANAGER, "IsSnowing", [["bSnowing", "bool", "out"]], `(fn IsSnowing ()
  ; Niederschlag (Regen-Wetter) bei Luft der Jahreszeit hoechstens SnowBelowCelsius faellt als Schnee
  (bind air (CallFunction|GetBaseTemperature))
  (return (and (> ${PRECIP} 0.0) (<= air ${T("SnowBelowCelsius")}))))`);

  // UpdateVisuals schreibt seit 02.10. Tools/add_fog.mjs (mit Bodennebel) – nach diesem Skript add_fog.mjs ausführen.
  await writeFn(MANAGER, "SetSeasonIndex", [["Index", "int"]], `(fn SetSeasonIndex (Index)
  ; Server: Jahreszeit nach Platz in der Liste (0 Fruehling, 1 Sommer, 2 Herbst, 3 Winter) - Test/Konsole: ke * SetSeasonIndex 3
  (if (Networking|HasAuthority)
    (Variables|Default|SetSeason (Utilities|Array|Get(acopy) ${T("SeasonStates")}
      (Math|Integer|Clamp(Integer) Index 0 (- (Utilities|Array|Length ${T("SeasonStates")}) 1))))
    (else
      (Development|PrintString :InString "Nur im Fenster des Hosts (das Fenster im Editor) - hier aendert der Befehl nichts." :bPrintToScreen true :bPrintToLog true :Duration 6.0))))`);

  // Uhr-Zeile "Tag 3, 22:05 – Schnee" (bei Schnee statt des Wetternamens)
  const S = (a, b) => `(Utilities|String|Append ${a} ${b})`;
  const HOUR = "(Math|Float|Floor (Variables|Default|GetTimeOfDay))";
  const MIN = `(Math|Float|Floor (* (- (Variables|Default|GetTimeOfDay) (Math|Conversions|ToFloat(Integer) ${HOUR})) 60.0))`;
  const WNAME = `(select snowing ${T("SnowName")} (Utilities|Array|Get(acopy) (Variables|Ash|Tuning|GetWeatherNames) (Math|Integer|Max(Integer) (Utilities|Array|FindItem (Variables|Ash|Tuning|GetWeatherStates) (Variables|Default|GetWeatherState)) 0)))`;
  // ACHTUNG: Tools/add_weather_control.mjs schreibt diese Funktion neu (Regenstärke, Wetter Schritt 1) – nach einem erneuten Lauf dieses Skripts add_weather_control.mjs wieder ausführen.
  await writeFn(MANAGER, "GetClockText", [["ClockText", "string", "out"]], `(fn GetClockText ()
  (bind snowing (CallFunction|IsSnowing))
  (return ${S(S(S(S(S(S(S('"Tag "', "(Utilities|String|ToString(Integer) (Variables|Default|GetDayCount))"), '", "'),
    `(Utilities|String|ToString(Integer) ${HOUR})`), `(select (< ${MIN} 10) ":0" ":")`),
    `(Utilities|String|ToString(Integer) ${MIN})`), '" – "'), WNAME)}))`);
  await compile(MANAGER);
}
console.log("ASH-WFX fertig – jetzt Tools/setup_weather_fx.py (Standardwerte, Bauteil, Speichern), dann Tools/check_weather_fx.py");
