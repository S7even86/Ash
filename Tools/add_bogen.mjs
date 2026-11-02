// Bogen-Kapitel (Plan docs/superpowers/plans/2026-10-17-bogen-kapitel.md): Logik von AC_AshBogen + Haken an der Figur.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_bogen.mjs <schritt...>   (Editor offen, kein Play; Bauteil anlegen:
// setup_combat_components.py AC_AshBogen, Pfeil: bogen_setup.py pfeil, Werte: bogen_setup.py werte)
// Schritte: bauteil (Variablen, Funktionen, Ereignisse), haken (AshBogenSpannen vor TryChargeInteraction, AshBogenOhnePreset vor
// FindStanceInteractionsPreset), anlaufstopp (BgAnlaufStopp, Archer Aufgabe 4), drehen (AshBogenDrehen: immer zur Kamera, Tempo nur beim Zielen), abp (ABP_AshFigur Beine/AO/Sprint).
// Alle Funktionen heißen Bg* – gleichnamige Funktionen anderer Bauteile (AC_AshKampf.Eingabe) bog der DSL sonst um (Lehre 16.10./17.10.).
// DANACH IMMER: ue_remote.py "G:/Game/Tools/bogen_setup.py speichern" – der DSL kompiliert nur, speichert nicht.
// Multicast-Ereignisse BgStopp, BgDrehStopp setzt Tools/ash_rpc.mjs /Game/Ash/Systems/Combat/AC_AshBogen <Name> --multicast (einmalig).
// Alles Entscheidende läuft auf dem Server: ESRPG ruft ItemMainInteraction schon auf dem Server auf (wie TryAttack beim Faustkampf).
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
  // Vorschaubild-Figur meldet nach dem Kompilieren der Figur TRASH_AC_AshCameraMode – harmlos (Gedächtnis „TRASH CameraMode“)
  const nurTrash = c.split("\n").filter(Boolean).every(z => /Attempted to access TRASH_|Accessed None trying to read .*BP_AshPlayerCharacter/.test(z));
  if (nurTrash && res.json.result?.isError) { console.log(`ASH ${tool}: nur TRASH_AC_AshCameraMode-Meldungen – ignoriert`); return null; }
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const graphNames = async bp => (await call("list_graphs", { blueprint: { refPath: bp } })).map(g => g.refPath.split(":").pop());
const short = bp => bp.split(".").pop();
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
  console.log(`ASH-BG Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async (bp, strict = true) => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: strict }); console.log(`ASH-BG ${short(bp)} kompiliert`); };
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
}
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (pins, names) => { const i = pins.findIndex(p => names.includes(p.name)); if (i < 0) throw new Error(`Pin ${names} fehlt: ${pins.map(p => p.name)}`); return i; };

const BG = "/Game/Ash/Systems/Combat/AC_AshBogen.AC_AshBogen";
const CH = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const FIG_C = "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player.BP_Character_Player_C";   // wie AC_AshWerkzeug (Typ BP_AshPlayerCharacter ließ die Klassen-Aufrufe nicht zu)
const CONT_C = "/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent.BP_ContainerComponent_C";
const ROW = { refPath: "/Script/Engine.DataTableRowHandle" };
const XF = { refPath: "/Script/CoreUObject.Transform" };
const DT_ITEMS = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items.DT_Items";
const PFEIL_C = "/Game/Ash/Items/Arrow/BP_AshPfeil.BP_AshPfeil_C";
const PF = "/Game/Ash/Items/Arrow/BP_AshPfeil.BP_AshPfeil";
const STEPS = process.argv.slice(2);
const SPUR = STEPS.includes("--spur");   // vorübergehende Log-Spuren in den Haken (ASH-BOGENSPUR), zur Fehlersuche
const werte = { category: "Ash|Bogen" }, liste = { container: "ARRAY", category: "Ash|Bogen" };
const V = n => `(Variables|Default|Get${n})`;
const W = n => `(Variables|Ash|Bogen|Get${n})`;
const FIG = V("Figur");
const NOW = "(Utilities|Time|GetGameTimeinSeconds)";
const ZIELT = `(Class|BPCharacterBase|GetShouldAiming :self ${FIG})`;
const HB = `(Class|BPCharacterPlayer|GetHotbarContainer :self ${FIG})`;
const INV = `(Class|BPCharacterPlayer|GetInventoryContainer :self ${FIG})`;

// Montage aus DT_AshAnimations_Player – ESRPG verteilt sie an alle Rechner. LetzteMontage = zuletzt selbst gestartete (BgZielWechsel erkennt
// daran fremde Montagen wie Treffer/Ausweichen; Variable legt der Schritt zielwechsel an – vorher schreibt bauteil die Fassung ohne)
const BGSPIELEN_MIT = `(fn BgSpielen (Zeile)
  (bind ch ${FIG})
  (bind (found playdata) (Interactions|Base|FindInteractionPlayData :self ch :InteractionHandle Zeile))
  (bind (montage anim) (Utilities|Struct|BreakSTRInteractionPlayData playdata))
  (if found
    (Interactions|Base|TryPlayMontageorAnimation :self ch :MontagePlayData montage :AnimationPlayData anim)
    (Variables|Default|SetLetzteMontage (Animation|Montage|GetCurrentActiveMontage :self (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ch))))))`;
const BGSPIELEN = `(fn BgSpielen (Zeile)
  (bind ch ${FIG})
  (bind (found playdata) (Interactions|Base|FindInteractionPlayData :self ch :InteractionHandle Zeile))
  (bind (montage anim) (Utilities|Struct|BreakSTRInteractionPlayData playdata))
  (if found
    (Interactions|Base|TryPlayMontageorAnimation :self ch :MontagePlayData montage :AnimationPlayData anim)))`;

// gleiche Regel wie Haltung 4 (AshFindPuppet): Hand-Gegenstand heißt *Bow* (alle vier Bögen) – Ruling Task 1. S7even 19.10.: „wenn man
// den Bogen wegsteckt, ist die Bogen-Animation noch da“ – weggesteckt bleibt der Bogen als UsableItemActor eingetragen, nur die
// ESRPG-Haltung geht auf COMMON (0) -> zusätzlich Haltung ungleich 0
const HAT_BOGEN = `(fn BgHatBogen ()
  (return (and (Utilities|String|Contains (Utilities|GetObjectName (Class|BPCharacterPlayer|GetUsableItemActor :self ${FIG})) "bow")
    (not (Utilities|Enum|Equal(Enum) (Class|BPCharacterPlayer|GetStance :self ${FIG}) (Utilities|Enum|BytetoEnumE_Stance 0))))))`;

const BOGEN_INDEX = `(fn BgBogenIndex ()
  ; Zeile des Bogens in der Hand -> Index in ash_boegen.csv (unbekannt -> 0)
  ; 19.10. spät: ohne BogenContainer (vor dem ersten Spannen) nicht lesen – „Accessed None“ im Log
  (if (Utilities|IsValidClass (Utilities|GetClass ${V("BogenContainer")}))
    (bind item (Container|Items|GetItem ${V("BogenContainer")} ${V("BogenSlot")}))
    (bind i (Utilities|Array|FindItem ${W("BogenNamen")} (ItemsLibrary|Property|GetItemID item)))
    (if (>= i 0)
      (return i)))
  ; 19.10. abends: vor dem ersten Spannen ist BogenSlot nicht gesetzt (nur Zielen, Pfeil am Bogen bekam den Holzbogen-Wert) -> Bogen am
  ; Klassennamen des Gegenstands in der Hand erkennen (BogenKlassen aus ash_boegen.csv Spalte klasse, bogen_setup.py werte)
  (Variables|Default|SetBogenKlasseIndex 0)
  (bind nm (Utilities|GetObjectName (Class|BPCharacterPlayer|GetUsableItemActor :self ${FIG})))
  (for k ${W("BogenKlassen")}
    (if (Utilities|String|Contains nm k)
      (Variables|Default|SetBogenKlasseIndex (Utilities|Array|FindItem ${W("BogenKlassen")} k))))
  (return ${V("BogenKlasseIndex")}))`;

if (STEPS.includes("bogen_index")) {
  // nur BgBogenIndex neu (+ Listen BogenKlassen/BogenKlasseIndex); Werte: bogen_setup.py werte
  await ensureVars(BG, [["BogenKlassen", "string", liste], ["BogenKlasseIndex", "int"]]);
  await compile(BG, false);
  await writeFn(BG, "BgBogenIndex", [["Ergebnis", "int", "out"]], BOGEN_INDEX);
  await compile(BG, false);
  console.log("ASH-BG bogen_index eingebaut");
}

if (STEPS.includes("hat_bogen")) {
  // nur BgHatBogen neu (bauteil schreibt auch BgTick u. a. – nicht dafür laufen lassen)
  await compile(BG, false);
  await writeFn(BG, "BgHatBogen", [["Ergebnis", "bool", "out"]], HAT_BOGEN);
  await compile(BG, false);
  console.log("ASH-BG hat_bogen: BgHatBogen mit Haltungs-Prüfung");
}

// Server-Tick des Bogens (bauteil schreibt ihn, anlaufstopp schreibt ihn mit dem Anlauf/Stopp-Aufruf neu)
const bgTick = (mitAnlauf, mitZiel) => `(fn BgTick ()
  ; Server: Zustand 0/1/2 nachführen; beim Spannen Anteil rechnen, ohne Bogen oder ohne Zielen abbrechen
  (bind hat (CallFunction|BgHatBogen))
  (bind z ${V("Zustand")})
  (bind ziel ${ZIELT})
  (if (or (== z 3) (== z 4))
    (if (and hat ziel)
      ; Loslassen: ESRPG setzt beim Loslassen der linken Taste ShouldCharging aus (ItemMainInteraction -> SetChargingMode false)
      (if (Class|BPCharacterBase|GetShouldCharging :self ${FIG})
        ; Runde 3: ZitternEnde s nach dem vollen Spannen lässt die Figur von selbst ab (kein Pfeil verbraucht)
        (bind bi (CallFunction|BgBogenIndex))
        (if (> (- ${NOW} ${V("SpannStart")}) (+ (Utilities|Array|Get(acopy) ${W("BogenSpannzeit")} bi) ${W("ZitternEnde")}))
          (CallFunction|BgAbbrechen)
          (else
            (CallFunction|BgSpannRechnen)))
        (else
          (CallFunction|BgLoslassen)))
      (else
        (CallFunction|BgAbbrechen)))
    ; Zustand 5 solange ein Bogen-Schlag läuft (AC_AshKampf.Schlag 11..15)
    (else
      (bind schlag (Class|ACAshKampf|GetSchlag :self (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")})))
      (Variables|Default|SetZustand (select (and hat (>= schlag 11)) 5 (select hat (select ziel 2 1) 0)))))
  ; Archer Aufgabe 4: Anlauf/Stopp vor dem Leerlauf (der beendet seine Montage sonst über BgDrehStopp, auch die neue Anlauf-Montage)
  ${mitAnlauf ? "(CallFunction|BgAnlaufStopp)" : ""}
  ${mitZiel ? "(CallFunction|BgZielWechsel)" : ""}
  (CallFunction|BgLeerlauf))`;

// AC_AshBogen.BgZittern (Schritt bauteil; Schritt zittern schreibt nur diese Funktion – bauteil schreibt das ganze Bauteil neu)
const ZITTERN = `(fn BgZittern ()
  ; eigener Rechner: voll gespannt länger als ZitternAb s -> Zielrichtung pendelt (Steuer-Drehung, wirkt auf Kamera UND Pfeil), wächst bis
  ; ZitternEnde auf ZitternGrad; danach/sonst Pendel zurücknehmen. (Fertigkeiten-Faktor Zielwackeln folgt mit Paket 9)
  (bind ch ${FIG})
  (if (Pawn|IsLocallyControlled :self ch)
    (bind pc (Pawn|GetController :self ch))
    ; Runde 3: im Fokus (Koop) kein Zittern
    (if (and (== ${V("Zustand")} 4) (not ${V("FkAn")}))
      (if (<= ${V("VollSeit")} 0.0)
        (Variables|Default|SetVollSeit ${NOW}))
      (bind a (* (Math|Float|Clamp(Float) (/ (- (- ${NOW} ${V("VollSeit")}) ${W("ZitternAb")}) (Math|Float|Max(Float) (- ${W("ZitternEnde")} ${W("ZitternAb")}) 0.1)) 0.0 1.0) ${W("ZitternGrad")}))
      (bind g (* a (Math|Trig|Sin(Radians) (* ${NOW} 2.3))))
      (bind n (* (* a 0.7) (Math|Trig|Sin(Radians) (+ (* ${NOW} 1.7) 1.3))))
      ; Steuer-Drehung des Controllers + nur die Änderung des Pendels. S7even 19.10.: „mehr als 3 s zielen -> Maus reagiert nicht“ –
      ; GetBaseAimRotation ist die Kamera-Drehung des letzten Bildes und schluckte jedes Bild die Mausbewegung (Prüfung maus_gespannt).
      ; „Pawn|GetControlRotation“ nur mit :self Controller – mit :self Figur löst der DSL auf LastHitBy auf (Drehung 0, add_lockon.mjs)
      (bind r (Pawn|GetControlRotation :self pc))
      (Pawn|SetControlRotation :self pc :NewRotation (Math|Rotator|MakeRotator 0.0 (+ (.pitch r) (- n ${V("ZitterNeigung")})) (+ (.yaw r) (- g ${V("ZitterGier")}))))
      (Variables|Default|SetZitterGier g)
      (Variables|Default|SetZitterNeigung n)
      (else
        (Variables|Default|SetVollSeit 0.0)
        (if (or (!= ${V("ZitterGier")} 0.0) (!= ${V("ZitterNeigung")} 0.0))
          (bind r2 (Pawn|GetControlRotation :self pc))
          (Pawn|SetControlRotation :self pc :NewRotation (Math|Rotator|MakeRotator 0.0 (- (.pitch r2) ${V("ZitterNeigung")}) (- (.yaw r2) ${V("ZitterGier")})))
          (Variables|Default|SetZitterGier 0.0)
          (Variables|Default|SetZitterNeigung 0.0))))))`;
if (STEPS.includes("zittern")) {
  await compile(BG, false);
  await writeFn(BG, "BgZittern", [], ZITTERN);
  await compile(BG);
  console.log(await call("read_graph_dsl", { graph: { refPath: `${BG}:BgZittern` } }));
  console.log("ASH-BG zittern geschrieben – danach bogen_setup.py speichern");
}

// S7even 19.10.: „nur zielen sieht aus, als hätte er die Sehne schon durchgezogen, ohne dass ein Pfeil aufliegt – beim Zielen die Hand weiter
// vorn, zurück erst, wenn ein Pfeil drin liegt und er spannt“. Die Archer-Zielhaltung ist schon voll gezogen (Hände 67 cm, gespannt 75 cm).
// Dritte Two Bone IK auf hand_r in ABP_AshFigur hinter Hüft- und Stiel-IK (Ziel Welt AshSehneZiel, Stärke AshSehneAlpha); AC_AshBogen.BgSehneHand
// setzt beide jedes Bild auf jedem Rechner; beim Spannen bleibt die IK an und führt die Finger auf der Zuglinie (StringRest -> StringFull). Knoten-Einstellungen danach: bewegung_setup.py halter_ik (hand_r, Weltraum, Ellbogen aus der
// Animation, ohne Strecken). Stellknopf AC_AshBogen → Ash|Bogen → SehneHand (1 = Finger an der Sehne, 0 = wie die Animation)
const SEHNE_HAND = `(fn BgSehneHand ()
  ; zielen (2): Finger-Sockel AshString_R an die Ruhelage der Sehne (StringRest am Skelett-Bogen AshBogenSK); spannen (3): Finger wandern auf der
  ; Zuglinie StringRest -> StringFull mit dem Spann-Anteil (weich auslaufend), die Sehne folgt; gespannt (4) an StringFull; nach Schuss/Abbruch
  ; gleiten sie zurück an die Sehne. S7even 19.10. mittags: „beim Ziehen wird der Pfeil krumm“ – vorher blendete die IK-Stärke beim Spannen von
  ; 1 auf 0, die Hand lief im Bogen bis 32 cm neben der Zuglinie (Pfeil bis 45° schräg, check_bogen.py sehne_hand)
  (bind ch ${FIG})
  (bind mesh (Class|Character|GetMesh :self ch))
  (bind z ${V("Zustand")})
  (bind s ${V("SpannAnteil")})
  (bind dt (Utilities|Time|GetWorldDeltaSeconds))
  (bind ziehen (and (>= z 3) (<= z 4)))
  (Variables|Default|SetSehneZug (select ziehen
    (Math|Interpolation|FInterpTo ${V("SehneZug")} (select (== z 4) 1.0 (* s (- 2.0 s))) dt 20.0)
    (Math|Interpolation|FInterpTo ${V("SehneZug")} 0.0 dt 6.0)))
  ; gespannt (4) bleibt die IK an: Finger am Anker auf der Zuglinie (SehneVoll; ohne Ausgleich am Ellbogen lag der Anker der Animation 21 cm
  ; neben der Linie, mit Ausgleich ellbogen_gegen noch 8,5 cm – check_bogen.py zuglinie_spiel)
  (Variables|Default|SetSehneAlpha (Math|Interpolation|FInterpTo ${V("SehneAlpha")} (* ${W("SehneHand")} (select (and (>= z 2) (<= z 4)) 1.0 0.0)) dt 12.0))
  (bind abp (Utilities|Casting|CastToABP_AshFigur :Object (Components|SkeletalMesh|GetAnimInstance :self mesh)))
  (bind it (Class|BPCharacterPlayer|GetUsableItemActor :self ch))
  (bind hat (Utilities|IsValidClass (Utilities|GetClass it)))
  (if (Utilities|IsValidClass (Utilities|GetClass abp))
    (Class|ABPAshFigur|SetAshSehneAlpha :self abp :AshSehneAlpha (select hat ${V("SehneAlpha")} 0.0))
    (if (and hat (> ${V("SehneAlpha")} 0.001))
      (for c (Actor|GetComponentsByClass :self it :ComponentClass "/Script/Engine.SkeletalMeshComponent")
        (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName c) "AshBogenSK")
          (bind ruhe (Transformation|GetSocketLocation :self c :InSocketName "StringRest"))
          ; Ende des Zugs = Anker der Animation auf der Zuglinie: SehneVoll × Zugweg (Stellknopf, gemessen check_bogen.py sehne_hand)
          (bind finger (+ ruhe (* (- (Transformation|GetSocketLocation :self c :InSocketName "StringFull") ruhe) (* ${V("SehneZug")} ${W("SehneVoll")}))))
          ; Ziel des Handgelenks = Finger-Ziel minus Versatz Handgelenk -> Finger (hängt nur an der Hand-Drehung, schaukelt sich nicht auf)
          (Class|ABPAshFigur|SetAshSehneZiel :self abp :AshSehneZiel (- finger
            (- (Transformation|GetSocketLocation :self mesh :InSocketName "AshString_R") (Transformation|GetSocketLocation :self mesh :InSocketName "hand_r")))))))))`;
if (STEPS.includes("sehne_hand")) {
  const ABP = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur.ABP_AshFigur";
  const ln = (a, ai, an, b, bi, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ai.output_pins, [an])), input_pin: pin(b, "in", idx(bi.input_pins, [bn])) });
  await ensureVars(ABP, [["AshSehneZiel", { refPath: "/Script/CoreUObject.Vector" }], ["AshSehneAlpha", "float"]]);
  await compile(ABP, false);
  const graph = { refPath: `${ABP}:AnimGraph` };
  const ag = [];
  for (const n of await call("find_nodes", { graph, title: "" })) ag.push([n, await info(n)]);
  if (ag.some(([, i]) => /GetAshSehneAlpha/.test(i.type_id ?? "") && i.output_pins.some(p => p.connected_pins?.length))) console.log("ASH-BG sehne_hand: IK schon da");
  else {
    // ganz ans Ende: Ausgang <- ComponentToLocal <- (Ellbogen/Drall-Knoten, Kopf, Hüft-/Stiel-IK …) – die IK kommt direkt vor das letzte Umwandeln
    const [, ri] = ag.find(([n]) => /AnimGraphNode_Root/.test(n.refPath));
    const c2l = ri.input_pins[0].connected_pins[0].node;
    if (!/ComponentToLocal/.test(c2l.refPath)) throw new Error(`sehne_hand: vor dem Ausgang steht ${c2l.refPath}, kein ComponentToLocal`);
    const ikv = (await info(c2l)).input_pins[0].connected_pins[0].node;
    const ik = await call("create_node", { graph, type_id: "Animation|SkeletalControls|TwoBoneIK", pos: { x: 1800, y: 500 } });
    const gz = await call("create_node", { graph, type_id: "Variables|Default|GetAshSehneZiel", pos: { x: 1600, y: 700 } });
    const ga = await call("create_node", { graph, type_id: "Variables|Default|GetAshSehneAlpha", pos: { x: 1600, y: 760 } });
    const [iki, gzi, gai] = await Promise.all([ik, gz, ga].map(info));
    await call("break_pins", { output_pin: pin(ikv, "out", 0), input_pin: pin(c2l, "in", 0) });
    await call("connect_pins", { output_pin: pin(ikv, "out", 0), input_pin: pin(ik, "in", iki.input_pins.findIndex(p => /Pose/.test(p.name))) });
    await ln(gz, gzi, gzi.output_pins[0].name, ik, iki, iki.input_pins.find(p => /EffectorLocation/.test(p.name)).name);
    await ln(ga, gai, gai.output_pins[0].name, ik, iki, iki.input_pins.find(p => /Alpha/.test(p.name)).name);
    await call("connect_pins", { output_pin: pin(ik, "out", 0), input_pin: pin(c2l, "in", 0) });
    await compile(ABP, false);
    console.log("ASH-BG sehne_hand: IK eingebaut");
  }
  await ensureVars(BG, [["SehneAlpha", "float"], ["SehneZug", "float"], ["SehneHand", "float", werte], ["SehneVoll", "float", werte]]);
  await compile(BG, false);
  await writeFn(BG, "BgSehneHand", [], SEHNE_HAND);
  await compile(BG, false);
  // EventTick: Aufruf hinter BgKoecherZeigen einhängen (nur einhängen, das Ereignis nicht neu schreiben)
  const eg = { refPath: `${BG}:EventGraph` };
  const tick = [];
  for (const n of await call("find_nodes", { graph: eg, title: "" })) if (/CallFunction/.test(n.refPath)) tick.push([n, await info(n)]);
  if (tick.some(([, i]) => /BgSehneHand$/.test(i.type_id ?? ""))) console.log("ASH-BG sehne_hand: Aufruf schon im EventTick");
  else {
    const [vor, vi] = tick.find(([, i]) => /BgKoecherZeigen$/.test(i.type_id ?? ""));
    const ti = idx(vi.output_pins, ["then"]);
    const nach = vi.output_pins[ti].connected_pins[0];
    const c = await call("create_node", { graph: eg, type_id: "CallFunction|BgSehneHand", pos: { x: 900, y: 320 } });
    const ci = await info(c);
    const ni = await info(nach.node);
    const nk = ni.input_pins.findIndex(p => (p.connected_pins ?? []).some(q => q.node.refPath === vor.refPath));
    await call("break_pins", { output_pin: pin(vor, "out", ti), input_pin: pin(nach.node, "in", nk) });
    await ln(vor, vi, "then", c, ci, "execute");
    await call("connect_pins", { output_pin: pin(c, "out", idx(ci.output_pins, ["then"])), input_pin: pin(nach.node, "in", nk) });
    console.log("ASH-BG sehne_hand: Aufruf in EventTick hinter BgKoecherZeigen");
  }
  await compile(BG);
  console.log(await call("read_graph_dsl", { graph: { refPath: `${BG}:BgSehneHand` } }));
  console.log("ASH-BG sehne_hand fertig – danach bewegung_setup.py halter_ik, SehneHand = 1, speichern");
}

// S7even 19.10. mittags („beim Ziehen wird der Pfeil krumm“), Messung check_bogen.py zuglinie_spiel: die Ellbogen-Beugung des Bogenarms
// (lowerarm_l, AshEllbogenRot 20°, Knochenraum) dreht Hand und Bogen mit – im Spiel lag der Anker der Zughand gespannt 21 cm neben der
// Zuglinie des Bogens (ohne Beugung 0,0 cm). Ausgleich: Transform-Knoten hand_l direkt hinter dem Ellbogen-Knoten, Gegendrehung
// AshEllbogenGegenRot im Raum des Unterarms (Elternraum), Anteil AshEllbogenAlpha – der Arm bleibt gebeugt, der Bogen zeigt wie in der
// Animation. Knoten-Einstellungen und Gegendrehung: bogen_setup.py ellbogen_gegen_knoten
if (STEPS.includes("ellbogen_gegen")) {
  const ABP = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur.ABP_AshFigur";
  const graph = { refPath: `${ABP}:AnimGraph` };
  await ensureVars(ABP, [["AshEllbogenGegenRot", { refPath: "/Script/CoreUObject.Rotator" }, { category: "Ash|Bogen" }]]);
  await compile(ABP, false);
  const ag = [];
  for (const n of await call("find_nodes", { graph, title: "" })) ag.push([n, await info(n)]);
  if (ag.some(([, i]) => /Transform\(Modify\)Bone-Bone:hand_l$/.test(i.type_id ?? "") || (/Transform\(Modify\)Bone$/.test(i.type_id ?? "") && i.input_pins.some(p => /Rotation/.test(p.name) && p.connected_pins?.length)))) {
    console.log("ASH-BG ellbogen_gegen: Knoten schon da (oder ein freier Transform-Knoten mit Drehung – erst bogen_setup.py ellbogen_gegen_knoten)");
  } else {
    const [vor, vi] = ag.find(([, i]) => /Bone:lowerarm_l$/.test(i.type_id ?? ""));
    const nach = vi.output_pins[0].connected_pins[0].node;
    const ni = await info(nach);
    const nk = ni.input_pins.findIndex(p => (p.connected_pins ?? []).some(q => q.node.refPath === vor.refPath));
    const mb = await call("create_node", { graph, type_id: "Animation|SkeletalControls|Transform(Modify)Bone", pos: { x: 900, y: 900 } });
    const gr = await call("create_node", { graph, type_id: "Variables|Ash|Bogen|GetAshEllbogenGegenRot", pos: { x: 700, y: 1100 } });
    const ga = await call("create_node", { graph, type_id: "Variables|Default|GetAshEllbogenAlpha", pos: { x: 700, y: 1160 } });
    const [mi, gri, gai] = await Promise.all([mb, gr, ga].map(info));
    await call("break_pins", { output_pin: pin(vor, "out", 0), input_pin: pin(nach, "in", nk) });
    await call("connect_pins", { output_pin: pin(vor, "out", 0), input_pin: pin(mb, "in", idx(mi.input_pins, ["ComponentPose"])) });
    await call("connect_pins", { output_pin: pin(mb, "out", 0), input_pin: pin(nach, "in", nk) });
    await call("connect_pins", { output_pin: pin(gr, "out", 0), input_pin: pin(mb, "in", idx(mi.input_pins, ["Rotation"])) });
    await call("connect_pins", { output_pin: pin(ga, "out", 0), input_pin: pin(mb, "in", idx(mi.input_pins, ["Alpha"])) });
    await compile(ABP, false);
    console.log("ASH-BG ellbogen_gegen: Transform-Knoten hinter dem Ellbogen eingebaut", mi.input_pins.map(p => p.name));
  }
}

if (STEPS.includes("bauteil")) {
  await ensureVars(BG, [
    // Zustand: 0 kein Bogen, 1 bereit, 2 zielen, 3 spannen, 4 gespannt, 5 Schlag (Runde 2) – Server setzt, alle lesen (ABP/Prüfungen)
    ["Zustand", "int", { rep: "Replicated" }], ["SpannAnteil", "float", { rep: "Replicated" }], ["PfeilArt", "name", { rep: "Replicated" }],
    ["SchussArt", "int", { rep: "Replicated" }], ["SpannStart", "float"], ["BogenSlot", "int"],
    ["BogenContainer", { class: CONT_C }], ["Figur", { class: FIG_C }], ["AshFigur", { class: "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter_C" }],
    // Werte: Tools/bogen_setup.py werte (ash_boegen.csv, Abschnitt WERTE)
    ["BogenNamen", "name", liste], ["BogenSpannzeit", "float", liste], ["BogenKraft", "float", liste], ["BogenTempo", "float", liste], ["PfeilSeite", "float", liste], ["BogenKlassen", "string", liste], ["BogenKlasseIndex", "int"],
    ["PfeilArten", "name", liste], ["MinSpann", "float", werte], ["TempoMin", "float", werte],
    ["SpannZeile", ROW, werte], ["SchussZeileSt", ROW, werte], ["SchussZeileCr", ROW, werte], ["PfeilHandle", ROW, werte],
    // Leerlauf-Varianten mit gesenktem Bogen, alle LeerlaufVon..LeerlaufBis s – S7even 17.10.: ganzer Körper aus dem Mocap-Paket
    // (Bow_St/Cr_Idle02..04, Kanal StateSlot); Sprung/Landung voll aus dem Mocap-Paket (Bow_St_Jump_*); Zeilen setzt bogen_setup.py mocap
    ["LeerlaufZeilen", ROW, liste], ["LeerlaufVon", "float", werte], ["LeerlaufBis", "float", werte], ["LeerlaufAb", "float"],
    ["LeerlaufZeilenCr", ROW, liste], ["LeerlaufLaeuft", "bool"], ["SprungZeilen", ROW, liste], ["LandeZeilen", ROW, liste],
    ["WarLuft", "bool"], ["SprungAktiv", "bool"], ["SprungArt", "int"],
    // Runde 3 (Task 10): starker Schuss, Zittern, Kamera-Ruck
    ["SchussHartSt", ROW, werte], ["SchussHartCr", ROW, werte], ["StarkAb", "float", werte], ["ZitternAb", "float", werte], ["ZitternEnde", "float", werte],
    ["ZitternGrad", "float", werte], ["RuckLeicht", "float", werte], ["RuckStark", "float", werte],
    ["VollSeit", "float"], ["ZitterGier", "float"], ["ZitterNeigung", "float"], ["LetztesTempo", "float"],
    // Runde 3 (Task 13): Zeitlupe allein (Server, Zl*) / Fokus im Koop (eigener Rechner, Fk*)
    ["ZeitlupeDauer", "float", werte], ["ZeitlupeFaktor", "float", werte], ["ZeitlupeAbkling", "float", werte],
    ["ZlAn", "bool"], ["ZlStart", "float"], ["ZlBereit", "float"], ["FkAn", "bool"], ["FkStart", "float"], ["FkBereit", "float"],
    // Task 12 Köcher: Server rechnet Anzahl (-1 = kein Bogen in der Schnellleiste) und Art (Index in PfeilArten), jeder Rechner zeigt;
    // PfeilModelle (Drop-Modell je Pfeilart) und KoecherLagen (12 Plätze im Köcher) setzt bogen_setup.py koecher
    ["KoecherAnzahl", "int", { rep: "Replicated" }], ["KoecherArt", "int", { rep: "Replicated" }], ["KoecherNaechst", "float"], ["KoecherHat", "bool"],
    ["KoecherGezeigt", "int"], ["KoecherArtGezeigt", "int"], ["KoecherTeil", { class: "/Script/Engine.StaticMeshComponent" }],
    ["KoecherPfeileTeil", { class: "/Script/Engine.InstancedStaticMeshComponent" }], ["KoecherZeig", XF, { container: "ARRAY" }],
    ["PfeilModelle", { class: "/Script/Engine.StaticMesh" }, liste], ["KoecherLagen", XF, liste]]);
  await tickLeeren();
  for (const g of ["BgTick", "BgLeerlauf", "BgZittern", "BgZeitlupe", "BgFokus", "BgWuchtZurueck", "BgSprung", "ProbeX", "ProbeX_0", "ProbeX_1", "HatBogen", "BogenIndex", "ArtMenge", "PfeilWaehlen", "PfeilAbziehen", "Spielen", "PfeilZeigen", "Abbrechen", "SpannRechnen", "SpannenStarten", "PfeilStart", "Schiessen", "Loslassen", "Eingabe"]) if ((await graphNames(BG)).includes(g)) await call("remove_function_graph", { blueprint: { refPath: BG }, graph_name: g });
  await compile(BG, false);
  // ESRPG-Funktionen der Figur/des Geschosses lassen sich aus dem Bauteil nicht sicher aufrufen („Could not connect pin Figur to self“)
  // -> kleine Hilfen in BP_AshPlayerCharacter und BP_AshPfeil (Muster AshHaeutenMesserZeigen)
  await writeFn(CH, "AshBogenAbnutzen", [["Container", { class: CONT_C }], ["Slot", "int"]], `(fn AshBogenAbnutzen (Container Slot)
  ; Server: Bogen-Haltbarkeit -1 je Schuss
  (Interactions|Items|TryToChangeItemDurability :Container Container :Slot Slot :Value -1.0))`);
  await compile(CH, false);
  await writeFn(PF, "AshAbschiessen", [["Richtung", { refPath: "/Script/CoreUObject.Vector" }], ["Tempo", "float"], ["Faktor", "float"]], `(fn AshAbschiessen (Richtung Tempo Faktor)
  ; Server, gleich nach dem Spawn (AC_AshBogen.Schiessen): Schaden × Spann × Kraft, Tempo nach Spannung, dann fliegen
  (Variables|Settings|Damage|SetMinDamageMultiplier (* (Variables|Settings|Damage|GetMinDamageMultiplier) Faktor))
  (Variables|Settings|Damage|SetMaxDamageMultiplier (* (Variables|Settings|Damage|GetMaxDamageMultiplier) Faktor))
  (Projectile|LaunchProjectile :LaunchDirection Richtung :OverrideSpeed true :OverriddenSpeed Tempo))`);
  await compile(PF, false);

  await writeFn(BG, "BgVerbinden", [], `(fn BgVerbinden ()
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))
    (:then
      (Variables|Default|SetFigur ch)
      (bind ash (Utilities|Casting|CastToBP_AshPlayerCharacter :Object ch)
        (:then
          (Variables|Default|SetAshFigur ash))
        (:CastFailed)))
    (:CastFailed)))`);

  await writeFn(BG, "BgHatBogen", [["Ergebnis", "bool", "out"]], HAT_BOGEN);

  await writeFn(BG, "BgIstBogen", [["Item", { refPath: "/Game/EasySurvivalRPG/Blueprints/Structures/Items/STR_ItemData.STR_ItemData" }], ["Ergebnis", "bool", "out"]], `(fn BgIstBogen (Item)
  ; Gegenstand ist einer der Bögen aus ash_boegen.csv
  (return (>= (Utilities|Array|FindItem ${W("BogenNamen")} (ItemsLibrary|Property|GetItemID Item)) 0)))`);

  await writeFn(BG, "BgBogenIndex", [["Ergebnis", "int", "out"]], BOGEN_INDEX);

  await writeFn(BG, "BgArtMenge", [["Art", "name"], ["Ergebnis", "int", "out"]], `(fn BgArtMenge (Art)
  ; Anzahl Pfeile dieser Art in Schnellleiste + Inventar
  (bind (a f1) (Utilities|Map|Find (Container|Items|GetItemList :self ${HB}) Art))
  (bind (b f2) (Utilities|Map|Find (Container|Items|GetItemList :self ${INV}) Art))
  (return (+ a b)))`);

  await writeFn(BG, "BgPfeilWaehlen", [["Gefunden", "bool", "out"]], `(fn BgPfeilWaehlen ()
  ; gewählte Art; ist sie leer oder keine Pfeilart (None zählt sonst die leeren Plätze mit), die erste vorhandene aus PfeilArten
  ; (Reihenfolge = Mausrad, Runde 4)
  (bind jetzt (CallFunction|BgArtMenge :Art ${V("PfeilArt")}))
  (if (or (<= jetzt 0) (not (Utilities|Array|ContainsItem ${W("PfeilArten")} ${V("PfeilArt")})))
    (for a ${W("PfeilArten")}
      (bind m (CallFunction|BgArtMenge :Art a))
      (bind alt (CallFunction|BgArtMenge :Art ${V("PfeilArt")}))
      (if (and (> m 0) (or (<= alt 0) (not (Utilities|Array|ContainsItem ${W("PfeilArten")} ${V("PfeilArt")}))))
        (Variables|Default|SetPfeilArt a))))
  (bind danach (CallFunction|BgArtMenge :Art ${V("PfeilArt")}))
  (return (and (> danach 0) (Utilities|Array|ContainsItem ${W("PfeilArten")} ${V("PfeilArt")}))))`);

  await writeFn(BG, "BgPfeilAbziehen", [], `(fn BgPfeilAbziehen ()
  ; einen Pfeil der gewählten Art abziehen: zuerst Schnellleiste, sonst Inventar (Muster add_crafting.mjs RemoveRequiredItems)
  (bind eins (Utilities|Array|MakeArray (Utilities|Struct|MakeSTRItem (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS}" :RowName ${V("PfeilArt")}) 1 -1 -1.0 -1.0)))
  (bind (a f) (Utilities|Map|Find (Container|Items|GetItemList :self ${HB}) ${V("PfeilArt")}))
  (if (> a 0)
    (Container|Items|RemoveRequiredItems :self ${HB} :RequiredItems eins)
    (else
      (Container|Items|RemoveRequiredItems :self ${INV} :RequiredItems eins))))`);

  await writeFn(BG, "BgSpielen", [["Zeile", ROW]], (await call("list_variables", { blueprint: { refPath: BG } })).includes("LetzteMontage") ? BGSPIELEN_MIT : BGSPIELEN);

  await writeFn(BG, "BgPfeilZeigen", [["An", "bool"]], `(fn BgPfeilZeigen (An)
  ; Pfeil auf der Sehne: Nachricht an den Bogen (Server) -> IsCharged (repliziert, OnRep schaltet das Bauteil Arrow);
  ; AshBogenPfeil legt ihn an die Hände. „Interactions|Combat|SetChargedState“ ist doppelt (Human/Player) -> Nachrichten-Knoten
  (Interfaces|BPIUsableItem|SetChargedStateBPI(Message) :self (Class|BPCharacterPlayer|GetUsableItemActor :self ${FIG}) :NewCharged An))`);

  await writeFn(BG, "BgDrehStoppOptik", [], `(fn BgDrehStoppOptik ()
  ; jeder Rechner (Multicast BgDrehStopp): Dreh-Schritt (Kanal StateSlot) beenden – Laufeingabe geht vor (sonst hält die Wurzel-Drehung bis 1 s fest)
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})))
  (Animation|Montage|StopSlotAnimation :self ai :InBlendOutTime 0.15 :SlotNodeName "StateSlot"))`);

  await writeFn(BG, "BgStoppOptik", [], `(fn BgStoppOptik ()
  ; jeder Rechner (Multicast BgStopp): Spann-Montage im Oberkörper beenden
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})))
  (Animation|Montage|StopSlotAnimation :self ai :InBlendOutTime 0.2 :SlotNodeName "UpperBody")
  (Audio|PlaySoundatLocation :Sound "/Game/EasySurvivalRPG/Audio/Sounds/Interactions/Ranged/Bow/String/SC_Bow_String_End.SC_Bow_String_End" :Location (Transformation|GetActorLocation :self ${FIG})))`);
  await compile(BG, false);
  {
    const eg = { refPath: `${BG}:EventGraph` };
    for (const [ev, fn, y] of [["BgStopp", "BgStoppOptik", 1200], ["BgDrehStopp", "BgDrehStoppOptik", 1400]]) {
      if ((await call("find_nodes", { graph: eg, title: ev })).filter(n => !/CallFunction/.test(n.refPath)).length) continue;
      const e = await call("add_event", { blueprint: { refPath: BG }, event_name: ev, position: { x: 0, y } });
      const f = await call("create_node", { graph: eg, type_id: `CallFunction|${fn}`, pos: { x: 400, y } });
      const ei2 = await info(e), fi = await info(f);
      await call("connect_pins", { output_pin: pin(e, "out", ei2.output_pins.findIndex(p => p.name === "then")), input_pin: pin(f, "in", fi.input_pins.findIndex(p => p.name === "execute")) });
      console.log(`ASH-BG Ereignis ${ev} angelegt (Multicast: Tools/ash_rpc.mjs … ${ev} --multicast)`);
    }
    await compile(BG, false);
  }

  await writeFn(BG, "BgAbbrechen", [], `(fn BgAbbrechen ()
  ; Spannen ohne Schuss beenden: nichts verbraucht
  (Variables|Default|SetSpannAnteil 0.0)
  (Variables|Default|SetZustand (select ${ZIELT} 2 1))
  (CallFunction|BgPfeilZeigen :An false)
  ; ESRPG-Ladezustand nicht hängen lassen (Wechsel aufs Schwert ließ ShouldCharging an)
  (Class|BPCharacterBase|SetShouldCharging :self ${FIG} :ShouldCharging false)
  (CallFunction|BgStopp))`);

  await writeFn(BG, "BgSpannRechnen", [], `(fn BgSpannRechnen ()
  ; Anteil = Zeit seit Spannbeginn / Spannzeit des Bogens (Fertigkeiten-Faktor folgt mit Paket 9)
  (bind i (CallFunction|BgBogenIndex))
  (bind dauer (Math|Float|Max(Float) (Utilities|Array|Get(acopy) ${W("BogenSpannzeit")} i) 0.05))
  (Variables|Default|SetSpannAnteil (Math|Float|Clamp(Float) (/ (- ${NOW} ${V("SpannStart")}) dauer) 0.0 1.0))
  (if (>= ${V("SpannAnteil")} 1.0)
    (Variables|Default|SetZustand 4)))`);

  await writeFn(BG, "BgSpannenStarten", [], `(fn BgSpannenStarten ()
  ; Bogen heil und ein Pfeil vorhanden -> spannen
  (bind item (Container|Items|GetItem ${V("BogenContainer")} ${V("BogenSlot")}))
  (bind ok (CallFunction|BgPfeilWaehlen))
  (if (and ok (ItemsLibrary|State|ItemIsNotBroken :Item item))
    (Variables|Default|SetZustand 3)
    (Variables|Default|SetSpannStart ${NOW})
    (Variables|Default|SetSpannAnteil 0.0)
    (CallFunction|BgSpielen :Zeile ${W("SpannZeile")})
    (CallFunction|BgPfeilZeigen :An true)))`);

  await writeFn(BG, "BgPfeilStart", [["Ort", { refPath: "/Script/CoreUObject.Vector" }, "out"]], `(fn BgPfeilStart ()
  ; Abschussort: Pfeil-Bauteil des Bogens (liegt an den Händen), sonst rechte Hand
  (bind ch ${FIG})
  (bind hand (Transformation|GetSocketLocation :self (Class|Character|GetMesh :self ch) :InSocketName "hand_r"))
  (bind bogen (Utilities|Casting|CastToBP_UsableItem_Bow :Object (Class|BPCharacterPlayer|GetUsableItemActor :self ch))
    (:then
      (return (Transformation|GetWorldLocation :self (Class|BPUsableItemBow|GetArrow :self bogen))))
    (:CastFailed
      (return hand))))`);

  await writeFn(BG, "BgSchiessen", [], `(fn BgSchiessen ()
  ; Server: Pfeil (BP_AshPfeil) aus der Hand zum Zielpunkt der Kamera (wie ESRPG BP_Ability_Launch), Tempo/Schaden nach Spannung,
  ; Pfeil -1, Bogen-Haltbarkeit -1, Schuss-Montage
  (bind ok (CallFunction|BgPfeilWaehlen))
  (if (not ok)
    (CallFunction|BgAbbrechen)
    (return))
  (bind ch ${FIG})
  (bind i (CallFunction|BgBogenIndex))
  (bind spann ${V("SpannAnteil")})
  ; Pfeilart fürs Geschoss (BP_AshArrowProjectile liest AshLastAmmo des Schützen im Aufbau-Skript)
  (Class|BPAshPlayerCharacter|SetAshLastAmmo :self ${V("AshFigur")} :AshLastAmmo ${V("PfeilArt")})
  (bind start (CallFunction|BgPfeilStart))
  (bind (zo zr) (GameLibrary|Utility|GetAimVariables (Pawn|GetController :self ch)))
  (bind fern (+ zo (* (Math|Vector|GetForwardVector zr) 10000.0)))
  (bind (h getroffen) (Collision|LineTraceByChannel :Start zo :End fern :ActorsToIgnore (Utilities|Array|MakeArray ch)))
  (bind (b1 o1 t1 d1 l1 i1 n1 in1 p1 a1 c1 hb1 bo1 it1 e1 f1 s1 en1) (Collision|BreakHitResult h))
  (bind rot (Math|Rotator|FindLookatRotation start (select getroffen i1 fern)))
  (bind pfeil (Game|SpawnActorfromClass :Class "${PFEIL_C}" :SpawnTransform (Math|Transform|MakeTransform start rot) :CollisionHandlingOverride "AlwaysSpawn" :Owner ch))
  ; Instigator + ProjectileHandle erscheinen erst mit gesetzter Klasse -> spawnPins() verdrahtet sie nach dem Schreiben
  (bind fak (* spann (Utilities|Array|Get(acopy) ${W("BogenKraft")} i)))
  (bind tmin ${W("TempoMin")})
  (bind tempo (* (Utilities|Array|Get(acopy) ${W("BogenTempo")} i) (+ tmin (* (- 1.0 tmin) spann))))
  (Class|BPAshPfeil|AshAbschiessen :self pfeil :Richtung (Math|Vector|GetForwardVector rot) :Tempo tempo :Faktor fak)
  (Variables|Default|SetLetztesTempo tempo)
  (CallFunction|BgPfeilAbziehen)
  (Class|BPAshPlayerCharacter|AshBogenAbnutzen :self ${V("AshFigur")} :Container ${V("BogenContainer")} :Slot ${V("BogenSlot")})
  ; Runde 3: ab StarkAb starker Schuss (Bow_*_Shoot_Hard, Ton „Sehne schwingt nach“ als Marke) und stärkerer Kamera-Ruck
  (bind stark (>= spann ${W("StarkAb")}))
  ; Runde 3 Wucht: ESRPG nennt den Schützen als Verursacher -> AshRueckstoss (Bandit/Wolf) liest seinen Schadens-Faktor: 1,0 = leichter
  ; Rückstoß + Zucken, > 1,0 = Faust-Rückstoß + Taumeln. ponytail: Faktor gilt bis zum nächsten Schuss/Schlag, ein Pfeil im Flug
  ; während eines Bogen-Schlags (0,4) trifft leicht – eigener Wert am Pfeil, falls das stört
  (Class|ACAshKampf|SetAshSchadenFaktor :self (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")}) :AshSchadenFaktor (select stark 1.01 1.0))
  (bind geduckt (Movement|IsCrouching :self (Class|Character|GetCharacterMovement :self ch)))
  (CallFunction|BgSpielen :Zeile (select stark (select geduckt ${W("SchussHartCr")} ${W("SchussHartSt")}) (select geduckt ${W("SchussZeileCr")} ${W("SchussZeileSt")})))
  (Class|BPAshPlayerCharacter|AshTrefferStoss :self ${V("AshFigur")} :Faktor (select stark ${W("RuckStark")} ${W("RuckLeicht")}))
  (CallFunction|BgPfeilZeigen :An false)
  (Variables|Default|SetSpannAnteil 0.0)
  (Variables|Default|SetZustand (select ${ZIELT} 2 1)))`);

  await spawnPins("BgSchiessen", { Instigator: "Variables|Default|GetFigur", ProjectileHandle: "Variables|Ash|Bogen|GetPfeilHandle" });

  await writeFn(BG, "BgLoslassen", [], `(fn BgLoslassen ()
  ; ab MinSpann schießen, darunter abbrechen (kein Pfeil verbraucht)
  (CallFunction|BgSpannRechnen)
  (if (>= ${V("SpannAnteil")} ${W("MinSpann")})
    (CallFunction|BgSchiessen)
    (else
      (CallFunction|BgAbbrechen))))`);

  await writeFn(BG, "BgEingabe", [["Release", "bool"], ["Container", { class: CONT_C }], ["Slot", "int"], ["Erledigt", "bool", "out"]], `(fn BgEingabe (Release Container Slot)
  ; Server, aus AshBogenLinks vor ESRPGs ItemMainInteraction. Bogen in der Hand -> immer erledigt (kein ESRPG-Laden, kein Schuss aus der Hüfte)
  (bind hat (CallFunction|BgHatBogen))
  (if (not hat)
    (return false))
  (Variables|Default|SetBogenContainer Container)
  (Variables|Default|SetBogenSlot Slot)
  (bind z ${V("Zustand")})
  (if Release
    (if (or (== z 3) (== z 4))
      (CallFunction|BgLoslassen))
    (return true))
  ; kein Spannen in der Luft, im Wasser, im Sitzen (Spec Fehler/Ränder)
  (bind cmc (Class|Character|GetCharacterMovement :self ${FIG}))
  (bind frei (not (or (or (AI|Components|NavMovement|IsFalling cmc) (Movement|IsSwimming :self cmc)) (Class|BPAshPlayerCharacter|GetAshSitzt :self ${V("AshFigur")}))))
  (if (and (and ${ZIELT} (< z 3)) frei)
    (CallFunction|BgSpannenStarten)
    ; ESRPG-Loslassen schaltet ShouldCharging wieder aus -> BgTick erkennt daran das Loslassen
    (if (>= ${V("Zustand")} 3)
      (Class|BPCharacterBase|SetShouldCharging :self ${FIG} :ShouldCharging true)))
  ; ohne Zielen: Bogen-Schlag über die Faust-Kombo (AC_AshKampf Rollen 11..15, Task 7)
  ; auch während eines Bogen-Schlags (Zustand 5): Klick = Puffer für den nächsten Kombo-Schlag
  (if (and (and (not ${ZIELT}) (or (< z 3) (== z 5))) frei)
    (Class|ACAshKampf|Eingabe :self (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")}) :Schwer false))
  (return true))`);

  await writeFn(BG, "BgLeerlauf", [], `(fn BgLeerlauf ()
  ; Server. S7even 17.10.: Leerlauf-Varianten als ganzer Körper aus dem Mocap-Paket (Bow_St/Cr_Idle02..04, Kanal StateSlot, keine
  ; Oberkörper-Schicht): gesenkter Bogen, steht still, keine Montage -> ab LeerlaufAb eine zufällige Variante; Laufen/Zielen beendet sie
  (bind ch ${FIG})
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ch)))
  (bind geduckt (Movement|IsCrouching :self (Class|Character|GetCharacterMovement :self ch)))
  (bind steht (< (Math|Vector|VectorLength (Transformation|GetVelocity :self ch)) 5.0))
  (if (not (Animation|Montage|IsAnyMontagePlaying :self ai))
    (Variables|Default|SetLeerlaufLaeuft false))
  (if (and ${V("LeerlaufLaeuft")} (or (not steht) (!= ${V("Zustand")} 1)))
    ; Ganzkörper-Montage darf die Beine beim Loslaufen nicht festhalten -> Kanal StateSlot an allen Rechnern beenden
    (CallFunction|BgDrehStopp)
    (Variables|Default|SetLeerlaufLaeuft false))
  (bind ruhig (and (and (== ${V("Zustand")} 1) steht) (not (Animation|Montage|IsAnyMontagePlaying :self ai))))
  (if (not ruhig)
    (Variables|Default|SetLeerlaufAb (+ ${NOW} (Math|Random|RandomFloatinRange ${W("LeerlaufVon")} ${W("LeerlaufBis")})))
    (elif (> ${NOW} ${V("LeerlaufAb")})
      (if geduckt
        (CallFunction|BgSpielen :Zeile (Utilities|Array|Get(acopy) ${W("LeerlaufZeilenCr")} (Math|Random|RandomIntegerinRange 0 (- (Utilities|Array|Length ${W("LeerlaufZeilenCr")}) 1))))
        (else
          (CallFunction|BgSpielen :Zeile (Utilities|Array|Get(acopy) ${W("LeerlaufZeilen")} (Math|Random|RandomIntegerinRange 0 (- (Utilities|Array|Length ${W("LeerlaufZeilen")}) 1))))))
      (Variables|Default|SetLeerlaufLaeuft true)
      (Variables|Default|SetLeerlaufAb (+ ${NOW} (Math|Random|RandomFloatinRange ${W("LeerlaufVon")} ${W("LeerlaufBis")}))))))`);

  await writeFn(BG, "BgSprung", [], `(fn BgSprung ()
  ; Server. S7even 17.10.: Sprung mit Bogen voll aus dem Mocap-Paket statt Bogen-Oberkörper über normalen Sprung-Beinen. Absprung (fällt
  ; und steigt) -> Bow_St_Jump_Idle/Walk/Run ab dem Absprung-Bild, auf die Flugzeit gedehnt; von einer Kante fallen -> Flugpose fast
  ; angehalten; Landung -> Abfedern ab dem Lande-Bild. Nur mit gesenktem Bogen oder beim Zielen (Spannen/Schuss bleiben Oberkörper)
  (bind ch ${FIG})
  (bind luft (Movement|IsFalling :self (Class|Character|GetCharacterMovement :self ch)))
  (if (and luft (not ${V("WarLuft")}))
    (if (and (>= ${V("Zustand")} 1) (<= ${V("Zustand")} 2))
      (bind v (Transformation|GetVelocity :self ch))
      (bind tempo (Math|Vector|VectorLengthXY v))
      (Variables|Default|SetSprungArt (select (> (.z v) 100.0) (select (< tempo 60.0) 0 (select (< tempo 200.0) 1 2)) 3))
      (CallFunction|BgSpielen :Zeile (Utilities|Array|Get(acopy) ${W("SprungZeilen")} ${V("SprungArt")}))
      (Variables|Default|SetSprungAktiv true)))
  (if (and (not luft) ${V("WarLuft")})
    (if ${V("SprungAktiv")}
      (CallFunction|BgSpielen :Zeile (Utilities|Array|Get(acopy) ${W("LandeZeilen")} ${V("SprungArt")}))
      (Variables|Default|SetSprungAktiv false)))
  (Variables|Default|SetWarLuft luft))`);

  await writeFn(BG, "BgZittern", [], ZITTERN);

  {
    const g = await graphNames(BG);
    await writeFn(BG, "BgTick", [], bgTick(g.includes("BgAnlaufStopp"), g.includes("BgZielWechsel")));
  }
  await compile(BG, false);

  const ECHT = "(Utilities|Time|GetRealTimeSeconds)";
  const SPIELER = "(Utilities|Array|Length (Class|GameStateBase|GetPlayerArray :self (Game|GetGameState)))";
  const MIX = "/Game/Ash/Systems/Combat/SoundMix_AshFokus.SoundMix_AshFokus";
  await writeFn(BG, "BgZeitlupe", [], `(fn BgZeitlupe ()
  ; Runde 3, Server, Spieler allein: voll gespannt -> globale Zeit ZeitlupeFaktor höchstens ZeitlupeDauer s (echte Zeit); endet beim
  ; Schuss/Abbruch oder wenn ein Mitspieler beitritt, danach ZeitlupeAbkling s Pause. Mit Mitspieler: BgFokus auf dem eigenen Rechner
  (bind echt ${ECHT})
  (bind allein (<= ${SPIELER} 1))
  (if ${V("ZlAn")}
    (if (or (or (!= ${V("Zustand")} 4) (not allein)) (> (- echt ${V("ZlStart")}) ${W("ZeitlupeDauer")}))
      (Utilities|Time|SetGlobalTimeDilation :TimeDilation 1.0)
      (Variables|Default|SetZlAn false)
      (Variables|Default|SetZlBereit (+ echt ${W("ZeitlupeAbkling")})))
    (else
      (if (and (and (== ${V("Zustand")} 4) allein) (>= echt ${V("ZlBereit")}))
        (Utilities|Time|SetGlobalTimeDilation :TimeDilation ${W("ZeitlupeFaktor")})
        (Variables|Default|SetZlAn true)
        (Variables|Default|SetZlStart echt)))))`);

  await writeFn(BG, "BgWuchtZurueck", [], `(fn BgWuchtZurueck ()
  ; Server. Abschluss-Prüfer 17.10.: der Wucht-Faktor des starken Schusses (1,01) blieb an späteren Schwert-/Fausthieben hängen
  ; (voller Rückstoß + Taumeln). Ohne Bogen in der Hand zurück auf 1,0; nach dem Treffer setzt ihn BP_AshPfeil.AshPfeilTreffer zurück
  (bind hat (CallFunction|BgHatBogen))
  (bind k (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")}))
  (if (and (not hat) (Math|Float|NearlyEqual(Float) (Class|ACAshKampf|GetAshSchadenFaktor :self k) 1.01 0.0001))
    (Class|ACAshKampf|SetAshSchadenFaktor :self k :AshSchadenFaktor 1.0)))`);

  await writeFn(BG, "BgFokus", [], `(fn BgFokus ()
  ; Runde 3, eigener Rechner, mit Mitspieler: gleiche Regeln wie die Zeitlupe, die Welt läuft normal – nur Ton gedämpft
  ; (SoundMix_AshFokus) und kein Zittern (BgZittern). Zustand kommt repliziert vom Server
  (bind ch ${FIG})
  (if (Pawn|IsLocallyControlled :self ch)
    (bind echt ${ECHT})
    (bind koop (> ${SPIELER} 1))
    (if ${V("FkAn")}
      (if (or (or (!= ${V("Zustand")} 4) (not koop)) (> (- echt ${V("FkStart")}) ${W("ZeitlupeDauer")}))
        (Audio|PopSoundMixModifier :InSoundMixModifier "${MIX}")
        (Variables|Default|SetFkAn false)
        (Variables|Default|SetFkBereit (+ echt ${W("ZeitlupeAbkling")})))
      (else
        (if (and (and (== ${V("Zustand")} 4) koop) (>= echt ${V("FkBereit")}))
          (Audio|PushSoundMixModifier :InSoundMixModifier "${MIX}")
          (Variables|Default|SetFkAn true)
          (Variables|Default|SetFkStart echt))))))`);
  await compile(BG, false);

  await writeFn(BG, "BgKoecherRechnen", [], `(fn BgKoecherRechnen ()
  ; Server, alle 0,2 s: Köcher sichtbar, solange ein Bogen in der Schnellleiste liegt; Anzahl = min(Pfeile der gewählten Art, Plätze)
  (if (>= ${NOW} ${V("KoecherNaechst")})
    (Variables|Default|SetKoecherNaechst (+ ${NOW} 0.2))
    (bind liste (Container|Items|GetItemList :self ${HB}))
    (Variables|Default|SetKoecherHat false)
    (for b ${W("BogenNamen")}
      (if (Utilities|Map|Contains liste b)
        (Variables|Default|SetKoecherHat true)))
    (if ${V("KoecherHat")}
      (CallFunction|BgPfeilWaehlen)
      ; keine Pfeilart gewählt (None) -> BgArtMenge zählte die leeren Plätze -> 0
      (bind ok (Utilities|Array|ContainsItem ${W("PfeilArten")} ${V("PfeilArt")}))
      (Variables|Default|SetKoecherAnzahl (select ok (Math|Integer|Clamp(Integer) (CallFunction|BgArtMenge :Art ${V("PfeilArt")}) 0 (Utilities|Array|Length ${W("KoecherLagen")})) 0))
      (Variables|Default|SetKoecherArt (Utilities|Array|FindItem ${W("PfeilArten")} ${V("PfeilArt")}))
      (else
        (Variables|Default|SetKoecherAnzahl -1)))))`);

  await writeFn(BG, "BgKoecherZeigen", [], `(fn BgKoecherZeigen ()
  ; jeder Rechner, nur bei Änderung: Köcher-Bauteile der Figur (AshKoecher + AshKoecherPfeile, bogen_setup.py koecher) an den Sockel
  ; AshHalter_Ruecken_Koecher (Rücken, S7even 17.10.), sichtbar ab Anzahl 0, Pfeile = erste KoecherAnzahl Plätze mit dem Modell der Art
  (if (not (Utilities|IsValidClass (Utilities|GetClass ${V("KoecherPfeileTeil")})))
    (for c (Actor|GetComponentsByClass :self ${FIG} :ComponentClass "/Script/Engine.StaticMeshComponent")
      (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName c) "AshKoecher")
        (Variables|Default|SetKoecherTeil (Utilities|Casting|CastToStaticMeshComponent :Object c)))
      (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName c) "AshKoecherPfeile")
        (Variables|Default|SetKoecherPfeileTeil (Utilities|Casting|CastToInstancedStaticMeshComponent :Object c)))))
  (bind n ${V("KoecherAnzahl")})
  (bind art ${V("KoecherArt")})
  (if (and (Utilities|IsValidClass (Utilities|GetClass ${V("KoecherPfeileTeil")})) (or (!= n ${V("KoecherGezeigt")}) (!= art ${V("KoecherArtGezeigt")})))
    (Variables|Default|SetKoecherGezeigt n)
    (Variables|Default|SetKoecherArtGezeigt art)
    (bind k ${V("KoecherTeil")})
    (bind f ${V("KoecherPfeileTeil")})
    (Transformation|AttachComponentToComponent :self k :Parent (Class|Character|GetMesh :self ${FIG}) :SocketName "AshHalter_Ruecken_Koecher" :LocationRule "SnapToTarget" :RotationRule "SnapToTarget" :ScaleRule "KeepRelative")
    (Development|SetHiddeninGame :self k :NewHidden (< n 0))
    (Development|SetHiddeninGame :self f :NewHidden (< n 1))
    (if (Utilities|Array|IsValidIndex ${W("PfeilModelle")} art)
      (Components|StaticMesh|SetStaticMesh :self f :NewMesh (Utilities|Array|Get(acopy) ${W("PfeilModelle")} art)))
    (Components|InstancedStaticMesh|ClearInstances :self f)
    (Variables|Default|SetKoecherZeig ${W("KoecherLagen")})
    (Utilities|Array|Resize ${V("KoecherZeig")} (Math|Integer|Clamp(Integer) n 0 (Utilities|Array|Length ${W("KoecherLagen")})))
    (Components|InstancedStaticMesh|AddInstances :self f :InstanceTransforms ${V("KoecherZeig")} :bShouldReturnIndices false :bWorldSpace false)))`);
  await compile(BG, false);

  const graph = { refPath: `${BG}:EventGraph` };
  await tickLeeren();
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (Components|SetIsReplicated :ShouldReplicate true)
  (CallFunction|BgVerbinden))

(event EventTick (DeltaSeconds)
  (CallFunction|BgZittern)
  (CallFunction|BgFokus)
  (CallFunction|BgKoecherZeigen)
  (CallFunction|BgSehneHand)
  (if (Networking|HasAuthority :self (Components|GetOwner))
    (CallFunction|BgKoecherRechnen)
    (CallFunction|BgTick)
    (CallFunction|BgZeitlupe)
    (CallFunction|BgWuchtZurueck)
    (CallFunction|BgSprung)))

(event EventEndPlay (EndPlayReason)
  ; Figur weg während Zeitlupe/Fokus (Tod, Verlassen) -> Zeit und Ton zurück
  (if ${V("ZlAn")}
    (Utilities|Time|SetGlobalTimeDilation :TimeDilation 1.0))
  (if ${V("FkAn")}
    (Audio|PopSoundMixModifier :InSoundMixModifier "${MIX}")))` });
  await compile(BG);
}

