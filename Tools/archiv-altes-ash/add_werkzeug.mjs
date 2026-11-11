// Werkzeuge Teil 1 (Plan docs/superpowers/plans/2026-10-15-werkzeuge-beil-hacke-messer.md): Logik von AC_AshWerkzeug + Haken an der Figur.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_werkzeug.mjs <schritt...>   (Editor offen, kein Play; Bauteil anlegen: setup_combat_components.py,
// Zeilen/Werte: werkzeug_setup.py)
// Schritte: bauteil, haken, rueckmeldung, haeuten (Reihenfolge: haeuten vor einem zweiten bauteil-Lauf, sonst fehlt HaeutenTick im Tick).
// DANACH IMMER: ue_remote.py "G:/Game/Tools/werkzeug_setup.py speichern" – der DSL kompiliert nur, speichert nicht (Gesamtprüfung 16.10.)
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
  // Vorschaubild-Figur meldet nach dem Kompilieren der Figur TRASH_AC_AshCameraMode – harmlos (Memory „TRASH CameraMode“)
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
  console.log(`ASH-WZ Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async (bp, strict = true) => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: strict }); console.log(`ASH-WZ ${short(bp)} kompiliert`); };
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

const WZ = "/Game/Ash/Systems/Combat/AC_AshWerkzeug.AC_AshWerkzeug";
const CH = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const DODGE_C = "/Game/Ash/Systems/Combat/AC_AshDodge.AC_AshDodge_C";
const STEPS = process.argv.slice(2);
const werte = { category: "Ash|Werkzeug" }, liste = { container: "ARRAY", category: "Ash|Werkzeug" };
const V = n => `(Variables|Default|Get${n})`;
const FIG = V("Figur"), DG = V("Dodge");
const NOW = "(Utilities|Time|GetGameTimeinSeconds)";
// rollt gerade (wie add_kampf.mjs)
const ROLLT = `(< (- ${NOW} (Class|ACAshDodge|GetLastDodge :self ${DG})) (select (Class|ACAshDodge|GetAktSchritt :self ${DG}) (Class|ACAshDodge|GetSchrittSchlagAb :self ${DG}) (Class|ACAshDodge|GetAktDauer :self ${DG})))`;
const TAG = t => `(GameplayTags|MakeLiteralGameplayTag "(TagName=\\"${t}\\")")`;
const HAT = (item, t) => `(GameplayTags|HasTag :TagContainer (ItemsLibrary|Property|GetItemTags :Item ${item}) :Tag ${TAG(t)} :bExactMatch false)`;

if (STEPS.includes("bauteil")) {
  await ensureVars(WZ, [
    // Zeilen: (Art-1)*4 + Lage; Art 1 Beil, 2 Hacke, 3 Messer; Lage 0 Hoch1, 1 Hoch2, 2 Tief, 3 Geduckt (Werte: werkzeug_setup.py werte)
    ["Zeilen", { refPath: "/Script/Engine.DataTableRowHandle" }, liste], ["HiebAusdauer", "float", werte], ["KomboFenster", "float", werte],
    ["StrahlWeite", "float", werte], ["KnieHoehe", "float", werte],
    ["Letzte", "int"], ["KomboBis", "float"], ["Gespielt", "bool"],
    // Task 4: Halten-Schleife (HaltenZeilen: (Art-1)*3 + 0 Start, 1 Loop, 2 Ende) und Hacken-Haltung
    ["HaltenZeilen", { refPath: "/Script/Engine.DataTableRowHandle" }, liste], ["StartDauer", "float", werte], ["LoopDauer", "float", liste],
    ["HackeHaltezeit", "float", werte], ["HaltungAnim", { class: "/Script/Engine.AnimSequence" }, werte],
    ["Phase", "int"], ["PhaseBis", "float"], ["HaltDauer", "float"], ["HackeHaltung", "bool", { rep: "Replicated" }], ["HackeBis", "float"], ["OptikSpielt", "bool"], ["HackeHand", { class: "/Script/Engine.Actor" }],
    // Halten-Griff (S7even 16.10.): beim Halten Modell des Hand-Gegenstands auf die Halten-Lage (Werte: griff_sockel.py uebernehmen)
    ["GriffMeshes", { class: "/Script/Engine.StaticMesh" }, liste], ["GriffNormal", { refPath: "/Script/CoreUObject.Transform" }, liste],
    ["GriffHalten", { refPath: "/Script/CoreUObject.Transform" }, liste], ["HaltenGriff", "bool", { rep: "Replicated" }], ["HaltenEndBis", "float"],
    ["GriffZustand", "bool"], ["GriffHand", { class: "/Script/Engine.Actor" }],
    // linke Hand am Stiel (S7even 16.10.): Ziel je Modell im Raum von hand_r (0 = keine), Werte griff_sockel.py links/uebernehmen
    ["LinksNormal", { refPath: "/Script/CoreUObject.Vector" }, liste], ["LinksHalten", { refPath: "/Script/CoreUObject.Vector" }, liste],
    ["LinksAlpha", "float"], ["GriffIndex", "int"], ["Gesperrt", "bool"], ["Wartet", "bool"], ["WarteLage", "int"], ["TiefHieb", "bool", { rep: "Replicated" }], ["Schleife", "bool", { rep: "Replicated" }], ["HandBeimStart", { class: "/Script/Engine.Actor" }], ["Art", "int", { rep: "Replicated" }],
    ["Figur", { class: "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player.BP_Character_Player_C" }],
    ["Dodge", { class: DODGE_C }]]);
  await tickLeeren();
  await compile(WZ, false);
  // --neu Name1,Name2: diese Funktionen vorher entfernen (Parameter ändert writeFn nicht; 16.10. ArtVon/Fremd mit falschen Typen angelegt)
  const NEU = process.argv.includes("--neu") ? process.argv[process.argv.indexOf("--neu") + 1].split(",") : [];
  for (const g of NEU) if ((await graphNames(WZ)).includes(g)) await call("remove_function_graph", { blueprint: { refPath: WZ }, graph_name: g });

  await writeFn(WZ, "WzVerbinden", [], `(fn WzVerbinden ()
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))
    (:then
      (Variables|Default|SetFigur ch)
      (bind d (Utilities|Casting|CastToAC_AshDodge :Object (Actor|GetComponentbyClass :self ch :ComponentClass "${DODGE_C}"))
        (:then
          (Variables|Default|SetDodge d))
        (:CastFailed)))
    (:CastFailed)))`);

  await writeFn(WZ, "ArtVon", [["Item", { refPath: "/Game/EasySurvivalRPG/Blueprints/Structures/Items/STR_ItemData.STR_ItemData" }], ["Ergebnis", "int", "out"]], `(fn ArtVon (Item)
  ; 1 Beil, 2 Spitzhacke, 3 Messer (Ash-Tag, Messer tragen heute noch Tool.Stone), sonst 0 = ESRPG wie bisher
  (return (select ${HAT("Item", "Ash.Tool.Knife")} 3
    (select ${HAT("Item", "EasyRPG.Items.Tool.Hatchet")} 1
      (select ${HAT("Item", "EasyRPG.Items.Tool.Pickaxe")} 2 0)))))`);

  await writeFn(WZ, "IstRohstoff", [["Ziel", { class: "/Script/Engine.Actor" }], ["Ergebnis", "bool", "out"]], `(fn IstRohstoff (Ziel)
  ; Baum/Stumpf (BP_Tree_Base) oder Stein/Erz (BP_Mine_Base)
  (bind mine (Utilities|Casting|CastToBP_Mine_Base :Object Ziel)
    (:then
      (return true))
    (:CastFailed
      (bind baum (Utilities|Casting|CastToBP_Tree_Base :Object Ziel)
        (:then
          (return true))
        (:CastFailed
          (return false))))))`);

  await writeFn(WZ, "Lage", [["Ergebnis", "int", "out"]], `(fn Lage ()
  ; geduckt -> 3; sonst Strahl auf Hüft- und Kniehöhe nach vorn: nur unten etwas -> 2 (tief), sonst 0 (hoch/gerade)
  (bind ch ${FIG})
  (bind loc (Transformation|GetActorLocation :self ch))
  (bind vor (* (Transformation|GetActorForwardVector :self ch) (Variables|Ash|Werkzeug|GetStrahlWeite)))
  (bind unten (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (* -1.0 (Variables|Ash|Werkzeug|GetKnieHoehe))))
  (bind (h1 oben) (Collision|LineTraceByChannel :Start loc :End (+ loc vor) :ActorsToIgnore (Utilities|Array|MakeArray ch)))
  (bind (h2 knie) (Collision|LineTraceByChannel :Start (+ loc unten) :End (+ (+ loc unten) vor) :ActorsToIgnore (Utilities|Array|MakeArray ch)))
  ; S7even 16.10. Handtest: „wenn ich nach unten gucke schlägt er nur normal“ -> auch Blick > 20° nach unten = tief (Nick 0..360, unten = 180..340)
  ; Handtest 16.10.: „geht nicht, wenn ich direkt auf dem Stumpf/Stein stehe“ – die Strahlen nach vorn starten dann im Rohstoff ->
  ; zusätzlich senkrecht nach unten: unter der Figur und 40 cm davor (dort nur, wenn es nicht dasselbe ist wie auf Hüfthöhe)
  (bind tiefer (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z -150.0))
  (bind vorne (+ loc (* (Transformation|GetActorForwardVector :self ch) 40.0)))
  (bind (h3 t3) (Collision|LineTraceByChannel :Start vorne :End (+ vorne tiefer) :ActorsToIgnore (Utilities|Array|MakeArray ch)))
  (bind (h4 t4) (Collision|LineTraceByChannel :Start loc :End (+ loc tiefer) :ActorsToIgnore (Utilities|Array|MakeArray ch)))
  (bind (b1 o1 tt1 d1 l1 i1 n1 in1 p1 a1 c1 hb1 bo1 it1 e1 f1 s1 en1) (Collision|BreakHitResult h1))
  (bind (b3 o3 tt3 d3 l3 i3 n3 in3 p3 a3 c3 hb3 bo3 it3 e3 f3 s3 en3) (Collision|BreakHitResult h3))
  (bind (b4 o4 tt4 d4 l4 i4 n4 in4 p4 a4 c4 hb4 bo4 it4 e4 f4 s4 en4) (Collision|BreakHitResult h4))
  (bind drauf (or (and t4 (CallFunction|IstRohstoff :Ziel a4))
                  (and (and t3 (CallFunction|IstRohstoff :Ziel a3)) (or (not oben) (!= a3 a1)))))
  (bind nick (.pitch (Pawn|GetControlRotation :self ch)))
  (bind runter (and (> nick 180.0) (< nick 340.0)))
  (return (select (Movement|IsCrouching :self (Class|Character|GetCharacterMovement :self ch)) 3
    (select (or (or (and knie (not oben)) runter) drauf) 2 0))))`);

  await writeFn(WZ, "HaltenSpiel", [["K", "int"]], `(fn HaltenSpiel (K)
  (bind ch ${FIG})
  (bind (found playdata) (Interactions|Base|FindInteractionPlayData :self ch :InteractionHandle (Utilities|Array|Get(acopy) (Variables|Ash|Werkzeug|GetHaltenZeilen) (+ (* (- ${V("Art")} 1) 3) K))))
  (bind (montage anim) (Utilities|Struct|BreakSTRInteractionPlayData playdata))
  (Interactions|Base|TryPlayMontageorAnimation :self ch :MontagePlayData montage :AnimationPlayData anim)
  ; Halten-Griff bleibt bis zum Ende der End-Animation (Beil Wood-Chopping_End 0,83 s, Hacke Mining_Idle)
  (if (== K 2)
    (Variables|Default|SetHaltenEndBis (+ ${NOW} 0.9))))`);

  await writeFn(WZ, "HaltenStarten", [], `(fn HaltenStarten ()
  ; Beil: Zugreifen (Start), dann Schleife; Hacke: gleich Schleife. Hand-Objekt merken (Wechsel beendet die Schleife)
  (Variables|Default|SetHandBeimStart (Class|BPCharacterPlayer|GetUsableItemActor :self ${FIG}))
  (if (== ${V("Art")} 1)
    (CallFunction|HaltenSpiel :K 0)
    (Variables|Default|SetPhase 1)
    (Variables|Default|SetPhaseBis (+ ${NOW} (Variables|Ash|Werkzeug|GetStartDauer)))
    (else
      (CallFunction|HaltenSpiel :K 1)
      (Variables|Default|SetPhase 2))))`);

  // WerkzeugTick ruft HiebSpielen – beim ersten Lauf vorher leer anlegen (wird unten richtig geschrieben)
  if (!(await graphNames(WZ)).includes("HiebSpielen")) await writeFn(WZ, "HiebSpielen", [["Werkzeug", "int"], ["Roh", "int"]], `(fn HiebSpielen (Werkzeug Roh))`);
  await writeFn(WZ, "WerkzeugTick", [["Dt", "float"]], `(fn WerkzeugTick (Dt)
  ; Server: wie lange die Taste schon gedrückt ist; Schleife führen (Start -> Loop, Ausdauer je Hieb anteilig), Ende bei Loslassen oder
  ; leerer Ausdauer; wurde die Schleife unterbrochen (Wechsel, Ausweichen, Treffer -> Kanal leer) nur zurücksetzen; Hacken-Haltung aus
  (bind ch ${FIG})
  (bind gedrueckt (Class|BPCharacterPlayer|GetShouldContinueMainInteraction :self ch))
  (Variables|Default|SetHaltDauer (select gedrueckt (+ ${V("HaltDauer")} Dt) 0.0))
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ch)))
  (bind aktiv (Animation|Montage|IsSlotActive :self ai :SlotNodeName "StateSlot"))
  ; Hand-Gegenstand gewechselt (Schnellleiste) -> Schleife wie beim Loslassen beenden; Vergleich über das Hand-Objekt (UsableItemActor),
  ; der gewählte Schnellleisten-Platz war im Tick nicht verlässlich (16.10.: meldete dauernd „gewechselt“)
  (bind gewechselt (!= (Class|BPCharacterPlayer|GetUsableItemActor :self ch) ${V("HandBeimStart")}))
  ; 16.10. Messung: solange das Zugreifen (Start) läuft, nimmt ESRPG die Schleife nicht an (Start blieb stehen und begann neu) ->
  ; Schleife erst, wenn das Zugreifen vorbei ist (Kanal frei); Phase 1 endet nicht am leeren Kanal
  (if (> ${V("Phase")} 0)
    (if (and (== ${V("Phase")} 1) (not aktiv))
      (if (or (or (not gedrueckt) gewechselt) (< (Class|BPCharacterBase|GetEnergy :self ch) (Variables|Ash|Werkzeug|GetHiebAusdauer)))
        (Variables|Default|SetPhase 0)
        (else
          (CallFunction|HaltenSpiel :K 1)
          (Variables|Default|SetPhase 2)))
      (elif (not aktiv)
        (Variables|Default|SetPhase 0)
        (elif (or (or (not gedrueckt) gewechselt) (< (Class|BPCharacterBase|GetEnergy :self ch) (Variables|Ash|Werkzeug|GetHiebAusdauer)))
          (CallFunction|HaltenSpiel :K 2)
          (Variables|Default|SetPhase 0)
          (elif (== ${V("Phase")} 2)
            (State|ChangeEnergy :self ch :Value (/ (* -1.0 (* (Variables|Ash|Werkzeug|GetHiebAusdauer) Dt)) (Utilities|Array|Get(acopy) (Variables|Ash|Werkzeug|GetLoopDauer) (- ${V("Art")} 1))) :Percent false))))))
  (if (and ${V("Wartet")} (== ${V("Phase")} 0))
    (if (not gedrueckt)
      (Variables|Default|SetWartet false)
      (CallFunction|HiebSpielen :Werkzeug ${V("Art")} :Roh ${V("WarteLage")})
      (elif (> ${V("HaltDauer")} 0.3)
        (Variables|Default|SetWartet false)
        (Variables|Default|SetTiefHieb (== ${V("WarteLage")} 2))
        (CallFunction|HaltenStarten))))
  (Variables|Default|SetHaltenGriff (or (> ${V("Phase")} 0) (< ${NOW} ${V("HaltenEndBis")})))
  (Variables|Default|SetSchleife (> ${V("Phase")} 0))
  ; S7even 16.10.: nach dem Loslassen glitt die Figur, solange die End-Animation lief -> sobald gelaufen wird, End-Animation abbrechen
  (if (and (and (== ${V("Phase")} 0) (< ${NOW} ${V("HaltenEndBis")}))
           (and aktiv (> (Math|Vector|VectorLength (Pawn|Components|CharacterMovement|GetCurrentAcceleration :self (Class|Character|GetCharacterMovement :self ch))) 1.0)))
    (Variables|Default|SetHaltenEndBis 0.0)
    (CallFunction|WzAbbruch))
  ; Gesamtprüfung Befund 5: auch beim Wechsel des Hand-Gegenstands (sonst Zweihand-Spitzhacke über Schwert/Bogen)
  (if (and ${V("HackeHaltung")} (or (or (> ${NOW} ${V("HackeBis")}) (!= (Class|BPCharacterPlayer|GetUsableItemActor :self ch) ${V("HackeHand")}))
                                    (and (not aktiv) (> (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self ch)) 50.0))))
    ; Loslaufen zählt nur ohne laufenden Hieb (die Hieb-Animationen haben einen Wurzelschritt, 16.10.)
    (Variables|Default|SetHackeHaltung false)))`);

  await writeFn(WZ, "GriffOptik", [], `(fn GriffOptik ()
  ; jeder Rechner: Hand-Gegenstand wechselt oder Halten beginnt/endet -> AshMesh des Hand-Gegenstands auf Halten- bzw. normale Lage
  (bind hand (Class|BPCharacterPlayer|GetUsableItemActor :self ${FIG}))
  (if (or (!= hand ${V("GriffHand")}) (!= ${V("HaltenGriff")} ${V("GriffZustand")}))
    (Variables|Default|SetGriffHand hand)
    (Variables|Default|SetGriffZustand ${V("HaltenGriff")})
    (Variables|Default|SetGriffIndex -1)
    (for c (Actor|GetComponentsbyClass :self hand :ComponentClass "/Script/Engine.StaticMeshComponent")
      (bind sm (Utilities|Casting|CastToStaticMeshComponent :Object c)
        (:then
          (bind i (Utilities|Array|FindItem (Variables|Ash|Werkzeug|GetGriffMeshes) (Class|StaticMeshComponent|GetStaticMesh :self sm)))
          (if (>= i 0)
            (Variables|Default|SetGriffIndex i)
            (Transformation|SetRelativeTransform :self sm :NewTransform (select ${V("HaltenGriff")} (Utilities|Array|Get(acopy) (Variables|Ash|Werkzeug|GetGriffHalten) i) (Utilities|Array|Get(acopy) (Variables|Ash|Werkzeug|GetGriffNormal) i)))))
        (:CastFailed)))))`);

  await writeFn(WZ, "LinksOptik", [["Dt", "float"]], `(fn LinksOptik (Dt)
  ; jeder Rechner: linke Hand an den Stiel (ABP_AshFigur Two Bone IK hand_l, Ziel im Raum von hand_r = aktuelles Bild) – Spitzhacke in der
  ; Zweihand-Haltung (Hiebe + Halte-Pose) und beim Halten (Beil/Hacke); Ziel 0 = keine linke Hand (Beil einhändig); weich ein/aus (~0,15 s)
  (bind i ${V("GriffIndex")})
  (bind k (select (>= i 0) i 0))
  (bind ziel (select ${V("HaltenGriff")} (Utilities|Array|Get(acopy) (Variables|Ash|Werkzeug|GetLinksHalten) k) (Utilities|Array|Get(acopy) (Variables|Ash|Werkzeug|GetLinksNormal) k)))
  ; S7even 16.10.: bei den Spitzhacken-Hieben klebte die linke Hand am Stiel -> dort führt die Animation (Hieb = Kanal StateSlot aktiv),
  ; nur Halte-Pose und Halten-Schleifen ziehen die Hand an den Stiel
  (bind hieb (Animation|Montage|IsSlotActive :self (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})) :SlotNodeName "StateSlot"))
  (bind will (and (>= i 0) (and (> (Math|Vector|VectorLength ziel) 0.1) (or ${V("HaltenGriff")} (and ${V("HackeHaltung")} (not hieb))))))
  (Variables|Default|SetLinksAlpha (Math|Float|Clamp(Float) (+ ${V("LinksAlpha")} (* Dt (select will 7.0 -7.0))) 0.0 1.0))
  (bind abp (Utilities|Casting|CastToABP_AshFigur :Object (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG}))))
  (Class|ABPAshFigur|SetAshLinksZiel :self abp :AshLinksZiel ziel)
  (Class|ABPAshFigur|SetAshLinksAlpha :self abp :AshLinksAlpha ${V("LinksAlpha")}))`);

  await writeFn(WZ, "SperreOptik", [], `(fn SperreOptik ()
  ; S7even 16.10.: in der Halten-Schleife (Beil/Hacke; nicht mehr im Ende – war zu lang gesperrt) keine Bewegung, wie beim Auffüllen am Wasser -> auf dem eigenen Rechner
  ; Lauf-Eingabe aus (wie add_dodge: Set/ResetIgnoreMoveInput) und Drehung gesperrt (ESRPG IsBlockRotation)
  (bind ch ${FIG})
  ; Handtest 16.10.: „beim Schleichen und Schlagen in der Bewegung rutscht er über den Boden“ -> auch während eines Werkzeug-Hiebs
  ; (Kanal StateSlot, Beil/Spitzhacke/Messer in der Hand) keine Lauf-Eingabe; Ausweichen bricht den Hieb trotzdem ab (add_dodge WZHAND)
  (bind name (Utilities|GetObjectName (Class|BPCharacterPlayer|GetUsableItemActor :self ch)))
  (bind wzhand (or (or (Utilities|String|Contains name "Hatchet") (Utilities|String|Contains name "Pickaxe")) (Utilities|String|Contains name "Knife")))
  (bind hieb (and wzhand (Animation|Montage|IsSlotActive :self (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ch)) :SlotNodeName "StateSlot")))
  (bind will (and (or ${V("Schleife")} hieb) (Pawn|IsLocallyControlled :self ch)))
  (if (!= will ${V("Gesperrt")})
    (Variables|Default|SetGesperrt will)
    (Class|BPCharacterBase|SetIsBlockRotation :self ch :IsBlockRotation will)
    (if will
      (Input|SetIgnoreMoveInput :self (Pawn|GetController :self ch) :bNewMoveInput true)
      (else
        (Input|ResetIgnoreMoveInput :self (Pawn|GetController :self ch))))))`);

  await writeFn(WZ, "HaltungOptik", [], `(fn HaltungOptik ()
  ; jeder Rechner: Zweihand-Haltung der Spitzhacke als Oberkörper-Schleife (Kanal UpperBody), solange kein Hieb läuft
  (bind ch ${FIG})
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ch)))
  (bind will (and ${V("HackeHaltung")} (not (Animation|Montage|IsSlotActive :self ai :SlotNodeName "StateSlot"))))
  (if (and will (not (Animation|Montage|IsSlotActive :self ai :SlotNodeName "UpperBody")))
    (Animation|Montage|PlaySlotAnimationasDynamicMontage :self ai :Asset (Variables|Ash|Werkzeug|GetHaltungAnim) :SlotNodeName "UpperBody" :BlendInTime 0.2 :BlendOutTime 0.25 :InPlayRate 1.0 :LoopCount 10000 :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt 0.0)
    (elif (and (not will) ${V("OptikSpielt")})
      (Animation|Montage|StopSlotAnimation :self ai :InBlendOutTime 0.25 :SlotNodeName "UpperBody")))
  (Variables|Default|SetOptikSpielt will))`);

  await writeFn(WZ, "Hieb", [["Werkzeug", "int"], ["Erledigt", "bool", "out"]], `(fn Hieb (Werkzeug)
  ; Server (aus TryToolInteraction der Figur): Werkzeug-Art > 0 -> immer erledigt (ESRPG spielt dann keine Jess-Animation);
  ; Hieb nur, wenn die Figur lebt, nicht schwimmt, nicht rollt und ESRPG eine Interaktion zulässt
  (Variables|Default|SetArt Werkzeug)
  (Variables|Default|SetGespielt false)
  (bind ch ${FIG})
  (bind cm (Class|Character|GetCharacterMovement :self ch))
  ; Gesamtprüfung Befund 2: auch genug Ausdauer und nicht im Fallen (sonst endlos hacken bei Ausdauer 0, ESRPG-Bedingungen werden umgangen)
  (bind ok (and (and (and (Class|BPCharacterBase|GetIsAlive :self ch) (not (Movement|IsSwimming :self cm)))
                     (and (>= (Class|BPCharacterBase|GetEnergy :self ch) (Variables|Ash|Werkzeug|GetHiebAusdauer)) (not (Movement|IsFalling :self cm))))
                (and (not ${ROLLT}) (Interactions|Base|IsCanInteract :self ch))))
  (if ok
    ; Schleife läuft (auch das Zugreifen ohne ESRPG-Zustandsmarke): ESRPGs Halten-Aufruf nicht als Einzelhieb dazwischen
    (if (> ${V("Phase")} 0)
      (return true))
    (bind roh (CallFunction|Lage))
    ; Task 4: Taste schon länger gedrückt (ESRPG ruft beim Halten alle 0,25 s neu) -> Schleife statt Einzelhieb (Beil/Hacke, hoch wie
    ; tief – S7even: „beide können auch als Loop ausgeführt werden“; geduckt nicht, dafür gibt es keine Schleife)
    (if (and (and (> ${V("HaltDauer")} 0.3) (== ${V("Phase")} 0)) (and (or (== Werkzeug 1) (== Werkzeug 2)) (!= roh 3)))
      (Variables|Default|SetWartet false)
      (Variables|Default|SetTiefHieb (== roh 2))
      (CallFunction|HaltenStarten)
      (Variables|Default|SetGespielt true)
      (return true))
    ; S7even 16.10. Handtest: „beim Klicken soll Schlag kommen, gedrückt halten Loop“ (vorher erst ein Hieb, dann die Schleife) ->
    ; Beil/Hacke stehend erst entscheiden: WerkzeugTick spielt beim Loslassen den Hieb, nach 0,3 s Halten die Schleife
    (if (and (or (== Werkzeug 1) (== Werkzeug 2)) (!= roh 3))
      (Variables|Default|SetWartet true)
      (Variables|Default|SetWarteLage roh)
      (Variables|Default|SetGespielt true)
      (return true))
    (CallFunction|HiebSpielen :Werkzeug Werkzeug :Roh roh))
  (return true))`);

  await writeFn(WZ, "HiebSpielen", [["Werkzeug", "int"], ["Roh", "int"]], `(fn HiebSpielen (Werkzeug Roh)
  ; Server: Einzelhieb spielen (aus Hieb sofort für Messer/geduckt, aus WerkzeugTick beim Loslassen für Beil/Hacke)
  (bind ch ${FIG})
  (bind roh Roh)

    ; Kombo: gerade Hiebe im Kombo-Fenster abwechselnd Hoch1/Hoch2; Messer sticht immer gleich (Hoch1)
    (bind lage (select (== Werkzeug 3) (select (== roh 3) 3 0)
      (select (and (== roh 0) (and (< ${NOW} ${V("KomboBis")}) (== ${V("Letzte")} 0))) 1 roh)))
    ; tiefer Hieb: Treffer-Kasten nach unten (BP_AshPlayerCharacter.AshTiefTreffer, eigener Rechner liest den replizierten Wert)
    (Variables|Default|SetTiefHieb (== lage 2))
    (bind (found playdata) (Interactions|Base|FindInteractionPlayData :self ch :InteractionHandle (Utilities|Array|Get(acopy) (Variables|Ash|Werkzeug|GetZeilen) (+ (* (- Werkzeug 1) 4) lage))))
    (bind (montage anim) (Utilities|Struct|BreakSTRInteractionPlayData playdata))
    (bind played (Interactions|Base|TryPlayMontageorAnimation :self ch :MontagePlayData montage :AnimationPlayData anim))
    (Variables|Default|SetGespielt played)
    (if played
      (Variables|Default|SetLetzte lage)
      (Variables|Default|SetKomboBis (+ ${NOW} (Variables|Ash|Werkzeug|GetKomboFenster)))
      (State|ChangeEnergy :self ch :Value (* -1.0 (Variables|Ash|Werkzeug|GetHiebAusdauer)) :Percent false)
      ; Task 4: Spitzhacke behält danach die Zweihand-Haltung (S7even 15.10.)
      (if (== Werkzeug 2)
        (Variables|Default|SetHackeHand (Class|BPCharacterPlayer|GetUsableItemActor :self ch))
        (Variables|Default|SetHackeHaltung true)
        (Variables|Default|SetHackeBis (+ ${NOW} (+ (Variables|Ash|Werkzeug|GetHackeHaltezeit) 2.0))))))`);

  await writeFn(WZ, "ZielVorne", [["Ziel", { class: "/Script/Engine.Actor" }, "out"]], `(fn ZielVorne ()
  ; was vor der Figur liegt (Hüft-, sonst Kniestrahl) – ESRPGs Treffer-Daten sind lokal in TraceDealDamage_Server, nicht lesbar
  (bind ch ${FIG})
  (bind loc (Transformation|GetActorLocation :self ch))
  (bind vor (* (Transformation|GetActorForwardVector :self ch) (Variables|Ash|Werkzeug|GetStrahlWeite)))
  (bind unten (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (* -1.0 (Variables|Ash|Werkzeug|GetKnieHoehe))))
  (bind (h1 oben) (Collision|LineTraceByChannel :Start loc :End (+ loc vor) :ActorsToIgnore (Utilities|Array|MakeArray ch)))
  (bind (h2 knie) (Collision|LineTraceByChannel :Start (+ loc unten) :End (+ (+ loc unten) vor) :ActorsToIgnore (Utilities|Array|MakeArray ch)))
  (bind (b1 o1 t1 d1 l1 i1 n1 in1 p1 a1 c1 hb1 bo1 it1 e1 f1 s1 en1) (Collision|BreakHitResult h1))
  (bind (b2 o2 t2 d2 l2 i2 n2 in2 p2 a2 c2 hb2 bo2 it2 e2 f2 s2 en2) (Collision|BreakHitResult h2))
  (return (select oben a1 a2)))`);

  await writeFn(WZ, "Fremd", [["Ziel", { class: "/Script/Engine.Actor" }], ["Ergebnis", "bool", "out"]], `(fn Fremd (Ziel)
  ; Werkzeug auf dem falschen Rohstoff (Beil/Messer am Stein oder Erz, Hacke/Messer am Baum) -> stärker abnutzen
  (bind mine (Utilities|Casting|CastToBP_Mine_Base :Object Ziel)
    (:then
      (return (or (== ${V("Art")} 1) (== ${V("Art")} 3))))
    (:CastFailed
      (bind baum (Utilities|Casting|CastToBP_Tree_Base :Object Ziel)
        (:then
          (return (or (== ${V("Art")} 2) (== ${V("Art")} 3))))
        (:CastFailed
          (return false))))))`);
  await compile(WZ, false);

  const graph = { refPath: `${WZ}:EventGraph` };
  await tickLeeren();
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (Components|SetIsReplicated :ShouldReplicate true)
  (CallFunction|WzVerbinden))

(event EventTick (DeltaSeconds)
  ; 16.10.: „Verbinden“ löste der DSL auf AC_AshKampf auf, IsValid ist ein Makro mit Zweigen (Tick lief nie) -> eigener Name, keine Abfrage
  (CallFunction|HaltungOptik)
  (CallFunction|GriffOptik)
  (CallFunction|LinksOptik :Dt DeltaSeconds)
  (CallFunction|SperreOptik)
  (if (Networking|HasAuthority :self (Components|GetOwner))
    (CallFunction|WerkzeugTick :Dt DeltaSeconds)${(await graphNames(WZ)).includes("HaeutenTick") ? "\n    (CallFunction|HaeutenTick)" : ""}))` });
  if ((await graphNames(WZ)).includes("Verbinden")) await call("remove_function_graph", { blueprint: { refPath: WZ }, graph_name: "Verbinden" });   // alter Name vom 16.10.
  await compile(WZ);
}

