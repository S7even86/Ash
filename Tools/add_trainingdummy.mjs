// Zielattrappe (S7even 29.10.): Logik von BP_AshTrainingDummy (Kind der ESRPG-Übungspuppe, angelegt von Tools/setup_trainingdummy.py).
// Jeder Treffer (Schwert, Werkzeug, Faust, Pfeil über ESRPG ApplyPointDamage_BPI -> DamageTaken, nur Server): Zahl steigt über der Puppe auf
// (ESRPG BP_FloatingText, unabhängig von der Spieleinstellung Schadenszahlen), darunter „Summe X · N Treffer“ (Folge endet 3 s nach dem
// letzten Treffer), die Puppe wackelt kurz. Nie kaputt (DamageTaken ohne Eltern-Aufruf wie bei ESRPG). Koop: Server zählt, RepNotify
// AshTrefferNr zeigt auf jedem Rechner an. Sichtbar ist immer das Modell aus der Bauzeile (UpdateBuildedMeshes ohne Skelett-Puppe).
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_trainingdummy.mjs   (Editor offen, kein Play); danach speichern (setup_trainingdummy.py speichert nicht neu,
// darum am Ende über ue_remote save_loaded_asset).
import { execFileSync } from "node:child_process";
import { writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const PY = "G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe";
const ue = code => { const f = `${mkdtempSync(`${tmpdir()}/ash-puppe-`)}/s.py`; writeFileSync(f, code); return execFileSync(PY, ["G:/Game/Tools/ue_remote.py", f, "--project", "Ash", "--timeout", "120"]).toString(); };
ue(`import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-ZIELPUPPE: Play läuft")
`);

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
async function writeFn(bp, name, code, params = []) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else {
    await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
    for (const [pn, pt] of params) await call("add_struct_function_param", { graph, param_name: pn, struct_type: pt, input_param: true });
  }
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-ZIELPUPPE Funktion ${name} geschrieben`);
}
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, rep] of vars) {
    if (have.includes(name)) continue;
    if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type: null });
    else await call("add_struct_variable", { blueprint, name, struct_type: type, container_type: null });
    if (rep) await call("set_variable_replication", { blueprint, variable_name: name, replication: rep });
    await call("set_variable_category", { blueprint, variable_name: name, category: "Ash|Puppe" });
  }
}

const BP = "/Game/Ash/Items/BP_AshTrainingDummy.BP_AshTrainingDummy";
const V = n => `(Variables|Ash|Puppe|Get${n})`, SET = (n, x) => `(Variables|Ash|Puppe|Set${n} ${x})`, D = n => `(Variables|Default|Get${n})`;
const NOW = "(Utilities|Time|GetGameTimeinSeconds)";
const FOLGE = 3.0, WACKEL = 0.7;   // Sekunden: Ende der Treffer-Folge, Dauer des Wackelns

await ensureVars(BP, [
  ["AshTrefferNr", "int", "RepNotify"], ["AshSchaden", "float", "Replicated"], ["AshKrit", "bool", "Replicated"],
  ["AshSummeWert", "float", "Replicated"], ["AshFolgeTreffer", "int", "Replicated"],
  ["AshLetzterTreffer", "float", null], ["AshWackelStart", "float", null], ["AshSummeBis", "float", null],
  ["AshZahlText", "text", null], ["AshZahlFarbe", { refPath: "/Script/CoreUObject.LinearColor" }, null]]);
await call("compile_blueprint", { blueprint: { refPath: BP }, warnings_as_errors: false });

await writeFn(BP, "AshTakt", `(fn AshTakt ()
  ; jeder Rechner, Timer alle 0,02 s solange etwas zu zeigen ist: Wackeln (gedämpfte Schwingung um die Fußachse, 6°),
  ; Summe zur Kamera drehen, nach dem Ende der Folge ausblenden und Timer aus
  (bind t (- ${NOW} ${V("AshWackelStart")}))
  (bind m ${D("StaticMesh")})
  (if (< t ${WACKEL})
    (Transformation|SetRelativeRotation :self m :NewRotation (Math|Rotator|MakeRotator :Roll (* (* 6.0 (Math|Trig|Sin(Radians) (* t 26.0))) (- 1.0 (/ t ${WACKEL}))) :Pitch 0.0 :Yaw 0.0))
    (else (Transformation|SetRelativeRotation :self m :NewRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw 0.0))))
  (bind s ${D("AshSumme")})
  (bind cam (Camera|GetCameraLocation :self (Game|GetPlayerCameraManager :PlayerIndex 0)))
  (Transformation|SetWorldRotation :self s :NewRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw (.yaw (Math|Rotator|FindLookatRotation :Start (Transformation|GetWorldLocation :self s) :Target cam))))
  (if (> ${NOW} ${V("AshSummeBis")})
    (Development|SetHiddeninGame :self s :NewHidden true)
    (if (>= t ${WACKEL})
      (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "AshTakt"))))`);

// Spawn allein in einer Funktion: Text und TextColor erscheinen erst mit gesetzter Klasse -> danach mit den Variablen verdrahten (wie add_bogen.mjs)
await writeFn(BP, "AshZahlZeigen", `(fn AshZahlZeigen (Ort)
  (Game|SpawnActorfromClass :Class "/Game/EasySurvivalRPG/Blueprints/Misc/Other/BP_FloatingText.BP_FloatingText_C" :SpawnTransform (Math|Transform|MakeTransform :Location Ort) :CollisionHandlingOverride "AlwaysSpawn"))`,
  [["Ort", { refPath: "/Script/CoreUObject.Vector" }]]);
{
  const graph = { refPath: `${BP}:AshZahlZeigen` };
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  let sn, si;
  for (const n of await call("find_nodes", { graph, title: "" })) { const i = await info(n); if (/SpawnActor/.test(i.type_id ?? "")) [sn, si] = [n, i]; }
  if (!sn) throw new Error("AshZahlZeigen: kein SpawnActor-Knoten");
  let y = 400;
  for (const [pinName, getter] of [["Text", "Variables|Ash|Puppe|GetAshZahlText"], ["TextColor", "Variables|Ash|Puppe|GetAshZahlFarbe"]]) {
    const k = si.input_pins.findIndex(p => p.name === pinName);
    if (k < 0) throw new Error(`Pin ${pinName} fehlt am Spawn (${si.input_pins.map(p => p.name)})`);
    const g = await call("create_node", { graph, type_id: getter, pos: { x: -300, y: (y += 120) } });
    const gi = await info(g);
    await call("connect_pins", { output_pin: pin(g, "out", gi.output_pins.findIndex(p => p.name !== "then")), input_pin: pin(sn, "in", k) });
  }
  console.log("ASH-ZIELPUPPE Spawn-Pins Text, TextColor verbunden");
}

await writeFn(BP, "OnRep_AshTrefferNr", `(fn OnRep_AshTrefferNr ()
  ; jeder Rechner (RepNotify; auf dem Server ruft das Setzen es selbst auf): Zahl aufsteigen lassen, Summe zeigen, Wackeln starten
  (bind p (Transformation|GetActorLocation))
  (bind ort (Math|Vector|MakeVector :X (+ (.x p) (Math|Random|RandomFloatinRange :Min -25.0 :Max 25.0)) :Y (+ (.y p) (Math|Random|RandomFloatinRange :Min -25.0 :Max 25.0)) :Z (+ (.z p) 165.0)))
  ; Zahl weiß, kritisch orange (ESRPG-Schwebetext; TextType ändert dort nichts am Aussehen)
  ${SET("AshZahlText", `(Utilities|Text|ToText(String) (Utilities|String|ToString(Integer) (Math|Float|Round ${V("AshSchaden")})))`)}
  ${SET("AshZahlFarbe", `(Utilities|Struct|MakeLinearColor :R 1.0 :G (select ${V("AshKrit")} 0.62 1.0) :B (select ${V("AshKrit")} 0.12 1.0) :A 1.0)`)}
  (CallFunction|AshZahlZeigen :Ort ort)
  (bind s ${D("AshSumme")})
  (Rendering|Components|TextRender|SetText :self s :Value (Utilities|Text|ToText(String)
    (Utilities|String|Append "Summe " (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round ${V("AshSummeWert")}))
      (Utilities|String|Append " · " (Utilities|String|Append (Utilities|String|ToString(Integer) ${V("AshFolgeTreffer")}) " Treffer"))))))
  (Development|SetHiddeninGame :self s :NewHidden false)
  ${SET("AshSummeBis", `(+ ${NOW} ${FOLGE})`)}
  ${SET("AshWackelStart", NOW)}
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshTakt" :Time 0.02 :bLooping true))`);

