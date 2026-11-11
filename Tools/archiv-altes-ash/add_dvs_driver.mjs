// Logik von BP_AshSkyDriver_DVS (02.10.2026, Himmel aus Dynamic Volumetric Sky). Blueprint-DSL über Epics Unreal MCP.
// Ablauf und Gründe: siehe Tools/setup_dvs_driver.py. Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_dvs_driver.mjs
//   UpdateBase (jedes Bild, vom Wettermanager über ApplySky): MGE-Tageszeit wie bisher (Tal-Geräusche), DVS-Uhr = unsere Uhr.
//     Höhennebel: DVS benutzt den Nebel-Actor der Karte (EnableCustomHeightFog, Tools/setup_maps_dvs.py) – derselbe, den der
//     Treiber für Bodennebel und Wetter-Nebel stellt (Tools/add_fog.mjs).
//   ApplyClouds (überschrieben, jedes Bild): Bewölkung macht DVS-Sonne, -Mond und -Himmelslicht dunkler (über die
//     Multiplikatoren von DVS – keine Rückkopplung) und die DVS-Wolkendecke dichter (MPC_Cloud, nach DVS geschrieben,
//     weil der Wettermanager im Tick-Abschnitt "PostUpdateWork" läuft, nach den Timern von DVS).
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const DRV = "/Game/Ash/Systems/Weather/BP_AshSkyDriver_DVS.BP_AshSkyDriver_DVS";
const DVS_C = "/Game/Vendor/DynamicVolumetricSky/Blueprints/BP_DynamicVolumetricSky.BP_DynamicVolumetricSky_C";
const MPC_CLOUD = "/Game/Vendor/DynamicVolumetricSky/Materials/Sky/MPC_Cloud.MPC_Cloud";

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
  console.log(`ASH-DVSDRV Funktion ${name} geschrieben`);
}
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, opt = {}] of vars) {
    if (have.includes(name)) continue;
    if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type: null });
    else await call("add_object_variable", { blueprint, name, object_class: { refPath: type.class }, container_type: null });
    if (opt.category) await call("set_variable_category", { blueprint, variable_name: name, category: opt.category });
  }
}
const T = n => `(Variables|Ash|Tuning|Get${n})`;
const V = n => `(Variables|Default|Get${n})`;
const tune = { category: "Ash|Tuning" };

await ensureVars(DRV, [
  ["SunMultiplier", "float", tune], ["MoonMultiplier", "float", tune], ["SkyLightMultiplier", "float", tune],
  ["OvercastDVSSunLoss", "float", tune], ["OvercastDVSSkyLoss", "float", tune], ["DVSFogScale", "float", tune], ["SkyLuminance", "float", tune], ["RayleighBase", "float", tune],
  ["DVSSky", { class: DVS_C }]]);
await call("compile_blueprint", { blueprint: { refPath: DRV }, warnings_as_errors: false });

await writeFn(DRV, "UpdateBaseFromDVS", [["TimeOfDay", "float"]], `(fn UpdateBaseFromDVS (TimeOfDay)
  ; MGE-Tageszeit weiter auf unsere Uhr (nur noch fuer die Tal-Geraeusche, ihr Licht ist ausgeblendet)
  (CallFunction|UpdateBaseFromMGE :TimeOfDay TimeOfDay)
  (Utilities|IsValid ${V("DVSSky")}
    (:"Is Valid"
      (Class|DynamicVolumetricSky|SetCurrentTime :self ${V("DVSSky")} :CurrentTime TimeOfDay)
      ; Himmel dunkler als die Sonne (sonst ist er bei Tag weiss und die Wolken verschwinden, Bilder dvs_himmel)
      (Rendering|SetSkyLuminanceFactor
        :self (Actor|GetComponentbyClass :self ${V("DVSSky")} :ComponentClass "/Script/Engine.SkyAtmosphereComponent")
        :NewValue (Utilities|Struct|MakeLinearColor :R ${T("SkyLuminance")} :G ${T("SkyLuminance")} :B ${T("SkyLuminance")} :A 1.0))
      ; Nebel des Treibers = Hoehennebel, den DVS benutzt (Nebel-Actor der Karte). Grunddichte jedes Bild neu wie DVS
      ; (Luftfeuchte x 0,0006, x DVSFogScale) – danach legt ApplySky den Wetter-Nebel obendrauf (sonst addiert er sich auf,
      ; weil DVS seltener schreibt als wir)
      (Variables|Default|SetFogActor (Class|DynamicVolumetricSky|GetCustomHeightFog :self ${V("DVSSky")}))
      (Utilities|IsValid ${V("FogActor")}
        (:"Is Valid"
          (Rendering|Components|ExponentialHeightFog|SetFogDensity
            :self (Actor|GetComponentbyClass :self ${V("FogActor")} :ComponentClass "/Script/Engine.ExponentialHeightFogComponent")
            :Value (* (* (Class|DynamicVolumetricSky|GetHumidity :self ${V("DVSSky")}) 0.0006) ${T("DVSFogScale")})))
        (:"Is Not Valid")))
    (:"Is Not Valid"
      (Variables|Default|SetDVSSky (Actor|GetActorOfClass :ActorClass "${DVS_C}")))))`);