// SpawnActorfromClass: Pins aus „Expose on Spawn“ (ProjectileHandle) und Instigator kennt der DSL beim Anlegen nicht -> nachträglich
// je Pin einen neuen Getter-Knoten anlegen und verbinden
async function spawnPins(fn, verbindungen) {
  const graph = { refPath: `${BG}:${fn}` };
  const nodes = [];
  for (const n of await call("find_nodes", { graph, title: "" })) nodes.push([n, await info(n)]);
  const sp = nodes.find(([, i]) => /SpawnActor/.test(i.type_id ?? ""));
  if (!sp) throw new Error(`${fn}: kein SpawnActor-Knoten`);
  const [sn, si] = sp;
  let y = 400;
  for (const [pinName, getter] of Object.entries(verbindungen)) {
    const k = si.input_pins.findIndex(p => p.name === pinName);
    if (k < 0) throw new Error(`${fn}: Pin ${pinName} fehlt am Spawn (${si.input_pins.map(p => p.name)})`);
    const g = await call("create_node", { graph, type_id: getter, pos: { x: -300, y: (y += 120) } });
    const gi = await info(g);
    await call("connect_pins", { output_pin: pin(g, "out", gi.output_pins.findIndex(p => p.name !== "then")), input_pin: pin(sn, "in", k) });
  }
  console.log(`ASH-BG ${fn}: Spawn-Pins ${Object.keys(verbindungen)} verbunden`);
}

