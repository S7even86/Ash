// Regen-Spritzer am Boden (03.10.2026, mit S7even eingestellt: „passt so“). Ohne die alten CPU-Emitter des DVS-Pakets
// (Ereignis-Kette lieferte keine sichtbaren Spritzer, siehe docs/analysis/2026-10-01-offene-punkte.md): Jeder GPU-Regenstrich,
// der auf den Boden trifft (Collision über den Tiefenpuffer, Particles.HasCollided), wird für 0,15 s zum Spritzer:
//   Partikel-Spawn:  Particles.AshSplashAge = 0, Particles.VisibilityTag = 0
//   Partikel-Update (Set-Parameters nach KillParticles), Bedingung c = HasCollided || AshSplashAge > 0:
//     AshSplashAge += DeltaTime (sonst 0); Velocity = (0,0,1) → Sprite steht aufrecht; SpriteSize wächst 9×7 → 15×11 cm;
//     Alpha 1 → 0; VisibilityTag = 1
//   KillParticles: AshSplashAge > 0,15 (vorher: beim Aufprall)
//   Renderer 0 (Regenstrich M_AshRain) zeigt VisibilityTag 0, Renderer 1 (neu, M_AshRainSplash aus
//     Tools/setup_rain_splash.py, Pivot unten Mitte) zeigt VisibilityTag 1.
// Reihenfolge: Tools/setup_rain_splash.py → dieses Skript → NS_AshRain speichern. Editor offen, kein Play.
// Aufruf (Git Bash): MSYS_NO_PATHCONV=1 node Tools/add_rain_splash.mjs   – mehrfach ausführbar (vorhandene Teile bleiben,
// Ausdrücke und Renderer-Werte werden neu gesetzt).
import { execFileSync } from "node:child_process";

const TS = "NiagaraToolsets.NiagaraToolset_System";
const SYS = { refPath: "/Game/Ash/Systems/Weather/FX/NS_AshRain.NS_AshRain" };
const EM = "GPU_Rain_Streak";
// Vergleich ws7 (07.10.): ASH_SPLASH_SCALE (Größe der Spritzer, Standard 1) und ASH_SPLASH_LIFE (Dauer in s, Standard 0,15)
// über Umgebungsvariablen, damit Tools/compare_rain_splash.py Varianten fotografieren kann; ohne Variablen = bisheriger Stand
const SC = parseFloat(process.env.ASH_SPLASH_SCALE || "1");
const D = process.env.ASH_SPLASH_LIFE || "0.15";
const ref = (scriptName = "", moduleName = "", rendererIndex = -1, inputNameStack = []) => ({ system: SYS, emitterName: EM, scriptName, moduleName, rendererIndex, inputNameStack });
const T = p => ({ classStructOrEnum: { refPath: p } });
const FLOAT = T("/Script/Niagara.NiagaraFloat"), INT = T("/Script/Niagara.NiagaraInt32");

function call(tool, args) {
  const out = JSON.parse(execFileSync("node", ["Tools/mcp_call.mjs", TS, tool, JSON.stringify(args)], { env: { ...process.env, MCP_MAX: "2000000" } }).toString());
  const text = out?.content?.[0]?.text ?? JSON.stringify(out);
  if (out?.isError) throw new Error(`${tool}: ${text.slice(0, 500)}`);
  return JSON.parse(text).returnValue;
}

const topo = call("GetEmitterTopology", { emitterRef: ref() });
const findSet = script => topo[script].modules.find(m => m.bIsSetParametersModule && m.inputs.some(i => i.name === "Particles.AshSplashAge"))?.moduleName;

let spawnSet = findSet("particleSpawnScript");
if (!spawnSet) {
  spawnSet = call("AddSetParametersModule", { moduleLocationRef: ref("ParticleSpawnScript"), parameters: [
    { variable: { name: "Particles.AshSplashAge", type: FLOAT }, defaultValue: { struct: { refPath: "/Script/Niagara.NiagaraFloat" }, value: { value: 0 } } },
    { variable: { name: "Particles.VisibilityTag", type: INT }, defaultValue: { struct: { refPath: "/Script/Niagara.NiagaraInt32" }, value: { value: 0 } } }] }).moduleName;
  console.log("Spawn: Set-Parameters angelegt", spawnSet);
}
let updSet = findSet("particleUpdateScript");
if (!updSet) {
  updSet = call("AddSetParametersModule", { moduleLocationRef: ref("ParticleUpdateScript", "KillParticles"), parameters: [
    { variable: { name: "Particles.AshSplashAge", type: FLOAT } },
    { variable: { name: "Particles.Velocity", type: T("/Script/CoreUObject.Vector3f") } },
    { variable: { name: "Particles.SpriteSize", type: T("/Script/CoreUObject.Vector2f") } },
    { variable: { name: "Particles.Color", type: T("/Script/CoreUObject.LinearColor") } },
    { variable: { name: "Particles.VisibilityTag", type: INT } }] }).moduleName;
  console.log("Update: Set-Parameters angelegt", updSet);
}

