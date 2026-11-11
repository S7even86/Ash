// Paket 7 vorbereitet (01.10.2026): Halte-Pose in der Ich-Sicht – Hand und Werkzeug dauerhaft unten rechts im Bild
// (Wunsch S7even 30.09., Bilder-Spike: docs/analysis/2026-10-01-offene-punkte.md, Seite „Ash Ich-Sicht Auswahl“).
// Editor offen, kein Play. Aufruf (Git Bash): MSYS_NO_PATHCONV=1 node Tools/add_fp_holdpose.mjs
// Reihenfolge: Tools/add_first_person.mjs (Paket 3) -> dieses Skript -> Tools/setup_fp_holdpose.py (Knoten-Einstellungen,
//   Standardwerte, Speichern) -> Prüfung Tools/check_fp_holdpose.py, Rückfall Tools/check_first_person.py.
// Mehrfach ausführbar.
// Aufbau:
//   ABP_Jess_MH (AnimGraph, vor dem Ausgang): LocalToComponent -> TwoBoneIK (hand_r zu FPHandTarget, Ellbogen Richtung
//     FPElbowTarget, Weltkoordinaten, Stärke FPAlpha) -> ModifyBone hand_r (additiv, Knochenraum, FPHandRot) ->
//     ComponentToLocal. FPAlpha ist 0 → ohne Ich-Sicht ändert sich nichts. Setzer SetFPHand / SetFPHandRot.
//   AC_AshCameraMode.UpdateHoldPose (nur lokal gesteuerte Figur, aus TickLocal): Stärke weich zu 1, wenn Halte-Pose an,
//     Ich-Sicht und Kamera am Kopf angekommen und KEINE Montage läuft (Schlag, Ernten … → Hand frei, Schwung sichtbar);
//     Hand-Ziel = Kamera + HoldHandOffset (vor, rechts, hoch in cm), Ellbogen = Hand + HoldElbowOffset; Handgelenk
//     HoldHandRot; Blickfeld FirstPersonFOV in der Ich-Sicht (sobald die Kamera am Kopf ist), sonst ThirdPersonFOV.
//   Mitspieler sehen die Figur normal: der Wert gilt nur in der Animation des eigenen Rechners.
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const ABP = "/Game/Ash/Characters/Animations/Retargeted/ABP_Jess_MH.ABP_Jess_MH";
const AC = "/Game/Ash/Systems/Camera/AC_AshCameraMode.AC_AshCameraMode";
const VEC = { refPath: "/Script/CoreUObject.Vector" };
const ROT = { refPath: "/Script/CoreUObject.Rotator" };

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
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
const link = async (a, ao, an, b, bi, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ao.output_pins, an)), input_pin: pin(b, "in", idx(bi.input_pins, bn)) });
async function ensureVar(bp, have, name, type) {
  if (have.includes(name)) return;
  const blueprint = { refPath: bp };
  if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type: null });
  else await call("add_struct_variable", { blueprint, name, struct_type: type, container_type: null });
}
// Funktion (neu) schreiben: vorhandene Knoten bis auf den Eingang löschen (sonst <Name>_0)
async function writeFn(bp, name, params, code) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else {
    await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
    for (const [pn, pt, dir] of params) {   // [Name, Typ] = Eingang, [Name, Typ, "out"] = Rückgabe
      if (typeof pt === "string") await call("add_function_param", { graph, param_name: pn, param_type: pt, input_param: dir !== "out" });
      else await call("add_struct_function_param", { graph, param_name: pn, struct_type: pt, input_param: dir !== "out" });
    }
  }
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-HOLD Funktion ${bp.split(".").pop()}.${name} geschrieben`);
}

// ---------- 1) ABP_Jess_MH ----------
{
  const blueprint = { refPath: ABP };
  const have = await call("list_variables", { blueprint });
  await ensureVar(ABP, have, "FPHandTarget", VEC);
  await ensureVar(ABP, have, "FPElbowTarget", VEC);
  await ensureVar(ABP, have, "FPHandRot", ROT);
  await ensureVar(ABP, have, "FPAlpha", "float");
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  await writeFn(ABP, "SetFPHand", [["Target", VEC], ["Elbow", VEC], ["Alpha", "float"]], `(fn SetFPHand (Target Elbow Alpha)
  ; Ich-Sicht-Halte-Pose (AC_AshCameraMode.UpdateHoldPose): Hand-Ziel und Ellbogen-Richtung in Weltkoordinaten, Staerke 0-1
  (Variables|Default|SetFPHandTarget Target)
  (Variables|Default|SetFPElbowTarget Elbow)
  (Variables|Default|SetFPAlpha Alpha))`);
  await writeFn(ABP, "SetFPHandRot", [["Rot", ROT]], `(fn SetFPHandRot (Rot)
  ; Handgelenk zusaetzlich drehen (Werkzeug schraeg halten), Knochenraum von hand_r
  (Variables|Default|SetFPHandRot Rot))`);

  const graph = { refPath: `${ABP}:AnimGraph` };
  const root = { refPath: `${ABP}:AnimGraph.AnimGraphNode_Root_0` };
  const ri = await info(root);
  const fed = ri.input_pins[0].connected_pins?.[0]?.node?.refPath ?? "";
  if (!fed.includes("AnimGraphNode_Slot_9")) {
    console.log("ASH-HOLD AnimGraph schon umgebaut (Ausgang hängt an", fed.split(".").pop(), ")");
  } else {
    const slot = { refPath: `${ABP}:AnimGraph.AnimGraphNode_Slot_9` };
    const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
    const l2c = await make("Animation|ConvertSpaces|LocalToComponent", -1500, 900);
    const ik = await make("Animation|SkeletalControls|TwoBoneIK", -1250, 900);
    const mb = await make("Animation|SkeletalControls|Transform(Modify)Bone", -1000, 900);
    const c2l = await make("Animation|ConvertSpaces|ComponentToLocal", -750, 900);
    const gT = await make("Variables|Default|GetFPHandTarget", -1500, 1050);
    const gE = await make("Variables|Default|GetFPElbowTarget", -1500, 1150);
    const gA = await make("Variables|Default|GetFPAlpha", -1500, 1250);
    const gR = await make("Variables|Default|GetFPHandRot", -1250, 1250);
    const gA2 = await make("Variables|Default|GetFPAlpha", -1250, 1350);
    const [si, li, ii, mi, ci, ti, ei, ai, gri, ai2] = await Promise.all([slot, l2c, ik, mb, c2l, gT, gE, gA, gR, gA2].map(info));
    await link(slot, si, si.output_pins[0].name, l2c, li, "LocalPose");
    await link(l2c, li, "ComponentPose", ik, ii, "ComponentPose");
    await link(gT, ti, ti.output_pins[0].name, ik, ii, "EffectorLocation");
    await link(gE, ei, ei.output_pins[0].name, ik, ii, "JointTargetLocation");
    await link(gA, ai, ai.output_pins[0].name, ik, ii, "Alpha");
    await link(ik, ii, "Pose", mb, mi, "ComponentPose");
    await link(gR, gri, gri.output_pins[0].name, mb, mi, "Rotation");
    await link(gA2, ai2, ai2.output_pins[0].name, mb, mi, "Alpha");
    await link(mb, mi, "Pose", c2l, ci, "ComponentPose");
    await link(c2l, ci, "Pose", root, ri, "Result");
    console.log("ASH-HOLD AnimGraph umgebaut:", ik.refPath.split(".").pop(), mb.refPath.split(".").pop());
  }
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
}

// ---------- 2) AC_AshCameraMode ----------
{
  const blueprint = { refPath: AC };
  const have = await call("list_variables", { blueprint });
  for (const [n, t] of [["bHoldPose", "bool"], ["HoldHandOffset", VEC], ["HoldElbowOffset", VEC], ["HoldHandRot", ROT],
    ["FirstPersonFOV", "float"], ["ThirdPersonFOV", "float"], ["HoldBlendSpeed", "float"], ["HoldAlpha", "float"],
    ["CombatAuto", "bool"], ["CombatLocked", "bool"], ["CombatLastTime", "float"], ["CombatHoldSeconds", "float"],
    ["CombatUserChose", "bool"]]) await ensureVar(AC, have, n, t);
  await call("compile_blueprint", { blueprint, warnings_as_errors: false });
  const V = n => `(Variables|Default|Get${n})`;
  const DIR = (vec, f, r, u) => `(+ (+ (* ${f} (.x ${vec})) (* ${r} (.y ${vec}))) (* ${u} (.z ${vec})))`;
  await writeFn(AC, "UpdateHoldPose", [["DeltaSeconds", "float"]], `(fn UpdateHoldPose (DeltaSeconds)
  ; Halte-Pose der Ich-Sicht (nur lokal gesteuerte Figur, aus TickLocal): Hand an einen festen Punkt vor der Kamera.
  ; Staerke weich zu 1, wenn Halte-Pose an, Ich-Sicht, Kamera am Kopf (Kopf ausgeblendet) und keine Montage laeuft
  ; (Schlag, Ernten: Hand frei, damit der Schwung durchs Bild geht); sonst weich zu 0.
  (bind player (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))
    (:then
      (bind anim (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self player)))
      (bind arrived (and (Variables|Default|GetFirstPerson) (Variables|Default|GetHeadHidden)))
      (bind want (and (Variables|Default|GetHoldPose) (and arrived (not (Animation|Montage|IsAnyMontagePlaying :self anim)))))
      (Variables|Default|SetHoldAlpha (Math|Interpolation|FInterpTo :Current ${V("HoldAlpha")} :Target (select want 1.0 0.0)
        :DeltaTime DeltaSeconds :InterpSpeed ${V("HoldBlendSpeed")}))
      (Camera|SetFieldOfView :self (Class|BPCharacterPlayer|GetFollowCamera :self player)
        :InFieldOfView (select arrived ${V("FirstPersonFOV")} ${V("ThirdPersonFOV")}))
      (bind pcm (Game|GetPlayerCameraManager :PlayerIndex 0))
      (bind cam (Camera|GetCameraLocation :self pcm))
      (bind rot (Camera|GetCameraRotation :self pcm))
      (bind f (Math|Vector|GetForwardVector :InRot rot))
      (bind r (Math|Vector|GetRightVector :InRot rot))
      (bind u (Math|Vector|GetUpVector :InRot rot))
      (bind hand (+ cam ${DIR(V("HoldHandOffset"), "f", "r", "u")}))
      (bind elbow (+ hand ${DIR(V("HoldElbowOffset"), "f", "r", "u")}))
      (bind abp (Utilities|Casting|CastToABP_Jess_MH :Object anim)
        (:then
          (Class|ABPJessMH|SetFPHand :self abp :Target hand :Elbow elbow :Alpha ${V("HoldAlpha")})
          (Class|ABPJessMH|SetFPHandRot :self abp :Rot ${V("HoldHandRot")}))
        (:CastFailed)))
    (:CastFailed)))`);
  await writeFn(AC, "IsLockedOn", [["Locked", "bool", "out"]], `(fn IsLockedOn ()
  ; Lock-on (AC_AshLockOn) hat ein Ziel (eigene Funktion: hinter einer IsValid-Verzweigung erlaubt der DSL keine weiteren Schritte)
  (bind player (Utilities|Casting|CastToBP_AshPlayerCharacter :Object (Components|GetOwner))
    (:then
      (Utilities|IsValid (Class|ACAshLockOn|GetLockedTarget :self (Class|BPAshPlayerCharacter|GetAshLockOn :self player))
        (:"Is Valid" (return true))
        (:"Is Not Valid" (return false))))
    (:CastFailed (return false))))`);
  // überschreibt ToggleCameraMode aus Tools/add_first_person.mjs (dieses Skript läuft danach): V während der automatischen
  // Kampf-Sicht beendet sie und hat bis zum Kampfende Vorrang (Review 06.10.: sonst zwang das Kampfende die Ich-Sicht
  // zurück, obwohl V die Schulter-Sicht wählte; nur CombatAuto zu löschen reichte nicht – die Automatik schaltete im
  // nächsten Bild wieder um)
  await writeFn(AC, "ToggleCameraMode", [], `(fn ToggleCameraMode ()
  ; Taste V (Aktion AshToggleCamera): zwischen Schulter-Sicht und First Person wechseln und die Wahl merken; beendet die
  ; automatische Kampf-Sicht, im laufenden Kampf greift sie nicht mehr ein (CombatUserChose, UpdateCombatView)
  (if (> (- (Utilities|Time|GetGameTimeinSeconds) (Variables|Default|GetCombatLastTime)) (Variables|Default|GetCombatHoldSeconds))
    (Variables|Default|SetCombatUserChose false)
    (else
      (Variables|Default|SetCombatUserChose true)))
  (Variables|Default|SetCombatAuto false)
  (CallFunction|SetFirstPerson :bNew (not (Variables|Default|GetFirstPerson)) :bSave true))`);
  await writeFn(AC, "UpdateCombatView", [], `(fn UpdateCombatView ()
  ; Handtest 04.10. (i1: in der Ich-Sicht sieht man in Oberkörper/Hände, Zielen im Nahkampf schwer): im Kampf (Angriff –
  ; ESRPG InCombatStance bis 5 s danach –, Block oder Lock-on) automatisch Schulter-Sicht, CombatHoldSeconds nach dem
  ; Kampf zurück in die Ich-Sicht. Die gemerkte Wahl bleibt (kein Speichern); V während des Kampfes hat Vorrang
  ; (ToggleCameraMode: CombatAuto aus, CombatUserChose an -> kein Wechsel bis CombatHoldSeconds nach dem Kampfende).
  (bind player (Utilities|Casting|CastToBP_AshPlayerCharacter :Object (Components|GetOwner))
    (:then
      (bind now (Utilities|Time|GetGameTimeinSeconds))
      (bind locked (CallFunction|IsLockedOn))
      (Variables|Default|SetCombatLocked locked)
      (bind fight (or (Variables|Default|GetCombatLocked) (or (Class|BPCharacterPlayer|GetInCombatStance :self player) (Class|BPCharacterBase|GetShouldBlocking :self player))))
      (if fight
        (Variables|Default|SetCombatLastTime now))
      ; V im Kampf (CombatUserChose): keine Automatik bis CombatHoldSeconds nach dem Kampf
      (if (and (Variables|Default|GetCombatUserChose) (> (- now (Variables|Default|GetCombatLastTime)) (Variables|Default|GetCombatHoldSeconds)))
        (Variables|Default|SetCombatUserChose false))
      (if (and (and fight (not (Variables|Default|GetCombatUserChose))) (and (Variables|Default|GetFirstPerson) (not (Variables|Default|GetCombatAuto))))
        (Variables|Default|SetCombatAuto true)
        (CallFunction|SetFirstPerson :bNew false :bSave false))
      (if (and (Variables|Default|GetCombatAuto) (> (- now (Variables|Default|GetCombatLastTime)) (Variables|Default|GetCombatHoldSeconds)))
        (Variables|Default|SetCombatAuto false)
        (CallFunction|SetFirstPerson :bNew true :bSave false)))
    (:CastFailed)))`);
  await writeFn(AC, "TickLocal", [["DeltaSeconds", "float"]], `(fn TickLocal (DeltaSeconds)
  ; Nur fuer die lokal gesteuerte Figur (Aufruf aus Tick). Kopf ein/aus nach der Kamerafahrt: es zaehlt die Federarm-Laenge
  ; dieses Bildes. Zuletzt die Halte-Pose (braucht den Kopf-Zustand dieses Bildes).
  (CallFunction|LoadSavedModeOnce)
  (CallFunction|SnapBodyToView)
  (CallFunction|UpdateEyeOffset :DeltaSeconds DeltaSeconds)
  (CallFunction|UpdateSwitch :DeltaSeconds DeltaSeconds)
  (CallFunction|UpdateCombatView)
  (CallFunction|UpdateHeadVisibility :bLocal true)
  (CallFunction|UpdateHoldPose :DeltaSeconds DeltaSeconds))`);
  await call("compile_blueprint", { blueprint, warnings_as_errors: true });
  console.log("ASH-HOLD AC_AshCameraMode kompiliert");
}
// ---------- 3) Figur: Blickfeld der Ich-Sicht per Konsole (02.10.: S7even „mit dem FOV spielen“) ----------
{
  const CH = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
  await writeFn(CH, "AshSetFOV", [["Value", "float"]], `(fn AshSetFOV (Value)
  ; Konsole (im eigenen Fenster): ke * AshSetFOV 95 - Blickfeld der Ich-Sicht (gilt sofort, bis zum Neustart)
  (Class|ACAshCameraMode|SetFirstPersonFOV :self (Variables|Default|GetAshCameraMode) :FirstPersonFOV (Math|Float|Clamp(Float) Value 60.0 130.0)))`);
  await call("compile_blueprint", { blueprint: { refPath: CH }, warnings_as_errors: true });
  console.log("ASH-HOLD BP_AshPlayerCharacter kompiliert");
}
console.log("ASH-HOLD fertig – jetzt Tools/setup_fp_holdpose.py");
