// Paket 3 (First Person): Blueprint-Logik über Epics Unreal MCP (Blueprint-DSL). Editor offen, kein Play.
// Aufruf (Git Bash): MSYS_NO_PATHCONV=1 node Tools/add_first_person.mjs
// Reihenfolge insgesamt: Tools/setup_first_person.py (Taste, Tabellenzeile, leeres Bauteil) -> dieses Skript (Bauteil-Logik)
//   -> Tools/create_player_character.py (Bauteil an die Figur) -> dieses Skript (Figur) -> setup_first_person.py (Standardwerte,
//   Speichern) -> Prüfung Tools/check_first_person.py ("ASH-FPCHECK PASSED").
// Mehrfach ausführbar: Funktionen werden jedes Mal neu geschrieben, Knoten im Ereignis-Graphen der Figur nur einmal angelegt.
// Danach immer Tools/add_fp_holdpose.mjs (Paket 7, Halte-Pose): es schreibt TickLocal mit dem Aufruf UpdateHoldPose neu.
//
// Aufbau:
//   AC_AshCameraMode (Bauteil an BP_AshPlayerCharacter, nur lokal, nicht repliziert)
//     bFirstPerson, ToggleCameraMode(), SetFirstPerson(bNew, bSave), Dispatcher OnCameraModeChanged(bFirstPerson)
//     ApplyCameraMode: ESRPG das Kamera-Ziel neu wählen lassen und die Kamerafahrt starten (bSwitching).
//     UpdateSwitch: Kamerafahrt beim Umschalten – Federarm-Länge und Schulter-Versatz fahren mit festem Tempo in SwitchTime
//       Sekunden zum Ziel (S7even 30.09.: die ESRPG-Überblendung, FInterpTo 5 = ca. 0,5–0,9 s, war zu langsam). Gilt nur
//       nach V; Zielen und Haltungswechsel behalten das ESRPG-Tempo.
//     UpdateHeadVisibility: Bauteile mit Tag "AshHideInFirstPerson" (Kopf, Haare) für den eigenen Blick ausblenden (Schatten
//       bleibt) – abhängig vom ABSTAND der Kamera zu den Augen, nicht vom Umschalt-Zeitpunkt: der Kopf verschwindet erst,
//       wenn die Kamera am Kopf ankommt, und erscheint wieder, wenn sie sich entfernt (Befund f1, Test Woche 3: vorher sah
//       man beim Umschalten ca. 0,35 s lang den Körper ohne Kopf). Kamera-Nachziehen ist genau so lange aus.
//     TickLocal (nur lokal gesteuerte Figur): gespeicherte Wahl einmal laden; Körper folgt dem Blick sofort; Federarm-Drehpunkt
//       an die Augen (UpdateEyeOffset, Socket "AshEyes" am Kopf des Körper-Meshes); Kamerafahrt; zuletzt Kopf ein/aus.
//   BP_AshPlayerCharacter: überschreibt ESRPG SetAimingCamera (Ereignis -> AshSetAimingCamera): in der Ich-Sicht gilt die
//     Kamera-Zeile Player_FirstPerson aus DT_StanceCameraSettings; Taste AshToggleCamera -> AshToggleCameraMode.
//   ESRPG BP_GameSave_Settings: Variable AshFirstPerson (gemerkte Wahl je Rechner) – Eintrag in docs/esrpg-changes.md.
// Abweichungen vom Plan (Ledger): kein bUseControllerRotationYaw (ESRPG dreht die Figur selbst in UpdateCharacterRotation),
//   Augenhöhe nicht über CameraOffset.Z (dreht mit dem Blick), kein Eltern-Aufruf in SetAimingCamera (ESRPG ruft dort auch keinen).
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const SM = "editor_toolset.toolsets.skeletal_mesh.SkeletalMeshTools";
const AC = "/Game/Ash/Systems/Camera/AC_AshCameraMode.AC_AshCameraMode";
const CH = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const SETTINGS = "/Game/EasySurvivalRPG/Blueprints/Game/GameSaves/BP_GameSave_Settings.BP_GameSave_Settings";
const BODIES = ["/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh.SKM_MH_Ash_M_BodyMesh",
  "/Game/MetaHumans/MH_Ash_F/Body/SKM_MH_Ash_F_BodyMesh.SKM_MH_Ash_F_BodyMesh"];