// Archer Aufgabe 4 (Plan 2026-10-18-bogen-archer-bewegung): Anlaufen/Abstoppen als Root-Motion-Montagen im Kanal StateSlot, Server.
// Zeilen/Werte: bogen_setup.py archer_startstopp (AnlaufZeilen Haltung*4 + Richtung, StoppZeilen Haltung*8 + Richtung*2 + Fuß).
// Danach bogen_setup.py speichern.
if (STEPS.includes("anlaufstopp")) {
  await ensureVars(BG, [["AnlaufZeilen", ROW, liste], ["StoppZeilen", ROW, liste], ["StoppLaenge", "float", liste], ["AnlaufAn", "bool", werte],
    ["StoppAn", "bool", werte], ["AnlaufDauer", "float", werte], ["AsLaeuft", "int"], ["AsBis", "float"], ["AsWarEingabe", "bool"], ["AsFrisch", "bool"],
    ["AsMontage", { class: "/Script/Engine.AnimMontage" }], ["AsHaltung", "int"]]);
  await compile(BG, false);
  const RICHT = d => `(select (<= (Math|Float|Absolute(Float) ${d}) 45.0) 0 (select (>= (Math|Float|Absolute(Float) ${d}) 135.0) 2 (select (> ${d} 0.0) 1 3)))`;
  await writeFn(BG, "BgAnlaufStopp", [], `(fn BgAnlaufStopp ()
  ; Server. Losgehen aus dem Stand -> Anlauf (Richtung der Eingabe zur Figur, AnlaufDauer s, dann übernimmt die Lauf-Mischung); Loslassen
  ; im Lauf -> Stopp (Richtung der Bewegung, Fuß: linker Fuß höher = LU). Nur gesenkt oder zielend (Zustand 1/2), am Boden, ohne fremde
  ; Montage (Leerlauf und Dreh-Schritt zählen nicht). Neue Eingabe bricht den Stopp ab, Loslassen den Anlauf; eine andere Montage
  ; (Schlag, Treffer, Ausweichen …) oder ein Haltungswechsel (Zielen, Ducken) beendet beide sofort – der Kanal StateSlot läge sonst darüber.
  (bind ch ${FIG})
  (bind cm (Class|Character|GetCharacterMovement :self ch))
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ch)))
  (bind acc (Pawn|Components|CharacterMovement|GetCurrentAcceleration :self cm))
  (bind eingabe (> (Math|Vector|VectorLength acc) 1.0))
  (bind v (Transformation|GetVelocity :self ch))
  (bind tempo (Math|Vector|VectorLengthXY v))
  (bind gd (Movement|IsCrouching :self cm))
  (bind frei (and (and (not (Movement|IsFalling :self cm)) (>= ${V("Zustand")} 1)) (<= ${V("Zustand")} 2)))
  (bind h (+ (select gd 2 0) (select (== ${V("Zustand")} 2) 1 0)))
  (bind lief ${V("AsLaeuft")})
  (bind dreht (Class|ACAshKampf|GetDreht :self (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")})))
  ; fremd = eine andere gültige aktive Montage (ausblendende zählen nicht – GetCurrentActiveMontage ist dann leer), nicht Leerlauf/Dreh-Schritt
  (bind cur (Animation|Montage|GetCurrentActiveMontage :self ai))
  (bind fremd (and (and (Utilities|IsValidClass (Utilities|GetClass cur)) (Utilities|Operators|NotEqual(!=) cur ${V("AsMontage")})) (not (or (or ${V("LeerlaufLaeuft")} dreht) (> lief 0)))))
  ; Abschluss-Prüfung 18.10.: nicht aus dem Sprint; beim Zielen nur fast waagerecht (der Kanal StateSlot läge über der Zielneigung);
  ; Stopp ab 60 % des aktuellen Höchsttempos (Gehen, geduckt zielend ~97 cm/s), aber nicht über 130 % des Lauf-Tempos (Sprint)
  (bind sprint (or (Class|BPCharacterPlayer|GetIsSprinting :self ch) (Class|BPCharacterPlayer|GetShouldSprint :self ch)))
  (bind ziel (Pawn|GetBaseAimRotation :self ch))
  (bind zielOk (or (!= ${V("Zustand")} 2) (<= (Math|Float|Absolute(Float) (Math|Rotator|NormalizeAxis (.pitch ziel))) 15.0)))
  (bind hoechst (select gd (Class|CharacterMovementComponent|GetMaxWalkSpeedCrouched cm) (Class|CharacterMovementComponent|GetMaxWalkSpeed cm)))
  (bind lauf0 (Utilities|Array|Get(acopy) (Class|BPAshPlayerCharacter|GetAshBogenTempoSt :self ${V("AshFigur")}) 0))
  (bind stoppNeu (and (and (and ${W("StoppAn")} (not eingabe)) ${V("AsWarEingabe")})
    (and (and (and frei (> tempo (* 0.6 hoechst))) (and (< tempo (* 1.3 lauf0)) (not sprint))) (and (not fremd) zielOk))))
  ; laufender Anlauf/Stopp endet (ohne neuen Stopp): Anlauf nach AnlaufDauer oder ohne Eingabe, Stopp bei Eingabe oder am Ende,
  ; beide bei fremder Montage/Haltungswechsel; am natürlichen Stopp-Ende kein Abbruch (sonst träfe er einen folgenden Leerlauf)
  (bind fremdNeu (or (!= h ${V("AsHaltung")}) (Utilities|Operators|NotEqual(!=) (Animation|Montage|GetCurrentActiveMontage :self ai) ${V("AsMontage")})))
  (if (and (> lief 0) (not stoppNeu))
    (if (or (or (not frei) fremdNeu) (or (and (== lief 1) (or (not eingabe) (> ${NOW} ${V("AsBis")}))) (and (== lief 2) (or eingabe (> ${NOW} ${V("AsBis")})))))
      (if (or (== lief 1) (and (< ${NOW} (- ${V("AsBis")} 0.3)) (or (or (not frei) fremdNeu) eingabe)))
        (CallFunction|BgDrehStopp))
      (Variables|Default|SetAsLaeuft 0)))
  (if stoppNeu
    (bind d (.yaw (Math|Rotator|Delta(Rotator) (Math|Conversions|RotationFromXVector v) (Transformation|GetActorRotation :self ch))))
    (bind mesh (Class|Character|GetMesh :self ch))
    (bind fuss (select (> (.z (Transformation|GetSocketLocation :self mesh :InSocketName "ball_l")) (.z (Transformation|GetSocketLocation :self mesh :InSocketName "ball_r"))) 0 1))
    (bind i (+ (* h 8) (+ (* ${RICHT("d")} 2) fuss)))
    (CallFunction|BgSpielen :Zeile (Utilities|Array|Get(acopy) ${W("StoppZeilen")} i))
    (Variables|Default|SetLeerlaufLaeuft false)
    (Variables|Default|SetAsMontage (Animation|Montage|GetCurrentActiveMontage :self ai))
    (Variables|Default|SetAsHaltung h)
    (Variables|Default|SetAsLaeuft 2)
    (Variables|Default|SetAsBis (+ ${NOW} (Utilities|Array|Get(acopy) ${W("StoppLaenge")} i))))
  ; Anlauf beim Übergang ohne -> mit Eingabe, solange die Figur fast steht (unter 100 cm/s – unabhängig von der Bildrate), nur wenn sie
  ; höchstens 20° neben der Kamera steht (sonst liefe der Anlauf schräg zur Blickrichtung), nicht beim Sprint; ein Dreh-Schritt endet erst
  (bind blick (Math|Float|Absolute(Float) (Math|Rotator|NormalizeAxis (- (.yaw ziel) (.yaw (Transformation|GetActorRotation :self ch))))))
  (if (and (and (and ${W("AnlaufAn")} eingabe) (not ${V("AsWarEingabe")})) (and (and (and frei (< tempo 100.0)) (and (not fremd) (not dreht))) (and (and (not sprint) zielOk) (<= blick 20.0))))
    (bind da (.yaw (Math|Rotator|Delta(Rotator) (Math|Conversions|RotationFromXVector acc) (Transformation|GetActorRotation :self ch))))
    (CallFunction|BgSpielen :Zeile (Utilities|Array|Get(acopy) ${W("AnlaufZeilen")} (+ (* h 4) ${RICHT("da")})))
    (Variables|Default|SetLeerlaufLaeuft false)
    (Variables|Default|SetAsMontage (Animation|Montage|GetCurrentActiveMontage :self ai))
    (Variables|Default|SetAsHaltung h)
    (Variables|Default|SetAsLaeuft 1)
    (Variables|Default|SetAsBis (+ ${NOW} ${W("AnlaufDauer")})))
  (Variables|Default|SetAsWarEingabe eingabe))`);
  await compile(BG, false);
  await writeFn(BG, "BgTick", [], bgTick(true, (await graphNames(BG)).includes("BgZielWechsel")));
  await compile(BG, false);
}

// Archer Aufgabe 5d: Bogen anheben/absenken als Oberkörper-Montage, wenn das Zielen beginnt/endet (Zeilen: bogen_setup.py archer_zielen)
if (STEPS.includes("zielwechsel")) {
  await ensureVars(BG, [["ZielAnSt", ROW, werte], ["ZielAnCr", ROW, werte], ["ZielAus", ROW, werte], ["ZielWar", "bool"],
    ["LetzteMontage", { class: "/Script/Engine.AnimMontage" }], ["HaltZeile", ROW, werte], ["HaltLaeuft", "bool"]]);
  await compile(BG, false);
  await writeFn(BG, "BgHalten", [], `(fn BgHalten ()
  ; Server. Die Spann-Montage (Aim_Pull, Tempo 1,5) ist nur 1 s lang – ab 0,6 s Spannen übernimmt die Halte-Zeile (dasselbe Original am
  ; Endstand fast angehalten, bogen_setup.py archer_zielen), einmal je Spannen
  (if (< ${V("Zustand")} 3)
    (Variables|Default|SetHaltLaeuft false))
  (if (and (and (>= ${V("Zustand")} 3) (<= ${V("Zustand")} 4)) (and (not ${V("HaltLaeuft")}) (>= (- ${NOW} ${V("SpannStart")}) 0.6)))
    (CallFunction|BgSpielen :Zeile ${W("HaltZeile")})
    (Variables|Default|SetHaltLaeuft true)))`);
  await compile(BG, false);
  await writeFn(BG, "BgSpielen", [["Zeile", ROW]], BGSPIELEN_MIT);
  await compile(BG, false);
  await writeFn(BG, "BgZielWechsel", [], `(fn BgZielWechsel ()
  ; Server. Zielen beginnt (gesenkt -> zielend) -> Idle_2_Aim_Fast (geduckt eigene Fassung); Zielen endet -> Aim_2_Idle. Nur ohne Spannen/Schlag
  ; und ohne fremde Montage
  ; (Zustand 1/2; ein abgebrochenes Spannen ist im selben Bild schon wieder 1)
  (bind ziel ${ZIELT})
  (bind z ${V("Zustand")})
  (bind gd (Movement|IsCrouching :self (Class|Character|GetCharacterMovement :self ${FIG})))
  ; fremde Montage (Treffer, Ausweichen … – nicht über BgSpielen gestartet) läuft -> kein Anheben/Absenken, es läge im Oberkörper darüber
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})))
  ; Abschluss-Prüfung 18.10.: nur eine gültige aktive Montage zählt (eine ausblendende eigene, z. B. der abgebrochene Stopp, ist keine)
  (bind cur (Animation|Montage|GetCurrentActiveMontage :self ai))
  (bind fremd (and (Utilities|IsValidClass (Utilities|GetClass cur)) (Utilities|Operators|NotEqual(!=) cur ${V("LetzteMontage")})))
  ; Prüfer 18.10.: nur ohne Laufeingabe – die Stand-Animationen sprangen im Laufen über die schwingenden Arme (Hand bis 47 cm); beim Laufen
  ; wechselt die Mischung der Lauf-Sätze (BS_Ash_BowMove_Stand <-> StZiel) allein
  ; „Stand“ = keine Laufeingabe (auch beim Abbremsen und im Stopp-Schritt – dort passt das Heben über die Beine)
  (bind steht (< (Math|Vector|VectorLength (Pawn|Components|CharacterMovement|GetCurrentAcceleration :self (Class|Character|GetCharacterMovement :self ${FIG}))) 1.0))
  (if (and (and (and (>= z 1) (<= z 2)) (not fremd)) steht)
    (if (and ziel (not ${V("ZielWar")}))
      (CallFunction|BgSpielen :Zeile (select gd ${W("ZielAnCr")} ${W("ZielAnSt")})))
    (if (and (not ziel) ${V("ZielWar")})
      (CallFunction|BgSpielen :Zeile ${W("ZielAus")})))
  (Variables|Default|SetZielWar ziel)
  (CallFunction|BgHalten))`);
  await compile(BG, false);
  await writeFn(BG, "BgTick", [], bgTick((await graphNames(BG)).includes("BgAnlaufStopp"), true));
  await compile(BG, false);
}

if (STEPS.includes("drehen")) {
  // Task 4 (ersetzt bewegung_abp.mjs bogen_drehen): mit Bogen immer zur Kamera (Entscheidung 4), Tempo nur beim Zielen langsam
  const cm = "(Variables|Character|GetCharacterMovement)";
  const bogenWerte = { category: "Ash|Bogen" };
  await ensureVars(CH, [["AshBogenTempoSt", "float", { container: "ARRAY", ...bogenWerte }], ["AshBogenTempoCr", "float", { container: "ARRAY", ...bogenWerte }],
    ["AshBogenSprintTempo", "float", bogenWerte], ["AshBogenZielAnteil", "float", bogenWerte],
    ["AshBogenAltRun", "float"], ["AshBogenAltDuck", "float"], ["AshBogenAltSprint", "float"], ["AshBogenSprintAn", "bool"],
    ["AshBogenTempoPatrouille", "float", bogenWerte]]);
  await compile(CH, false);
  await writeFn(CH, "AshBogenDrehen", [], `(fn AshBogenDrehen ()
  ; Bogen in der Hand (AC_AshBogen.Zustand >= 1), kein Sprint, keine Drehsperre (Drehrate 0 von AshGASPMove) -> zur Kamera, auch gesenkt
  (bind bogen (and (and (>= (Class|ACAshBogen|GetZustand :self (Variables|Default|GetAshBogen)) 1) (not (Variables|State|Interactions|GetIsSprinting)))
    (> (.yaw (Class|CharacterMovementComponent|GetRotationRate ${cm})) 0.0)))
  (if bogen
    (if (not (Variables|Default|GetAshBogenDreht))
      (Variables|Default|SetAshDrehAltOrient (Class|CharacterMovementComponent|GetOrientRotationtoMovement ${cm}))
      (Variables|Default|SetAshDrehAltWunsch (Class|CharacterMovementComponent|GetUseControllerDesiredRotation ${cm}))
      ; ESRPG-Zieltempi merken: ESRPG zieht das Höchsttempo jedes Bild an RunSpeed/CrouchSpeed heran (Tempo-Spur 17.10.: 185 -> ~225)
      (Variables|Default|SetAshBogenAltRun (Variables|Settings|Base|GetRunSpeed))
      (Variables|Default|SetAshBogenAltDuck (Variables|Settings|Base|GetCrouchSpeed))
      (Variables|Default|SetAshBogenDreht true)))
  ; Tempo (S7even 17.10.: „Tempo wie Mocap“, keine Mischungen): Höchsttempo = Wurzel-Tempo der Mocap-Laufanimation in Laufrichtung
  ; (AshBogenTempoSt/Cr für 0/45/90/135/180°, bogen_setup.py mocap), beim Zielen × AshBogenZielAnteil – so passen die Füße
  (bind geduckt (Movement|IsCrouching :self ${cm}))
  (bind acc (Pawn|Components|CharacterMovement|GetCurrentAcceleration :self ${cm}))
  ; ohne Laufeingabe gilt das Vorwärts-Tempo (Winkel 0)
  (bind w (select (> (Math|Vector|VectorLength acc) 1.0) (Math|Float|Absolute(Float) (.yaw (Math|Rotator|Delta(Rotator) (Math|Conversions|RotationFromXVector acc) (Transformation|GetActorRotation)))) 0.0))
  (bind i (Math|Integer|Clamp(Integer) (Math|Float|Floor (/ w 45.0)) 0 3))
  (bind f (Math|Float|Clamp(Float) (/ (- w (* (Math|Conversions|ToFloat(Integer) i) 45.0)) 45.0) 0.0 1.0))
  (bind st0 (Utilities|Array|Get(acopy) (Variables|Ash|Bogen|GetAshBogenTempoSt) i))
  (bind st1 (Utilities|Array|Get(acopy) (Variables|Ash|Bogen|GetAshBogenTempoSt) (+ i 1)))
  (bind cr0 (Utilities|Array|Get(acopy) (Variables|Ash|Bogen|GetAshBogenTempoCr) i))
  (bind cr1 (Utilities|Array|Get(acopy) (Variables|Ash|Bogen|GetAshBogenTempoCr) (+ i 1)))
  ; Archer-Bewegung (S7even 18.10., Entwurf 2026-10-18-bogen-archer-bewegung): alle Richtungen vorhanden -> immer zur Kamera, Tempo je Richtung
  (bind lauf (select geduckt (Math|Float|Lerp cr0 cr1 f) (Math|Float|Lerp st0 st1 f)))
  (bind tempo (* lauf (select (Variables|State|Interactions|GetShouldAiming) (Variables|Ash|Bogen|GetAshBogenZielAnteil) 1.0)))
  ; Archer Aufgabe 4: im Stand ohne Zielen bleibt die Figur stehen (Oberkörper folgt per Zielversatz, ab 60° Dreh-Schritt in AC_AshKampf.DrehTick)
  ; Paket-Abgleich 19.10. abends: in der Schuss-Kombo (AC_AshKampf.Schlag 16..18) dreht die Figur zur Kamera – im Paket macht das
  ; SnapRotation beim Eintritt in jeden Range-Combo-Zustand (0,4 s hart zur Blickrichtung); hier über die Drehrate (540°/s)
  (bind schlag (Class|ACAshKampf|GetSchlag :self (Variables|Default|GetAshKampf)))
  (bind folgt (or (or (> (Math|Vector|VectorLength acc) 1.0) (Variables|State|Interactions|GetShouldAiming)) (and (>= schlag 16) (<= schlag 18))))
  (if bogen
    (Class|CharacterMovementComponent|SetOrientRotationtoMovement false ${cm})
    (Class|CharacterMovementComponent|SetUseControllerDesiredRotation folgt ${cm})
    (Class|CharacterMovementComponent|SetRotationRate (Math|Rotator|MakeRotator 0.0 0.0 (select (> (Variables|Default|GetAshBogenDrehTempo) 0.0) (Variables|Default|GetAshBogenDrehTempo) 540.0)) ${cm})
    ; ESRPGs Zielwerte selbst auf das Mocap-Tempo stellen (sonst zieht ESRPG das Höchsttempo zurück zu 515/232)
    (Variables|Settings|Base|SetRunSpeed tempo)
    (Variables|Settings|Base|SetCrouchSpeed tempo)
    (Class|CharacterMovementComponent|SetMaxWalkSpeed tempo ${cm})
    (Class|CharacterMovementComponent|SetMaxWalkSpeedCrouched tempo ${cm}))
  (if (and (not bogen) (Variables|Default|GetAshBogenDreht))
    (Class|CharacterMovementComponent|SetOrientRotationtoMovement (Variables|Default|GetAshDrehAltOrient) ${cm})
    (Class|CharacterMovementComponent|SetUseControllerDesiredRotation (Variables|Default|GetAshDrehAltWunsch) ${cm})
    ; ESRPG-Zieltempi zurück
    (Variables|Settings|Base|SetRunSpeed (Variables|Default|GetAshBogenAltRun))
    (Variables|Settings|Base|SetCrouchSpeed (Variables|Default|GetAshBogenAltDuck))
    (Class|CharacterMovementComponent|SetMaxWalkSpeed (select (Variables|State|Interactions|GetIsSprinting) (Variables|Settings|Interactions|GetSprintSpeed) (Variables|Default|GetAshBogenAltRun)) ${cm})
    (Class|CharacterMovementComponent|SetMaxWalkSpeedCrouched (Variables|Default|GetAshBogenAltDuck) ${cm})
    (Variables|Default|SetAshBogenDreht false))
  ; Sprint mit Bogen in der Hand: ESRPGs SprintSpeed = Bow_Sprint-Tempo (S7even 17.10.: Tempo wie Mocap), beim Weglegen zurück
  (bind hand (>= (Class|ACAshBogen|GetZustand :self (Variables|Default|GetAshBogen)) 1))
  (if (and hand (not (Variables|Default|GetAshBogenSprintAn)))
    (Variables|Default|SetAshBogenAltSprint (Variables|Settings|Interactions|GetSprintSpeed))
    (Variables|Default|SetAshBogenSprintAn true))
  (if hand
    (Variables|Settings|Interactions|SetSprintSpeed (Variables|Ash|Bogen|GetAshBogenSprintTempo))
    (if (and (Variables|State|Interactions|GetIsSprinting) (not geduckt))
      (Class|CharacterMovementComponent|SetMaxWalkSpeed (Variables|Ash|Bogen|GetAshBogenSprintTempo) ${cm})))
  (if (and (not hand) (Variables|Default|GetAshBogenSprintAn))
    (Variables|Settings|Interactions|SetSprintSpeed (Variables|Default|GetAshBogenAltSprint))
    (Variables|Default|SetAshBogenSprintAn false)))`);
  await compile(CH, false);
}

if (STEPS.includes("treffer")) {
  // Task 8: Treffer mit Bogen in der Hand -> Bogen-Treffer-Animation der Richtung; Treffer bricht Spannen ab (Quelle auch in add_combat.mjs)
  const C = n => `(Variables|Ash|Combat|Get${n})`;
  await ensureVars(CH, [["BogenTreffer", ROW, { container: "ARRAY", category: "Ash|Combat" }], ["BogenTrefferCr", ROW, { container: "ARRAY", category: "Ash|Combat" }], ["AshLetzteRichtung", "int", { category: "Ash|Combat" }],
    ["BogenTrefferVorn", ROW, { container: "ARRAY", category: "Ash|Combat" }]]);
  await compile(CH, false);
  await writeFn(CH, "AshSetHitReaction", [["Causer", { class: "/Script/Engine.Actor" }]], `(fn AshSetHitReaction (Causer)
  ; vorn < 45 Grad, hinten > 135 Grad, sonst links/rechts nach der Seite des Angreifers; ohne Angreifer: vorn
  ; Bogen-Kapitel 17.10.: Bogen in der Hand -> Bogen-Treffer (BogenTreffer/BogenTrefferCr: Ash_Bogen_Treffer_<St|Cr>_<F|B|L|R>),
  ; und ein Treffer bricht das Spannen ab (nichts verbraucht)
  (bind angle (CallFunction|AshAngleTo :Other Causer))
  (bind bk (Variables|Default|GetAshBogen))
  (bind bogen (>= (Class|ACAshBogen|GetZustand :self bk) 1))
  ; Archer 18.10.: Listen mit 8 Plätzen, + 4 beim Zielen/Spannen (Zustand 2..4, vor dem Abbruch gemessen – ESRPG beendet das Zielen beim Treffer)
  (bind zv (select (and (>= (Class|ACAshBogen|GetZustand :self bk) 2) (<= (Class|ACAshBogen|GetZustand :self bk) 4)) 4 0))
  (bind cr (Movement|IsCrouching :self (Variables|Character|GetCharacterMovement)))
  (if (>= (Class|ACAshBogen|GetZustand :self bk) 3)
    (Class|ACAshBogen|BgAbbrechen :self bk))
  (Utilities|IsValid Causer
    (:"Is Valid"
      (bind side (Math|Vector|DotProduct (Transformation|GetActorRightVector) (- (Transformation|GetActorLocation :self Causer) (Transformation|GetActorLocation))))
      (bind w (select (< angle 45.0) 0 (select (> angle 135.0) 1 (select (> side 0.0) 3 2))))
      (Variables|Ash|Combat|SetAshLetzteRichtung w)
      ; S7even 17.10. nachmittags: von vorn aufrecht zufällig eine Variante aus BogenTrefferVorn (Bow_St_Hit_Ligjt_F, Paket-Reaktionen MeleeHit06/08)
      (bind nv (Utilities|Array|Length ${C("BogenTrefferVorn")}))
      (bind vorn (Utilities|Array|Get(acopy) ${C("BogenTrefferVorn")} (Math|Random|RandomIntegerinRange 0 (- nv 1))))
      (bind row (select bogen (select cr (Utilities|Array|Get(acopy) ${C("BogenTrefferCr")} (+ w zv)) (select (and (and (== w 0) (> nv 0)) (== zv 0)) vorn (Utilities|Array|Get(acopy) ${C("BogenTreffer")} (+ w zv))))
        (select (== w 0) ${C("HitReactF")} (select (== w 1) ${C("HitReactB")} (select (== w 3) ${C("HitReactR")} ${C("HitReactL")})))))
      (Utilities|Map|Add (Variables|Settings|Anims|GetHitReactionAnims) (Variables|State|Interactions|GetStance) row))
    (:"Is Not Valid"
      (Variables|Ash|Combat|SetAshLetzteRichtung 0)
      (Utilities|Map|Add (Variables|Settings|Anims|GetHitReactionAnims) (Variables|State|Interactions|GetStance) (select bogen (Utilities|Array|Get(acopy) ${C("BogenTreffer")} zv) ${C("HitReactF")})))))`);
  await compile(CH, false);
}