// EventGraph des neuen Kindes enthält keinen Parent-Aufruf -> darf ganz geschrieben werden
await call("write_graph_dsl", { graph: { refPath: `${BP}:EventGraph` }, code: `(event BuildingObject|Other|EventDamageTaken (DamageData InstigatedBy DamageCauser HitInfo)
  ; Server: Treffer zählen (neue Folge nach ${FOLGE} s Pause), anzeigen über AshTrefferNr. Kein Haltbarkeitsabzug (wie ESRPG-Puppe).
  (bind (schaden typ krit) (Utilities|Struct|BreakSTRDamageData DamageData))
  (if (> (- ${NOW} ${V("AshLetzterTreffer")}) ${FOLGE})
    ${SET("AshSummeWert", "0.0")}
    ${SET("AshFolgeTreffer", "0")})
  ${SET("AshLetzterTreffer", NOW)}
  ${SET("AshSchaden", "schaden")}
  ${SET("AshKrit", "krit")}
  ${SET("AshSummeWert", `(+ ${V("AshSummeWert")} schaden)`)}
  ${SET("AshFolgeTreffer", `(+ ${V("AshFolgeTreffer")} 1)`)}
  ${SET("AshTrefferNr", `(+ ${V("AshTrefferNr")} 1)`)})

(event EventUpdateBuildedMeshes
  ; immer das Modell aus der Bauzeile zeigen (Strohpuppe), die Skelett-Puppe der ESRPG-Fassung ist leer
  (Development|SetHiddeninGame :self ${D("StaticMesh")} :NewHidden false)
  (Development|SetHiddeninGame :self ${D("SkeletalMesh")} :NewHidden true))` });
console.log("ASH-ZIELPUPPE EventGraph geschrieben");
await call("compile_blueprint", { blueprint: { refPath: BP }, warnings_as_errors: true });
console.log("ASH-ZIELPUPPE kompiliert");
console.log(ue(`import unreal
print("ASH-ZIELPUPPE gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(unreal.load_asset("/Game/Ash/Items/BP_AshTrainingDummy"), only_if_is_dirty=False))
`).trim());
