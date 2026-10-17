// Bäume fällen (Plan docs/superpowers/plans/2026-10-16-baeume-faellen.md): Logik von BP_AshTree_Base (Kind von ESRPG BP_Tree_Base).
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_baum.mjs <schritt...>   (Editor offen, kein Play)
// Schritte: kerbe (Task 1: Kerbe je Hieb, Zittern, Blätter), fall (Task 2: Knarzen, Fall, Fallschaden, Aufschlag, Krone),
//   zerlegen (Task 3: liegenden Stamm in Stücke hacken, Holz am Boden, Beil-Faktor; Stumpf bleibt),
//   nachwachsen (Task 4: Setzling, dann großer Baum – nur ohne Spieler/Bauteil in der Nähe; Reste verrotten),
//   speicher (Task 5: Fäll-Zustand im Spielstand, Laden/Spätbeitritt legen den Stamm direkt hin).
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
const ITEM_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item.BP_Item_C";
// Haken für Schritt nachwachsen (fall/zerlegen rufen sie, nachwachsen schreibt sie richtig): beim ersten Lauf leer anlegen
async function haken() {
  const g = await graphNames(BASE);
  if (!g.includes("AshNachwachsStart")) await writeFn(BASE, "AshNachwachsStart", [], "(fn AshNachwachsStart ())");
  if (!g.includes("AshResteMarkieren")) await writeFn(BASE, "AshResteMarkieren", [["Ort", { refPath: "/Script/CoreUObject.Vector" }], ["Radius", "float"]], "(fn AshResteMarkieren (Ort Radius))");
  // Task 6 Fix 2: AshFallEnde ruft AshStammLiegend (Schritt liegend schreibt es richtig)
  if (!g.includes("AshStammLiegend")) await writeFn(BASE, "AshStammLiegend", [], "(fn AshStammLiegend ())");
}