// Augen (Mitte) im Raum des Kopf-Knochens, gemessen an MH_Ash_M im Spiel (FACIAL_L_Eye/FACIAL_R_Eye gegen "head")
const EYES = { location: { x: 6.7, y: 9.1, z: 0 }, rotation: { pitch: 0, yaw: 0, roll: 0 }, scale: { x: 1, y: 1, z: 1 } };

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

// Funktion (neu) schreiben. Vorhandene Funktion: Knoten bis auf den Eingang löschen – Entfernen und neu Anlegen in einer
// Sitzung vergibt sonst den Namen <Name>_0.
async function writeFn(bp, name, params, code) {
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry/.test(n.refPath)) await call("delete_node", { node: n });
  } else {
    await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
    for (const [pn, pt] of params) await call("add_function_param", { graph, param_name: pn, param_type: pt, input_param: true });
  }
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-FP Funktion ${bp.split(".").pop()}.${name} geschrieben`);
}

// ---------- 1) ESRPG-Einstellungen: gemerkte Wahl ----------
if (!(await call("list_variables", { blueprint: { refPath: SETTINGS } })).includes("AshFirstPerson")) {
  await call("add_variable", { blueprint: { refPath: SETTINGS }, name: "AshFirstPerson", type_name: "bool" });
  await call("set_variable_category", { blueprint: { refPath: SETTINGS }, variable_name: "AshFirstPerson", category: "Ash" });
  await call("compile_blueprint", { blueprint: { refPath: SETTINGS }, warnings_as_errors: false });
  console.log("ASH-FP BP_GameSave_Settings.AshFirstPerson angelegt");
}

// ---------- 2) Bauteil: Variablen, Dispatcher ----------
const acVars = await call("list_variables", { blueprint: { refPath: AC } });   // Fehler = Bauteil fehlt -> erst setup_first_person.py
for (const [name, type] of [["bFirstPerson", "bool"], ["bSettingLoaded", "bool"], ["EyeHeightOffset", "float"], ["BlendSpeed", "float"], ["EyeOffset", "Vector"],
  ["bHeadHidden", "bool"], ["HeadHideDistance", "float"], ["HeadShowDistance", "float"],
  ["SwitchTime", "float"], ["bSwitching", "bool"], ["SwitchArmSpeed", "float"], ["SwitchOffsetSpeed", "float"], ["EyeMaxForward", "float"]]) {
  if (!acVars.includes(name)) await call("add_variable", { blueprint: { refPath: AC }, name, type_name: type });
}
if (!acVars.includes("OnCameraModeChanged")) {
  const g = await call("add_event_dispatcher", { blueprint: { refPath: AC }, name: "OnCameraModeChanged" });
  await call("add_function_param", { graph: g, param_name: "bFirstPerson", param_type: "bool", input_param: true });
}
await call("compile_blueprint", { blueprint: { refPath: AC }, warnings_as_errors: false });

// ---------- 3) Bauteil: Funktionen (Reihenfolge: Aufgerufene zuerst) ----------
await writeFn(AC, "ApplyCameraMode", [], `(fn ApplyCameraMode ()
  ; Sicht wurde gewechselt: Bescheid geben und ESRPG das Kamera-Ziel neu waehlen lassen. SetAimingCamera(Client) laeuft
  ; lokal und ruft SetAimingCamera (BP_AshPlayerCharacter nimmt in First Person die Zeile Player_FirstPerson). Direkter
  ; Aufruf geht per DSL nicht (Typ-ID doppelt: BP_Character_Human und BP_Character_Player).
  ; Kopf/Haare blendet UpdateHeadVisibility aus, sobald die Kamera am Kopf ankommt (nicht hier).
  ; Kamerafahrt starten; ihr Tempo rechnet UpdateSwitch im naechsten Tick aus (SwitchArmSpeed 0 = noch nicht gerechnet).
  (Default|CallOnCameraModeChanged :bFirstPerson (Variables|Default|GetFirstPerson))
  (Variables|Default|SetSwitchArmSpeed 0.0)
  (Variables|Default|SetSwitching true)
  (bind player (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))
    (:then
      (Class|BPCharacterPlayer|SetAimingCamera(Client) :self player :NewAiming (Class|BPCharacterPlayer|GetIsAimingCamera :self player)))
    (:CastFailed)))`);

await writeFn(AC, "UpdateHeadVisibility", [["bLocal", "bool"]], `(fn UpdateHeadVisibility (bLocal)
  ; Kopf und Haare (Tag AshHideInFirstPerson) nur fuer den eigenen Blick ausblenden, Schatten bleibt.
  ; Ich-Sicht: ausblenden, sobald die Kamera (Ende des Federarms) naeher als HeadHideDistance an den Augen ist oder der
  ;   Federarm kuerzer als 40 cm; danach bleibt es dabei (schnelle Animationen sollen den Kopf nicht aufblitzen lassen).
  ; Schulter-Sicht: wieder einblenden, sobald die Kamera weiter als HeadShowDistance weg ist. Das Arm-Ende ist hier der
  ;   Stand des letzten Bildes (der Federarm rechnet nach diesem Bauteil); die Federarm-Laenge ist schon die dieses Bildes
  ;   (TickLocal ruft UpdateSwitch vorher auf) -> beide pruefen, sonst kaeme der Kopf ein Bild zu spaet zurueck.
  ; Nicht (mehr) lokal gesteuert: immer einblenden.
  (bind player (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))
    (:then
      (bind boom (Class|BPCharacterPlayer|GetCameraBoom :self player))
      (bind mesh (Class|Character|GetMesh :self player))
      (bind campos (.location (Transformation|GetSocketTransform :self boom :InSocketName "SpringEndpoint" :TransformSpace "RTS_World")))
      (bind eyepos (select (Transformation|DoesSocketExist :self mesh :InSocketName "AshEyes")
                     (Transformation|GetSocketLocation :self mesh :InSocketName "AshEyes")
                     (+ (Transformation|GetWorldLocation :self boom) (Class|SpringArmComponent|GetTargetOffset :self boom))))
      (bind dist (Math|Vector|Distance(Vector) :V1 campos :V2 eyepos))
      (bind hidden (Variables|Default|GetHeadHidden))
      (bind want (and bLocal
                   (select (Variables|Default|GetFirstPerson)
                     (or hidden (or (< dist (Variables|Default|GetHeadHideDistance)) (< (Class|SpringArmComponent|GetTargetArmLength :self boom) 40.0)))
                     (and hidden (and (< dist (Variables|Default|GetHeadShowDistance)) (< (Class|SpringArmComponent|GetTargetArmLength :self boom) (Variables|Default|GetHeadShowDistance)))))))
      (if (!= want hidden)
        (Variables|Default|SetHeadHidden want)
        (Class|SpringArmComponent|SetEnableCameraLag :self boom :bEnableCameraLag (not want))
        (for comp (Actor|GetComponentsbyTag :self player :ComponentClass "/Script/Engine.PrimitiveComponent" :Tag "AshHideInFirstPerson")
          (bind prim (Utilities|Casting|CastToPrimitiveComponent :Object comp)
            (:then
              (Rendering|SetOwnerNoSee :self prim :bNewOwnerNoSee want)
              (Rendering|SetCastHiddenShadow :self prim :NewCastHiddenShadow want))
            (:CastFailed)))))
    (:CastFailed)))`);

await writeFn(AC, "SetFirstPerson", [["bNew", "bool"], ["bSave", "bool"]], `(fn SetFirstPerson (bNew bSave)
  ; Sicht setzen und anwenden; bSave schreibt die Wahl in die ESRPG-Einstellungen (BP_GameSave_Settings.AshFirstPerson).
  (Variables|Default|SetFirstPerson bNew)
  (CallFunction|ApplyCameraMode)
  (if bSave
    (bind gi (Utilities|Casting|CastToBP_GameInstance :Object (Game|GetGameInstance))
      (:then
        (bind settings (Class|BPGameInstance|GetSettingsGameSave :self gi))
        (Utilities|IsValid settings
          (:"Is Valid"
            (Class|BPGameSaveSettings|SetAshFirstPerson :self settings :AshFirstPerson bNew)
            (Class|BPGameSaveSettings|SaveSettings :self settings))
          (:"Is Not Valid")))
      (:CastFailed))))`);

await writeFn(AC, "ToggleCameraMode", [], `(fn ToggleCameraMode ()
  ; Taste V (Aktion AshToggleCamera): zwischen Schulter-Sicht und First Person wechseln und die Wahl merken.
  (CallFunction|SetFirstPerson :bNew (not (Variables|Default|GetFirstPerson)) :bSave true))`);

await writeFn(AC, "SnapCameraToMode", [], `(fn SnapCameraToMode ()
  ; Beim Laden einer gespeicherten Ich-Sicht (Spielstart, Wiedereinstieg): Federarm sofort auf 0 statt einer Kamerafahrt
  ; von hinten in den Kopf. ESRPG blendet vom aktuellen Wert aus weiter, das Ziel ist ohnehin 0.
  (bind player (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))
    (:then
      (if (Variables|Default|GetFirstPerson)
        (Class|SpringArmComponent|SetTargetArmLength :self (Class|BPCharacterPlayer|GetCameraBoom :self player) :TargetArmLength 0.0)))
    (:CastFailed)))`);

await writeFn(AC, "LoadSavedModeOnce", [], `(fn LoadSavedModeOnce ()
  ; Einmal pro Figur, sobald sie lokal gesteuert wird: gespeicherte Sicht aus den Einstellungen uebernehmen.
  ; Als geladen gilt es erst, wenn die Einstellungen da sind (sonst naechster Tick erneut).
  (if (not (Variables|Default|GetSettingLoaded))
    (bind gi (Utilities|Casting|CastToBP_GameInstance :Object (Game|GetGameInstance))
      (:then
        (bind settings (Class|BPGameInstance|GetSettingsGameSave :self gi))
        (Utilities|IsValid settings
          (:"Is Valid"
            (Variables|Default|SetSettingLoaded true)
            (CallFunction|SetFirstPerson :bNew (Class|BPGameSaveSettings|GetAshFirstPerson :self settings) :bSave false)
            (CallFunction|SnapCameraToMode))
          (:"Is Not Valid")))
      (:CastFailed))))`);

await writeFn(AC, "SnapBodyToView", [], `(fn SnapBodyToView ()
  ; In First Person folgt der Koerper dem Blick sofort (ESRPG dreht die Figur sonst weich nach -> Arme hinken hinterher).
  ; Gleiche Sperren wie ESRPG UpdateCharacterRotation (Schlaf, gesperrte Drehung).
  (bind player (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))
    (:then
      (if (and (Variables|Default|GetFirstPerson)
               (and (Class|BPCharacterPlayer|GetShouldUpdateCharacterRotation :self player)
                    (and (not (Class|BPCharacterBase|GetIsBlockRotation :self player))
                         (not (Class|BPCharacterPlayer|GetIsSleep :self player)))))
        (bind rot (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw (.yaw (Pawn|GetControlRotation :self (Pawn|GetController :self player)))))
        (Class|BPCharacterPlayer|SetCharacterRotation :self player :CharacterRotation rot)
        (Transformation|SetActorRotation :self player :NewRotation rot :bTeleportPhysics true)))
    (:CastFailed)))`);

await writeFn(AC, "UpdateEyeOffset", [["DeltaSeconds", "float"]], `(fn UpdateEyeOffset (DeltaSeconds)
  (bind fp (Variables|Default|GetFirstPerson))
  (bind player (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))
    (:then
      ; Kamera-Drehpunkt an die Augen: Socket AshEyes (Kopf des Koerper-Meshes) relativ zum Federarm, im Raum der Figur
      ; gerechnet (unabhaengig von der Bewegung der Figur) und weich ueberblendet. Schulter-Sicht = kein Versatz.
      ; Ohne Socket: feste Hoehe EyeHeightOffset.
      (bind boom (Class|BPCharacterPlayer|GetCameraBoom :self player))
      (bind mesh (Class|Character|GetMesh :self player))
      (bind eyes (Math|Transform|TransformLocation
                   :T (Transformation|GetRelativeTransform :self mesh)
                   :Location (.location (Transformation|GetSocketTransform :self mesh :InSocketName "AshEyes" :TransformSpace "RTS_Component"))))
      (bind fixed (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (select fp (Variables|Default|GetEyeHeightOffset) 0.0)))
      ; Nach vorn hoechstens EyeMaxForward cm (S7even 02.10., True First Person): beim Hinunterschauen beugt die Animation
      ; Kopf und Oberkoerper weit vor (Augen bis 35 cm vor der Koerpermitte) - die Kamera bleibt ueber dem Koerper, damit
      ; man Brust, Beine und Fuesse sieht. Hoehe und Seite folgen weiter den Augen.
      (bind rel (- eyes (Class|SceneComponent|GetRelativeLocation :self boom)))
      (bind clamped (Math|Vector|MakeVector :X (Math|Float|Min(Float) (.x rel) (Variables|Default|GetEyeMaxForward)) :Y (.y rel) :Z (.z rel)))
      (bind target (select (and fp (Transformation|DoesSocketExist :self mesh :InSocketName "AshEyes"))
                     clamped
                     fixed))
      (Variables|Default|SetEyeOffset
        (Math|Interpolation|VInterpTo :Current (Variables|Default|GetEyeOffset) :Target target :DeltaTime DeltaSeconds :InterpSpeed (Variables|Default|GetBlendSpeed)))
      (Class|SpringArmComponent|SetTargetOffset :self boom :TargetOffset
        (Math|Transform|TransformDirection :T (Transformation|GetActorTransform :self player) :Direction (Variables|Default|GetEyeOffset))))
    (:CastFailed)))`);

await writeFn(AC, "UpdateSwitch", [["DeltaSeconds", "float"]], `(fn UpdateSwitch (DeltaSeconds)
  ; Kamerafahrt nach dem Umschalten (ApplyCameraMode setzt bSwitching): Federarm-Laenge und Schulter-Versatz fahren mit
  ; festem Tempo zum Ziel der aktuellen Kamera-Zeile und kommen nach SwitchTime Sekunden an. ESRPG (UpdateCamera,
  ; FInterpTo 5) rechnet jeden Tick vom aktuellen Wert weiter in dieselbe Richtung; allein braeuchte es ca. 0,5-0,9 s
  ; und liesse beim Hinunterschauen den offenen Hals sehen. Das Tempo wird im ersten Tick aus der Strecke gerechnet
  ; (SwitchArmSpeed 0 = noch nicht gerechnet; erst Versatz, dann Arm setzen), fertig = beide naeher als 1 cm am Ziel.
  (if (Variables|Default|GetSwitching)
    (bind player (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))
      (:then
        (bind boom (Class|BPCharacterPlayer|GetCameraBoom :self player))
        (bind (off len lag minp maxp) (Utilities|Struct|BreakSTRCameraSettings (Class|BPCharacterPlayer|GetTargetCameraSettings :self player)))
        (bind arm (Class|SpringArmComponent|GetTargetArmLength :self boom))
        (bind soff (Class|SpringArmComponent|GetSocketOffset :self boom))
        (bind time (Math|Float|Max(Float) (Variables|Default|GetSwitchTime) 0.01))
        (bind fresh (< (Variables|Default|GetSwitchArmSpeed) 1.0))
        (Variables|Default|SetSwitchOffsetSpeed
          (select fresh (/ (Math|Float|Max(Float) (Math|Vector|Distance(Vector) :V1 soff :V2 off) 10.0) time) (Variables|Default|GetSwitchOffsetSpeed)))
        (Variables|Default|SetSwitchArmSpeed
          (select fresh (/ (Math|Float|Max(Float) (Math|Float|Absolute(Float) (- arm len)) 30.0) time) (Variables|Default|GetSwitchArmSpeed)))
        (Class|SpringArmComponent|SetTargetArmLength :self boom :TargetArmLength
          (Math|Interpolation|FInterptoConstant :Current arm :Target len :DeltaTime DeltaSeconds :InterpSpeed (Variables|Default|GetSwitchArmSpeed)))
        (Class|SpringArmComponent|SetSocketOffset :self boom :SocketOffset
          (Math|Interpolation|VInterptoConstant :Current soff :Target off :DeltaTime DeltaSeconds :InterpSpeed (Variables|Default|GetSwitchOffsetSpeed)))
        (Variables|Default|SetSwitching
          (not (and (< (Math|Float|Absolute(Float) (- arm len)) 1.0) (< (Math|Vector|Distance(Vector) :V1 soff :V2 off) 1.0)))))
      (:CastFailed))))`);

await writeFn(AC, "TickLocal", [["DeltaSeconds", "float"]], `(fn TickLocal (DeltaSeconds)
  ; Nur fuer die lokal gesteuerte Figur (Aufruf aus Tick). Kopf ein/aus zuletzt: es zaehlt die Federarm-Laenge dieses Bildes.
  (CallFunction|LoadSavedModeOnce)
  (CallFunction|SnapBodyToView)
  (CallFunction|UpdateEyeOffset :DeltaSeconds DeltaSeconds)
  (CallFunction|UpdateSwitch :DeltaSeconds DeltaSeconds)
  (CallFunction|UpdateHeadVisibility :bLocal true))`);

// ---------- 4) Bauteil: Ereignisse ----------
{
  const graph = { refPath: `${AC}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  ; nach der Figur ticken (ESRPG dreht die Figur in ihrem Tick; TickLocal setzt danach den Blick-Gleichlauf)
  (Components|Tick|AddTickPrerequisiteActor :PrerequisiteActor (Components|GetOwner))
  ; Federarm mit eigener (absoluter) Drehung (Handtest 03.10. „Kamera bugt beim Rollen“): er folgt ohnehin nur der Maus
  ; (UsePawnControlRotation). Erbt er die Drehung der Figur, zeigt die Kamera ein Bild lang in die neue Figur-Richtung,
  ; wenn die Figur sich nach seiner Berechnung dreht (Rolle zur Seite/nach hinten: 90°/180° Aufblitzen)
  (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner)
    (:then
      (Transformation|SetAbsolute :self (Class|BPCharacterPlayer|GetCameraBoom :self (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner)))
        :bNewAbsoluteLocation false :bNewAbsoluteRotation true :bNewAbsoluteScale false))
    (:CastFailed)))

