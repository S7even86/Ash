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
console.log("ASH-WFXASSETS " + (errs.length ? "FAILED: " + errs.join(" | ") : "PASSED"));
process.exit(errs.length ? 1 : 0);
