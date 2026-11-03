// Läden und Stall-Türen mit E (S7even 01.11., Entwurf docs/superpowers/specs/2026-11-01-fensterlaeden-mit-e-design.md). Abschnitte (Argument):
//   tuer   AC_AshStallTuer: Schalten, Takt nur auf dem Server und nur beim Schwenken, keine Automatik mehr (zog aus Tools/add_wolf.mjs hierher)
//   laden  die fünf Laden-Klassen: TryInteract_BPI, Hinweis. Die Schnittstelle BPI_InteractionObject muss vorher eingetragen sein (Class Settings, geht nicht per Skript)
//   stall  BP_AshStall: E schaltet das angeschaute Teil, daneben öffnet es wie bisher das Stall-Fenster
// Bauteile im Blueprint: Tools/setup_hausteile.py (Griff, AshLaden), Tools/setup_laden.py (Stall-Teile, Reichweite, Aufwerten).
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_laden.mjs <tuer|laden|stall>   (Editor offen, kein Play), danach speichern: Tools/setup_laden.py speichern
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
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
    for (const [pn, pt, dir] of params) {
      if (typeof pt === "string") await call("add_function_param", { graph: g, param_name: pn, param_type: pt, input_param: dir !== "out" });
      else await call("add_object_function_param", { graph: g, param_name: pn, object_class: { refPath: pt.class }, input_param: dir !== "out" });
    }
  }
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-LADEN ${bp.split(".").pop()}.${name} geschrieben`);
}
async function ensureVars(bp, vars) {
  const blueprint = { refPath: bp };
  const have = await call("list_variables", { blueprint });
  for (const [name, type, opt = {}] of vars) {
    if (have.includes(name)) continue;
    if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type: opt.container ?? null });
    else await call("add_object_variable", { blueprint, name, object_class: { refPath: type.class }, container_type: opt.container ?? null });
    if (opt.rep) await call("set_variable_replication", { blueprint, variable_name: name, replication: opt.rep });
  }
}
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
// TryInteract_BPI (läuft auf dem Server) -> Funktion mit Eingängen Release und PlayerController; Ereignis-Graphen nie per DSL neu schreiben
async function wireInteract(bp, fnName, pins) {
  const graph = { refPath: `${bp}:EventGraph` };
  if ((await call("find_nodes", { graph, title: fnName })).length) return;
  const ev = await call("add_event", { blueprint: { refPath: bp }, event_name: "TryInteract_BPI", position: { x: 0, y: 1400 } });
  const fn = await call("create_node", { graph, type_id: `CallFunction|${fnName}`, pos: { x: 450, y: 1400 } });
  const ei = await info(ev), fi = await info(fn);
  await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
  for (const p of pins) await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, p)), input_pin: pin(fn, "in", idx(fi.input_pins, p)) });
  console.log(`ASH-LADEN ${bp.split(".").pop()}: TryInteract_BPI -> ${fnName} verdrahtet`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-LADEN ${bp.split(".").pop()} kompiliert`); };

const TU = "/Game/Ash/Systems/Farming/AC_AshStallTuer.AC_AshStallTuer";
const ST = "/Game/Ash/Systems/Farming/BP_AshStall.BP_AshStall";
const PC = { class: "/Script/Engine.PlayerController" };
const D = n => `(Variables|Default|Get${n})`;
const GET = (arr, i) => `(Utilities|Array|Get(acopy) ${D(arr)} ${i})`;
const TEXT_AUF = '"NSLOCTEXT(\\"Ash\\", \\"Laden.Auf\\", \\"Öffnen\\")"';
const TEXT_ZU = '"NSLOCTEXT(\\"Ash\\", \\"Laden.Zu\\", \\"Schließen\\")"';
const TON = n => `"/Game/EasySurvivalRPG/Audio/Sounds/Constructions/Door/SC_Door_${n}.SC_Door_${n}"`;
const STOPP = `(Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "TuerTakt")`;

