// Nebel, der wirklich zu sehen ist (02.10.2026, S7even: "ich sehe keinen Nebel ... zauber was gutes").
// Vorher machte das Nebel-Wetter nur den Fern-Dunst der Karte (+0,10 Dichte) dichter – nah praktisch unsichtbar.
// Jetzt (Blueprint-DSL über Epics Unreal MCP; Editor offen, kein Play; Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_fog.mjs,
// danach Tools/setup_fog.py für Standardwerte + Speichern, Prüfung Tools/check_fog.py):
//   BP_AshSkyDriver.ApplyGroundFog (jeder Rechner, jedes Bild, vom Wettermanager):
//     - Bodennebel: zweite Nebelschicht des Höhennebels (SecondFogData) liegt am Boden unter der eigenen Kamera (weich
//       nachgeführt) – Hügel ragen heraus, Senken bleiben voll. Dichte = Nebel-Wetter × GroundFogDensity oder Morgennebel.
//     - Morgennebel: auch bei klarem Wetter, zwischen MorningStart und MorningEnd (Ash-Uhr), nicht jeden Tag (Würfel aus
//       der Tageszahl – auf allen Rechnern gleich), je Jahreszeit verschieden oft (MorningSeason), nicht bei Regen.
//       Dazu streut der Volumennebel das Licht stärker nach vorn (MorningScatter: Lichtschein gegen die Sonne).
//     - Volumennebel an (VolumetricFogOn): Licht von Sonne und Fackeln im Nebel.
//     - Schwaden: WispCount Engine-"Local Fog Volumes" (flache Nebelbänke, WispScale × 5 m Radius) ziehen mit WispDrift
//       um die Kamera; zu weit weg (WispRecycle) → neu vor der Kamera. Stärke = Nebel-Wetter bzw. 60 % des Morgennebels.
//   BP_AshWeatherManager.UpdateVisuals: Bodennebel je Wetter (WeatherGroundFog, weich übergeblendet wie FogBlend) →
//     ApplyGroundFog mit Uhrzeit, Regen, Jahreszeit und Tag.
// Mehrfach ausführbar: Funktionen werden jedes Mal neu geschrieben. DSL-Regeln wie in Tools/add_paket6.mjs.
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const MANAGER = "/Game/Ash/Systems/Weather/BP_AshWeatherManager.BP_AshWeatherManager";
const DRIVER = "/Game/Ash/Systems/Weather/BP_AshSkyDriver.BP_AshSkyDriver";
const DRIVER_C = `${DRIVER}_C`;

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
async function writeFn(bp, name, params, code) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else await ensureFn(bp, name, params);
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-FOG Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-FOG ${short(bp)} kompiliert`); };
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, opt = {}] of vars) {
    if (have.includes(name)) continue;
    const container_type = opt.container ?? null;
    if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type });
    else if (type.class) await call("add_object_variable", { blueprint, name, object_class: { refPath: type.class }, container_type });
    else await call("add_struct_variable", { blueprint, name, struct_type: type, container_type });
    if (opt.category) await call("set_variable_category", { blueprint, variable_name: name, category: opt.category });
  }
}
const T = n => `(Variables|Ash|Tuning|Get${n})`;
const V = n => `(Variables|Default|Get${n})`;
const VEC = (x, y, z) => `(Math|Vector|MakeVector :X ${x} :Y ${y} :Z ${z})`;
const CLAMP01 = x => `(Math|Float|Clamp(Float) ${x} 0.0 1.0)`;
const FOGC = `(Actor|GetComponentbyClass :self ${V("FogActor")} :ComponentClass "/Script/Engine.ExponentialHeightFogComponent")`;
const LFV = { class: "/Script/Engine.LocalFogVolumeComponent" };

// ---------- 1) Himmels-Treiber ----------
{
  const tune = { category: "Ash|Tuning" };
  await ensureVars(DRIVER, [
    ["GroundFogDensity", "float", tune], ["GroundFogFalloff", "float", tune],
    ["MorningFogDensity", "float", tune], ["MorningFogFalloff", "float", tune],
    ["MorningStart", "float", tune], ["MorningFullFrom", "float", tune], ["MorningFullTo", "float", tune], ["MorningEnd", "float", tune],
    ["MorningChance", "float", tune], ["MorningSeason", "float", { container: "ARRAY", category: "Ash|Tuning" }],
    ["FogScatter", "float", tune], ["MorningScatter", "float", tune],
    ["FogFollowSpeed", "float", tune], ["FogEyeHeight", "float", tune], ["VolumetricFogOn", "bool", tune],
    ["VolFogClear", "float", tune], ["VolFogFull", "float", tune], ["VolFogNight", "float", tune], ["RainNightGlow", "float", tune],
    ["WispCount", "int", tune], ["WispDistance", "float", tune], ["WispScale", "float", tune], ["WispFlat", "float", tune],
    ["WispDensity", "float", tune], ["WispRecycle", "float", tune], ["WispDrift", { refPath: "/Script/CoreUObject.Vector" }, tune],
    ["GroundFogZ", "float"], ["GroundFogAmount", "float"], ["MorningAmount", "float"], ["WispAmount", "float"], ["FogInit", "bool"],
    ["Wisps", LFV, { container: "ARRAY" }]]);
  await call("compile_blueprint", { blueprint: { refPath: DRIVER }, warnings_as_errors: false });

  await writeFn(DRIVER, "MorningFogFactor", [["TimeOfDay", "float"], ["Day", "int"], ["SeasonIndex", "int"], ["Factor", "float", "out"]], `(fn MorningFogFactor (TimeOfDay Day SeasonIndex)
  ; 0-1: Zeitfenster (steigt ab MorningStart, voll MorningFullFrom-MorningFullTo, weg bis MorningEnd) x Tageswuerfel.
  ; Der Wuerfel kommt aus der Tageszahl (repliziert) - alle Rechner sehen denselben Morgen. MorningSeason je Jahreszeit
  ; (0 Fruehling, 1 Sommer, 2 Herbst, 3 Winter) macht Nebeltage haeufiger oder seltener; Staerke 0,6-1 je Tag.
  (bind up ${CLAMP01(`(/ (- TimeOfDay ${T("MorningStart")}) (Math|Float|Max(Float) (- ${T("MorningFullFrom")} ${T("MorningStart")}) 0.01))`)})
  (bind down ${CLAMP01(`(/ (- ${T("MorningEnd")} TimeOfDay) (Math|Float|Max(Float) (- ${T("MorningEnd")} ${T("MorningFullTo")}) 0.01))`)})
  (bind roll (Math|Float|Fraction (* (Math|Trig|Sin(Radians) (+ (* (Math|Conversions|ToFloat(Integer) Day) 12.9898) 0.5)) 43758.547)))
  (bind strength (+ 0.6 (* 0.4 (Math|Float|Fraction (* roll 91.7)))))
  (bind season (Utilities|Array|Get(acopy) ${T("MorningSeason")} (Math|Integer|Clamp(Integer) SeasonIndex 0 (- (Utilities|Array|Length ${T("MorningSeason")}) 1))))
  (bind foggyDay (< roll (* ${T("MorningChance")} season)))
  (return (* (Math|Float|Min(Float) up down) (select foggyDay strength 0.0))))`);

  await writeFn(DRIVER, "WispSpot", [["Center", { refPath: "/Script/CoreUObject.Vector" }], ["Spot", { refPath: "/Script/CoreUObject.Vector" }, "out"]], `(fn WispSpot (Center)
  ; Zufaelliger Platz fuer eine Nebelbank: 40-100 % von WispDistance um die Kamera, am Boden (GroundFogZ)
  (bind a (Math|Random|RandomFloatinRange :Min 0.0 :Max 6.2832))
  (bind r (* ${T("WispDistance")} (Math|Random|RandomFloatinRange :Min 0.4 :Max 1.0)))
  (return (Math|Vector|MakeVector :X (+ (.x Center) (* r (Math|Trig|Cos(Radians) a))) :Y (+ (.y Center) (* r (Math|Trig|Sin(Radians) a))) :Z ${V("GroundFogZ")})))`);

  await writeFn(DRIVER, "AddWispIfNeeded", [["Center", { refPath: "/Script/CoreUObject.Vector" }]], `(fn AddWispIfNeeded (Center)
  ; Hoechstens eine Nebelbank je Bild anlegen, bis WispCount erreicht ist (erst, wenn Nebel gebraucht wird)
  (bind spot (CallFunction|WispSpot :Center Center))
  (if (and (> ${V("WispAmount")} 0.01) (< (Utilities|Array|Length ${V("Wisps")}) ${T("WispCount")}))
    (bind w (AddComponent|Rendering|AddLocalFogVolumeComponent :self self :bManualAttachment false :RelativeTransform (Math|Transform|MakeTransform)))
    (Transformation|SetWorldLocation :self w :NewLocation spot)
    (Transformation|SetWorldScale3D :self w :NewScale ${VEC(T("WispScale"), T("WispScale"), `(* ${T("WispScale")} ${T("WispFlat")})`)})
    (Rendering|SetHeightFogDensity :self w :NewValue 0.0)
    (Rendering|SetRadialFogDensity :self w :NewValue 0.0)
    (Utilities|Array|Add ${V("Wisps")} w)))`);

  await writeFn(DRIVER, "MoveWisps", [["Center", { refPath: "/Script/CoreUObject.Vector" }], ["DeltaSeconds", "float"]], `(fn MoveWisps (Center DeltaSeconds)
  ; Nebelbaenke ziehen mit WispDrift; zu weit weg (WispRecycle) -> neuer Platz um die Kamera. Dichte folgt WispAmount.
  (for w ${V("Wisps")}
    (bind loc (Transformation|GetWorldLocation :self w))
    (bind spot (CallFunction|WispSpot :Center Center))
    (bind far (> (Math|Vector|VectorLengthXY (- loc Center)) ${T("WispRecycle")}))
    (bind drifted (+ loc (* ${T("WispDrift")} DeltaSeconds)))
    (Transformation|SetWorldLocation :self w :NewLocation (select far spot (Math|Vector|MakeVector :X (.x drifted) :Y (.y drifted) :Z ${V("GroundFogZ")})))
    (Rendering|SetRadialFogDensity :self w :NewValue (* ${V("WispAmount")} ${T("WispDensity")}))))`);

  await writeFn(DRIVER, "ApplyGroundFog", [["TimeOfDay", "float"], ["WeatherFog", "float"], ["Rain", "float"], ["SeasonIndex", "int"], ["Day", "int"], ["DeltaSeconds", "float"]], `(fn ApplyGroundFog (TimeOfDay WeatherFog Rain SeasonIndex Day DeltaSeconds)
  ; Jeder Rechner, jedes Bild (vom Wettermanager). WeatherFog 0-1 = Bodennebel des Wetters (weich uebergeblendet).
  (bind morningRaw (CallFunction|MorningFogFactor :TimeOfDay TimeOfDay :Day Day :SeasonIndex SeasonIndex))
  (bind morning (* morningRaw (- 1.0 ${CLAMP01("Rain")})))
  (bind wf ${CLAMP01("WeatherFog")})
  (Variables|Default|SetMorningAmount morning)
  (Variables|Default|SetGroundFogAmount (Math|Float|Max(Float) (* wf ${T("GroundFogDensity")}) (* morning ${T("MorningFogDensity")})))
  (Variables|Default|SetWispAmount (Math|Float|Max(Float) wf (* morning 0.6)))
  ; Regen nachts mit leichtem Eigenschimmer (M_AshRain, MPC_AshWeather; S7even 03.10.: "Regennacht: Regen kaum zu sehen")
  (bind nightGlow (Math|Float|Max(Float) ${CLAMP01("(/ (- TimeOfDay 19.0) 2.0)")} ${CLAMP01("(/ (- 6.0 TimeOfDay) 1.5)")}))
  (Rendering|Material|SetScalarParameterValue "/Game/Ash/Systems/Weather/FX/MPC_AshWeather.MPC_AshWeather" "RainNightGlow" (* nightGlow ${T("RainNightGlow")}))
  (bind pcm (Game|GetPlayerCameraManager :PlayerIndex 0))
  (Utilities|IsValid ${V("FogActor")}
    (:"Is Valid"
      (bind comp ${FOGC})
      (Rendering|VolumetricFog|SetVolumetricFog :self comp :bNewValue (or ${T("VolumetricFogOn")} (Class|ExponentialHeightFogComponent|GetVolumetricFog :self comp)))
      (Rendering|Components|ExponentialHeightFog|SetSecondFogDensity :self comp :Value ${V("GroundFogAmount")})
      (Rendering|Components|ExponentialHeightFog|SetSecondFogHeightFalloff :self comp :Value (Math|Float|Lerp :A ${T("MorningFogFalloff")} :B ${T("GroundFogFalloff")} :Alpha wf))
      ; Volumennebel nur so dicht wie der Nebel gerade ist: bei klarem Wetter fast aus (sonst legt das helle DVS-Licht
      ; einen milchigen Schleier ueber alles, Bilder dvs_echt_tal3), bei Nebel/Morgennebel voll
      ; nachts schwaecher (S7even 02.10., n4: "Nachtnebel zu extrem, verwaschen" - die Fackel in der Hand leuchtet ihn sonst
      ; orange aus): 19-21 Uhr abnehmend, bis 6 Uhr wieder zunehmend
      (bind night (Math|Float|Max(Float) ${CLAMP01("(/ (- TimeOfDay 19.0) 2.0)")} ${CLAMP01("(/ (- 6.0 TimeOfDay) 1.5)")}))
      (Rendering|VolumetricFog|SetVolumetricFogExtinctionScale :self comp
        :NewValue (* (Math|Float|Lerp :A ${T("VolFogClear")} :B ${T("VolFogFull")} :Alpha (Math|Float|Max(Float) wf morning))
                     (Math|Float|Lerp :A 1.0 :B ${T("VolFogNight")} :Alpha night)))
      (Rendering|VolumetricFog|SetVolumetricFogScatteringDistribution :self comp
        :NewValue (Math|Float|Lerp :A ${T("FogScatter")} :B ${T("MorningScatter")} :Alpha (* morning (- 1.0 wf))))
      (Utilities|IsValid pcm
        (:"Is Valid"
          (bind cam (Camera|GetCameraLocation :self pcm))
          (bind target (- (.z cam) ${T("FogEyeHeight")}))
          (Variables|Default|SetGroundFogZ (select ${V("FogInit")}
            (Math|Interpolation|FInterpTo :Current ${V("GroundFogZ")} :Target target :DeltaTime DeltaSeconds :InterpSpeed ${T("FogFollowSpeed")}) target))
          (Variables|Default|SetFogInit true)
          (Rendering|Components|ExponentialHeightFog|SetSecondFogHeightOffset :self comp
            :Value (- ${V("GroundFogZ")} (.z (Transformation|GetActorLocation :self ${V("FogActor")}))))
          (CallFunction|MoveWisps :Center cam :DeltaSeconds DeltaSeconds)
          (CallFunction|AddWispIfNeeded :Center cam))
        (:"Is Not Valid")))
    (:"Is Not Valid")))`);
  await compile(DRIVER);
}

// ---------- 2) Wettermanager ----------
{
  await ensureVars(MANAGER, [
    ["WeatherGroundFog", "float", { container: "ARRAY", category: "Ash|Tuning" }], ["GroundFogBlend", "float"]]);
  await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: false });
  const lookup = (states, state, values) =>
    `(* (Utilities|Array|Get(acopy) (Variables|Ash|Tuning|Get${values}) (Math|Integer|Max(Integer) (Utilities|Array|FindItem (Variables|Ash|Tuning|Get${states}) (Variables|Default|Get${state})) 0))
        (select (>= (Utilities|Array|FindItem (Variables|Ash|Tuning|Get${states}) (Variables|Default|Get${state})) 0) 1.0 0.0))`;
  const PRECIP = lookup("WeatherStates", "WeatherState", "WeatherPrecip");

  // ACHTUNG: Tools/add_weather_control.mjs schreibt diese Funktion neu (Regenstärke, Wetter Schritt 1) – nach einem erneuten Lauf dieses Skripts add_weather_control.mjs wieder ausführen.
  await writeFn(MANAGER, "UpdateVisuals", [["DeltaSeconds", "float"]], `(fn UpdateVisuals (DeltaSeconds)
  ; Jeder Rechner, jedes Bild: Nebel, Bodennebel, Bewoelkung, Regen und Schnee weich zum Wert des aktuellen Wetters
  ; ueberblenden und dem Himmels-Treiber der Karte geben. Ohne Treiber in der Karte passiert nichts (naechstes Bild erneut).
  (bind air (CallFunction|GetBaseTemperature))
  (bind snowing (CallFunction|IsSnowing))
  (Variables|Default|SetFogBlend (Math|Interpolation|FInterpTo :Current (Variables|Default|GetFogBlend)
    :Target ${lookup("WeatherStates", "WeatherState", "WeatherFogAdd")} :DeltaTime DeltaSeconds :InterpSpeed ${T("VisualBlendSpeed")}))
  (Variables|Default|SetGroundFogBlend (Math|Interpolation|FInterpTo :Current ${V("GroundFogBlend")}
    :Target ${lookup("WeatherStates", "WeatherState", "WeatherGroundFog")} :DeltaTime DeltaSeconds :InterpSpeed ${T("VisualBlendSpeed")}))
  (Variables|Default|SetOvercastBlend (Math|Interpolation|FInterpTo :Current (Variables|Default|GetOvercastBlend)
    :Target ${lookup("WeatherStates", "WeatherState", "WeatherOvercast")} :DeltaTime DeltaSeconds :InterpSpeed ${T("VisualBlendSpeed")}))
  (Variables|Default|SetRainBlend (Math|Interpolation|FInterpTo :Current ${V("RainBlend")}
    :Target (select snowing 0.0 ${PRECIP}) :DeltaTime DeltaSeconds :InterpSpeed ${T("VisualBlendSpeed")}))
  (Variables|Default|SetSnowBlend (Math|Interpolation|FInterpTo :Current ${V("SnowBlend")}
    :Target (select snowing ${PRECIP} 0.0) :DeltaTime DeltaSeconds :InterpSpeed ${T("VisualBlendSpeed")}))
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
  await compile(MANAGER);
}
console.log("ASH-FOG fertig – jetzt Tools/setup_fog.py (Standardwerte, Speichern), dann Tools/check_fog.py");
