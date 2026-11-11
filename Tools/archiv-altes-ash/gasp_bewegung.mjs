// GASP-Bewegung als Mischform (Plan docs/superpowers/plans/2026-10-11-gasp-bewegung-mischform.md), Blueprint-Schritte per DSL.
// Aufruf (Editor offen, kein Play):  node Tools/gasp_bewegung.mjs gehirn|abp|drehung|schritte
// Vorlage: Probe-Werkzeug gasp_spike.mjs (Zweig spike-gasp). Vendor/GASP ist git-ignoriert -> Schritt "gehirn" nach jedem
// Wiederherstellen von Vendor/GASP erneut ausführen (docs/reference/gasp-einbau.md).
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
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
const link = async (a, ao, an, b, bi, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ao.output_pins, an)), input_pin: pin(b, "in", idx(bi.input_pins, bn)) });

const GASPABP = "/Game/Vendor/GASP/Blueprints/SandboxCharacter_CMC_ABP.SandboxCharacter_CMC_ABP";

// GASPs Gehirn liest die Werte direkt aus der Figur statt über BPI_SandboxCharacter_Pawn (Schnittstelle lässt sich per Skript
// nicht an BP_AshPlayerCharacter hängen). Werte wie GASPs SandboxCharacter_CMC.Get_PropertiesForAnimation.
// Enum-Werte = Reihenfolge: MovementMode 0 OnGround, 1 InAir; Stance 0 Stand, 1 Crouch; RotationMode 0 OrientToMovement,
// 1 Strafe, 2 Aim; Gait 0 Walk, 1 Run, 2 Sprint (Grenzen 300/520 zwischen ESRPGs Tempi 250/450/600).
// RotationMode: "fest" = immer 0 (Task 1–3), "figur" = Variable AshGASPRotationMode der Ash-Figur (Task 4, Drehung wie Souls).
// Die Chooser-Tabellen von GASP verlangen genau die Klasse SandboxCharacter_CMC_ABP -> das Original in Vendor/GASP wird angepasst.
async function gehirn(mode = "fest") {
  const graph = { refPath: `${GASPABP}:Update_PropertiesFromCharacter` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  const rot = mode === "figur"
    ? `(Utilities|Enum|BytetoEnumE_RotationMode (Class|BPAshPlayerCharacter|GetAshGASPRotationMode :self ash))`
    : `(Utilities|Enum|BytetoEnumE_RotationMode 0)`;
  const castAsh = mode === "figur"
    ? `(bind ash (Utilities|Casting|CastToBP_AshPlayerCharacter :Object (Animation|TryGetPawnOwner)))\n      ` : "";
  await call("write_graph_dsl", { graph, code: `(fn Update_PropertiesFromCharacter ()
  (Utilities|Casting|CastToCharacter :Object (Animation|TryGetPawnOwner)
    (:then
      (bind ch (Utilities|Casting|CastToCharacter :Object (Animation|TryGetPawnOwner)))
      ${castAsh}(bind cmc (Class|Character|GetCharacterMovement :self ch))
      (bind vel (Transformation|GetVelocity :self ch))
      (bind speed (Math|Vector|VectorLengthXY vel))
      (bind props (Utilities|Struct|MakeSCharacterPropertiesforAnimation
        (Utilities|Struct|MakeSPlayerInputState)
        (Utilities|Enum|BytetoEnumE_MovementMode (select (AI|Components|NavMovement|IsFalling :self cmc) 1 0))
        (Utilities|Enum|BytetoEnumE_GASPStance (select (AI|Components|NavMovement|IsCrouching :self cmc) 1 0))
        ${rot}
        (Utilities|Enum|BytetoEnumE_Gait (select (> speed 520.0) 2 (select (> speed 300.0) 1 0)))
        (Utilities|Enum|BytetoEnumE_MovementDirection 0)
        (Transformation|GetActorTransform :self ch)
        vel
        (Pawn|Components|CharacterMovement|GetCurrentAcceleration :self cmc)
        (Pawn|Components|CharacterMovement|GetMaxAcceleration :self cmc)
        (Class|CharacterMovementComponent|GetBrakingDecelerationWalking :self cmc)
        (Transformation|GetActorRotation :self ch)
        (Pawn|GetBaseAimRotation :self ch)
        false
        "0,0,0"
        0.0
        "0,0,1"
        (- (Transformation|GetActorLocation :self ch) "0,0,90")))
      (Variables|EssentialValues|SetCharacterProperties props))))` });
  await call("compile_blueprint", { blueprint: { refPath: GASPABP }, warnings_as_errors: false });
  console.log(`ASH-GASPBEW Gehirn liest die Figur direkt (RotationMode ${mode}), kompiliert`);
  console.log(await call("read_graph_dsl", { graph }));
}

// ---- Task 3: ABP_AshPlayer_MH (Kopie von ABP_Jess_MH) bekommt GASPs Grundbewegung.
// abp1: Variable Puppet, Puppen-Suche im EventGraph (bei InitializeAnimation ist die Puppe noch nicht angemeldet -> im Update suchen,
//       nur solange sie fehlt), Knoten RetargetPoseFromMesh -> SaveCachedPose (Name/Einstellungen danach per gasp_abp_props.py)
// abp2: GetPuppet an den Quell-Pin (erst nach dem Neuladen sichtbar), Zustände der MainStateMachine geben 'GASPPose' aus
const MYABP = "/Game/Ash/Characters/Animations/GASP/ABP_AshPlayer_MH.ABP_AshPlayer_MH";
const SM = "AnimGraph.AnimGraphNode_StateMachine_1.MainStateMachine";

async function abp1() {
  const blueprint = { refPath: MYABP };
  if (!(await call("list_variables", { blueprint })).includes("Puppet"))
    await call("add_object_variable", { blueprint, name: "Puppet", object_class: { refPath: "/Script/Engine.SkeletalMeshComponent" }, container_type: null });
  // Puppen-Suche als eigene Funktion (DSL: Anweisungen NACH einem if/IsValid-Makro werden nicht angehängt – 12.10. ging so
  // UpdateVariables verloren). EventGraph = Original + ein Aufruf davor.
  const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  const fg = { refPath: `${MYABP}:AshFindPuppet` };
  if (!graphs.includes("AshFindPuppet")) await call("add_function_graph", { blueprint, graph_name: "AshFindPuppet" });
  else for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  // ponytail: sucht jedes Bild (ein Array je Figur und Bild); erst nötig zu cachen, wenn Bildrate leidet
  await call("write_graph_dsl", { graph: fg, code: `(fn AshFindPuppet ()
  (bind list (Actor|GetComponentsbyTag :self (Animation|GetOwningActor) :ComponentClass "/Script/Engine.SkeletalMeshComponent" :Tag "GASPPuppet"))
  (if (> (Utilities|Array|Length list) 0)
    (Utilities|Casting|CastToSkeletalMeshComponent :Object (Utilities|Array|Get(acopy) list 0)
      (:then
        (Variables|Default|SetPuppet (Utilities|Casting|CastToSkeletalMeshComponent :Object (Utilities|Array|Get(acopy) list 0)))))))` });
  const eg = { refPath: `${MYABP}:EventGraph` };
  for (const n of await call("find_nodes", { graph: eg, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: eg, code: `(event EventBlueprintInitializeAnimation
  (bind _ascharacter (Utilities|Casting|CastToCharacter (Animation|TryGetPawnOwner)))
  (Variables|Default|SetCharacter _ascharacter))

(event EventBlueprintUpdateAnimation (DeltaTimeX)
  (CallFunction|AshFindPuppet)
  (Utilities|IsValid (Variables|Default|GetCharacter)
    (:"Is Valid"
      (CallFunction|UpdateVariables))))` });
  const graph = { refPath: `${MYABP}:AnimGraph` };
  const have = await call("find_nodes", { graph, title: "" });
  if (!have.some(n => /RetargetPoseFromMesh/.test(n.refPath))) {
    const rt = await call("create_node", { graph, type_id: "Misc.|RetargetPoseFromMesh", pos: { x: -2600, y: -900 } });
    const sv = await call("create_node", { graph, type_id: "Animation|CachedPoses|NewSavecachedpose...", pos: { x: -2200, y: -900 } });
    const [rti, svi] = await Promise.all([rt, sv].map(info));
    await link(rt, rti, rti.output_pins[0].name, sv, svi, svi.input_pins[0].name);
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-GASPBEW abp1: Puppen-Suche + Umrechnen -> Zwischenspeicher angelegt");
  console.log(await call("read_graph_dsl", { graph: eg }));
}

async function abp2() {
  const blueprint = { refPath: MYABP };
  const graph = { refPath: `${MYABP}:AnimGraph` };
  const nodes = await call("find_nodes", { graph, title: "" });
  const rt = nodes.find(n => /RetargetPoseFromMesh/.test(n.refPath));
  const rti = await info(rt);
  const src = rti.input_pins.find(p => p.name === "SourceMeshComponent");
  if (!src) throw new Error(`Quell-Pin fehlt (gasp_abp_props.py zuerst): ${rti.input_pins.map(p => p.name)}`);
  if (!src.connected_pins?.length) {
    const gp = await call("create_node", { graph, type_id: "Variables|Default|GetPuppet", pos: { x: -2900, y: -800 } });
    const gpi = await info(gp);
    await link(gp, gpi, gpi.output_pins[0].name, rt, rti, "SourceMeshComponent");
  }
  // Weiche hinter der MainStateMachine (Zustandsgraphen lassen sich per Werkzeug nicht bestücken: create_node in einem
  // Zustand -> "Cannot cast AnimStateNode to Blueprint", 12.10.): schwimmt die Figur -> alte Maschine (Zustand Swimming),
  // sonst GASPs Pose. Stehen/Gehen/Ducken/Sprung der alten Maschine laufen dann ins Leere (nicht ausgewertet).
  const smNode = nodes.find(n => /AnimGraphNode_StateMachine_1$/.test(n.refPath));
  const slot = nodes.find(n => /AnimGraphNode_Slot_3$/.test(n.refPath));
  const sli = await info(slot);
  const fed = sli.input_pins.find(p => p.name === "Source").connected_pins?.[0]?.node?.refPath ?? "";
  if (!/StateMachine_1$/.test(fed)) {
    console.log("ASH-GASPBEW abp2: Weiche schon eingebaut (Slot_3 hängt an", fed.split(".").pop(), ")");
  } else {
    const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
    const sw = await make("Animation|Blends|BlendPosesbybool", -1500, -400);
    const use = await make("Animation|CachedPoses|Usecachedpose'GASPPose'", -1900, -300);
    const swim = await make("Variables|Default|GetIsSwimming", -1900, -500);
    const [swi, ui, smi, swmi] = await Promise.all([sw, use, smNode, swim].map(info));
    console.log("ASH-GASPBEW Weiche-Pins:", swi.input_pins.map(p => p.name).join(","));
    await link(smNode, smi, smi.output_pins[0].name, sw, swi, "BlendPose_0");   // wahr = schwimmt
    await link(use, ui, ui.output_pins[0].name, sw, swi, "BlendPose_1");
    await link(swim, swmi, swmi.output_pins[0].name, sw, swi, "bActiveValue");
    await link(sw, await info(sw), (await info(sw)).output_pins[0].name, slot, sli, "Source");
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-GASPBEW abp2: Weiche Schwimmen/GASP eingebaut, kompiliert");
}

// ---- Task 4: Drehung "wie Souls" an BP_AshPlayerCharacter (überschreibt ESRPGs UpdateCharacterRotation, läuft jedes Bild auf
// allen Rechnern). ESRPG drehte nur auf dem Server weich zur Kamera (RInterpTo 5) außer bei IsBlockRotation.
// Frei: in Laufrichtung (GASP). Zur Kamera (Controller-Drehung): Ich-Sicht, Anvisieren, Blocken, Zielen. Drehrate 0 bei ESRPGs
// Sperren IsBlockRotation, IsSleep oder ShouldUpdateCharacterRotation = aus (Review 12.10.).
// AshGASPRotationMode für GASPs Gehirn: 0 Laufrichtung, 1 Strafe, 2 Zielen. Körper rechnet nach der Puppe (Messung 11.10.).
const CHAR = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
async function drehung() {
  // 15.10.: VERALTET – kennt noch die GASP-Puppe; leerte AshGASPMove beim Neuschreiben. Mehrere Skripte bauen an AshGASPMove
  // (add_kampf drehung/drehung2, AshKomboLenken, Wasser-Beschleunigung) -> nicht neu schreiben, gezielt ändern.
  throw new Error("drehung ist veraltet und würde AshGASPMove leeren – nicht mehr verwenden");
  const blueprint = { refPath: CHAR };
  if (!(await call("list_variables", { blueprint })).includes("AshGASPRotationMode"))
    await call("add_variable", { blueprint, name: "AshGASPRotationMode", type_name: "byte" });
  const graphs = (await call("list_graphs", { blueprint })).map(g => g.refPath.split(":").pop());
  const fgraph = { refPath: `${CHAR}:AshGASPMove` };
  if (!graphs.includes("AshGASPMove")) await call("add_function_graph", { blueprint, graph_name: "AshGASPMove" });
  else for (const n of await call("find_nodes", { graph: fgraph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: fgraph, code: `(fn AshGASPMove ()
  (Components|Tick|AddTickPrerequisiteComponent :self (Variables|Character|GetMesh) :PrerequisiteComponent (Variables|Default|GetGASPPuppet))
  (bind cmc (Variables|Character|GetCharacterMovement))
  (bind cam (Variables|Default|GetAshCameraMode))
  (bind locked (Class|ACAshCameraMode|IsLockedOn :self cam))
  (bind aim (Variables|State|Interactions|GetShouldAiming))
  (bind strafe (or (or (Class|ACAshCameraMode|GetFirstPerson :self cam) locked) (or (Variables|State|Interactions|GetShouldBlocking) aim)))
  (Variables|Default|SetAshGASPRotationMode (select aim 2 (select strafe 1 0)))
  (Class|CharacterMovementComponent|SetUseControllerDesiredRotation strafe cmc)
  (Class|CharacterMovementComponent|SetOrientRotationtoMovement (not strafe) cmc)
  (if (or (or (Variables|State|Interactions|GetIsBlockRotation) (Variables|State|Interactions|GetIsSleep)) (not (Variables|State|Interactions|GetShouldUpdateCharacterRotation)))
    (Class|CharacterMovementComponent|SetRotationRate "0.000000,0.000000,0.000000" cmc)
    (else
      (if (AI|Components|NavMovement|IsFalling cmc)
        (Class|CharacterMovementComponent|SetRotationRate "0.000000,200.000000,0.000000" cmc)
        (else
          (Class|CharacterMovementComponent|SetRotationRate "0.000000,540.000000,0.000000" cmc)))))
  ; S7even 15.10. „Strg soll mich unten halten“: im Wasser 1600 – mit 800 war der Tauchschub (ESRPG AddMovementInput 0,0,-1) schwächer
  ; als der Auftrieb ganz unter Wasser (1,5 x Schwerkraft 1,75 = ~860 cm/s²), die Figur blieb stehen und stieg
  (Class|CharacterMovementComponent|SetMaxAcceleration (select (Movement|IsSwimming :self cmc) 1600.0 800.0) cmc)
  (Class|CharacterMovementComponent|SetGroundFriction 5.0 cmc)
  (Class|CharacterMovementComponent|SetBrakingDecelerationWalking (select (> (Math|Vector|VectorLength (Pawn|Components|CharacterMovement|GetCurrentAcceleration :self cmc)) 0.0) 500.0 2000.0) cmc))` });
  const graph = { refPath: `${CHAR}:EventGraph` };
  if (!(await call("find_nodes", { graph, title: "AshGASPMove" })).length) {
    const ev = await call("add_event", { blueprint, event_name: "UpdateCharacterRotation", position: { x: 0, y: 2400 } });
    const fn = await call("create_node", { graph, type_id: "CallFunction|AshGASPMove", pos: { x: 450, y: 2400 } });
    const ei = await info(ev), fi = await info(fn);
    await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-GASPBEW drehung: Souls-Regel an BP_AshPlayerCharacter, kompiliert");
  console.log(await call("read_graph_dsl", { graph: fgraph }));
}

// ---- Task 5: Fußschritt-Brücke. GASPs Eltern-Marke BP_AnimNotify_FoleyEvent (alle GASP-Fußmarken erben) ruft jetzt ESRPGs
// BP_FootstepComponent.TryToPlayFootstep (Untergrund, 3D-Ton, Abdruck, Partikel) statt GASPs Foley. Vorher spielte sie ohne
// AC_FoleyEvents an der Figur einen 2D-Ton (überall gleich laut, auch für fremde Figuren). Seite NONE (Sprung/Landung) -> kein Schritt.
// ponytail: Handplant-Marken haben auch eine Seite und lösen einen Schritt aus; erst trennen, wenn Klettern/Traversal kommt.
const FOLEY = "/Game/Vendor/GASP/Blueprints/AnimNotifies/BP_AnimNotify_FoleyEvent.BP_AnimNotify_FoleyEvent";
async function schritte() {
  const graph = { refPath: `${FOLEY}:Received_Notify` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(fn Received_Notify (MeshComp Animation EventReference)
  (bind owner (Components|GetOwner MeshComp))
  (bind side (Variables|Default|GetSide))
  (bind speed (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self owner)))
  (if (and (not (Utilities|Animation|Notifies|IsBlendingOut EventReference)) (Utilities|Enum|NotEqual(Enum) side (Utilities|Enum|BytetoEnumE_FoleyEventSide 0)))
    (for c (Actor|GetComponentsByClass owner "/Game/EasySurvivalRPG/Blueprints/Components/BP_FootstepComponent.BP_FootstepComponent_C")
      (FootstepComponent|Footsteps|TrytoPlayFootstep c
        (select (Utilities|Enum|Equal(Enum) side (Utilities|Enum|BytetoEnumE_FoleyEventSide 1)) "foot_l" "foot_r")
        (Utilities|Enum|BytetoEnumE_FootstepType (select (> speed 520.0) 3 (select (> speed 300.0) 2 1)))
        true true)))
  (return true))` });
  await call("compile_blueprint", { blueprint: { refPath: FOLEY }, warnings_as_errors: false });
  console.log("ASH-GASPBEW schritte: GASP-Fußmarken -> ESRPG-Fußschritte, kompiliert");
  console.log(await call("read_graph_dsl", { graph }));
}

// ---- Handtest 12.10. (S7even: „Rennen sieht aus wie ein Kind, Oberkörper passt nicht, steif“): ESRPGs Haltungsschicht
// (LayeredBoneBlend_0/_3, ab pelvis Tiefe 4) legte auch ohne Gegenstand die Jess-Oberkörper-Mischräume über GASPs Beine.
// abp3: Weiche hinter BlendListByBool_0: AshUseStanceLayer = Gegenstand in der Hand (Stance != COMMON) oder Montage läuft
// (Angriff/Benutzen) -> ESRPG wie bisher, sonst ganzer Körper aus MainPose (= GASP). Wert setzt AshFindPuppet jedes Bild.
async function abp3() {
  const blueprint = { refPath: MYABP };
  if (!(await call("list_variables", { blueprint })).includes("AshUseStanceLayer"))
    await call("add_variable", { blueprint, name: "AshUseStanceLayer", type_name: "bool" });
  const fg = { refPath: `${MYABP}:AshFindPuppet` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: fg, code: `(fn AshFindPuppet ()
  (Variables|Default|SetAshUseStanceLayer (or (Variables|Default|GetIsMontagePlaying) (Utilities|Enum|NotEqual(Enum) (Variables|Default|GetStance) (Utilities|Enum|BytetoEnumE_Stance 0))))
  (bind list (Actor|GetComponentsbyTag :self (Animation|GetOwningActor) :ComponentClass "/Script/Engine.SkeletalMeshComponent" :Tag "GASPPuppet"))
  (if (> (Utilities|Array|Length list) 0)
    (Utilities|Casting|CastToSkeletalMeshComponent :Object (Utilities|Array|Get(acopy) list 0)
      (:then
        (Variables|Default|SetPuppet (Utilities|Casting|CastToSkeletalMeshComponent :Object (Utilities|Array|Get(acopy) list 0)))))))` });
  const graph = { refPath: `${MYABP}:AnimGraph` };
  const nodes = await call("find_nodes", { graph, title: "" });
  const blb0 = nodes.find(n => /AnimGraphNode_BlendListByBool_0$/.test(n.refPath));
  const knot = nodes.find(n => /K2Node_Knot_3$/.test(n.refPath));
  const ki = await info(knot);
  const fed = ki.input_pins[0].connected_pins?.[0]?.node?.refPath ?? "";
  if (!/BlendListByBool_0$/.test(fed)) {
    console.log("ASH-GASPBEW abp3: Weiche schon eingebaut (Knot_3 hängt an", fed.split(".").pop(), ")");
  } else {
    const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
    const sw = await make("Animation|Blends|BlendPosesbybool", -900, -1400);
    const main = await make("Animation|CachedPoses|Usecachedpose'MainPose'", -1300, -1300);
    const v = await make("Variables|Default|GetAshUseStanceLayer", -1300, -1500);
    const [swi, bi, mi, vi] = await Promise.all([sw, blb0, main, v].map(info));
    await link(blb0, bi, bi.output_pins[0].name, sw, swi, "BlendPose_0");   // wahr = ESRPG-Haltungsschicht
    await link(main, mi, mi.output_pins[0].name, sw, swi, "BlendPose_1");
    await link(v, vi, vi.output_pins[0].name, sw, swi, "bActiveValue");
    const swi2 = await info(sw);
    await call("connect_pins", { output_pin: pin(sw, "out", 0), input_pin: pin(knot, "in", 0) });
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-GASPBEW abp3: ohne Gegenstand ganzer Körper GASP, kompiliert");
}

// abp4 (nach abp3; Handtest 12.10.: Prüffigur trägt standardmäßig die Fackel -> ESRPG-Oberkörper blieb): drei Fälle
//   Montage läuft (Angriff/Benutzen)      -> ESRPG-Haltungsschicht wie bisher (BlendListByBool_0, ab Becken)
//   Gegenstand in der Hand, keine Montage -> GASP-Körper, nur die Arme (ab Schlüsselbein) aus ESRPGs Haltungspose
//   nichts in der Hand                    -> ganzer Körper GASP
// AshUseStanceLayer = Montage läuft; AshHasItem = Stance != COMMON (beide setzt AshFindPuppet jedes Bild).
// Die Arm-Schicht nimmt dieselbe Haltungspose wie LayeredBoneBlend_0 (Ausgang von dessen BlendPoses_0-Quelle);
// Knochenfilter setzt gasp_abp_props.py arme.
async function abp4() {
  const blueprint = { refPath: MYABP };
  if (!(await call("list_variables", { blueprint })).includes("AshHasItem"))
    await call("add_variable", { blueprint, name: "AshHasItem", type_name: "bool" });
  const fg = { refPath: `${MYABP}:AshFindPuppet` };
  for (const n of await call("find_nodes", { graph: fg, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: fg, code: `(fn AshFindPuppet ()
  (Variables|Default|SetAshUseStanceLayer (Variables|Default|GetIsMontagePlaying))
  (Variables|Default|SetAshHasItem (Utilities|Enum|NotEqual(Enum) (Variables|Default|GetStance) (Utilities|Enum|BytetoEnumE_Stance 0)))
  (bind list (Actor|GetComponentsbyTag :self (Animation|GetOwningActor) :ComponentClass "/Script/Engine.SkeletalMeshComponent" :Tag "GASPPuppet"))
  (if (> (Utilities|Array|Length list) 0)
    (Utilities|Casting|CastToSkeletalMeshComponent :Object (Utilities|Array|Get(acopy) list 0)
      (:then
        (Variables|Default|SetPuppet (Utilities|Casting|CastToSkeletalMeshComponent :Object (Utilities|Array|Get(acopy) list 0)))))))` });
  const graph = { refPath: `${MYABP}:AnimGraph` };
  const nodes = await call("find_nodes", { graph, title: "" });
  const lb0 = nodes.find(n => /AnimGraphNode_LayeredBoneBlend_0$/.test(n.refPath));
  const sw3 = nodes.find(n => /AnimGraphNode_BlendListByBool_3$/.test(n.refPath));
  const [lb0i, sw3i] = await Promise.all([lb0, sw3].map(info));
  const stanceSrc = lb0i.input_pins.find(p => p.name === "BlendPoses_0").connected_pins[0];
  const fed = sw3i.input_pins.find(p => p.name === "BlendPose_1").connected_pins?.[0]?.node?.refPath ?? "";
  if (/BlendListByBool_/.test(fed)) {
    console.log("ASH-GASPBEW abp4: schon eingebaut (BlendListByBool_3 falsch-Zweig hängt an", fed.split(".").pop(), ")");
  } else {
    const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
    const arms = await make("Animation|Blends|Layeredblendperbone", -1300, -1100);
    const base = await make("Animation|CachedPoses|Usecachedpose'MainPose'", -1700, -1150);
    const sw = await make("Animation|Blends|BlendPosesbybool", -900, -1100);
    const main2 = await make("Animation|CachedPoses|Usecachedpose'MainPose'", -1300, -900);
    const v = await make("Variables|Default|GetAshHasItem", -1300, -1250);
    const [ai, bi, swi, m2i, vi] = await Promise.all([arms, base, sw, main2, v].map(info));
    console.log("ASH-GASPBEW Arm-Schicht Pins:", ai.input_pins.map(p => p.name).join(","));
    await link(base, bi, bi.output_pins[0].name, arms, ai, "BasePose");
    await call("connect_pins", { output_pin: { direction: "EGPD_Output", index_id: 0, node: stanceSrc.node }, input_pin: pin(arms, "in", idx(ai.input_pins, ai.input_pins.find(p => /BlendPoses/.test(p.name)).name)) });
    await link(arms, ai, ai.output_pins[0].name, sw, swi, "BlendPose_0");   // wahr = Gegenstand in der Hand
    await link(main2, m2i, m2i.output_pins[0].name, sw, swi, "BlendPose_1");
    await link(v, vi, vi.output_pins[0].name, sw, swi, "bActiveValue");
    await link(sw, await info(sw), (await info(sw)).output_pins[0].name, sw3, sw3i, "BlendPose_1");
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  console.log("ASH-GASPBEW abp4: Montage -> ESRPG, Gegenstand -> nur Arme ESRPG, sonst GASP; kompiliert");
}

const step = process.argv[2];
if (step === "gehirn") await gehirn(process.argv[3] || "fest");
else if (step === "abp1") await abp1();
else if (step === "abp2") await abp2();
else if (step === "abp3") await abp3();
else if (step === "abp4") await abp4();
else if (step === "drehung") await drehung();
else if (step === "schritte") await schritte();
else throw new Error("Schritt fehlt: gehirn [fest|figur] | abp1 | abp2");
