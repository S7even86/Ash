// Paket 7a Task 4 (Plan docs/superpowers/plans/2026-10-04-paket7a-bewegung.md): Lock-on und Lebensbalken am Ziel.
// AC_AshLockOn (Bauteil „AshLockOn“ an BP_AshPlayerCharacter, nur der eigene Rechner): mittlere Maustaste schaltet
// Lock-on: Ziel = lebender Nicht-Spieler im Blickkegel (LockOnConeDegrees) und in Reichweite (LockOnRange) mit dem kleinsten
// Winkel. Die Kamera dreht weich zum Ziel (nur die Gier, die Neigung bleibt frei). Stirbt das Ziel, springt Lock-on auf das
// nächste im Kegel; über 1,2 × Reichweite löst es sich. Lebensbalken (ESRPG StateWidget) aller Nicht-Spieler alle 0,2 s:
// sichtbar nur beim Ziel oder bei Gegnern, deren Leben in den letzten TargetBarSeconds sank.
// Ablauf: Tools/setup_combat_components.py AC_AshLockOn → dieses Skript → Tools/setup_combat.py (Werte, Speichern).
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_lockon.mjs   (Editor offen, kein Play)
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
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

// Funktion (neu) schreiben. params: [Name, Typ] = Eingang, [Name, Typ, "out"] = Rückgabe.
// Vorhandene Funktion: Knoten bis auf Eingang/Rückgabe-Definition löschen – Entfernen und neu Anlegen in einer Sitzung
// vergibt sonst den Namen <Name>_0.
async function writeFn(bp, name, params, code) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else await ensureFn(bp, name, params);
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-LOCKON Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-LOCKON ${short(bp)} kompiliert`); };

// Variablen anlegen, falls sie fehlen. Eintrag: [Name, Typ, {container, rep, category}]; Typ = Grundtyp als Text
// ('float', 'int', 'bool' …), {refPath: Struct} oder {class: Klassenpfad} für Objekt-Verweise.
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

// Rückgabe/Eingang mit Struct- oder Objekt-Typ an einer schon angelegten Funktion ergänzen (writeFn kann nur Grundtypen)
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

const LO = "/Game/Ash/Systems/Combat/AC_AshLockOn.AC_AshLockOn";
const CH = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const BASE = "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Base.BP_Character_Base_C";
const T = n => `(Variables|Ash|Combat|Get${n})`;
const V = n => `(Variables|Default|Get${n})`;
const combat = { category: "Ash|Combat" };
await ensureVars(LO, [
  ["LockOnRange", "float", combat], ["LockOnConeDegrees", "float", combat], ["TargetBarSeconds", "float", combat],
  ["LockedTarget", { class: BASE }], ["BestTarget", { class: BASE }], ["BestAngle", "float"],
  ["SeenActors", { class: BASE }, { container: "ARRAY" }], ["SeenHealth", "float", { container: "ARRAY" }], ["HitTimes", "float", { container: "ARRAY" }]]);
await call("compile_blueprint", { blueprint: { refPath: LO }, warnings_as_errors: false });

await writeFn(LO, "FindTarget", [["Best", { class: BASE }, "out"]], `(fn FindTarget ()
  ; lebender Nicht-Spieler im Blickkegel und in Reichweite mit dem kleinsten Winkel zur Blickrichtung der Kamera
  (bind pcm (Game|GetPlayerCameraManager :PlayerIndex 0))
  (bind cam (Camera|GetCameraLocation :self pcm))
  (bind fwd (Math|Vector|GetForwardVector (Camera|GetCameraRotation :self pcm)))
  (Variables|Default|SetBestAngle 999.0)
  (Variables|Default|SetBestTarget)
  (for c (Actor|GetAllActorsOfClass :ActorClass "${BASE}")
    (bind dir (- (Transformation|GetActorLocation :self c) cam))
    (bind ang (Math|Trig|Acos(Degrees) (Math|Float|Clamp(Float) (Math|Vector|DotProduct (Math|Vector|Normalize dir) fwd) -1.0 1.0)))
    (bind ok (and (and (Class|BPCharacterBase|GetIsAlive :self c) (not (Pawn|IsPlayerControlled :self c)))
                  (and (< (Math|Vector|VectorLength dir) ${T("LockOnRange")}) (< ang (* 0.5 ${T("LockOnConeDegrees")})))))
    (Variables|Default|SetBestTarget (select (and ok (< ang ${V("BestAngle")})) c ${V("BestTarget")}))
    (Variables|Default|SetBestAngle (select (and ok (< ang ${V("BestAngle")})) ang ${V("BestAngle")})))
  (return ${V("BestTarget")}))`);
await call("compile_blueprint", { blueprint: { refPath: LO }, warnings_as_errors: false });

await writeFn(LO, "ToggleLockOn", [], `(fn ToggleLockOn ()
  ; Taste: mit Ziel -> frei; ohne Ziel -> bestes Ziel im Blickkegel (oder keins)
  (Utilities|IsValid ${V("LockedTarget")}
    (:"Is Valid"
      (Variables|Default|SetLockedTarget))
    (:"Is Not Valid"
      (bind t (CallFunction|FindTarget))
      (Variables|Default|SetLockedTarget t))))`);

await writeFn(LO, "TickLockOn", [["DeltaSeconds", "float"]], `(fn TickLockOn (DeltaSeconds)
  ; eigener Rechner, jedes Bild: Ziel prüfen (tot -> nächstes, zu weit -> frei), Kamera-Gier weich zum Ziel
  (Utilities|IsValid ${V("LockedTarget")}
    (:"Is Valid"
      (bind pawn (Utilities|Casting|CastToPawn :Object (Components|GetOwner))
        (:then
          (bind tgt ${V("LockedTarget")})
          (bind dist (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self pawn) (Transformation|GetActorLocation :self tgt)))
          (if (not (Class|BPCharacterBase|GetIsAlive :self tgt))
            (bind nt (CallFunction|FindTarget))
            (Variables|Default|SetLockedTarget nt)
            (else
              (if (> dist (* 1.2 ${T("LockOnRange")}))
                (Variables|Default|SetLockedTarget)
                (else
                  ; Drehung vom Controller lesen: „Pawn|GetControlRotation :self pawn“ übersetzt die DSL in
                  ; GetControlRotation(LastHitBy) – leer -> (0,0,0), Kamera springt jedes Bild (Handtest 03.10.)
                  (bind pc (Pawn|GetController :self pawn))
                  (bind cur (Pawn|GetControlRotation :self pc))
                  (bind look (Math|Rotator|FindLookatRotation :Start (Transformation|GetActorLocation :self pawn) :Target (Transformation|GetActorLocation :self tgt)))
                  (bind (cr cp cy) (Math|Rotator|BreakRotator cur))
                  (bind (lr lp ly) (Math|Rotator|BreakRotator look))
                  (bind want (Math|Rotator|MakeRotator :Roll 0.0 :Pitch cp :Yaw ly))
                  (Pawn|SetControlRotation :self pc
                    :NewRotation (Math|Interpolation|RInterpTo :Current cur :Target want :DeltaTime DeltaSeconds :InterpSpeed 8.0)))))))
        (:CastFailed)))
    (:"Is Not Valid")))`);

await writeFn(LO, "UpdateBarsLocal", [], `(fn UpdateBarsLocal ()
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (for c (Actor|GetAllActorsOfClass :ActorClass "${BASE}")
    (if (not (Pawn|IsPlayerControlled :self c))
      (bind hpNow (Class|BPCharacterBase|GetHealth :self c))
      ; neu gesehen: erst eintragen (Leben = jetzt, kein Treffer), dann lesen – Blueprint wertet „and“ nicht abgekürzt aus,
      ; das Lesen bei leerem Array warf je Bild „index 0 … length 0“ ins Log (Crafting-Fenster 06.10.: 521-mal)
      (if (< (Utilities|Array|FindItem ${V("SeenActors")} c) 0)
        (Utilities|Array|Add ${V("SeenActors")} c)
        (Utilities|Array|Add ${V("SeenHealth")} hpNow)
        (Utilities|Array|Add ${V("HitTimes")} -100.0))
      (bind safe (Utilities|Array|FindItem ${V("SeenActors")} c))
      ; 1.11. (Messung check_tier_balken): beim Start fällt das Leben vom Grundwert auf den Tabellenwert und landet auf dem Höchstwert, das ist kein Treffer
      (bind dropped (and (< hpNow (Utilities|Array|Get(acopy) ${V("SeenHealth")} safe)) (< hpNow (Class|BPCharacterBase|GetMaxHealth :self c))))
      (bind recent (< (- now (Utilities|Array|Get(acopy) ${V("HitTimes")} safe)) ${T("TargetBarSeconds")}))
      (bind vis (and (Class|BPCharacterBase|GetIsAlive :self c) (or (== c ${V("LockedTarget")}) (or dropped recent))))
      (Rendering|SetVisibility :self (Class|BPCharacterBase|GetStateWidget :self c) :bNewVisibility vis :bPropagateToChildren true)
      ; Handtest 04.10. (l4: Balken schwarz): ESRPG zeichnet ihn als unbeleuchtete Fläche in der Welt – die Belichtung
      ; (heller DVS-Tag) macht sie fast schwarz. Als Bildschirm-Element gilt keine Belichtung, Größe bleibt lesbar.
      (UserInterface|SetWidgetSpace :self (Class|BPCharacterBase|GetStateWidget :self c) :NewSpace "Screen")
      ; erst die Trefferzeit, dann das Leben merken: "dropped" ist ein reiner Knoten und wird je Verwendung neu berechnet
      (Utilities|Array|SetArrayElem ${V("HitTimes")} safe (select dropped now (Utilities|Array|Get(acopy) ${V("HitTimes")} safe)))
      (Utilities|Array|SetArrayElem ${V("SeenHealth")} safe hpNow))))`);

await writeFn(LO, "UpdateBars", [], `(fn UpdateBars ()
  ; alle 0,2 s, nur am eigenen Rechner (beim BeginPlay ist die Figur oft noch nicht übernommen -> hier prüfen):
  ; Lebensbalken nur am Ziel oder an kürzlich getroffenen Gegnern (Leben gesunken)
  (bind pawn (Utilities|Casting|CastToPawn :Object (Components|GetOwner))
    (:then
      (if (Pawn|IsLocallyControlled :self pawn)
        (CallFunction|UpdateBarsLocal)))
    (:CastFailed)))`);
await call("compile_blueprint", { blueprint: { refPath: LO }, warnings_as_errors: false });
{
  const graph = { refPath: `${LO}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  ; Balken-Takt; ob es der eigene Rechner ist, prüft UpdateBars
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "UpdateBars" :Time 0.2 :bLooping true))