(event EventTick (DeltaSeconds)
  (bind pawn (Utilities|Casting|CastToPawn :Object (Components|GetOwner))
    (:then
      (if (Pawn|IsLocallyControlled :self pawn)
        (CallFunction|TickLocal :DeltaSeconds DeltaSeconds)
        (else
          ; nicht (mehr) lokal gesteuert: ein ausgeblendeter Kopf kommt zurueck
          (CallFunction|UpdateHeadVisibility :bLocal false))))
    (:CastFailed)))` });
  // abgelöst durch UpdateSwitch (30.09.): festes Tempo nur für die letzte Strecke durch den Kopf
  if (acVars.includes("FinishSpeed")) await call("remove_variable", { blueprint: { refPath: AC }, name: "FinishSpeed" });
  await call("compile_blueprint", { blueprint: { refPath: AC }, warnings_as_errors: true });
  console.log("ASH-FP AC_AshCameraMode kompiliert");
}

// ---------- 5) Socket AshEyes am Kopf der MetaHuman-Körper ----------
for (const mesh of BODIES) {
  let names;
  try { names = await call("get_socket_names", { mesh }, SM); } catch { console.log(`ASH-FP Socket übersprungen (Mesh fehlt): ${mesh.split(".").pop()}`); continue; }
  if (!names.includes("AshEyes")) await call("add_socket", { mesh, socket_name: "AshEyes", bone_name: "head" }, SM);
  await call("set_socket_transform", { mesh, socket_name: "AshEyes", transform: EYES }, SM);
  console.log(`ASH-FP Socket AshEyes an ${mesh.split(".").pop()}`);
}

// ---------- 6) Figur ----------
// Bauteile stehen nicht in list_variables -> über den Knoten-Katalog prüfen, ob es den Zugriff auf das Bauteil gibt
const hasComp = (await call("find_node_types", { graph: { refPath: `${CH}:EventGraph` }, type_id_filter: "GetAshCameraMode", context_pins: [] })).length > 0;
if (!hasComp) {
  console.log("ASH-FP Figur hat das Bauteil AshCameraMode noch nicht -> Tools/create_player_character.py ausführen, dann dieses Skript erneut");
} else {
  await writeFn(CH, "AshSetAimingCamera", [["NewAiming", "bool"]], `(fn AshSetAimingCamera (NewAiming)
  ; Ersetzt BP_Character_Player.SetAimingCamera (gleiche Logik), zusaetzlich First Person:
  ; ist AC_AshCameraMode in der Ich-Sicht, gilt immer die Kamera-Zeile Player_FirstPerson (DT_StanceCameraSettings).
  (Variables|State|Camera|SetIsAimingCamera NewAiming)
  (if (Class|ACAshCameraMode|GetFirstPerson :self (Variables|Default|GetAshCameraMode))
    (bind row (Utilities|GetDataTableRow :DataTable "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_StanceCameraSettings.DT_StanceCameraSettings" :RowName "Player_FirstPerson")
      (:then
        (bind (fpcam fpaim) (Utilities|Struct|BreakSTRStanceCameraSettings row))
        (Variables|State|Camera|SetTargetCameraSettings fpcam))
      (:RowNotFound
        ; Zeile fehlt (z. B. nach einem ESRPG-Update der Tabelle): wie Schulter-Sicht, statt gar kein Ziel zu setzen
        (bind (cam0 aim0) (Utilities|Struct|BreakSTRStanceCameraSettings (Variables|State|Camera|GetCurrentCameraSettings)))
        (Variables|State|Camera|SetTargetCameraSettings (select NewAiming aim0 cam0))))
    (else
      (bind (cam aim) (Utilities|Struct|BreakSTRStanceCameraSettings (Variables|State|Camera|GetCurrentCameraSettings)))
      (Variables|State|Camera|SetTargetCameraSettings (select NewAiming aim cam)))))`);
  await writeFn(CH, "AshToggleCameraMode", [], `(fn AshToggleCameraMode ()
  ; Taste V (Aktion AshToggleCamera)
  (Class|ACAshCameraMode|ToggleCameraMode :self (Variables|Default|GetAshCameraMode)))`);

  // Ereignis-Graph: nie per DSL neu schreiben (enthält Eltern-Aufrufe) -> einzelne Knoten anlegen und verdrahten
  const graph = { refPath: `${CH}:EventGraph` };
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt`); return i; };
  // SetAimingCamera hat keinen Rückgabewert -> wird als Ereignis überschrieben
  if (!(await call("find_nodes", { graph, title: "AshSetAimingCamera" })).length) {
    const ev = await call("add_event", { blueprint: { refPath: CH }, event_name: "SetAimingCamera", position: { x: 0, y: 700 } });
    const fn = await call("create_node", { graph, type_id: "CallFunction|AshSetAimingCamera", pos: { x: 400, y: 700 } });
    const ei = await info(ev), fi = await info(fn);
    await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
    await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "NewAiming")), input_pin: pin(fn, "in", idx(fi.input_pins, "NewAiming")) });
    console.log("ASH-FP Ereignis SetAimingCamera -> AshSetAimingCamera verdrahtet");
  }
  // Taste: die Aktion erscheint im Blueprint-Editor erst nach einem Editor-Neustart mit der Zeile in DefaultInput.ini
  if (!(await call("find_nodes", { graph, title: "AshToggleCameraMode" })).length) {
    let ia = null;
    try { ia = await call("create_node", { graph, type_id: "Input|ActionEvents|AshToggleCamera", pos: { x: 0, y: 950 } }); } catch { /* Aktion noch unbekannt */ }
    if (!ia) console.log("ASH-FP TASTE FEHLT NOCH: Aktion AshToggleCamera ist dem Editor unbekannt -> Editor neu starten, Skript erneut ausführen");
    else {
      const fn = await call("create_node", { graph, type_id: "CallFunction|AshToggleCameraMode", pos: { x: 400, y: 950 } });
      const ii = await info(ia), fi = await info(fn);
      await call("connect_pins", { output_pin: pin(ia, "out", idx(ii.output_pins, "Pressed")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
      console.log("ASH-FP Taste AshToggleCamera -> AshToggleCameraMode verdrahtet");
    }
  } else console.log("ASH-FP Taste vorhanden");
  await call("compile_blueprint", { blueprint: { refPath: CH }, warnings_as_errors: true });
  console.log("ASH-FP BP_AshPlayerCharacter kompiliert");
  console.log(await call("read_graph_dsl", { graph }));
}
console.log("ASH-FP fertig – jetzt Tools/setup_first_person.py (Standardwerte, Speichern), dann Tools/check_first_person.py");
