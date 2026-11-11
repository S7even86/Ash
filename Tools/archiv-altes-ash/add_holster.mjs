// Waffen-Halterungen (Plan docs/superpowers/plans/2026-10-13-halterungen.md, Spec docs/superpowers/specs/2026-10-13-halterungen-design.md).
// AC_AshHolster (Bauteil „AshHolster“ an BP_AshPlayerCharacter, angelegt mit Tools/setup_combat_components.py AC_AshHolster):
//   Server (Takt, Autorität): Wechsel des Hand-Gegenstands erkennen -> Plätze belegen (0 Hüfte links, 1 Hüfte rechts, 2 Rücken),
//     Modell + Lage zum Hand-Knochen merken, Wechsel-Daten übertragen; alle 0,5 s Abgleich mit der Schnellleiste.
//   Jeder Rechner (Takt): Zieh-/Wegsteck-Animation als Montage (Kanal UpperBody), Modelle an Halterung/Hand zu den Griff-Zeiten
//     umblenden, Hand-Ziel (IK) für Hüft-Plätze an ABP_AshFigur (AshIKZiel/AshIKAlpha).
// Daten (Zieh-Animationen, Griff-Zeiten, Platz-Posen, Art je Gegenstand): Tools/bewegung_setup.py halterung_daten.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_holster.mjs <vars|server|anzeige ...>   (Editor offen, kein Play)
//   → Tools/setup_combat.py (Werte, Speichern). Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_dodge.mjs (Editor offen, kein Play)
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
// --only Name1,Name2: nur diese Funktionen neu schreiben; der Ereignis-Graph (Server-Ereignisse mit den per UI gesetzten
// Kennzeichen „Run on Server“) bleibt dann unberührt – sonst müsste Tools/ash_rpc.mjs erneut laufen.
const ONLY = process.argv.includes("--only") ? process.argv[process.argv.indexOf("--only") + 1].split(",") : null;
async function writeFn(bp, name, params, code) {
  if (ONLY && !ONLY.includes(name)) return;
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else await ensureFn(bp, name, params);
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-HOLSTER Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-HOLSTER ${short(bp)} kompiliert`); };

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

const H = "/Game/Ash/Systems/Combat/AC_AshHolster.AC_AshHolster";
const STEPS = process.argv.slice(2).filter(a => !a.startsWith("--") && a !== (ONLY || []).join(","));
const step = s => STEPS.includes(s);
const SM = { class: "/Script/Engine.StaticMesh" }, XF = { refPath: "/Script/CoreUObject.Transform" };
const AR = o => ({ container: "ARRAY", ...o });
const daten = { category: "Ash|Halterung" }, rep = { rep: "Replicated" };

if (step("vars")) {
  await ensureVars(H, [
    // Daten (bewegung_setup.py halterung_daten)
    ["ZiehAnims", { class: "/Script/Engine.AnimSequence" }, AR(daten)], ["ZiehGriff", "float", AR(daten)], ["ZiehLaenge", "float", AR(daten)],
    ["SlotPose", XF, AR(daten)], ["ArtNamen", "string", AR(daten)], ["ArtWerte", "int", AR(daten)],
    ["LageMesh", SM, AR(daten)], ["LageXF", XF, AR(daten)], ["LageXFR", XF, AR(daten)], ["LageName", "string", AR(daten)], ["ZeigeSock", "string", AR({})],
    ["KippDuck", "float", daten], ["KippSitz", "float", daten], ["KippWinkel", "float"],
    ["ZiehRate", "float", daten], ["WechselDauer", "float", daten], ["HueftIK", "float", daten], ["ZiehEin", "float", daten],
    // übertragen (Server setzt)
    ["SlotMesh", SM, AR(rep)], ["SlotRel", XF, AR(rep)], ["SlotBone", "name", AR(rep)], ["Wechsel", "int", rep],
    ["AltMesh", SM, rep], ["AltRel", XF, rep], ["AltBone", "name", rep], ["AltArt", "int", rep], ["AltNach", "int", rep],
    ["NeuArt", "int", rep], ["NeuVon", "int", rep],
    // nur Server
    ["SlotID", "name", AR({})], ["HandKlasse", "string"], ["HandMesh", SM], ["HandRel", XF], ["HandBone", "name"], ["HandID", "name"],
    ["HandArt", "int"], ["AbgleichZeit", "float"],
    // jeder Rechner
    ["Teile", { class: "/Script/Engine.StaticMeshComponent" }, AR({})], ["ZeigeMesh", SM, AR({})], ["ZeigeRel", XF, AR({})], ["ZeigeBone", "name", AR({})],
    ["LetzterWechsel", "int"], ["T0", "float"], ["TAblage", "float"], ["TZiehStart", "float"], ["TGriff", "float"], ["Rate", "float"],
    ["ZiehOffen", "bool"], ["Zeigen", "bool"], ["ZeigenZeit", "float"], ["Versteckt", { class: "/Script/Engine.Actor" }]]);
  await call("compile_blueprint", { blueprint: { refPath: H }, warnings_as_errors: false });
  console.log("ASH-HOLSTER vars", (await call("list_variables", { blueprint: { refPath: H } })).length);
}

const V = n => `(Variables|Default|Get${n})`;
const D = n => `(Variables|Ash|Halterung|Get${n})`;
const AT = (arr, i) => `(Utilities|Array|Get(acopy) ${V(arr)} ${i})`;
const OK = x => `(Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName ${x}) "None")`;   // IsValid wird im Ablauf zum Verzweigungs-Makro (beendet den Ablauf)
const OWNER = "(Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))";

if (step("server")) {
  await ensureVars(H, [["Gefunden", "bool"]]);
  await writeFn(H, "ArtVon", [["Klasse", "string"], ["Art", "int", "out"]], `(fn ArtVon (Klasse)
  ; Art je Klasse des Hand-Gegenstands (Liste aus bewegung_setup.py halterung_daten): 1 Hüfte, 2 Rücken, 3 Fackel, 0 keine
  (bind i (Utilities|Array|FindItem ${D("ArtNamen")} Klasse))
  (if (>= i 0)
    (return (Utilities|Array|Get(acopy) ${D("ArtWerte")} i))
    (else
      (return 0))))`);
  await writeFn(H, "SlotSetzen", [["I", "int"], ["Mesh", SM], ["Rel", XF], ["Bone", "name"], ["ID", "name"]], `(fn SlotSetzen (I Mesh Rel Bone ID)
  (Utilities|Array|SetArrayElem ${V("SlotMesh")} I Mesh true)
  (Utilities|Array|SetArrayElem ${V("SlotRel")} I Rel true)
  (Utilities|Array|SetArrayElem ${V("SlotBone")} I Bone true)
  (Utilities|Array|SetArrayElem ${V("SlotID")} I ID true))`);
  await writeFn(H, "SlotLeeren", [["I", "int"]], `(fn SlotLeeren (I)
  (CallFunction|SlotSetzen :I I))`);
  await writeFn(H, "SlotKopie", [["Von", "int"], ["Nach", "int"]], `(fn SlotKopie (Von Nach)
  (CallFunction|SlotSetzen :I Nach :Mesh ${AT("SlotMesh", "Von")} :Rel ${AT("SlotRel", "Von")} :Bone ${AT("SlotBone", "Von")} :ID ${AT("SlotID", "Von")}))`);
  await call("compile_blueprint", { blueprint: { refPath: H }, warnings_as_errors: false });
  await writeFn(H, "Belegen", [["Klasse", "string"], ["ID", "name"]], `(fn Belegen (Klasse ID)
  ; Server, Hand-Gegenstand gewechselt: erst den Platz der neuen Waffe frei machen (NeuVon), dann die alte einhängen
  ; (Hüfte: links = zuletzt, bisherige links wandert nach rechts; Rücken: eine). Fackel/sonstiges: nicht an den Körper.
  (Variables|Default|SetNeuVon -1)
  (if (and (!= ID "None") (== ${AT("SlotID", 2)} ID))
    (Variables|Default|SetNeuVon 2)
    (CallFunction|SlotLeeren :I 2))
  (if (and (!= ID "None") (== ${AT("SlotID", 1)} ID))
    (Variables|Default|SetNeuVon 1)
    (CallFunction|SlotLeeren :I 1))
  (if (and (!= ID "None") (== ${AT("SlotID", 0)} ID))
    (Variables|Default|SetNeuVon 0)
    (CallFunction|SlotLeeren :I 0))
  ; Waffe, die schon aus der Schnellleiste genommen ist, kommt nicht mehr an den Körper (sonst schöbe sie eine gültige herunter)
  (bind aa (select (Utilities|Map|Contains (Container|Items|GetItemList :self (Class|BPCharacterPlayer|GetHotbarContainer :self ${OWNER})) ${V("HandID")}) ${V("HandArt")} 0))
  (Variables|Default|SetAltNach -1)
  (if (== aa 1)
    (if (!= ${AT("SlotID", 0)} "None")
      (CallFunction|SlotKopie :Von 0 :Nach 1))
    (CallFunction|SlotSetzen :I 0 :Mesh ${V("HandMesh")} :Rel ${V("HandRel")} :Bone ${V("HandBone")} :ID ${V("HandID")})
    (Variables|Default|SetAltNach 0))
  (if (or (== aa 2) (== aa 4))
    (CallFunction|SlotSetzen :I 2 :Mesh ${V("HandMesh")} :Rel ${V("HandRel")} :Bone ${V("HandBone")} :ID ${V("HandID")})
    (Variables|Default|SetAltNach 2))
  (Variables|Default|SetAltMesh ${V("HandMesh")})
  (Variables|Default|SetAltRel ${V("HandRel")})
  (Variables|Default|SetAltBone ${V("HandBone")})
  (Variables|Default|SetAltArt aa)
  (bind art (CallFunction|ArtVon :Klasse Klasse))
  (Variables|Default|SetNeuArt art)
  (Variables|Default|SetHandArt art)
  (Variables|Default|SetHandKlasse Klasse)
  (Variables|Default|SetHandID ID)
  (Variables|Default|SetHandMesh)
  (Variables|Default|SetWechsel (+ ${V("Wechsel")} 1)))`);
  await writeFn(H, "HandMerken", [["A", { class: "/Script/Engine.Actor" }], ["Mesh", { class: "/Script/Engine.SkeletalMeshComponent" }]], `(fn HandMerken (A Mesh)
  ; Server: Modell (erstes StaticMesh-Bauteil mit Modell) und Lage zum Knochen des Anhänge-Sockels merken, solange der Gegenstand in der Hand ist
  (bind bone (Components|SkinnedMesh|GetSocketBoneName :self Mesh :InSocketName (Actor|GetAttachParentSocketName :self A)))
  (bind handxf (Transformation|GetSocketTransform :self Mesh :InSocketName bone))
  (Variables|Default|SetGefunden false)
  (for c (Actor|GetComponentsByClass :self A :ComponentClass "/Script/Engine.StaticMeshComponent")
    (bind smc (Utilities|Casting|CastToStaticMeshComponent :Object c))
    (bind m (Class|StaticMeshComponent|GetStaticMesh :self smc))
    ; nur das Bauteil AshMesh (13.10.: der Bogen hat davor das Pfeil-Bauteil – am Körper hing nur ein Pfeil)
    (if (and (and (not ${V("Gefunden")}) ${OK("m")}) (Utilities|String|EqualExactly(String) (Utilities|GetObjectName smc) "AshMesh"))
      (Variables|Default|SetGefunden true)
      (Variables|Default|SetHandMesh m)
      (Variables|Default|SetHandBone bone)
      (Variables|Default|SetHandRel (Math|Transform|MakeRelativeTransform (Transformation|GetWorldTransform :self smc) handxf)))))`);
  await writeFn(H, "Abgleich", [], `(fn Abgleich ()
  ; Server: am Körper nur, was noch in der Schnellleiste liegt
  (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner)
    (:then
      (bind liste (Container|Items|GetItemList :self (Class|BPCharacterPlayer|GetHotbarContainer :self ${OWNER})))
      (if (and (!= ${AT("SlotID", 0)} "None") (not (Utilities|Map|Contains liste ${AT("SlotID", 0)})))
        (CallFunction|SlotLeeren :I 0))
      (if (and (!= ${AT("SlotID", 1)} "None") (not (Utilities|Map|Contains liste ${AT("SlotID", 1)})))
        (CallFunction|SlotLeeren :I 1))
      (if (and (!= ${AT("SlotID", 2)} "None") (not (Utilities|Map|Contains liste ${AT("SlotID", 2)})))
        (CallFunction|SlotLeeren :I 2)))
    (:CastFailed)))`);
  await writeFn(H, "ServerTakt", [], `(fn ServerTakt ()
  (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner)
    (:then
      (bind ch ${OWNER})
      (bind a (Class|BPCharacterPlayer|GetUsableItemActor :self ch))
      (bind klasse (Utilities|GetClassDisplayName :Class (Utilities|GetClass :Object a)))
      (bind (ih) (Utilities|Struct|BreakSTRItemData (Class|BPCharacterPlayer|GetUsableItem :self ch)))
      (bind (dt rn) (Utilities|Struct|BreakDataTableRowHandle ih))
      ; Wechsel an der Gegenstands-Zeile erkennen: nach dem Wegstecken bleibt der (zerstörte) Hand-Akteur im ESRPG-Verweis
      ; stehen, seine Klasse also auch – die Zeile ist dann None
      (bind leer (== rn "None"))
      (if (!= rn ${V("HandID")})
        (CallFunction|Belegen :Klasse (select leer "None" klasse) :ID rn))
      (if (not leer)
        (CallFunction|HandMerken :A a :Mesh (Class|Character|GetMesh :self ch)))
      (bind now (Utilities|Time|GetGameTimeinSeconds))
      (if (> (- now ${V("AbgleichZeit")}) 0.5)
        (Variables|Default|SetAbgleichZeit now)
        (CallFunction|Abgleich)))
    (:CastFailed)))`);
  await compile(H);
}

const CH = "(Utilities|Casting|CastToCharacter :Object (Components|GetOwner))";
const MESH = `(Class|Character|GetMesh :self ${CH})`;
const AI = `(Components|SkeletalMesh|GetAnimInstance :self ${MESH})`;
const NOW = "(Utilities|Time|GetGameTimeinSeconds)";
const MONTAGE = (idx) => `(Animation|Montage|PlaySlotAnimationasDynamicMontage :self ${AI} :Asset (Utilities|Array|Get(acopy) ${D("ZiehAnims")} ${idx}) :SlotNodeName "UpperBody" :BlendInTime ${D("ZiehEin")} :BlendOutTime 0.2 :InPlayRate ${V("Rate")} :LoopCount 1 :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt 0.0)`;
const DUCK = `(AI|Components|NavMovement|IsCrouching :self (Class|Character|GetCharacterMovement :self ${CH}))`;

// Zieh-/Wegsteck-Montagen (Start, ZiehStarten) – eigene Funktion, damit zieh_ein sie ohne den Rest von anzeige neu schreiben kann
async function ziehFunktionen() {
  await writeFn(H, "Start", [], `(fn Start ()
  ; neuer Wechsel (übertragen): Rate, Zeiten, Wegsteck-Montage der alten Waffe, Hand-Kopie. Bis zur Ablage bleibt die Anzeige stehen.
  (bind now ${NOW})
  (bind duck ${DUCK})
  (bind aa ${V("AltArt")})
  (bind na ${V("NeuArt")})
  ; Bögen (Art 4, Bogen-Plan 13.10.): eigene Zieh-Animationen 8–11 (St ziehen, St wegstecken, Cr ziehen, Cr wegstecken)
  ; Schwert Teil 2 (23.10.): Hüft-Waffen (Art 1) im Stand ziehen quer von der linken Hüfte (12 ziehen, 13 wegstecken – ESS, schwert_kampf.py ziehen)
  (bind iu (select (== aa 4) (+ 9 (select duck 2 0)) (select (and (== aa 1) (not duck)) 13 (+ (+ 4 (select duck 2 0)) (select (== aa 2) 1 0)))))
  (bind ie (select (== na 4) (+ 8 (select duck 2 0)) (select (and (== na 1) (not duck)) 12 (+ (select duck 2 0) (select (== na 2) 1 0)))))
  (bind lu (select (> aa 0) (Utilities|Array|Get(acopy) ${D("ZiehLaenge")} iu) 0.0))
  (bind le (select (> na 0) (Utilities|Array|Get(acopy) ${D("ZiehLaenge")} ie) 0.0))
  (Variables|Default|SetRate (select (and (> aa 0) (> na 0)) (/ (+ lu le) ${D("WechselDauer")}) ${D("ZiehRate")}))
  (Variables|Default|SetLetzterWechsel ${V("Wechsel")})
  (Variables|Default|SetT0 now)
  (if (> aa 0)
    ${MONTAGE("iu")}
    (Variables|Default|SetTAblage (+ now (/ (Utilities|Array|Get(acopy) ${D("ZiehGriff")} iu) ${V("Rate")})))
    (Variables|Default|SetTZiehStart (+ now (- (/ lu ${V("Rate")}) 0.1)))
    (else
      (Variables|Default|SetTAblage now)
      (Variables|Default|SetTZiehStart now)))
  (Variables|Default|SetTGriff (+ ${V("TZiehStart")} (select (> na 0) (/ (Utilities|Array|Get(acopy) ${D("ZiehGriff")} ie) ${V("Rate")}) 0.0)))
  (Variables|Default|SetZiehOffen (> na 0))
  (bind kopie (Utilities|Array|Get(acopy) ${V("Teile")} 3))
  (Transformation|AttachComponentToComponent :self kopie :Parent ${MESH} :SocketName ${V("AltBone")})
  (Transformation|SetRelativeTransform :self kopie :NewTransform ${V("AltRel")})
  (Components|StaticMesh|SetStaticMesh :self kopie :NewMesh ${V("AltMesh")}))`);
  await writeFn(H, "ZiehStarten", [], `(fn ZiehStarten ()
  (bind ie (select (== ${V("NeuArt")} 4) (+ 8 (select ${DUCK} 2 0)) (select (and (== ${V("NeuArt")} 1) (not ${DUCK})) 12 (+ (select ${DUCK} 2 0) (select (== ${V("NeuArt")} 2) 1 0)))))
  ${MONTAGE("ie")})`);
}

if (step("anzeige")) {
  // jeder Rechner: Modelle an den Plätzen (Teile 0–2) und Hand-Kopie (Teil 3), Zieh-Montagen, Griff-Moment
  await writeFn(H, "TeilNeu", [["Bone", "name"]], `(fn TeilNeu (Bone)
  ; nicht übertragenes StaticMesh-Bauteil am Körper (jeder Rechner legt seine eigenen an)
  (bind c (Utilities|Casting|CastToStaticMeshComponent :Object (Game|AddComponentbyClass :self (Components|GetOwner) :Class "/Script/Engine.StaticMeshComponent")))
  (Transformation|AttachComponentToComponent :self c :Parent ${MESH} :SocketName Bone)
  (Collision|SetCollisionEnabled :self c :NewType "NoCollision")
  (Rendering|SetVisibility :self c :bNewVisibility false)
  (Utilities|Array|Add ${V("Teile")} c))`);
  await writeFn(H, "TeileAnlegen", [], `(fn TeileAnlegen ()
  (CallFunction|TeilNeu :Bone "AshHalter_HuefteL")
  (CallFunction|TeilNeu :Bone "AshHalter_HuefteR")
  (CallFunction|TeilNeu :Bone "AshHalter_Ruecken")
  (CallFunction|TeilNeu :Bone "hand_r")
  ; Anzeige-Listen gleich mit 3 Einträgen (Clients lesen sie, bevor die erste Übertragung kommt)
  (Utilities|Array|SetArrayElem ${V("ZeigeMesh")} 2 ${V("HandMesh")} true)
  (Utilities|Array|SetArrayElem ${V("ZeigeRel")} 2 ${V("AltRel")} true)
  (Utilities|Array|SetArrayElem ${V("ZeigeBone")} 2 "None" true)
  (Variables|Default|SetZeigen true))`);
  await ziehFunktionen();
  await writeFn(H, "ZeigeUebernehmen", [["I", "int"], ["Halten", "bool"]], `(fn ZeigeUebernehmen (I Halten)
  ; übertragenen Platz anzeigen – außer dem Platz, aus dem gerade gezogen wird (zeigt die Waffe bis zum Griff)
  (if (and (not Halten) (> (Utilities|Array|Length ${V("SlotMesh")}) I))
    (Utilities|Array|SetArrayElem ${V("ZeigeMesh")} I ${AT("SlotMesh", "I")} true)
    (Utilities|Array|SetArrayElem ${V("ZeigeRel")} I ${AT("SlotRel", "I")} true)
    (Utilities|Array|SetArrayElem ${V("ZeigeBone")} I ${AT("SlotBone", "I")} true)))`);
  await writeFn(H, "TeilZeigen", [["I", "int"]], `(fn TeilZeigen (I)
  ; 13.10. mittags: eigener Sockel je Waffe und Platz (AshHalter_L_/R_/Ruecken_<Name>, bewegung_setup.py halter_item_sockel) –
  ; das Modell hängt ohne Versatz daran (Skelett-Editor-Vorschau = Spiel). Ohne eigenen Sockel: Platz-Sockel + LageXF/LageXFR.
  (bind c (Utilities|Array|Get(acopy) ${V("Teile")} I))
  (bind m (Utilities|Array|Get(acopy) ${V("ZeigeMesh")} I))
  (bind li (Utilities|Array|FindItem ${D("LageMesh")} m))
  (bind nm (select (and (>= li 0) (> (Utilities|Array|Length ${D("LageName")}) li)) (Utilities|Array|Get(acopy) ${D("LageName")} (select (>= li 0) li 0)) ""))
  (bind eigen (Utilities|String|Append (Utilities|String|Append "AshHalter_" (select (== I 0) "L_" (select (== I 1) "R_" "Ruecken_"))) nm))
  (bind hat (and (Utilities|String|NotEqualExactly(String) nm "") (Transformation|DoesSocketExist :self ${MESH} :InSocketName (Utilities|String|StringToName eigen))))
  (bind sock (select hat eigen (select (== I 0) "AshHalter_HuefteL" (select (== I 1) "AshHalter_HuefteR" "AshHalter_Ruecken"))))
  ; 18.10. (ein Rücken-Sockel für alle Bögen): mit eigenem Sockel ohne Versatz, aber mit dem Maßstab des Modells aus LageXF
  ; (Grundbogen 0,8 – vorher steckte der Maßstab im eigenen Sockel)
  (bind lxf (select (< li 0) (Math|Transform|MakeTransform) (Utilities|Array|Get(acopy) ${D("LageXF")} (select (>= li 0) li 0))))
  (bind (lort ldreh lmass) (Math|Transform|BreakTransform lxf))
  (if (or (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Class|StaticMeshComponent|GetStaticMesh :self c)) (Utilities|GetObjectName m))
          (Utilities|String|NotEqualExactly(String) sock (select (> (Utilities|Array|Length ${V("ZeigeSock")}) I) (Utilities|Array|Get(acopy) ${V("ZeigeSock")} I) "")))
    (Components|StaticMesh|SetStaticMesh :self c :NewMesh m)
    (Transformation|AttachComponentToComponent :self c :Parent ${MESH} :SocketName (Utilities|String|StringToName sock))
    (Transformation|SetRelativeTransform :self c :NewTransform (select hat (Math|Transform|MakeTransform :Scale lmass)
      (select (< li 0) (Math|Transform|MakeTransform) (select (and (== I 1) (> (Utilities|Array|Length ${D("LageXFR")}) li))
        (Utilities|Array|Get(acopy) ${D("LageXFR")} (select (>= li 0) li 0)) (Utilities|Array|Get(acopy) ${D("LageXF")} (select (>= li 0) li 0))))))
    (Utilities|Array|SetArrayElem ${V("ZeigeSock")} I sock true))
  (Rendering|SetVisibility :self c :bNewVisibility (and ${V("Zeigen")} ${OK("m")})))`);
  await writeFn(H, "HaltungKippen", [], `(fn HaltungKippen ()
  ; Referenz waffen-am-koerper-ohne-durchdringen.md Weg 2: im Ducken/Sitzen kippen die Hüft-Waffen weich nach hinten (Becken kippt dort
  ; nach vorn, die Waffen gingen sonst durch Oberschenkel und Boden). Drehung um die Rechts-Achse der Figur am Sockel; Stellknöpfe KippDuck/KippSitz (Grad)
  (bind ziel (select (Class|BPAshPlayerCharacter|GetAshSitzt :self (Utilities|Casting|CastToBP_AshPlayerCharacter :Object (Components|GetOwner))) ${D("KippSitz")}
    (select ${DUCK} ${D("KippDuck")} 0.0)))
  (Variables|Default|SetKippWinkel (Math|Interpolation|FInterpTo ${V("KippWinkel")} ziel (Utilities|Time|GetWorldDeltaSeconds) 6.0))
  (bind achse (Transformation|GetActorRightVector :self (Components|GetOwner)))
  (bind dreh (Math|Vector|RotatorfromAxisandAngle achse ${V("KippWinkel")}))
  (bind c0 (Utilities|Array|Get(acopy) ${V("Teile")} 0))
  (bind c1 (Utilities|Array|Get(acopy) ${V("Teile")} 1))
  (Transformation|SetWorldRotation :self c0 :NewRotation (Math|Rotator|CombineRotators (Transformation|GetSocketRotation :self ${MESH} :InSocketName (Utilities|String|StringToName (select (> (Utilities|Array|Length ${V("ZeigeSock")}) 0) (Utilities|Array|Get(acopy) ${V("ZeigeSock")} 0) "AshHalter_HuefteL"))) dreh))
  (Transformation|SetWorldRotation :self c1 :NewRotation (Math|Rotator|CombineRotators (Transformation|GetSocketRotation :self ${MESH} :InSocketName (Utilities|String|StringToName (select (> (Utilities|Array|Length ${V("ZeigeSock")}) 1) (Utilities|Array|Get(acopy) ${V("ZeigeSock")} 1) "AshHalter_HuefteR"))) dreh)))`);
  await writeFn(H, "Anzeigen", [], `(fn Anzeigen ()
  (bind now ${NOW})
  (if (>= now ${V("TAblage")})
    (CallFunction|ZeigeUebernehmen :I 0 :Halten (and (< now ${V("TGriff")}) (== ${V("NeuVon")} 0)))
    (CallFunction|ZeigeUebernehmen :I 1 :Halten (and (< now ${V("TGriff")}) (== ${V("NeuVon")} 1)))
    (CallFunction|ZeigeUebernehmen :I 2 :Halten (and (< now ${V("TGriff")}) (== ${V("NeuVon")} 2))))
  (CallFunction|TeilZeigen :I 0)
  (CallFunction|TeilZeigen :I 1)
  (CallFunction|TeilZeigen :I 2)
  (Rendering|SetVisibility :self (Utilities|Array|Get(acopy) ${V("Teile")} 3) :bNewVisibility (and (> ${V("AltArt")} 0) (< now ${V("TAblage")}))))`);
  await writeFn(H, "HandSicht", [], `(fn HandSicht ()
  ; neue Waffe erst im Griff-Moment sichtbar (nur auf diesem Rechner: Wurzel-Bauteil samt Kindern, z. B. Fackel-Licht)
  (bind a (Class|BPCharacterPlayer|GetUsableItemActor :self ${OWNER}))
  (bind weg (and (> ${V("NeuArt")} 0) (< ${NOW} ${V("TGriff")})))
  (if (and weg ${OK("a")})
    (Development|SetHiddeninGame :self (Class|Actor|GetRootComponent :self a) :NewHidden true :bPropagateToChildren true)
    (Variables|Default|SetVersteckt a))
  (if (and (not weg) ${OK(V("Versteckt"))})
    (Development|SetHiddeninGame :self (Class|Actor|GetRootComponent :self ${V("Versteckt")}) :NewHidden false :bPropagateToChildren true)
    (Variables|Default|SetVersteckt)))`);
  await writeFn(H, "IKRechnen", [], `(fn IKRechnen ()
  ; Hand-Ziel für Hüft-Plätze (ABP_AshFigur Two Bone IK): Glocke um den Griff- (Ziehen) bzw. Ablege-Moment (Wegstecken),
  ; 0,3 s davor ansteigend, 0,25 s danach abfallend; Ziel = gedachte Hand des Platzes (Becken × SlotPose)
  (bind now ${NOW})
  (bind tg ${V("TGriff")})
  (bind ta ${V("TAblage")})
  (bind bz (select (< now tg) (Math|Float|Clamp(Float) (- 1.0 (/ (- tg now) 0.3)) 0.0 1.0) (Math|Float|Clamp(Float) (- 1.0 (/ (- now tg) 0.25)) 0.0 1.0)))
  (bind bw (select (< now ta) (Math|Float|Clamp(Float) (- 1.0 (/ (- ta now) 0.3)) 0.0 1.0) (Math|Float|Clamp(Float) (- 1.0 (/ (- now ta) 0.25)) 0.0 1.0)))
  (bind nv ${V("NeuVon")})
  (bind an (select (== ${V("NeuArt")} 1) bz 0.0))
  (bind aw (select (and (== ${V("AltArt")} 1) (and (>= ${V("AltNach")} 0) (< ${V("AltNach")} 2))) bw 0.0))
  (bind p (select (> an aw) (select (and (>= nv 0) (< nv 2)) nv 0) (select (== ${V("AltNach")} 1) 1 0)))
  (bind ziel (Transformation|GetSocketLocation :self ${MESH} :InSocketName (select (== p 1) "AshHalter_HuefteR" "AshHalter_HuefteL")))
  (bind abp (Utilities|Casting|CastToABP_AshFigur :Object ${AI}))
  (Class|ABPAshFigur|SetAshIKZiel :self abp :AshIKZiel ziel)
  (Class|ABPAshFigur|SetAshIKAlpha :self abp :AshIKAlpha (* ${D("HueftIK")} (select (> an aw) an aw))))`);
  await writeFn(H, "Takt", [], `(fn Takt ()
  (if (== (Utilities|Array|Length ${V("Teile")}) 4)
    (if (!= ${V("Wechsel")} ${V("LetzterWechsel")})
      (CallFunction|Start))
    (if (and ${V("ZiehOffen")} (>= ${NOW} ${V("TZiehStart")}))
      (Variables|Default|SetZiehOffen false)
      (CallFunction|ZiehStarten))
    (CallFunction|Anzeigen)
    (CallFunction|HandSicht)
    (CallFunction|IKRechnen)))`);
  await compile(H);
}

if (step("einstellung")) {
  // „Waffen am Körper zeigen“ (nur dieser Rechner): Feld AshShowHolster in BP_AshSettingsSave (Slot AshSettings), jede Sekunde gelesen.
  // ponytail: Lesen von der Platte 1×/s; besser später über BFL_AshSettings.ApplyAshValues an die Figuren schieben.
  const SAVE = "/Game/Ash/Core/BP_AshSettingsSave.BP_AshSettingsSave";
  if (!(await call("list_variables", { blueprint: { refPath: SAVE } })).includes("AshShowHolster"))
    await call("add_variable", { blueprint: { refPath: SAVE }, name: "AshShowHolster", type_name: "bool" });
  await call("compile_blueprint", { blueprint: { refPath: SAVE }, warnings_as_errors: false });
  // Setzen für Menüzeile/Prüfung: BFL_AshSettings.SetShowHolster(bOn) merkt den Wert im Slot AshSettings
  const BFL = "/Game/Ash/Core/BFL_AshSettings.BFL_AshSettings";
  await writeFn(BFL, "SetShowHolster", [["bOn", "bool"]], `(fn SetShowHolster (bOn)
  (bind s (CallFunction|LoadSettings))
  (Class|BPAshSettingsSave|SetAshShowHolster :self s :AshShowHolster bOn)
  (SaveGame|SaveGameToSlot s "AshSettings"))`);
  await compile(BFL);
  await writeFn(H, "EinstellungLesen", [], `(fn EinstellungLesen ()
  (bind now ${NOW})
  (if (> (- now ${V("ZeigenZeit")}) 1.0)
    (Variables|Default|SetZeigenZeit now)
    (bind s (Class|BFLAshSettings|LoadSettings))
    (Variables|Default|SetZeigen (Class|BPAshSettingsSave|GetAshShowHolster :self s))))`);
  await writeFn(H, "Takt", [], `(fn Takt ()
  (if (== (Utilities|Array|Length ${V("Teile")}) 4)
    (if (!= ${V("Wechsel")} ${V("LetzterWechsel")})
      (CallFunction|Start))
    (if (and ${V("ZiehOffen")} (>= ${NOW} ${V("TZiehStart")}))
      (Variables|Default|SetZiehOffen false)
      (CallFunction|ZiehStarten))
    (CallFunction|EinstellungLesen)
    (CallFunction|Anzeigen)
    (CallFunction|HaltungKippen)
    (CallFunction|HandSicht)
    (CallFunction|IKRechnen)))`);
  await compile(H);
}

if (step("ereignisse")) {
  // Ereignis-Graph: Bauteil repliziert, Plätze auf 3 (Server), Takt (Server-Teil nur mit Autorität; lokaler Teil ab Task 3)
  const graph = { refPath: `${H}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  const gn = await graphNames(H);
  const lokal = gn.includes("Takt") ? "\n  (CallFunction|Takt)" : "";
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (Components|SetIsReplicated :ShouldReplicate true)${gn.includes("TeileAnlegen") ? "\n  (CallFunction|TeileAnlegen)" : ""}
  (if (Networking|HasAuthority :self (Components|GetOwner))
    (CallFunction|SlotLeeren :I 2)
    (CallFunction|SlotLeeren :I 1)
    (CallFunction|SlotLeeren :I 0)
    (Variables|Default|SetHandKlasse "None")))

(event EventTick (DeltaSeconds)
  (if (Networking|HasAuthority :self (Components|GetOwner))
    (CallFunction|ServerTakt))${lokal})` });
  await compile(H);
}


// 20.10. (Handtest Befund 2, check_bogen erstladen_diag): beim Ausrüsten des Bogens springt die Grundhaltung unter der Zieh-Montage in einem
// Bild um (Bogenhand 70 cm), die Montage war mit 0,15 s Einblendung erst zu 10–20 % da. Stellknopf ZiehEin (Ash|Halterung, 0,05 s):
// die Montage deckt die Arme fast sofort, ihr erstes Bild liegt nah an der Grundhaltung.
if (step("zieh_ein")) {
  await ensureVars(H, [["ZiehEin", "float", daten]]);
  await compile(H);
  await ziehFunktionen();
  await compile(H);
  console.log("ASH-HOLSTER zieh_ein eingebaut (Start, ZiehStarten mit BlendInTime ZiehEin)");
}