// ApplyClouds der Elternklasse hat keine Rückgabe → nur als Ereignis überschreibbar: Ereignis → ApplyCloudsDVS
const COV = `(Math|Float|Lerp :A (Class|DynamicVolumetricSky|GetCoverage :self ${V("DVSSky")}) :B ${T("CloudOvercastValue")} :Alpha Overcast)`;
await writeFn(DRV, "ApplyCloudsDVS", [["Overcast", "float"]], `(fn ApplyCloudsDVS (Overcast)
  ; Bewoelkung (0-1): DVS-Licht ueber seine Multiplikatoren dunkler, Wolkendecke dichter (nach DVS geschrieben)
  (Utilities|IsValid ${V("DVSSky")}
    (:"Is Valid"
      (Class|DynamicVolumetricSky|SetSunIntensityMultiplier :self ${V("DVSSky")} :SunIntensityMultiplier (* ${T("SunMultiplier")} (- 1.0 (* Overcast ${T("OvercastDVSSunLoss")}))))
      (Class|DynamicVolumetricSky|SetMoonIntensityMultiplier :self ${V("DVSSky")} :MoonIntensityMultiplier (* ${T("MoonMultiplier")} (- 1.0 (* Overcast ${T("OvercastDVSSunLoss")}))))
      (Class|DynamicVolumetricSky|SetSkyLightIntensityMultiplier :self ${V("DVSSky")} :SkyLightIntensityMultiplier (* ${T("SkyLightMultiplier")} (- 1.0 (* Overcast ${T("OvercastDVSSkyLoss")}))))
      (Class|PostProcessComponent|SetBlendWeight
        :self (Utilities|Array|Get(acopy) (Actor|GetComponentsbyTag :ComponentClass "/Script/Engine.PostProcessComponent" :Tag "AshOvercastExposure") 0)
        :BlendWeight Overcast)
      ; weniger Blau bei Bewoelkung (DVS stellt nur die Farbe, nicht die Staerke der Rayleigh-Streuung; Grundwert der
      ; Engine 0,0331 - nicht 1: das faerbt alles orange, Bilder dvs_regen3-5)
      (Rendering|SetRayleighScatteringScale
        :self (Actor|GetComponentbyClass :self ${V("DVSSky")} :ComponentClass "/Script/Engine.SkyAtmosphereComponent")
        :NewValue (* ${T("RayleighBase")} (- 1.0 (* Overcast ${T("OvercastRayleighLoss")}))))
      (bind cov ${COV})
      (if (> Overcast 0.01)
        (Rendering|Material|SetScalarParameterValue "${MPC_CLOUD}" "Coverage" cov)
        (Rendering|Material|SetScalarParameterValue "${MPC_CLOUD}" "Density" (* 0.85 (Math|Float|Square (/ cov 0.625))))))
    (:"Is Not Valid")))`);

// Ereignisse der Elternklassen → eigene Funktionen (Muster aus Tools/add_paket6.mjs, Abschnitt 8)
async function wireEvent(eventName, fnName, params) {
  const graph = { refPath: `${DRV}:EventGraph` };
  if ((await call("find_nodes", { graph, title: fnName })).length) return;
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt`); return i; };
  const y = 600 + 300 * (await call("find_nodes", { graph, title: "" })).length;
  const ev = await call("add_event", { blueprint: { refPath: DRV }, event_name: eventName, position: { x: 0, y } });
  const fn = await call("create_node", { graph, type_id: `CallFunction|${fnName}`, pos: { x: 450, y } });
  const ei = await info(ev), fi = await info(fn);
  await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
  for (const p of params) await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, p)), input_pin: pin(fn, "in", idx(fi.input_pins, p)) });
  console.log(`ASH-DVSDRV Ereignis ${eventName} -> ${fnName} verdrahtet`);
}
await wireEvent("UpdateBase", "UpdateBaseFromDVS", ["TimeOfDay"]);
await wireEvent("ApplyClouds", "ApplyCloudsDVS", ["Overcast"]);
await call("compile_blueprint", { blueprint: { refPath: DRV }, warnings_as_errors: true });
console.log("ASH-DVSDRV kompiliert – jetzt Tools/setup_dvs_driver.py erneut");