async function tuer() {
  await ensureVars(TU, [["Weg", "float", { container: "ARRAY" }], ["Zu", "float", { container: "ARRAY" }], ["Stand", "float", { container: "ARRAY" }], ["Teile", { class: "/Script/Engine.SceneComponent" }, { container: "ARRAY" }], ["Nr", "int"],
    ["WegIst", "float", { container: "ARRAY" }], ["Offen", "bool", { container: "ARRAY", rep: "Replicated" }], ["Spiegeln", "bool"], ["Bewegt", "bool"], ["Treffer", "int"]]);
  for (const v of ["Weg", "Offen", "Spiegeln"]) await call("set_variable_instance_editable", { blueprint: { refPath: TU }, variable_name: v, instance_editable: true });
  for (const [v, r] of [["Zu", "Replicated"], ["WegIst", "Replicated"], ["Stand", "RepNotify"]]) await call("set_variable_replication", { blueprint: { refPath: TU }, variable_name: v, replication: r });
  await call("compile_blueprint", { blueprint: { refPath: TU }, warnings_as_errors: false }).catch(() => {});
  await writeFn(TU, "TeileSuchen", [], `(fn TeileSuchen ()
  ; Teile über ihren Merker Beweg0..n suchen
  (Variables|Default|SetNr 0)
  (for w ${D("Weg")}
    (bind liste (Actor|GetComponentsbyTag :self (Components|GetOwner) :ComponentClass "/Script/Engine.SceneComponent" :Tag (Utilities|String|StringToName (Utilities|String|Append "Beweg" (Utilities|String|ToString(Integer) ${D("Nr")})))))
    (if (> (Utilities|Array|Length liste) 0)
      (Utilities|Array|Add ${D("Teile")} (Utilities|Casting|CastToSceneComponent :Object (Utilities|Array|Get(acopy) liste 0))))
    (Variables|Default|SetNr (+ ${D("Nr")} 1))))`);
  await writeFn(TU, "TuerStart", [], `(fn TuerStart ()
  ; Server, beim ersten Schalten: Zu-Winkel lesen (die Bauzeile kann das Modell nach BeginPlay noch setzen)
  (CallFunction|TeileSuchen)
  (Variables|Default|SetNr 0)
  (for k ${D("Teile")}
    (bind (rr rp ry) (Math|Rotator|BreakRotator (Class|SceneComponent|GetRelativeRotation :self k)))
    (Utilities|Array|Add ${D("Zu")} ry)
    (Utilities|Array|Add ${D("Stand")} 0.0)
    (Utilities|Array|Add ${D("WegIst")} (select (and ${D("Spiegeln")} (> (Math|Float|Absolute(Float) ry) 90.0)) (- 0.0 ${GET("Weg", D("Nr"))}) ${GET("Weg", D("Nr"))}))
    (Variables|Default|SetNr (+ ${D("Nr")} 1))))`);
  await writeFn(TU, "OnRep_Stand", [], `(fn OnRep_Stand ()
  ; Gast: Schwenk-Stand übernehmen, auch für einen später beigetretenen Gast. Die übertragene Lage des Modells reicht nicht: Kommt ein gebauter Laden nach 150 m neu an, bleibt sein Modell sonst zu (02.11. gemessen)
  (if (<= (Utilities|Array|Length ${D("Teile")}) 0)
    (CallFunction|TeileSuchen))
  (Variables|Default|SetNr 0)
  (for s ${D("Stand")}
    (if (and (< ${D("Nr")} (Utilities|Array|Length ${D("Teile")})) (and (< ${D("Nr")} (Utilities|Array|Length ${D("Zu")})) (< ${D("Nr")} (Utilities|Array|Length ${D("WegIst")}))))
      (bind gier (+ ${GET("Zu", D("Nr"))} (* ${GET("WegIst", D("Nr"))} s)))
      (bind ok (Transformation|SetRelativeRotation :self ${GET("Teile", D("Nr"))} :NewRotation (Math|Rotator|MakeRotator :Yaw gier))))
    (Variables|Default|SetNr (+ ${D("Nr")} 1))))`);
  await writeFn(TU, "Schalten", [["Nr1", "int"], ["Nr2", "int"]], `(fn Schalten (Nr1 Nr2)
  ; Server, von E: Teil Nr1 auf oder zu, Nr2 mit (zweiter Flügel einer Doppeltür, sonst -1), ein Ton. Offen[Nr1] nach dem Schreiben lesen: ein bind wäre nur ein Alias und rechnete neu
  (if (<= (Utilities|Array|Length ${D("Teile")}) 0)
    (CallFunction|TuerStart))
  (Utilities|Array|SetArrayElem ${D("Offen")} Nr1 (not ${GET("Offen", "Nr1")}))
  (if (>= Nr2 0)
    (Utilities|Array|SetArrayElem ${D("Offen")} Nr2 ${GET("Offen", "Nr1")}))
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "TuerTakt" :Time 0.05 :bLooping true)
  (bind b (Utilities|Casting|CastToBP_Building_BaseObject :Object (Components|GetOwner)))
  (bind ort (Transformation|GetWorldLocation :self ${GET("Teile", "Nr1")}))
  (if ${GET("Offen", "Nr1")}
    (Class|BPBuildingBaseObject|PlaySoundAtLocation(Multicast) :self b :Sound ${TON("Open")} :Location ort)
    (else
      (Class|BPBuildingBaseObject|PlaySoundAtLocation(Multicast) :self b :Sound ${TON("Close")} :Location ort))))`);
  await writeFn(TU, "TuerTakt", [], `(fn TuerTakt ()
  ; Server, alle 0,05 s, nur beim Schwenken: je Teil Stand Richtung auf (1) oder zu (0), in rund einer Sekunde. Gäste drehen über OnRep_Stand nach
  (Variables|Default|SetBewegt false)
  (Variables|Default|SetNr 0)
  (for k ${D("Teile")}
    (bind alt ${GET("Stand", D("Nr"))})
    (bind neu (Math|Float|Clamp(Float) :Value (+ alt (select ${GET("Offen", D("Nr"))} 0.05 -0.05)) :Min 0.0 :Max 1.0))
    (if (!= neu alt)
      (Variables|Default|SetBewegt true)
      (bind gier (+ ${GET("Zu", D("Nr"))} (* ${GET("WegIst", D("Nr"))} neu)))
      (bind ok (Transformation|SetRelativeRotation :self k :NewRotation (Math|Rotator|MakeRotator :Yaw gier)))
      (Utilities|Array|SetArrayElem ${D("Stand")} ${D("Nr")} neu))
    (Variables|Default|SetNr (+ ${D("Nr")} 1)))
  (if (not ${D("Bewegt")})
    ${STOPP}))`);
  await writeFn(TU, "Zuruecksetzen", [], `(fn Zuruecksetzen ()
  ; Server, beim Aufwerten (BP_AshBuild_Window): Das Modell kommt neu und zu, also alles vergessen; der Zu-Winkel der neuen Stufe wird beim nächsten Schalten gelesen
  ${STOPP}
  (Utilities|Array|Clear ${D("Teile")})
  (Utilities|Array|Clear ${D("Zu")})
  (Utilities|Array|Clear ${D("Stand")})
  (Utilities|Array|Clear ${D("WegIst")})
  (Variables|Default|SetNr 0)
  (for w ${D("Weg")}
    (Utilities|Array|SetArrayElem ${D("Offen")} ${D("Nr")} false)
    (Variables|Default|SetNr (+ ${D("Nr")} 1))))`);
  await writeFn(TU, "TeilVon", [["K", { class: "/Script/Engine.ActorComponent" }], ["T", "int", "out"]], `(fn TeilVon (K)
  ; welches Teil ist diese Komponente? Nummer aus dem Merker Beweg<n>, sonst -1
  (Variables|Default|SetTreffer -1)
  (Variables|Default|SetNr 0)
  (for w ${D("Weg")}
    (if (Components|ComponentHasTag :self K :Tag (Utilities|String|StringToName (Utilities|String|Append "Beweg" (Utilities|String|ToString(Integer) ${D("Nr")}))))
      (Variables|Default|SetTreffer ${D("Nr")}))
    (Variables|Default|SetNr (+ ${D("Nr")} 1)))
  (return ${D("Treffer")}))`);
  const graph = { refPath: `${TU}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });   // keine Automatik mehr: BeginPlay und Dauer-Takt weg
  await compile(TU);
}

async function laden() {
  for (const n of ["BP_AshBuild_Window", "BP_AshBuild_WindowShutter_L", "BP_AshBuild_WindowShutter_R", "BP_AshBuild_WindowShutterArc_L", "BP_AshBuild_WindowShutterArc_R"]) {
    const bp = `/Game/Ash/Systems/Building/${n}.${n}`;
    if (!(await graphNames(bp)).includes("GetInteractionText_BPI")) throw new Error(`${n}: Schnittstelle BPI_InteractionObject fehlt (von Hand in Class Settings eintragen)`);
    await writeFn(bp, "AshLadenE", [["Release", "bool"]], `(fn AshLadenE (Release)
  ; Server, E: Laden auf oder zu. Nur bei Release wie die Tür
  (if Release
    (Class|ACAshStallTuer|Schalten :self ${D("AshLaden")} :Nr1 0 :Nr2 -1)))`);
    await wireInteract(bp, "AshLadenE", ["Release"]);
    await call("write_graph_dsl", { graph: { refPath: `${bp}:GetInteractionText_BPI` }, code: `(fn GetInteractionText_BPI (PlayerController)
  ; zwei Zweige statt select: am offenen select-Eingang würde der Text als Zeichenkette samt NSLOCTEXT angelegt
  (if (Utilities|Array|Get(acopy) (Class|ACAshStallTuer|GetOffen :self ${D("AshLaden")}) 0)
    (return ${TEXT_ZU})
    (else
      (return ${TEXT_AUF}))))` });
    await call("write_graph_dsl", { graph: { refPath: `${bp}:CheckCanInteract_BPI` }, code: `(fn CheckCanInteract_BPI (PlayerController)
  (return true))` });
    await compile(bp);
  }
}

async function stall() {
  await writeFn(ST, "AshZielTeil", [["PlayerController", PC], ["T", "int", "out"]], `(fn AshZielTeil (PlayerController)
  ; gleicher Strahl wie ESRPG (BP_InteractionComponent.TryHitObject): welches bewegliche Teil schaut dieser Spieler an, sonst -1. Auf dem Server gilt die Kamera, die der Client meldet
  (bind cm (Class|PlayerController|GetPlayerCameraManager :self PlayerController))
  (bind von (Camera|GetCameraLocation :self cm))
  (bind (h getroffen) (Collision|LineTraceByChannel :Start von :End (+ von (* (Math|Vector|GetForwardVector :InRot (Camera|GetCameraRotation :self cm)) 1000.0)) :ActorsToIgnore (Utilities|Array|MakeArray (Pawn|GetControlledPawn :self PlayerController)) :bIgnoreSelf false))
  (bind (b1 o1 t1 d1 l1 i1 n1 in1 p1 a1 c1 hb1 bo1 it1 e1 f1 s1 en1) (Collision|BreakHitResult h))
  (if (and getroffen (== a1 self))
    (bind nr (Class|ACAshStallTuer|TeilVon :self ${D("AshTueren")} :K c1))
    (return nr))
  (return -1))`);
  await writeFn(ST, "AshStallE", [["Release", "bool"], ["PlayerController", PC]], `(fn AshStallE (Release PlayerController)
  ; Server, E: angeschautes Teil schalten (Doppeltür 6/7 und 8/9: beide Flügel), sonst wie die Elternklasse das Stall-Fenster. Der Eltern-Aufruf geht bei Ereignissen nicht
  (if Release
    (bind t (CallFunction|AshZielTeil :PlayerController PlayerController))
    (if (>= t 0)
      (Class|ACAshStallTuer|Schalten :self ${D("AshTueren")} :Nr1 t :Nr2 (select (>= t 6) (select (== (Math|Integer|%(Integer) t 2) 0) (+ t 1) (- t 1)) -1))
      (else
        (Interfaces|BPIPlayer|Interactions|OpenContainerBPI(Message) :self PlayerController :Container ${D("ContainerComponent")})))))`);
  await wireInteract(ST, "AshStallE", ["Release", "PlayerController"]);
  if (!(await graphNames(ST)).includes("GetInteractionText_BPI")) await call("add_function_graph", { blueprint: { refPath: ST }, graph_name: "GetInteractionText_BPI" });
  await call("write_graph_dsl", { graph: { refPath: `${ST}:GetInteractionText_BPI` }, code: `(fn GetInteractionText_BPI (PlayerController)
  ; Teil angeschaut: Öffnen oder Schließen, sonst wie die Elternklasse der Name aus der Bauzeile (Scheunenstall, Holzstall; Eltern-Aufruf legt das Werkzeug bei Schnittstellen nicht an)
  (bind t (CallFunction|AshZielTeil :PlayerController PlayerController))
  (bind (zeile name) (Utilities|Struct|BreakSTRBuildingObjectSettings (Variables|State|GetBuildingObjectSettings)))
  (if (>= t 0)
    (if (Utilities|Array|Get(acopy) (Class|ACAshStallTuer|GetOffen :self ${D("AshTueren")}) t)
      (return ${TEXT_ZU})
      (else
        (return ${TEXT_AUF})))
    (else
      (return name))))` });
  await compile(ST);
}

const was = process.argv[2];
if (!{ tuer, laden, stall }[was]) throw new Error("Abschnitt fehlt: tuer | laden | stall");
await { tuer, laden, stall }[was]();
console.log(`ASH-LADEN ${was} fertig`);