// Ereignis-Graph des Bauteils: BeginPlay/Tick werden neu geschrieben, Multicast-Ereignisse (WzFunken, WzMesserAn/Aus, WzAbbruch – per
// ash_rpc.mjs --multicast gesetzt, das kann der DSL nicht) und die von ihnen gerufenen Funktionen bleiben stehen (16.10.: vorher löschte jeder
// bauteil-Lauf auch WzFunken)
async function tickLeeren() {
  const graph = { refPath: `${WZ}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) {
    const t = (await info(n)).type_id ?? "";
    if (!/Wz[A-Z]|FunkenSpielen|MesserAn|MesserAus|AbbruchOptik/.test(t)) await call("delete_node", { node: n });
  }
}

// Override mit Parent:-Knoten (legt add_function_graph selbst an) – davor Haken mit Ausgang Erledigt: wahr -> Parent übersprungen.
// Nur umverdrahten, nie per DSL schreiben (Lehre TryAttack 14.10.).
async function vorschalten(fn, haken) {
  if (!(await graphNames(CH)).includes(fn)) await call("add_function_graph", { blueprint: { refPath: CH }, graph_name: fn });
  const graph = { refPath: `${CH}:${fn}` };
  const nodes = [];
  for (const n of await call("find_nodes", { graph, title: "" })) nodes.push([n, await info(n)]);
  const find = rx => nodes.find(([, i]) => rx.test(i.type_id ?? ""));
  if (nodes.find(([, i]) => (i.type_id ?? "").split("|").pop() === haken)) { console.log(`ASH-WZ ${fn}: ${haken} schon vorgeschaltet`); return; }
  const [entry, ei] = nodes.find(([n]) => /FunctionEntry/.test(n.refPath));
  const [par, pi] = find(new RegExp(`Parent:${fn}`));
  const ret = find(/ReturnNode/);
  const mk = async (type_id, x, y) => { const n = await call("create_node", { graph, type_id, pos: { x, y } }); return [n, await info(n)]; };
  const [hk, hi] = await mk(`CallFunction|${haken}`, 250, -250);
  const [br, bi] = await mk("Utilities|FlowControl|Branch", 550, -250);
  const link = (a, ai, an, b, bi2, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ai.output_pins, an)), input_pin: pin(b, "in", idx(bi2.input_pins, bn)) });
  await call("break_pins", { output_pin: pin(entry, "out", idx(ei.output_pins, ["then"])), input_pin: pin(par, "in", idx(pi.input_pins, ["execute"])) });
  await link(entry, ei, ["then"], hk, hi, ["execute"]);
  await link(hk, hi, ["then"], br, bi, ["execute"]);
  await link(hk, hi, ["Erledigt"], br, bi, ["Condition"]);
  await link(br, bi, ["else"], par, pi, ["execute"]);
  if (ret) {
    const [rn, ri] = ret;
    const parOut = pi.output_pins.find(p => p.name !== "then")?.name;
    const rIn = ri.input_pins.find(p => p.name !== "execute")?.name;
    await link(br, bi, ["then"], rn, ri, ["execute"]);
    if (parOut && rIn) {
      const [or, oi] = await mk("Math|Boolean|ORBoolean", 850, 150);
      await call("break_pins", { output_pin: pin(par, "out", idx(pi.output_pins, [parOut])), input_pin: pin(rn, "in", idx(ri.input_pins, [rIn])) });
      await link(hk, hi, ["Erledigt"], or, oi, ["A"]);
      await link(par, pi, [parOut], or, oi, ["B"]);
      await link(or, oi, ["ReturnValue"], rn, ri, [rIn]);
    }
  }
  console.log(`ASH-WZ ${fn}: ${haken} vorgeschaltet, sonst Parent:${fn}`);
}

if (STEPS.includes("haken")) {
  const WZK = "(Variables|Default|GetAshWerkzeug)";
  await writeFn(CH, "AshWerkzeugHieb", [["Erledigt", "bool", "out"]], `(fn AshWerkzeugHieb ()
  ; vor ESRPGs TryToolInteraction: Beil/Spitzhacke/Messer (nicht kaputt) -> Ash-Hieb, sonst ESRPG wie bisher
  (bind item (Container|Items|GetItem (Variables|State|Interactions|GetInteractionItemContainer) (Variables|State|Interactions|GetInteractionItemSlot)))
  (bind art (Class|ACAshWerkzeug|ArtVon :self ${WZK} :Item item))
  (if (and (> art 0) (ItemsLibrary|State|ItemIsNotBroken :Item item))
    (bind erledigt (Class|ACAshWerkzeug|Hieb :self ${WZK} :Werkzeug art))
    ; falscher Rohstoff vor der Figur (Beil/Messer am Stein, Hacke/Messer am Baum) -> Haltbarkeit ein zweites Mal (S7even 15.10.)
    (if (and (Class|ACAshWerkzeug|GetGespielt :self ${WZK}) (Class|ACAshWerkzeug|Fremd :self ${WZK} :Ziel (Class|ACAshWerkzeug|ZielVorne :self ${WZK})))
      (Interactions|Items|TryToChangeItemDurability :Container (Variables|State|Interactions|GetInteractionItemContainer) :Slot (Variables|State|Interactions|GetInteractionItemSlot)))
    (return erledigt)
    (else
      (return false))))`);
  await compile(CH, false);
  await vorschalten("TryToolInteraction", "AshWerkzeugHieb");
  // CheckToolHitAnimation ist bei ESRPG ein Ereignis (kein Vorschalten möglich): Jess-Treffer-Animation verhindert werkzeug_setup.py werte
  // (ToolHitAnims ohne Beil/Hacke/Stein). Alter Haken AshWerkzeugTreffer vom ersten Lauf 16.10. entfernen.
  if ((await graphNames(CH)).includes("AshWerkzeugTreffer")) await call("remove_function_graph", { blueprint: { refPath: CH }, graph_name: "AshWerkzeugTreffer" });
  await compile(CH, false);
  for (const fn of ["TryToolInteraction"]) console.log(await call("read_graph_dsl", { graph: { refPath: `${CH}:${fn}` } }));
}

// Handtest 16.10. (Befund Ressourcen-Chat): ESRPGs Schlag-Kasten (TraceDealDamage, eigener Rechner: 20 cm hoch, ab Kapselmitte Richtung
// Blickpunkt) trifft liegende Stämme, Stümpfe und flache Steine nur mit Blick steil nach unten. Tiefer Werkzeug-Hieb (AC_AshWerkzeug.TiefHieb)
// -> Kasten ab 50 cm unter der Kapselmitte schräg nach vorn-unten; sonst ESRPG wie bisher.
if (STEPS.includes("werkzeug_trace")) {
  // ESRPGs TraceDealDamage ist ein Ereignis ohne Rückgabe – Vorschalten geht nicht (16.10.), daher eigene Marke AN_AshToolTrace in den
  // Werkzeug-Animationen (werkzeug_setup.py trace_anlegen -> dieser Schritt -> werkzeug_setup.py trace_umstellen)
  await writeFn(CH, "AshWerkzeugTrace", [], `(fn AshWerkzeugTrace ()
  (if (Pawn|IsLocallyControlled)
    (if (Class|ACAshWerkzeug|GetTiefHieb :self (Variables|Default|GetAshWerkzeug))
      (bind start (+ (Transformation|GetActorLocation) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z -50.0)))
      (CallFunction|TraceDealDamage(Server) :TraceStart start :TraceEnd (+ (+ start (* (Transformation|GetActorForwardVector) 1000.0)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z -250.0)))
      (else
        (Interfaces|BPICharacter|Interactions|Combat|TraceDealDamageBPI(Message) :self self)))))`);
  if ((await graphNames(CH)).includes("AshTiefTreffer")) await call("remove_function_graph", { blueprint: { refPath: CH }, graph_name: "AshTiefTreffer" });
  await compile(CH, false);
  const AN = "/Game/Ash/Characters/Animations/Werkzeug/AN_AshToolTrace.AN_AshToolTrace";
  await writeFn(AN, "Received_Notify", [], `(fn Received_Notify (MeshComp Animation EventReference)
  (bind a (Utilities|Casting|CastToBP_AshPlayerCharacter :Object (Components|GetOwner MeshComp))
    (:then
      (Class|BPAshPlayerCharacter|AshWerkzeugTrace :self a)
      (return true))
    (:CastFailed
      (return false))))`);
  await writeFn(AN, "GetNotifyName", [], `(fn GetNotifyName ()
  (return "Ash Tool Trace"))`);
  await compile(AN);
}

// Override einer Wert-Funktion (z. B. GetWoodcuttingDamage) mit Parent:-Knoten: Parent -> Haken(Wert) -> Rückgabe. Nur umverdrahten.
async function dazwischen(fn, haken) {
  if (!(await graphNames(CH)).includes(fn)) await call("add_function_graph", { blueprint: { refPath: CH }, graph_name: fn });
  const graph = { refPath: `${CH}:${fn}` };
  const nodes = [];
  for (const n of await call("find_nodes", { graph, title: "" })) nodes.push([n, await info(n)]);
  if (nodes.find(([, i]) => (i.type_id ?? "").split("|").pop() === haken)) { console.log(`ASH-WZ ${fn}: ${haken} schon dazwischen`); return; }
  const [entry, ei] = nodes.find(([n]) => /FunctionEntry/.test(n.refPath));
  const [par, pi] = nodes.find(([, i]) => new RegExp(`Parent:${fn}`).test(i.type_id ?? ""));
  const [ret, ri] = nodes.find(([, i]) => /ReturnNode/.test(i.type_id ?? ""));
  const pAus = pi.output_pins.find(p => p.name !== "then").name, rEin = ri.input_pins.find(p => p.name !== "execute").name;
  const n = await call("create_node", { graph, type_id: `CallFunction|${haken}`, pos: { x: 300, y: 150 } });
  const ni = await info(n);
  const link = (a, ai, an, b, bi2, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ai.output_pins, [an])), input_pin: pin(b, "in", idx(bi2.input_pins, [bn])) });
  const vonEntry = (ei.output_pins.find(p => p.name === "then").connected_pins ?? [])[0];
  if (vonEntry) await call("break_pins", { output_pin: pin(entry, "out", idx(ei.output_pins, ["then"])), input_pin: vonEntry });
  await call("break_pins", { output_pin: pin(par, "out", idx(pi.output_pins, [pAus])), input_pin: pin(ret, "in", idx(ri.input_pins, [rEin])) });
  await link(entry, ei, "then", n, ni, "execute");
  await link(n, ni, "then", ret, ri, "execute");
  await link(par, pi, pAus, n, ni, "Wert");
  await link(n, ni, "Ergebnis", ret, ri, rEin);
  console.log(`ASH-WZ ${fn}: Parent -> ${haken} -> Rückgabe`);
}

if (STEPS.includes("rueckmeldung")) {
  // Task 5: Kamera-Stoß an Baum/Stein (am Holz-/Erzschaden wie der Faust-Stoß am Grundschaden – ESRPG TraceDealDamage_Server ruft die
  // Werte je getroffenem Rohstoff, nur Server; AshTrefferStoss ist ein Client-Aufruf beim Angreifer). Beil/Messer am Stein/Erz: Funken +
  // Klirren auf jedem Rechner (Ereignis WzFunken = Multicast: node Tools/ash_rpc.mjs /Game/Ash/Systems/Combat/AC_AshWerkzeug WzFunken --multicast).
  // Holz-/Stein-Ton spielt ESRPG schon je Oberfläche (DT_Items Sounds Impact_*), Späne/Splitter: ESRPGs Rohstoff-Effekte (Handtest).
  const VFX = "/Game/Vendor/Realistic_Starter_VFX_Pack_Vol2/Particles";
  const KLIRR = "/Game/Vendor/RealisticSwordSoundEffects/Cues/Sword_Attack/Sword_Attack_";
  await ensureVars(WZ, [["WerkzeugStoss", "float", werte]]);
  await writeFn(WZ, "WzFunkenSpielen", [], `(fn WzFunkenSpielen ()
  ; Trefferpunkt vor der Figur (Hüft-, sonst Kniestrahl), Funken vom Stein weg + zufällig eins von drei Klirr-Geräuschen
  (bind ch ${FIG})
  (bind loc (Transformation|GetActorLocation :self ch))
  (bind vor (* (Transformation|GetActorForwardVector :self ch) (Variables|Ash|Werkzeug|GetStrahlWeite)))
  (bind unten (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z (* -1.0 (Variables|Ash|Werkzeug|GetKnieHoehe))))
  (bind (h1 oben) (Collision|LineTraceByChannel :Start loc :End (+ loc vor) :ActorsToIgnore (Utilities|Array|MakeArray ch)))
  (bind (h2 knie) (Collision|LineTraceByChannel :Start (+ loc unten) :End (+ (+ loc unten) vor) :ActorsToIgnore (Utilities|Array|MakeArray ch)))
  (bind (b1 o1 t1 d1 l1 i1 n1 in1 p1 a1 c1 hb1 bo1 it1 e1 f1 s1 en1) (Collision|BreakHitResult h1))
  (bind (b2 o2 t2 d2 l2 i2 n2 in2 p2 a2 c2 hb2 bo2 it2 e2 f2 s2 en2) (Collision|BreakHitResult h2))
  (bind ort (select oben i1 i2))
  (bind rot (Math|Rotator|MakeRotfromX (* (Transformation|GetActorForwardVector :self ch) -1.0)))
  (bind klirr (Math|Random|RandomIntegerinRange 0 2))
  (Effects|SpawnEmitteratLocation :EmitterTemplate "${VFX}/Sparks/P_Sparks_E.P_Sparks_E" :Location ort :Rotation rot)
  (if (== klirr 0)
    (Audio|PlaySoundatLocation :Sound "${KLIRR}3_Cue.Sword_Attack_3_Cue" :Location ort)
    (elif (== klirr 1)
      (Audio|PlaySoundatLocation :Sound "${KLIRR}7_Cue.Sword_Attack_7_Cue" :Location ort)
      (else
        (Audio|PlaySoundatLocation :Sound "${KLIRR}11_Cue.Sword_Attack_11_Cue" :Location ort)))))`);
  await compile(WZ, false);
  const graph = { refPath: `${WZ}:EventGraph` };
  if (!(await call("find_nodes", { graph, title: "WzFunken" })).filter(n => !/CallFunction/.test(n.refPath)).length) {
    const e = await call("add_event", { blueprint: { refPath: WZ }, event_name: "WzFunken", position: { x: 0, y: 1200 } });
    const f = await call("create_node", { graph, type_id: "CallFunction|WzFunkenSpielen", pos: { x: 400, y: 1200 } });
    const ei2 = await info(e), fi = await info(f);
    await call("connect_pins", { output_pin: pin(e, "out", ei2.output_pins.findIndex(p => p.name === "then")), input_pin: pin(f, "in", fi.input_pins.findIndex(p => p.name === "execute")) });
    console.log("ASH-WZ Ereignis WzFunken angelegt (Multicast: Tools/ash_rpc.mjs … --multicast)");
  }
  await compile(WZ, false);

  const WZK = "(Variables|Default|GetAshWerkzeug)";
  const ART = `(Class|ACAshWerkzeug|ArtVon :self ${WZK} :Item (Container|Items|GetItem (Variables|State|Interactions|GetInteractionItemContainer) (Variables|State|Interactions|GetInteractionItemSlot)))`;
  await writeFn(CH, "AshWerkzeugHolz", [["Wert", "float"], ["Ergebnis", "float", "out"]], `(fn AshWerkzeugHolz (Wert)
  ; je Treffer an einem Baum (Server): Werkzeug in der Hand -> Kamera-Stoß beim Angreifer
  (if (> ${ART} 0)
    (CallFunction|AshTrefferStoss :Faktor (Class|ACAshWerkzeug|GetWerkzeugStoss :self ${WZK})))
  (return Wert))`);
  await writeFn(CH, "AshWerkzeugErz", [["Wert", "float"], ["Ergebnis", "float", "out"]], `(fn AshWerkzeugErz (Wert)
  ; je Treffer an Stein/Erz (Server): Kamera-Stoß; Beil/Messer (falsches Werkzeug) -> Funken + Klirren auf allen Rechnern
  (bind art ${ART})
  (if (> art 0)
    (CallFunction|AshTrefferStoss :Faktor (Class|ACAshWerkzeug|GetWerkzeugStoss :self ${WZK}))
    (if (or (== art 1) (== art 3))
      (Class|ACAshWerkzeug|WzFunken :self ${WZK})))
  (return Wert))`);
  await compile(CH, false);
  await dazwischen("GetWoodcuttingDamage", "AshWerkzeugHolz");
  await dazwischen("GetMiningDamage", "AshWerkzeugErz");
  await compile(CH, false);
  for (const fn of ["GetWoodcuttingDamage", "GetMiningDamage"]) console.log(await call("read_graph_dsl", { graph: { refPath: `${CH}:${fn}` } }));
}

// Messer-Marken (S7even 16.10.): AN_AshKnifeShow / AN_AshKnifeHide (Kopien von ESRPG BP_Notify_PlaySound, Ordner Animations/Werkzeug)
// zeigen/verstecken das Häute-Messer auf jedem Rechner, wo die Animation läuft; S7even zieht sie in AS_BH_(Crouch_)Skinning an die Stelle.
// Platzierung beim ersten Mal + Rest-Variable SoundName weg: setup_haeuten.py messer_marken. Abbruch versteckt weiter über WzAbbruch.
if (STEPS.includes("messer_marken")) {
  for (const [n, an, titel] of [["AN_AshKnifeShow", true, "Knife Show"], ["AN_AshKnifeHide", false, "Knife Hide"]]) {
    const bp = `/Game/Ash/Characters/Animations/Werkzeug/${n}.${n}`;
    await writeFn(bp, "Received_Notify", [], `(fn Received_Notify (MeshComp Animation EventReference)
  (bind a (Utilities|Casting|CastToBP_AshPlayerCharacter :Object (Components|GetOwner MeshComp))
    (:then
      (Class|BPAshPlayerCharacter|AshHaeutenMesserZeigen :self a :An ${an})
      (return true))
    (:CastFailed
      (return false))))`);
    await writeFn(bp, "GetNotifyName", [], `(fn GetNotifyName ()
  (return "${titel}"))`);
    await compile(bp);
  }
}

if (STEPS.includes("haeuten")) {
  // Task 7: Häuten per E. Kadaver (BP_AshCarcass): Messer in Schnellleiste/Inventar -> AC_AshWerkzeug.HaeutenStarten (Server) spielt die
  // Häuten-Zeile (geduckt: Haeuten_Geduckt), Messer-Modell an der rechten Hand auf allen Rechnern (WzMesserAn/Aus, Multicast); HaeutenTick:
  // fertig -> Kadaver.HaeutenFertig (Beute + Fenster), Bewegen/Treffer (Kanal leer) -> WzAbbruch + Kadaver.HaeutenAbbruch (keine Beute).
  // Danach: node Tools/ash_rpc.mjs /Game/Ash/Systems/Combat/AC_AshWerkzeug WzMesserAn|WzMesserAus|WzAbbruch --multicast; setup_haeuten.py werte
  const CA = "/Game/Ash/Items/BP_AshCarcass.BP_AshCarcass";
  const WZ_C = "/Game/Ash/Systems/Combat/AC_AshWerkzeug.AC_AshWerkzeug_C";
  await ensureVars(WZ, [["HaeutenZeilen", { refPath: "/Script/Engine.DataTableRowHandle" }, liste], ["HaeutenDauer", "float", werte],
    ["MesserMesh", { class: "/Script/Engine.StaticMesh" }, werte], ["MesserLage", { refPath: "/Script/CoreUObject.Transform" }, werte],
    ["Kadaver", { class: "/Script/Engine.Actor" }], ["KadaverPC", { class: "/Script/Engine.PlayerController" }], ["HaeutenBis", "float"],
    ["HaeutenLaeuft", "bool", { rep: "Replicated" }]]);
  await ensureVars(CA, [["WirdGehaeutet", "bool"]]);
  await compile(WZ, false);

  // Figur: Messer-Modell zeigen/verstecken (Bauteil AshHaeutenMesser aus setup_haeuten.py bauteil)
  await writeFn(CH, "AshHaeutenMesserZeigen", [["An", "bool"]], `(fn AshHaeutenMesserZeigen (An)
  (bind wk (Variables|Default|GetAshWerkzeug))
  (bind c (Variables|Default|GetAshHaeutenMesser))
  (if An
    (Components|StaticMesh|SetStaticMesh :self c :NewMesh (Class|ACAshWerkzeug|GetMesserMesh :self wk))
    (Transformation|AttachComponentToComponent :self c :Parent (Variables|Character|GetMesh) :SocketName "socket_weapon_r")
    (Transformation|SetRelativeTransform :self c :NewTransform (Class|ACAshWerkzeug|GetMesserLage :self wk)))
  (Rendering|SetVisibility :self c :bNewVisibility An))`);
  await compile(CH, false);

  // Bauteil: Optik-Funktionen (jeder Rechner) – von den Multicast-Ereignissen gerufen
  const ASH = `(Utilities|Casting|CastToBP_AshPlayerCharacter :Object ${FIG})`;
  await writeFn(WZ, "MesserAn", [], `(fn MesserAn ()
  (bind a ${ASH}
    (:then
      (Class|BPAshPlayerCharacter|AshHaeutenMesserZeigen :self a :An true))
    (:CastFailed)))`);
  await writeFn(WZ, "MesserAus", [], `(fn MesserAus ()
  (bind a ${ASH}
    (:then
      (Class|BPAshPlayerCharacter|AshHaeutenMesserZeigen :self a :An false))
    (:CastFailed)))`);
  await writeFn(WZ, "AbbruchOptik", [], `(fn AbbruchOptik ()
  ; Häuten abgebrochen: Animation auf diesem Rechner beenden, Messer weg
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})))
  (Animation|Montage|StopSlotAnimation :self ai :InBlendOutTime 0.2 :SlotNodeName "StateSlot")
  (CallFunction|MesserAus))`);
  await compile(WZ, false);
  const eg = { refPath: `${WZ}:EventGraph` };
  for (const [ev, fn, y] of [["WzMesserAn", "MesserAn", 1600], ["WzMesserAus", "MesserAus", 1800], ["WzAbbruch", "AbbruchOptik", 2000]]) {
    if ((await call("find_nodes", { graph: eg, title: ev })).filter(n => !/CallFunction/.test(n.refPath)).length) continue;
    const e = await call("add_event", { blueprint: { refPath: WZ }, event_name: ev, position: { x: 0, y } });
    const f = await call("create_node", { graph: eg, type_id: `CallFunction|${fn}`, pos: { x: 400, y } });
    const ei2 = await info(e), fi = await info(f);
    await call("connect_pins", { output_pin: pin(e, "out", ei2.output_pins.findIndex(p => p.name === "then")), input_pin: pin(f, "in", fi.input_pins.findIndex(p => p.name === "execute")) });
    console.log(`ASH-WZ Ereignis ${ev} angelegt (Multicast: Tools/ash_rpc.mjs … --multicast)`);
  }
  await compile(WZ, false);

  // Kadaver: Fertig/Abbruch (Server) – vor den Bauteil-Funktionen, die sie rufen. Fertig ruft die alte HandleTryInteract (füllt einmal die
  // ESRPG-Beute und öffnet das Fenster; ihr Öffnen-Knoten lässt sich per DSL nicht neu anlegen), HasRequiredTool heißt jetzt „gehäutet“.
  await ensureVars(CA, [["HaeutenFertigFlag", "bool"]]);
  await compile(CA, false);
  await writeFn(CA, "HaeutenFertig", [["PlayerController", { class: "/Script/Engine.PlayerController" }]], `(fn HaeutenFertig (PlayerController)
  (Variables|Default|SetWirdGehaeutet false)
  (Variables|Default|SetHaeutenFertigFlag true)
  (CallFunction|HandleTryInteract :Release true :PlayerController PlayerController))`);
  await writeFn(CA, "HaeutenAbbruch", [], `(fn HaeutenAbbruch ()
  (Variables|Default|SetWirdGehaeutet false))`);
  await compile(CA, false);

  await writeFn(WZ, "HaeutenStarten", [["Ziel", { class: "/Script/Engine.Actor" }], ["PC", { class: "/Script/Engine.PlayerController" }], ["Ergebnis", "bool", "out"]], `(fn HaeutenStarten (Ziel PC)
  ; Server: lebt, schwimmt nicht, häutet nicht schon -> Häuten-Zeile (geduckt eigene), Messer zeigen
  (bind ch ${FIG})
  (bind cm (Class|Character|GetCharacterMovement :self ch))
  (if (or (or ${V("HaeutenLaeuft")} (Movement|IsSwimming :self cm)) (not (Class|BPCharacterBase|GetIsAlive :self ch)))
    (return false))
  (bind (found playdata) (Interactions|Base|FindInteractionPlayData :self ch :InteractionHandle (Utilities|Array|Get(acopy) (Variables|Ash|Werkzeug|GetHaeutenZeilen) (select (Movement|IsCrouching :self cm) 1 0))))
  (bind (montage anim) (Utilities|Struct|BreakSTRInteractionPlayData playdata))
  (bind played (Interactions|Base|TryPlayMontageorAnimation :self ch :MontagePlayData montage :AnimationPlayData anim))
  (if played
    (Variables|Default|SetKadaver Ziel)
    (Variables|Default|SetKadaverPC PC)
    (Variables|Default|SetHaeutenBis (+ ${NOW} (Variables|Ash|Werkzeug|GetHaeutenDauer)))
    ; Messer zeigen/verstecken jetzt per Marke in der Animation (AN_AshKnifeShow/Hide, S7even 16.10.: „wann es auftaucht und weggeht“)
    (Variables|Default|SetHaeutenLaeuft true))
  (return played))`.replace("(Components|GetOwner|Self)", "self"));

  await writeFn(WZ, "HaeutenTick", [], `(fn HaeutenTick ()
  ; Server: Häuten zu Ende -> Beute; Bewegen (waagerecht > 10 cm/s) oder Kanal leer (Treffer-Reaktion, Ausweichen) -> Abbruch ohne Beute
  (if ${V("HaeutenLaeuft")}
    (bind ch ${FIG})
    (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ch)))
    (bind aktiv (Animation|Montage|IsSlotActive :self ai :SlotNodeName "StateSlot"))
    (if (>= ${NOW} ${V("HaeutenBis")})
      (Variables|Default|SetHaeutenLaeuft false)
      (bind k (Utilities|Casting|CastToBP_AshCarcass :Object ${V("Kadaver")})
        (:then
          (Class|BPAshCarcass|HaeutenFertig :self k :PlayerController ${V("KadaverPC")}))
        (:CastFailed))
      (elif (or (not aktiv) (> (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self ch)) 10.0))
        (Variables|Default|SetHaeutenLaeuft false)
        (CallFunction|WzAbbruch)
        (bind k2 (Utilities|Casting|CastToBP_AshCarcass :Object ${V("Kadaver")})
          (:then
            (Class|BPAshCarcass|HaeutenAbbruch :self k2))
          (:CastFailed))))))`);
  await compile(WZ, false);

  // Kadaver: Messer im Inventar/in der Schnellleiste genügt (S7even M1). E -> AshHaeutenEingabe (vor HandleTryInteract): noch nicht gehäutet
  // + Messer -> Häuten starten (erledigt); sonst alte HandleTryInteract (gehäutet -> Fenster)
  await writeFn(CA, "AshHatMesser", [["PlayerController", { class: "/Script/Engine.PlayerController" }], ["Ergebnis", "bool", "out"]], `(fn AshHatMesser (PlayerController)
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object (Pawn|GetControlledPawn PlayerController))
    (:then
      (for k (Utilities|Map|Keys (Container|Items|GetItemList :self (Class|BPCharacterPlayer|GetInventoryContainer :self ch)))
        (if (Utilities|String|Contains :SearchIn (Utilities|String|ToString(Name) k) :Substring "Knife")
          (return true)))
      (for k2 (Utilities|Map|Keys (Container|Items|GetItemList :self (Class|BPCharacterPlayer|GetHotbarContainer :self ch)))
        (if (Utilities|String|Contains :SearchIn (Utilities|String|ToString(Name) k2) :Substring "Knife")
          (return true)))
      (return false))
    (:CastFailed
      (return false))))`);
  await compile(CA, false);
  await writeFn(CA, "HasRequiredTool", [], `(fn HasRequiredTool (PlayerController)
  ; seit Werkzeuge Task 7: „gehäutet“ – dann füllt/öffnet die alte HandleTryInteract
  (return (or (Variables|Ash|GetLootFilled) (Variables|Default|GetHaeutenFertigFlag))))`);
  await writeFn(CA, "GetInteractionText_BPI", [], `(fn GetInteractionText_BPI (PlayerController)
  (if (or (or (Variables|Ash|GetLootFilled) (Variables|Default|GetHaeutenFertigFlag)) (CallFunction|AshHatMesser :PlayerController PlayerController))
    (return "NSLOCTEXT(\\"Ash\\", \\"Carcass.Butcher\\", \\"Zerlegen\\")")
    (else
      (return "NSLOCTEXT(\\"Ash\\", \\"Carcass.NeedKnife\\", \\"Messer nötig\\")"))))`);
  await writeFn(CA, "AshHaeutenEingabe", [["Release", "bool"], ["PlayerController", { class: "/Script/Engine.PlayerController" }], ["Erledigt", "bool", "out"]], `(fn AshHaeutenEingabe (Release PlayerController)
  (if (and (and Release (not (CallFunction|HasRequiredTool :PlayerController PlayerController))) (and (not (Variables|Default|GetWirdGehaeutet)) (CallFunction|AshHatMesser :PlayerController PlayerController)))
    (bind wk (Utilities|Casting|CastToAC_AshWerkzeug :Object (Actor|GetComponentbyClass :self (Pawn|GetControlledPawn PlayerController) :ComponentClass "${WZ_C}"))
      (:then
        (Variables|Default|SetWirdGehaeutet (Class|ACAshWerkzeug|HaeutenStarten :self wk :Ziel self :PC PlayerController))
        (return true))
      (:CastFailed
        (return true)))
    (else
      (return false))))`);
  await compile(CA, false);
  // Ereignis-Graph: TryInteract_BPI -> AshHaeutenEingabe -> Branch (erledigt: Ende, sonst alte HandleTryInteract) – nur umverdrahten
  {
    const graph = { refPath: `${CA}:EventGraph` };
    const nodes = [];
    for (const n of await call("find_nodes", { graph, title: "" })) nodes.push([n, await info(n)]);
    if (nodes.find(([, i]) => (i.type_id ?? "").split("|").pop() === "AshHaeutenEingabe")) console.log("ASH-WZ Kadaver: AshHaeutenEingabe schon vorgeschaltet");
    else {
      const [ev, evi] = nodes.find(([, i]) => /TryInteract_BPI/.test(i.type_id ?? ""));
      const [hti, htii] = nodes.find(([, i]) => (i.type_id ?? "").split("|").pop() === "HandleTryInteract");
      const mk = async (type_id, x, y) => { const n = await call("create_node", { graph, type_id, pos: { x, y } }); return [n, await info(n)]; };
      const [hk, hki] = await mk("CallFunction|AshHaeutenEingabe", 300, 400);
      const [br, bri] = await mk("Utilities|FlowControl|Branch", 600, 400);
      const link = (a, ai, an, b, bi2, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ai.output_pins, [an])), input_pin: pin(b, "in", idx(bi2.input_pins, [bn])) });
      await call("break_pins", { output_pin: pin(ev, "out", idx(evi.output_pins, ["then"])), input_pin: pin(hti, "in", idx(htii.input_pins, ["execute"])) });
      await link(ev, evi, "then", hk, hki, "execute");
      await link(ev, evi, "Release", hk, hki, "Release");
      await link(ev, evi, "PlayerController", hk, hki, "PlayerController");
      await link(hk, hki, "then", br, bri, "execute");
      await link(hk, hki, "Erledigt", br, bri, "Condition");
      await link(br, bri, "else", hti, htii, "execute");
      console.log("ASH-WZ Kadaver: TryInteract -> AshHaeutenEingabe -> sonst HandleTryInteract");
    }
    await compile(CA, false);
  }
  for (const fn of ["AshHaeutenEingabe", "HaeutenFertig"]) console.log(await call("read_graph_dsl", { graph: { refPath: `${CA}:${fn}` } }));
}