if (STEPS.includes("tod")) {
  // Task 8: Tod mit Bogen (Quelle auch in add_tod_grab.mjs) – nach Schritt treffer (AshLetzteRichtung)
  const DN_C = "/Game/Ash/Systems/Combat/AC_AshDowned.AC_AshDowned_C";
  await ensureVars(CH, [["BogenTod", { refPath: "/Script/Engine.DataTableRowHandle" }, { container: "ARRAY", category: "Ash|Combat" }], ["BogenTodCr", { refPath: "/Script/Engine.DataTableRowHandle" }, { container: "ARRAY", category: "Ash|Combat" }], ["AshTodNormal", { refPath: "/Script/Engine.DataTableRowHandle" }, { category: "Ash|Combat" }], ["AshLetzteRichtung", "int", { category: "Ash|Combat" }]]);
  await compile(CH, false);
  await writeFn(CH, "AshHealthZero", [], `(fn AshHealthZero (InstigatedBy)
  ; Server, Leben auf 0: im Koop am Boden, sonst Tod (ESRPG Death)
  ; Bogen-Kapitel 17.10.: mit Bogen in der Hand spielt ESRPGs Tod-Zeile den Bogen-Tod der letzten Trefferrichtung (AshLetzteRichtung aus
  ; AshSetHitReaction; Treffer von vorn -> fällt nach hinten), sonst die gemerkte normale Tod-Zeile (AshTodNormal)
  (bind w (+ (Variables|Ash|Combat|GetAshLetzteRichtung) (select (and (>= (Class|ACAshBogen|GetZustand :self (Variables|Default|GetAshBogen)) 2) (<= (Class|ACAshBogen|GetZustand :self (Variables|Default|GetAshBogen)) 4)) 4 0)))
  (bind bogen (>= (Class|ACAshBogen|GetZustand :self (Variables|Default|GetAshBogen)) 1))
  (bind cr (Movement|IsCrouching :self (Variables|Character|GetCharacterMovement)))
  (Variables|Settings|Anims|SetDeathDefaultAnim (select bogen (select cr (Utilities|Array|Get(acopy) (Variables|Ash|Combat|GetBogenTodCr) w) (Utilities|Array|Get(acopy) (Variables|Ash|Combat|GetBogenTod) w)) (Variables|Ash|Combat|GetAshTodNormal)))
  (bind dn (Utilities|Casting|CastToAC_AshDowned :Object (Actor|GetComponentbyClass :self self :ComponentClass "${DN_C}"))
    (:then
      (bind can (Class|ACAshDowned|CanGoDown :self dn))
      (if can
        (Class|ACAshDowned|EnterDowned :self dn :Instigator InstigatedBy)
        (else
          (Interactions|Base|Death :KillerController InstigatedBy))))
    (:CastFailed
      (Interactions|Base|Death :KillerController InstigatedBy))))`);
  await compile(CH, false);
}

if (STEPS.includes("pfeil_treffer")) {
  // Runde 3 (Task 11): Pfeil steckt in Figuren (BP_AshPfeilSteckt am nächsten Knochen, höchstens SteckMax), prallt von Flächen aus
  // PrallFlaechen ab (Stein/Metall, ash_pfeil_treffer.csv); Tod -> Pfeile (Bruch-Chance) in Beutesack/Kadaver, sonst auf den Boden
  const ST = "/Game/Ash/Items/Arrow/BP_AshPfeilSteckt.BP_AshPfeilSteckt";
  const ST_C = `${ST}_C`;
  const ITEM_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item.BP_Item_C";
  const LOOT_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Base/BP_LootContainer.BP_LootContainer_C";
  const VEC = { refPath: "/Script/CoreUObject.Vector" };
  await ensureVars(ST, [["AmmoRow", "name"], ["Bruch", "float"], ["Tot", "bool"], ["TotSeit", "float"], ["TotOrt", VEC], ["Fertig", "bool"],
    ["Sack", { class: "/Script/Engine.Actor" }], ["SackAbstand", "float"], ["Lebt", "bool"]]);
  await compile(ST, false);
  await writeFn(ST, "SteckAblegen", [], `(fn SteckAblegen ()
  ; Pfeil als Gegenstand (Art AmmoRow) in den Beutesack/Kadaver (Sack) oder fallend auf den Boden. Kein Bruch-Wurf: den macht
  ; AshArrowFate schon beim Aufprall (Prüfer 17.10.: sonst ~44 % statt 25 % Verlust); „Bruch“ bleibt 0
  (Variables|Default|SetFertig true)
  ${SPUR ? `(Development|PrintString :InString (Utilities|String|Append "ASH-BOGENSPUR Ablegen " (Utilities|String|Append (Utilities|GetObjectName self) (Utilities|String|Append " Sack " (Utilities|GetObjectName (Variables|Default|GetSack))))) :bPrintToScreen false :bPrintToLog true)` : ""}
  (bind item (Game|SpawnActorfromClass :Class "${ITEM_C}" :SpawnTransform (Transformation|GetActorTransform) :CollisionHandlingOverride "AlwaysSpawn"))
  (Class|BPItem|SetItemHandle :self item :ItemHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS}" :RowName (Variables|Default|GetAmmoRow)))
  ; ein Pfeil (ohne SetAmount nimmt ConstructionInit die Vorgabe-Menge der Zeile, Spur 17.10.: 25)
  (Class|BPItem|SetAmount :self item :Amount 1)
  (Item|ConstructionInit :self item)
  (bind sack (Utilities|Casting|CastToBP_LootContainer :Object (Variables|Default|GetSack))
    (:then
      (Container|Items|TryAddItem :self (Class|BPLootContainer|GetContainerComponent :self sack) :Item (Class|BPItem|GetItemData :self item))
      (Actor|DestroyActor :self item))
    (:CastFailed
      (Physics|SetUseCCD :self (Class|BPItem|GetStaticMesh :self item) :InUseCCD true)
      (Physics|SetSimulatePhysics :self (Class|BPItem|GetStaticMesh :self item) :bSimulate true))))`);
  await writeFn(ST, "SteckPruefen", [], `(fn SteckPruefen ()
  ; Server, alle 0,5 s. Figur lebt -> nichts; Figur weg ohne Tod -> verschwinden; tot (oder danach weg) -> warten, bis ESRPG den
  ; Beutesack bzw. Ash den Kadaver (beide BP_LootContainer) neben die Leiche legt (höchstens 5 s), dann ablegen; abgelegt -> der Pfeil
  ; bleibt sichtbar an der Leiche, bis sie verschwindet
  ; Gültig-Abfrage als Wert: IsValidClass(GetClass x) – „Utilities|IsValid“ baut der DSL immer als Verzweigungs-Makro (oder „false“),
  ; mit Anweisungen dahinter fällt der Rest weg (17.10.). Das Makro nur als letzte Anweisung (unterscheidet auch „wird zerstört“)
  (bind eltern (Actor|GetAttachParentActor))
  ${SPUR ? `(Development|PrintString :InString (Utilities|String|Append "ASH-BOGENSPUR Pruefen " (Utilities|String|Append (Utilities|GetObjectName self) (Utilities|String|Append " Eltern " (Utilities|GetObjectName eltern)))) :bPrintToScreen false :bPrintToLog true)` : ""}
  (Variables|Default|SetLebt false)
  (if (Utilities|IsValidClass (Utilities|GetClass eltern))
    (Variables|Default|SetLebt (Class|BPCharacterBase|GetIsAlive :self (Utilities|Casting|CastToBP_Character_Base :Object eltern))))
  (if (Variables|Default|GetFertig)
    (if (not (Utilities|IsValidClass (Utilities|GetClass eltern)))
      (Actor|DestroyActor))
    (else
      (if (not (Variables|Default|GetLebt))
        (if (and (not (Utilities|IsValidClass (Utilities|GetClass eltern))) (not (Variables|Default|GetTot)))
          (Actor|DestroyActor)
          (else
            (if (not (Variables|Default|GetTot))
              (Variables|Default|SetTot true)
              (Variables|Default|SetTotSeit ${NOW})
              (Variables|Default|SetTotOrt (Transformation|GetActorLocation)))
            (Variables|Default|SetSack 0)
            (Variables|Default|SetSackAbstand 300.0)
            (for c (Actor|GetAllActorsOfClass :ActorClass "${LOOT_C}")
              (bind dc (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self c) (Variables|Default|GetTotOrt)))
              ; jeder Beutebehälter neben der Leiche – auch der schon liegende Sack, wenn der Pfeil erst die Leiche traf (Spur 17.10.)
              (if (< dc (Variables|Default|GetSackAbstand))
                (Variables|Default|SetSackAbstand dc)
                (Variables|Default|SetSack c)))
            (if (or (Utilities|IsValidClass (Utilities|GetClass (Variables|Default|GetSack))) (> (- ${NOW} (Variables|Default|GetTotSeit)) 5.0))
              (CallFunction|SteckAblegen)
              (if (not (Utilities|IsValidClass (Utilities|GetClass eltern)))
                (Actor|DestroyActor)))))))))`);
  {
    const graph = { refPath: `${ST}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (if (Networking|HasAuthority :self self)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "SteckPruefen" :Time 0.5 :bLooping true)))` });
  }
  await compile(ST, false);

  await ensureVars(PF, [["SteckMax", "int", { category: "Ash|Pfeil" }], ["PrallFlaechen", "int", { container: "ARRAY", category: "Ash|Pfeil" }],
    ["MetalHitSound", { class: "/Script/Engine.SoundBase" }, { category: "Ash|Pfeil" }], ["MetalHitParticle", { class: "/Script/Engine.ParticleSystem" }, { category: "Ash|Pfeil" }],
    ["SteckZahl", "int"], ["SteckErst", "bool"]]);
  await compile(PF, false);
  await writeFn(PF, "AshPfeilTreffer", [], `(fn AshPfeilTreffer ()
  ; Server, nach AshArrowLanded (ESRPG hat den Pfeil als BP_Item abgelegt = TmpItem, sofern nicht gebrochen). ESRPGs Treffer (LocalHit)
  ; ist privat -> kurzer Sichtstrahl entlang der Flugrichtung (liefert Figur, Fläche); der liegende Pfeil dabei ohne Kollision
  (bind item (Variables|Ash|Pfeil|GetTmpItem))
  (if (Utilities|IsValidClass (Utilities|GetClass item))
    (Collision|SetActorEnableCollision :self item :bNewActorEnableCollision false))
  (bind vor (Transformation|GetActorForwardVector))
  (bind ort (Transformation|GetActorLocation))
  (bind (hit blocked) (Collision|LineTraceByChannel :Start (- ort (* vor 80.0)) :End (+ ort (* vor 80.0))))
  (if (Utilities|IsValidClass (Utilities|GetClass item))
    (Collision|SetActorEnableCollision :self item :bNewActorEnableCollision true))
  (bind (b0 b1 t d loc ip n inn pm ziel) (Collision|BreakHitResult hit))
  (bind flaeche (Math|Conversions|ToInteger(Byte) (Collision|GetSurfaceType hit)))
  ; Abschluss-Prüfer 17.10.: Schaden/Rückstoß sind beim Aufprall verrechnet -> Wucht-Faktor des Schützen zurück (nur den Bogen-Wert 1,01)
  (bind k (Class|BPAshPlayerCharacter|GetAshKampf :self (Utilities|Casting|CastToBP_AshPlayerCharacter :Object (Game|GetInstigator))))
  (if (Math|Float|NearlyEqual(Float) (Class|ACAshKampf|GetAshSchadenFaktor :self k) 1.01 0.0001)
    (Class|ACAshKampf|SetAshSchadenFaktor :self k :AshSchadenFaktor 1.0))
  ${SPUR ? `(Development|PrintString :InString (Utilities|String|Append "ASH-BOGENSPUR Treffer " (Utilities|String|Append (Utilities|GetObjectName ziel) (Utilities|String|Append " Flaeche " (Utilities|String|Append (Utilities|String|ToString(Integer) flaeche) (Utilities|String|Append " Item " (Utilities|GetObjectName item)))))) :bPrintToScreen false :bPrintToLog true)` : ""}
  (if (== flaeche 6)
    ; Metall kennt ESRPGs Flächen-Weiche nicht
    (Audio|PlaySoundatLocation :Sound (Variables|Ash|Pfeil|GetMetalHitSound) :Location ip)
    (Effects|SpawnEmitteratLocation :EmitterTemplate (Variables|Ash|Pfeil|GetMetalHitParticle) :Location ip))
  (Utilities|IsValid item
    (:"Is Valid"
      (bind z (Utilities|Casting|CastToCharacter :Object ziel)
        (:then
          ; Figur: liegenden Pfeil durch steckenden ersetzen (am nächsten Knochen, StuckDepth tief, Flugrichtung)
          (Actor|DestroyActor :self item)
          (bind mesh (Class|Character|GetMesh :self z))
          (bind (bl bone) (Components|SkinnedMesh|FindClosestBone :self mesh :TestLocation ip :bRequirePhysicsAsset true))
          (bind tf (Math|Transform|MakeTransform :Location (+ (Transformation|GetActorLocation) (* (Transformation|GetActorForwardVector) (Variables|Ash|Pfeil|GetStuckDepth))) :Rotation (Transformation|GetActorRotation)))
          (bind steckt (Game|SpawnActorfromClass :Class "${ST_C}" :SpawnTransform tf :CollisionHandlingOverride "AlwaysSpawn"))
          (Class|BPAshPfeilSteckt|SetAmmoRow :self steckt :AmmoRow (Variables|Ash|Pfeil|GetAmmoItem))
  ${SPUR ? `(Development|PrintString :InString (Utilities|String|Append "ASH-BOGENSPUR Steckt " (Utilities|String|Append (Utilities|GetObjectName steckt) (Utilities|String|Append " Knochen " (Utilities|String|ToString(Name) bone)))) :bPrintToScreen false :bPrintToLog true)` : ""}
          (Transformation|AttachActorToComponent :self steckt :Parent mesh :SocketName bone :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld" :bWeldSimulatedBodies false)
          ; mehr als SteckMax an der Figur -> der zuerst gefundene ältere fällt heraus (ponytail: Reihenfolge der Anhänge, nicht streng der älteste)
          (bind alle (Actor|GetAttachedActors :self z))
          (Variables|Default|SetSteckZahl 0)
          (for a alle
            (bind s1 (Utilities|Casting|CastToBP_AshPfeilSteckt :Object a)
              (:then
                (Variables|Default|SetSteckZahl (+ (Variables|Default|GetSteckZahl) 1)))
              (:CastFailed)))
          (if (> (Variables|Default|GetSteckZahl) (Variables|Ash|Pfeil|GetSteckMax))
            (Variables|Default|SetSteckErst true)
            (for a2 alle
              (bind s2 (Utilities|Casting|CastToBP_AshPfeilSteckt :Object a2)
                (:then
                  ; nie der gerade geschossene (der soll sichtbar stecken; sonst fiel er manchmal sofort wieder heraus, Spur 17.10.)
                  (if (and (Variables|Default|GetSteckErst) (!= s2 steckt))
                    ; fällt aus dem Körper (Bruch-Chance, sonst aufhebbar am Boden – kein Sack, die Figur lebt)
                    (Variables|Default|SetSteckErst false)
                    ; schon abgelegt (steckt sichtbar in einer Leiche) -> nur entfernen, sonst entstünde ein zweiter Pfeil (Prüfer 17.10.)
                    (if (not (Class|BPAshPfeilSteckt|GetFertig :self s2))
                      (Class|BPAshPfeilSteckt|SteckAblegen :self s2))
                    (Actor|DestroyActor :self s2)))
                (:CastFailed)))))
        (:CastFailed
          ; Stein/Metall: prallt ab – fällt zurück und liegt aufhebbar (ohne Verfallszeit) am Boden
          (if (Utilities|Array|ContainsItem (Variables|Ash|Pfeil|GetPrallFlaechen) flaeche)
            (bind sm (Class|BPItem|GetStaticMesh :self item))
            (Actor|SetLifeSpan :self item :InLifespan 0.0)
            (Transformation|SetActorLocation :self item :NewLocation (- (Transformation|GetActorLocation :self item) (* (Transformation|GetActorForwardVector :self item) 25.0)) :bSweep false :bTeleport true)
            ; durchgehende Kollisionsprüfung: der dünne Pfeil fiel sonst ab und zu durch den Boden (material 17.10.: z −1730)
            (Physics|SetUseCCD :self sm :InUseCCD true)
            (Physics|SetSimulatePhysics :self sm :bSimulate true)
            (Physics|AddImpulse :self sm :Impulse (* (Transformation|GetActorForwardVector :self item) -150.0) :bVelChange true)))))
    (:"Is Not Valid")))`);
  await compile(PF, false);
  {
    const graph = { refPath: `${PF}:EventGraph` };
    if (!(await call("find_nodes", { graph, title: "AshPfeilTreffer" })).length)
      await call("write_graph_dsl", { graph, code: `(event Projectile|EventDestroyProjectile
  ; wie BP_AshArrowProjectile (Pfeil-Schicksal), dann Stecken/Abprallen (Runde 3); ESRPG ruft das nur auf dem Server
  (CallFunction|AshArrowLanded)
  (CallFunction|AshPfeilTreffer)
  (Actor|DestroyActor))` });
  }
  await compile(PF, false);
}

