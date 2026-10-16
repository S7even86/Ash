// Bäume fällen (Plan docs/superpowers/plans/2026-10-16-baeume-faellen.md): Logik von BP_AshTree_Base (Kind von ESRPG BP_Tree_Base).
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_baum.mjs <schritt...>   (Editor offen, kein Play)
// Schritte: kerbe (Task 1: Kerbe je Hieb, Zittern, Blätter).
// Vorher: baum_setup.py kerbe_material + basis (legt BP_AshTree_Base, Decal „Kerbe“ und das HitTree-Override mit Parent-Aufruf an –
// der DSL kann Parent-Knoten nicht anlegen, BlueprintEditorLibrary.add_function_override kann es).
// Danach: node Tools/ash_rpc.mjs /Game/Ash/Items/Resources/BP_AshTree_Base BaumHiebFx --multicast; baum_setup.py werte; baum_setup.py speichern
// (der DSL kompiliert nur, speichert nicht).
import { execFileSync } from "node:child_process";
import { writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const PY = "G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe";

// Nie während Play kompilieren (Absturz 09.10.) – Schutz wie add_hud.mjs; ue_remote.py endet mit Fehler -> execFileSync bricht ab
{
  const f = `${mkdtempSync(`${tmpdir()}/ash-baum-`)}/guard.py`;
  writeFileSync(f, `import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-BAUM: Play läuft")
`);
  execFileSync(PY, ["G:/Game/Tools/ue_remote.py", f, "--project", "Ash", "--timeout", "60"]);
}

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
    await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
    for (const [pn, pt, dir] of params) {
      const input_param = dir !== "out";
      if (typeof pt === "string") await call("add_function_param", { graph, param_name: pn, param_type: pt, input_param });
      else if (pt.class) await call("add_object_function_param", { graph, param_name: pn, object_class: { refPath: pt.class }, input_param });
      else await call("add_struct_function_param", { graph, param_name: pn, struct_type: pt, input_param });
    }
  }
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-BAUM Funktion ${name} geschrieben`);
}
const compile = async (bp, strict = true) => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: strict }); console.log("ASH-BAUM kompiliert"); };
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, opt = {}] of vars) {
    if (have.includes(name)) continue;
    if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type: null });
    else if (type.class) await call("add_object_variable", { blueprint, name, object_class: { refPath: type.class }, container_type: null });
    else await call("add_struct_variable", { blueprint, name, struct_type: type, container_type: null });
    if (opt.rep) await call("set_variable_replication", { blueprint, variable_name: name, replication: opt.rep });
    if (opt.category) await call("set_variable_category", { blueprint, variable_name: name, category: opt.category });
  }
}
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
const link = (a, ai, an, b, bi, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ai.output_pins, an)), input_pin: pin(b, "in", idx(bi.input_pins, bn)) });

const BASE = "/Game/Ash/Items/Resources/BP_AshTree_Base.BP_AshTree_Base";
const STEPS = process.argv.slice(2);
const werte = { category: "Ash|Baum" };
const V = n => `(Variables|Ash|Baum|Get${n})`, D = n => `(Variables|Default|Get${n})`;
const NOW = "(Utilities|Time|GetGameTimeinSeconds)";
const IST = x => `(Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName ${x}) "None")`;   // IsValid-Makro schluckt den Rest (Lehre 13.10.)

if (STEPS.includes("kerbe")) {
  if (!(await graphNames(BASE)).includes("HitTree")) throw new Error("ASH-BAUM: HitTree-Override fehlt – erst baum_setup.py basis");
  await ensureVars(BASE, [
    // Werte (baum_setup.py werte): KerbeStufen 4, KerbeHoehe 60 cm, ZitternGrad 1,5°, ZitternDauer 0,6 s, BlaetterEffekt NS_FallingLeaves
    ["KerbeStufe", "int", { rep: "RepNotify", ...werte }], ["KerbeStufen", "int", werte], ["KerbeYaw", "float", { rep: "Replicated", ...werte }],
    ["KerbeHoehe", "float", werte], ["ZitternGrad", "float", werte], ["ZitternDauer", "float", werte],
    ["BlaetterEffekt", { class: "/Script/Niagara.NiagaraSystem" }, werte],
    ["ZitternStart", "float"], ["KerbeVon", { refPath: "/Script/CoreUObject.Vector" }],
    ["KerbeMID", { class: "/Script/Engine.MaterialInstanceDynamic" }], ["BlaetterKomp", { class: "/Script/Niagara.NiagaraComponent" }]]);
  await compile(BASE, false);

  await writeFn(BASE, "AshKerbeSetzen", [["Stufe", "int"]], `(fn AshKerbeSetzen (Stufe)
  ; jeder Rechner: Decal „Kerbe“ an der Hiebseite (KerbeYaw) auf Höhe KerbeHoehe; Größe + Deckkraft (Material-Parameter Tiefe) je Stufe, 0 = unsichtbar.
  ; Das Decal projiziert entlang seiner X-Achse; Kasten 35 cm tief vor der Stammachse (Mitte 35 cm zum Schläger hin), trifft nur die Vorderseite
  (bind k ${D("Kerbe")})
  (if (< Stufe 1)
    (Rendering|SetVisibility :self k :bNewVisibility false)
    (else
      (bind f (/ (* Stufe 1.0) ${V("KerbeStufen")}))
      (bind a (- ${V("KerbeYaw")} (.yaw (Transformation|GetActorRotation))))
      (bind ort (Math|Vector|MakeVector :X (* -35.0 (Math|Trig|Cos(Degrees) a)) :Y (* -35.0 (Math|Trig|Sin(Degrees) a)) :Z ${V("KerbeHoehe")}))
      (Transformation|SetRelativeLocationAndRotation :self k :NewLocation ort :NewRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw a))
      ; Grundgröße am Bauteil (35, 12, 6): Breite 0,8..1,6-fach, Höhe 0,8..2-fach
      (Transformation|SetRelativeScale3D :self k :NewScale3D (Math|Vector|MakeVector :X 1.0 :Y (+ 0.8 (* 0.8 f)) :Z (+ 0.8 (* 1.2 f))))
      (if (not ${IST(D("KerbeMID"))})
        (Variables|Default|SetKerbeMID (Rendering|Components|Decal|CreateDynamicMaterialInstance :self k)))
      ; MID-Parameter über die vorhandene Hilfsfunktion (der DSL-Knoten SetScalarParameterValue ist mehrdeutig, Lehre add_hud.mjs)
      (Class|BFLAshUI|SetMaterialScalar :MID ${D("KerbeMID")} :Param "Tiefe" :Value f)
      (Rendering|SetVisibility :self k :bNewVisibility true))))`);

  await writeFn(BASE, "OnRep_KerbeStufe", [], `(fn OnRep_KerbeStufe ()
  ; RepNotify: Setzen auf dem Server ruft es dort selbst auf; Spätbeitritt bekommt die Stufe über die Wiederholung
  (CallFunction|AshKerbeSetzen :Stufe ${V("KerbeStufe")}))`);

  await writeFn(BASE, "ZitternSchritt", [], `(fn ZitternSchritt ()
  ; jeder Rechner, Timer alle 0,02 s: gedämpfte Schwingung des Stamms (Sinus 3 Hz × Abklingen², Amplitude ZitternGrad),
  ; Drehachse waagerecht quer zur Hiebrichtung; nach ZitternDauer wieder gerade und Timer aus
  (bind t (- ${NOW} ${D("ZitternStart")}))
  (bind m ${D("StaticMesh")})
  (if (>= t ${V("ZitternDauer")})
    (Transformation|SetRelativeRotation :self m :NewRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw 0.0))
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "ZitternSchritt")
    (else
      (bind rest (- 1.0 (/ t ${V("ZitternDauer")})))
      (bind w (* (* ${V("ZitternGrad")} (Math|Trig|Sin(Radians) (* t 18.85))) (* rest rest)))
      (bind a (- ${V("KerbeYaw")} (.yaw (Transformation|GetActorRotation))))
      (bind achse (Math|Vector|MakeVector :X (* -1.0 (Math|Trig|Sin(Degrees) a)) :Y (Math|Trig|Cos(Degrees) a) :Z 0.0))
      (Transformation|SetRelativeRotation :self m :NewRotation (Math|Vector|RotatorfromAxisandAngle achse w)))))`);

  await writeFn(BASE, "BlaetterAus", [], `(fn BlaetterAus ()
  ; Blätter 1,5 s nach dem letzten Hieb abstellen (fallende Blätter laufen aus; die Komponente bleibt inaktiv am Baum für den nächsten Hieb)
  (if ${IST(D("BlaetterKomp"))}
    (Components|Activation|Deactivate :self ${D("BlaetterKomp")})))`);

  await writeFn(BASE, "BaumHiebFxSpielen", [], `(fn BaumHiebFxSpielen ()
  ; jeder Rechner (vom Multicast BaumHiebFx): Zittern starten, Blätter an der Kronenmitte (Mitte des oberen Drittels der Modell-Grenzen).
  ; Eine Blätter-Komponente je Baum, am Stamm angehängt (stirbt mit dem Baum): beim ersten Hieb anlegen, danach nur neu starten;
  ; der Timer BlaetterAus beginnt bei jedem Hieb neu -> NS_FallingLeaves (läuft endlos) endet 1,5 s nach dem letzten Hieb (Prüfung 16.10.)
  (Variables|Default|SetZitternStart ${NOW})
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ZitternSchritt" :Time 0.02 :bLooping true)
  (if ${IST(D("BlaetterKomp"))}
    (Components|Activation|Activate :self ${D("BlaetterKomp")} :bReset true)
    (else
      (bind (o e r) (Collision|GetComponentBounds :Component ${D("StaticMesh")}))
      (bind ort (Math|Vector|MakeVector :X (.x o) :Y (.y o) :Z (+ (.z o) (* (.z e) 0.6667))))
      (Variables|Default|SetBlaetterKomp (Niagara|SpawnSystemAttached :SystemTemplate ${V("BlaetterEffekt")} :AttachToComponent ${D("StaticMesh")} :Location ort :LocationType "KeepWorldPosition" :bAutoDestroy false))))
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "BlaetterAus" :Time 1.5 :bLooping false))`);
  await compile(BASE, false);

  // Multicast-Ereignis (Replikation per ash_rpc.mjs --multicast, das kann der DSL nicht) – nur anlegen, wenn es fehlt;
  // der EventGraph wird nie neu geschrieben (enthält Parent:BeginPlay)
  const eg = { refPath: `${BASE}:EventGraph` };
  if (!(await call("find_nodes", { graph: eg, title: "BaumHiebFx" })).filter(n => !/CallFunction/.test(n.refPath)).length) {
    const e = await call("add_event", { blueprint: { refPath: BASE }, event_name: "BaumHiebFx", position: { x: 0, y: 600 } });
    const f = await call("create_node", { graph: eg, type_id: "CallFunction|BaumHiebFxSpielen", pos: { x: 400, y: 600 } });
    await link(e, await info(e), "then", f, await info(f), "execute");
    console.log("ASH-BAUM Ereignis BaumHiebFx angelegt (Multicast: Tools/ash_rpc.mjs … --multicast)");
  }
  await compile(BASE, false);

  await writeFn(BASE, "AshKerbeHieb", [["HitLocation", { refPath: "/Script/CoreUObject.Vector" }], ["Damage", "float"], ["Instigator", { class: "/Script/Engine.Controller" }]], `(fn AshKerbeHieb (HitLocation Damage Instigator)
  ; Server, nach ESRPGs HitTree (Leben = Durability ist schon abgezogen): gefällt -> Kerbe weg (Stumpf); sonst beim ersten Hieb
  ; KerbeYaw = Richtung Schläger -> Stamm (ohne Schläger: Trefferort -> Stamm), KerbeStufe aus dem verlorenen Leben, Zittern + Blätter an alle
  (if (Variables|State|GetDestructed)
    (Variables|Ash|Baum|SetKerbeStufe 0)
    (else
      (if (< ${V("KerbeStufe")} 1)
        (Variables|Default|SetKerbeVon HitLocation)
        (if ${IST("Instigator")}
          (bind p (Pawn|GetControlledPawn :self Instigator))
          (if ${IST("p")}
            (Variables|Default|SetKerbeVon (Transformation|GetActorLocation :self p))))
        (bind d (- (Transformation|GetActorLocation) ${D("KerbeVon")}))
        (Variables|Ash|Baum|SetKerbeYaw (Math|Trig|Atan2(Degrees) (.y d) (.x d))))
      (bind verlust (- 1.0 (/ (Variables|State|GetDurability) (Variables|Settings|GetMaxDurability))))
      (Variables|Ash|Baum|SetKerbeStufe (Math|Integer|Min(Integer) ${V("KerbeStufen")} (Math|Float|Ceil (* verlust ${V("KerbeStufen")}))))
      (CallFunction|BaumHiebFx))))`);
  await compile(BASE, false);

  // HitTree-Override: Parent:HitTree -> AshKerbeHieb (nur umverdrahten, den Graphen nie per DSL schreiben – Parent-Knoten)
  const hg = { refPath: `${BASE}:HitTree` };
  const nodes = [];
  for (const n of await call("find_nodes", { graph: hg, title: "" })) nodes.push([n, await info(n)]);
  if (nodes.find(([, i]) => /AshKerbeHieb/.test(i.type_id ?? ""))) console.log("ASH-BAUM HitTree: AshKerbeHieb schon angehängt");
  else {
    const [entry, ei] = nodes.find(([n]) => /FunctionEntry/.test(n.refPath));
    const [par, pi] = nodes.find(([, i]) => /Parent:HitTree/.test(i.type_id ?? ""));
    const k = await call("create_node", { graph: hg, type_id: "CallFunction|AshKerbeHieb", pos: { x: 500, y: 0 } });
    const ki = await info(k);
    await link(par, pi, "then", k, ki, "execute");
    for (const p of ["HitLocation", "Damage", "Instigator"]) await link(entry, ei, p, k, ki, p);
    console.log("ASH-BAUM HitTree: Parent:HitTree -> AshKerbeHieb");
  }
  await compile(BASE);
  for (const g of ["HitTree", "AshKerbeHieb"]) console.log(await call("read_graph_dsl", { graph: { refPath: `${BASE}:${g}` } }));
}
