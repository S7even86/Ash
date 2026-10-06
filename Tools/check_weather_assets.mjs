// Prüfung der Wetter-Effekt-Assets (01.10.2026, nach Befund S7even „Anzeige klar, aber es regnet“): Die aktiven Emitter
// von NS_AshRain/NS_AshSnow müssen ihre Spawnrate (und die Fallgeschwindigkeit) aus den Reglern lesen, die
// BP_AshSkyDriver.ApplyPrecipitation setzt – sonst regnet/schneit es unabhängig vom Wetter.
// Aufruf (Git Bash, Editor offen): MSYS_NO_PATHCONV=1 node Tools/check_weather_assets.mjs   → "ASH-WFXASSETS PASSED|FAILED"
const url = "http://127.0.0.1:8000/mcp";
const NS = "NiagaraToolsets.NiagaraToolset_System";
async function rpc(body, session) {
  const r = await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", ...(session ? { "mcp-session-id": session } : {}) }, body: JSON.stringify(body) });
  const text = await r.text(); const m = text.match(/data: (.*)/);
  return { session: r.headers.get("mcp-session-id"), json: JSON.parse(m ? m[1] : text) };
}
const init = await rpc({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "ash-cli", version: "1" } } });
await fetch(url, { method: "POST", headers: { "content-type": "application/json", accept: "application/json, text/event-stream", "mcp-session-id": init.session }, body: JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }) });
let id = 10;
async function call(tool, args) {
  const res = await rpc({ jsonrpc: "2.0", id: id++, method: "tools/call", params: { name: "call_tool", arguments: { toolset_name: NS, tool_name: tool, arguments: args } } }, init.session);
  const c = res.json.result?.content?.[0]?.text ?? JSON.stringify(res.json.error);
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  return JSON.parse(c).returnValue;
}
const FX = "/Game/Ash/Systems/Weather/FX";
// [System, Emitter-Namensteil, Modul, Eingang, erwarteter Regler]
const EXPECT = [
  ["NS_AshRain", "SpawnRate", "EmitterUpdateScript", "SpawnRate", "User.RainSpawnRate"],
  ["NS_AshRain", "AddVelocity", "ParticleSpawnScript", "Velocity", "User.Velocity"],
  ["NS_AshSnow", "SpawnRate", "EmitterUpdateScript", "SpawnRate", "User.SnowSpawnRate"],
];
const errs = [];
for (const [sys, module, script, input, want] of EXPECT) {
  const system = { refPath: `${FX}/${sys}.${sys}` };
  const summary = await call("GetSystemSummary", { system });
  const active = summary.emitters.filter(e => e.bEnabled).map(e => e.emitterName);
  if (!active.length) errs.push(`${sys}: kein aktiver Emitter`);
  for (const emitterName of active) {
    const values = await call("GetModuleInputValues", { moduleRef: { system, emitterName, scriptName: `ENiagaraScriptUsage::${script}`, moduleName: module, rendererIndex: -1, inputNameStack: [] } });
    const entry = (Array.isArray(values) ? values : values.inputs ?? []).find(v => v.name === input);
    const linked = entry?.value?.value?.linkedVariable?.name;
    console.log(`ASH-WFXASSETS ${sys}/${emitterName} ${module}.${input}: ${linked ?? JSON.stringify(entry?.value?.value ?? null)}`);
    if (linked !== want) errs.push(`${sys}/${emitterName} ${module}.${input} = ${linked ?? "fester Wert"}, erwartet ${want}`);
  }
}
// Handtest 04.10. (ws7: „es regnet auch unter dem Dach“): Regenstriche dürfen nur hoch über der Kamera entstehen – sonst
// entstehen sie direkt unter Dächern und treffen nie auf eine Fläche (die Tiefenpuffer-Kollision hält nur Tropfen an, die
// durchs Dach fallen). Vorher: Kasten 85 × 85 × 15 m mittig um die Kamera (−7,5 … +7,5 m), Lebensdauer 0,8 s.
{
  const sref = input => ({ stackInputRef: { system: { refPath: `${FX}/NS_AshRain.NS_AshRain` }, emitterName: "GPU_Rain_Streak",
    scriptName: "ParticleSpawnScript", moduleName: input[0], rendererIndex: -1, inputNameStack: [input[1]] } });
  const size = (await call("GetStackInputData", sref(["ShapeLocation", "Box Size"]))).value;
  const mid = (await call("GetStackInputData", sref(["ShapeLocation", "Box Midpoint"]))).value;
  const life = (await call("GetStackInputData", sref(["InitializeParticle", "Lifetime"]))).value.value;
  const low = (0 - mid.z) * size.z, high = (1 - mid.z) * size.z;   // Höhe über der Kamera (cm)
  console.log(`ASH-WFXASSETS NS_AshRain Entstehungshöhe ${(low / 100).toFixed(1)} … ${(high / 100).toFixed(1)} m über der Kamera, Lebensdauer ${life.toFixed(2)} s`);
  // Handtest 06.10. (nr1): Regen auch in der Ferne -> Kasten mindestens 109 × 109 m um die Kamera
  console.log(`ASH-WFXASSETS NS_AshRain Kasten ${(size.x / 100).toFixed(0)} × ${(size.y / 100).toFixed(0)} m`);
  if (size.x < 10900 || size.y < 10900) errs.push(`Regen-Kasten ${(size.x / 100).toFixed(0)} × ${(size.y / 100).toFixed(0)} m – erwartet ≥ 109 × 109 m (Regen in der Ferne)`);
  if (low < 750) errs.push(`Regen entsteht ab ${(low / 100).toFixed(1)} m über der Kamera – erwartet ≥ 7,5 m (sonst Regen unter Dächern)`);
  if (life * 1500 < high + 800) errs.push(`Regen-Lebensdauer ${life.toFixed(2)} s reicht nicht vom Entstehen (${(high / 100).toFixed(1)} m) bis 8 m unter die Kamera (Fall 15 m/s)`);
}
console.log("ASH-WFXASSETS " + (errs.length ? "FAILED: " + errs.join(" | ") : "PASSED"));
process.exit(errs.length ? 1 : 0);