const c = "(Particles.HasCollided || Particles.AshSplashAge > 0)";
const t = `saturate(Particles.AshSplashAge / ${D})`;
const EXPR = [
  [updSet, "Particles.AshSplashAge", `${c} ? Particles.AshSplashAge + Engine.DeltaTime : 0.0`],
  [updSet, "Particles.Velocity", `${c} ? float3(0.0, 0.0, 1.0) : Particles.Velocity`],
  [updSet, "Particles.SpriteSize", `${c} ? float2(${9.0 * SC} + ${6.0 * SC} * ${t}, ${7.0 * SC} + ${4.0 * SC} * ${t}) : Particles.SpriteSize`],
  [updSet, "Particles.Color", `${c} ? float4(Particles.Color.rgb, 1.0 - ${t}) : Particles.Color`],
  [updSet, "Particles.VisibilityTag", `${c} ? 1 : 0`],
  ["KillParticles", "Kill Particles", `Particles.AshSplashAge > ${D}`],
];
for (const [mod, input, hlslExpression] of EXPR) {
  call("SetStackInputData", { stackInputRef: ref("ParticleUpdateScript", mod, -1, [input]),
    inputData: { struct: { refPath: "/Script/NiagaraEditor.NiagaraExt_StackInputData_HlslExpression" }, value: { hlslExpression } } });
  console.log("Ausdruck", input);
}

if (topo.renderers.length < 2) {
  call("AddRenderer", { newRendererLocation: ref(), rendererClass: { refPath: "/Script/Niagara.NiagaraSpriteRendererProperties" } });
  console.log("Renderer 1 angelegt");
}
// Handtest 04.10. (ws7: „es regnet auch unter dem Dach“): Regen entstand im Kasten mittig um die Kamera (−7,5 … +7,5 m) –
// also auch direkt unter Dächern, und solche Striche treffen nie eine Fläche. Jetzt 8 … 23 m über der Kamera: jeder Strich
// fällt durchs Dach, die Tiefenpuffer-Kollision hält ihn dort an (Spritzer auf dem Dach). Lebensdauer 0,8 → 2,2 s, damit
// er vom Entstehen bis 8 m unter die Kamera kommt (Fall 15 m/s); die Dichte um die Kamera bleibt gleich.
// Handtest 06.10. (nr1: „in der Ferne sieht man keine Regentropfen mehr“): Kasten 85 × 85 m -> 110 × 110 m um die Kamera
// (Höhe und Entstehungshöhe bleiben); die Spawnrate zieht der Himmels-Treiber mit (RainSpawnMax, setup_weather_fx.py)
{
  const size = call("GetStackInputData", { stackInputRef: ref("ParticleSpawnScript", "ShapeLocation", -1, ["Box Size"]) }).value;
  call("SetStackInputData", { stackInputRef: ref("ParticleSpawnScript", "ShapeLocation", -1, ["Box Size"]),
    inputData: { struct: { refPath: "/Script/CoreUObject.Vector3f" }, value: { x: 11000, y: 11000, z: size.z } } });
  console.log(`Kasten ${size.x / 100} × ${size.y / 100} -> 110 × 110 m, Höhe ${size.z / 100} m`);
}
call("SetStackInputData", { stackInputRef: ref("ParticleSpawnScript", "ShapeLocation", -1, ["Box Midpoint"]),
  inputData: { struct: { refPath: "/Script/CoreUObject.Vector3f" }, value: { x: 0.5, y: 0.5, z: -0.5333 } } });
call("SetStackInputData", { stackInputRef: ref("ParticleSpawnScript", "InitializeParticle", -1, ["Lifetime"]),
  inputData: { struct: { refPath: "/Script/Niagara.NiagaraFloat" }, value: { value: 2.2 } } });
console.log("Entstehungshöhe 8–23 m über der Kamera, Lebensdauer 2,2 s");
const setR = (i, v) => call("SetRendererData", { renderer: ref("", "", i), rendererData: { propertyValues: JSON.stringify(v) } });
setR(0, { RendererVisibility: 0 });
setR(1, { Material: { refPath: "/Game/Ash/Systems/Weather/FX/M_AshRainSplash.M_AshRainSplash" }, Alignment: "VelocityAligned", FacingMode: "FaceCamera",
  PivotInUVSpace: { x: 0.5, y: 1.0 }, RendererVisibility: 1, bCastShadows: false });
const cs = call("GetSystemCompileState", { system: SYS });
console.log("Kompilieren:", cs.aggregateStatus, cs.bHasErrors ? "FEHLER" : "ok");