if (STEPS.includes("kerbe")) {
  if (!(await graphNames(BASE)).includes("HitTree")) throw new Error("ASH-BAUM: HitTree-Override fehlt – erst baum_setup.py basis");
  await ensureVars(BASE, [
    // Werte (baum_setup.py werte): KerbeStufen 4, KerbeHoehe 60 cm, ZitternGrad 1,5°, ZitternDauer 0,6 s, BlaetterEffekt NS_FallingLeaves
    ["KerbeStufe", "int", { rep: "RepNotify", ...werte }], ["KerbeStufen", "int", werte], ["KerbeYaw", "float", { rep: "Replicated", ...werte }],
    ["KerbeHoehe", "float", werte], ["ZitternGrad", "float", werte], ["ZitternDauer", "float", werte],
    ["BlaetterEffekt", { class: "/Script/Niagara.NiagaraSystem" }, werte],
    ["ZitternStart", "float"], ["KerbeVon", { refPath: "/Script/CoreUObject.Vector" }],
    ["Setzling", "bool", { rep: "RepNotify", ...werte }],   // Schritt nachwachsen; AshKerbeHieb fragt es ab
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
  ; Server, nach ESRPGs HitTree (Leben = Durability ist schon abgezogen): gefällt -> Kerbe voll (sie fällt mit dem Stamm, Task 2);
  ; sonst beim ersten Hieb KerbeYaw = Richtung Schläger -> Stamm (ohne Schläger: Trefferort -> Stamm), KerbeStufe aus dem verlorenen
  ; Leben, Zittern + Blätter an alle. Setzling (Destructed ist noch wahr): gar nichts – sonst stünde die volle Kerbe am Setzling und
  ; bliebe am nachgewachsenen Baum (Abschluss-Review)
  (if ${V("Setzling")}
    (return))
  (if (Variables|State|GetDestructed)
    (Variables|Ash|Baum|SetKerbeStufe ${V("KerbeStufen")})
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

// Lage des Stamms (Task 2 fall, Task 3 zerlegen)
const NOWS = "(GameState|GetServerWorldTimeSeconds :self (Game|GetGameState))";   // Serverzeit: gleicher Fall auf allen Rechnern
const FUSS = `(Math|Transform|TransformLocation (Transformation|GetActorTransform) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z ${V("KerbeHoehe")}))`;
const RICHT = `(Math|Vector|MakeVector :X (Math|Trig|Cos(Degrees) ${V("FallYaw")}) :Y (Math|Trig|Sin(Degrees) ${V("FallYaw")}) :Z 0.0)`;
// Stammrichtung (Welt) bei Winkel w: senkrecht nach oben, um w zur Fallrichtung r gekippt
const ACHSE = (r, w) => `(+ (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (Math|Trig|Cos(Degrees) ${w})) (* ${r} (Math|Trig|Sin(Degrees) ${w})))`;
// Stammlänge in der Welt: lokale Modellgrenzen × Höhen-Skalierung des Baums (Foliage-Bäume sind skaliert, Review 16.10.); der
// Drehpunkt (FUSS) skaliert über die Actor-Transformation schon mit, Breiten/Abstände (FallBreite, 50/150 cm) sind Weltmaße
const SKZ = "(.z (Transformation|GetActorScale3D))";

// ---- Task 2: Knarzen, Fall vom Schläger weg (Hindernis-Abfrage), Fallschaden + Umwerfen, Aufschlag, Krone weg, Beute der Krone.
// Aufbau (Ruling 16.10.): StaticMesh zeigt nach Destructed über ESRPGs OnRep_Destructed -> UpdateTreeMesh den Stumpf (koop-/speicherfest);
// das Bauteil „Stamm“ (baum_setup.py fall_basis) übernimmt beim Fall den Baum (DefaultMesh) und dreht sich um den Stammfuß (Kerbenhöhe).
// Vorher: kerbe (AshKerbeHieb lässt die Kerbe beim Fall stehen), baum_setup.py fall_assets + fall_basis (Stamm, DestructTree-Override).
// Danach: ash_rpc.mjs … BaumAufschlagFx --multicast; baum_setup.py werte; speichern.
if (STEPS.includes("fall")) {
  if (!(await graphNames(BASE)).includes("DestructTree")) throw new Error("ASH-BAUM: DestructTree-Override fehlt – erst baum_setup.py fall_basis");
  const VEC = { refPath: "/Script/CoreUObject.Vector" };
  await ensureVars(BASE, [
    // Werte (baum_setup.py werte): FallDauer 2,4 s, FallSchadenAnteil 0,25, FallBreite 150 cm, UmwerfKraft 600, KnarzTon A_Creak_01_Cue, KroneSlots je Modell,
    // StammRadius/StammMitte (Stammquerschnitt je Modell, für die Kapsel StammKollision)
    ["FallYaw", "float", { rep: "Replicated", ...werte }], ["FallStart", "float", { rep: "RepNotify", ...werte }],
    ["FallWinkel", "float", { rep: "Replicated", ...werte }], ["Liegt", "bool", { rep: "Replicated", ...werte }],
    ["FallDauer", "float", werte], ["FallSchadenAnteil", "float", werte], ["FallBreite", "float", werte], ["UmwerfKraft", "float", werte],
    ["KnarzTon", { class: "/Script/Engine.SoundBase" }, werte], ["StammRadius", "float", werte], ["StammMitte", VEC, werte],
    ["LetzterTreffer", VEC], ["FallVon", { class: "/Script/Engine.Controller" }], ["FallAktuell", "float"]]);
  const blueprint = { refPath: BASE };
  const have = await call("list_variables", { blueprint });
  if (!have.includes("KroneSlots")) {
    await call("add_variable", { blueprint, name: "KroneSlots", type_name: "int", container_type: "array" });
    await call("set_variable_category", { blueprint, variable_name: "KroneSlots", category: "Ash|Baum" });
  }
  if (!have.includes("FallIgnorieren")) await call("add_object_variable", { blueprint, name: "FallIgnorieren", object_class: { refPath: "/Script/Engine.Actor" }, container_type: "array" });
  if (!have.includes("KroneWolke")) await call("add_object_variable", { blueprint, name: "KroneWolke", object_class: { refPath: "/Script/Niagara.NiagaraComponent" }, container_type: "array" });
  await compile(BASE, false);

  const SAMMEL_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Collectable/BP_Collectable_Base.BP_Collectable_Base_C";
  const IS = (a, c) => `(Utilities|ClassIsChildOf :TestClass (Utilities|GetClass ${a}) :ParentClass "${c}")`;

  await writeFn(BASE, "AshTrefferMerken", [["HitLocation", VEC]], `(fn AshTrefferMerken (HitLocation)
  ; vor ESRPGs HitTree (darin fällt der Baum): Trefferort merken – Fallrichtung, wenn kein Schläger-Pawn da ist (z. B. Pfeil ohne Controller)
  (Variables|Default|SetLetzterTreffer HitLocation))`);

  await writeFn(BASE, "AshFallWinkel", [["Richtung", VEC], ["Laenge", "float"], ["Winkel", "float", "out"]], `(fn AshFallWinkel (Richtung Laenge)
  ; Server, vor dem Fall: Hindernis-Abfrage entlang des Fallbogens. Je 2° (Brief: 10° – zu grob, der Stamm steckte bis 7° im Fels)
  ; eine Kugel (40 cm, Kanal Sicht) entlang der Stammachse vom Fuß+150 cm bis zur Spitze; erster Treffer (Fels, Wand, Baum,
  ; Foliage-Baum) -> Endwinkel = Treffer − 3°, sonst 90. Figuren (bekommen Fallschaden), Boden-Gegenstände und Sammel-Pflanzen
  ; halten keinen Baum auf (Objektart-Listen lassen sich im DSL nicht bauen -> Kanal statt Objektarten).
  ; Die Kanal-Abfrage endet am ersten blockierenden Treffer: ist das ein Gegenstand/eine Figur/Pflanze, kommt er in die Ignorier-Liste
  ; und derselbe Winkel wird bis zu 3-mal neu abgefragt (sonst wäre ein Fels hinter einem Holzstück am Boden unsichtbar).
  (bind fuss ${FUSS})
  (Utilities|Array|Clear (Variables|Default|GetFallIgnorieren))
  (for i (range 45)
    (bind w (* (+ i 1) 2.0))
    (bind u ${ACHSE("Richtung", "w")})
    (for k (range 4)
      (bind hits (Collision|MultiSphereTraceByChannel :Start (+ fuss (* u 150.0)) :End (+ fuss (* u Laenge)) :Radius 40.0 :ActorsToIgnore (Variables|Default|GetFallIgnorieren)))
      (for h hits
        (bind (b0 b1 t d hloc ip n inn pm a) (Collision|BreakHitResult h))
        (if (or ${IS("a", "/Script/Engine.Pawn")} (or ${IS("a", ITEM_C)} ${IS("a", SAMMEL_C)}))
          (Utilities|Array|AddUnique (Variables|Default|GetFallIgnorieren) a)
          (else
            (return (Math|Float|Max(Float) 0.0 (- w 3.0))))))))
  (return 90.0))`);

  await writeFn(BASE, "AshStammDrehen", [["Winkel", "float"]], `(fn AshStammDrehen (Winkel)
  ; jeder Rechner: Stamm um den Stammfuß (Kerbenhöhe) um Winkel zur Fallrichtung kippen (Drehachse waagerecht quer zur Fallrichtung,
  ; wie beim Zittern); Lage so, dass der Drehpunkt fest bleibt
  (bind a (- ${V("FallYaw")} (.yaw (Transformation|GetActorRotation))))
  (bind achse (Math|Vector|MakeVector :X (* -1.0 (Math|Trig|Sin(Degrees) a)) :Y (Math|Trig|Cos(Degrees) a) :Z 0.0))
  (bind r (Math|Vector|RotatorfromAxisandAngle achse Winkel))
  (bind p (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z ${V("KerbeHoehe")}))
  (Transformation|SetRelativeLocationAndRotation :self ${D("Stamm")} :NewLocation (- p (Math|Vector|RotateVector p r)) :NewRotation r))`);

  await writeFn(BASE, "BaumAufschlagFxSpielen", [], `(fn BaumAufschlagFxSpielen ()
  ; jeder Rechner (Multicast BaumAufschlagFx): Aufprall-Ton (ESRPG Holz auf Holz, halbe Tonhöhe, laut), Staub an 3 Punkten des Stamms,
  ; Blätterwolke (3 × BlaetterEffekt) an der Krone, nach 1,5 s abgestellt (NS_FallingLeaves läuft sonst endlos)
  (bind (mn mx) (Components|StaticMesh|GetLocalBounds :self ${D("Stamm")}))
  (bind l (* (- (.z mx) ${V("KerbeHoehe")}) ${SKZ}))
  (bind fuss ${FUSS})
  (bind u ${ACHSE(RICHT, V("FallWinkel"))})
  (Audio|PlaySoundatLocation :Sound "/Game/EasySurvivalRPG/Audio/Sounds/Interactions/Attacking/Impacts/WoodToWood/SC_Impact_WoodToWood.SC_Impact_WoodToWood" :Location (+ fuss (* u (* l 0.4))) :VolumeMultiplier 2.0 :PitchMultiplier 0.5)
  (for i (range 3)
    ; Staub bei 0,2 / 0,5 / 0,8 der Stammlänge, Blätter bei 0,6 / 0,75 / 0,9
    (Effects|SpawnEmitteratLocation :EmitterTemplate "/Game/EasySurvivalRPG/Effects/PS_Dust.PS_Dust" :Location (+ fuss (* u (* l (+ 0.2 (* i 0.3))))))
    (Utilities|Array|Add (Variables|Default|GetKroneWolke) (Niagara|SpawnSystematLocation :SystemTemplate ${V("BlaetterEffekt")} :Location (+ fuss (* u (* l (+ 0.6 (* i 0.15))))))))
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "KroneWolkeAus" :Time 1.5 :bLooping false))`);

  await writeFn(BASE, "KroneWolkeAus", [], `(fn KroneWolkeAus ()
  (for c (Variables|Default|GetKroneWolke)
    (if ${IST("c")}
      (Components|Activation|Deactivate :self c)))
  (Utilities|Array|Clear (Variables|Default|GetKroneWolke)))`);
  await compile(BASE, false);

  // Multicast-Ereignis BaumAufschlagFx (Replikation per ash_rpc.mjs --multicast) – nur anlegen, wenn es fehlt
  const eg = { refPath: `${BASE}:EventGraph` };
  if (!(await call("find_nodes", { graph: eg, title: "BaumAufschlagFx" })).filter(n => !/CallFunction/.test(n.refPath)).length) {
    const e = await call("add_event", { blueprint: { refPath: BASE }, event_name: "BaumAufschlagFx", position: { x: 0, y: 900 } });
    const f = await call("create_node", { graph: eg, type_id: "CallFunction|BaumAufschlagFxSpielen", pos: { x: 400, y: 900 } });
    await link(e, await info(e), "then", f, await info(f), "execute");
    console.log("ASH-BAUM Ereignis BaumAufschlagFx angelegt (Multicast: Tools/ash_rpc.mjs … --multicast)");
  }
  await compile(BASE, false);

  // Haken für Schritt zerlegen: beim ersten Lauf leer anlegen (zerlegen schreibt sie richtig; ein erneuter fall-Lauf lässt sie stehen)
  for (const f of ["AshStueckeStart", "AshStammWeg"]) if (!(await graphNames(BASE)).includes(f)) await writeFn(BASE, f, [], `(fn ${f} ())`);
  await haken();
  await writeFn(BASE, "BaumAufschlag", [], `(fn BaumAufschlag ()
  ; Server, wenn der Stamm aufschlägt: Liegt; Figuren im Kasten entlang des liegenden Stamms (Länge = Stamm, Breite FallBreite, 3 m hoch)
  ; je einmal FallSchadenAnteil ihrer Max-Gesundheit (ChangeHealth Prozent: ohne Blocken/Widerstand, Tod-Kette bei 0) und vom Stamm
  ; weg umwerfen (UmwerfKraft, Z 300); Beute der Krone (_DestructTop) über die Krone verteilt; der Fall selbst gibt kein Holz
  ; (ESRPGs _Destruct-Beute entfällt) – Holz kommt aus den Stücken (AshStueckeStart, Schritt zerlegen); Effekte an alle
  (Variables|Ash|Baum|SetLiegt true)
  (bind (mn mx) (Components|StaticMesh|GetLocalBounds :self ${D("Stamm")}))
  (bind l (* (- (.z mx) ${V("KerbeHoehe")}) ${SKZ}))
  (bind fuss ${FUSS})
  (bind r ${RICHT})
  (bind u ${ACHSE("r", V("FallWinkel"))})
  ; Kasten im Stamm-Rahmen gerechnet (Multi-Box-Abfrage nach Objektart nimmt im DSL keine Objektart-Liste an): längs 50 cm..Stammlänge,
  ; quer ± FallBreite/2, senkrecht zur Ebene ± 150 cm – Mittelpunkt der Figur zählt; jede Figur genau einmal (Schleife über alle Figuren)
  (bind seite (Math|Vector|MakeVector :X (* -1.0 (.y r)) :Y (.x r) :Z 0.0))
  (for ch (Actor|GetAllActorsOfClass :ActorClass "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Base.BP_Character_Base_C")
    (bind rel (- (Transformation|GetActorLocation :self ch) fuss))
    (bind laengs (Math|Vector|DotProduct rel u))
    (bind quer (Math|Vector|DotProduct rel seite))
    (bind rest (- rel (+ (* u laengs) (* seite quer))))
    (if (and (and (>= laengs 50.0) (<= laengs l)) (and (<= (Math|Float|Absolute(Float) quer) (* ${V("FallBreite")} 0.5)) (<= (Math|Vector|DotProduct rest rest) 22500.0)))
      (State|ChangeHealth :self ch :Value (* -1.0 ${V("FallSchadenAnteil")}) :Percent true :InstigatedBy (Variables|Default|GetFallVon))
      (bind weg (Math|Vector|Normalize (* seite quer)))
      (Character|LaunchCharacter :self ch :LaunchVelocity (+ (* weg ${V("UmwerfKraft")}) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 300.0)) :bXYOverride true :bZOverride true)))
  (bind krone (+ fuss (* u (* l 0.75))))
  (Interfaces|BPIGameInstance|SaveandLoad|SpawnLootItemsBPI(Message) :self (Game|GetGameInstance) :LootHandle (Variables|Settings|GetDestructTopLootHandle) :Location krone :MinRange 50.0 :MaxRange 300.0 :MinHeight -25.0 :MaxHeight 25.0)
  ; Äste der Krone verrotten nach der Baum-Regel (Schritt nachwachsen)
  (CallFunction|AshResteMarkieren :Ort krone :Radius 500.0)
  (CallFunction|AshStueckeStart)
  (CallFunction|BaumAufschlagFx))`);

  await writeFn(BASE, "AshFallEnde", [], `(fn AshFallEnde ()
  ; jeder Rechner am Ende der Fall-Drehung (auch Endlage bei Laden/Spätbeitritt): Krone ausblenden (Kronen-Slots des Stamms -> M_AshUnsichtbar,
  ; bei astlosem Stamm alle Plätze) + astloser Stamm (AshStammLiegend, StammLog); lokal statt im Multicast,
  ; damit Spätbeitritt/Laden die Krone auch weg hat), Kollision nur entlang des Stamms (Task 3 hackt ihn); Server: Aufschlag einmal;
  ; ganz zerlegt (Spätbeitritt) -> Stamm gleich wieder weg
  (for i ${V("KroneSlots")}
    (Rendering|Material|SetMaterial :self ${D("Stamm")} :ElementIndex i :Material "/Game/Ash/Items/Resources/Baum/M_AshUnsichtbar.M_AshUnsichtbar"))
  (CallFunction|AshStammLiegend)
  ; Kollision = Kapsel StammKollision (Kind von Stamm) vom Stammfuß bis zur Spitze, Mitte/Halbmesser des Stammquerschnitts rechnet
  ; baum_setup.py werte (StammMitte, StammRadius). Die Modell-Kollision des Stamms bleibt aus: ihre Ast-/Kronen-Hüllen wären nach dem
  ; Ausblenden der Krone eine unsichtbare Wand (Abschluss-Review)
  (bind (mn mx) (Components|StaticMesh|GetLocalBounds :self ${D("Stamm")}))
  (bind hl (* 0.5 (- (.z mx) ${V("KerbeHoehe")})))
  (bind k ${D("StammKollision")})
  (Components|Capsule|SetCapsuleSize :self k :InRadius ${V("StammRadius")} :InHalfHeight (Math|Float|Max(Float) hl ${V("StammRadius")}))
  (Transformation|SetRelativeLocation :self k :NewLocation (Math|Vector|MakeVector :X (.x ${V("StammMitte")}) :Y (.y ${V("StammMitte")}) :Z (+ ${V("KerbeHoehe")} hl)))
  (Collision|SetCollisionProfileName :self k :InCollisionProfileName "BlockAllDynamic")
  (if (and (Networking|HasAuthority) (not ${V("Liegt")}))
    (CallFunction|BaumAufschlag))
  (CallFunction|AshStammWeg))`);

  await writeFn(BASE, "FallSchritt", [], `(fn FallSchritt ()
  ; jeder Rechner, Takt 0,016 s: Winkel aus der Serverzeit – vor FallStart 0 (Knarz-Vorlauf), dann FallWinkel × (t/FallDauer)²
  ; (beschleunigt wie ein echter Fall), danach 0,25 s Nachfedern (2° hoch und zurück), dann Ende
  (bind t (- ${NOWS} ${V("FallStart")}))
  (bind dauer ${V("FallDauer")})
  (Variables|Default|SetFallAktuell ${V("FallWinkel")})
  (if (< t 0.0)
    (Variables|Default|SetFallAktuell 0.0)
    (else
      (if (< t dauer)
        (Variables|Default|SetFallAktuell (* ${V("FallWinkel")} (* (/ t dauer) (/ t dauer))))
        (else
          (if (< t (+ dauer 0.25))
            (Variables|Default|SetFallAktuell (- ${V("FallWinkel")} (* 2.0 (Math|Trig|Sin(Radians) (* 12.566 (- t dauer)))))))))))
  (CallFunction|AshStammDrehen :Winkel (Variables|Default|GetFallAktuell))
  (if (>= t (+ dauer 0.25))
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "FallSchritt")
    (CallFunction|AshFallEnde)))`);

  await writeFn(BASE, "OnRep_FallStart", [], `(fn OnRep_FallStart ()
  ; jeder Rechner (Server ruft es beim Setzen selbst; Spätbeitritt bekommt es über die Wiederholung): Stamm übernimmt den Baum
  ; (StaticMesh wird über ESRPGs OnRep_Destructed zum Stumpf), Zittern aus, Kerbe + Blätter wandern an den Stamm, Knarzen nur vor
  ; dem Fall-Beginn (nicht beim Spätbeitritt), Fall-Takt starten.
  ; Liegt schon (Spätbeitritt nach dem Aufschlag: alle Werte kommen in einem Paket, RepNotifies danach; Laden: LoadData_BPI setzt Liegt vor
  ; FallStart) -> Endlage sofort, kein Abspielen, keine Serverzeit nötig (FallStart vom alten Spiel gilt nach dem Laden nicht)
  (if (<= ${V("FallStart")} 0.0)
    (return))
  (bind s ${D("Stamm")})
  (Components|StaticMesh|SetStaticMesh :self s :NewMesh (Variables|Settings|GetDefaultMesh))
  (Rendering|SetVisibility :self s :bNewVisibility true)
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "ZitternSchritt")
  (Transformation|SetRelativeRotation :self ${D("StaticMesh")} :NewRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw 0.0))
  (Transformation|AttachComponentToComponent :self ${D("Kerbe")} :Parent s :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld")
  (if ${IST(D("BlaetterKomp"))}
    (Transformation|AttachComponentToComponent :self ${D("BlaetterKomp")} :Parent s :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld"))
  (if ${V("Liegt")}
    (CallFunction|AshStammDrehen :Winkel ${V("FallWinkel")})
    (CallFunction|AshFallEnde)
    (return))
  (if (< (- ${NOWS} ${V("FallStart")}) 0.0)
    (Audio|PlaySoundatLocation :Sound ${V("KnarzTon")} :Location (+ (Transformation|GetActorLocation) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 300.0)) :AttenuationSettings "/Game/EasySurvivalRPG/Audio/Attenuations/SA_Attenuation_Default.SA_Attenuation_Default"))
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "FallSchritt" :Time 0.016 :bLooping true)
  (CallFunction|FallSchritt))`);
  await compile(BASE, false);

  await writeFn(BASE, "DestructTree", [], `(fn DestructTree (Instigator)
  ; Server (ESRPG HitTree ruft es beim letzten Hieb). Ersetzt ESRPGs Sofort-Ende (kein Parent-Aufruf): statt sofort Stumpf + Beute am
  ; stehenden Baum fällt der Stamm. Behalten aus ESRPG: Destructed (RepNotify -> Stumpf auf allen Rechnern, Speichern/Respawn),
  ; Verteiler OnTreeDestructed, PlayerDestructTree_BPI (Erfahrung/Aufgaben), DestructEffects (Ton, Treffer-Decals weg); CheckRespawn
  ; ruft AshNachwachsStart (Schritt nachwachsen: Setzling nach SetzlingAnteil der RespawnTime, Verrott-Takt).
  ; Weggelassen: die zwei SpawnLootItems am stehenden Baum – Kronen-/Stammbeute kommt in BaumAufschlag an den liegenden Baum.
  (if (Variables|State|GetDestructed)
    (return))
  ; Fallrichtung = vom Schläger (Pawn des Instigators) zum Stamm, ohne Pawn vom letzten Trefferort
  (if ${IST("Instigator")}
    (bind p (Pawn|GetControlledPawn :self Instigator))
    (if ${IST("p")}
      (Variables|Default|SetLetzterTreffer (Transformation|GetActorLocation :self p))))
  (bind d (- (Transformation|GetActorLocation) ${D("LetzterTreffer")}))
  (Variables|Ash|Baum|SetFallYaw (Math|Trig|Atan2(Degrees) (.y d) (.x d)))
  ; Stammlänge aus dem noch stehenden Modell (StaticMesh zeigt bis Destructed das DefaultMesh), mal Höhen-Skalierung
  (bind (mn mx) (Components|StaticMesh|GetLocalBounds :self ${D("StaticMesh")}))
  (Variables|Ash|Baum|SetFallWinkel (CallFunction|AshFallWinkel :Richtung ${RICHT} :Laenge (* (- (.z mx) ${V("KerbeHoehe")}) ${SKZ})))
  (Variables|Default|SetFallVon Instigator)
  ; 0,8 s Knarz-Vorlauf; RepNotify -> OnRep_FallStart (hier und auf allen Clients)
  (Variables|Ash|Baum|SetFallStart (+ ${NOWS} 0.8))
  (Variables|State|SetDestructed true)
  (Default|CallOnTreeDestructed :Tree self :Instigator Instigator)
  (Interfaces|BPIPlayer|WorldEvents|PlayerDestructTreeBPI(Message) :self Instigator :Tree self)
  (CallFunction|AshNachwachsStart)
  (CallFunction|DestructEffects(Multicast)))`);
  await compile(BASE, false);

  // HitTree: Eintrag -> AshTrefferMerken -> Parent:HitTree (Trefferort vor dem Fall merken); nur umverdrahten
  const hg = { refPath: `${BASE}:HitTree` };
  const nodes = [];
  for (const n of await call("find_nodes", { graph: hg, title: "" })) nodes.push([n, await info(n)]);
  if (nodes.find(([, i]) => /AshTrefferMerken/.test(i.type_id ?? ""))) console.log("ASH-BAUM HitTree: AshTrefferMerken schon davor");
  else {
    const [entry, ei] = nodes.find(([n]) => /FunctionEntry/.test(n.refPath));
    const [par, pi] = nodes.find(([, i]) => /Parent:HitTree/.test(i.type_id ?? ""));
    const m = await call("create_node", { graph: hg, type_id: "CallFunction|AshTrefferMerken", pos: { x: 200, y: -200 } });
    const mi = await info(m);
    await link(entry, ei, "then", m, mi, "execute");
    await link(m, mi, "then", par, pi, "execute");
    await link(entry, ei, "HitLocation", m, mi, "HitLocation");
    console.log("ASH-BAUM HitTree: Eintrag -> AshTrefferMerken -> Parent:HitTree");
  }
  await compile(BASE);
  for (const g of ["HitTree", "DestructTree"]) console.log(await call("read_graph_dsl", { graph: { refPath: `${BASE}:${g}` } }));
}

// ---- Task 3: liegenden Stamm zerlegen. Treffer kommen über ESRPGs HitTree auch am gefällten Baum an (DamageTaken hat keine Sperre für
// Destructed); ESRPGs Schlag-Strahl (TraceDealDamage: dünner Kasten ab Kapselmitte Richtung Blickpunkt, zählt nur bis Nahkampf-
// Reichweite) trifft den liegenden Stamm, sobald er Kollision hat (AshFallEnde) und der Spieler davor steht und hinschaut.
// HitTree: … -> AshKerbeHieb -> AshStammHieb (Schaden aufs Stück, Beute an der Stückmitte); FullyDestructTree ohne Inhalt (Stumpf bleibt).
// Vorher: baum_setup.py zerlegen_basis (FullyDestructTree-Override), Schritt fall (Haken AshStueckeStart/AshStammWeg).
// Danach: baum_setup.py werte (Stuecke 2/3/4 nach Größe, StueckHaltbarkeit 40, GrundHolzschaden = Steinbeil, StueckLootHandle je Baum); speichern.
if (STEPS.includes("zerlegen")) {
  if (!(await graphNames(BASE)).includes("FullyDestructTree")) throw new Error("ASH-BAUM: FullyDestructTree-Override fehlt – erst baum_setup.py zerlegen_basis");
  await ensureVars(BASE, [
    // Werte (baum_setup.py werte): Stuecke 2/3/4 (jung/mittel/groß), StueckHaltbarkeit 40, GrundHolzschaden (Holzschaden Steinbeil), StueckLootHandle
    ["Stuecke", "int", werte], ["RestStuecke", "int", { rep: "RepNotify", ...werte }], ["StueckHaltbarkeit", "float", werte],
    ["StueckLootHandle", { refPath: "/Script/Engine.DataTableRowHandle" }, werte], ["GrundHolzschaden", "float", werte],
    ["StueckLeben", "float"], ["LetzterFaktor", "float"]]);
  await haken();
  await compile(BASE, false);
  const LOOT = (h, ort) => `(Interfaces|BPIGameInstance|SaveandLoad|SpawnLootItemsBPI(Message) :self (Game|GetGameInstance) :LootHandle ${h} :Location ${ort} :MinRange 30.0 :MaxRange 80.0 :MinHeight 0.0 :MaxHeight 50.0)`;

  await writeFn(BASE, "AshStammWeg", [], `(fn AshStammWeg ()
  ; jeder Rechner (OnRep_RestStuecke, AshFallEnde für Spätbeitritt): liegt der Stamm und ist er ganz zerlegt -> Stamm samt Kerbe/Blättern
  ; unsichtbar, ohne Kollision (auch die Kapsel StammKollision); der Stumpf (StaticMesh) bleibt, Liegt bleibt wahr bis zum Nachwachsen
  (if (and ${V("Liegt")} (< ${V("RestStuecke")} 1))
    (Rendering|SetVisibility :self ${D("Stamm")} :bNewVisibility false :bPropagateToChildren true)
    (Collision|SetCollisionProfileName :self ${D("Stamm")} :InCollisionProfileName "NoCollision")
    (Collision|SetCollisionProfileName :self ${D("StammKollision")} :InCollisionProfileName "NoCollision")))`);

  await writeFn(BASE, "OnRep_RestStuecke", [], `(fn OnRep_RestStuecke ()
  (CallFunction|AshStammWeg))`);

  await writeFn(BASE, "AshStueckeStart", [], `(fn AshStueckeStart ()
  ; Server beim Aufschlag (BaumAufschlag): Stückzahl und Haltbarkeit des ersten Stücks
  (Variables|Default|SetStueckLeben ${V("StueckHaltbarkeit")})
  (Variables|Ash|Baum|SetRestStuecke ${V("Stuecke")}))`);

  await writeFn(BASE, "AshStammHieb", [["HitLocation", { refPath: "/Script/CoreUObject.Vector" }], ["Damage", "float"], ["Instigator", { class: "/Script/Engine.Controller" }]], `(fn AshStammHieb (HitLocation Damage Instigator)
  ; Server, nach ESRPGs HitTree: liegt der Stamm und sind Stücke übrig, geht der Holzschaden (schon der des Beils) aufs aktuelle Stück.
  ; Stück fertig (oberstes zuerst, Stamm in Stuecke gleiche Abschnitte): Beute StueckLootHandle an der Stückmitte, mit Wahrscheinlichkeit
  ; Faktor − 1 ein zweites Mal (Faktor = Schaden / GrundHolzschaden, auf 1..2 begrenzt: Steinbeil ~1, Stahlbeil 2); Überschuss verfällt.
  ; Letztes Stück -> RestStuecke 0 -> OnRep -> Stamm weg
  (if (or (not ${V("Liegt")}) (< ${V("RestStuecke")} 1))
    (return))
  (Variables|Default|SetLetzterFaktor (Math|Float|Max(Float) 1.0 (Math|Float|Min(Float) 2.0 (/ Damage (Math|Float|Max(Float) 1.0 ${V("GrundHolzschaden")})))))
  ; Späne + Hieb-Decal wie am stehenden Baum (ESRPGs DamageTaken spielt HitEffects nur vor dem Fall); den Ton spielt ESRPG je Oberfläche
  (if ${IST("Instigator")}
    (bind p (Pawn|GetControlledPawn :self Instigator))
    (if ${IST("p")}
      (CallFunction|HitEffects(Multicast) :HitLocation HitLocation :Rotation (Transformation|GetActorRotation :self p))))
  (Variables|Default|SetStueckLeben (- ${D("StueckLeben")} Damage))
  (if (> ${D("StueckLeben")} 0.0)
    (return))
  (bind r ${V("RestStuecke")})
  (bind (mn mx) (Components|StaticMesh|GetLocalBounds :self ${D("Stamm")}))
  (bind l (* (- (.z mx) ${V("KerbeHoehe")}) ${SKZ}))
  ; Mitte des Abschnitts r (1 = unterster) entlang des liegenden Stamms, 50 cm darüber
  (bind ort (+ (+ ${FUSS} (* ${ACHSE(RICHT, V("FallWinkel"))} (* l (/ (- r 0.5) ${V("Stuecke")})))) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 50.0)))
  ${LOOT(V("StueckLootHandle"), "ort")}
  (if (< (Math|Random|RandomFloat) (- ${D("LetzterFaktor")} 1.0))
    ${LOOT(V("StueckLootHandle"), "ort")})
  ; Holz verrottet nach der Baum-Regel (Schritt nachwachsen)
  (CallFunction|AshResteMarkieren :Ort ort :Radius 300.0)
  (Variables|Default|SetStueckLeben ${V("StueckHaltbarkeit")})
  (Variables|Ash|Baum|SetRestStuecke (- r 1)))`);

  await writeFn(BASE, "FullyDestructTree", [], `(fn FullyDestructTree (Instigator)
  ; Stumpf bleibt immer (Spec F8): ESRPG würde hier den Stumpf entfernen und bei Bäumen ohne Foliage-Herkunft den Actor samt liegendem
  ; Stamm zerstören (Treffer am Stumpf, Ausgraben über TryToDig_BPI). Kein Parent-Aufruf, kein Inhalt.
  )`);
  await compile(BASE, false);

  // HitTree: … Parent:HitTree -> AshKerbeHieb -> AshStammHieb; nur umverdrahten
  const hg = { refPath: `${BASE}:HitTree` };
  const nodes = [];
  for (const n of await call("find_nodes", { graph: hg, title: "" })) nodes.push([n, await info(n)]);
  if (nodes.find(([, i]) => /AshStammHieb/.test(i.type_id ?? ""))) console.log("ASH-BAUM HitTree: AshStammHieb schon angehängt");
  else {
    const [entry, ei] = nodes.find(([n]) => /FunctionEntry/.test(n.refPath));
    const [kh, khi] = nodes.find(([, i]) => /AshKerbeHieb/.test(i.type_id ?? ""));
    const z = await call("create_node", { graph: hg, type_id: "CallFunction|AshStammHieb", pos: { x: 800, y: 0 } });
    const zi = await info(z);
    await link(kh, khi, "then", z, zi, "execute");
    for (const p of ["HitLocation", "Damage", "Instigator"]) await link(entry, ei, p, z, zi, p);
    console.log("ASH-BAUM HitTree: AshKerbeHieb -> AshStammHieb");
  }
  await compile(BASE);
  for (const g of ["HitTree", "AshStammHieb", "FullyDestructTree"]) console.log(await call("read_graph_dsl", { graph: { refPath: `${BASE}:${g}` } }));
}

// ---- Task 4: Nachwachsen und Verrotten. Zeitgeber ist ESRPGs CheckRespawn (Timer -> RespawnTree, Ziel per Prüfung belegt):
// AshNachwachsStart (aus DestructTree) stellt ihn auf SetzlingAnteil × RespawnTime; RespawnTree (überschrieben, ohne Parent) zeigt erst
// den Setzling und stellt den Timer auf den Rest der Zeit, dann wächst der große Baum. Beide Stufen nur ohne Spieler im NachwachsAbstand
// und ohne Bauteil (BP_Building_BaseObject) im BauAbstand, sonst Neuversuch nach PruefTakt. Verrotten: Server-Takt alle PruefTakt s.
// Vorher: baum_setup.py nachwachsen_basis (Overrides RespawnTree, UpdateTreeMesh), Schritte fall + zerlegen (rufen die Haken).
// Danach: baum_setup.py werte (SetzlingAnteil 0,5, NachwachsAbstand 6000, BauAbstand 800, VerrottReste 1800, VerrottStamm 3600,
// PruefTakt 30); speichern.
if (STEPS.includes("nachwachsen")) {
  const g0 = await graphNames(BASE);
  for (const f of ["RespawnTree", "UpdateTreeMesh"]) if (!g0.includes(f)) throw new Error(`ASH-BAUM: ${f}-Override fehlt – erst baum_setup.py nachwachsen_basis`);
  await haken();
  await ensureVars(BASE, [
    ["SetzlingAnteil", "float", werte], ["SetzlingMesh", { class: "/Script/Engine.StaticMesh" }, werte], ["NachwachsAbstand", "float", werte],
    ["BauAbstand", "float", werte], ["VerrottReste", "float", werte], ["VerrottStamm", "float", werte], ["PruefTakt", "float", werte],
    ["ResteAlter", "float", werte], ["Setzling", "bool", { rep: "RepNotify", ...werte }]]);
  if (!(await call("list_variables", { blueprint: { refPath: BASE } })).includes("ResteGegenstaende"))
    await call("add_object_variable", { blueprint: { refPath: BASE }, name: "ResteGegenstaende", object_class: { refPath: "/Script/Engine.Actor" }, container_type: "array" });
  // Einstellwerte auch je gesetztem Baum änderbar (und in der Prüfung an der Play-Kopie setzbar)
  for (const n of ["SetzlingAnteil", "SetzlingMesh", "NachwachsAbstand", "BauAbstand", "VerrottReste", "VerrottStamm", "PruefTakt"])
    await call("set_variable_instance_editable", { blueprint: { refPath: BASE }, variable_name: n, instance_editable: true });
  await compile(BASE, false);
  const PLAYER_C = "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player.BP_Character_Player_C";
  const BAU_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Base/BP_Building_BaseObject.BP_Building_BaseObject_C";
  const NAH = (cls, abstand) => `(for a (Actor|GetAllActorsOfClass :ActorClass "${cls}")
    (if (<= (Transformation|GetDistanceTo :self a :OtherActor self) ${V(abstand)})
      (return true)))
  (return false)`;

  await writeFn(BASE, "AshSpielerNah", [["Nah", "bool", "out"]], `(fn AshSpielerNah ()
  ; Server: Spieler im NachwachsAbstand (Spielernähe-Regel wie bei Gegnern)?
  ${NAH(PLAYER_C, "NachwachsAbstand")})`);
  await writeFn(BASE, "AshBauNah", [["Nah", "bool", "out"]], `(fn AshBauNah ()
  ; Server: Bauteil im BauAbstand? (ESRPG prüft beim Nachwachsen nur 500 cm; Chaos-Trümmer zerstörter Bauteile zählen nicht)
  ${NAH(BAU_C, "BauAbstand")})`);

  await writeFn(BASE, "AshResteMarkieren", [], `(fn AshResteMarkieren (Ort Radius)
  ; Server, direkt nach einem Beute-Wurf (SpawnLootItems gibt die Gegenstände nicht zurück): eben erzeugte BP_Item (jünger als 0,1 s)
  ; im Umkreis Radius kommen in ResteGegenstaende (statt Tag: Tags fremder Actors setzt der DSL nicht). Ihr eigener Verschwinde-Timer
  ; (DestroyItem nach DestroyTime 300 s, in BeginPlay gestellt – DestroyTime danach zu ändern wirkt nicht) wird abgestellt, sie
  ; verrotten nach der Baum-Regel (AshRestTakt). Frische Reste: ResteAlter beginnt neu.
  ; ponytail: Liste geht beim Laden verloren -> alte Reste verrotten dann nicht mehr; Upgrade: Liste im Speicherstand
  (Variables|Ash|Baum|SetResteAlter 0.0)
  (for it (Actor|GetAllActorsOfClass :ActorClass "${ITEM_C}")
    (if (and (< (Actor|GetGameTimeSinceCreation :self it) 0.1) (<= (Math|Vector|VectorLength (- (Transformation|GetActorLocation :self it) Ort)) Radius))
      (Utilities|Time|ClearTimerbyFunctionName :Object it :FunctionName "DestroyItem")
      (Utilities|Array|AddUnique (Variables|Default|GetResteGegenstaende) it))))`);

  await writeFn(BASE, "AshResteWeg", [], `(fn AshResteWeg ()
  ; Server: alle Gegenstände aus ResteGegenstaende zerstören (aufgehobene sind schon weg), Liste leeren
  (for it (Variables|Default|GetResteGegenstaende)
    (if ${IST("it")}
      (Actor|DestroyActor :self it)))
  (Utilities|Array|Clear (Variables|Default|GetResteGegenstaende)))`);

  await writeFn(BASE, "AshRestTakt", [], `(fn AshRestTakt ()
  ; Server, alle PruefTakt s (AshNachwachsStart): ohne Spieler im NachwachsAbstand altern die Reste. Ab VerrottReste verschwinden die
  ; Gegenstände aus ResteGegenstaende, ab VerrottStamm der angefangene Stamm (RestStuecke 0 ->
  ; OnRep_RestStuecke -> AshStammWeg, Stumpf bleibt). Stamm weg und Gegenstände verrottet -> Takt aus
  (if (not (CallFunction|AshSpielerNah))
    (Variables|Ash|Baum|SetResteAlter (+ ${V("ResteAlter")} ${V("PruefTakt")})))
  (if (>= ${V("ResteAlter")} ${V("VerrottReste")})
    (CallFunction|AshResteWeg))
  (if (and (>= ${V("ResteAlter")} ${V("VerrottStamm")}) (> ${V("RestStuecke")} 0))
    (Variables|Ash|Baum|SetRestStuecke 0))
  (if (and (< ${V("RestStuecke")} 1) (>= ${V("ResteAlter")} ${V("VerrottReste")}))
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "AshRestTakt")))`);

  await writeFn(BASE, "AshNachwachsStart", [], `(fn AshNachwachsStart ()
  ; Server, beim Fall (DestructTree): Setzling nach SetzlingAnteil × RespawnTime über ESRPGs CheckRespawn (Timer -> RespawnTree),
  ; mindestens PruefTakt (CheckRespawn mit 0 stellt keinen Timer – SetzlingAnteil 0 ließe sonst nie etwas nachwachsen); Verrott-Takt starten
  (Variables|Ash|Baum|SetResteAlter 0.0)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshRestTakt" :Time ${V("PruefTakt")} :bLooping true)
  (Tree|CheckRespawn :RespawnTime (Math|Float|Max(Float) ${V("PruefTakt")} (* (Variables|Settings|GetRespawnTime) ${V("SetzlingAnteil")}))))`);

  await writeFn(BASE, "AshPruefRespawnTime", [["Wert", "float"]], `(fn AshPruefRespawnTime (Wert)
  ; NUR für Prüfskripte (check_gasp_bewegung.py baum_nachwachsen_bew): ESRPGs RespawnTime ist an Instanzen nicht setzbar
  (Variables|Settings|SetRespawnTime Wert))`);

  await writeFn(BASE, "AshStammZurueck", [], `(fn AshStammZurueck ()
  ; jeder Rechner, wenn der Setzling erscheint: Stamm wie vor dem Fall – Fall-Takt aus, Kerbe zurück ans StaticMesh (Lage/Größe stellt
  ; AshKerbeSetzen beim nächsten Hieb), Blätter-Komponente weg (BaumHiebFxSpielen legt beim nächsten Hieb eine neue an; Umhängen würde
  ; ihre Lage verzerren), Kronen-Materialien zurück, Stamm gerade, unsichtbar, ohne Kollision
  (bind s ${D("Stamm")})
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "FallSchritt")
  (Transformation|AttachComponentToComponent :self ${D("Kerbe")} :Parent ${D("StaticMesh")} :LocationRule "KeepRelative" :RotationRule "KeepRelative" :ScaleRule "KeepRelative")
  (Rendering|SetVisibility :self ${D("Kerbe")} :bNewVisibility false)
  (if ${IST(D("BlaetterKomp"))}
    (Components|DestroyComponent :self ${D("BlaetterKomp")})
    (Variables|Default|SetBlaetterKomp))
  (for i ${V("KroneSlots")}
    (Rendering|Material|SetMaterial :self s :ElementIndex i :Material (StaticMesh|GetMaterial :self (Variables|Settings|GetDefaultMesh) :MaterialIndex i)))
  (Transformation|SetRelativeLocationAndRotation :self s :NewLocation (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 0.0) :NewRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw 0.0))
  (Rendering|SetVisibility :self s :bNewVisibility false :bPropagateToChildren true)
  (Collision|SetCollisionProfileName :self s :InCollisionProfileName "NoCollision")
  (Collision|SetCollisionProfileName :self ${D("StammKollision")} :InCollisionProfileName "NoCollision"))`);

  await writeFn(BASE, "UpdateTreeMesh", [], `(fn UpdateTreeMesh ()
  ; jeder Rechner (ESRPG ruft es aus OnRep_Destructed/OnRep_FullyDestructed, wir aus OnRep_Setzling). Ersetzt ESRPGs Auswahl (kein
  ; Parent) um den Setzling: ganz zerstört -> kein Modell; Setzling -> SetzlingMesh (ohne eigenes Modell DefaultMesh mit Maßstab 0,15);
  ; sonst Destructed ? CuttedMesh (Stumpf) : DefaultMesh
  (bind m ${D("StaticMesh")})
  (Transformation|SetRelativeScale3D :self m :NewScale3D (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0))
  (if (Variables|State|GetFullyDestructed)
    (Components|StaticMesh|SetStaticMesh :self m)
    (return))
  (if ${V("Setzling")}
    (if ${IST(V("SetzlingMesh"))}
      (Components|StaticMesh|SetStaticMesh :self m :NewMesh ${V("SetzlingMesh")})
      (else
        (Components|StaticMesh|SetStaticMesh :self m :NewMesh (Variables|Settings|GetDefaultMesh))
        (Transformation|SetRelativeScale3D :self m :NewScale3D (Math|Vector|MakeVector :X 0.15 :Y 0.15 :Z 0.15))))
    (return))
  (if (Variables|State|GetDestructed)
    (Components|StaticMesh|SetStaticMesh :self m :NewMesh (Variables|Settings|GetCuttedMesh))
    (else
      (Components|StaticMesh|SetStaticMesh :self m :NewMesh (Variables|Settings|GetDefaultMesh)))))`);

  await writeFn(BASE, "OnRep_Setzling", [], `(fn OnRep_Setzling ()
  ; jeder Rechner (Server ruft es beim Setzen selbst, Spätbeitritt über die Wiederholung): Modell wählen; Setzling erscheint -> Stamm zurück
  (Tree|UpdateTreeMesh)
  (if ${V("Setzling")}
    (CallFunction|AshStammZurueck)))`);

  await writeFn(BASE, "RespawnTree", [], `(fn RespawnTree ()
  ; Server, vom ESRPG-Timer aus CheckRespawn. Ersetzt ESRPGs RespawnTree (kein Parent: dessen Bauteil-Abfrage nimmt nur 500 cm, und der
  ; liegende Stamm bliebe liegen). Spieler im NachwachsAbstand oder Bauteil im BauAbstand -> in PruefTakt s neu versuchen.
  (if (or (CallFunction|AshSpielerNah) (CallFunction|AshBauNah))
    (Tree|CheckRespawn :RespawnTime ${V("PruefTakt")})
    (return))
  (if (not ${V("Setzling")})
    ; Stufe 1: Setzling (OnRep_Setzling: Stumpf aus, Setzling-Modell, liegender Stamm weg), eigene Fäll-Werte zurück, Timer auf den Rest
    (Variables|Ash|Baum|SetSetzling true)
    (Variables|Ash|Baum|SetKerbeStufe 0)
    (Variables|Ash|Baum|SetLiegt false)
    (Variables|Ash|Baum|SetFallStart 0.0)
    (Variables|Ash|Baum|SetRestStuecke 0)
    ; Reste verrotten spätestens jetzt (kein Spieler in der Nähe): ihr eigener Verschwinde-Timer ist aus, und Foliage-Bäume zerstören in
    ; Stufe 2 den Actor samt Liste und Takt – nichts Verfolgtes darf den Baum überleben (Review Task 4)
    (CallFunction|AshResteWeg)
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "AshRestTakt")
    ; Rest der Zeit, mindestens PruefTakt (SetzlingAnteil 1 ließe den Setzling sonst für immer stehen)
    (Tree|CheckRespawn :RespawnTime (Math|Float|Max(Float) ${V("PruefTakt")} (* (Variables|Settings|GetRespawnTime) (- 1.0 ${V("SetzlingAnteil")}))))
    (return))
  ; Stufe 2: großer Baum wie bei ESRPG – Destructed/FullyDestructed aus (OnRep -> UpdateTreeMesh), volles Leben (Stumpf-Treffer trieben
  ; es ins Negative), Foliage-Baum zurück in die Instanz (ReturnTreeToInstance: AddTreeInstance + DestroyActor)
  (Variables|Ash|Baum|SetSetzling false)
  (Variables|Ash|Baum|SetKerbeStufe 0)
  (Variables|State|SetDestructed false)
  (Variables|State|SetFullyDestructed false)
  (Variables|State|SetDurability (Variables|Settings|GetMaxDurability))
  (if (Variables|State|GetSpawnedfromInstance)
    (CallFunction|ReturnTreetoInstance)))`);
  await compile(BASE);
  for (const g of ["RespawnTree", "UpdateTreeMesh", "AshRestTakt", "DestructTree"]) console.log(await call("read_graph_dsl", { graph: { refPath: `${BASE}:${g}` } }));
}

// ---- Task 5: Speichern/Laden. ESRPG speichert vom Baum nur Durability/Destructed/Respawn-Restzeit (STR_SaveData_Tree) und als Text im
// Aktor-Datensatz FullyDestructed/SpawnedFromInstance (GetFormattedVariables_BPI, Einträge „Name_/_Wert“, Helfer BP_SaveLibrary wie
// BP_SpawnPoint). Der Fäll-Zustand kommt als weitere Text-Einträge dazu. Beide Overrides ersetzen ESRPG ganz (add_function_override legt
// bei Schnittstellen-Funktionen keinen Parent-Aufruf an, der DSL kann keinen anlegen) – ESRPGs Inhalt ist nachgebaut.
// Spätbeitritt: OnRep_FallStart (Schritt fall) legt den Stamm direkt hin, wenn Liegt schon wahr ist.
// Nicht gespeichert: ResteGegenstaende (geladene BP_Item stellen in BeginPlay wieder ihren eigenen Verschwinde-Timer, 300 s).
// Vorher: baum_setup.py speicher_basis, Schritt fall. Danach: speichern.
if (STEPS.includes("speicher")) {
  const g0 = await graphNames(BASE);
  for (const f of ["GetFormattedVariables_BPI", "LoadData_BPI"]) if (!g0.includes(f)) throw new Error(`ASH-BAUM: ${f}-Override fehlt – erst baum_setup.py speicher_basis`);
  const SL = "SaveLibrary|Conversions";
  const FMT = (art, n, wert) => `(${SL}|${art}|Format${art}VariableToString "${n}" ${wert})`;
  const LIES = (art, n) => `(${SL}|${art}|GetFormattedVariable${art}Value fv "${n}")`;

  // Liste als Variable (MakeArray nimmt im DSL nur ein Element)
  if (!(await call("list_variables", { blueprint: { refPath: BASE } })).includes("SpeicherTexte"))
    await call("add_variable", { blueprint: { refPath: BASE }, name: "SpeicherTexte", type_name: "string", container_type: "array" });
  await compile(BASE, false);
  const L = D("SpeicherTexte");
  const ADD = (art, n, wert) => `(Utilities|Array|Add ${L} ${FMT(art, n, wert)})`;
  await writeFn(BASE, "GetFormattedVariables_BPI", [], `(fn GetFormattedVariables_BPI ()
  ; ESRPGs SaveData_BPI ruft diese Liste, bevor es Durability liest: Treffer am Stumpf (Task 3) trieben sie ins Negative -> hier auf 0
  (if (< (Variables|State|GetDurability) 0.0)
    (Variables|State|SetDurability 0.0))
  (Utilities|Array|Clear ${L})
  ${ADD("Boolean", "FullyDestructed", "(Variables|State|GetFullyDestructed)")}
  ${ADD("Boolean", "SpawnedFromInstance", "(Variables|State|GetSpawnedfromInstance)")}
  ${ADD("Integer", "KerbeStufe", V("KerbeStufe"))}
  ${ADD("Float", "KerbeYaw", V("KerbeYaw"))}
  ${ADD("Float", "FallYaw", V("FallYaw"))}
  ${ADD("Float", "FallWinkel", V("FallWinkel"))}
  ${ADD("Boolean", "Liegt", V("Liegt"))}
  ${ADD("Integer", "RestStuecke", V("RestStuecke"))}
  ${ADD("Float", "StueckLeben", D("StueckLeben"))}
  ${ADD("Float", "ResteAlter", V("ResteAlter"))}
  ${ADD("Boolean", "Setzling", V("Setzling"))}
  (return ${L}))`);

  await writeFn(BASE, "LoadData_BPI", [], `(fn LoadData_BPI (SaveData)
  ; Server, ca. 1 s nach Spielstart (nur über Hauptmenü -> Laden). Wie ESRPG: Durability, Destructed (Notify -> Stumpf), Nachwachs-Timer
  ; mit der Restzeit, FullyDestructed/SpawnedFromInstance. Dann der Fäll-Zustand; Liegt vor RestStuecke/FallStart setzen (deren OnRep
  ; fragen es ab). Liegt -> FallStart = 1 als Marke (die Serverzeit des alten Spiels gilt nicht mehr): OnRep_FallStart legt den Stamm
  ; ohne Fall hin, Krone aus. Mitten im Fall gespeichert (Destructed, liegt noch nicht, kein Setzling) -> Fall ab jetzt neu. In beiden
  ; Fällen läuft der Verrott-Takt wieder (sonst verrottete ein mitten im Fall geladener Stamm nie – Abschluss-Review N1).
  (bind (okb sd) (Interfaces|BPIGameSave|Load|GetTreeSaveDataBPI(Message) :self SaveData :SaveID (Variables|State|GetSaveID)))
  (if (not okb)
    (return false))
  (bind (du de rz) (Utilities|Struct|BreakSTRSaveDataTree sd))
  (Variables|State|SetDurability (Math|Float|Max(Float) 0.0 du))
  (Variables|State|SetDestructed de)
  (if de
    (Tree|CheckRespawn :RespawnTime rz))
  (bind (oka daten) (Interfaces|BPIGameSave|Load|GetActorSaveDataBPI(Message) :self SaveData :SaveID (Variables|State|GetSaveID)))
  (if (not oka)
    (return true))
  (bind (kl tr fv) (Utilities|Struct|BreakSTRSaveDataActor daten))
  (bind (o1 fd) ${LIES("Boolean", "FullyDestructed")})
  (bind (o2 si) ${LIES("Boolean", "SpawnedFromInstance")})
  (if (and o1 o2)
    (Variables|State|SetFullyDestructed fd)
    (Variables|State|SetSpawnedfromInstance si))
  ; Spielstand von vor Task 5 (ohne Fäll-Werte): fertig
  (bind (o3 ky) ${LIES("Float", "KerbeYaw")})
  (if (not o3)
    (return true))
  (bind (o4 fy) ${LIES("Float", "FallYaw")})
  (bind (o5 fw) ${LIES("Float", "FallWinkel")})
  (bind (o6 sl) ${LIES("Float", "StueckLeben")})
  (bind (o7 ra) ${LIES("Float", "ResteAlter")})
  (bind (o8 ks) ${LIES("Integer", "KerbeStufe")})
  (bind (o9 rs) ${LIES("Integer", "RestStuecke")})
  (bind (o10 lg) ${LIES("Boolean", "Liegt")})
  (bind (o11 sz) ${LIES("Boolean", "Setzling")})
  (Variables|Ash|Baum|SetKerbeYaw ky)
  (Variables|Ash|Baum|SetFallYaw fy)
  (Variables|Ash|Baum|SetFallWinkel fw)
  (Variables|Default|SetStueckLeben sl)
  (Variables|Ash|Baum|SetResteAlter ra)
  (Variables|Ash|Baum|SetLiegt lg)
  (Variables|Ash|Baum|SetRestStuecke rs)
  (Variables|Ash|Baum|SetSetzling sz)
  (Variables|Ash|Baum|SetKerbeStufe ks)
  (if (or lg (and de (not sz)))
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshRestTakt" :Time ${V("PruefTakt")} :bLooping true))
  (if lg
    (Variables|Ash|Baum|SetFallStart 1.0)
    (else
      (if (and de (not sz))
        (Variables|Ash|Baum|SetFallStart ${NOWS}))))
  (return true))`);
  await compile(BASE);
  for (const g of ["GetFormattedVariables_BPI", "LoadData_BPI", "OnRep_FallStart"]) console.log(await call("read_graph_dsl", { graph: { refPath: `${BASE}:${g}` } }));
}

// ---- Task 6 Fix 2: liegender Stamm ohne Äste (S7even 16.10.). Bei Eiche/Buche/Kiefer/Tanne hängen die Äste am selben Rinden-Material
// wie der obere Stamm -> beim Aufschlag (unter Staub/Blätterwolke) zeigt das Bauteil StammLog (Instanzen, Kind von Stamm) einen astlosen
// Stamm aus StammLiegendMesh-Stücken in den Lagen StammLiegendTeile (rechnet baum_setup.py werte: gleiche Länge wie der Baum ab Kerbe,
// Dicke des Stammfußes, Stücke kaum gestreckt) – genau entlang der Kapsel StammKollision. Stamm bleibt (Länge für Stücke/Beute, Kerbe,
// Elternteil von Kapsel und StammLog), wird nur unsichtbar: werte nimmt dann alle
// Material-Plätze in KroneSlots auf, damit AshFallEnde den ganzen Baum ausblendet und AshStammZurueck alles zurückstellt.
// StammLiegendMesh leer (Fichte: eigener Stamm-Platz, Äste getrennt) = wie bisher.
// Vorher: baum_setup.py liegend_basis (Bauteil StammLog); Schritt fall (AshFallEnde ruft AshStammLiegend). Danach: werte; speichern.
if (STEPS.includes("liegend")) {
  await ensureVars(BASE, [["StammLiegendMesh", { class: "/Script/Engine.StaticMesh" }, werte]]);
  if (!(await call("list_variables", { blueprint: { refPath: BASE } })).includes("StammLiegendTeile")) {
    await call("add_struct_variable", { blueprint: { refPath: BASE }, name: "StammLiegendTeile", struct_type: { refPath: "/Script/CoreUObject.Transform" }, container_type: "array" });
    await call("set_variable_category", { blueprint: { refPath: BASE }, variable_name: "StammLiegendTeile", category: "Ash|Baum" });
  }
  await compile(BASE, false);
  await writeFn(BASE, "AshStammLiegend", [], `(fn AshStammLiegend ()
  ; jeder Rechner aus AshFallEnde: astlosen Stamm zeigen (Stücke lokal im Rahmen von Stamm, drehen also mit), wenn es ein Modell gibt
  (if (not ${IST(V("StammLiegendMesh"))})
    (return))
  (bind lg (Variables|Default|GetStammLog))
  (Components|StaticMesh|SetStaticMesh :self lg :NewMesh ${V("StammLiegendMesh")})
  ; ohne Kollision (fest ist nur die Kapsel StammKollision; Prüfung 17.10.: die Vorlagen-Einstellung allein hielt nicht)
  (Collision|SetCollisionProfileName :self lg :InCollisionProfileName "NoCollision")
  (Components|InstancedStaticMesh|ClearInstances :self lg)
  (Components|InstancedStaticMesh|AddInstances :self lg :InstanceTransforms ${V("StammLiegendTeile")} :bShouldReturnIndices false :bWorldSpace false)
  (Rendering|SetVisibility :self lg :bNewVisibility true))`);
  await compile(BASE);
  console.log(await call("read_graph_dsl", { graph: { refPath: `${BASE}:AshStammLiegend` } }));
}

// Knoten-Kennungen nachschlagen: node Tools/add_baum.mjs typen <Filter...> (Graph AshFallEnde)
if (STEPS[0] === "typen")
  for (const q of STEPS.slice(1)) console.log(q, "=>", JSON.stringify(await call("find_node_types", { graph: { refPath: `${BASE}:AshFallEnde` }, type_id_filter: q, context_pins: [] })).slice(0, 700));