(event EventTick (DeltaSeconds)
  (CallFunction|TickLockOn :DeltaSeconds DeltaSeconds))` });
}
await compile(LO);

// Taste an der Spielfigur: mittlere Maustaste -> AshLockOn.ToggleLockOn
await writeFn(CH, "AshToggleLockOn", [], `(fn AshToggleLockOn ()
  ; mittlere Maustaste (Paket 7a)
  (Class|ACAshLockOn|ToggleLockOn :self (Variables|Default|GetAshLockOn)))`);
await call("compile_blueprint", { blueprint: { refPath: CH }, warnings_as_errors: false });
{
  const graph = { refPath: `${CH}:EventGraph` };
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
  if (!(await call("find_nodes", { graph, title: "AshToggleLockOn" })).length) {
    const key = await call("create_node", { graph, type_id: "Input|MouseEvents|MiddleMouseButton", pos: { x: 0, y: 2800 } });
    const fn = await call("create_node", { graph, type_id: "CallFunction|AshToggleLockOn", pos: { x: 400, y: 2800 } });
    const ki = await info(key), fi = await info(fn);
    await call("connect_pins", { output_pin: pin(key, "out", idx(ki.output_pins, "Pressed")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
    console.log("ASH-LOCKON Taste mittlere Maustaste -> AshToggleLockOn verdrahtet");
  }
}
await compile(CH);
console.log("ASH-LOCKON fertig - jetzt Tools/setup_combat.py");