if (STEPS.includes("biegen")) {
  // Task 12: ABP_AshBogenBiegen (Skelett SKEL_AshBogen, Tools/blender/bogen_rig.py): Wurfarme drehen nach der Spannung (oben +, unten -,
  // im Komponentenraum dazu), der Knochen „sehne“ geht beim Spannen (Zustand 3/4) in Weltkoordinaten an die rechte Hand des Schützen
  // (seit 18.10. an den Finger-Sockel AshString_R, Biegung nach dem Zugweg, Vorschau ohne Spieler: Sehne folgt der Hand des Vorschau-Körpers).
  // Knochen-Einstellungen der Transform-Knoten setzt bogen_setup.py biegen_knoten.
  const AB = "/Game/Ash/Items/ABP_AshBogenBiegen.ABP_AshBogenBiegen";
  const VEC = { refPath: "/Script/CoreUObject.Vector" }, ROT = { refPath: "/Script/CoreUObject.Rotator" };
  await ensureVars(AB, [["Spann", "float"], ["Zieht", "float"], ["HandOrt", VEC], ["RotO1", ROT], ["RotO2", ROT], ["RotU1", ROT], ["RotU2", ROT],
    ["ArmGrad1", "float", { category: "Ash|Bogen" }], ["ArmGrad2", "float", { category: "Ash|Bogen" }], ["AltModell", { class: "/Script/Engine.StaticMeshComponent" }],
    ["EsrpgBogen", { class: "/Script/Engine.SkeletalMeshComponent" }],
    // S7even 18.10. („Sehne an die rechte Hand, in der Animations-Übersicht sehen“): Zuglänge (cm bei voller Spannung, bogen_griff.py sehne),
    // Körper (Spieler-Modell oder Vorschau-Körper), Soll-Wert fürs Ziehen
    ["ZugLaenge", "float", { category: "Ash|Bogen" }], ["KoerperTeil", { class: "/Script/Engine.SceneComponent" }], ["ZiehtSoll", "float"], ["SehneDirekt", "bool"]]);
  // gemeinsamer Teil (Spiel und Vorschau): Sehne an den Finger-Sockel, Biegung nach dem Zugweg – eigene Funktion, weil ein Cast-Fehlschlag
  // in einem Zweig den Rest des Ereignisses abbricht (18.10. gelernt)
  await compile(AB, false);
  await writeFn(AB, "SehneAusrichten", [["Dt", "float"]], `(fn SehneAusrichten (Dt)
  (bind ks (Variables|Default|GetKoerperTeil))
  (if (Utilities|IsValidClass (Utilities|GetClass ks))
    (Variables|Default|SetHandOrt (Transformation|GetSocketLocation :self ks :InSocketName (select (Transformation|DoesSocketExist :self ks :InSocketName "AshString_R") "AshString_R" "hand_r")))
    (bind ruhe (Transformation|GetSocketLocation :self (Animation|GetOwningComponent) :InSocketName "StringRest"))
    ; Zugweg je Bogen (S7even 18.10.): Abstand der Sockel StringRest -> StringFull am Bogen selbst; fehlt StringFull, gilt ZugLaenge
    (bind zl (select (Transformation|DoesSocketExist :self (Animation|GetOwningComponent) :InSocketName "StringFull")
      (Math|Vector|Distance(Vector) ruhe (Transformation|GetSocketLocation :self (Animation|GetOwningComponent) :InSocketName "StringFull"))
      (Variables|Ash|Bogen|GetZugLaenge)))
    (bind zug (Math|Float|MapRangeClamped (Math|Vector|Distance(Vector) (Variables|Default|GetHandOrt) ruhe) 0.0 zl 0.0 1.0))
    (Variables|Default|SetZieht (select (Variables|Default|GetSehneDirekt) (Variables|Default|GetZiehtSoll) (Math|Interpolation|FInterpTo (Variables|Default|GetZieht) (Variables|Default|GetZiehtSoll) Dt 30.0)))
    (Variables|Default|SetSpann (select (Variables|Default|GetSehneDirekt) (* zug (Variables|Default|GetZiehtSoll)) (Math|Interpolation|FInterpTo (Variables|Default|GetSpann) (* zug (Variables|Default|GetZiehtSoll)) Dt 14.0)))
    (bind sp (Variables|Default|GetSpann))
    (Variables|Default|SetRotO1 (Math|Rotator|MakeRotator 0.0 0.0 (* sp (Variables|Ash|Bogen|GetArmGrad1))))
    (Variables|Default|SetRotO2 (Math|Rotator|MakeRotator 0.0 0.0 (* sp (Variables|Ash|Bogen|GetArmGrad2))))
    (Variables|Default|SetRotU1 (Math|Rotator|MakeRotator 0.0 0.0 (* sp (* -1.0 (Variables|Ash|Bogen|GetArmGrad1)))))
    (Variables|Default|SetRotU2 (Math|Rotator|MakeRotator 0.0 0.0 (* sp (* -1.0 (Variables|Ash|Bogen|GetArmGrad2)))))))`);
  await compile(AB, false);
  const eg = { refPath: `${AB}:EventGraph` };
  for (const n of await call("find_nodes", { graph: eg, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph: eg, code: `(event EventBlueprintUpdateAnimation (DeltaTimeX)
  ; altes statisches Modell AshMesh im Spiel verstecken: ESRPG schaltet beim Ziehen alle Modelle sichtbar (S7even 17.10.: zwei Bögen in der
  ; Hand). Das Modell bleibt im Bauteil, die Halterung (Bogen am Rücken) liest es
  (if (not (Utilities|IsValidClass (Utilities|GetClass (Variables|Default|GetAltModell))))
    (for c (Actor|GetComponentsByClass :self (Animation|GetOwningActor) :ComponentClass "/Script/Engine.StaticMeshComponent")
      (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName c) "AshMesh")
        (Variables|Default|SetAltModell (Utilities|Casting|CastToStaticMeshComponent :Object c)))))
  (if (Utilities|IsValidClass (Utilities|GetClass (Variables|Default|GetAltModell)))
    (Development|SetHiddeninGame :self (Variables|Default|GetAltModell) :NewHidden true))
  ; ESRPG-Bogen SK_Bow ebenso: ESRPG nimmt ihn nur aus dem Hauptdurchgang, im Tiefendurchgang bleibt ein schwarzer Umriss (S7even 17.10.)
  (if (not (Utilities|IsValidClass (Utilities|GetClass (Variables|Default|GetEsrpgBogen))))
    (for c (Actor|GetComponentsByClass :self (Animation|GetOwningActor) :ComponentClass "/Script/Engine.SkeletalMeshComponent")
      (if (not (Utilities|String|EqualExactly(String) (Utilities|GetObjectName c) "AshBogenSK"))
        (Variables|Default|SetEsrpgBogen (Utilities|Casting|CastToSkeletalMeshComponent :Object c)))))
  (if (Utilities|IsValidClass (Utilities|GetClass (Variables|Default|GetEsrpgBogen)))
    (Development|SetHiddeninGame :self (Variables|Default|GetEsrpgBogen) :NewHidden true))
  ; Bogen hängt an der Figur (Hand oder Rücken): Ziehen = Zustand 3/4. S7even 18.10.: Sehne an den Finger-Sockel AshString_R (vorher Handgelenk
  ; hand_r), Biegung nach dem echten Zugweg (Abstand Hand–Ruhelage der Sehne / ZugLaenge) statt nach der Spannzeit – Sehne und Wurfarme passen
  ; immer zusammen. Ohne Spieler (Animations-Übersicht: Bogen per „Add Preview Asset“ am Vorschau-Körper) folgt die Sehne der Hand immer.
  (Variables|Default|SetZiehtSoll 0.0)
  (bind eltern (Actor|GetAttachParentActor :self (Animation|GetOwningActor)))
  ; ohne Cast prüfen, ob der Träger eine Spielfigur ist (ein fehlgeschlagener Cast bräche das Ereignis ab)
  (if (Utilities|ClassIsChildOf :TestClass (Utilities|GetClass eltern) :ParentClass "/Script/Engine.Character")
    ; Spiel: Bogen hängt am Spieler (Hand oder Rücken)
    (bind ch (Utilities|Casting|CastToCharacter :Object eltern))
    (Variables|Default|SetKoerperTeil (Class|Character|GetMesh :self ch))
    (bind bk (Utilities|Casting|CastToAC_AshBogen :Object (Actor|GetComponentByClass :self ch :ComponentClass "/Game/Ash/Systems/Combat/AC_AshBogen.AC_AshBogen_C")))
    (bind z (Class|ACAshBogen|GetZustand :self bk))
    ; Essential 19.10.: auch beim Zielen (2, Zughand schon an der Wange) und beim Schnellschuss (7); nicht beim Nachladen (6, Hand am Köcher)
    ; Schuss-Kombo (Zustand 5, AC_AshBogen.SchussRolle 16..18): Sehne folgt der Zughand wie beim Spannen
    ; 20.10. (Handtest 5.17, S7even: „beim dritten Schuss zieht er die Sehne zu lang, müsste früher loslassen“): nur bis zum Abschuss (SchussGetan);
    ; danach „jetzt bewegt sich die Sehne gar nicht mehr“ – die Marken liegen bei 0,34/0,16/0,15 s, das Einlaufen (30/s) fraß die Zeit auf:
    ; bei der Schuss-Kombo springt die Sehne sofort an die Hand (SehneDirekt), gelöst wird mit dem normalen Ausklingen
    (bind kombo (and (> (Class|ACAshBogen|GetSchussRolle :self bk) 0) (not (Class|ACAshBogen|GetSchussGetan :self bk))))
    (Variables|Default|SetSehneDirekt kombo)
    (Variables|Default|SetZiehtSoll (select (or (or (and (>= z 2) (<= z 4)) (== z 7)) kombo) 1.0 0.0))
    (CallFunction|SehneAusrichten :Dt DeltaTimeX)
    (else
      ; Vorschau (Animations-Übersicht, Bogen per „Add Preview Asset“ am Sockel): kein Spieler – Sehne folgt der Hand des Vorschau-Körpers,
      ; aber nur, wenn die Finger auf der Zuglinie sind (Linie Griff → Ruhelage, seitlich unter 20 cm); sonst (Gehen, Hand unten) bleibt sie in Ruhe
      (Variables|Default|SetKoerperTeil (Transformation|GetAttachParent :self (Animation|GetOwningComponent)))
      (Variables|Default|SetZiehtSoll 0.0)
      (bind ks (Variables|Default|GetKoerperTeil))
      (if (Utilities|IsValidClass (Utilities|GetClass ks))
        (bind nullp (Transformation|GetWorldLocation :self (Animation|GetOwningComponent)))
        (bind seite (Math|Vector|GetPointDistanceToLine :Point (Transformation|GetSocketLocation :self ks :InSocketName "AshString_R") :LineOrigin nullp
          :LineDirection (- (Transformation|GetSocketLocation :self (Animation|GetOwningComponent) :InSocketName "StringRest") nullp)))
        (Variables|Default|SetZiehtSoll (select (< seite 20.0) 1.0 0.0)))
      (CallFunction|SehneAusrichten :Dt DeltaTimeX))))` });
  // Anim-Graph: Ruhepose -> Komponentenraum -> 5 Transform-Knoten -> lokal -> Ausgabe (nur beim ersten Lauf)
  const ag = { refPath: `${AB}:AnimGraph` };
  const da = await call("find_nodes", { graph: ag, title: "" });
  if (da.some(n => /ModifyBone/.test(n.refPath))) console.log("ASH-BG biegen: Anim-Graph schon da");
  else {
    const mk = async (type_id, x, y) => call("create_node", { graph: ag, type_id, pos: { x, y } });
    const link = async (a, an, b, bn) => {
      const ai = await info(a), bi = await info(b);
      await call("connect_pins", { output_pin: pin(a, "out", an == null ? 0 : idx(ai.output_pins, [an])), input_pin: pin(b, "in", idx(bi.input_pins, [bn])) });
    };
    const root = da.find(n => /Root/.test(n.refPath));
    const ref = await mk("Animation|Poses|LocalSpaceRefPose", -1600, 0);
    const l2c = await mk("Animation|ConvertSpaces|LocalToComponent", -1400, 0);
    const mods = [];
    for (let k = 0; k < 5; k++) mods.push(await mk("Animation|SkeletalControls|Transform(Modify)Bone", -1200 + k * 220, 0));
    const c2l = await mk("Animation|ConvertSpaces|ComponentToLocal", -100, 0);
    const ri = await info(ref), li = await info(l2c);
    await call("connect_pins", { output_pin: pin(ref, "out", 0), input_pin: pin(l2c, "in", 0) });
    await link(l2c, li.output_pins[0].name, mods[0], "ComponentPose");
    for (let k = 0; k < 4; k++) await link(mods[k], (await info(mods[k])).output_pins[0].name, mods[k + 1], "ComponentPose");
    await link(mods[4], (await info(mods[4])).output_pins[0].name, c2l, (await info(c2l)).input_pins[0].name);
    await link(c2l, (await info(c2l)).output_pins[0].name, root, (await info(root)).input_pins[0].name);
    for (const [k, v, pn] of [[0, "RotO1", "Rotation"], [1, "RotO2", "Rotation"], [2, "RotU1", "Rotation"], [3, "RotU2", "Rotation"], [4, "HandOrt", "Translation"], [4, "Zieht", "Alpha"]]) {
      const g = await mk(`Variables|Default|Get${v}`, -1200 + k * 220, 250 + (pn === "Alpha" ? 80 : 0));
      await link(g, null, mods[k], pn);
    }
    console.log("ASH-BG biegen: Anim-Graph eingebaut", (await info(mods[0])).input_pins.map(p => p.name));
  }
  await compile(AB, false);
}

const schicht = `(Utilities|Casting|CastToABP_AshJessSchicht :Object (Animation|LinkedAnimGraphs|GetLinkedAnimGraphInstancebyTag :InTag "AshJessSchicht"))`;
if (STEPS.includes("abp")) {
  // Task 4: ABP_AshFigur – gesenkt Beine umschaltbar (AshBogenBeine 0 Bogen-Satz, 1 normale Bewegung AshHauptZustand, 2 Kampfhaltungs-
  // Beine BS_Ash_Fist_Combat; zwei Bool-Weichen, „Blend Poses by int“ hat per Werkzeug nur 2 Eingänge), geduckt zielen mit AO_Ash_BowMocap_Crouch,
  // geduckt sprinten ohne Bow_Sprint. Wiederholbar (fertige Teile werden erkannt).
  const A = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur.ABP_AshFigur";
  const graph = { refPath: `${A}:AnimGraph` };
  await ensureVars(A, [["AshBogenBeine", "int"], ["AshBogenBeineAnders", "bool"], ["AshBogenBeineFaust", "bool"],
    ["AshEllbogenAlpha", "float"], ["AshEllbogenRot", { refPath: "/Script/CoreUObject.Rotator" }, { category: "Ash|Bogen" }]]);
  await call("set_variable_instance_editable", { blueprint: { refPath: A }, variable_name: "AshBogenBeine", instance_editable: true });   // Prüfungen schalten um
  await compile(A, false);
  const mk = async (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
  const verbinde = async (a, an, b, bn) => {
    const ai = await info(a), bi = await info(b);
    await call("connect_pins", { output_pin: pin(a, "out", an == null ? 0 : idx(ai.output_pins, [an])), input_pin: pin(b, "in", idx(bi.input_pins, [bn])) });
  };
  const trenne = async (b, bn) => {
    const bi = await info(b);
    const k = idx(bi.input_pins, [bn]);
    for (const c of bi.input_pins[k].connected_pins ?? []) await call("break_pins", { output_pin: c, input_pin: pin(b, "in", k) });
  };
  const getter = async (v, x, y) => mk(`Variables|Default|Get${v}`, x, y);
  // 1) S7even 17.10.: gesenkter Bogen voll aus dem Mocap-Paket – Mischraum BS_Ash_BowMocap_Stand/Cr als ganzer Körper; die Ebenen-Mischung mit
  // dem Oberkörper Bow_Patrol_Act_Idle01 und die Bein-Weichen (AshBogenBeine: Kampfhaltungs-/normale Beine) fallen weg
  const act = (await call("find_nodes", { graph, title: "A_Ash_BowMocap_Patrol_Idle" }))[0];
  if (!act) console.log("ASH-BG abp: Mocap ohne Mischung schon da");
  else {
    const lbb = (await info(act)).output_pins[0].connected_pins[0].node;
    const li = await info(lbb);
    const w1 = li.input_pins.find(p => p.name === "BasePose").connected_pins[0].node;
    const wi = await info(w1);
    const alt = wi.input_pins.find(p => p.name === "BlendPose_1").connected_pins[0].node;   // Weiche BS_Ash_BowMocap_Crouch/St
    const ziel = li.output_pins[0].connected_pins[0];
    await call("break_pins", { output_pin: pin(lbb, "out", 0), input_pin: ziel });
    await call("connect_pins", { output_pin: pin(alt, "out", 0), input_pin: ziel });
    // alles entfernen, was nur die alte Mischung speiste (Weichen, Kampf-Beine, normale Beine, Getter) – die Bogen-Satz-Weiche bleibt
    const weg = new Set();
    const sammle = async n => {
      if (n.refPath === alt.refPath || weg.has(n.refPath)) return;
      weg.add(n.refPath);
      for (const pn of (await info(n)).input_pins ?? []) for (const c of pn.connected_pins ?? []) await sammle(c.node);
    };
    await sammle(w1);
    weg.add(act.refPath);
    weg.add(lbb.refPath);
    for (const r of weg) await call("delete_node", { node: { refPath: r } });
    console.log(`ASH-BG abp: Mocap ohne Mischung eingebaut (${weg.size} Knoten entfernt)`);
  }
  // 2) geduckt zielen mit AO_Ash_BowMocap_Crouch
  // schon da = geduckter Zielversatz hängt (seit 18.10. nach Knoten-Tausch AO_Ash_BowMove_Crouch_Aim)
  const crDa = async t => (await call("find_nodes", { graph, title: t })).some(n => /BlendSpacePlayer/.test(n.refPath));
  if (await crDa("AO_Ash_BowMocap_Crouch") || await crDa("AO_Ash_BowMove_Crouch_Aim")) console.log("ASH-BG abp: AO geduckt schon da");   // AO_Ash_BowMocap_Crouch hing bisher nirgends
  else {
    const ao = (await call("find_nodes", { graph, title: "AO_Ash_BowMocap_Stand" })).find(n => /BlendSpacePlayer/.test(n.refPath));
    const add = (await info(ao)).output_pins[0].connected_pins[0].node;
    await trenne(add, "Additive");
    const w3 = await mk("Animation|Blends|BlendPosesbybool", -2900, -3300);
    const aoc = await mk("Animation|BlendSpaces|BlendspacePlayer'AO_Ash_BowMocap_Crouch'", -3200, -3250);
    await verbinde(await getter("AshBogenYaw", -3500, -3270), null, aoc, "X");
    await verbinde(await getter("AshBogenPitch", -3500, -3210), null, aoc, "Y");
    await verbinde(aoc, null, w3, "BlendPose_0");
    await verbinde(ao, null, w3, "BlendPose_1");
    await verbinde(await getter("AshIsCrouching", -3200, -3150), null, w3, "bActiveValue");
    await verbinde(w3, null, add, "Additive");
    console.log("ASH-BG abp: AO geduckt eingebaut");
  }
  // 4) S7even 17.10. nachmittags: Bogenarm beim Zielen beugen (Mocap hält ihn fast gestreckt, „wirkt künstlich“) – vor der Ausgabe
  // Komponentenraum -> Transform-Knoten (Drehung AshEllbogenRot, Anteil AshEllbogenAlpha) -> lokal; Knochen/Modus/Winkel setzt
  // bogen_setup.py ellbogen_knoten
  // schon da = Getter vorhanden oder Transform-Knoten für lowerarm_l (ein abgebrochener Lauf darf die Kette nicht doppelt einsetzen, 17.10.)
  if ((await call("find_nodes", { graph, title: "AshEllbogen" })).length || (await call("find_nodes", { graph, title: "lowerarm_l" })).length) console.log("ASH-BG abp: Ellbogen schon da");
  else {
    const root = (await call("find_nodes", { graph, title: "" })).find(n => /AnimGraphNode_Root/.test(n.refPath));
    const quelle = (await info(root)).input_pins[0].connected_pins[0];
    await call("break_pins", { output_pin: quelle, input_pin: pin(root, "in", 0) });
    const l2c = await mk("Animation|ConvertSpaces|LocalToComponent", 400, 600);
    const mb = await mk("Animation|SkeletalControls|Transform(Modify)Bone", 650, 600);
    const c2l = await mk("Animation|ConvertSpaces|ComponentToLocal", 900, 600);
    await call("connect_pins", { output_pin: quelle, input_pin: pin(l2c, "in", 0) });
    await verbinde(l2c, null, mb, "ComponentPose");
    await verbinde(mb, null, c2l, (await info(c2l)).input_pins[0].name);
    await call("connect_pins", { output_pin: pin(c2l, "out", 0), input_pin: pin(root, "in", 0) });
    await verbinde(await mk("Variables|Ash|Bogen|GetAshEllbogenRot", 400, 800), null, mb, "Rotation");   // Kategorie Ash|Bogen
    await verbinde(await getter("AshEllbogenAlpha", 400, 860), null, mb, "Alpha");
    console.log("ASH-BG abp: Ellbogen eingebaut");
  }
  // 5) Archer 18.10.: Blickrichtung auch ohne Zielen – Zielversatz AO_Ash_BowMove_Stand (LookAt-Posen) additiv über dem gesenkten Mischraum
  // BS_Ash_BowMove_Stand (Knoten-Tausch: bogen_setup.py archer_abp)
  {
    const genau = async (titel) => {
      const out = [];
      // gelöschte Knoten (noch im Speicher) liefern keinen Titel -> überspringen (18.10.)
      for (const n of await call("find_nodes", { graph, title: titel })) {
        let t = "";
        try { t = (await info(n)).type_id ?? ""; } catch { continue; }
        if (t.includes(`'${titel}'`)) out.push(n);
      }
      return out;
    };
    // Aufgabe 3: geduckt ebenso (AO_Ash_BowMove_Crouch über BS_Ash_BowMove_Crouch)
    for (const [h, y] of [["St", -1900], ["Cr", -2300]]) {
      if ((await genau(`AO_AshArcher_${h}`)).length) { console.log(`ASH-BG abp: Archer-Blickrichtung ohne Zielen ${h} schon da`); continue; }
      const bsK = (await genau(`BS_AshArcher_${h}`))[0];
      if (!bsK) throw new Error(`BS_AshArcher_${h}-Knoten fehlt (erst bogen_setup.py archer_abp)`);
      const ziel = (await info(bsK)).output_pins[0].connected_pins[0];
      await call("break_pins", { output_pin: pin(bsK, "out", 0), input_pin: ziel });
      const add = await mk("Animation|Blends|ApplyMeshSpaceAdditive", -3000, y);
      const ao = await mk(`Animation|BlendSpaces|BlendspacePlayer'AO_AshArcher_${h}'`, -3300, y + 100);
      await verbinde(bsK, null, add, "Base");
      await verbinde(ao, null, add, "Additive");
      await verbinde(await getter("AshBogenYaw", -3600, y + 80), null, ao, "X");
      await verbinde(await getter("AshBogenPitch", -3600, y + 140), null, ao, "Y");
      await call("connect_pins", { output_pin: pin(add, "out", 0), input_pin: ziel });
      console.log(`ASH-BG abp: Archer-Blickrichtung ohne Zielen ${h} eingebaut`);
    }
  }
  // 3) Werte jedes Bild (ersetzt bewegung_abp.mjs bogen_abp-Teil AshBogenUpdate; Aufruf aus dem EventGraph bleibt)
  await writeFn(A, "AshBogenUpdate", [], `(fn AshBogenUpdate ()
  (bind js ${schicht})
  ; Sprung: S7even 17.10. voll aus dem Mocap-Paket (AC_AshBogen.BgSprung, Ganzkörper-Montage); Zielen/Sprint-Satz nur am Boden
  (bind luft (Variables|Default|GetIsInAir))
  (Variables|Default|SetAshBogen (== (Class|ABPAshJessSchicht|GetAshHaltung :self js) 4))
  (Variables|Default|SetAshBogenZiel (and (Class|ABPAshJessSchicht|GetShouldAiming :self js) (not luft)))
  ; Bogen-Kapitel Task 4: geduckt sprinten spielt nicht das stehende Bow_Sprint
  (Variables|Default|SetAshBogenSprint (and (and (Class|ABPAshJessSchicht|GetIsSprinting :self js) (not (Variables|Default|GetAshIsCrouching))) (not luft)))
  (bind d (Math|Rotator|Delta(Rotator) (Pawn|GetBaseAimRotation :self (Animation|TryGetPawnOwner)) (Transformation|GetActorRotation :self (Animation|TryGetPawnOwner))))
  (bind (rr pp yy) (Math|Rotator|BreakRotator d))
  (Variables|Default|SetAshBogenPitch (Math|Float|ClampAngle pp -90.0 90.0))
  (Variables|Default|SetAshBogenYaw (Math|Float|ClampAngle yy -90.0 90.0))
  ; Ellbogen-Beugung nur beim Zielen/Spannen, weich ein und aus (Teil 4)
  (Variables|Default|SetAshEllbogenAlpha (Math|Interpolation|FInterpTo (Variables|Default|GetAshEllbogenAlpha) (select (Variables|Default|GetAshBogenZiel) 1.0 0.0) (Utilities|Time|GetWorldDeltaSeconds) 8.0)))`);
  await compile(A, false);
}

// Ereignis-Graph: BeginPlay/Tick neu, Multicast-Ereignisse (Bg*-Ereignisse, per ash_rpc.mjs gesetzt) und deren Funktionsaufrufe bleiben
async function tickLeeren() {
  const graph = { refPath: `${BG}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) {
    const t = (await info(n)).type_id ?? "";
    if (!/BgStopp|BgDrehStopp/.test(t)) await call("delete_node", { node: n });
  }
}

// Override mit Parent:-Knoten – davor Haken mit Ausgang Erledigt (wahr -> Parent übersprungen); Eingänge des Hakens werden mit den
// gleichnamigen Parametern der Funktion verbunden. Nur umverdrahten, nie per DSL schreiben (Lehre TryAttack 14.10.).
async function vorschalten(fn, haken) {
  if (!(await graphNames(CH)).includes(fn)) await call("add_function_graph", { blueprint: { refPath: CH }, graph_name: fn });
  const graph = { refPath: `${CH}:${fn}` };
  const nodes = [];
  for (const n of await call("find_nodes", { graph, title: "" })) nodes.push([n, await info(n)]);
  const find = rx => nodes.find(([, i]) => rx.test(i.type_id ?? ""));
  if (nodes.find(([, i]) => (i.type_id ?? "").split("|").pop() === haken)) { console.log(`ASH-BG ${fn}: ${haken} schon vorgeschaltet`); return; }
  const [entry, ei] = nodes.find(([n]) => /FunctionEntry/.test(n.refPath));
  const [par, pi] = find(new RegExp(`Parent:${fn}`));
  const ret = find(/ReturnNode/);
  const mk = async (type_id, x, y) => { const n = await call("create_node", { graph, type_id, pos: { x, y } }); return [n, await info(n)]; };
  const [hk, hi] = await mk(`CallFunction|${haken}`, 250, -250);
  const [br, bi] = await mk("Utilities|FlowControl|Branch", 550, -250);
  const link = (a, ai, an, b, bi2, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ai.output_pins, an)), input_pin: pin(b, "in", idx(bi2.input_pins, bn)) });
  await call("break_pins", { output_pin: pin(entry, "out", idx(ei.output_pins, ["then"])), input_pin: pin(par, "in", idx(pi.input_pins, ["execute"])) });
  await link(entry, ei, ["then"], hk, hi, ["execute"]);
  for (const p of ei.output_pins) if (p.name !== "then" && hi.input_pins.some(q => q.name === p.name)) await link(entry, ei, [p.name], hk, hi, [p.name]);
  await link(hk, hi, ["then"], br, bi, ["execute"]);
  await link(hk, hi, ["Erledigt"], br, bi, ["Condition"]);
  await link(br, bi, ["else"], par, pi, ["execute"]);
  if (ret) {
    const [rn, ri] = ret;
    await link(br, bi, ["then"], rn, ri, ["execute"]);
  }
  console.log(`ASH-BG ${fn}: ${haken} vorgeschaltet (Eingänge ${ei.output_pins.map(p => p.name).filter(n => n !== "then")}), sonst Parent:${fn}`);
}

// Wie vorschalten(), aber für ESRPG-Funktionen ohne Rückgabewert (Überschreibung = Ereignis im EventGraph der Figur):
// Ereignis -> Haken (gleichnamige Eingänge) -> Branch(Erledigt) -> sonst Parent-Aufruf mit denselben Eingängen
async function vorschaltenEreignis(evType, fn, haken) {
  const graph = { refPath: `${CH}:EventGraph` };
  const da = [];
  for (const n of await call("find_nodes", { graph, title: haken })) da.push(await info(n));
  if (da.some(i => (i.type_id ?? "").endsWith(haken))) { console.log(`ASH-BG ${fn}: ${haken} schon vorgeschaltet`); return; }
  const mk = async (type_id, x, y) => { const n = await call("create_node", { graph, type_id, pos: { x, y } }); return [n, await info(n)]; };
  const [ev, evi] = await mk(evType, -3000, 9000);
  const typen = await call("find_node_types", { graph, type_id_filter: fn, context_pins: [] });
  const parTyp = typen.find(t => /Parent/i.test(t));
  console.log(`ASH-BG ${fn}: Typen nach Ereignis ${JSON.stringify(typen)}`);
  if (!parTyp) throw new Error(`${fn}: kein Parent-Knotentyp – Ereignis angelegt, Parent fehlt (manuell prüfen)`);
  const [hk, hi] = await mk(`CallFunction|${haken}`, -2650, 9000);
  const [br, bi] = await mk("Utilities|FlowControl|Branch", -2300, 9000);
  const [par, pi] = await mk(parTyp, -2000, 9150);
  const link = (a, ai, an, b, bi2, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ai.output_pins, an)), input_pin: pin(b, "in", idx(bi2.input_pins, bn)) });
  await link(ev, evi, ["then"], hk, hi, ["execute"]);
  for (const p of evi.output_pins) if (p.name !== "then") {
    if (hi.input_pins.some(q => q.name === p.name)) await link(ev, evi, [p.name], hk, hi, [p.name]);
    if (pi.input_pins.some(q => q.name === p.name)) await link(ev, evi, [p.name], par, pi, [p.name]);
  }
  await link(hk, hi, ["then"], br, bi, ["execute"]);
  await link(hk, hi, ["Erledigt"], br, bi, ["Condition"]);
  await link(br, bi, ["else"], par, pi, ["execute"]);
  console.log(`ASH-BG ${fn}: Ereignis-Überschreibung mit ${haken} vor ${parTyp} (Eingänge ${evi.output_pins.map(p => p.name).filter(n => n !== "then")})`);
}

if (STEPS.includes("haken")) {
  // ESRPG ItemMainInteraction ist „event-shape“ (Parent-Aufruf lässt sich per Werkzeug nicht anlegen) -> Haken vor TryChargeInteraction,
  // das ESRPG für aufladbare Gegenstände (Bogen) beim Drücken ruft; Loslassen erkennt AC_AshBogen über ShouldCharging (BgTick)
  const BGK = "(Variables|Default|GetAshBogen)";
  if ((await graphNames(CH)).includes("AshBogenLinks")) await call("remove_function_graph", { blueprint: { refPath: CH }, graph_name: "AshBogenLinks" });
  await writeFn(CH, "AshBogenSpannen", [["Erledigt", "bool", "out"]], `(fn AshBogenSpannen ()
  ; vor ESRPGs TryChargeInteraction: Bogen in der Hand -> AC_AshBogen (Spannen; ohne Zielen später Bogen-Schlag), sonst ESRPG wie bisher
  (bind erledigt (Class|ACAshBogen|BgEingabe :self ${BGK} :Release false :Container (Variables|State|Interactions|GetInteractionItemContainer) :Slot (Variables|State|Interactions|GetInteractionItemSlot)))
  ${SPUR ? `(Development|PrintString :InString (Utilities|String|Append "ASH-BOGENSPUR Spannen " (Utilities|String|ToString(Boolean) erledigt)) :bPrintToScreen false :bPrintToLog true)` : ""}
  (return erledigt))`);
  await compile(CH, false);
  await vorschalten("TryChargeInteraction", "AshBogenSpannen");
  // Task 4: geduckt (und jede Haltung mit eigener Vorgabe in StanceInteractionsPresets) lief ESRPG über TryStartInteraction an
  // TryChargeInteraction vorbei -> für Bögen keine Vorgabe: Drücken/Loslassen/Zielen gehen in jeder Haltung den Weg wie im Stehen
  await writeFn(CH, "AshBogenOhnePreset", [["Item", { refPath: "/Game/EasySurvivalRPG/Blueprints/Structures/Items/STR_ItemData.STR_ItemData" }], ["Erledigt", "bool", "out"]], `(fn AshBogenOhnePreset (Item)
  ; vor ESRPGs FindStanceInteractionsPreset: Bogen -> erledigt (Rückgabe bleibt „nicht gefunden“), sonst ESRPG wie bisher
  (bind ja (Class|ACAshBogen|BgIstBogen :self ${BGK} :Item Item))
  ${SPUR ? `(Development|PrintString :InString (Utilities|String|Append "ASH-BOGENSPUR OhnePreset " (Utilities|String|ToString(Boolean) ja)) :bPrintToScreen false :bPrintToLog true)` : ""}
  (return ja))`);
  await compile(CH, false);
  await vorschalten("FindStanceInteractionsPreset", "AshBogenOhnePreset");
  await compile(CH, false);
  console.log(await call("read_graph_dsl", { graph: { refPath: `${CH}:TryChargeInteraction` } }));
}

// Prüfer 18.10. (Übergänge): die Bogen-Weichen in ABP_AshFigur blendeten 0,1 s (Wert steht am Pin BlendTime_0/1 – die Knoten-Eigenschaft
// zählt nicht, 18.10. gelernt) – Ducken: Kopf 58 cm in 5 Bildern. Jetzt WEICHE_S. Weichen nach der Bedingung gefunden: AshBogenZiel,
// AshBogenSprint und die AshIsCrouching-Weichen, die Archer-Sätze bzw. -Zielversätze mischen. Takt-Gruppe: bogen_setup.py archer_weichen.
if (STEPS.includes("weichen")) {
  const A = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur.ABP_AshFigur";
  const graph = { refPath: `${A}:AnimGraph` };
  const WEICHE_S = "0.350000";
  const ns = await call("find_nodes", { graph, title: "" });
  const infos = await call("get_node_infos", { nodes: ns });
  const typ = new Map(ns.map((n, k) => [n.refPath, infos[k].type_id ?? ""]));
  // Quelle eines Pose-Eingangs: direkt ein Archer-Mischraum/-Zielversatz oder ein ApplyMeshSpaceAdditive (Archer-Satz + Zielversatz)
  const archerEingang = p => (p.connected_pins ?? []).some(c => /AshArcher|ApplyMeshSpaceAdditive|BlendPosesbybool|Bow_Sprint/.test(typ.get(c.node.refPath) ?? ""));
  const getan = [];
  for (let k = 0; k < ns.length; k++) {
    const i = infos[k];
    if (!/BlendPosesbybool/.test(i.type_id ?? "")) continue;
    const akt = (i.input_pins ?? []).find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
    const bed = akt ? typ.get(akt.refPath) ?? "" : "";
    const posen = (i.input_pins ?? []).filter(p => /^BlendPose_/.test(p.name));
    const bogen = /GetAshBogenZiel|GetAshBogenSprint/.test(bed) ||
      (/GetAshIsCrouching/.test(bed) && posen.every(p => (p.connected_pins ?? []).some(c => /AshArcher|ApplyMeshSpaceAdditive/.test(typ.get(c.node.refPath) ?? ""))));
    if (!bogen || !posen.every(archerEingang)) continue;
    for (const p of i.input_pins.filter(p => /^BlendTime_/.test(p.name))) await call("set_pin_value", { pin: pin(ns[k], "in", idx(i.input_pins, [p.name])), value: WEICHE_S });
    getan.push(`${ns[k].refPath.split("_").pop()}:${bed.split("|").pop()}`);
  }
  await compile(A, false);
  console.log(`ASH-BG weichen: ${getan.length} Bogen-Weichen auf ${WEICHE_S} s: ${getan.join(", ")} – danach bogen_setup.py speichern`);
}

// S7even 18.10. („abstehender Ellenbogen“ rechts beim Zielen): die Archer-Animation dreht den rechten Unterarm beim Zielen ~161° um die
// eigene Achse (steckt so in der Vorlage). Beim MetaHuman verdreht das die Haut am Ellbogen. Zwei Transform-Knoten hinter dem Ellbogen-
// Knoten: lowerarm_r um AshDrallArmRot zurück, hand_r um AshDrallHandRot wieder hin (Hand bleibt gleich) – die Verdrehknochen des
// Unterarms verteilen den Rest. Anteil AshEllbogenAlpha (Zielen/Spannen). Knochen/Winkel: bogen_setup.py drall_knoten. Wiederholbar.
if (STEPS.includes("drall")) {
  const A = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur.ABP_AshFigur";
  const graph = { refPath: `${A}:AnimGraph` };
  const ROT = { refPath: "/Script/CoreUObject.Rotator" };
  await ensureVars(A, [["AshDrallArmRot", ROT, { category: "Ash|Bogen" }], ["AshDrallHandRot", ROT, { category: "Ash|Bogen" }]]);
  for (const v of ["AshDrallArmRot", "AshDrallHandRot"]) await call("set_variable_instance_editable", { blueprint: { refPath: A }, variable_name: v, instance_editable: true });
  await compile(A, false);
  if ((await call("find_nodes", { graph, title: "AshDrallArmRot" })).length) console.log("ASH-BG drall: schon da");
  else {
    const ns = await call("find_nodes", { graph, title: "" });
    const infos = await call("get_node_infos", { nodes: ns });
    const typ = new Map(ns.map((n, k) => [n.refPath, infos[k].type_id ?? ""]));
    const k = infos.findIndex(i => (i.input_pins ?? []).some(p => p.name === "Rotation" && (p.connected_pins ?? []).some(c => /AshEllbogenRot/.test(typ.get(c.node.refPath) ?? ""))));
    if (k < 0) throw new Error("drall: Ellbogen-Knoten nicht gefunden");
    let vor = ns[k];
    const ziel = infos[k].output_pins[0].connected_pins[0];
    await call("break_pins", { output_pin: pin(vor, "out", 0), input_pin: ziel });
    let x = 775;
    for (const v of ["AshDrallArmRot", "AshDrallHandRot"]) {
      const n = await call("create_node", { graph, type_id: "Animation|SkeletalControls|Transform(Modify)Bone", pos: { x, y: 750 } });
      const ni = await info(n);
      await call("connect_pins", { output_pin: pin(vor, "out", 0), input_pin: pin(n, "in", idx(ni.input_pins, ["ComponentPose"])) });
      const r = await call("create_node", { graph, type_id: `Variables|Ash|Bogen|Get${v}`, pos: { x: x - 200, y: 950 } });
      const a = await call("create_node", { graph, type_id: "Variables|Default|GetAshEllbogenAlpha", pos: { x: x - 200, y: 1010 } });
      await call("connect_pins", { output_pin: pin(r, "out", 0), input_pin: pin(n, "in", idx(ni.input_pins, ["Rotation"])) });
      await call("connect_pins", { output_pin: pin(a, "out", 0), input_pin: pin(n, "in", idx(ni.input_pins, ["Alpha"])) });
      vor = n;
      x += 250;
    }
    await call("connect_pins", { output_pin: pin(vor, "out", 0), input_pin: ziel });
    await compile(A, false);
    console.log("ASH-BG drall: zwei Knoten eingebaut – danach bogen_setup.py drall_knoten");
  }
}


// ---- Essential Bow (19.10., Plan docs/superpowers/plans/2026-10-19-bogen-essential-zielen.md Aufgabe 4)
// Zustände neu: 6 nachladen (nach jedem Schuss), 7 Schnellschuss aus der Hüfte (Stil C, Linksklick ohne Zielen). Der Bogen-Schlag liegt
// nicht mehr auf Linksklick. Zeilen: Ash_Bogen_Ess_* (bogen_setup.py essential_zeilen), Werte: bogen_setup.py essential_werte.
// Schritt essential_abp: Zielversatz-Knoten in ABP_AshFigur nach „gespannt“ (AshBogenGespannt) zwischen Zielen- und Ziehen-Satz umschalten.
const GD = `(Movement|IsCrouching :self (Class|Character|GetCharacterMovement :self ${FIG}))`;
const tickEss = `(fn BgTick ()
  ; Server: Zustand nachführen. 3/4 gezielt spannen, 7 Schnellschuss, 6 nachladen, 5 Schlag, sonst 0/1/2
  (bind hat (CallFunction|BgHatBogen))
  (bind z ${V("Zustand")})
  (bind ziel ${ZIELT})
  (if (or (or (== z 3) (== z 4)) (== z 7))
    (if (and hat (or ziel (== z 7)))
      ; Loslassen: ESRPG setzt beim Loslassen der linken Taste ShouldCharging aus (ItemMainInteraction -> SetChargingMode false)
      (if (Class|BPCharacterBase|GetShouldCharging :self ${FIG})
        (bind bi (CallFunction|BgBogenIndex))
        (if (> (- ${NOW} ${V("SpannStart")}) (+ (Utilities|Array|Get(acopy) ${W("BogenSpannzeit")} bi) ${W("ZitternEnde")}))
          (CallFunction|BgAbbrechen)
          (else
            (CallFunction|BgSpannRechnen)))
        (else
          (CallFunction|BgLoslassen)))
      (else
        (CallFunction|BgAbbrechen)))
    (elif (== z 6)
      (if hat
        (CallFunction|BgNachladen)
        (else
          (Variables|Default|SetZustand 0)))
      (else
        (bind schlag (Class|ACAshKampf|GetSchlag :self (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")})))
        (Variables|Default|SetZustand (select (and hat (>= schlag 11)) 5 (select hat (select ziel 2 1) 0))))))
  (CallFunction|BgAnlaufStopp)
  (CallFunction|BgZielWechsel)
  (CallFunction|BgLeerlauf))`;

// BgHalten: Spann-Clip -> Halte-Schleife (Schritte essential und halten)
const BGHALTEN = `(fn BgHalten ()
  ; Server. Nach dem Spann-Clip (SpannClip s, Schnellschuss SchnellSpannzeit) übernimmt die Halte-Schleife, einmal je Spannen.
  ; S7even 19.10. abends („kurz vor voll geladen ein Fehler“): Schleife 0,25 s vor dem Clip-Ende starten und 0,25 s einblenden (bogen_setup essential_werte) – sonst Lücke/Ruck
  (bind z ${V("Zustand")})
  (if (< z 3)
    (Variables|Default|SetHaltLaeuft false))
  (bind zieht (or (and (>= z 3) (<= z 4)) (== z 7)))
  (bind ab (select (== z 7) ${W("SchnellSpannzeit")} ${W("SpannClip")}))
  (if (and zieht (and (not ${V("HaltLaeuft")}) (>= (- ${NOW} ${V("SpannStart")}) (- ab 0.25))))
    (CallFunction|BgSpielen :Zeile (select (== z 7) ${W("SchnellHalten")} (select ${GD} ${W("HaltZeileCr")} ${W("HaltZeile")})))
    (Variables|Default|SetHaltLaeuft true)))`;

if (STEPS.includes("essential")) {
  const ABP = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur.ABP_AshFigur";
  await ensureVars(ABP, [["AshBogenGespannt", "bool"]]);
  await compile(ABP, false);
  await ensureVars(BG, [
    ["ZielZeileSt", ROW, werte], ["ZielZeileCr", ROW, werte], ["SpannZeileCr", ROW, werte], ["HaltZeileCr", ROW, werte],
    ["NachladenSt", ROW, werte], ["NachladenCr", ROW, werte], ["ZielAusCr", ROW, werte],
    ["SchnellSpannen", ROW, werte], ["SchnellHalten", ROW, werte], ["SchnellSchuss", ROW, werte],
    ["NachladenAb", "float", werte], ["NachladenDauer", "float", werte], ["NachladenPfeilAb", "float", werte], ["ZielAnDauer", "float", werte], ["PfeilDehnung", "float", werte], ["PfeilKerbe", "float", werte],
    ["SpannClip", "float", werte], ["SchnellSpannzeit", "float", werte],
    ["SchussZeit", "float"], ["NachladenLaeuft", "bool"], ["NachladenPfeil", "bool"], ["ZielLaeuft", "bool"], ["ZielStart", "float"]]);
  await compile(BG, false);

  await writeFn(BG, "BgSchnellStarten", [], `(fn BgSchnellStarten ()
  ; Schnellschuss (Zustand 7): Draw_C_Begin, halbe Spannzeit (SchnellSpannzeit), Loslassen schießt – kein Zielen nötig
  (bind item (Container|Items|GetItem ${V("BogenContainer")} ${V("BogenSlot")}))
  (bind ok (CallFunction|BgPfeilWaehlen))
  (if (and ok (ItemsLibrary|State|ItemIsNotBroken :Item item))
    (Variables|Default|SetZustand 7)
    (Variables|Default|SetSpannStart ${NOW})
    (Variables|Default|SetSpannAnteil 0.0)
    (CallFunction|BgSpielen :Zeile ${W("SchnellSpannen")})
    (CallFunction|BgPfeilZeigen :An true)))`);

  await writeFn(BG, "BgNachladen", [], `(fn BgNachladen ()
  ; Server, Zustand 6: ab NachladenAb s nach dem Schuss der Nachlade-Clip (Reload_Back, Pfeil nach NachladenPfeilAb s wieder sichtbar),
  ; nach NachladenDauer zurück ins Zielen (Ziel-Schleife) oder gesenkt (ZielAus). Ohne Pfeile kein Nachladen.
  (bind t (- ${NOW} ${V("SchussZeit")}))
  (bind ziel ${ZIELT})
  (bind gd ${GD})
  (bind pfeil (CallFunction|BgPfeilWaehlen))
  (if (and (and (not ${V("NachladenLaeuft")}) pfeil) (>= t ${W("NachladenAb")}))
    (CallFunction|BgSpielen :Zeile (select gd ${W("NachladenCr")} ${W("NachladenSt")}))
    (Variables|Default|SetNachladenLaeuft true))
  (if (and (and ${V("NachladenLaeuft")} (not ${V("NachladenPfeil")})) (>= t (+ ${W("NachladenAb")} ${W("NachladenPfeilAb")})))
    (CallFunction|BgPfeilZeigen :An true)
    (Variables|Default|SetNachladenPfeil true))
  (bind ende (select pfeil (+ ${W("NachladenAb")} ${W("NachladenDauer")}) ${W("NachladenAb")}))
  (if (>= t ende)
    (Variables|Default|SetZustand (select ziel 2 1))
    (Variables|Default|SetZielWar ziel)
    (Variables|Default|SetZielLaeuft ziel)
    (Variables|Default|SetNachladenLaeuft false)
    (if ziel
      (CallFunction|BgSpielen :Zeile (select gd ${W("ZielZeileCr")} ${W("ZielZeileSt")}))
      (else
        (CallFunction|BgSpielen :Zeile (select gd ${W("ZielAusCr")} ${W("ZielAus")}))
        (CallFunction|BgPfeilZeigen :An false)))))`);

  await writeFn(BG, "BgEingabe", [["Release", "bool"], ["Container", { class: CONT_C }], ["Slot", "int"], ["Erledigt", "bool", "out"]], `(fn BgEingabe (Release Container Slot)
  ; Server, aus AshBogenSpannen vor ESRPGs ItemMainInteraction. Bogen in der Hand -> immer erledigt (kein ESRPG-Laden)
  (bind hat (CallFunction|BgHatBogen))
  (if (not hat)
    (return false))
  (Variables|Default|SetBogenContainer Container)
  (Variables|Default|SetBogenSlot Slot)
  (bind z ${V("Zustand")})
  (if Release
    (if (or (or (== z 3) (== z 4)) (== z 7))
      (CallFunction|BgLoslassen))
    (return true))
  ; kein Spannen in der Luft, im Wasser, im Sitzen (Spec Fehler/Ränder)
  (bind cmc (Class|Character|GetCharacterMovement :self ${FIG}))
  (bind frei (not (or (or (AI|Components|NavMovement|IsFalling cmc) (Movement|IsSwimming :self cmc)) (Class|BPAshPlayerCharacter|GetAshSitzt :self ${V("AshFigur")}))))
  (if (and (and ${ZIELT} (< z 3)) frei)
    (CallFunction|BgSpannenStarten)
    ; ESRPG-Loslassen schaltet ShouldCharging wieder aus -> BgTick erkennt daran das Loslassen
    (if (>= ${V("Zustand")} 3)
      (Class|BPCharacterBase|SetShouldCharging :self ${FIG} :ShouldCharging true)))
  ; Essential 19.10. (S7even, wie die Demo): ohne Zielen = Schnellschuss aus der Hüfte (Stil C, Zustand 7); kein Bogen-Schlag mehr auf Linksklick
  (if (and (and (not ${ZIELT}) (< z 3)) frei)
    (CallFunction|BgSchnellStarten)
    (if (== ${V("Zustand")} 7)
      (Class|BPCharacterBase|SetShouldCharging :self ${FIG} :ShouldCharging true)))
  (return true))`);

  await writeFn(BG, "BgSpannenStarten", [], `(fn BgSpannenStarten ()
  ; Bogen heil und ein Pfeil vorhanden -> spannen (Zeile stehend/geduckt, Draw_A_Begin auf die Spannzeit gedehnt)
  (bind item (Container|Items|GetItem ${V("BogenContainer")} ${V("BogenSlot")}))
  (bind ok (CallFunction|BgPfeilWaehlen))
  (if (and ok (ItemsLibrary|State|ItemIsNotBroken :Item item))
    (Variables|Default|SetZustand 3)
    (Variables|Default|SetSpannStart ${NOW})
    (Variables|Default|SetSpannAnteil 0.0)
    (CallFunction|BgSpielen :Zeile (select ${GD} ${W("SpannZeileCr")} ${W("SpannZeile")}))
    (CallFunction|BgPfeilZeigen :An true)))`);


  await writeFn(BG, "BgSpannRechnen", [], `(fn BgSpannRechnen ()
  ; Anteil = Zeit seit Spannbeginn / Spannzeit des Bogens (Schnellschuss: SchnellSpannzeit); voll -> Zustand 4 (nur beim gezielten Spannen)
  (bind i (CallFunction|BgBogenIndex))
  (bind z ${V("Zustand")})
  (bind dauer (Math|Float|Max(Float) (select (== z 7) ${W("SchnellSpannzeit")} (Utilities|Array|Get(acopy) ${W("BogenSpannzeit")} i)) 0.05))
  (Variables|Default|SetSpannAnteil (Math|Float|Clamp(Float) (/ (- ${NOW} ${V("SpannStart")}) dauer) 0.0 1.0))
  (if (and (>= ${V("SpannAnteil")} 1.0) (== z 3))
    (Variables|Default|SetZustand 4)))`);

  await writeFn(BG, "BgHalten", [], BGHALTEN);

  await writeFn(BG, "BgSchiessen", [], `(fn BgSchiessen ()
  ; Server: Pfeil (BP_AshPfeil) aus der Hand zum Zielpunkt der Kamera, Tempo/Schaden nach Spannung, Pfeil -1, Bogen-Haltbarkeit -1,
  ; Schuss-Montage (Release A bzw. C), danach Zustand 6 nachladen (BgNachladen)
  (bind ok (CallFunction|BgPfeilWaehlen))
  (if (not ok)
    (CallFunction|BgAbbrechen)
    (return))
  (bind ch ${FIG})
  (bind i (CallFunction|BgBogenIndex))
  (bind z ${V("Zustand")})
  (bind spann ${V("SpannAnteil")})
  (Class|BPAshPlayerCharacter|SetAshLastAmmo :self ${V("AshFigur")} :AshLastAmmo ${V("PfeilArt")})
  (bind start (CallFunction|BgPfeilStart))
  (bind (zo zr) (GameLibrary|Utility|GetAimVariables (Pawn|GetController :self ch)))
  (bind fern (+ zo (* (Math|Vector|GetForwardVector zr) 10000.0)))
  (bind (h getroffen) (Collision|LineTraceByChannel :Start zo :End fern :ActorsToIgnore (Utilities|Array|MakeArray ch)))
  (bind (b1 o1 t1 d1 l1 i1 n1 in1 p1 a1 c1 hb1 bo1 it1 e1 f1 s1 en1) (Collision|BreakHitResult h))
  (bind rot (Math|Rotator|FindLookatRotation start (select getroffen i1 fern)))
  (bind pfeil (Game|SpawnActorfromClass :Class "${PFEIL_C}" :SpawnTransform (Math|Transform|MakeTransform start rot) :CollisionHandlingOverride "AlwaysSpawn" :Owner ch))
  (bind fak (* spann (Utilities|Array|Get(acopy) ${W("BogenKraft")} i)))
  (bind tmin ${W("TempoMin")})
  (bind tempo (* (Utilities|Array|Get(acopy) ${W("BogenTempo")} i) (+ tmin (* (- 1.0 tmin) spann))))
  (Class|BPAshPfeil|AshAbschiessen :self pfeil :Richtung (Math|Vector|GetForwardVector rot) :Tempo tempo :Faktor fak)
  (Variables|Default|SetLetztesTempo tempo)
  (CallFunction|BgPfeilAbziehen)
  (Class|BPAshPlayerCharacter|AshBogenAbnutzen :self ${V("AshFigur")} :Container ${V("BogenContainer")} :Slot ${V("BogenSlot")})
  (bind stark (>= spann ${W("StarkAb")}))
  (Class|ACAshKampf|SetAshSchadenFaktor :self (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")}) :AshSchadenFaktor (select stark 1.01 1.0))
  (CallFunction|BgSpielen :Zeile (select (== z 7) ${W("SchnellSchuss")} (select ${GD} ${W("SchussZeileCr")} ${W("SchussZeileSt")})))
  (Class|BPAshPlayerCharacter|AshTrefferStoss :self ${V("AshFigur")} :Faktor (select stark ${W("RuckStark")} ${W("RuckLeicht")}))
  (CallFunction|BgPfeilZeigen :An false)
  (Variables|Default|SetSpannAnteil 0.0)
  (Variables|Default|SetSchussZeit ${NOW})
  (Variables|Default|SetNachladenLaeuft false)
  (Variables|Default|SetNachladenPfeil false)
  (Variables|Default|SetZustand 6))`);
  await spawnPins("BgSchiessen", { Instigator: "Variables|Default|GetFigur", ProjectileHandle: "Variables|Ash|Bogen|GetPfeilHandle" });


  await writeFn(BG, "BgZielWechsel", [], `(fn BgZielWechsel ()
  ; Server. Zielen beginnt -> Aim_Begin, nach ZielAnDauer die Ziel-Schleife, Pfeil sichtbar; Zielen endet -> Aim_Begin rückwärts, Pfeil weg.
  ; Nur in Zustand 1/2 und ohne fremde Montage (Treffer, Ausweichen …)
  (bind ziel ${ZIELT})
  (bind z ${V("Zustand")})
  (bind gd ${GD})
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})))
  (bind cur (Animation|Montage|GetCurrentActiveMontage :self ai))
  (bind fremd (and (Utilities|IsValidClass (Utilities|GetClass cur)) (Utilities|Operators|NotEqual(!=) cur ${V("LetzteMontage")})))
  (if (and (and (>= z 1) (<= z 2)) (not fremd))
    (if (and ziel (not ${V("ZielWar")}))
      (CallFunction|BgSpielen :Zeile (select gd ${W("ZielAnCr")} ${W("ZielAnSt")}))
      (Variables|Default|SetZielStart ${NOW})
      (Variables|Default|SetZielLaeuft false)
      (bind pf (CallFunction|BgPfeilWaehlen))
      (if pf
        (CallFunction|BgPfeilZeigen :An true)))
    (if (and (and ziel (== z 2)) (and (not ${V("ZielLaeuft")}) (>= (- ${NOW} ${V("ZielStart")}) ${W("ZielAnDauer")})))
      (CallFunction|BgSpielen :Zeile (select gd ${W("ZielZeileCr")} ${W("ZielZeileSt")}))
      (Variables|Default|SetZielLaeuft true))
    (if (and (not ziel) ${V("ZielWar")})
      (CallFunction|BgSpielen :Zeile (select gd ${W("ZielAusCr")} ${W("ZielAus")}))
      (Variables|Default|SetZielLaeuft false)
      (CallFunction|BgPfeilZeigen :An false)))
  ; nur merken, was behandelt wurde – lief gerade eine fremde Montage (z. B. das Ziehen des Bogens), holt der nächste Takt das Anheben nach
  (if (and (and (>= z 1) (<= z 2)) (not fremd))
    (Variables|Default|SetZielWar ziel))
  (CallFunction|BgHalten))`);

  await writeFn(BG, "BgTick", [], tickEss);

  // Sehnen-Griff: Griff bleibt als Stellknopf (SehneHand, ab jetzt 0), dazu „gespannt“ an den ABP (Zielversatz-Satz) – alle Rechner
  await writeFn(BG, "BgSehneHand", [], SEHNE_HAND.replace(
    `(Class|ABPAshFigur|SetAshSehneAlpha :self abp :AshSehneAlpha (select hat ${V("SehneAlpha")} 0.0))`,
    `(Class|ABPAshFigur|SetAshSehneAlpha :self abp :AshSehneAlpha (select hat ${V("SehneAlpha")} 0.0))
    (Class|ABPAshFigur|SetAshBogenGespannt :self abp :AshBogenGespannt (and hat (or (and (>= z 3) (<= z 4)) (== z 7))))`).replace(
    "(bind ziehen (and (>= z 3) (<= z 4)))", "(bind ziehen (or (and (>= z 3) (<= z 4)) (== z 7)))"));
  await compile(BG, false);
  console.log("ASH-BG essential: Bauteil umgebaut (Zustände 6 nachladen, 7 Schnellschuss)");
}

if (STEPS.includes("essential_abp")) {
  // Zielversatz beim Zielen/Spannen: statt AO_Ash_BowMove_Stand_Aim/CrZiel je eine Bool-Weiche AshBogenGespannt -> AO_AshEssential_Draw_<h> / Aim_<h>
  const A = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur.ABP_AshFigur";
  const graph = { refPath: `${A}:AnimGraph` };
  const mk = async (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
  const verbinde = async (a, an, b, bn) => {
    const ai = await info(a), bi = await info(b);
    await call("connect_pins", { output_pin: pin(a, "out", an == null ? 0 : idx(ai.output_pins, [an])), input_pin: pin(b, "in", idx(bi.input_pins, [bn])) });
  };
  const getter = async (v, x, y) => mk(`Variables|Default|Get${v}`, x, y);
  const genau = async (titel) => {
    const out = [];
    for (const n of await call("find_nodes", { graph, title: titel })) {
      let t = "";
      try { t = (await info(n)).type_id ?? ""; } catch { continue; }
      if (t.includes(`'${titel}'`)) out.push(n);
    }
    return out;
  };
  for (const [h, y] of [["St", -3400], ["Cr", -3100]]) {
    if ((await genau(`AO_AshEssential_Draw_${h}`)).length) { console.log(`ASH-BG essential_abp: ${h} schon da`); continue; }
    const alt = (await genau(`AO_AshArcher_${h}Ziel`))[0];
    if (!alt) throw new Error(`AO_AshArcher_${h}Ziel-Knoten fehlt`);
    const ai = await info(alt);
    const ziel = ai.output_pins[0].connected_pins[0];
    await call("break_pins", { output_pin: pin(alt, "out", 0), input_pin: ziel });
    const w = await mk("Animation|Blends|BlendPosesbybool", -2700, y);
    const draw = await mk(`Animation|BlendSpaces|BlendspacePlayer'AO_AshEssential_Draw_${h}'`, -3000, y - 60);
    const aim = await mk(`Animation|BlendSpaces|BlendspacePlayer'AO_AshEssential_Aim_${h}'`, -3000, y + 60);
    for (const n of [draw, aim]) {
      await verbinde(await getter("AshBogenYaw", -3250, y - 60), null, n, "X");
      await verbinde(await getter("AshBogenPitch", -3250, y), null, n, "Y");
    }
    await verbinde(draw, null, w, "BlendPose_0");
    await verbinde(aim, null, w, "BlendPose_1");
    await verbinde(await getter("AshBogenGespannt", -2900, y + 140), null, w, "bActiveValue");
    await call("connect_pins", { output_pin: pin(w, "out", 0), input_pin: ziel });
    await call("delete_node", { node: alt });
    console.log(`ASH-BG essential_abp: ${h} umgehängt (Draw/Aim nach AshBogenGespannt)`);
  }
  await compile(A, false);
}

// ---- Essential Bow Aufgabe 7 (S7even 19.10.): Bogen-Schlag auf Taste F (Aktion AshNahkampf; Fackel liegt jetzt auf T). Eigener Rechner ->
// BgSchlagTaste -> Server-Ereignis BgServerSchlag (Run on Server + Reliable: Tools/ash_rpc.mjs) -> BgSchlag -> AC_AshKampf.Eingabe (Kombo B1..B5)
if (STEPS.includes("nahkampf")) {
  await writeFn(BG, "BgSchlag", [], `(fn BgSchlag ()
  ; Server: Bogen in der Hand, nicht beim Spannen/Nachladen, am Boden -> Bogen-Kombo (AC_AshKampf Rollen 11..15; Zustand 5 solange ein Schlag läuft)
  (bind hat (CallFunction|BgHatBogen))
  (bind z ${V("Zustand")})
  (bind cmc (Class|Character|GetCharacterMovement :self ${FIG}))
  (bind frei (not (or (or (AI|Components|NavMovement|IsFalling cmc) (Movement|IsSwimming :self cmc)) (Class|BPAshPlayerCharacter|GetAshSitzt :self ${V("AshFigur")}))))
  ; beim Zielen (2) kein Schlag – wie bisher (Prüfung schlag „kein Schlag beim Zielen“)
  (if (and (and hat frei) (or (== z 1) (== z 5)))
    (Class|ACAshKampf|Eingabe :self (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")}) :Schwer false)))`);
  await compile(BG, false);
  const eg = { refPath: `${BG}:EventGraph` };
  if (!(await call("find_nodes", { graph: eg, title: "BgServerSchlag" })).filter(n => !/CallFunction/.test(n.refPath)).length) {
    const e = await call("add_event", { blueprint: { refPath: BG }, event_name: "BgServerSchlag", position: { x: 0, y: 1600 } });
    const f = await call("create_node", { graph: eg, type_id: "CallFunction|BgSchlag", pos: { x: 400, y: 1600 } });
    const ei2 = await info(e), fi = await info(f);
    await call("connect_pins", { output_pin: pin(e, "out", ei2.output_pins.findIndex(p => p.name === "then")), input_pin: pin(f, "in", fi.input_pins.findIndex(p => p.name === "execute")) });
    console.log("ASH-BG Ereignis BgServerSchlag angelegt (Run on Server: Tools/ash_rpc.mjs /Game/Ash/Systems/Combat/AC_AshBogen BgServerSchlag)");
  }
  await compile(BG, false);
  await writeFn(BG, "BgSchlagTaste", [], `(fn BgSchlagTaste ()
  ; eigener Rechner (Taste F) -> Server
  (CallFunction|BgServerSchlag))`);
  await compile(BG, false);
  await writeFn(CH, "AshNahkampfTaste", [], `(fn AshNahkampfTaste ()
  ; Taste F (Aktion AshNahkampf): mit Bogen in der Hand Bogen-Schlag; andere Waffen folgen später
  (Class|ACAshBogen|BgSchlagTaste :self (Variables|Default|GetAshBogen)))`);
  await compile(CH, false);
  const graph = { refPath: `${CH}:EventGraph` };
  if (!(await call("find_nodes", { graph, title: "AshNahkampfTaste" })).length) {
    let ia = null;
    try { ia = await call("create_node", { graph, type_id: "Input|ActionEvents|AshNahkampf", pos: { x: 0, y: 1800 } }); } catch { /* Aktion noch unbekannt */ }
    if (!ia) console.log("ASH-BG TASTE FEHLT NOCH: Aktion AshNahkampf ist dem Editor unbekannt -> Editor neu starten, Schritt nahkampf erneut");
    else {
      const fn = await call("create_node", { graph, type_id: "CallFunction|AshNahkampfTaste", pos: { x: 400, y: 1800 } });
      const ii = await info(ia), fi = await info(fn);
      await call("connect_pins", { output_pin: pin(ia, "out", idx(ii.output_pins, ["Pressed"])), input_pin: pin(fn, "in", idx(fi.input_pins, ["execute"])) });
      console.log("ASH-BG Taste AshNahkampf (F) -> AshNahkampfTaste verdrahtet");
    }
  } else console.log("ASH-BG Taste AshNahkampf schon da");
  await compile(CH, false);
}


// ---- Essential Bow 19.10. (S7even Handtest): Linksklick ohne Zielen = Schuss-Kombo wie im Paket (AC_AshKampf Rollen 16..18 = Attack_10/13/14,
// Eingabe Schwer=true). Der Pfeil fliegt zur Paket-Marke (SchussKomboZeiten, echte Sekunden ab Schlagbeginn) mit fester Spannung SchussKomboSpann.
// Melee-Versatz: bei den Nahkampf-Schlägen (11..15) rutscht der Griff im Paket 26 cm den Bogen hinab (SchlagVersatz, Bogenraum) – alle Rechner.
// S7even 19.10. spät: „beim ersten Ziehen und Zielen fehlt der Pfeil, nach dem Schuss ist er da“ – die Nachricht ging nur bei Wechsel (PfeilAn);
// kam sie, bevor der neue Bogen-Actor fertig war, blieb der Pfeil bis zum nächsten Wechsel weg. Jetzt auch neu senden, wenn der Actor ein anderer
// ist (Name) oder die letzte Nachricht älter als 1 s ist (gleicher Wert = kein Replikations-Verkehr).
const PFEIL_ZEIGEN = `(fn BgPfeilZeigen (An)
  ; Pfeil auf der Sehne: Nachricht an den Bogen (Server) -> IsCharged (repliziert, OnRep schaltet das Bauteil Arrow); AshBogenPfeil legt
  ; ihn an Finger und Auflage. Senden bei Wechsel (PfeilAn), bei neuem Bogen-Actor (PfeilAktorName) und spätestens jede Sekunde; BgPfeilRuhe ruft jedes Bild.
  (bind aktor (Class|BPCharacterPlayer|GetUsableItemActor :self ${FIG}))
  (bind nm (Utilities|GetObjectName aktor))
  (if (or (or (!= An ${V("PfeilAn")}) (not (Utilities|String|EqualExactly(String) nm ${V("PfeilAktorName")}))) (> (- ${NOW} ${V("PfeilAnZeit")}) 1.0))
    (Variables|Default|SetPfeilAn An)
    (Variables|Default|SetPfeilAktorName nm)
    (Variables|Default|SetPfeilAnZeit ${NOW})
    ; 02.11.: nach dem Wegstecken zeigt UsableItemActor kurz auf ein entferntes Teil (Meldung im Sekundentakt): nur an ein gültiges senden; letzte Anweisung (DSL-Falle)
    (Utilities|IsValid aktor
      (:"Is Valid"
        (Interfaces|BPIUsableItem|SetChargedStateBPI(Message) :self aktor :NewCharged An))
      (:"Is Not Valid"))))`;

if (STEPS.includes("pfeil_resend")) {
  await ensureVars(BG, [["PfeilAktorName", "string"], ["PfeilAnZeit", "float"]]);
  await compile(BG, false);
  await writeFn(BG, "BgPfeilZeigen", [["An", "bool"]], PFEIL_ZEIGEN);
  await compile(BG, false);
  console.log("ASH-BG pfeil_resend eingebaut");
}

// aktuelle Fassung von BgEingabe (Schritt schusskombo): Spannen beim Zielen, Schuss-Kombo ohne Zielen (nur mit Pfeilen)
const EINGABE_KOMBO = `(fn BgEingabe (Release Container Slot)
  ; Server, aus AshBogenSpannen vor ESRPGs ItemMainInteraction. Bogen in der Hand -> immer erledigt (kein ESRPG-Laden)
  (bind hat (CallFunction|BgHatBogen))
  (if (not hat)
    (return false))
  (Variables|Default|SetBogenContainer Container)
  (Variables|Default|SetBogenSlot Slot)
  (bind z ${V("Zustand")})
  (if Release
    (if (or (== z 3) (== z 4))
      (CallFunction|BgLoslassen))
    (return true))
  (bind cmc (Class|Character|GetCharacterMovement :self ${FIG}))
  (bind frei (not (or (or (AI|Components|NavMovement|IsFalling cmc) (Movement|IsSwimming :self cmc)) (Class|BPAshPlayerCharacter|GetAshSitzt :self ${V("AshFigur")}))))
  (if (and (and ${ZIELT} (< z 3)) frei)
    (CallFunction|BgSpannenStarten)
    (if (>= ${V("Zustand")} 3)
      (Class|BPCharacterBase|SetShouldCharging :self ${FIG} :ShouldCharging true)))
  ; Essential 19.10. (S7even Handtest): ohne Zielen = Schuss-Kombo wie im Paket (AC_AshKampf Rollen 16..18; Zustand 5 solange sie läuft)
  ; S7even 19.10. abends: ohne Pfeile keine Schuss-Kombo (BgPfeilWaehlen: Pfeilart mit Vorrat wählen, sonst falsch)
  (bind pf (CallFunction|BgPfeilWaehlen))
  (if (and (and (and (not ${ZIELT}) (or (< z 3) (== z 5))) frei) pf)
    (Class|ACAshKampf|Eingabe :self (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")}) :Schwer true))
  (return true))`;

// S7even 19.10. spät: „wenn er den Bogen zieht, soll er auch erstmal einen Pfeil ziehen und laden, vor dem Schießen“ – nach dem Ziehen des Bogens
// (Zustand 0 -> 1) LadenNoetig; sobald keine fremde Montage (Ziehen) mehr läuft und Pfeile da sind: Nachlade-Clip wie nach einem Schuss (Zustand 6,
// SchussZeit so, dass der Clip sofort startet). Bis dahin kein Pfeil am Bogen (BgPfeilRuhe), kein Spannen, keine Schuss-Kombo (BgEingabe).
const TICK_ERSTLADEN = tickEss.replace("(CallFunction|BgAnlaufStopp)", "(CallFunction|BgSchussKombo)\n  (CallFunction|BgPfeilRuhe)\n  (CallFunction|BgAnlaufStopp)").replace(
  `        (Variables|Default|SetZustand (select (and hat (>= schlag 11)) 5 (select hat (select ziel 2 1) 0))))))`,
  `        (Variables|Default|SetZustand (select (and hat (>= schlag 11)) 5 (select hat (select ziel 2 1) 0)))
        ; (bind z …) ist ein Abgriff, kein Schnappschuss – nach SetZustand liest z schon 1; darum eigener Merker HatteBogen
        (if (and hat (not ${V("HatteBogen")}))
          (Variables|Default|SetLadenNoetig true)
          ; S7even 19.10. spät: „läuft die Zieh-Animation gleichzeitig mit dem Nachladen?“ – ja, der Zieh-Clip ist keine Montage (ABP-Zustand), darum
          ; frühestens ErstladenAb s (1,6 = Equip_Quick) nach dem Bogen-in-die-Hand laden
          (Variables|Default|SetLadenAb (+ ${NOW} ${W("ErstladenAb")})))
        (Variables|Default|SetHatteBogen hat)
        (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})))
        (bind cur (Animation|Montage|GetCurrentActiveMontage :self ai))
        (bind fremd (and (Utilities|IsValidClass (Utilities|GetClass cur)) (Utilities|Operators|NotEqual(!=) cur ${V("LetzteMontage")})))
        (if (and (and ${V("LadenNoetig")} (and hat (not fremd))) (and (and (< schlag 11) (>= ${NOW} ${V("LadenAb")})) (CallFunction|BgPfeilWaehlen)))
          (Variables|Default|SetLadenNoetig false)
          (Variables|Default|SetZustand 6)
          ; S7even 19.10. spät: „kurzer Glitch im Übergang“ – der Reload-Clip beginnt in der Zielhaltung, die Figur stand gesenkt: erst anheben
          ; (ZielAn-Clip), der Reload-Clip folgt nach ZielAnDauer (überlappend wie beim Zielen); am Ende senkt ZielAus wieder
          (CallFunction|BgSpielen :Zeile (select ${GD} ${W("ZielAnCr")} ${W("ZielAnSt")}))
          (Variables|Default|SetSchussZeit (- (+ ${NOW} ${W("ZielAnDauer")}) ${W("NachladenAb")}))
          (Variables|Default|SetNachladenLaeuft false)
          (Variables|Default|SetNachladenPfeil false)
          (CallFunction|BgPfeilZeigen :An false)))))`);
const PFEIL_RUHE_ERSTLADEN = `(fn BgPfeilRuhe ()
  ; Server, jedes Bild: Bogen gesenkt in der Hand (1) -> Pfeil eingelegt, wenn Vorrat und schon geladen (LadenNoetig aus); kein Bogen (0) -> Pfeil weg
  (bind z ${V("Zustand")})
  (if (== z 1)
    (bind pf (CallFunction|BgPfeilWaehlen))
    (CallFunction|BgPfeilZeigen :An (and pf (not ${V("LadenNoetig")}))))
  (if (== z 0)
    (CallFunction|BgPfeilZeigen :An false)))`;
const EINGABE_ERSTLADEN = EINGABE_KOMBO.replace(`  (if (not hat)
    (return false))`, `  (if (not hat)
    (return false))
  ; S7even 19.10. spät: erst Pfeil ziehen und einlegen (LadenNoetig) – bis dahin kein Spannen, keine Schuss-Kombo
  (if ${V("LadenNoetig")}
    (return true))`);

if (STEPS.includes("erstladen")) {
  await ensureVars(BG, [["LadenNoetig", "bool"], ["HatteBogen", "bool"], ["LadenAb", "float"], ["ErstladenAb", "float", werte]]);
  await compile(BG, false);
  if (!TICK_ERSTLADEN.includes("LadenNoetig") || !EINGABE_ERSTLADEN.includes("LadenNoetig")) throw new Error("erstladen: Ersetzung griff nicht");
  await writeFn(BG, "BgTick", [], TICK_ERSTLADEN);
  await writeFn(BG, "BgPfeilRuhe", [], PFEIL_RUHE_ERSTLADEN);
  await writeFn(BG, "BgEingabe", [["Release", "bool"], ["Container", { class: CONT_C }], ["Slot", "int"], ["Erledigt", "bool", "out"]], EINGABE_ERSTLADEN);
  await compile(BG, false);
  console.log("ASH-BG erstladen eingebaut");
}

// aktuelle Fassung von BgSehneHand (Schritt schusskombo): gespannt-Schalter + Melee-Versatz; 19.10. spät dazu AshBogenNachladen (Zustand 6) für den Zielversatz
const SEHNE_HAND_KOMBO = SEHNE_HAND.replace(
    `(Class|ABPAshFigur|SetAshSehneAlpha :self abp :AshSehneAlpha (select hat ${V("SehneAlpha")} 0.0))`,
    `(Class|ABPAshFigur|SetAshSehneAlpha :self abp :AshSehneAlpha (select hat ${V("SehneAlpha")} 0.0))
    (Class|ABPAshFigur|SetAshBogenGespannt :self abp :AshBogenGespannt (and hat (or (and (>= z 3) (<= z 4)) (== z 7))))
    (Class|ABPAshFigur|SetAshBogenNachladen :self abp :AshBogenNachladen (and hat (== z 6)))
    (bind schlag (Class|ACAshKampf|GetSchlag :self (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")})))
    ; 20.10. (Handtest 5.19 „Bogen liegt beim Schlagen nicht ganz in der Hand“, gemessen melee_rot.py): nur Attack_01/02/05 (B1–B3) rutschen den
    ; Griff um den Versatz, Attack_07 und der Salto (B4, B5) halten den Leerlauf-Griff
    (Variables|Default|SetSchlagVersatzAlpha (Math|Interpolation|FInterpTo ${V("SchlagVersatzAlpha")} (select (and (>= schlag 11) (<= schlag 13)) 1.0 0.0) dt 10.0))
    (if hat
      (Transformation|SetActorRelativeLocation :self it :NewRelativeLocation (* ${W("SchlagVersatz")} ${V("SchlagVersatzAlpha")})))`).replace(
    "(bind ziehen (and (>= z 3) (<= z 4)))", "(bind ziehen (or (and (>= z 3) (<= z 4)) (== z 7)))");

// 19.10. spät: nur BgSehneHand neu (AshBogenNachladen an den ABP) – vorher ao_ende laufen lassen (legt die ABP-Variable an, Alpha-Regel)
if (STEPS.includes("nachladen_alpha")) {
  await compile(BG, false);
  await writeFn(BG, "BgSehneHand", [], SEHNE_HAND_KOMBO);
  await compile(BG, false);
  console.log("ASH-BG nachladen_alpha eingebaut");
}

// 01.11.: nach dem Wegstecken zeigt UsableItemActor kurz auf ein entferntes Teil, GetClass liefert dort trotzdem eine Klasse (rund 80 Fehler
// in 1,7 s bei check_item_bps). Die zwei Zugriffe auf das Teil liegen jetzt hinter dem echten IsValid-Makro; es ist die letzte Anweisung (DSL-Falle).
if (STEPS.includes("sehne_gueltig")) {
  const anfang = SEHNE_HAND_KOMBO.indexOf("    (if hat\n      (Transformation|SetActorRelativeLocation");
  const zweites = `    (if (and hat (> ${V("SehneAlpha")} 0.001))`;
  const mitte = SEHNE_HAND_KOMBO.indexOf(zweites);
  if (anfang < 0 || mitte < 0) throw new Error("sehne_gueltig: Text passt nicht");
  const setzen = SEHNE_HAND_KOMBO.slice(anfang + "    (if hat\n".length, mitte).trimEnd().slice(0, -1);
  const rest = SEHNE_HAND_KOMBO.slice(mitte + zweites.length).trimEnd().slice(0, -2);
  await writeFn(BG, "BgSehneHand", [], `${SEHNE_HAND_KOMBO.slice(0, anfang)}    (Utilities|IsValid it
      (:"Is Valid"
        ${setzen.trim()}
        (if (> ${V("SehneAlpha")} 0.001)${rest}))))`);
  await compile(BG, false);
  console.log("ASH-BG sehne_gueltig eingebaut");
}

async function pfeilAbschuss() {
  // Schritte schusskombo und ballistik. 21.10. abends (S7even: „Pfeil soll mittig im Punkt ankommen“): Abschuss ballistisch –
  // SuggestProjectileVelocity hebt die Richtung so an, dass der Pfeil mit dem Tempo genau am Kamera-Zielpunkt ankommt
  // (Schwerkraft 1,0; Messung treffer_kopf: ohne Ausgleich 25 cm tiefer auf 16 m, 60 cm auf 25 m). Keine Lösung (zu weit) -> gerade.
  await writeFn(BG, "BgPfeilAbschuss", [["Spann", "float"]], `(fn BgPfeilAbschuss (Spann)
  ; Server: Pfeil (BP_AshPfeil) aus der Hand zum Zielpunkt der Kamera, Tempo/Schaden nach Spannung, Pfeil -1, Bogen-Haltbarkeit -1
  (bind ch ${FIG})
  (bind i (CallFunction|BgBogenIndex))
  (Class|BPAshPlayerCharacter|SetAshLastAmmo :self ${V("AshFigur")} :AshLastAmmo ${V("PfeilArt")})
  (bind start (CallFunction|BgPfeilStart))
  (bind (zo zr) (GameLibrary|Utility|GetAimVariables (Pawn|GetController :self ch)))
  (bind fern (+ zo (* (Math|Vector|GetForwardVector zr) 10000.0)))
  (bind (h getroffen) (Collision|LineTraceByChannel :Start zo :End fern :ActorsToIgnore (Utilities|Array|MakeArray ch)))
  (bind (b1 o1 t1 d1 l1 i1 n1 in1 p1 a1 c1 hb1 bo1 it1 e1 f1 s1 en1) (Collision|BreakHitResult h))
  ; 21.10. spät (S7even „das Vorgebaute hebt die Pfeilsenkung auf“): Ausgleich nur bis PfeilFlachBis cm – weiter weg wird so geschossen,
  ; als läge das Ziel in PfeilFlachBis auf der Ziellinie; dahinter sinkt der Pfeil sichtbar ab
  (bind zielroh (select getroffen i1 fern))
  (bind weg (- zielroh start))
  (bind flach ${W("PfeilFlachBis")})
  (bind ziel (select (> (Math|Vector|VectorLength weg) flach) (+ start (* (Math|Vector|Normalize weg) flach)) zielroh))
  (bind fak (* Spann (Utilities|Array|Get(acopy) ${W("BogenKraft")} i)))
  (bind tmin ${W("TempoMin")})
  (bind tempo (* (Utilities|Array|Get(acopy) ${W("BogenTempo")} i) (+ tmin (* (- 1.0 tmin) Spann))))
  (bind (v ok) (Game|SuggestProjectileVelocity :StartLocation start :EndLocation ziel :LaunchSpeed tempo :OverrideGravityZ (* -980.0 ${W("PfeilSchwerkraft")}) :TraceOption "DoNotTrace" :CollisionRadius 0.0 :bFavorHighArc false :bDrawDebug false))
  ; PfeilFlachBis 0 = kein Ausgleich (S7even 21.10. spät: „der Pfeil soll normal fliegen, bei weiten Zielen höher zielen“)
  (bind richtung (select (and ok (> flach 0.0)) (Math|Vector|Normalize v) (Math|Vector|Normalize weg)))
  (bind rot (Math|Rotator|MakeRotfromX richtung))
  (bind pfeil (Game|SpawnActorfromClass :Class "${PFEIL_C}" :SpawnTransform (Math|Transform|MakeTransform start rot) :CollisionHandlingOverride "AlwaysSpawn" :Owner ch))
  (Class|BPAshPfeil|AshAbschiessen :self pfeil :Richtung richtung :Tempo tempo :Faktor fak :Schwerkraft ${W("PfeilSchwerkraft")})
  (Variables|Default|SetLetzterPfeil pfeil)
  (Variables|Default|SetLetztesTempo tempo)
  (CallFunction|BgPfeilAbziehen)
  (Class|BPAshPlayerCharacter|AshBogenAbnutzen :self ${V("AshFigur")} :Container ${V("BogenContainer")} :Slot ${V("BogenSlot")}))`);
  await spawnPins("BgPfeilAbschuss", { Instigator: "Variables|Default|GetFigur", ProjectileHandle: "Variables|Ash|Bogen|GetPfeilHandle" });
}

if (STEPS.includes("schusskombo")) {
  await ensureVars(BG, [["SchussRolle", "int"], ["SchussGetan", "bool"], ["SchussKomboZeiten", "float", liste], ["SchussKomboSpann", "float", werte],
    ["SchlagVersatz", { refPath: "/Script/CoreUObject.Vector" }, werte], ["SchlagVersatzAlpha", "float"], ["LetzterPfeil", { class: "/Script/Engine.Actor" }]]);
  await compile(BG, false);
  await pfeilAbschuss();
  await compile(BG, false);
  await writeFn(BG, "BgSchiessen", [], `(fn BgSchiessen ()
  ; Server, gezielter Schuss: Kern + Schuss-Montage (Release A), Rückstoß, danach Zustand 6 nachladen (BgNachladen)
  (bind ok (CallFunction|BgPfeilWaehlen))
  (if (not ok)
    (CallFunction|BgAbbrechen)
    (return))
  (bind z ${V("Zustand")})
  (bind spann ${V("SpannAnteil")})
  (CallFunction|BgPfeilAbschuss :Spann spann)
  (bind stark (>= spann ${W("StarkAb")}))
  (Class|ACAshKampf|SetAshSchadenFaktor :self (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")}) :AshSchadenFaktor (select stark 1.01 1.0))
  (CallFunction|BgSpielen :Zeile (select (== z 7) ${W("SchnellSchuss")} (select ${GD} ${W("SchussZeileCr")} ${W("SchussZeileSt")})))
  (Class|BPAshPlayerCharacter|AshTrefferStoss :self ${V("AshFigur")} :Faktor (select stark ${W("RuckStark")} ${W("RuckLeicht")}))
  (CallFunction|BgPfeilZeigen :An false)
  (Variables|Default|SetSpannAnteil 0.0)
  (Variables|Default|SetSchussZeit ${NOW})
  (Variables|Default|SetNachladenLaeuft false)
  (Variables|Default|SetNachladenPfeil false)
  (Variables|Default|SetZustand 6))`);
  await writeFn(BG, "BgSchussKombo", [], `(fn BgSchussKombo ()
  ; Server, jedes Bild: läuft eine Schuss-Rolle (AC_AshKampf.Schlag 16..18), zeigt ihr Start den Pfeil; zur Paket-Marke fliegt er
  (bind k (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")}))
  (bind s (Class|ACAshKampf|GetSchlag :self k))
  (if (and (>= s 16) (<= s 18))
    (if (!= s ${V("SchussRolle")})
      (Variables|Default|SetSchussRolle s)
      (Variables|Default|SetSchussGetan false)
      (bind pf (CallFunction|BgPfeilWaehlen))
      (CallFunction|BgPfeilZeigen :An pf))
    (if (and (not ${V("SchussGetan")}) (>= (Class|ACAshKampf|GetSchlagZeit :self k) (Utilities|Array|Get(acopy) ${W("SchussKomboZeiten")} (- s 16))))
      (Variables|Default|SetSchussGetan true)
      (bind ok (CallFunction|BgPfeilWaehlen))
      (if ok
        (CallFunction|BgPfeilAbschuss :Spann ${W("SchussKomboSpann")})
        ; Paket-Abgleich 19.10. abends: Schweif P_Trail des Pakets am Pfeil (BP_Projectile des Pakets trägt ihn fest; hier nur der Kombo-Pfeil, Server-Sicht)
        (Effects|SpawnEmitterAttached :EmitterTemplate "/Game/Vendor/EssentialBowAndArrow/Demo/Particles/P_Trail.P_Trail" :AttachToComponent (Class|Actor|GetRootComponent :self ${V("LetzterPfeil")}) :LocationType "SnapToTarget" :bAutoDestroy false)
        ; Rückmeldung wie im Paket (S7even 19.10.): Mündungs-Effekt am Pfeilstart (P_ShootingPulse des Pakets) + Kamera-Ruck wie beim starken Schuss
        (Effects|SpawnEmitterAtLocation :EmitterTemplate "/Game/Vendor/EssentialBowAndArrow/Demo/Particles/P_ShootingPulse.P_ShootingPulse" :Location (CallFunction|BgPfeilStart) :Scale (Math|Vector|MakeVector :X 0.5 :Y 0.5 :Z 0.5))
        (Class|BPAshPlayerCharacter|AshTrefferStoss :self ${V("AshFigur")} :Faktor ${W("RuckStark")}))
      (CallFunction|BgPfeilZeigen :An false))
    (else
      (if (!= ${V("SchussRolle")} 0)
        (Variables|Default|SetSchussRolle 0)
        (CallFunction|BgPfeilZeigen :An false)))))`);
  await compile(BG, false);
  await writeFn(BG, "BgEingabe", [["Release", "bool"], ["Container", { class: CONT_C }], ["Slot", "int"], ["Erledigt", "bool", "out"]], EINGABE_KOMBO);
  // S7even 19.10. abends: „wenn der Bogen ohne Zielen in der Hand ist, liegt kein Pfeil drin“ – wie die Kampfhaltung im Paket: Pfeil liegt
  // in Zustand 1 eingelegt (sofern Vorrat), weg ohne Bogen (0). Wächter PfeilAn: Nachricht an den Bogen nur bei Wechsel.
  await ensureVars(BG, [["PfeilAn", "bool"]]);
  await compile(BG, false);
  await writeFn(BG, "BgPfeilZeigen", [["An", "bool"]], PFEIL_ZEIGEN);
  await writeFn(BG, "BgPfeilRuhe", [], `(fn BgPfeilRuhe ()
  ; Server, jedes Bild: Bogen gesenkt in der Hand (1) -> Pfeil eingelegt, wenn Vorrat; kein Bogen (0) -> Pfeil weg
  (bind z ${V("Zustand")})
  (if (== z 1)
    (bind pf (CallFunction|BgPfeilWaehlen))
    (CallFunction|BgPfeilZeigen :An pf))
  (if (== z 0)
    (CallFunction|BgPfeilZeigen :An false)))`);
  await writeFn(BG, "BgTick", [], tickEss.replace("(CallFunction|BgAnlaufStopp)", "(CallFunction|BgSchussKombo)\n  (CallFunction|BgPfeilRuhe)\n  (CallFunction|BgAnlaufStopp)"));
  // Melee-Versatz des Bogens in der Hand (alle Rechner, in BgSehneHand): Schlag 11..15 -> SchlagVersatz, sonst 0, weich
  await writeFn(BG, "BgSehneHand", [], SEHNE_HAND_KOMBO);
  await compile(BG, false);
  console.log("ASH-BG schusskombo: Linksklick ohne Zielen = Schuss-Kombo (Rollen 16..18), BgPfeilAbschuss als Kern, Melee-Versatz des Bogens");
}


// ---- Essential Aufgabe 5 (19.10.): Zielversatz am Graph-Ende. Die Zielhaltungen sind jetzt Montagen im Kanal UpperBody; der Kanal liegt im Graphen
// hinter dem alten Zielversatz und überschreibt ihn (Prüfung neigung: Bogen folgt der Kamera-Neigung um 0°). Darum: alte Additiv-Knoten auf
// Alpha 0 (Getter AshAOAlt = 0), neuer ApplyMeshSpaceAdditive vor der Ausgabe mit Draw/Aim-Zielversatz (gespannt/zielend, stehend/geduckt), Alpha = AshZielAlpha.
if (STEPS.includes("ao_ende")) {
  const A = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur.ABP_AshFigur";
  const graph = { refPath: `${A}:AnimGraph` };
  await ensureVars(A, [["AshZielAlpha", "float"], ["AshAOAlt", "float"], ["AshBogenNachladen", "bool"]]);   // Nachladen: AC_AshBogen BgSehneHand setzt es (Zustand 6)
  await compile(A, false);
  const mk = async (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
  const verbinde = async (a, an, b, bn) => {
    const ai = await info(a), bi = await info(b);
    await call("connect_pins", { output_pin: pin(a, "out", an == null ? 0 : idx(ai.output_pins, [an])), input_pin: pin(b, "in", idx(bi.input_pins, [bn])) });
  };
  const getter = async (v, x, y) => mk(`Variables|Default|Get${v}`, x, y);
  const genau = async (titel) => {
    const out = [];
    for (const n of await call("find_nodes", { graph, title: titel })) {
      let t = "";
      try { t = (await info(n)).type_id ?? ""; } catch { continue; }
      if (t.includes(`'${titel}'`)) out.push(n);
    }
    return out;
  };
  if ((await call("find_nodes", { graph, title: "AshZielAlpha" })).length) console.log("ASH-BG ao_ende: schon da");
  else {
    // 1) alte Additiv-Knoten (hinter den Draw/Aim-Weichen) stilllegen: Alpha <- AshAOAlt (0)
    for (const h of ["St", "Cr"]) {
      const draw = (await genau(`AO_AshEssential_Draw_${h}`))[0];
      // Draw-Spieler -> Weiche gespannt -> (Weiche geduckt) -> Additiv-Knoten mit Alpha-Pin: den Ausgängen folgen
      let add = (await info(draw)).output_pins[0].connected_pins[0].node, ai = await info(add);
      for (let k = 0; k < 4 && !ai.input_pins.some(p => p.name === "Alpha"); k++) { add = ai.output_pins[0].connected_pins[0].node; ai = await info(add); }
      const k = idx(ai.input_pins, ["Alpha"]);
      for (const c of ai.input_pins[k].connected_pins ?? []) await call("break_pins", { output_pin: c, input_pin: pin(add, "in", k) });
      await verbinde(await getter("AshAOAlt", -2500, -3500 + (h === "Cr" ? 300 : 0)), null, add, "Alpha");
      console.log(`ASH-BG ao_ende: alter Zielversatz ${h} stillgelegt (${ai.type_id})`);
    }
    // 2) neu vor der Ausgabe: Root <- ApplyMeshSpaceAdditive(Base = bisherige Kette, Additive = Weiche geduckt(Weiche gespannt(Draw/Aim)), Alpha = AshZielAlpha)
    const root = (await call("find_nodes", { graph, title: "" })).find(n => /AnimGraphNode_Root/.test(n.refPath));
    const quelle = (await info(root)).input_pins[0].connected_pins[0];
    await call("break_pins", { output_pin: quelle, input_pin: pin(root, "in", 0) });
    const add = await mk("Animation|Blends|ApplyMeshSpaceAdditive", 1300, 600);
    await call("connect_pins", { output_pin: quelle, input_pin: pin(add, "in", idx((await info(add)).input_pins, ["Base"])) });
    const wCr = await mk("Animation|Blends|BlendPosesbybool", 1000, 900);
    for (const [h, y] of [["Cr", 1000], ["St", 1250]]) {
      const w = await mk("Animation|Blends|BlendPosesbybool", 700, y);
      const draw = await mk(`Animation|BlendSpaces|BlendspacePlayer'AO_AshEssential_Draw_${h}'`, 400, y - 60);
      const aim = await mk(`Animation|BlendSpaces|BlendspacePlayer'AO_AshEssential_Aim_${h}'`, 400, y + 60);
      for (const n of [draw, aim]) {
        await verbinde(await getter("AshBogenYaw", 150, y - 60), null, n, "X");
        await verbinde(await getter("AshBogenPitch", 150, y), null, n, "Y");
      }
      await verbinde(draw, null, w, "BlendPose_0");
      await verbinde(aim, null, w, "BlendPose_1");
      await verbinde(await getter("AshBogenGespannt", 450, y + 140), null, w, "bActiveValue");
      await verbinde(w, null, wCr, h === "Cr" ? "BlendPose_0" : "BlendPose_1");
    }
    await verbinde(await getter("AshIsCrouching", 750, 1100), null, wCr, "bActiveValue");
    await verbinde(wCr, null, add, "Additive");
    await verbinde(await getter("AshZielAlpha", 1000, 760), null, add, "Alpha");
    await call("connect_pins", { output_pin: pin(add, "out", 0), input_pin: pin(root, "in", 0) });
    console.log("ASH-BG ao_ende: Zielversatz vor der Ausgabe eingebaut");
  }
  // 3) AshZielAlpha jedes Bild: AshBogenUpdate aus der Vorlage (Schritt abp) neu, plus eine Zeile (die gelesene DSL ist nicht rückschreibbar: Cast-Knoten)
  await writeFn(A, "AshBogenUpdate", [], `(fn AshBogenUpdate ()
  (bind js ${schicht})
  ; Sprung: S7even 17.10. voll aus dem Mocap-Paket (AC_AshBogen.BgSprung, Ganzkörper-Montage); Zielen/Sprint-Satz nur am Boden
  (bind luft (Variables|Default|GetIsInAir))
  (Variables|Default|SetAshBogen (== (Class|ABPAshJessSchicht|GetAshHaltung :self js) 4))
  (Variables|Default|SetAshBogenZiel (and (Class|ABPAshJessSchicht|GetShouldAiming :self js) (not luft)))
  ; Bogen-Kapitel Task 4: geduckt sprinten spielt nicht das stehende Bow_Sprint
  (Variables|Default|SetAshBogenSprint (and (and (Class|ABPAshJessSchicht|GetIsSprinting :self js) (not (Variables|Default|GetAshIsCrouching))) (not luft)))
  (bind d (Math|Rotator|Delta(Rotator) (Pawn|GetBaseAimRotation :self (Animation|TryGetPawnOwner)) (Transformation|GetActorRotation :self (Animation|TryGetPawnOwner))))
  (bind (rr pp yy) (Math|Rotator|BreakRotator d))
  (Variables|Default|SetAshBogenPitch (Math|Float|ClampAngle pp -90.0 90.0))
  (Variables|Default|SetAshBogenYaw (Math|Float|ClampAngle yy -90.0 90.0))
  ; Ellbogen-Beugung nur beim Zielen/Spannen, weich ein und aus (Teil 4)
  (Variables|Default|SetAshEllbogenAlpha (Math|Interpolation|FInterpTo (Variables|Default|GetAshEllbogenAlpha) (select (Variables|Default|GetAshBogenZiel) 1.0 0.0) (Utilities|Time|GetWorldDeltaSeconds) 8.0))
  ; Aufgabe 5: Zielversatz am Graph-Ende nur beim Zielen/Spannen (AshBogenZiel) oder gespannt (Schuss-Kombo ohne Zielen: kein Versatz)
  ; S7even 19.10. spät (Video „nach dem Schuss buggt etwas“): beim Nachladen (Zustand 6, rechte Taste noch gehalten) lag der Ziel-Zielversatz auf dem
  ; Release-/Reload-Clip – Brust schwenkte 60° und kippte beim Übergang 190° (check_bogen.py nachladen_diag) -> beim Nachladen Alpha 0
  (Variables|Default|SetAshZielAlpha (Math|Interpolation|FInterpTo (Variables|Default|GetAshZielAlpha) (select (and (or (Variables|Default|GetAshBogenZiel) (Variables|Default|GetAshBogenGespannt)) (not (Variables|Default|GetAshBogenNachladen))) 1.0 0.0) (Utilities|Time|GetWorldDeltaSeconds) 10.0)))`);
  await compile(A, false);
}


// ---- 19.10. abends: nur BgHalten neu (Schleife 0,1 s vor dem Clip-Ende, siehe BGHALTEN) – ohne den ganzen Schritt essential
if (STEPS.includes("halten")) {
  await writeFn(BG, "BgHalten", [], BGHALTEN);
  await compile(BG, false);
  console.log("ASH-BG halten: Halte-Schleife startet 0,25 s vor dem Ende des Spann-Clips (BlendIn 0,25)");
}


// ---- 20.10. (Handtest 5.3, S7even: „er lädt nicht, hat den Pfeil auf einmal in der Hand“): LadenNoetig galt nur nach dem Ziehen des Bogens.
// Ist der Köcher leer geschossen (Nachladen ohne Pfeile endet gesenkt/zielend) und kommen dann Pfeile, zeigte BgPfeilRuhe den Pfeil sofort.
// Jetzt: Bogen in der Hand (gesenkt oder zielend) ohne Pfeile -> LadenNoetig, LadenAb jetzt; der Reload-Clip läuft, sobald Pfeile da sind (BgTick).
const PFEIL_RUHE_LEER = `(fn BgPfeilRuhe ()
  ; Server, jedes Bild: Bogen gesenkt in der Hand (1) -> Pfeil eingelegt, wenn Vorrat und schon geladen (LadenNoetig aus); kein Bogen (0) -> Pfeil weg
  ; 20.10.: ohne Pfeile in der Hand (1 oder 2) -> beim nächsten Vorrat erst laden (LadenNoetig), kein Pfeil „auf einmal“
  (bind z ${V("Zustand")})
  (bind pf (CallFunction|BgPfeilWaehlen))
  (if (and (and (or (== z 1) (== z 2)) (not pf)) (not ${V("LadenNoetig")}))
    (Variables|Default|SetLadenNoetig true)
    (Variables|Default|SetLadenAb ${NOW}))
  (if (== z 1)
    (CallFunction|BgPfeilZeigen :An (and pf (not ${V("LadenNoetig")}))))
  (if (== z 0)
    (CallFunction|BgPfeilZeigen :An false)))`;

if (STEPS.includes("laden_leer")) {
  await writeFn(BG, "BgPfeilRuhe", [], PFEIL_RUHE_LEER);
  await compile(BG, false);
  console.log("ASH-BG laden_leer eingebaut");
}


// ---- 20.10. (Handtest, Befund 2: „beim ersten Ausrüsten zuckt er kurz, dann kommt der Zieh-Clip“): gemessen (check_bogen erstladen_diag) –
// im Bild, in dem AshHaltung 0 -> 4 wird, springt die Bogenhand 70 cm nach hinten-oben (2465 cm/s), der Zieh-Clip ist da erst zu 10–20 % da.
// Die Grundhaltung darunter springt: AshGASP wird mit Haltung 4 falsch, die AshGASP-Weiche wechselt vom GASP-Zweig auf den alten Eingang
// (Paket-ABP -> Haupt-Weiche AshBogen -> Bogen-Zweig). Soll: AshGASP-Weiche blendet 0,2 s (GASP -> Bogen), die Haupt-Weiche schaltet hart (0),
// damit die unsichtbare Paket-Pose nicht für 0,2 s durchscheint.
if (STEPS.includes("bogen_blend")) {
  const A = "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur.ABP_AshFigur";
  const graph = { refPath: `${A}:AnimGraph` };
  const OT = "editor_toolset.toolsets.object.ObjectTools";
  // 20.10. spät: Rückbau auf die Ursprungswerte (AshGASP 0,25 + ResetChildOnActivate aus gasp_abp, Haupt-Weiche 0,35 aus "weichen") – die Umstellung
  // brachte gegen den Sprung nichts (ZiehEin 0 deckt ihn), S7even meldete danach eine andere Handlage beim Zielen
  const SOLL = [[/GetAshGASP$/, 0.25, "ResetChildOnActivate"], [/GetAshBogen$/, 0.35, "Default"]];
  for (const node of await call("find_nodes", { graph, title: "" })) {
    if (!/BlendListByBool/.test(node.refPath)) continue;
    const i = await info(node);
    const sw = i.input_pins.find(p => p.name === "bActiveValue")?.connected_pins?.[0]?.node;
    if (!sw) continue;
    const tid = (await info(sw)).type_id;
    const hit = SOLL.find(([rx]) => rx.test(tid));
    if (!hit) continue;
    const t = hit[1], modus = hit[2];
    const nd = JSON.parse(await call("get_properties", { instance: node, properties: ["Node"] }, OT)).Node;
    console.log(`ASH-BG bogen_blend ${tid.split("|").pop()}: vorher blendTime ${JSON.stringify(nd.blendTime)} Modus ${nd.childUpateMode} -> ${t} ${modus}`);
    for (const b of ["BlendTime_0", "BlendTime_1"]) await call("set_pin_value", { pin: pin(node, "in", idx(i.input_pins, b)), value: t.toFixed(6) });
    Object.assign(nd, { blendTime: [t, t], childUpateMode: modus });
    await call("set_properties", { instance: node, values: JSON.stringify({ Node: nd }) }, OT);
  }
  await compile(A, false);
  console.log("ASH-BG bogen_blend fertig");
}

// Lesehilfe: DSL einer Funktion ausgeben (node Tools/add_bogen.mjs lesen_fn <Blueprint-RefPath>:<Funktion>)
if (STEPS.includes("lesen_fn")) console.log(await call("read_graph_dsl", { graph: { refPath: STEPS[STEPS.indexOf("lesen_fn") + 1] } }));
if (STEPS.includes("lesen_graphs")) console.log((await call("list_graphs", { blueprint: { refPath: STEPS[STEPS.indexOf("lesen_graphs") + 1] } })).map(g => g.refPath.split(":").pop()).join("\n"));
if (STEPS.includes("lesen_uebergaenge")) {
  const bp = STEPS[STEPS.indexOf("lesen_uebergaenge") + 1];
  for (const g of await call("list_graphs", { blueprint: { refPath: bp } })) {
    const n = g.refPath.split(":").pop();
    if (!/Main States\.AnimStateTransitionNode_\d+\.Transition$/.test(n)) continue;
    let d = ""; try { d = await call("read_graph_dsl", { graph: g }); } catch (e) { d = "? " + e.message.slice(0, 120); }
    console.log("==", n, "\n", d);
  }
}
if (STEPS.includes("lesen_uebergaenge2")) {
  const bp = STEPS[STEPS.indexOf("lesen_uebergaenge2") + 1];
  const OT = "editor_toolset.toolsets.object.ObjectTools";
  for (const g of await call("list_graphs", { blueprint: { refPath: bp } })) {
    const n = g.refPath.split(":").pop();
    if (!/Main States\.AnimStateTransitionNode_\d+\.Transition$/.test(n)) continue;
    const out = [];
    for (const nd of await call("find_nodes", { graph: g, title: "" })) {
      let i; try { i = await info(nd); } catch { continue; }
      out.push(`${nd.refPath.split(".").pop()} ${i.type_id ?? ""} [${(i.input_pins ?? []).map(p => p.name + (p.default_value ? "=" + p.default_value : "")).join(",")}]`);
    }
    console.log("==", n.split(".").slice(-2).join("."), "\n  " + out.join("\n  "));
  }
  for (const nd of await call("find_nodes", { graph: { refPath: `${bp}:AnimGraph.AnimGraphNode_StateMachine_0.Main States` }, title: "" })) {
    let p = ""; try { p = JSON.stringify(JSON.parse(await call("get_properties", { instance: nd, properties: ["PreviousState", "NextState", "CrossfadeDuration", "BlendMode", "StateName"] }, OT))).slice(0, 200); } catch (e) { p = "? " + e.message.slice(0, 80); }
    console.log("ST", nd.refPath.split(".").pop(), p);
  }
}


// ---- 20.10. (Handtest 5.1, S7even: „bevor er nachlädt, zeigt er ganz kurz die Schieß-Animation“): das Erstladen hob den Bogen erst mit dem
// ZielAn-Clip (Aim_Begin, 0,23 s) an und ließ dann den Reload-Clip folgen – das Anheben wirkt wie ein Schuss-Ansatz. Jetzt ohne ZielAn: der
// Reload-Clip blendet 0,25 s aus der gesenkten Haltung ein (Zeilen Ash_Bogen_Ess_Nachladen_St/Cr, bogen_leiter.py zeilen_ein).
const TICK_ERSTLADEN2 = TICK_ERSTLADEN.replace(
  `          (CallFunction|BgSpielen :Zeile (select ${GD} ${W("ZielAnCr")} ${W("ZielAnSt")}))
          (Variables|Default|SetSchussZeit (- (+ ${NOW} ${W("ZielAnDauer")}) ${W("NachladenAb")}))`,
  `          ; 20.10.: kein ZielAn mehr davor (Handtest 5.1), der Reload-Clip startet sofort und blendet 0,25 s ein
          (Variables|Default|SetSchussZeit (- ${NOW} ${W("NachladenAb")}))`);
if (STEPS.includes("erstladen2")) {
  if (TICK_ERSTLADEN2 === TICK_ERSTLADEN) throw new Error("erstladen2: Ersetzung griff nicht");
  await writeFn(BG, "BgTick", [], TICK_ERSTLADEN2);
  await compile(BG, false);
  console.log("ASH-BG erstladen2 eingebaut (Erstladen ohne ZielAn)");
}


// ---- 20.10. (Handtest 5.1): Erstladen aus der gesenkten Haltung mit dem Paket-Clip Reload_Hip (beginnt und endet gesenkt, kein Anheben,
// kein Senken danach); aus dem Zielen weiter Reload_Back. Merker LadenHip (nur das Erstladen setzt ihn), Zeilen NachladenHipSt/Cr
// (bogen_setup.py nachladen_hip, danach laufen lassen).
const TICK_ERSTLADEN3 = TICK_ERSTLADEN2.replace(
  `          (Variables|Default|SetLadenNoetig false)
          (Variables|Default|SetZustand 6)`,
  `          (Variables|Default|SetLadenNoetig false)
          (Variables|Default|SetLadenHip (not ziel))
          (Variables|Default|SetZustand 6)`);
if (STEPS.includes("nachladen_hip")) {
  if (TICK_ERSTLADEN3 === TICK_ERSTLADEN2) throw new Error("nachladen_hip: Ersetzung griff nicht");
  await ensureVars(BG, [["NachladenHipSt", ROW, werte], ["NachladenHipCr", ROW, werte], ["LadenHip", "bool"]]);
  await compile(BG, false);
  await writeFn(BG, "BgTick", [], TICK_ERSTLADEN3);
  await writeFn(BG, "BgNachladen", [], `(fn BgNachladen ()
  ; Server, Zustand 6: ab NachladenAb s nach dem Schuss der Nachlade-Clip (Reload_Back; beim Erstladen gesenkt Reload_Hip, LadenHip),
  ; Pfeil nach NachladenPfeilAb s wieder sichtbar, nach NachladenDauer zurück ins Zielen (Ziel-Schleife) oder gesenkt (ZielAus; nach
  ; Reload_Hip nichts, der Clip endet gesenkt). Ohne Pfeile kein Nachladen.
  (bind t (- ${NOW} ${V("SchussZeit")}))
  (bind ziel ${ZIELT})
  (bind gd ${GD})
  (bind hip ${V("LadenHip")})
  (bind pfeil (CallFunction|BgPfeilWaehlen))
  (if (and (and (not ${V("NachladenLaeuft")}) pfeil) (>= t ${W("NachladenAb")}))
    (CallFunction|BgSpielen :Zeile (select hip (select gd ${W("NachladenHipCr")} ${W("NachladenHipSt")}) (select gd ${W("NachladenCr")} ${W("NachladenSt")})))
    (Variables|Default|SetNachladenLaeuft true))
  (if (and (and ${V("NachladenLaeuft")} (not ${V("NachladenPfeil")})) (>= t (+ ${W("NachladenAb")} ${W("NachladenPfeilAb")})))
    (CallFunction|BgPfeilZeigen :An true)
    (Variables|Default|SetNachladenPfeil true))
  (bind ende (select pfeil (+ ${W("NachladenAb")} ${W("NachladenDauer")}) ${W("NachladenAb")}))
  (if (>= t ende)
    (Variables|Default|SetZustand (select ziel 2 1))
    (Variables|Default|SetZielWar ziel)
    (Variables|Default|SetZielLaeuft ziel)
    (Variables|Default|SetNachladenLaeuft false)
    (Variables|Default|SetLadenHip false)
    (if ziel
      (CallFunction|BgSpielen :Zeile (select gd ${W("ZielZeileCr")} ${W("ZielZeileSt")}))
      (else
        (if (not hip)
          (CallFunction|BgSpielen :Zeile (select gd ${W("ZielAusCr")} ${W("ZielAus")})))
        (CallFunction|BgPfeilZeigen :An false)))))`);
  await compile(BG, false);
  console.log("ASH-BG nachladen_hip eingebaut");
}


// ---- 20.10. (Handtest, Befund 1: „zielen und kurz links klicken: kein Schuss, aber der Pfeil ist weg“): BgAbbrechen versteckte den Pfeil immer;
// beim Zielen bleibt er liegen (BgZielWechsel zeigt ihn nur beim Anlegen), gesenkt übernimmt BgPfeilRuhe.
if (STEPS.includes("abbrechen_pfeil")) {
  await writeFn(BG, "BgAbbrechen", [], `(fn BgAbbrechen ()
  ; Spannen ohne Schuss beenden: nichts verbraucht; beim Zielen bleibt der Pfeil eingelegt (20.10.)
  (Variables|Default|SetSpannAnteil 0.0)
  (bind ziel ${ZIELT})
  (Variables|Default|SetZustand (select ziel 2 1))
  (CallFunction|BgPfeilZeigen :An (and ziel (CallFunction|BgPfeilWaehlen)))
  ; ESRPG-Ladezustand nicht hängen lassen (Wechsel aufs Schwert ließ ShouldCharging an)
  (Class|BPCharacterBase|SetShouldCharging :self ${FIG} :ShouldCharging false)
  (CallFunction|BgStopp))`);
  await compile(BG, false);
  console.log("ASH-BG abbrechen_pfeil eingebaut");
}

// ---- 20.10. (Handtest E2, S7even: „Schweif gerne immer beim Schießen“): P_Trail auch am gezielten Pfeil (wie bei der Schuss-Kombo)
if (STEPS.includes("schweif_gezielt")) {
  await writeFn(BG, "BgSchiessen", [], `(fn BgSchiessen ()
  ; Server, gezielter Schuss: Kern + Schuss-Montage (Release A), Rückstoß, Schweif (20.10.), danach Zustand 6 nachladen (BgNachladen)
  (bind ok (CallFunction|BgPfeilWaehlen))
  (if (not ok)
    (CallFunction|BgAbbrechen)
    (return))
  (bind z ${V("Zustand")})
  (bind spann ${V("SpannAnteil")})
  (CallFunction|BgPfeilAbschuss :Spann spann)
  ; 20.10.: SpawnEmitterAttached gab im Blueprint immer None zurück (Python-Aufruf derselben Funktion klappte) -> am Ort erzeugen, dann an den Pfeil heften
  (Variables|Default|SetSchweifBauteil (Effects|SpawnEmitterAtLocation :EmitterTemplate "/Game/Vendor/EssentialBowAndArrow/Demo/Particles/P_Trail.P_Trail" :Location (CallFunction|BgPfeilStart) :bAutoDestroy false))
  (Transformation|AttachComponentToComponent :self ${V("SchweifBauteil")} :Parent (Class|Actor|GetRootComponent :self ${V("LetzterPfeil")}) :LocationRule "SnapToTarget" :RotationRule "SnapToTarget" :ScaleRule "KeepWorld")
  (bind stark (>= spann ${W("StarkAb")}))
  (Class|ACAshKampf|SetAshSchadenFaktor :self (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")}) :AshSchadenFaktor (select stark 1.01 1.0))
  (CallFunction|BgSpielen :Zeile (select (== z 7) ${W("SchnellSchuss")} (select ${GD} ${W("SchussZeileCr")} ${W("SchussZeileSt")})))
  (Class|BPAshPlayerCharacter|AshTrefferStoss :self ${V("AshFigur")} :Faktor (select stark ${W("RuckStark")} ${W("RuckLeicht")}))
  (CallFunction|BgPfeilZeigen :An false)
  (Variables|Default|SetSpannAnteil 0.0)
  (Variables|Default|SetSchussZeit ${NOW})
  (Variables|Default|SetNachladenLaeuft false)
  (Variables|Default|SetNachladenPfeil false)
  (Variables|Default|SetZustand 6))`);
  await compile(BG, false);
  console.log("ASH-BG schweif_gezielt eingebaut");
}


// 20.10.: Melee-Versatz nur B1–B3 (siehe SEHNE_HAND_KOMBO); Wert neu aus der Paket-Geometrie mit S7evens Griff-Lage: bogen_setup.py essential_werte
if (STEPS.includes("melee_b13")) {
  await writeFn(BG, "BgSehneHand", [], SEHNE_HAND_KOMBO);
  await compile(BG, false);
  console.log("ASH-BG melee_b13 eingebaut");
}

// ---- Aufgabe 6 (20.10.): Zustand 7 Schnellschuss ist seit der Schuss-Kombo (Rollen 16–18) unerreichbar – BgSchnellStarten hat keinen Aufrufer mehr,
// die Funktion fällt weg. Die Abfragen (== z 7) in BgTick/BgHalten/BgSpannRechnen/BgSchiessen/BgSehneHand und die Zeilen Ash_Bogen_Ess_Schnell_*
// bleiben als totes Gut stehen (jede Funktion wird beim nächsten Umbau ohne sie neu geschrieben).
if (STEPS.includes("schnell_weg")) {
  if ((await graphNames(BG)).includes("BgSchnellStarten")) {
    await call("remove_function_graph", { blueprint: { refPath: BG }, graph_name: "BgSchnellStarten" });
    await compile(BG, false);
    console.log("ASH-BG schnell_weg: BgSchnellStarten entfernt");
  } else console.log("ASH-BG schnell_weg: schon weg");
}


// ---- 20.10. (E2 „Schweif: hat sich nichts geändert“, check_bogen schweif_mass: kein P_Trail am Pfeil, weder gezielt noch Kombo): der Effekt als
// Pfad-Literal am Knoten kam zur Laufzeit nicht an (Python-Versuch mit geladenem Asset hing sofort). Effekte jetzt als Variablen SchweifFX /
// MuendungFX (Ash|Bogen, Vorgabe setzt bogen_setup.py schweif_fx), Knoten lesen sie.
const PS_C = { class: "/Script/Engine.ParticleSystem" };
if (STEPS.includes("schweif_fx")) {
  await ensureVars(BG, [["SchweifFX", PS_C, werte], ["MuendungFX", PS_C, werte], ["SchweifBauteil", { class: "/Script/Engine.ParticleSystemComponent" }]]);
  await compile(BG, false);
  await writeFn(BG, "BgSchussKombo", [], `(fn BgSchussKombo ()
  ; Server, jedes Bild: läuft eine Schuss-Rolle (AC_AshKampf.Schlag 16..18), zeigt ihr Start den Pfeil; zur Paket-Marke fliegt er
  (bind k (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")}))
  (bind s (Class|ACAshKampf|GetSchlag :self k))
  (if (and (>= s 16) (<= s 18))
    (if (!= s ${V("SchussRolle")})
      (Variables|Default|SetSchussRolle s)
      (Variables|Default|SetSchussGetan false)
      (bind pf (CallFunction|BgPfeilWaehlen))
      (CallFunction|BgPfeilZeigen :An pf))
    (if (and (not ${V("SchussGetan")}) (>= (Class|ACAshKampf|GetSchlagZeit :self k) (Utilities|Array|Get(acopy) ${W("SchussKomboZeiten")} (- s 16))))
      (Variables|Default|SetSchussGetan true)
      (bind ok (CallFunction|BgPfeilWaehlen))
      (if ok
        (CallFunction|BgPfeilAbschuss :Spann ${W("SchussKomboSpann")})
        ; Paket-Abgleich 19.10. abends: Schweif P_Trail des Pakets am Pfeil (BP_Projectile des Pakets trägt ihn fest; hier nur der Kombo-Pfeil, Server-Sicht)
        (Variables|Default|SetSchweifBauteil (Effects|SpawnEmitterAttached :EmitterTemplate ${W("SchweifFX")} :AttachToComponent (Class|Actor|GetRootComponent :self ${V("LetzterPfeil")}) :LocationType "SnapToTarget" :bAutoDestroy false))
        ; 21.10.: P_Trail ist ein AnimTrail-Emitter – ohne BeginTrails (Sockel Trail_01 Spitze / Trail_02 Nocke, wie BP_Projectile des Pakets) geht er sofort wieder aus (0 Teilchen)
        (Effects|Particles|Trails|BeginTrails :self ${V("SchweifBauteil")} :InFirstSocketName "Trail_01" :InSecondSocketName "Trail_02" :InWidthMode "ETrailWidthMode_FromCentre" :InWidth 3.0)
        ; Rückmeldung wie im Paket (S7even 19.10.): Mündungs-Effekt am Pfeilstart (P_ShootingPulse des Pakets) + Kamera-Ruck wie beim starken Schuss
        (Effects|SpawnEmitterAtLocation :EmitterTemplate ${W("MuendungFX")} :Location (CallFunction|BgPfeilStart) :Scale (Math|Vector|MakeVector :X 0.5 :Y 0.5 :Z 0.5))
        (Class|BPAshPlayerCharacter|AshTrefferStoss :self ${V("AshFigur")} :Faktor ${W("RuckStark")}))
      (CallFunction|BgPfeilZeigen :An false))
    (else
      (if (!= ${V("SchussRolle")} 0)
        (Variables|Default|SetSchussRolle 0)
        (CallFunction|BgPfeilZeigen :An false)))))`);
  await writeFn(BG, "BgSchiessen", [], `(fn BgSchiessen ()
  ; Server, gezielter Schuss: Kern + Schuss-Montage (Release A), Rückstoß, Schweif (20.10.), danach Zustand 6 nachladen (BgNachladen)
  (bind ok (CallFunction|BgPfeilWaehlen))
  (if (not ok)
    (CallFunction|BgAbbrechen)
    (return))
  (bind z ${V("Zustand")})
  (bind spann ${V("SpannAnteil")})
  (CallFunction|BgPfeilAbschuss :Spann spann)
  ; 20.10.: SpawnEmitterAttached erzeugte im Blueprint kein Bauteil (Python-Aufruf derselben Funktion klappte) -> am Ort erzeugen, dann an den Pfeil heften
  (Variables|Default|SetSchweifBauteil (Effects|SpawnEmitterAttached :EmitterTemplate ${W("SchweifFX")} :AttachToComponent (Class|Actor|GetRootComponent :self ${V("LetzterPfeil")}) :LocationType "SnapToTarget" :bAutoDestroy false))
        ; 21.10.: P_Trail ist ein AnimTrail-Emitter – ohne BeginTrails (Sockel Trail_01 Spitze / Trail_02 Nocke, wie BP_Projectile des Pakets) geht er sofort wieder aus (0 Teilchen)
        (Effects|Particles|Trails|BeginTrails :self ${V("SchweifBauteil")} :InFirstSocketName "Trail_01" :InSecondSocketName "Trail_02" :InWidthMode "ETrailWidthMode_FromCentre" :InWidth 3.0)
  (bind stark (>= spann ${W("StarkAb")}))
  (Class|ACAshKampf|SetAshSchadenFaktor :self (Class|BPAshPlayerCharacter|GetAshKampf :self ${V("AshFigur")}) :AshSchadenFaktor (select stark 1.01 1.0))
  (CallFunction|BgSpielen :Zeile (select (== z 7) ${W("SchnellSchuss")} (select ${GD} ${W("SchussZeileCr")} ${W("SchussZeileSt")})))
  (Class|BPAshPlayerCharacter|AshTrefferStoss :self ${V("AshFigur")} :Faktor (select stark ${W("RuckStark")} ${W("RuckLeicht")}))
  (CallFunction|BgPfeilZeigen :An false)
  (Variables|Default|SetSpannAnteil 0.0)
  (Variables|Default|SetSchussZeit ${NOW})
  (Variables|Default|SetNachladenLaeuft false)
  (Variables|Default|SetNachladenPfeil false)
  (Variables|Default|SetZustand 6))`);
  await compile(BG, false);
  console.log("ASH-BG schweif_fx eingebaut");
}
if (STEPS.includes("lesen_knoten")) {
  const g = { refPath: STEPS[STEPS.indexOf("lesen_knoten") + 1] }, filt = STEPS[STEPS.indexOf("lesen_knoten") + 2];
  for (const n of await call("find_nodes", { graph: g, title: "" })) {
    let i; try { i = await info(n); } catch { continue; }
    if (!new RegExp(filt).test((i.type_id ?? "") + n.refPath)) continue;
    console.log(n.refPath.split(".").pop(), i.type_id, JSON.stringify(i.input_pins.map(p => [p.name, p.default_value ?? "", (p.connected_pins ?? []).map(c => c.node?.refPath?.split(".").pop() ?? c).join("+")])));
  }
}
if (STEPS.includes("lesen_props")) {   // node Tools/add_bogen.mjs lesen_props <Graph-RefPath> <Titel-Regex> <Prop1,Prop2>
  const k = STEPS.indexOf("lesen_props"); const g = { refPath: STEPS[k + 1] }, rx = new RegExp(STEPS[k + 2]), props = STEPS[k + 3].split(",");
  const OT = "editor_toolset.toolsets.object.ObjectTools";
  for (const n of await call("find_nodes", { graph: g, title: "" })) {
    if (!rx.test(n.refPath)) continue;
    let p = ""; try { p = await call("get_properties", { instance: n, properties: props }, OT); } catch (e) { p = "? " + e.message.slice(0, 100); }
    console.log(n.refPath.split(".").pop(), typeof p === "string" ? p.slice(0, 300) : JSON.stringify(p).slice(0, 300));
  }
}
if (STEPS.includes("lesen_knoten_voll")) {   // node Tools/add_bogen.mjs lesen_knoten_voll <Graph-RefPath> <Titel>
  const k = STEPS.indexOf("lesen_knoten_voll"); const g = { refPath: STEPS[k + 1] };
  for (const n of await call("find_nodes", { graph: g, title: STEPS[k + 2] })) console.log(n.refPath.split(".").pop(), JSON.stringify(await info(n)).slice(0, +(process.env.ASH_VOLL || 1500)));
}

if (STEPS.includes("schweif_an_weg")) {
  // 21.10.: Versuch "Schweif als festes Bauteil + Activate in BeginPlay" zurückgebaut – das Bauteil ging in 0,1 s wieder aus (0 Teilchen)
  const graph = { refPath: `${PF}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (/Event_0$|CallFunction_3$|VariableGet_2$/.test(n.refPath) && !/AshArrowLanded|AshPfeilTreffer|DestroyProjectile/.test(n.title || "")) await call("delete_node", { node: n });
  await compile(PF, false);
}

if (STEPS.includes("pfeil_spur")) {
  // S7even 21.10. abends („zum Test“): rote Linie, wie der Pfeil fliegt – jedes Bild DrawDebugLine vom letzten Ort zum jetzigen, 20 s sichtbar.
  // Aus: BP_AshPfeil → Class Defaults → Ash › Pfeil → Spur abhaken.
  await ensureVars(PF, [["Spur", "bool", { category: "Ash|Pfeil" }], ["SpurOrt", { refPath: "/Script/CoreUObject.Vector" }, { category: "Ash|Pfeil" }]]);
  const graph = { refPath: `${PF}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (/EventTick|EventBeginPlay/.test(n.title || "") || /Event_2$/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (Variables|Ash|Pfeil|SetSpurOrt (Transformation|GetActorLocation)))

(event EventTick (DeltaSeconds)
  (if (Variables|Ash|Pfeil|GetSpur)
    (Rendering|Debug|DrawDebugLine :LineStart (Variables|Ash|Pfeil|GetSpurOrt) :LineEnd (Transformation|GetActorLocation) :LineColor (Utilities|Struct|MakeLinearColor :R 1.0 :G 0.0 :B 0.0 :A 1.0) :Duration 20.0 :Thickness 2.0)
    (Variables|Ash|Pfeil|SetSpurOrt (Transformation|GetActorLocation))))` });
  await compile(PF, false);
}

if (STEPS.includes("ballistik")) {
  await pfeilAbschuss();
  await compile(BG, false);
}

if (STEPS.includes("schwerkraft")) {
  // S7even 21.10. spät („Pfeil-Absenkung etwas früher“): ein Stellknopf AC_AshBogen.PfeilSchwerkraft (Vielfaches von 980 cm/s²);
  // der Pfeil bekommt ihn beim Abschuss als ProjectileGravityScale, SuggestProjectileVelocity rechnet mit derselben Schwerkraft
  await ensureVars(BG, [["PfeilSchwerkraft", "float", { category: "Ash|Bogen" }], ["PfeilFlachBis", "float", { category: "Ash|Bogen" }]]);
  await call("add_function_param", { graph: { refPath: `${PF}:AshAbschiessen` }, param_name: "Schwerkraft", param_type: "float", input_param: true }).catch(e => console.log("ASH-BG Parameter Schwerkraft:", e.message.slice(0, 120)));
  await writeFn(PF, "AshAbschiessen", [["Richtung", { refPath: "/Script/CoreUObject.Vector" }], ["Tempo", "float"], ["Faktor", "float"], ["Schwerkraft", "float"]], `(fn AshAbschiessen (Richtung Tempo Faktor Schwerkraft)
  ; Server, gleich nach dem Spawn (AC_AshBogen.BgPfeilAbschuss): Schaden × Spann × Kraft, Schwerkraft aus AC_AshBogen.PfeilSchwerkraft, Tempo nach Spannung, dann fliegen
  (Variables|Settings|Damage|SetMinDamageMultiplier (* (Variables|Settings|Damage|GetMinDamageMultiplier) Faktor))
  (Variables|Settings|Damage|SetMaxDamageMultiplier (* (Variables|Settings|Damage|GetMaxDamageMultiplier) Faktor))
  (Class|ProjectileMovementComponent|SetProjectileGravityScale :self (Actor|GetComponentByClass :self self :ComponentClass "/Script/Engine.ProjectileMovementComponent") :ProjectileGravityScale Schwerkraft)
  (Projectile|LaunchProjectile :LaunchDirection Richtung :OverrideSpeed true :OverriddenSpeed Tempo))`);
  await compile(PF, false);
  await pfeilAbschuss();
  await compile(BG, false);
}
