// Unbewaffneter Kampf (Plan docs/superpowers/plans/2026-10-14-unbewaffneter-kampf.md, Task 2+): AC_AshKampf (Bauteil „AshKampf“
// an BP_AshPlayerCharacter, angelegt mit Tools/setup_combat_components.py AC_AshKampf). Alles läuft auf dem Server: ESRPG ruft
// Links-/Rechtsklick schon auf dem Server auf (ItemMainInteraction -> TryAttack) -> kein eigener Server-Befehl nötig.
//   Rollen 1..10 = L1 L2 L3 L4 H0 H1 H2 H3 Lauf Konter (0 = frei). Klick frei -> Schlag startet; Klick während eines Schlags ->
//   Puffer, startet am Weiter-Fenster (WeiterVon); ohne Puffer endet die Kombo am Schlag-Ende (WeiterBis). Rolle beendet den
//   Schlag; eine zu früh gedrückte Rolle wartet bis zum Abbruch-Punkt (AC_AshDodge.AbbruchAb, Tools/add_dodge.mjs).
// Werte (Zeilen, Fenster, Faktor, Ausdauer je Rolle): Tools/kampf_setup.py werte.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_kampf.mjs <bauteil|eingabe ...> [--only Funktion1,Funktion2]   (Editor offen, kein Play)
// Schritte laufen in der Reihenfolge dieser Datei, nicht der Argumente. Neubau von Null (Review 15.10.): bauteil ruft LandeTick (Schritt
// landen), StimmeTick (stimme) und BlockAus (block) -> erst bauteil block landen stimme, dann bauteil noch einmal; danach eingabe schaden
// haltung drehung drehung2 rueckstoss trefferfx blockbruch standfest blut stimme trefferfx blut (trefferfx schreibt AshTrefferFXSpielen
// neu -> blut danach wiederholen). Server-Ereignisse/Multicasts: Tools/ash_rpc.mjs.
// Bogen und Schwert schreiben einige Funktionen später neu (NaechsteRolle, BlockAn, HaltungTick, ArmWechsel): nach einem Neubau zuletzt
// bogen_schuss, schwert, schwert2 laufen lassen (Schwert Teil 2, 23.10.).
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
  // 14.10.: nach dem Kompilieren der Figur meldet der Vorschaubild-Szene-Darsteller (versteckte Editor-Welt) beim Neu-Instanziieren
  // von AC_AshCameraMode „Attempted to access TRASH_AC_AshCameraMode…“ – harmlos, Kompilieren läuft durch (Status prüft kampf_setup.py speichern)
  const nurTrash = c.split("\n").filter(Boolean).every(z => /Attempted to access TRASH_|Accessed None trying to read .*BP_AshPlayerCharacter/.test(z));
  if (nurTrash && res.json.result?.isError) { console.log(`ASH ${tool}: nur TRASH_AC_AshCameraMode-Meldungen – ignoriert`); return null; }
  if (res.json.result?.isError || res.json.error) throw new Error(`${tool}: ${c}`);
  try { return JSON.parse(c).returnValue; } catch { return c; }
}
const graphNames = async bp => (await call("list_graphs", { blueprint: { refPath: bp } })).map(g => g.refPath.split(":").pop());
const short = bp => bp.split(".").pop();
// --only Name1,Name2: nur diese Funktionen neu schreiben (Ereignis-Graph des Bauteils bleibt dann unberührt) – Review 15.10.
const ONLY = process.argv.includes("--only") ? process.argv[process.argv.indexOf("--only") + 1].split(",") : null;
async function writeFn(bp, name, params, code) {
  if (ONLY && !ONLY.includes(name)) return;
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else {
    await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });   // Rückgabe ist bei TRASH-Meldungen kein Graph
    for (const [pn, pt, dir] of params) await call("add_function_param", { graph, param_name: pn, param_type: pt, input_param: dir !== "out" });
  }
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-KAMPF Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async (bp, strict = true) => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: strict }); console.log(`ASH-KAMPF ${short(bp)} kompiliert`); };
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

const K = "/Game/Ash/Systems/Combat/AC_AshKampf.AC_AshKampf";
const CH = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const DODGE_C = "/Game/Ash/Systems/Combat/AC_AshDodge.AC_AshDodge_C";
const STEPS = process.argv.slice(2);
const werte = { category: "Ash|Kampf" }, liste = { container: "ARRAY", category: "Ash|Kampf" };
const V = n => `(Variables|Default|Get${n})`;
const W = (arr, i) => `(Utilities|Array|Get(acopy) (Variables|Ash|Kampf|Get${arr}) ${i})`;
const FIG = V("Figur"), DG = V("Dodge");
const NOW = "(Utilities|Time|GetGameTimeinSeconds)";
// rollt gerade (Server-Wert LastDodge von AC_AshDodge)
const ROLLT = `(< (- ${NOW} (Class|ACAshDodge|GetLastDodge :self ${DG})) (select (Class|ACAshDodge|GetAktSchritt :self ${DG}) (Class|ACAshDodge|GetSchrittSchlagAb :self ${DG}) (Class|ACAshDodge|GetAktDauer :self ${DG})))`;
// kurz nach (oder in) einer Ausweichbewegung: deren Tempo ist kein Sprint/Laufen (sonst Superman-Punch bzw. Oberkörper-Schlag nach dem
// Schritt – Handtest 15.10.)
const NACH_AUSWEICHEN = `(< (- ${NOW} (Class|ACAshDodge|GetLastDodge :self ${DG})) (+ (Class|ACAshDodge|GetAktDauer :self ${DG}) 0.15))`;
// Dauer der laufenden Rolle; beim Schritt nur bis SchrittSchlagAb – danach darf ein Schlag ihn abbrechen (S7even Handtest 15.10., k1)

// KameraTick läuft jedes Bild auf jedem Rechner (Tick vor dem Server-Zweig) – auch für LandeTick (Schritt „landen“)
const KAMERA_TICK = `(fn KameraTick ()
  ; jeder Rechner: zur Kamera drehen in der Kampfhaltung nur bei Laufeingabe (im Stand dreht DrehTick mit Dreh-Schritten)
  (CallFunction|LandeTick)
  (CallFunction|StimmeTick)
  ; Schwert Teil 2 (23.10.): Block- und Haltungs-Schleife je Waffe (Haltung SWORD = 9CG, sonst Faust) – jeder Rechner, Haltung ist repliziert
  (bind schwert (Utilities|Enum|Equal(Enum) (Class|BPCharacterPlayer|GetStance :self ${FIG}) (Utilities|Enum|BytetoEnumE_Stance 1)))
  (Variables|Ash|Kampf|SetBlockAnim (select schwert (Variables|Ash|Kampf|GetBlockAnimSchwert) (Variables|Ash|Kampf|GetBlockAnimFaust)))
  (Variables|Ash|Kampf|SetHaltungAnim (select schwert (Variables|Ash|Kampf|GetHaltungAnimSchwert) (Variables|Ash|Kampf|GetHaltungAnimFaust)))
  (bind cm (Class|Character|GetCharacterMovement :self ${FIG}))
  (Variables|Default|SetMitKamera (and ${V("Haltung")} (> (Math|Vector|VectorLength (Pawn|Components|CharacterMovement|GetCurrentAcceleration :self cm)) 1.0))))`;

// DrehTick (Schritte bauteil und bogen_drehab)
const DREHTICK = `(fn DrehTick ()
  ; Server: Kampfhaltung, steht (keine Laufeingabe), kein Schlag/Block, kein Dreh-Schritt läuft, Kamera > DrehAb Grad daneben
  (bind ch ${FIG})
  (bind diff (Math|Rotator|NormalizeAxis (- (.yaw (Pawn|GetControlRotation :self (Pawn|GetController :self ch))) (.yaw (Transformation|GetActorRotation :self ch)))))
  (bind weit (Math|Float|Absolute(Float) diff))
  (bind steht (< (Math|Vector|VectorLength (Pawn|Components|CharacterMovement|GetCurrentAcceleration :self (Class|Character|GetCharacterMovement :self ch))) 1.0))
  (Variables|Default|SetDreht (and ${V("Dreht")} (< ${NOW} ${V("DrehBis")})))
  ; Bogen-Kapitel 17.10.: mit Bogen in der Hand (AC_AshBogen.Zustand 1..4) im Stand ebenfalls Dreh-Schritte (Bogen-Animationen);
  ; Laufeingabe bricht einen laufenden Bogen-Dreh-Schritt ab (sonst hält die Wurzel-Drehung bis 1 s fest, Rückfall bewegung 17.10.)
  (bind bk (Utilities|Casting|CastToAC_AshBogen :Object (Actor|GetComponentByClass :self ch :ComponentClass "/Game/Ash/Systems/Combat/AC_AshBogen.AC_AshBogen_C")))
  (bind bz (Class|ACAshBogen|GetZustand :self bk))
  ; Dreh-Schritte nur mit gesenktem Bogen (Zustand 1) – beim Zielen/Spannen dreht AshBogenDrehen direkt zur Kamera; ein laufender
  ; Dreh-Schritt endet, sobald das nicht mehr gilt (Archer 18.10.: auch geduckt, Bow_Crouch_Turn_*)
  (bind gd (Movement|IsCrouching :self (Class|Character|GetCharacterMovement :self ch)))
  (bind bogen (== bz 1))
  (if (and (and (and (>= bz 1) (<= bz 4)) ${V("Dreht")}) (or (not steht) (not bogen)))
    (Class|ACAshBogen|BgDrehStopp :self bk)
    (Variables|Default|SetDreht false))
  ; Archer 18.10. (Entwurf 2026-10-18-bogen-archer-bewegung): im Stand ab DrehAb Grad Dreh-Schritt Bow_Rotate_90/180_L/R bzw. geduckt
  ; Bow_Crouch_Turn_* (BogenDrehZeilen: 0 L90, 1 R90, 2 L180, 3 R180, +4 geduckt); darunter folgt nur der Oberkörper (Zielversatz)
  ; Abschluss-Prüfung 18.10.: nicht während eines Anlauf-/Stopp-Schritts (AC_AshBogen.AsLaeuft) und nicht im Fallen
  (bind amBoden (not (Movement|IsFalling :self (Class|Character|GetCharacterMovement :self ch))))
  ; S7even 19.10. abends: „beim Links-/Rechtsschauen muss der Unterkörper früher mitdrehen“ – eigene Schwelle BogenDrehAb (45°) statt DrehAb (60°)
  (if (and (and (and bogen steht) (and (not ${V("Dreht")}) (> weit (Variables|Ash|Kampf|GetBogenDrehAb)))) (and amBoden (== (Class|ACAshBogen|GetAsLaeuft :self bk) 0)))
    (CallFunction|DrehenBogen :Wahl (+ (select gd 4 0) (select (>= weit 135.0) (select (< diff 0.0) 2 3) (select (< diff 0.0) 0 1)))))
  (if (and (and (and ${V("Haltung")} steht) (and (== ${V("Schlag")} 0) (not ${V("Blockt")}))) (and (not ${V("Dreht")}) (> weit (Variables|Ash|Kampf|GetDrehAb))))
    (CallFunction|Drehen :Wahl (select (>= weit 135.0) 4 (select (>= weit 67.5) (select (< diff 0.0) 2 3) (select (< diff 0.0) 0 1))))))`;

// Starte (Schritte bauteil und schwert3): Schwert-Konter WKonter (25) darf wie der Faust-Konter (10) aus dem Block starten
const STARTE = `(fn Starte (Rolle)
  ; Server: lebt, genug Ausdauer, am Boden, nicht im Wasser, rollt nicht -> Zeile der Rolle spielen (ESRPG, an alle Rechner)
  (bind ch ${FIG})
  (bind cm (Class|Character|GetCharacterMovement :self ch))
  (bind ok (and (and (Class|BPCharacterBase|GetIsAlive :self ch) (>= (Class|BPCharacterBase|GetEnergy :self ch) ${W("Ausdauer", "Rolle")}))
                ; Handtest 15.10. (k1): kurz nach einem Ausweichschritt meldet die Figur „fällt“ (schneller Wurzelweg) – zählt bis 0,3 s danach als Boden
                (and (and (and (not (Movement|IsSwimming :self cm)) (or (not (Movement|IsFalling :self cm)) (< (- ${NOW} (Class|ACAshDodge|GetLastDodge :self ${DG})) (+ (Class|ACAshDodge|GetAktDauer :self ${DG}) 0.3)))) (not ${ROLLT}))
                     (or (not ${V("Blockt")}) (or (== Rolle 10) (== Rolle 25))))))
  (if ok
    ; Handtest 14.10.: im Laufen (ab ObenTempo) leichte Schläge nur Oberkörper – Beine joggen weiter, kein Abbremsen
    (bind laeuft (and (> (Math|Vector|VectorLength (Transformation|GetVelocity :self ch)) (Variables|Ash|Kampf|GetObenTempo)) (not ${NACH_AUSWEICHEN})))
    (bind (found playdata) (Interactions|Base|FindInteractionPlayData :self ch :InteractionHandle (select laeuft ${W("ZeilenOben", "Rolle")} ${W("Zeilen", "Rolle")})))
    (bind (montage anim) (Utilities|Struct|BreakSTRInteractionPlayData playdata))
    (Class|ACAshDodge|SchrittAbbrechen :self ${DG})
    (bind played (Interactions|Base|TryPlayMontageorAnimation :self ch :MontagePlayData montage :AnimationPlayData anim))
    (if played
      (Variables|Default|SetSchlag Rolle)
      (Variables|Default|SetSchlagZeit 0.0)
      ; ein Konter pro Parade
      (Variables|Default|SetKonterBis (select (or (== Rolle 10) (== Rolle 25)) 0.0 ${V("KonterBis")}))
      ; Task 5: ein Schlag startet die Kampfhaltung (der Lauf-Schlag aus dem Sprint nicht)
      ; Bogen-Kapitel: Bogen-Schläge (11..15) starten keine Faust-Kampfhaltung
      (Variables|Default|SetHaltung (or ${V("Haltung")} (and (!= Rolle 9) (< Rolle 11))))
      (Variables|Default|SetAshSchadenFaktor ${W("Faktor", "Rolle")})
      (State|ChangeEnergy :self ch :Value (* -1.0 ${W("Ausdauer", "Rolle")}) :Percent false)
      (Class|ACAshDodge|SetAbbruchAb :self ${DG} :AbbruchAb (+ ${NOW} ${W("Abbruch", "Rolle")}))
      (else
        ; S7even Handtest 15.10. (k1 „immer noch kurze Sperre“): erlaubt, aber ESRPG nimmt die Animation noch nicht an (kurz nach
        ; einem Ausweichschritt) -> merken, KampfTick versucht es jedes Bild neu (höchstens 0,8 s ab dem ersten Versuch)
        (Variables|Default|SetPufferAb (select (== ${V("Puffer")} 0) ${NOW} ${V("PufferAb")}))
        (Variables|Default|SetPuffer Rolle)))))`;

if (STEPS.includes("bauteil")) {
  await ensureVars(K, [
    ["Zeilen", { refPath: "/Script/Engine.DataTableRowHandle" }, liste], ["WeiterVon", "float", liste], ["WeiterBis", "float", liste],
    ["Abbruch", "float", liste], ["Faktor", "float", liste], ["Ausdauer", "float", liste], ["SprintTempo", "float", werte],
    ["Schlag", "int", { rep: "Replicated" }], ["SchlagZeit", "float"], ["Puffer", "int"], ["PufferAb", "float"], ["Naechster", "int"], ["KonterBis", "float"],
    ["AshSchadenFaktor", "float", { rep: "Replicated" }], ["Blockt", "bool", { rep: "Replicated" }], ["BlockWunsch", "bool"],
    ["KonterDauer", "float", werte], ["BogenDrehZeilen", { refPath: "/Script/Engine.DataTableRowHandle" }, liste], ["BogenDrehLaenge", "float", liste], ["ZeilenOben", { refPath: "/Script/Engine.DataTableRowHandle" }, liste], ["ObenTempo", "float", werte], ["BlockAnim", { class: "/Script/Engine.AnimSequence" }, werte], ["OptikSpielt", "int"],
    ["Haltung", "bool", { rep: "Replicated" }], ["HaltungBis", "float"], ["HaltungDauer", "float", werte],
    ["HaltungAnim", { class: "/Script/Engine.AnimSequence" }, werte],
    // Schwert Teil 2 (23.10.): Schleifen je Waffe, KameraTick setzt BlockAnim/HaltungAnim daraus (Werte: Tools/schwert_kampf.py werte)
    ["BlockAnimFaust", { class: "/Script/Engine.AnimSequence" }, werte], ["HaltungAnimFaust", { class: "/Script/Engine.AnimSequence" }, werte],
    ["BlockAnimSchwert", { class: "/Script/Engine.AnimSequence" }, werte], ["HaltungAnimSchwert", { class: "/Script/Engine.AnimSequence" }, werte],
    // Drehen auf der Stelle (S7even 14.10. „turn in place fehlt“): Zeilen 0 L45, 1 R45, 2 L90, 3 R90, 4 180
    ["DrehZeilen", { refPath: "/Script/Engine.DataTableRowHandle" }, liste], ["DrehLaenge", "float", liste], ["DrehAb", "float", werte],
    ["Dreht", "bool"], ["DrehBis", "float"], ["MitKamera", "bool"],
    ["Figur", { class: "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player.BP_Character_Player_C" }],
    ["Dodge", { class: DODGE_C }],
    // Task 4: Ash-Figur für AshSetBlockingMode (ESRPG SetBlockingMode verwechselt der DSL mit BP_Character_Human)
    ["AshFigur", { class: "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter_C" }]]);
  await compile(K, false);

  await writeFn(K, "Verbinden", [], `(fn Verbinden ()
  ; Figur und Ausweich-Bauteil einmal merken (danach reine Abfragen ohne Umwandeln)
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))
    (:then
      (Variables|Default|SetFigur ch)
      (bind d (Utilities|Casting|CastToAC_AshDodge :Object (Actor|GetComponentbyClass :self ch :ComponentClass "${DODGE_C}"))
        (:then
          (Variables|Default|SetDodge d)
          (bind a (Utilities|Casting|CastToBP_AshPlayerCharacter :Object ch)
            (:then
              (Variables|Default|SetAshFigur a))
            (:CastFailed)))
        (:CastFailed)))
    (:CastFailed)))`);

  await writeFn(K, "NaechsteRolle", [["Schwer", "bool"], ["Rolle", "int", "out"]], `(fn NaechsteRolle (Schwer)
  ; frei: Schwer H0, im Sprint Lauf, sonst L1; L1/Lauf -> L2/H1; L2 -> L3/H2; L3 -> L4/H3; danach von vorn; offenes Konter-Fenster -> Konter
  (bind s ${V("Schlag")})
  (bind konter (and (not Schwer) (< ${NOW} ${V("KonterBis")})))
  (bind sprint (and (> (Math|Vector|VectorLength (Transformation|GetVelocity :self ${FIG})) (Variables|Ash|Kampf|GetSprintTempo)) (not ${NACH_AUSWEICHEN})))
  ; Bogen-Kapitel Task 7 (17.10.): Bogen in der Hand -> Bogen-Kombo B1..B5 (Rollen 11..15), schwer/Konter/Lauf gibt es mit Bogen nicht
  (bind bogen (>= (Class|ACAshBogen|GetZustand :self (Utilities|Casting|CastToAC_AshBogen :Object (Actor|GetComponentByClass :self ${FIG} :ComponentClass "/Game/Ash/Systems/Combat/AC_AshBogen.AC_AshBogen_C"))) 1))
  (return (select bogen (select (and (>= s 11) (< s 15)) (+ s 1) 11) (select konter 10
    (select (== s 0) (select Schwer 5 (select sprint 9 1))
      (select (or (== s 1) (== s 9)) (select Schwer 6 2)
        (select (== s 2) (select Schwer 7 3)
          (select (== s 3) (select Schwer 8 4)
            (select Schwer 5 1)))))))))`);

  await writeFn(K, "Ende", [], `(fn Ende ()
  (Variables|Default|SetSchlag 0)
  (Variables|Default|SetPuffer 0)
  (Variables|Default|SetSchlagZeit 0.0)
  (Variables|Default|SetAshSchadenFaktor 1.0)
  (Class|ACAshDodge|SetAbbruchAb :self ${DG} :AbbruchAb 0.0))`);

  await writeFn(K, "Starte", [["Rolle", "int"]], STARTE);

  await writeFn(K, "Eingabe", [["Schwer", "bool"]], `(fn Eingabe (Schwer)
  ; Server: frei -> sofort; sonst merken (Puffer), KampfTick startet ihn am Weiter-Fenster
  (bind r (CallFunction|NaechsteRolle :Schwer Schwer))
  (Variables|Default|SetNaechster r)
  ; Handtest 15.10. (k2): wartet eine Rolle (AC_AshDodge.DodgeNachholen), zählen Klicks nicht – sonst schiebt jeder Klick sie weiter.
  ; (k1): während einer Rolle/eines Schritts (ROLLT) merken statt verwerfen – KampfTick startet ihn, sobald die Bewegung fertig ist
  (if (not (Utilities|Time|IsTimerActivebyFunctionName :Object ${DG} :FunctionName "DodgeNachholen"))
    (if (and (== ${V("Schlag")} 0) (not ${ROLLT}))
      (CallFunction|Starte :Rolle ${V("Naechster")})
      (else
        (Variables|Default|SetPuffer ${V("Naechster")})
        (Variables|Default|SetPufferAb ${NOW})))))`);
  await writeFn(K, "Leicht", [], `(fn Leicht ()
  (CallFunction|Eingabe :Schwer false))`);
  await writeFn(K, "Schwer", [], `(fn Schwer ()
  (CallFunction|Eingabe :Schwer true))`);

  await writeFn(K, "ArmWechsel", [["Neu", "int"]], `(fn ArmWechsel (Neu)
  ; Arm-Schicht (Kanal KampfArme, nur Schlüsselbeine + Hals – Handtest 14.10. Variante B „aufrecht“) auf 0 nichts / 1 Block / 2 Haltung
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})))
  (Animation|Montage|StopSlotAnimation :self ai :InBlendOutTime 0.2 :SlotNodeName "KampfArme")
  (Variables|Default|SetOptikSpielt Neu)
  (if (> Neu 0)
    (Animation|Montage|PlaySlotAnimationasDynamicMontage :self ai :Asset (select (== Neu 1) (Variables|Ash|Kampf|GetBlockAnim) (Variables|Ash|Kampf|GetHaltungAnim)) :SlotNodeName "KampfArme" :BlendInTime 0.15 :BlendOutTime 0.2 :InPlayRate 1.0 :LoopCount 10000 :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt 0.0)))`);
  await writeFn(K, "ArmOptik", [], `(fn ArmOptik ()
  ; jeder Rechner, nur Optik: Block-Deckung auf den Armen; während eines Schlags nichts (der Schlag zeigt sich selbst).
  ; Die Kampfhaltung zeigt seit 14.10. abends der ganze Körper (BS_Ash_Fist_Combat in ABP_AshFigur, S7even „ganze Animationen“).
  (bind will (select (> ${V("Schlag")} 0) 0 (select ${V("Blockt")} 1 0)))
  (if (!= will ${V("OptikSpielt")})
    (CallFunction|ArmWechsel :Neu will)))`);
  // Task 5: Kampfhaltung pflegen (Server, jedes Bild)
  await writeFn(K, "WaffeGezogen", [], `(fn WaffeGezogen ()
  ; Waffe in der Hand: Faust-Block und Faust-Kombo enden (beide nur mit leeren Händen)
  (CallFunction|BlockAus)
  (CallFunction|Ende))`);
  await writeFn(K, "HaltungTick", [], `(fn HaltungTick ()
  ; Server: im Kampf (Schlag/Block) bleibt die Haltung HaltungDauer s über das Ende hinaus; Waffe in der Hand beendet sie
  (bind waffe (not (Utilities|Enum|Equal(Enum) (Class|BPCharacterPlayer|GetStance :self ${FIG}) (Utilities|Enum|BytetoEnumE_Stance 0))))
  (Variables|Default|SetHaltungBis (select (or (> ${V("Schlag")} 0) ${V("Blockt")}) (+ ${NOW} (Variables|Ash|Kampf|GetHaltungDauer)) ${V("HaltungBis")}))
  ; Sprinten beendet die Kampfhaltung (zum Weglaufen); sonst wäre die Figur im Sprint zur Kamera gedreht
  (Variables|Default|SetHaltung (and ${V("Haltung")} (not (or (or waffe (Class|BPCharacterPlayer|GetShouldSprint :self ${FIG})) (> ${NOW} ${V("HaltungBis")})))))
  ; Bogen-Kapitel 17.10.: Bogen-Schläge (Rollen 11..15) laufen mit Waffe (Bogen) in der Hand – nicht beenden
  (if (and waffe (or (and (> ${V("Schlag")} 0) (< ${V("Schlag")} 11)) ${V("Blockt")}))
    (CallFunction|WaffeGezogen)))`);

  // Drehen auf der Stelle: in der Kampfhaltung folgt die Figur der Kamera nur in Bewegung (MitKamera, AshGASPMove); im Stand
  // macht sie ab DrehAb Grad Abstand einen Dreh-Schritt (Fight-Pack A_Rotate*, Root Motion dreht die Kapsel, an alle Rechner)
  await writeFn(K, "KameraTick", [], KAMERA_TICK);
  await writeFn(K, "Drehen", [["Wahl", "int"]], `(fn Drehen (Wahl)
  ; Server: Dreh-Schritt Wahl (0 L45, 1 R45, 2 L90, 3 R90, 4 180) über ESRPG (an alle Rechner, Root Motion dreht die Kapsel)
  (bind ch ${FIG})
  (bind (found playdata) (Interactions|Base|FindInteractionPlayData :self ch :InteractionHandle ${W("DrehZeilen", "Wahl")}))
  (bind (montage anim) (Utilities|Struct|BreakSTRInteractionPlayData playdata))
  (bind played (Interactions|Base|TryPlayMontageorAnimation :self ch :MontagePlayData montage :AnimationPlayData anim))
  (if played
    (Variables|Default|SetDreht true)
    (Variables|Default|SetDrehBis (+ ${NOW} ${W("DrehLaenge", "Wahl")}))))`);
  await writeFn(K, "DrehenBogen", [["Wahl", "int"]], `(fn DrehenBogen (Wahl)
  ; Bogen-Kapitel 17.10.: Dreh-Schritt mit Bogen (0 L90, 1 R90, 2 180 – Bow_St_Idle_Turn*_Ash_MH, Root Motion dreht die Kapsel)
  (bind ch ${FIG})
  (bind (found playdata) (Interactions|Base|FindInteractionPlayData :self ch :InteractionHandle ${W("BogenDrehZeilen", "Wahl")}))
  (bind (montage anim) (Utilities|Struct|BreakSTRInteractionPlayData playdata))
  (bind played (Interactions|Base|TryPlayMontageorAnimation :self ch :MontagePlayData montage :AnimationPlayData anim))
  (if played
    (Variables|Default|SetDreht true)
    (Variables|Default|SetDrehBis (+ ${NOW} ${W("BogenDrehLaenge", "Wahl")}))))`);
  await writeFn(K, "DrehTick", [], DREHTICK);

  await writeFn(K, "KampfTick", [["Dt", "float"]], `(fn KampfTick (Dt)
  ; Server, jedes Bild: Rolle beendet den Schlag; Puffer ab dem Weiter-Fenster; ohne Puffer Ende am Schlag-Ende
  (CallFunction|HaltungTick)
  (CallFunction|DrehTickSicher)
  (if (> ${V("Schlag")} 0)
    (Variables|Default|SetSchlagZeit (+ ${V("SchlagZeit")} Dt))
    (if ${ROLLT}
      (CallFunction|Ende)
      (elif (and (> ${V("Puffer")} 0) (>= ${V("SchlagZeit")} ${W("WeiterVon", V("Schlag"))}))
        ; Review 15.10.: gemerkter Konter nach abgelaufenem Konter-Fenster -> normaler Schlag (L1) statt Faktor 2
        (Variables|Default|SetNaechster (select (and (== ${V("Puffer")} 10) (>= ${NOW} ${V("KonterBis")})) 1 ${V("Puffer")}))
        (Variables|Default|SetPuffer 0)
        (CallFunction|Starte :Rolle ${V("Naechster")})
        (elif (>= ${V("SchlagZeit")} ${W("WeiterBis", V("Schlag"))})
          (CallFunction|Ende))))
    (else
      ; Handtest k1: Klick während Rolle/Schritt gemerkt -> starten, sobald die Bewegung fertig ist
      ; ESRPG nimmt den Schlag erst an, wenn die Schritt-Animation ausgeblendet ist -> jedes Bild neu versuchen, Puffer erst bei
      ; Erfolg löschen; ein gemerkter Klick verfällt nach 0,8 s (sonst käme z. B. nach leerer Ausdauer viel später ein Schlag)
      (if (and (> ${V("Puffer")} 0) (not ${ROLLT}))
        (Variables|Default|SetNaechster ${V("Puffer")})
        (CallFunction|Starte :Rolle ${V("Naechster")})
        (Variables|Default|SetPuffer (select (or (> ${V("Schlag")} 0) (> (- ${NOW} ${V("PufferAb")}) 0.8)) 0 ${V("Naechster")}))))))`);
  await compile(K, false);

  const graph = { refPath: `${K}:EventGraph` };
  // Server-Ereignisse (Run on Server von Hand/ash_rpc) und ihre Aufrufe bleiben stehen – nur BeginPlay/Tick neu
  if (!ONLY) for (const n of await call("find_nodes", { graph, title: "" })) {
    const t = (await call("get_node_infos", { nodes: [n] }))[0].type_id ?? "";
    if (!/ServerBlock|BlockAn|BlockAus|ServerHaltung|HaltungUmschalten/.test(t)) await call("delete_node", { node: n });
  }
  if (!ONLY) await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (Components|SetIsReplicated :ShouldReplicate true)
  (CallFunction|Verbinden))

(event EventTick (DeltaSeconds)
  (CallFunction|KameraTick)
  (CallFunction|ArmOptik)
  (if (Networking|HasAuthority :self (Components|GetOwner))
    (CallFunction|KampfTick :Dt DeltaSeconds)))` });
  await compile(K);
}

if (STEPS.includes("eingabe")) {
  // Linksklick: ESRPG ItemMainInteraction -> TryAttack (Server). Ash-Kind überschreibt TryAttack: erst AshFaustAngriff (ohne
  // Waffe = Stance COMMON -> AshKampf.Leicht, erledigt), sonst ESRPG-Original über den Parent:-Knoten. Den Parent:-Knoten legt
  // add_function_graph beim Überschreiben selbst an; der DSL kann ihn nicht schreiben -> TryAttack nur umverdrahten, nie per DSL
  // (14.10.: eine DSL-Abschrift des ESRPG-Originals verlor Teile – Lesen zeigt nicht darstellbare Knoten als „_“ –, Schwert schlug nicht mehr).
  await writeFn(CH, "AshFaustAngriff", [["Erledigt", "bool", "out"]], `(fn AshFaustAngriff ()
  (if (Utilities|Enum|Equal(Enum) (Variables|State|Interactions|GetStance) (Utilities|Enum|BytetoEnumE_Stance 0))
    (Class|ACAshKampf|Leicht :self (Variables|Default|GetAshKampf))
    (return true)
    (else
      (return false))))`);
  await compile(CH, false);
  if (!(await graphNames(CH)).includes("TryAttack")) await call("add_function_graph", { blueprint: { refPath: CH }, graph_name: "TryAttack" });
  const graph = { refPath: `${CH}:TryAttack` };
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const nodes = [];
  for (const n of await call("find_nodes", { graph, title: "" })) nodes.push([n, await info(n)]);
  const find = rx => nodes.find(([, i]) => rx.test(i.type_id ?? ""));
  if (find(/AshFaustAngriff/)) console.log("ASH-KAMPF TryAttack schon umverdrahtet");
  else {
    const [entry, ei] = find(/^\|TryAttack$/) ?? nodes.find(([n]) => /FunctionEntry/.test(n.refPath));
    const [par, pi] = find(/Parent:TryAttack/);
    const [ret, ri] = find(/ReturnNode/);
    const mk = async (type_id, x, y) => { const n = await call("create_node", { graph, type_id, pos: { x, y } }); return [n, await info(n)]; };
    const [fa, fi] = await mk("CallFunction|AshFaustAngriff", 250, -200);
    const [br, bi] = await mk("Utilities|FlowControl|Branch", 550, -200);
    const [or, oi] = await mk("Math|Boolean|ORBoolean", 850, 150);
    const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
    const idx = (pins, names) => { const i = pins.findIndex(p => names.includes(p.name)); if (i < 0) throw new Error(`Pin ${names} fehlt: ${pins.map(p => p.name)}`); return i; };
    const link = (a, ai, an, b, bi2, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ai.output_pins, an)), input_pin: pin(b, "in", idx(bi2.input_pins, bn)) });
    const parOut = pi.output_pins.find(p => p.name !== "then").name;
    await call("break_pins", { output_pin: pin(entry, "out", idx(ei.output_pins, ["then"])), input_pin: pin(par, "in", idx(pi.input_pins, ["execute"])) });
    await call("break_pins", { output_pin: pin(par, "out", idx(pi.output_pins, [parOut])), input_pin: pin(ret, "in", idx(ri.input_pins, ["Success"])) });
    await link(entry, ei, ["then"], fa, fi, ["execute"]);
    await link(fa, fi, ["then"], br, bi, ["execute"]);
    await link(fa, fi, ["Erledigt"], br, bi, ["Condition"]);
    await link(br, bi, ["then"], ret, ri, ["execute"]);
    await link(br, bi, ["else"], par, pi, ["execute"]);
    await link(fa, fi, ["Erledigt"], or, oi, ["A"]);
    await link(par, pi, [parOut], or, oi, ["B"]);
    await link(or, oi, ["ReturnValue"], ret, ri, ["Success"]);
    console.log("ASH-KAMPF TryAttack umverdrahtet: AshFaustAngriff, sonst Parent:TryAttack");
  }
  await compile(CH, false);
  console.log(await call("read_graph_dsl", { graph }));
}

if (STEPS.includes("schaden")) {
  // Kampf Task 3: Schaden des Spielers = ESRPG GetBaseDamage × AshKampf.AshSchadenFaktor (Faust-Rolle, sonst 1,0). Override mit
  // Parent:-Knoten (legt add_function_graph selbst an), dazwischen AshSchadenMal – nur umverdrahten, nie per DSL schreiben.
  // Wumms-Plan Task 2 (S7even 14.10. „Kamera-Schub beim Treffer“): GetBaseDamage läuft je Treffer auf eine Figur (ESRPG
  // TraceDealDamage_Server, nur Server) -> Kamera-Stoß BP_AshTrefferStoss (Tools/kamera_stoss.py) als Client-RPC nur beim
  // Angreifer, Stärke = Schadens-Faktor (Tritte/Konter stoßen stärker).
  await ensureVars(CH, [["AshWummsAn", "bool", { category: "Ash|Combat" }], ["AshRueckstoss", "float", { category: "Ash|Combat" }]]);
  await compile(CH, false);
  await writeFn(CH, "AshTrefferStoss", [["Faktor", "float"]], `(fn AshTrefferStoss (Faktor)
  (if (Variables|Ash|Combat|GetAshWummsAn)
    (Utilities|Casting|CastToPlayerController :Object (Pawn|GetController)
      (:then
        (bind pc (Utilities|Casting|CastToPlayerController :Object (Pawn|GetController)))
        (Game|Feedback|ClientStartCameraShake :self pc :Shake "/Game/Ash/Systems/Camera/BP_AshTrefferStoss.BP_AshTrefferStoss_C" :Scale Faktor))
      (:CastFailed))))`);
  await writeFn(CH, "AshSchadenMal", [["Wert", "float"], ["Ergebnis", "float", "out"]], `(fn AshSchadenMal (Wert)
  (bind f (Class|ACAshKampf|GetAshSchadenFaktor :self (Variables|Default|GetAshKampf)))
  (CallFunction|AshTrefferStoss :Faktor f)
  (return (* Wert f)))`);
  // Vergleichs-Schalter (Wumms-Plan): Konsole „ke * AshWumms 0|1“ – Rückstoß und Kamera-Stoß aus/an (wirkt auf dem Rechner, der trifft)
  await writeFn(CH, "AshWumms", [["An", "bool"]], `(fn AshWumms (An)
  (Variables|Ash|Combat|SetAshWummsAn An))`);
  await compile(CH, false);
  if (!(await graphNames(CH)).includes("GetBaseDamage")) await call("add_function_graph", { blueprint: { refPath: CH }, graph_name: "GetBaseDamage" });
  const graph = { refPath: `${CH}:GetBaseDamage` };
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const nodes = [];
  for (const n of await call("find_nodes", { graph, title: "" })) nodes.push([n, await info(n)]);
  const find = rx => nodes.find(([, i]) => rx.test(i.type_id ?? ""));
  if (find(/AshSchadenMal/)) console.log("ASH-KAMPF GetBaseDamage schon umverdrahtet");
  else {
    const [entry, ei] = find(/^\|GetBaseDamage$/);
    const [par, pi] = find(/Parent:GetBaseDamage/);
    const [ret, ri] = find(/ReturnNode/);
    const n = await call("create_node", { graph, type_id: "CallFunction|AshSchadenMal", pos: { x: 300, y: 150 } });
    const mi = await info(n);
    const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
    const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
    const link = (a, ai, an, b, bi, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ai.output_pins, an)), input_pin: pin(b, "in", idx(bi.input_pins, bn)) });
    await call("break_pins", { output_pin: pin(entry, "out", idx(ei.output_pins, "then")), input_pin: pin(ret, "in", idx(ri.input_pins, "execute")) });
    await call("break_pins", { output_pin: pin(par, "out", idx(pi.output_pins, "Damage")), input_pin: pin(ret, "in", idx(ri.input_pins, "Damage")) });
    await link(entry, ei, "then", n, mi, "execute");
    await link(n, mi, "then", ret, ri, "execute");
    await link(par, pi, "Damage", n, mi, "Wert");
    await link(n, mi, "Ergebnis", ret, ri, "Damage");
    console.log("ASH-KAMPF GetBaseDamage umverdrahtet: Parent × AshSchadenMal");
  }
  await compile(CH, false);
  console.log(await call("read_graph_dsl", { graph }));
}

if (STEPS.includes("block")) {
  await ensureVars(K, [["BlockGesperrtBis", "float"]]);
  await compile(K, false);
  // Kampf Task 4: Strg = Blocken ohne Waffe. Eigener Rechner: Taste -> BlockTaste -> (ein Takt später) ServerBlockAn/Aus.
  // Server: BlockAn/BlockAus schalten AshSetBlockingMode (= ESRPG SetBlockingMode der Ash-Figur: Parier-Fenster) und Blockt.
  // Treffer prüft Ash CheckBlocking (Parieren/Block/Treffer); nach einer Parade (AshStagger) setzt AshPariert das Konter-Fenster.
  const blueprint = { refPath: K };
  const eg = { refPath: `${K}:EventGraph` };
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
  const link = async (a, an, b, bn) => { const ai = await info(a), bi = await info(b); await call("connect_pins", { output_pin: pin(a, "out", idx(ai.output_pins, an)), input_pin: pin(b, "in", idx(bi.input_pins, bn)) }); };

  await writeFn(K, "BlockAn", [], `(fn BlockAn ()
  ; Server: ohne Waffe (Stance COMMON), lebt, nicht im Wasser (dort taucht Strg)
  (bind ch ${FIG})
  (bind cm (Class|Character|GetCharacterMovement :self ch))
  ; 15.10.: nach einem Block-Bruch BlockGesperrtBis kein neuer Block
  (if (and (and (and (Class|BPCharacterBase|GetIsAlive :self ch) (not (Movement|IsSwimming :self cm))) (>= ${NOW} ${V("BlockGesperrtBis")}))
           (Utilities|Enum|Equal(Enum) (Class|BPCharacterPlayer|GetStance :self ch) (Utilities|Enum|BytetoEnumE_Stance 0)))
    (Variables|Default|SetBlockt true)
    (Variables|Default|SetHaltung true)
    (Class|BPAshPlayerCharacter|AshSetBlockingMode :self ${V("AshFigur")} :NewBlocking true)))`);
  await writeFn(K, "BlockAus", [], `(fn BlockAus ()
  ; Server: nur den eigenen Block lösen (Waffen-Block über Rechtsklick bleibt unberührt)
  (if ${V("Blockt")}
    (Variables|Default|SetBlockt false)
    (Class|BPAshPlayerCharacter|AshSetBlockingMode :self ${V("AshFigur")} :NewBlocking false)))`);
  await writeFn(K, "Pariert", [], `(fn Pariert ()
  ; Server, nach einer Parade (Ash CheckBlocking -> AshPariert): Konter-Fenster
  (Variables|Default|SetKonterBis (+ ${NOW} (Variables|Ash|Kampf|GetKonterDauer))))`);
  await compile(K, false);

  // Server-Ereignisse anlegen (einmal; Kennzeichen „Run on Server“ + „Reliable“: Tools/ash_rpc.mjs oder von Hand)
  for (const [ev, fn, y] of [["ServerBlockAn", "BlockAn", 600], ["ServerBlockAus", "BlockAus", 800]]) {
    if ((await call("find_nodes", { graph: eg, title: ev })).length) continue;
    const e = await call("add_event", { blueprint, event_name: ev, position: { x: 0, y } });
    const f = await call("create_node", { graph: eg, type_id: `CallFunction|${fn}`, pos: { x: 350, y } });
    await link(e, "then", f, "execute");
    console.log(`ASH-KAMPF Ereignis ${ev} -> ${fn}`);
  }
  await compile(K, false);
  await writeFn(K, "BlockSenden", [], `(fn BlockSenden ()
  (if ${V("BlockWunsch")}
    (CallFunction|ServerBlockAn)
    (else
      (CallFunction|ServerBlockAus))))`);
  await writeFn(K, "BlockTaste", [["An", "bool"]], `(fn BlockTaste (An)
  ; eigener Rechner (Strg): einen Takt später an den Server (Muster AC_AshDodge.QueueDodge – so kommt es auch aus Prüfungen an)
  (Variables|Default|SetBlockWunsch An)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "BlockSenden" :Time 0.01 :bLooping false))`);
  await compile(K);

  // Figur: Strg-Taste (Eingabe NICHT verbrauchen, sonst taucht Strg im Wasser nicht mehr) + Parade-Haken in CheckBlocking
  await writeFn(CH, "AshBlockGedrueckt", [], `(fn AshBlockGedrueckt ()
  (Class|ACAshKampf|BlockTaste :self (Variables|Default|GetAshKampf) :An true))`);
  await writeFn(CH, "AshBlockLos", [], `(fn AshBlockLos ()
  (Class|ACAshKampf|BlockTaste :self (Variables|Default|GetAshKampf) :An false))`);
  await writeFn(CH, "AshPariert", [], `(fn AshPariert ()
  (Class|ACAshKampf|Pariert :self (Variables|Default|GetAshKampf)))`);
  await compile(CH, false);
  const cg = { refPath: `${CH}:EventGraph` };
  if (!(await call("find_nodes", { graph: cg, title: "AshBlockGedrueckt" })).length) {
    const key = await call("create_node", { graph: cg, type_id: "Input|KeyboardEvents|LeftCtrl", pos: { x: 0, y: 6000 } });
    const an = await call("create_node", { graph: cg, type_id: "CallFunction|AshBlockGedrueckt", pos: { x: 400, y: 5950 } });
    const aus = await call("create_node", { graph: cg, type_id: "CallFunction|AshBlockLos", pos: { x: 400, y: 6100 } });
    await link(key, "Pressed", an, "execute");
    await link(key, "Released", aus, "execute");
    const OT = "editor_toolset.toolsets.object.ObjectTools";
    console.log("ASH-KAMPF Strg-Knoten vorher", await call("get_properties", { instance: key, properties: ["bConsumeInput"] }, OT));
    await call("set_properties", { instance: key, values: JSON.stringify({ bConsumeInput: false }) }, OT);
    console.log("ASH-KAMPF Strg-Knoten nachher", await call("get_properties", { instance: key, properties: ["bConsumeInput"] }, OT));
  }
  const kg = { refPath: `${CH}:CheckBlocking` };
  const nodes = [];
  for (const n of await call("find_nodes", { graph: kg, title: "" })) nodes.push([n, await info(n)]);
  if (nodes.some(([, i]) => /AshPariert/.test(i.type_id ?? ""))) console.log("ASH-KAMPF CheckBlocking hat AshPariert schon");
  else {
    // Parade-Zweig: AshStagger -> Rückgabe wahr; dazwischen AshPariert (nur umverdrahten – CheckBlocking schreibt Tools/add_combat.mjs)
    const [stg, si] = nodes.find(([, i]) => /AshStagger/.test(i.type_id ?? ""));
    const ret = si.output_pins.find(p => p.name === "then").connected_pins[0].node;
    const ri = await info(ret);
    const neu = await call("create_node", { graph: kg, type_id: "CallFunction|AshPariert", pos: { x: 0, y: -300 } });
    await call("break_pins", { output_pin: pin(stg, "out", idx(si.output_pins, "then")), input_pin: pin(ret, "in", idx(ri.input_pins, "execute")) });
    await link(stg, "then", neu, "execute");
    await link(neu, "then", ret, "execute");
    console.log("ASH-KAMPF CheckBlocking: AshStagger -> AshPariert -> Rückgabe");
  }
  await compile(CH, false);
}

if (STEPS.includes("haltung")) {
  // Kampf Task 5: R antippen (ohne Waffe) schaltet die Kampfhaltung. ESRPG Inputs (BP_Character_Player): Loslassen von R, solange
  // der Halte-Zeitgeber AshRHalten (0,5 s, Wegstecken) noch läuft = Antippen -> Zeitgeber AshRTippen (Ash-Figur) -> AshKampf.HaltungTaste
  // -> ServerHaltung -> HaltungUmschalten. Automatisch an bei Schlag/Block, aus nach HaltungDauer ohne Kampf oder mit Waffe (HaltungTick).
  const blueprint = { refPath: K };
  const eg = { refPath: `${K}:EventGraph` };
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
  const link = async (a, an, b, bn) => { const ai = await info(a), bi = await info(b); await call("connect_pins", { output_pin: pin(a, "out", idx(ai.output_pins, an)), input_pin: pin(b, "in", idx(bi.input_pins, bn)) }); };

  await writeFn(K, "HaltungUmschalten", [], `(fn HaltungUmschalten ()
  ; Server: nur mit leeren Händen und nicht im Wasser
  (bind ch ${FIG})
  (if (and (Utilities|Enum|Equal(Enum) (Class|BPCharacterPlayer|GetStance :self ch) (Utilities|Enum|BytetoEnumE_Stance 0))
           (not (Movement|IsSwimming :self (Class|Character|GetCharacterMovement :self ch))))
    (Variables|Default|SetHaltungBis (+ ${NOW} (Variables|Ash|Kampf|GetHaltungDauer)))
    (Variables|Default|SetHaltung (not ${V("Haltung")}))))`);
  await compile(K, false);
  if (!(await call("find_nodes", { graph: eg, title: "ServerHaltung" })).length) {
    const e = await call("add_event", { blueprint, event_name: "ServerHaltung", position: { x: 0, y: 1000 } });
    const f = await call("create_node", { graph: eg, type_id: "CallFunction|HaltungUmschalten", pos: { x: 350, y: 1000 } });
    await link(e, "then", f, "execute");
    console.log("ASH-KAMPF Ereignis ServerHaltung -> HaltungUmschalten");
  }
  await compile(K, false);
  await writeFn(K, "HaltungSenden", [], `(fn HaltungSenden ()
  (CallFunction|ServerHaltung))`);
  await writeFn(K, "HaltungTaste", [], `(fn HaltungTaste ()
  ; eigener Rechner (R antippen): einen Takt später an den Server (Muster BlockTaste)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "HaltungSenden" :Time 0.01 :bLooping false))`);
  await compile(K);

  await writeFn(CH, "AshRTippen", [], `(fn AshRTippen ()
  ; R kurz angetippt (ESRPG Inputs, Zeitgeber aus dem Loslassen): Kampfhaltung umschalten
  (Class|ACAshKampf|HaltungTaste :self (Variables|Default|GetAshKampf)))`);
  await compile(CH, false);

  // ESRPG Inputs: InputActionReload „Released“ -> [Zeitgeber AshRHalten läuft noch?] -> ja: Zeitgeber AshRTippen (0,01 s) -> Löschen
  const PL = "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player.BP_Character_Player";
  const ig = { refPath: `${PL}:Inputs` };
  const all = [];
  for (const n of await call("find_nodes", { graph: ig, title: "" })) all.push([n, await info(n)]);
  if (all.some(([, i]) => /SetTimerbyFunctionName/.test(i.type_id) && i.input_pins.some(p => p.value === "AshRTippen"))) console.log("ASH-KAMPF R antippen: schon");
  else {
    const [ev, evi] = all.find(([, i]) => /InputActionReload/.test(i.type_id));
    const clr = evi.output_pins.find(p => p.name === "Released").connected_pins[0].node;
    const ci = await info(clr);
    if (!ci.input_pins.some(p => p.value === "AshRHalten")) throw new Error("R loslassen: erwarteter Löschen-Knoten AshRHalten fehlt");
    const mk = (type_id, x, y) => call("create_node", { graph: ig, type_id, pos: { x, y } });
    const br = await mk("Utilities|FlowControl|Branch", 400, 2350);
    const akt = await mk("Utilities|Time|IsTimerActivebyFunctionName", 150, 2450);
    const tip = await mk("Utilities|Time|SetTimerbyFunctionName", 650, 2300);
    const ai = await info(akt), ti = await info(tip);
    await call("set_pin_value", { pin: pin(akt, "in", idx(ai.input_pins, "FunctionName")), value: "AshRHalten" });
    await call("set_pin_value", { pin: pin(tip, "in", idx(ti.input_pins, "FunctionName")), value: "AshRTippen" });
    await call("set_pin_value", { pin: pin(tip, "in", idx(ti.input_pins, "Time")), value: "0.01" });
    await call("break_pins", { output_pin: pin(ev, "out", idx(evi.output_pins, "Released")), input_pin: pin(clr, "in", idx(ci.input_pins, "execute")) });
    await link(ev, "Released", br, "execute");
    await link(akt, (await info(akt)).output_pins.find(p => p.name !== "then").name, br, "Condition");
    await link(br, "then", tip, "execute");
    await link(tip, "then", clr, "execute");
    await link(br, "else", clr, "execute");
    console.log("ASH-KAMPF R antippen: Abzweig beim Loslassen eingebaut");
  }
  await call("compile_blueprint", { blueprint: { refPath: PL }, warnings_as_errors: false });
}

if (STEPS.includes("drehung")) {
  // Kampf Task 5 (Ganzkörper-Haltung, 8 Richtungen): in der Kampfhaltung schaut die Figur zur Kamera wie beim Blocken/Zielen.
  // AshGASPMove (Figur, jedes Bild auf allen Rechnern) hat ein ODER aller Gründe (Ich-Sicht/Anvisieren ODER Blocken/Zielen) ->
  // dahinter ein weiteres ODER mit AshKampf.Haltung, alle Abnehmer umhängen. Nur umverdrahten (AshGASPMove schreiben mehrere Skripte).
  const graph = { refPath: `${CH}:AshGASPMove` };
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
  const all = [];
  for (const n of await call("find_nodes", { graph, title: "" })) all.push([n, await info(n)]);
  // Review 15.10.: nach „drehung2“ steht dort GetMitKamera statt GetHaltung – auch das heißt „schon“ (sonst zweites ODER)
  if (all.some(([, i]) => /GetHaltung|GetMitKamera/.test(i.type_id ?? ""))) console.log("ASH-KAMPF drehung: schon");
  else {
    const byRef = r => all.find(([n]) => n.refPath === r);
    // das ODER, dessen Ergebnis SetbUseControllerDesiredRotation speist
    const oder = all.find(([n, i]) => /BooleanOR|ORBoolean/i.test(n.refPath + i.type_id) &&
      i.output_pins[0].connected_pins?.some(c => /UseControllerDesiredRotation/.test(byRef(c.node.refPath)?.[1].type_id ?? "")));
    if (!oder) throw new Error("ODER der Dreh-Gründe nicht gefunden");
    const [on, oi] = oder;
    const abnehmer = [...oi.output_pins[0].connected_pins];
    const neu = await call("create_node", { graph, type_id: "Math|Boolean|ORBoolean", pos: { x: 600, y: -200 } });
    const kampf = await call("create_node", { graph, type_id: "Variables|Default|GetAshKampf", pos: { x: 200, y: -100 } });
    const halt = await call("create_node", { graph, type_id: "Class|ACAshKampf|GetHaltung", pos: { x: 400, y: -100 } });
    const ni = await info(neu), ki = await info(kampf), hi = await info(halt);
    for (const c of abnehmer) {
      await call("break_pins", { output_pin: pin(on, "out", 0), input_pin: { direction: "EGPD_Input", index_id: c.index_id, node: c.node } });
      await call("connect_pins", { output_pin: pin(neu, "out", idx(ni.output_pins, "ReturnValue")), input_pin: { direction: "EGPD_Input", index_id: c.index_id, node: c.node } });
    }
    await call("connect_pins", { output_pin: pin(on, "out", 0), input_pin: pin(neu, "in", idx(ni.input_pins, "A")) });
    await call("connect_pins", { output_pin: pin(kampf, "out", 0), input_pin: pin(halt, "in", idx(hi.input_pins, "self")) });
    await call("connect_pins", { output_pin: pin(halt, "out", idx(hi.output_pins, "Haltung")), input_pin: pin(neu, "in", idx(ni.input_pins, "B")) });
    console.log("ASH-KAMPF drehung: Kampfhaltung dreht zur Kamera (", abnehmer.length, "Abnehmer umgehängt)");
  }
  await compile(CH, false);
  console.log((await call("read_graph_dsl", { graph })).split("\n").slice(0, 12).join("\n"));
}

if (STEPS.includes("drehung2")) {
  // Drehen auf der Stelle: AshGASPMove fragt statt AshKampf.Haltung jetzt AshKampf.MitKamera (Haltung UND Laufeingabe) –
  // im Stand übernimmt der Dreh-Schritt (DrehTick). Nur umverdrahten (nach Schritt „drehung“).
  const graph = { refPath: `${CH}:AshGASPMove` };
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const all = [];
  for (const n of await call("find_nodes", { graph, title: "" })) all.push([n, await info(n)]);
  if (all.some(([, i]) => /GetMitKamera/.test(i.type_id ?? ""))) console.log("ASH-KAMPF drehung2: schon");
  else {
    const alt = all.find(([, i]) => /(ACAshKampf)?\|GetHaltung$/.test(i.type_id ?? ""));
    if (!alt) throw new Error("drehung2: GetHaltung in AshGASPMove fehlt (erst Schritt drehung)");
    const [an, ai] = alt;
    const quelle = ai.input_pins.find(p => p.name === "self").connected_pins[0];
    const ziel = ai.output_pins[0].connected_pins[0];
    const neu = await call("create_node", { graph, type_id: "Class|ACAshKampf|GetMitKamera", pos: { x: 400, y: -150 } });
    const ni = await info(neu);
    await call("delete_node", { node: an });
    await call("connect_pins", { output_pin: { direction: "EGPD_Output", index_id: quelle.index_id ?? 0, node: quelle.node }, input_pin: { direction: "EGPD_Input", index_id: ni.input_pins.findIndex(p => p.name === "self"), node: neu } });
    await call("connect_pins", { output_pin: { direction: "EGPD_Output", index_id: 0, node: neu }, input_pin: { direction: "EGPD_Input", index_id: ziel.index_id, node: ziel.node } });
    console.log("ASH-KAMPF drehung2: AshGASPMove fragt MitKamera");
  }
  await compile(CH, false);
}

if (STEPS.includes("rueckstoss")) {
  // Wumms-Plan Task 1, Weg 1 (S7even 15.10.: „Schub per Physik, alternativ Animationen mit Rückwärtsweg“): getroffene Gegner
  // rutschen vom Spieler weg. Erst LaunchCharacter – wirkte nicht (Handtest 15.10.: Bandit rutscht nicht; ESRPG stoppt beim Treffer
  // die Bewegung, das löscht den Stoß). Darum schiebt das Kampf-Bauteil des Angreifers das Ziel 0,3 s lang selbst (mit Wand-
  // Prüfung, weich auslaufend): Weite = AshRueckstoss (Spieler, cm) × Schadens-Faktor des Schlags. Nur Spieler als Angreifer, nur
  // mit AshWummsAn. Aufruf vorn im Treffer-Haken CheckBlocking von Bandit (auch Übungs-Bandit) und Wolf – per Knoten eingefügt,
  // add_bandit/add_wolf bleiben unberührt (nach deren Neulauf diesen Schritt wiederholen). Opfer = HitActor aus HitInfo.
  // ponytail: ein Ziel je Angreifer gleichzeitig (der letzte Treffer gewinnt) – Liste, falls Flächenschläge kommen.
  await ensureVars(CH, [["AshRueckstossLeicht", "float", { category: "Ash|Combat" }], ["AshTaumeln", "float", { category: "Ash|Combat" }]]);
  await compile(CH, false);
  await ensureVars(K, [["RueckZiel", { class: "/Script/Engine.Actor" }], ["RueckVon", { refPath: "/Script/CoreUObject.Vector" }],
    ["RueckNach", { refPath: "/Script/CoreUObject.Vector" }], ["RueckAb", "float"], ["RueckE", "float"]]);
  if (!(await graphNames(K)).includes("RueckstossStarten")) {
    await call("add_function_graph", { blueprint: { refPath: K }, graph_name: "RueckstossStarten" });
    const g = { refPath: `${K}:RueckstossStarten` };
    await call("add_object_function_param", { graph: g, param_name: "Ziel", object_class: { refPath: "/Script/Engine.Actor" }, input_param: true });
    await call("add_function_param", { graph: g, param_name: "Weite", param_type: "float", input_param: true });
  }
  await compile(K, false);
  await writeFn(K, "RueckstossStarten", [], `(fn RueckstossStarten (Ziel Weite)
  (bind von (Transformation|GetActorLocation :self Ziel))
  (bind weg (- von (Transformation|GetActorLocation :self (Components|GetOwner))))
  (bind richt (Math|Vector|Normalize (Math|Vector|MakeVector (.x weg) (.y weg) 0.0)))
  (Variables|Default|SetRueckZiel Ziel)
  (Variables|Default|SetRueckVon von)
  (Variables|Default|SetRueckNach (+ von (* richt Weite)))
  (Variables|Default|SetRueckAb (Utilities|Time|GetGameTimeinSeconds))
  (Variables|Default|SetRueckE 0.0)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "RueckstossTick" :Time 0.016 :bLooping true))`);
  await writeFn(K, "RueckstossTick", [], `(fn RueckstossTick ()
  ; 0,3 s, weich auslaufend (1 - (1-a)²); Wand stoppt (Sweep). Schrittweise (Zuwachs seit dem letzten Takt, RueckE) statt fester
  ; Position – sonst überschrieb der Rückstoß den Wurzelweg der Treffer-Animation (S7even 15.10.: Richtungs-Stolpern unsichtbar)
  (bind a (Math|Float|Clamp(Float) (/ (- (Utilities|Time|GetGameTimeinSeconds) (Variables|Default|GetRueckAb)) 0.3) 0.0 1.0))
  (bind e (- 1.0 (* (- 1.0 a) (- 1.0 a))))
  (Utilities|IsValid (Variables|Default|GetRueckZiel)
    (:"Is Valid"
      (bind z (Variables|Default|GetRueckZiel))
      (Transformation|AddActorWorldOffset :self z :DeltaLocation (* (- (Variables|Default|GetRueckNach) (Variables|Default|GetRueckVon)) (- e (Variables|Default|GetRueckE))) :bSweep true :bTeleport false)
      (Variables|Default|SetRueckE e)
      (if (>= a 1.0)
        (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "RueckstossTick")))
    (:"Is Not Valid"
      (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "RueckstossTick"))))`);
  await compile(K, false);
  const BFL = "/Game/Ash/Core/BFL_AshWorld.BFL_AshWorld";
  if (!(await graphNames(BFL)).includes("AshRueckstoss")) {
    await call("add_function_graph", { blueprint: { refPath: BFL }, graph_name: "AshRueckstoss" });
    const g = { refPath: `${BFL}:AshRueckstoss` };
    await call("add_object_function_param", { graph: g, param_name: "DamageCauser", object_class: { refPath: "/Script/Engine.Actor" }, input_param: true });
    await call("add_struct_function_param", { graph: g, param_name: "HitInfo", struct_type: { refPath: "/Script/Engine.HitResult" }, input_param: true });
  }
  // Taumeln (S7even 15.10. „weiter mit dem Taumeln“, Wumms-Plan Schritt 2): schwerer Treffer -> Treffer-Animation immer (auch in
  // der Abklingzeit) und Bandit ohne KI für AshTaumeln s (wie beim Parieren: AC_AshBandit.Stagger). Wölfe haben kein Stagger.
  if (!(await graphNames(BFL)).includes("AshTaumeln")) {
    await call("add_function_graph", { blueprint: { refPath: BFL }, graph_name: "AshTaumeln" });
    const g = { refPath: `${BFL}:AshTaumeln` };
    await call("add_object_function_param", { graph: g, param_name: "Ziel", object_class: { refPath: "/Script/Engine.Actor" }, input_param: true });
    await call("add_function_param", { graph: g, param_name: "Sekunden", param_type: "float", input_param: true });
  }
  await writeFn(BFL, "AshTaumeln", [], `(fn AshTaumeln (Ziel Sekunden)
  (Utilities|Casting|CastToAC_AshBandit :Object (Actor|GetComponentByClass :self Ziel :ComponentClass "/Game/Ash/Systems/Combat/AC_AshBandit.AC_AshBandit_C")
    (:then
      (bind ab (Utilities|Casting|CastToAC_AshBandit :Object (Actor|GetComponentByClass :self Ziel :ComponentClass "/Game/Ash/Systems/Combat/AC_AshBandit.AC_AshBandit_C")))
      (bind jetzt (Utilities|Time|GetGameTimeinSeconds))
      ; Review 15.10.: standfest (Schritt „standfest“) oder schon am Taumeln -> nichts (nur Rückstoß). Sonst ließen Tritt-Ketten den
      ; Banditen trotz Standfestigkeit dauernd taumeln, und ein schwerer Treffer, der die Deckung bricht, taumelte doppelt.
      (if (and (>= jetzt (Class|ACAshBandit|GetStandfestBis :self ab)) (>= jetzt (Class|ACAshBandit|GetStaggerUntil :self ab)))
        (Class|ACAshBandit|Stagger :self ab :Seconds Sekunden)
        (Utilities|Casting|CastToBP_Character_Human :Object Ziel
          (:then
            (bind h (Utilities|Casting|CastToBP_Character_Human :Object Ziel))
            (bind (gefunden pd) (Interactions|Base|FindInteractionPlayData :self h :InteractionHandle (Class|BPCharacterHuman|GetDefaultHitReactionAnim :self h)))
            (bind (montage anim) (Utilities|Struct|BreakSTRInteractionPlayData pd))
            (if gefunden
              (Interactions|Base|TryPlayMontageorAnimation :self h :MontagePlayData montage :AnimationPlayData anim)))
          (:CastFailed))))
    (:CastFailed)))`);
  await compile(BFL, false);
  // Treffer-Effekt (S7even 15.10. „mach so wie es optisch am besten aussieht“): Blut bzw. Funken beim Block, an alle Rechner –
  // Ereignis AshTrefferFX (Multicast, Tools/ash_rpc.mjs --multicast) an Bandit-Basis und Wolf, gebaut im Schritt „trefferfx“
  if (!(await graphNames(BFL)).includes("AshTrefferFXAusloesen")) {
    await call("add_function_graph", { blueprint: { refPath: BFL }, graph_name: "AshTrefferFXAusloesen" });
    await call("add_object_function_param", { graph: { refPath: `${BFL}:AshTrefferFXAusloesen` }, param_name: "Ziel", object_class: { refPath: "/Script/Engine.Actor" }, input_param: true });
  }
  await writeFn(BFL, "AshTrefferFXAusloesen", [], `(fn AshTrefferFXAusloesen (Ziel)
  (Utilities|Casting|CastToBP_AshEnemy_Bandit_Base :Object Ziel
    (:then
      (Class|BPAshEnemyBanditBase|AshTrefferFX :self (Utilities|Casting|CastToBP_AshEnemy_Bandit_Base :Object Ziel)))
    (:CastFailed
      (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object Ziel
        (:then
          (Class|BPAshEnemyWolf|AshTrefferFX :self (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object Ziel)))
        (:CastFailed)))))`);
  await compile(BFL, false);
  // Treffer-Reaktion je Richtung (Liste A3, S7even 15.10.): vor ESRPGs Treffer-Logik die Treffer-Animation des Banditen auf die
  // Schlagrichtung stellen (Zeilen Gegner_Treffer_F/B/L/R in DT_AshAnimations_Player, Jess-Kopien der Survival-Pack-Treffer;
  // kampf_setup.py gegner_treffer). Gleiche Einteilung wie beim Spieler: vorn ±45°, hinten ab 135°, sonst links/rechts.
  if (!(await graphNames(BFL)).includes("AshTrefferRichtung")) {
    await call("add_function_graph", { blueprint: { refPath: BFL }, graph_name: "AshTrefferRichtung" });
    const g = { refPath: `${BFL}:AshTrefferRichtung` };
    await call("add_object_function_param", { graph: g, param_name: "Ziel", object_class: { refPath: "/Script/Engine.Actor" }, input_param: true });
    await call("add_object_function_param", { graph: g, param_name: "Angreifer", object_class: { refPath: "/Script/Engine.Actor" }, input_param: true });
  }
  const ZEILE = d => `(Utilities|Struct|MakeDataTableRowHandle :DataTable "/Game/Ash/Characters/Animations/DT_AshAnimations_Player.DT_AshAnimations_Player" :RowName "Gegner_Treffer_${d}")`;
  const SETZE = d => `(Class|BPCharacterHuman|SetDefaultHitReactionAnim :self h :DefaultHitReactionAnim ${ZEILE(d)})`;
  await writeFn(BFL, "AshTrefferRichtung", [], `(fn AshTrefferRichtung (Ziel Angreifer)
  (Utilities|Casting|CastToBP_AshEnemy_Bandit_Base :Object Ziel
    (:then
      (bind h (Utilities|Casting|CastToBP_Character_Human :Object Ziel))
      (bind zu (Math|Vector|Normalize2D(Vector) (- (Transformation|GetActorLocation :self Angreifer) (Transformation|GetActorLocation :self Ziel))))
      (bind vor (Math|Vector|DotProduct zu (Transformation|GetActorForwardVector :self Ziel)))
      (bind seite (Math|Vector|DotProduct zu (Transformation|GetActorRightVector :self Ziel)))
      (if (>= vor 0.707)
        ${SETZE("F")}
        (elif (<= vor -0.707)
          ${SETZE("B")}
          (elif (> seite 0.0)
            ${SETZE("R")}
            (else
              ${SETZE("L")})))))
    (:CastFailed)))`);
  await compile(BFL, false);
  // Block-Bruch der Banditen (Liste A1): Treffer gegen den Block zählen, ab 3 in 3 s Deckung brechen (Block aus + Taumeln)
  if (!(await graphNames(BFL)).includes("AshBlockZaehlen")) {
    await call("add_function_graph", { blueprint: { refPath: BFL }, graph_name: "AshBlockZaehlen" });
    const g = { refPath: `${BFL}:AshBlockZaehlen` };
    await call("add_object_function_param", { graph: g, param_name: "Ziel", object_class: { refPath: "/Script/Engine.Actor" }, input_param: true });
    await call("add_function_param", { graph: g, param_name: "Faktor", param_type: "float", input_param: true });
    await call("add_function_param", { graph: g, param_name: "Sekunden", param_type: "float", input_param: true });
  }
  await writeFn(BFL, "AshBlockZaehlen", [], `(fn AshBlockZaehlen (Ziel Faktor Sekunden)
  (Utilities|Casting|CastToAC_AshBandit :Object (Actor|GetComponentByClass :self Ziel :ComponentClass "/Game/Ash/Systems/Combat/AC_AshBandit.AC_AshBandit_C")
    (:then
      (bind ab (Utilities|Casting|CastToAC_AshBandit :Object (Actor|GetComponentByClass :self Ziel :ComponentClass "/Game/Ash/Systems/Combat/AC_AshBandit.AC_AshBandit_C")))
      (bind h (Utilities|Casting|CastToBP_Character_Human :Object Ziel))
      (bind jetzt (Utilities|Time|GetGameTimeinSeconds))
      (bind alt (select (> (- jetzt (Class|ACAshBandit|GetBlockTrefferZeit :self ab)) 3.0) 0.0 (Class|ACAshBandit|GetBlockTreffer :self ab)))
      ; Reihenfolge wichtig: Rechen-Knoten werden bei jeder Verwendung neu ausgewertet – erst Zähler speichern, dann Zeit, dann den
      ; gespeicherten Wert prüfen (sonst rechnete die Prüfung mit dem schon erhöhten Zähler nochmal +1 – Bruch beim 2. Treffer)
      (if (Class|BPCharacterBase|GetIsBlocking :self h)
        (Class|ACAshBandit|SetBlockTreffer :self ab :BlockTreffer (+ alt Faktor))
        (Class|ACAshBandit|SetBlockTrefferZeit :self ab :BlockTrefferZeit jetzt)
        (if (>= (Class|ACAshBandit|GetBlockTreffer :self ab) 3.0)
          (Class|ACAshBandit|SetBlockTreffer :self ab :BlockTreffer 0.0)
          ; Deckung sofort weg: Wunsch (ShouldBlocking) und Zustand (IsBlocking) – sonst zählt dieser Treffer noch als geblockt
          (Interactions|Combat|SetBlockingMode :self h :NewBlocking false)
          (Class|BPCharacterBase|SetIsBlocking :self h :IsBlocking false)
          (CallFunction|AshTaumeln :Ziel Ziel :Sekunden Sekunden))))
    (:CastFailed)))`);
  await compile(BFL, false);
  await writeFn(BFL, "AshRueckstoss", [], `(fn AshRueckstoss (DamageCauser HitInfo)
  (bind (b0 b1 t d hloc ip n inn pm ziel) (Collision|BreakHitResult HitInfo))
  (Utilities|Casting|CastToBP_AshPlayerCharacter :Object DamageCauser
    (:then
      (bind p (Utilities|Casting|CastToBP_AshPlayerCharacter :Object DamageCauser))
      (Utilities|Casting|CastToCharacter :Object ziel
        (:then
          (bind z (Utilities|Casting|CastToCharacter :Object ziel))
          (bind kampf (Class|BPAshPlayerCharacter|GetAshKampf :self p))
          (CallFunction|AshTrefferFXAusloesen :Ziel z)
          (CallFunction|AshTrefferRichtung :Ziel z :Angreifer p)
          (CallFunction|AshBlockZaehlen :Ziel z :Faktor (Class|ACAshKampf|GetAshSchadenFaktor :self kampf) :Sekunden (Class|BPAshPlayerCharacter|GetAshBlockBruch :self p))
          (if (Class|BPAshPlayerCharacter|GetAshWummsAn :self p)
            ; S7even 15.10.: leichte Schläge (Faktor 1: Jab, Kombo, Schwert) nur AshRueckstossLeicht, sonst AshRueckstoss × Faktor
            (bind f (Class|ACAshKampf|GetAshSchadenFaktor :self kampf))
            (Class|ACAshKampf|RueckstossStarten :self kampf :Ziel z :Weite (select (<= f 1.0) (Class|BPAshPlayerCharacter|GetAshRueckstossLeicht :self p) (* (Class|BPAshPlayerCharacter|GetAshRueckstoss :self p) f)))
            (if (> f 1.0)
              (CallFunction|AshTaumeln :Ziel z :Sekunden (Class|BPAshPlayerCharacter|GetAshTaumeln :self p)))))
        (:CastFailed)))
    (:CastFailed
      ; 15.10. (Liste A4 Nachtrag): andere Verursacher (Pfeil, Bandit trifft Wolf …): Blut/Funken + Schmerzlaut + Richtungs-Zucken,
      ; aber kein Rückstoß/Block-Zählen (die hängen am Faust-Schaden des Spielers)
      (Utilities|Casting|CastToCharacter :Object ziel
        (:then
          (bind z2 (Utilities|Casting|CastToCharacter :Object ziel))
          (CallFunction|AshTrefferFXAusloesen :Ziel z2)
          (CallFunction|AshTrefferRichtung :Ziel z2 :Angreifer DamageCauser))
        (:CastFailed)))))`);
  await compile(BFL, false);
  const EN = "/Game/Ash/Characters/Enemies";
  for (const bp of [`${EN}/BP_AshEnemy_Bandit_Base.BP_AshEnemy_Bandit_Base`, `${EN}/BP_AshEnemy_Wolf.BP_AshEnemy_Wolf`]) {
    const graph = { refPath: `${bp}:CheckBlocking` };
    const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
    const nodes = [];
    for (const n of await call("find_nodes", { graph, title: "" })) nodes.push([n, await info(n)]);
    if (nodes.find(([, i]) => /AshRueckstoss/.test(i.type_id ?? ""))) { console.log(`ASH-KAMPF ${short(bp)}: Rückstoß schon eingehängt`); continue; }
    const [entry, ei] = nodes.find(([n]) => /FunctionEntry/.test(n.refPath));
    const thenPin = ei.output_pins.find(p => p.name === "then");
    const erster = (thenPin.connected_pins ?? [])[0];
    if (!erster) throw new Error(`${short(bp)}: Eingang hat keinen Folgeknoten ${JSON.stringify(thenPin)}`);
    const n = await call("create_node", { graph, type_id: "Class|BFLAshWorld|AshRueckstoss", pos: { x: 200, y: -250 } });
    const ni = await info(n);
    const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
    const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
    await call("break_pins", { output_pin: pin(entry, "out", idx(ei.output_pins, "then")), input_pin: erster });
    await call("connect_pins", { output_pin: pin(entry, "out", idx(ei.output_pins, "then")), input_pin: pin(n, "in", idx(ni.input_pins, "execute")) });
    await call("connect_pins", { output_pin: pin(n, "out", idx(ni.output_pins, "then")), input_pin: erster });
    await call("connect_pins", { output_pin: pin(entry, "out", idx(ei.output_pins, "DamageCauser")), input_pin: pin(n, "in", idx(ni.input_pins, "DamageCauser")) });
    await call("connect_pins", { output_pin: pin(entry, "out", idx(ei.output_pins, "HitInfo")), input_pin: pin(n, "in", idx(ni.input_pins, "HitInfo")) });
    await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false });
    console.log(`ASH-KAMPF ${short(bp)}: Rückstoß vorn in CheckBlocking eingehängt`);
    console.log((await call("read_graph_dsl", { graph })).split("\n").slice(0, 4).join("\n"));
  }
}

if (STEPS.includes("trefferfx")) {
  // Treffer-Effekt am getroffenen Gegner, auf jedem Rechner (Ereignis AshTrefferFX = Multicast, danach
  // „node Tools/ash_rpc.mjs <BP> AshTrefferFX --multicast“). Blockt der Gegner gerade -> Funken (P_Sparks_E), sonst Blut
  // (P_Blood_Splat_Cone) – beide aus Realistic Starter VFX Pack Vol2 (Fab, im Lager; Kopie in Ash/Content/Vendor, 14 Dateien).
  // Brusthöhe, 25 cm zum Angreifer hin (der Gegner schaut beim Treffer meist zu ihm), Sprührichtung vom Angreifer weg.
  // Vor „rueckstoss“ laufen lassen (AshRueckstoss ruft AshTrefferFX über BFL_AshWorld.AshTrefferFXAusloesen).
  const EN = "/Game/Ash/Characters/Enemies";
  const VFX = "/Game/Vendor/Realistic_Starter_VFX_Pack_Vol2/Particles";
  const KLIRR = "/Game/Vendor/RealisticSwordSoundEffects/Cues/Sword_Attack/Sword_Attack_";
  for (const bp of [`${EN}/BP_AshEnemy_Bandit_Base.BP_AshEnemy_Bandit_Base`, `${EN}/BP_AshEnemy_Wolf.BP_AshEnemy_Wolf`]) {
    await writeFn(bp, "AshTrefferFXSpielen", [], `(fn AshTrefferFXSpielen ()
  (bind ort (+ (Transformation|GetActorLocation) (+ (* (Transformation|GetActorForwardVector) 25.0) (Math|Vector|MakeVector 0.0 0.0 30.0))))
  (bind rot (Math|Rotator|MakeRotfromX (* (Transformation|GetActorForwardVector) -1.0)))
  (bind klirr (Math|Random|RandomIntegerinRange 0 2))
  (if (Variables|State|Interactions|GetIsBlocking)
    (Effects|SpawnEmitteratLocation :EmitterTemplate "${VFX}/Sparks/P_Sparks_E.P_Sparks_E" :Location ort :Rotation rot)
    ; 15.10.: Klingen-Klirren beim Block (Realistic Sword Sound Effects, zufällig eins von drei)
    (if (== klirr 0)
      (Audio|PlaySoundatLocation :Sound "${KLIRR}3_Cue.Sword_Attack_3_Cue" :Location ort)
      (elif (== klirr 1)
        (Audio|PlaySoundatLocation :Sound "${KLIRR}7_Cue.Sword_Attack_7_Cue" :Location ort)
        (else
          (Audio|PlaySoundatLocation :Sound "${KLIRR}11_Cue.Sword_Attack_11_Cue" :Location ort))))
    (else
      (Effects|SpawnEmitteratLocation :EmitterTemplate "${VFX}/Blood/P_Blood_Splat_Cone.P_Blood_Splat_Cone" :Location ort :Rotation rot)
      ${/Bandit/.test(bp) ? `; Liste A4: Schmerzlaut (Stimme des Banditen, Schritt „stimme“), nicht bei jedem Treffer
      (if (< (Math|Random|RandomFloat) 0.6)
        (CallFunction|AshStimme :Art 2))` : ""})))`);
    await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false });
    const graph = { refPath: `${bp}:EventGraph` };
    if (!(await call("find_nodes", { graph, title: "AshTrefferFX" })).filter(n => !/CallFunction/.test(n.refPath)).length) {
      const e = await call("add_event", { blueprint: { refPath: bp }, event_name: "AshTrefferFX", position: { x: 0, y: 3200 } });
      const f = await call("create_node", { graph, type_id: "CallFunction|AshTrefferFXSpielen", pos: { x: 400, y: 3200 } });
      const ei = (await call("get_node_infos", { nodes: [e] }))[0], fi = (await call("get_node_infos", { nodes: [f] }))[0];
      const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
      await call("connect_pins", { output_pin: pin(e, "out", ei.output_pins.findIndex(p => p.name === "then")), input_pin: pin(f, "in", fi.input_pins.findIndex(p => p.name === "execute")) });
      console.log(`ASH-KAMPF ${short(bp)}: Ereignis AshTrefferFX angelegt (Multicast: Tools/ash_rpc.mjs … --multicast)`);
    }
    await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false });
  }
}

if (STEPS.includes("landen")) {
  // S7even 15.10.: „beim Springen/Landen kein Geräusch“. ESRPG spielt Sprung-/Lande-Töne je Untergrund über Schritt-Marken
  // (FootstepType Jump/Land) – unsere Lande-Animationen laufen aber in der unsichtbaren Jess-Schicht, und BP_Notify_Footstep spielt
  // nur auf sichtbaren Meshes. Darum: jeder Rechner merkt sich Boden/Luft (InDerLuft) und lässt beim Wechsel die Schritt-Bauteile
  // der Figur einen Jump- bzw. Land-Schritt spielen (Ton je Untergrund aus DT_FootstepPresets). Aufruf aus KameraTick.
  await ensureVars(K, [["InDerLuft", "bool"]]);
  await compile(K, false);
  // Gangart als Zahl (Byte to Enum: 4 = Jump, 5 = Land) – die Kennungen „NewEnumeratorN“ passten nicht (Absprung klang überall gleich).
  // Landen 0,06 s verzögert: im Aufsetz-Bild steht der Fuß der Animation noch über dem Boden, ESRPGs Untergrund-Spur findet nichts.
  const SCHRITT = (fuss, typ) => `(FootstepComponent|Footsteps|TryToPlayFootstep :self c :InFootSocket "${fuss}" :FootstepType (Utilities|Enum|BytetoEnumE_FootstepType ${typ}) :PlaySounds true :SpawnEffects true)`;
  const KOMPS = `(Actor|GetComponentsByClass :self ${FIG} :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_FootstepComponent.BP_FootstepComponent_C")`;
  await writeFn(K, "LandeSchritt", [], `(fn LandeSchritt ()
  (for c ${KOMPS}
    ${SCHRITT("foot_l", 5)}
    ${SCHRITT("foot_r", 5)}))`);
  await writeFn(K, "LandeTick", [], `(fn LandeTick ()
  (bind luft (Movement|IsFalling :self (Class|Character|GetCharacterMovement :self ${FIG})))
  (if (!= luft ${V("InDerLuft")})
    (Variables|Default|SetInDerLuft luft)
    (if luft
      (for c ${KOMPS}
        ${SCHRITT("foot_l", 4)}
        ${SCHRITT("foot_r", 4)})
      (else
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "LandeSchritt" :Time 0.06 :bLooping false)))))`);
  await compile(K, false);
  await writeFn(K, "KameraTick", [], KAMERA_TICK);
  await compile(K, false);
}

// Knoten-Haken vorn in eine vorhandene Funktion einhängen (wie AshRueckstoss): Eingang -> Haken -> bisheriger erster Knoten.
// pins: [[EingangsPin, HakenPin], …]. Wiederholbar (vorhandener Haken wird erkannt).
async function hakenVorn(bp, fn, typeId, pins) {
  const graph = { refPath: `${bp}:${fn}` };
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const nodes = [];
  for (const n of await call("find_nodes", { graph, title: "" })) nodes.push([n, await info(n)]);
  // eigene Funktionen meldet der Editor als „|Name“ statt „CallFunction|Name“ -> am Namensende vergleichen (Review 15.10.: sonst
  // hängte jeder Lauf von blockbruch/blut einen Aufruf mehr ein)
  if (nodes.find(([, i]) => (i.type_id ?? "").split("|").pop() === typeId.split("|").pop())) { console.log(`ASH-KAMPF ${short(bp)}.${fn}: ${typeId} schon eingehängt`); return; }
  const [entry, ei] = nodes.find(([n]) => /FunctionEntry/.test(n.refPath));
  const erster = (ei.output_pins.find(p => p.name === "then").connected_pins ?? [])[0];
  const n = await call("create_node", { graph, type_id: typeId, pos: { x: 200, y: -400 } });
  const ni = await info(n);
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const idx = (ps, name) => { const i = ps.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${ps.map(p => p.name)}`); return i; };
  await call("break_pins", { output_pin: pin(entry, "out", idx(ei.output_pins, "then")), input_pin: erster });
  await call("connect_pins", { output_pin: pin(entry, "out", idx(ei.output_pins, "then")), input_pin: pin(n, "in", idx(ni.input_pins, "execute")) });
  await call("connect_pins", { output_pin: pin(n, "out", idx(ni.output_pins, "then")), input_pin: erster });
  for (const [aus, ein] of pins) await call("connect_pins", { output_pin: pin(entry, "out", idx(ei.output_pins, aus)), input_pin: pin(n, "in", idx(ni.input_pins, ein)) });
  await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false });
  console.log(`ASH-KAMPF ${short(bp)}.${fn}: ${typeId} vorn eingehängt`);
}

if (STEPS.includes("blockbruch")) {
  // Block-Bruch (S7even 15.10., Liste A1). Spieler: im Block (von vorn) reicht die Ausdauer nicht mehr für den Treffer ->
  // Deckung bricht: Block aus, Treffer-Animation, AshBlockBruch s kein neuer Block (BlockAn prüft BlockGesperrtBis); der Treffer geht
  // durch (ESRPG). Haken vorn in BP_AshPlayerCharacter.CheckBlocking (wird von add_combat.mjs neu geschrieben -> danach hier wiederholen).
  // Banditen: Treffer gegen ihren Block zählen (leicht 1, schwer Schadens-Faktor) – ab 3 in 3 s bricht die Deckung (Taumeln wie
  // AshTaumeln, Block aus) und dieser Treffer geht durch; gezählt in BFL_AshWorld.AshRueckstoss (Treffer-Haken der Banditen).
  await ensureVars(CH, [["AshBlockBruch", "float", { category: "Ash|Combat" }]]);
  await compile(CH, false);
  await writeFn(K, "BlockBruch", [], `(fn BlockBruch ()
  ; Server: Deckung bricht
  (CallFunction|BlockAus)
  (Variables|Default|SetBlockGesperrtBis (+ ${NOW} (Class|BPAshPlayerCharacter|GetAshBlockBruch :self ${V("AshFigur")})))
  (bind (gefunden pd) (Interactions|Base|FindInteractionPlayData :self ${FIG} :InteractionHandle (Class|BPCharacterPlayer|GetDefaultHitReactionAnim :self ${FIG})))
  (bind (montage anim) (Utilities|Struct|BreakSTRInteractionPlayData pd))
  (if gefunden
    (Interactions|Base|TryPlayMontageorAnimation :self ${FIG} :MontagePlayData montage :AnimationPlayData anim)))`);
  await compile(K, false);
  if (!(await graphNames(CH)).includes("AshBlockBruchPruefen")) {
    await call("add_function_graph", { blueprint: { refPath: CH }, graph_name: "AshBlockBruchPruefen" });
    await call("add_object_function_param", { graph: { refPath: `${CH}:AshBlockBruchPruefen` }, param_name: "DamageCauser", object_class: { refPath: "/Script/Engine.Actor" }, input_param: true });
  }
  await writeFn(CH, "AshBlockBruchPruefen", [], `(fn AshBlockBruchPruefen (DamageCauser)
  ; Server, vor ESRPGs Block-Prüfung: im Faust-Block, von vorn, Treffer einer Figur, Ausdauer reicht nicht -> Block-Bruch.
  ; Review 15.10.: nur der Faust-Block (Blockt) – den Waffen-Block löst BlockAus nicht (Waffen-Kapitel); im Parade-Fenster nie
  ; (Parade kostet keine Ausdauer, Spec §6) – gleiche Rechnung wie CheckBlocking (add_combat.mjs „fresh“)
  (bind frisch (and (<= (- (Utilities|Time|GetGameTimeinSeconds) (Variables|Ash|Combat|GetAshBlockStart)) (Variables|Ash|Combat|GetParryWindow))
                    (>= (- (Variables|Ash|Combat|GetAshBlockStart) (Variables|Ash|Combat|GetAshBlockEnd)) (Variables|Ash|Combat|GetParryLockout))))
  (bind vorn (<= (CallFunction|AshAngleTo :Other DamageCauser) (* 0.5 (Variables|Ash|Combat|GetBlockConeDegrees))))
  (bind figur (Utilities|ClassIsChildOf (Utilities|GetClass DamageCauser) "/Script/Engine.Pawn"))
  (if (and (and (and (Class|ACAshKampf|GetBlockt :self (Variables|Default|GetAshKampf)) (not frisch)) (and vorn figur)) (< (Variables|State|Energy|GetEnergy) (Variables|Ash|Combat|GetBlockStaminaCost)))
    (Class|ACAshKampf|BlockBruch :self (Variables|Default|GetAshKampf))))`);
  await compile(CH, false);
  await hakenVorn(CH, "CheckBlocking", "CallFunction|AshBlockBruchPruefen", [["DamageCauser", "DamageCauser"]]);
  // Banditen: Zähler am Bandit-Bauteil
  const AB = "/Game/Ash/Systems/Combat/AC_AshBandit.AC_AshBandit";
  await ensureVars(AB, [["BlockTreffer", "float"], ["BlockTrefferZeit", "float"]]);
  await call("compile_blueprint", { blueprint: { refPath: AB }, warnings_as_errors: false });
}


if (STEPS.includes("standfest")) {
  // S7even 15.10. („nach einem Treffer Animation, dann ein paar Schläge keine, beim 4. wieder“ -> „jeder Schlag + Standfestigkeit“):
  // statt fester Abklingzeit (HitReactCooldown 2,5 s) reagiert der Bandit auf jeden Treffer; nach StandfestNach Reaktionen, die
  // jeweils höchstens StandfestFenster s auseinander liegen, ist er StandfestSekunden standfest (keine Reaktion, KI frei -> schlägt
  // zurück, Stil Crimson Desert). Ersetzt AC_AshBandit.AllowHitReaction (gebaut in add_bandit.mjs; nach dessen Neulauf wiederholen).
  // Werte: Tools/rueckstoss_setup.py. HitReactCooldown nutzen Banditen nicht mehr (Wölfe: eigene Logik in AC_AshWolf).
  const AB = "/Game/Ash/Systems/Combat/AC_AshBandit.AC_AshBandit";
  const combat = { category: "Ash|Combat" };
  await ensureVars(AB, [["StandfestNach", "float", combat], ["StandfestFenster", "float", combat], ["StandfestSekunden", "float", combat],
    ["ReaktionsZahl", "float"], ["StandfestBis", "float"]]);
  await call("compile_blueprint", { blueprint: { refPath: AB }, warnings_as_errors: false });
  const G = n => `(Variables|Ash|Combat|Get${n})`;
  await writeFn(AB, "AllowHitReaction", [["Allowed", "bool", "out"]], `(fn AllowHitReaction ()
  ; Server, bei jedem nicht geblockten Treffer. Erst Zahl speichern, dann Zeit, dann die gespeicherte Zahl prüfen (Rechen-Knoten
  ; werden bei jeder Verwendung neu ausgewertet).
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (if (< now (Variables|Default|GetStandfestBis))
    (return false)
    (else
      (Variables|Default|SetReaktionsZahl (select (> (- now (Variables|Default|GetLastHitReact)) ${G("StandfestFenster")}) 1.0 (+ (Variables|Default|GetReaktionsZahl) 1.0)))
      (Variables|Default|SetLastHitReact now)
      (if (>= (Variables|Default|GetReaktionsZahl) ${G("StandfestNach")})
        (Variables|Default|SetStandfestBis (+ now ${G("StandfestSekunden")}))
        (Variables|Default|SetReaktionsZahl 0.0)
        (return true)
        (else
          (return true))))))`);
  await compile(AB);
}

if (STEPS.includes("blut")) {
  // Blutlache (S7even 15.10.: „unter dem Gegner langsam eine Blutlache, nicht immer gleich“ – Tod + schwer verletzt).
  // Läuft auf jedem Rechner für sich (nur Optik): der erste Treffer startet in AshTrefferFXSpielen (Multicast) den Takt BlutTick.
  // Tot -> 3 Lachen-Stücke (MI_AshBlutlache) mit zufälliger Lage/Drehung/Größe/Verzerrung wachsen versetzt in ~10 s auf;
  // lebend unter 30 % Leben -> alle 1 s ein kleiner Tropfen (MI_AshBluttropfen, 60 s). Material: Tools/blutlache_setup.py.
  // ponytail: Gegner, die nie einen Nahkampf-Treffer bekommen (z. B. nur Pfeile), bluten nicht – Start dann auch am Pfeil-Haken.
  const EN = "/Game/Ash/Characters/Enemies";
  const B = "/Game/Ash/Systems/Combat/Blut";
  const DECAL = { class: "/Script/Engine.DecalComponent" };
  for (const bp of [`${EN}/BP_AshEnemy_Bandit_Base.BP_AshEnemy_Bandit_Base`, `${EN}/BP_AshEnemy_Wolf.BP_AshEnemy_Wolf`]) {
    await ensureVars(bp, [["BlutLachen", DECAL, { container: "ARRAY" }], ["BlutLacheAb", "float"], ["BlutTropfenAb", "float"], ["BlutTodAb", "float"]]);
    await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false });
    // Boden unter dem Becken (Leiche liegt evtl. nicht auf der Kapsel-Mitte); Fuß-Höhe = Mesh-Ursprung
    const BODEN = `(Math|Vector|MakeVector (.x (Transformation|GetSocketLocation :self (Variables|Character|GetMesh) :InSocketName "pelvis")) (.y (Transformation|GetSocketLocation :self (Variables|Character|GetMesh) :InSocketName "pelvis")) (.z (Transformation|GetWorldLocation :self (Variables|Character|GetMesh))))`;
    const STUECK = r => `(bind d${r} (Rendering|Decal|SpawnDecalatLocation :DecalMaterial "${B}/MI_AshBlutlache.MI_AshBlutlache"
        :DecalSize (Math|Vector|MakeVector 40.0 (Math|Random|RandomFloatinRange :Min ${r === 0 ? "55.0 :Max 85.0" : "30.0 :Max 60.0"}) (Math|Random|RandomFloatinRange :Min ${r === 0 ? "55.0 :Max 85.0" : "30.0 :Max 60.0"}))
        :Location (+ ort (Math|Vector|MakeVector (Math|Random|RandomFloatinRange :Min ${r ? -35 : -10}.0 :Max ${r ? 35 : 10}.0) (Math|Random|RandomFloatinRange :Min ${r ? -35 : -10}.0 :Max ${r ? 35 : 10}.0) 0.0))
        :Rotation (Math|Rotator|MakeRotator :Roll (Math|Random|RandomFloatinRange :Min 0.0 :Max 360.0) :Pitch -90.0 :Yaw 0.0) :LifeSpan 240.0))
      (Transformation|SetWorldScale3D :self d${r} :NewScale (Math|Vector|MakeVector 1.0 0.05 0.05))
      (Rendering|Components|Decal|SetFadeOut :self d${r} :StartDelay 225.0 :Duration 15.0 :DestroyOwnerAfterFade false)
      (Utilities|Array|Add (Variables|Default|GetBlutLachen) d${r})`;
    await writeFn(bp, "BlutLacheStarten", [], `(fn BlutLacheStarten ()
      (bind ort ${BODEN})
      (Variables|Default|SetBlutLacheAb (Utilities|Time|GetGameTimeinSeconds))
      (Utilities|Array|Clear (Variables|Default|GetBlutLachen))
      ${STUECK(0)}
      ${STUECK(1)}
      ${STUECK(2)})`);
    // Stück i wächst ab i × 1,5 s in 10 s weich auf (0,05 -> 1); nach 16 s Takt aus
    const WACHS = i => `(Transformation|SetWorldScale3D :self (Utilities|Array|Get(acopy) (Variables|Default|GetBlutLachen) ${i})
        :NewScale (Math|Vector|MakeVector 1.0 (+ 0.05 (* 0.95 (- 1.0 (* (- 1.0 (Math|Float|Clamp(Float) (/ (- alter ${i * 1.5}) 10.0) 0.0 1.0)) (- 1.0 (Math|Float|Clamp(Float) (/ (- alter ${i * 1.5}) 10.0) 0.0 1.0)))))) (+ 0.05 (* 0.95 (- 1.0 (* (- 1.0 (Math|Float|Clamp(Float) (/ (- alter ${i * 1.5}) 10.0) 0.0 1.0)) (- 1.0 (Math|Float|Clamp(Float) (/ (- alter ${i * 1.5}) 10.0) 0.0 1.0))))))))`;
    await writeFn(bp, "BlutWachsen", [], `(fn BlutWachsen ()
      (bind alter (- (Utilities|Time|GetGameTimeinSeconds) (Variables|Default|GetBlutLacheAb)))
      ${WACHS(0)}
      ${WACHS(1)}
      ${WACHS(2)}
      (if (> alter 16.0)
        (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "BlutTick")))`);
    await writeFn(bp, "BlutTropfen", [], `(fn BlutTropfen ()
      (Variables|Default|SetBlutTropfenAb (Utilities|Time|GetGameTimeinSeconds))
      (bind t (Rendering|Decal|SpawnDecalatLocation :DecalMaterial "${B}/MI_AshBluttropfen.MI_AshBluttropfen"
        :DecalSize (Math|Vector|MakeVector 30.0 (Math|Random|RandomFloatinRange :Min 8.0 :Max 18.0) (Math|Random|RandomFloatinRange :Min 8.0 :Max 18.0))
        :Location (+ ${BODEN} (Math|Vector|MakeVector (Math|Random|RandomFloatinRange :Min -20.0 :Max 20.0) (Math|Random|RandomFloatinRange :Min -20.0 :Max 20.0) 0.0))
        :Rotation (Math|Rotator|MakeRotator :Roll (Math|Random|RandomFloatinRange :Min 0.0 :Max 360.0) :Pitch -90.0 :Yaw 0.0) :LifeSpan 60.0))
      (Rendering|Components|Decal|SetFadeOut :self t :StartDelay 50.0 :Duration 10.0 :DestroyOwnerAfterFade false))`);
    await writeFn(bp, "BlutTick", [], `(fn BlutTick ()
      ; Lache erst 1,5 s nach dem Tod: bis dahin fällt/rutscht die Leiche noch (Kontrollbild 15.10.: Lache lag 2 m daneben)
      (if (not (Variables|State|Interactions|GetIsAlive))
        (if (== (Variables|Default|GetBlutTodAb) 0.0)
          (Variables|Default|SetBlutTodAb (Utilities|Time|GetGameTimeinSeconds))
          ${/Bandit/.test(bp) ? "(CallFunction|AshStimme :Art 3)" : ""}
          (else
            (if (== (Variables|Default|GetBlutLacheAb) 0.0)
              (if (> (- (Utilities|Time|GetGameTimeinSeconds) (Variables|Default|GetBlutTodAb)) 1.5)
                (CallFunction|BlutLacheStarten))
              (else
                (CallFunction|BlutWachsen)))))
        (else
          (if (and (< (Variables|State|Health|GetHealth) (* 0.3 (Variables|State|Health|GetMaxHealth))) (> (- (Utilities|Time|GetGameTimeinSeconds) (Variables|Default|GetBlutTropfenAb)) 1.0))
            (CallFunction|BlutTropfen)))))`);
    await writeFn(bp, "BlutStart", [], `(fn BlutStart ()
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "BlutTick" :Time 0.25 :bLooping true)
      ; S7even 15.10.: Blut unter dem Toten, nicht darüber -> Körper (alle Mesh-Teile) nimmt keine Decals an
      (for comp (Actor|GetComponentsByClass :self self :ComponentClass "/Script/Engine.SkeletalMeshComponent")
        (bind prim (Utilities|Casting|CastToPrimitiveComponent :Object comp)
          (:then
            (Rendering|SetReceivesDecals :self prim :bNewReceivesDecals false))
          (:CastFailed))))`);
    await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false });
    // Start: vorn in AshTrefferFXSpielen (läuft per Multicast auf allen Rechnern; nach Neulauf von „trefferfx“ diesen Schritt wiederholen)
    await hakenVorn(bp, "AshTrefferFXSpielen", "CallFunction|BlutStart", []);
  }
}

if (STEPS.includes("stimme")) {
  // Liste A4 (S7even 15.10.): Stimme – Anstrengung (1) beim Schlag, Schmerz (2) bei Treffer, Tod (3). Human Vocalizations (Fab, Lager),
  // Listen je Figur-Klasse (AshStimmeAnstrengung/-Schmerz/-Tod, Kategorie Ash|Stimme) füllt Tools/stimmen_setup.py.
  // Spieler: StimmeTick (aus KameraTick, jeder Rechner) erkennt selbst: neuer Schlag (Schlag ist repliziert; schwer immer, leicht 30 %),
  // Leben fällt um >= 3 (Schmerz, höchstens alle 0,8 s), lebt -> tot (Tod). Banditen: Schmerz in AshTrefferFXSpielen (Multicast),
  // Tod in BlutTick – darum danach „trefferfx“ und „blut“ neu laufen lassen. Luftzug: kampf_setup.py schwung (Ton-Marken).
  const stimme = { container: "ARRAY", category: "Ash|Stimme" };
  const SND = { class: "/Script/Engine.SoundBase" };
  const SPIEL = (liste, wer) => `(if (> (Utilities|Array|Length ${liste}) 0)
          (Audio|PlaySoundatLocation :Sound (Utilities|Array|Get(acopy) ${liste} (Math|Random|RandomIntegerinRange 0 (- (Utilities|Array|Length ${liste}) 1)))
            :Location (+ (Transformation|GetActorLocation :self ${wer}) (Math|Vector|MakeVector 0.0 0.0 60.0))))`;
  const EN = "/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base.BP_AshEnemy_Bandit_Base";
  for (const bp of [CH, EN]) {
    await ensureVars(bp, [["AshStimmeAnstrengung", SND, stimme], ["AshStimmeSchmerz", SND, stimme], ["AshStimmeTod", SND, stimme]]);
    await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: false });
  }
  // Bandit: AshStimme(Art)
  if (!(await graphNames(EN)).includes("AshStimme")) {
    await call("add_function_graph", { blueprint: { refPath: EN }, graph_name: "AshStimme" });
    await call("add_function_param", { graph: { refPath: `${EN}:AshStimme` }, param_name: "Art", param_type: "int", input_param: true });
  }
  const L = n => `(Variables|Ash|Stimme|GetAshStimme${n})`;
  await writeFn(EN, "AshStimme", [], `(fn AshStimme (Art)
      (if (== Art 1)
        ${SPIEL(L("Anstrengung"), "self")}
        (elif (== Art 2)
          ${SPIEL(L("Schmerz"), "self")}
          (else
            ${SPIEL(L("Tod"), "self")}))))`);
  await call("compile_blueprint", { blueprint: { refPath: EN }, warnings_as_errors: false });
  // Banditen-Anstrengung beim eigenen Angriff (15.10.): Tick (jeder Rechner, hinter dem Eltern-Tick) erkennt den Beginn von IsAttacking
  // (ESRPG-Marke, läuft mit der Montage überall) -> in 50 % ein Anstrengungslaut
  await ensureVars(EN, [["AshStimmeAngriff", "bool"], ["AshStimmeNeu", "bool"]]);
  await call("compile_blueprint", { blueprint: { refPath: EN }, warnings_as_errors: false });
  await writeFn(EN, "AshStimmeTick", [], `(fn AshStimmeTick ()
      ; erst den neuen Wert gegen den alten prüfen und merken (Art), dann den alten nachziehen – Rechen-Knoten werten neu aus
      (bind greift (Variables|State|Interactions|GetIsAttacking))
      (bind neu (and (and greift (not (Variables|Default|GetAshStimmeAngriff))) (< (Math|Random|RandomFloat) 0.5)))
      (Variables|Default|SetAshStimmeNeu neu)
      (Variables|Default|SetAshStimmeAngriff greift)
      (if (Variables|Default|GetAshStimmeNeu)
        (CallFunction|AshStimme :Art 1)))`);
  await call("compile_blueprint", { blueprint: { refPath: EN }, warnings_as_errors: false });
  {
    const eg = { refPath: `${EN}:EventGraph` };
    const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
    const alle = [];
    for (const n of await call("find_nodes", { graph: eg, title: "" })) alle.push([n, await info(n)]);
    if (alle.some(([, i]) => (i.type_id ?? "").split("|").pop() === "AshStimmeTick")) console.log("ASH-KAMPF Bandit-Tick: AshStimmeTick schon eingehängt");
    else {
      const [tick, ti] = alle.find(([, i]) => /CallParentFunction/.test(i.type_id ?? "") && /Tick/i.test(JSON.stringify(i.input_pins)))
        ?? alle.find(([n]) => /CallParentFunction_1$/.test(n.refPath));
      const thenOut = ti.output_pins.findIndex(p => p.name === "then");
      const weiter = (ti.output_pins[thenOut].connected_pins ?? [])[0];
      const neu = await call("create_node", { graph: eg, type_id: "CallFunction|AshStimmeTick", pos: { x: 700, y: 400 } });
      const ni = await info(neu);
      const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
      if (weiter) await call("break_pins", { output_pin: pin(tick, "out", thenOut), input_pin: weiter });
      await call("connect_pins", { output_pin: pin(tick, "out", thenOut), input_pin: pin(neu, "in", ni.input_pins.findIndex(p => p.name === "execute")) });
      if (weiter) await call("connect_pins", { output_pin: pin(neu, "out", ni.output_pins.findIndex(p => p.name === "then")), input_pin: weiter });
      console.log("ASH-KAMPF Bandit-Tick: AshStimmeTick hinter dem Eltern-Tick eingehängt", weiter ? "(Rest umgehängt)" : "");
    }
    await call("compile_blueprint", { blueprint: { refPath: EN }, warnings_as_errors: false });
  }
  // Spieler: StimmeTick/StimmeSpielen in AC_AshKampf
  await ensureVars(K, [["StimmeArt", "int"], ["StimmeSchlag", "int"], ["StimmeLeben", "float"], ["StimmeLebt", "bool"], ["StimmeZeit", "float"], ["StimmeLetzte", "int"]]);
  await compile(K, false);
  const P = n => `(Class|BPAshPlayerCharacter|GetAshStimme${n} :self f)`;
  await writeFn(K, "StimmeSpielen", [], `(fn StimmeSpielen ()
  (Variables|Default|SetStimmeZeit ${NOW})
  (Variables|Default|SetStimmeLetzte ${V("StimmeArt")})   ; bleibt stehen (StimmeArt setzt der Takt jedes Bild neu) – für Prüfungen
  (Utilities|Casting|CastToBP_AshPlayerCharacter :Object ${FIG}
    (:then
      (bind f (Utilities|Casting|CastToBP_AshPlayerCharacter :Object ${FIG}))
      (if (== ${V("StimmeArt")} 1)
        ${SPIEL(P("Anstrengung"), "f")}
        (elif (== ${V("StimmeArt")} 2)
          ${SPIEL(P("Schmerz"), "f")}
          (else
            ${SPIEL(P("Tod"), "f")}))))
    (:CastFailed)))`);
  await writeFn(K, "StimmeTick", [], `(fn StimmeTick ()
  ; jeder Rechner. Erst Art aus den alten Werten bestimmen und speichern, dann die alten Werte nachziehen (Rechen-Knoten werden bei
  ; jeder Verwendung neu ausgewertet).
  (bind leben (Class|BPCharacterBase|GetHealth :self ${FIG}))
  (bind lebt (Class|BPCharacterBase|GetIsAlive :self ${FIG}))
  (bind schlag ${V("Schlag")})
  (Variables|Default|SetStimmeArt
    (select (and ${V("StimmeLebt")} (not lebt)) 3
      (select (and lebt (and (< leben (- ${V("StimmeLeben")} 3.0)) (> (- ${NOW} ${V("StimmeZeit")}) 0.8))) 2
        (select (and (and (> schlag 0) (!= schlag ${V("StimmeSchlag")})) (or (>= schlag 5) (< (Math|Random|RandomFloat) 0.3))) 1 0))))
  (Variables|Default|SetStimmeLebt lebt)
  (Variables|Default|SetStimmeLeben leben)
  (Variables|Default|SetStimmeSchlag schlag)
  (if (> ${V("StimmeArt")} 0)
    (CallFunction|StimmeSpielen)))`);
  await compile(K, false);
  await writeFn(K, "KameraTick", [], KAMERA_TICK);
  await compile(K, false);
}


// BFL_AshWorld.AshAufheben (Schritt handlungen; Schritt aufheben schreibt nur diese Funktion – handlungen schreibt auch Ufer/Handlung neu)
const AUFHEBEN = `(fn AshAufheben (Spieler Gegenstand)
  (Utilities|Casting|CastToCharacter :Object (Pawn|GetControlledPawn :self Spieler)
    (:then
      (bind ch (Utilities|Casting|CastToCharacter :Object (Pawn|GetControlledPawn :self Spieler)))
      (bind h (- (.z (Transformation|GetActorLocation :self Gegenstand)) (.z (Transformation|GetWorldLocation :self (Class|Character|GetMesh :self ch)))))
      ; S7even 19.10.: „wenn ich was aufhebe und mich direkt bewege, gleitet er über den Boden“ – Ganzkörper-Aufheben nur im Stand; bis
      ; AshAufhebenBis bricht BP_AshPlayerCharacter.AshAufhebenLos es ab, sobald die Figur läuft (der Gegenstand ist da schon aufgehoben)
      (bind ash (Utilities|Casting|CastToBP_AshPlayerCharacter :Object ch))
      (if (< (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self ch)) 60.0)
      (Class|BPAshPlayerCharacter|SetAshAufhebenBis :self ash :AshAufhebenBis (+ (Utilities|Time|GetGameTimeinSeconds) 2.5))
      ; S7even 15.10.: Simple Survival Pack, stehend/geduckt je nach Höhe über den Füßen; über 150 cm ohne Animation
      (if (Class|Character|GetIsCrouched :self ch)
        (if (< h 25.0)
          (CallFunction|AshHandlung :Figur ch :Zeile "Ash_Aufheben_Duck_Boden")
          (elif (< h 150.0)
            (CallFunction|AshHandlung :Figur ch :Zeile "Ash_Aufheben_Duck_Hoch")))
        (else
          (if (< h 50.0)
            (CallFunction|AshHandlung :Figur ch :Zeile "Ash_Aufheben_Boden")
            (elif (< h 150.0)
              (CallFunction|AshHandlung :Figur ch :Zeile "Ash_Aufheben_Hoch")))))))
    (:CastFailed)))`;
if (STEPS.includes("aufheben")) {
  const BFL = "/Game/Ash/Core/BFL_AshWorld.BFL_AshWorld";
  await compile(BFL, false);
  await writeFn(BFL, "AshAufheben", [], AUFHEBEN);
  await compile(BFL, false);
  console.log("ASH-KAMPF aufheben: AshAufheben geschrieben");
}

if (STEPS.includes("handlungen")) {
  // Bewegungs-Runde B Punkt 8 (S7even 15.10.): Handlungen mit Free100-Animationen (Zeilen: bewegung_setup.py handlungen).
  // AshHandlung spielt eine Zeile aus DT_AshAnimations_Player auf dem Server (ESRPG verteilt sie an alle). Essen/Trinken aus der
  // Flasche laufen über ESRPGs Gegenstands-Nutzung (Use_Food/Use_Drink) und brauchen hier nichts.
  const BFL = "/Game/Ash/Core/BFL_AshWorld.BFL_AshWorld";
  const DTP = "/Game/Ash/Characters/Animations/DT_AshAnimations_Player.DT_AshAnimations_Player";
  if (!(await graphNames(BFL)).includes("AshHandlung")) {
    await call("add_function_graph", { blueprint: { refPath: BFL }, graph_name: "AshHandlung" });
    await call("add_object_function_param", { graph: { refPath: `${BFL}:AshHandlung` }, param_name: "Figur", object_class: { refPath: "/Script/Engine.Actor" }, input_param: true });
    await call("add_function_param", { graph: { refPath: `${BFL}:AshHandlung` }, param_name: "Zeile", param_type: "name", input_param: true });
  }
  await writeFn(BFL, "AshHandlung", [], `(fn AshHandlung (Figur Zeile)
  (Utilities|Casting|CastToBP_Character_Base :Object Figur
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Base :Object Figur))
      (bind (gef pd) (Interactions|Base|FindInteractionPlayData :self ch :InteractionHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DTP}" :RowName Zeile)))
      (bind (montage anim) (Utilities|Struct|BreakSTRInteractionPlayData pd))
      (if gef
        (Interactions|Base|TryPlayMontageorAnimation :self ch :MontagePlayData montage :AnimationPlayData anim)))
    (:CastFailed)))`);
  await compile(BFL, false);
  // Aufheben (S7even 15.10.: „je nach Höhe“, dann „die 4 aus dem Simple Survival Pack, schleichen und stehen“)
  if (!(await graphNames(BFL)).includes("AshAufheben")) {
    await call("add_function_graph", { blueprint: { refPath: BFL }, graph_name: "AshAufheben" });
    await call("add_object_function_param", { graph: { refPath: `${BFL}:AshAufheben` }, param_name: "Spieler", object_class: { refPath: "/Script/Engine.Controller" }, input_param: true });
    await call("add_object_function_param", { graph: { refPath: `${BFL}:AshAufheben` }, param_name: "Gegenstand", object_class: { refPath: "/Script/Engine.Actor" }, input_param: true });
  }
  await writeFn(BFL, "AshAufheben", [], AUFHEBEN);
  await compile(BFL, false);
  // Ufer: vorn in AC_AshWater.Drink / FillContainers (Server) – nur wenn das Wasser gerade nutzbar ist (sonst Animation bei jedem Druck)
  const ACW = "/Game/Ash/Systems/Water/AC_AshWater.AC_AshWater";
  const WP = { class: "/Game/Ash/Systems/Water/BP_AshWaterVolume.BP_AshWaterVolume_C" };
  const UFER_DAUER = 3.8;
  await writeFn(ACW, "UferDrehFrei", [], `(fn UferDrehFrei ()
  (Class|BPCharacterBase|SetIsBlockRotation :self (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)) :IsBlockRotation false))`);
  for (const [fn, zeile] of [["UferTrinkenAnim", "Ash_Ufer_Trinken"], ["UferFuellenAnim", "Ash_Ufer_Fuellen"]]) {
    if (!(await graphNames(ACW)).includes(fn)) {
      await call("add_function_graph", { blueprint: { refPath: ACW }, graph_name: fn });
      await call("add_object_function_param", { graph: { refPath: `${ACW}:${fn}` }, param_name: "Water", object_class: { refPath: WP.class }, input_param: true });
    }
    // S7even 15.10.: „beim Trinken und Füllen dreht er sich mit WASD“ -> Drehung sperren (ESRPG IsBlockRotation, wie beim Ausweichen),
    // nach UFER_DAUER s wieder frei (FillContainer 4,97 s / Tempo 1,3). ponytail: feste Dauer – bei anderer Animation/Tempo mitziehen
    await writeFn(ACW, fn, [], `(fn ${fn} (Water)
  (if (CallFunction|CanUseWater :Water Water)
    (Class|BFLAshWorld|AshHandlung :Figur (Components|GetOwner) :Zeile "${zeile}")
    (Class|BPCharacterBase|SetIsBlockRotation :self (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)) :IsBlockRotation true)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "UferDrehFrei" :Time ${UFER_DAUER} :bLooping false)))`);
    await call("compile_blueprint", { blueprint: { refPath: ACW }, warnings_as_errors: false });
  }
  await hakenVorn(ACW, "Drink", "CallFunction|UferTrinkenAnim", [["Water", "Water"]]);
  await hakenVorn(ACW, "FillContainers", "CallFunction|UferFuellenAnim", [["Water", "Water"]]);
  // Aufheben: ESRPG BP_Item, Ereignis TryInteract_BPI, Zweig „Release“ (Server) -> vorn AshAufhebenHaken (eigene Funktion im Item)
  const ITEM = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item.BP_Item";
  if (!(await graphNames(ITEM)).includes("AshAufhebenHaken")) {
    await call("add_function_graph", { blueprint: { refPath: ITEM }, graph_name: "AshAufhebenHaken" });
    await call("add_object_function_param", { graph: { refPath: `${ITEM}:AshAufhebenHaken` }, param_name: "Spieler", object_class: { refPath: "/Script/Engine.Controller" }, input_param: true });
  }
  await writeFn(ITEM, "AshAufhebenHaken", [], `(fn AshAufhebenHaken (Spieler)
  (Class|BFLAshWorld|AshAufheben :Spieler Spieler :Gegenstand self))`);
  await call("compile_blueprint", { blueprint: { refPath: ITEM }, warnings_as_errors: false });
  {
    const eg = { refPath: `${ITEM}:EventGraph` };
    const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
    const alle = [];
    for (const n of await call("find_nodes", { graph: eg, title: "" })) alle.push([n, await info(n)]);
    if (alle.some(([, i]) => (i.type_id ?? "").split("|").pop() === "AshAufhebenHaken")) console.log("ASH-KAMPF BP_Item: Aufheben-Haken schon da");
    else {
      const [ev, evi] = alle.find(([, i]) => /TryInteract_BPI/.test(i.type_id ?? ""));
      const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
      const evThen = evi.output_pins.findIndex(p => p.name === "then");
      // Ereignis -> (…) -> Branch(Release): den Branch finden, an dem Release hängt
      const relOut = evi.output_pins.findIndex(p => p.name === "Release");
      const zielBranch = (evi.output_pins[relOut].connected_pins ?? []).map(c => alle.find(([n]) => n.refPath === c.node.refPath)).find(x => x && /Branch|IfThenElse/i.test(x[1].type_id ?? ""));
      if (!zielBranch) throw new Error("BP_Item: Branch(Release) nicht gefunden");
      const [br, bri] = zielBranch;
      const brThen = bri.output_pins.findIndex(p => p.name === "then");
      const weiter = (bri.output_pins[brThen].connected_pins ?? [])[0];
      const neu = await call("create_node", { graph: eg, type_id: "CallFunction|AshAufhebenHaken", pos: { x: 900, y: 600 } });
      const ni = await info(neu);
      await call("break_pins", { output_pin: pin(br, "out", brThen), input_pin: weiter });
      await call("connect_pins", { output_pin: pin(br, "out", brThen), input_pin: pin(neu, "in", ni.input_pins.findIndex(p => p.name === "execute")) });
      await call("connect_pins", { output_pin: pin(neu, "out", ni.output_pins.findIndex(p => p.name === "then")), input_pin: weiter });
      await call("connect_pins", { output_pin: pin(ev, "out", evi.output_pins.findIndex(p => p.name === "PlayerController")), input_pin: pin(neu, "in", ni.input_pins.findIndex(p => p.name === "Spieler")) });
      console.log("ASH-KAMPF BP_Item: AshAufhebenHaken im Zweig Release eingehängt", evThen);
    }
    await call("compile_blueprint", { blueprint: { refPath: ITEM }, warnings_as_errors: false });
  }
}


// ---- Essential Bow 19.10. (S7even Handtest): Bogen-Kombos wie im Paket. Nahkampf B1..B5 = Attack_01/02/05/07/09 (Taste F),
// Schuss-Kombo S1..S3 (Rollen 16..18) = Attack_10/13/14 auf Linksklick ohne Zielen (Eingabe Schwer=true); der Pfeil fliegt aus AC_AshBogen.
if (STEPS.includes("bogen_schuss")) {
  await writeFn(K, "NaechsteRolle", [["Schwer", "bool"], ["Rolle", "int", "out"]], `(fn NaechsteRolle (Schwer)
  ; frei: Schwer H0, im Sprint Lauf, sonst L1; L1/Lauf -> L2/H1; L2 -> L3/H2; L3 -> L4/H3; danach von vorn; offenes Konter-Fenster -> Konter
  (bind s ${V("Schlag")})
  (bind konter (and (not Schwer) (< ${NOW} ${V("KonterBis")})))
  (bind sprint (and (> (Math|Vector|VectorLength (Transformation|GetVelocity :self ${FIG})) (Variables|Ash|Kampf|GetSprintTempo)) (not ${NACH_AUSWEICHEN})))
  ; Bogen in der Hand: Nahkampf-Kette B1..B5 (11..15); Schwer = Schuss-Kombo S1..S3 (16..18) – jede Art kettet nur in sich
  (bind bogen (>= (Class|ACAshBogen|GetZustand :self (Utilities|Casting|CastToAC_AshBogen :Object (Actor|GetComponentByClass :self ${FIG} :ComponentClass "/Game/Ash/Systems/Combat/AC_AshBogen.AC_AshBogen_C"))) 1))
  (return (select bogen
    (select Schwer (select (and (>= s 16) (< s 18)) (+ s 1) 16) (select (and (>= s 11) (< s 15)) (+ s 1) 11))
    (select konter 10
    (select (== s 0) (select Schwer 5 (select sprint 9 1))
      (select (or (== s 1) (== s 9)) (select Schwer 6 2)
        (select (== s 2) (select Schwer 7 3)
          (select (== s 3) (select Schwer 8 4)
            (select Schwer 5 1)))))))))`);
  await compile(K, false);
  console.log("ASH-KAMPF bogen_schuss: NaechsteRolle mit Schuss-Kombo (Schwer = Schuss bei Bogen)");
}


// ---- 19.10. abends: Bogen-Dreh-Schwelle BogenDrehAb (Wert kampf_setup.py werte), nur DrehTick neu
if (STEPS.includes("bogen_drehab")) {
  await ensureVars(K, [["BogenDrehAb", "float", werte]]);
  await call("compile_blueprint", { blueprint: { refPath: K }, warnings_as_errors: false });
  await writeFn(K, "DrehTick", [], DREHTICK);
  await call("compile_blueprint", { blueprint: { refPath: K }, warnings_as_errors: false });
  console.log("ASH-KAMPF bogen_drehab: Dreh-Schritt mit Bogen ab BogenDrehAb Grad");
}


// ---- Schwert Teil 2 (23.10., Plan docs/superpowers/plans/2026-10-23-schwert-teil2.md): Schwert kämpft über AC_AshKampf wie Faust/Bogen.
// Rollen 19..25 = W1 W2 W3 W4 WH WLauf WKonter (Werte/Zeilen: Tools/schwert_kampf.py). Linksklick mit Schwert -> Leicht (außer
// Hinrichtung/Schleich: ESRPG-Weg über AshLaufAngriff), Rechtsklick -> Schwer (Tools/fix_mallet_toggle.mjs), Strg -> Block wie Faust.
// Danach: node Tools/fix_mallet_toggle.mjs, dann schwert_kampf.py werte (setzt BlockAnim*/HaltungAnim* und verlängert die Felder).
if (STEPS.includes("schwert")) {
  await ensureVars(K, [["BlockAnimFaust", { class: "/Script/Engine.AnimSequence" }, werte], ["HaltungAnimFaust", { class: "/Script/Engine.AnimSequence" }, werte],
    ["BlockAnimSchwert", { class: "/Script/Engine.AnimSequence" }, werte], ["HaltungAnimSchwert", { class: "/Script/Engine.AnimSequence" }, werte]]);
  await compile(K, false);
  await writeFn(K, "NaechsteRolle", [["Schwer", "bool"], ["Rolle", "int", "out"]], `(fn NaechsteRolle (Schwer)
  ; frei: Schwer H0, im Sprint Lauf, sonst L1; L1/Lauf -> L2/H1; L2 -> L3/H2; L3 -> L4/H3; danach von vorn; offenes Konter-Fenster -> Konter
  (bind s ${V("Schlag")})
  (bind konter (and (not Schwer) (< ${NOW} ${V("KonterBis")})))
  (bind sprint (and (> (Math|Vector|VectorLength (Transformation|GetVelocity :self ${FIG})) (Variables|Ash|Kampf|GetSprintTempo)) (not ${NACH_AUSWEICHEN})))
  ; Bogen in der Hand: Nahkampf-Kette B1..B5 (11..15); Schwer = Schuss-Kombo S1..S3 (16..18) – jede Art kettet nur in sich
  (bind bogen (>= (Class|ACAshBogen|GetZustand :self (Utilities|Casting|CastToAC_AshBogen :Object (Actor|GetComponentByClass :self ${FIG} :ComponentClass "/Game/Ash/Systems/Combat/AC_AshBogen.AC_AshBogen_C"))) 1))
  ; Schwert (Haltung SWORD): W1..W4 (19..22) kettet, Schwer WH (23), frei im Sprint WLauf (24, danach W2), Konter-Fenster WKonter (25)
  (bind schwert (Utilities|Enum|Equal(Enum) (Class|BPCharacterPlayer|GetStance :self ${FIG}) (Utilities|Enum|BytetoEnumE_Stance 1)))
  (return (select bogen
    (select Schwer (select (and (>= s 16) (< s 18)) (+ s 1) 16) (select (and (>= s 11) (< s 15)) (+ s 1) 11))
    (select schwert
      (select konter 25
        (select Schwer 23
          (select (and (>= s 19) (< s 22)) (+ s 1)
            (select (== s 24) 20
              (select (and (== s 0) sprint) 24 19)))))
    (select konter 10
    (select (== s 0) (select Schwer 5 (select sprint 9 1))
      (select (or (== s 1) (== s 9)) (select Schwer 6 2)
        (select (== s 2) (select Schwer 7 3)
          (select (== s 3) (select Schwer 8 4)
            (select Schwer 5 1))))))))))`);
  await writeFn(K, "BlockAn", [], `(fn BlockAn ()
  ; Server: ohne Waffe (Stance COMMON) oder mit Schwert (SWORD, Schwert Teil 2), lebt, nicht im Wasser (dort taucht Strg)
  (bind ch ${FIG})
  (bind cm (Class|Character|GetCharacterMovement :self ch))
  (bind st (Class|BPCharacterPlayer|GetStance :self ch))
  ; 15.10.: nach einem Block-Bruch BlockGesperrtBis kein neuer Block
  (if (and (and (and (Class|BPCharacterBase|GetIsAlive :self ch) (not (Movement|IsSwimming :self cm))) (>= ${NOW} ${V("BlockGesperrtBis")}))
           (or (Utilities|Enum|Equal(Enum) st (Utilities|Enum|BytetoEnumE_Stance 0)) (Utilities|Enum|Equal(Enum) st (Utilities|Enum|BytetoEnumE_Stance 1))))
    (Variables|Default|SetBlockt true)
    (Variables|Default|SetHaltung true)
    (Class|BPAshPlayerCharacter|AshSetBlockingMode :self ${V("AshFigur")} :NewBlocking true)))`);
  await writeFn(K, "KameraTick", [], KAMERA_TICK);
  await compile(K, false);
  await writeFn(CH, "AshFaustAngriff", [["Erledigt", "bool", "out"]], `(fn AshFaustAngriff ()
  ; ohne Waffe (COMMON) immer; mit Schwert (SWORD) außer bei Hinrichtung/Schleich (AshHinrichtungArt 1..3 -> ESRPG-Weg, AshLaufAngriff)
  (bind st (Variables|State|Interactions|GetStance))
  (if (or (Utilities|Enum|Equal(Enum) st (Utilities|Enum|BytetoEnumE_Stance 0))
          (and (Utilities|Enum|Equal(Enum) st (Utilities|Enum|BytetoEnumE_Stance 1)) (== (Variables|Default|GetAshHinrichtungArt) 0)))
    (Class|ACAshKampf|Leicht :self (Variables|Default|GetAshKampf))
    (return true)
    (else
      (return false))))`);
  await compile(CH, false);
  console.log("ASH-KAMPF schwert: NaechsteRolle (W-Kette), BlockAn (Schwert), KameraTick (Schleifen je Waffe), AshFaustAngriff (Schwert)");
}

// ---- Schwert Teil 2, Nachtrag (23.10.): mit Schwert endet Block/Kombo nicht mehr (HaltungTick), die Faust-Kampfhaltung (ganzer Körper
// BS_Ash_Fist_Combat) bleibt der Faust vorbehalten; Block-Optik mit Schwert = 9CG-Block-Schleife im Kanal UpperBody (überdeckt die
// ESRPG-Jess-Deckung), Faust weiter im Kanal KampfArme.
if (STEPS.includes("schwert2")) {
  await ensureVars(K, [["OptikSchwert", "bool"]]);
  await compile(K, false);
  await writeFn(K, "HaltungTick", [], `(fn HaltungTick ()
  ; Server: im Kampf (Schlag/Block) bleibt die Haltung HaltungDauer s über das Ende hinaus; Waffe in der Hand beendet sie
  (bind st (Class|BPCharacterPlayer|GetStance :self ${FIG}))
  (bind faust (Utilities|Enum|Equal(Enum) st (Utilities|Enum|BytetoEnumE_Stance 0)))
  (bind schwert (Utilities|Enum|Equal(Enum) st (Utilities|Enum|BytetoEnumE_Stance 1)))
  (Variables|Default|SetHaltungBis (select (or (> ${V("Schlag")} 0) ${V("Blockt")}) (+ ${NOW} (Variables|Ash|Kampf|GetHaltungDauer)) ${V("HaltungBis")}))
  ; Sprinten beendet die Kampfhaltung (zum Weglaufen); sonst wäre die Figur im Sprint zur Kamera gedreht. Kampfhaltung nur mit der Faust.
  (Variables|Default|SetHaltung (and ${V("Haltung")} (not (or (or (not faust) (Class|BPCharacterPlayer|GetShouldSprint :self ${FIG})) (> ${NOW} ${V("HaltungBis")})))))
  ; Bogen-Kapitel 17.10.: Bogen-Schläge (11..15) laufen mit Bogen in der Hand; Schwert Teil 2: Schwert-Block/-Kombo ebenso – nicht beenden.
  ; Ein Faustschlag (1..10) endet mit jeder Waffe, auch dem Schwert (faust_haltung_bew 23.10.: L1 lief nach dem Ziehen weiter)
  (if (or (and (not faust) (and (> ${V("Schlag")} 0) (< ${V("Schlag")} 11))) (and (not (or faust schwert)) ${V("Blockt")}))
    (CallFunction|WaffeGezogen)))`);
  await writeFn(K, "ArmSpielen", [["Neu", "int"]], `(fn ArmSpielen (Neu)
  ; jeder Rechner: 1 Block / 2 Haltung; mit Schwert der Block im Kanal UpperBody (9CG Block_Loop), sonst Kanal KampfArme
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})))
  (bind schwertblock (and (== Neu 1) (Utilities|Enum|Equal(Enum) (Class|BPCharacterPlayer|GetStance :self ${FIG}) (Utilities|Enum|BytetoEnumE_Stance 1))))
  (Variables|Default|SetOptikSchwert schwertblock)
  (if schwertblock
    (Animation|Montage|PlaySlotAnimationasDynamicMontage :self ai :Asset (Variables|Ash|Kampf|GetBlockAnim) :SlotNodeName "UpperBody" :BlendInTime 0.15 :BlendOutTime 0.2 :InPlayRate 1.0 :LoopCount 10000 :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt 0.0)
    (elif (> Neu 0)
      (Animation|Montage|PlaySlotAnimationasDynamicMontage :self ai :Asset (select (== Neu 1) (Variables|Ash|Kampf|GetBlockAnim) (Variables|Ash|Kampf|GetHaltungAnim)) :SlotNodeName "KampfArme" :BlendInTime 0.15 :BlendOutTime 0.2 :InPlayRate 1.0 :LoopCount 10000 :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt 0.0))))`);
  await writeFn(K, "ArmWechsel", [["Neu", "int"]], `(fn ArmWechsel (Neu)
  ; Arm-Schicht (Kanal KampfArme, nur Schlüsselbeine + Hals – Handtest 14.10. Variante B „aufrecht“) auf 0 nichts / 1 Block / 2 Haltung;
  ; lief der Schwert-Block (Kanal UpperBody), den beenden
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})))
  (Animation|Montage|StopSlotAnimation :self ai :InBlendOutTime 0.2 :SlotNodeName "KampfArme")
  (Variables|Default|SetOptikSpielt Neu)
  (if (Variables|Default|GetOptikSchwert)
    (Animation|Montage|StopSlotAnimation :self ai :InBlendOutTime 0.2 :SlotNodeName "UpperBody")
    (CallFunction|ArmSpielen :Neu Neu)
    (else
      (CallFunction|ArmSpielen :Neu Neu))))`);
  await compile(K, false);
  console.log("ASH-KAMPF schwert2: HaltungTick (Schwert bricht nicht ab), ArmSpielen/ArmWechsel (Schwert-Block UpperBody)");
}

// ---- Schwert Teil 2, Nachtrag 2 (23.10.): Starte – Schwert-Konter (25) startet wie der Faust-Konter (10) aus dem gehaltenen Block,
// ein Konter je Parade
if (STEPS.includes("schwert3")) {
  await writeFn(K, "Starte", [["Rolle", "int"]], STARTE);
  await compile(K, false);
  console.log("ASH-KAMPF schwert3: Starte mit Schwert-Konter aus dem Block");
}

// ---- Schwert-Überarbeitung (23.10., S7even „passt alles noch nicht“): mit Schwert in der Hand trägt der Oberkörper immer die 9CG-Kampfhaltung
// (HaltungAnimSchwert = A_Ash_Sword_Idle_Combat, Kanal Shooting, Schleife) – die Einhand-Haltung des Simple Survival Packs hält die Hand anders,
// mit dem 9CG-Griff zeigte die Klinge dort nach hinten. Aus während Schlag, Block (eigene Schleife im Kanal UpperBody) und solange eine
// Montage im Kanal UpperBody läuft (Ziehen/Wegstecken, Oberkörper-Schläge).
if (STEPS.includes("schwert4")) {
  await ensureVars(K, [["OptikHaltung", "bool"]]);
  await compile(K, false);
  await writeFn(K, "ArmOptik", [], `(fn ArmOptik ()
  ; jeder Rechner, nur Optik: Block-Deckung auf den Armen; während eines Schlags nichts (der Schlag zeigt sich selbst).
  ; Die Kampfhaltung der Faust zeigt seit 14.10. abends der ganze Körper (BS_Ash_Fist_Combat). Schwert: Oberkörper-Haltung 2 (9CG).
  ; 24.10. (S7even: „repariere den Griff von Sprint und Block“): Schwert in der Hand nach Kurve AshGriff9CG versetzen (Schritt griff9cg)
  (CallFunction|GriffKurve)
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})))
  (bind schwert (Utilities|Enum|Equal(Enum) (Class|BPCharacterPlayer|GetStance :self ${FIG}) (Utilities|Enum|BytetoEnumE_Stance 1)))
  (bind frei (not (Animation|Montage|IsSlotActive :self ai :SlotNodeName "UpperBody")))
  ; Schwert (Bildserie 23.10.): Montagen derselben Gruppe verdrängen sich (Schlag-Zeilen mit StopAllMontages beenden die Haltung) ->
  ; Haltung aus während des Schlags, aber schon 0,25 s vor seinem Ende wieder an (überblendet das Schlag-Ende, sonst blitzte die
  ; Einhand-Haltung mit falsch liegender Klinge auf); ist sie unterwegs verloren gegangen, neu starten. Faust unverändert.
  ; Teil 3 (schwert5): aufgeladener schwerer Hieb hält an – jeder Rechner setzt das Montage-Tempo selbst
  (CallFunction|LadeOptik)
  (bind s ${V("Schlag")})
  (bind endet (and (> s 0) (>= ${V("SchlagZeit")} (- ${W("WeiterBis", "s")} 0.25))))
  ; 24.10. (S7even: „Beine und Oberkörper bewegen sich anders“; Diagnose animtest_diag_bew: beim Laufen lief oben der Steh-Clip):
  ; laufen die Schwert-Beine (ABP AshSchwertBeine, Bewegungsraum enthält den Steh-Clip), kommt der ganze Körper aus dem Bewegungsraum –
  ; die Oberkörper-Haltung nur noch, wenn die Beine aus GASP kommen (geduckt, Wasser, Luft)
  (bind beine (Class|ABPAshFigur|GetAshSchwertBeine :self (Utilities|Casting|CastToABP_AshFigur :Object ai)))
  (bind will (select schwert
    (select ${V("Blockt")} 1 (select (and (and (or (== s 0) endet) (or frei (Variables|Default|GetOptikSchwert))) (not beine)) 2 0))
    (select (> s 0) 0 (select ${V("Blockt")} 1 0))))
  (bind verloren (and (== will 2) (and (== ${V("OptikSpielt")} 2) (not (Animation|Montage|IsSlotActive :self ai :SlotNodeName "Shooting")))))
  (if (or (!= will ${V("OptikSpielt")}) verloren)
    (CallFunction|ArmWechsel :Neu will)))`);
  await writeFn(K, "ArmSpielen", [["Neu", "int"]], `(fn ArmSpielen (Neu)
  ; jeder Rechner: 1 Block / 2 Haltung; Schwert: Block im Kanal UpperBody (9CG Block_Loop), Haltung im Kanal Shooting (9CG Idle_Combat);
  ; Faust: beides im Kanal KampfArme
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})))
  (bind schwert (Utilities|Enum|Equal(Enum) (Class|BPCharacterPlayer|GetStance :self ${FIG}) (Utilities|Enum|BytetoEnumE_Stance 1)))
  (Variables|Default|SetOptikSchwert (and schwert (== Neu 1)))
  (Variables|Default|SetOptikHaltung (and schwert (== Neu 2)))
  (if (and schwert (== Neu 1))
    (Animation|Montage|PlaySlotAnimationasDynamicMontage :self ai :Asset (Variables|Ash|Kampf|GetBlockAnim) :SlotNodeName "UpperBody" :BlendInTime 0.15 :BlendOutTime 0.2 :InPlayRate 1.0 :LoopCount 10000 :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt 0.0)
    (elif (and schwert (== Neu 2))
      (Animation|Montage|PlaySlotAnimationasDynamicMontage :self ai :Asset (Variables|Ash|Kampf|GetHaltungAnim) :SlotNodeName "Shooting" :BlendInTime 0.2 :BlendOutTime 0.15 :InPlayRate 1.0 :LoopCount 10000 :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt 0.0)
      (elif (> Neu 0)
        (Animation|Montage|PlaySlotAnimationasDynamicMontage :self ai :Asset (select (== Neu 1) (Variables|Ash|Kampf|GetBlockAnim) (Variables|Ash|Kampf|GetHaltungAnim)) :SlotNodeName "KampfArme" :BlendInTime 0.15 :BlendOutTime 0.2 :InPlayRate 1.0 :LoopCount 10000 :BlendOutTriggerTime -1.0 :InTimeToStartMontageAt 0.0)))))`);
  await writeFn(K, "ArmWechsel2", [["Neu", "int"]], `(fn ArmWechsel2 (Neu)
  ; lief die Schwert-Haltung (Kanal Shooting), die beenden; dann Neu spielen
  (if (Variables|Default|GetOptikHaltung)
    (Animation|Montage|StopSlotAnimation :self (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})) :InBlendOutTime 0.15 :SlotNodeName "Shooting")
    (CallFunction|ArmSpielen :Neu Neu)
    (else
      (CallFunction|ArmSpielen :Neu Neu))))`);
  await writeFn(K, "ArmWechsel", [["Neu", "int"]], `(fn ArmWechsel (Neu)
  ; Arm-Schicht (Kanal KampfArme, nur Schlüsselbeine + Hals – Handtest 14.10. Variante B „aufrecht“) auf 0 nichts / 1 Block / 2 Haltung;
  ; lief der Schwert-Block (Kanal UpperBody), den beenden; die Schwert-Haltung (Kanal Shooting) beendet ArmWechsel2
  (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})))
  (Animation|Montage|StopSlotAnimation :self ai :InBlendOutTime 0.2 :SlotNodeName "KampfArme")
  (Variables|Default|SetOptikSpielt Neu)
  (if (Variables|Default|GetOptikSchwert)
    (Animation|Montage|StopSlotAnimation :self ai :InBlendOutTime 0.2 :SlotNodeName "UpperBody")
    (CallFunction|ArmWechsel2 :Neu Neu)
    (else
      (CallFunction|ArmWechsel2 :Neu Neu))))`);
  await compile(K, false);
  console.log("ASH-KAMPF schwert4: Schwert-Oberkörper-Haltung (Kanal Shooting) in ArmOptik/ArmSpielen/ArmWechsel");
}

// ---- Schwert Teil 3 (23.10. abends, Plan docs/superpowers/plans/2026-10-23-schwert-bcd.md, S7even: „Rechtsklick schwere Kombo, gedrückt
// halten aufladen“): schwere Kombo WH -> WH2 -> WH3 (23 -> 26 -> 27); Rechtsklick drücken = Schwer (merkt SchwerGehalten), Loslassen =
// SchwerLos (fix_mallet_toggle.mjs). LadeTick (Server, aus HaltungTick vor dem SchlagZeit-Schritt): erreicht ein schwerer Hieb seinen
// LadePunkt (schwert_kampf.py werte, kurz vor dem Schwung-Moment) und die Taste ist noch gedrückt, steht SchlagZeit still (höchstens
// LadeMax s) und der Schaden steigt bis Faktor × (1 + LadeBonus). LadePause ist repliziert; LadeOptik (jeder Rechner, aus ArmOptik)
// setzt beim Wechsel das Tempo der laufenden Montage auf 0 bzw. 1. Danach: schwert4 --only ArmOptik, fix_mallet_toggle.mjs,
// schwert_kampf.py werte.
if (STEPS.includes("schwert5")) {
  await ensureVars(K, [["SchwerGehalten", "bool"], ["LadeZeit", "float"], ["LadePause", "bool", { rep: "Replicated" }], ["LadeAlt", "bool"],
    ["LadePunkt", "float", liste], ["LadeMax", "float", werte], ["LadeBonus", "float", werte]]);
  await compile(K, false);
  await writeFn(K, "NaechsteRolle", [["Schwer", "bool"], ["Rolle", "int", "out"]], `(fn NaechsteRolle (Schwer)
  ; frei: Schwer H0, im Sprint Lauf, sonst L1; L1/Lauf -> L2/H1; L2 -> L3/H2; L3 -> L4/H3; danach von vorn; offenes Konter-Fenster -> Konter
  (bind s ${V("Schlag")})
  (bind konter (and (not Schwer) (< ${NOW} ${V("KonterBis")})))
  (bind sprint (and (> (Math|Vector|VectorLength (Transformation|GetVelocity :self ${FIG})) (Variables|Ash|Kampf|GetSprintTempo)) (not ${NACH_AUSWEICHEN})))
  ; Bogen in der Hand: Nahkampf-Kette B1..B5 (11..15); Schwer = Schuss-Kombo S1..S3 (16..18) – jede Art kettet nur in sich
  (bind bogen (>= (Class|ACAshBogen|GetZustand :self (Utilities|Casting|CastToAC_AshBogen :Object (Actor|GetComponentByClass :self ${FIG} :ComponentClass "/Game/Ash/Systems/Combat/AC_AshBogen.AC_AshBogen_C"))) 1))
  ; Schwert (Haltung SWORD): W1..W4 (19..22) kettet, schwere Kombo WH -> WH2 -> WH3 -> WH4 (23 -> 26 -> 27 -> 28; WH4 = PS_Combo_C4,
  ; S7even 25.10.: „C4 als vierten Hieb“), frei im Sprint WLauf
  ; (24, danach W2), Konter-Fenster WKonter (25)
  (bind schwert (Utilities|Enum|Equal(Enum) (Class|BPCharacterPlayer|GetStance :self ${FIG}) (Utilities|Enum|BytetoEnumE_Stance 1)))
  (return (select bogen
    (select Schwer (select (and (>= s 16) (< s 18)) (+ s 1) 16) (select (and (>= s 11) (< s 15)) (+ s 1) 11))
    (select schwert
      (select konter 25
        (select Schwer (select (== s 23) 26 (select (== s 26) 27 (select (== s 27) 28 23)))
          (select (and (>= s 19) (< s 22)) (+ s 1)
            (select (== s 24) 20
              (select (and (== s 0) sprint) 24 19)))))
    (select konter 10
    (select (== s 0) (select Schwer 5 (select sprint 9 1))
      (select (or (== s 1) (== s 9)) (select Schwer 6 2)
        (select (== s 2) (select Schwer 7 3)
          (select (== s 3) (select Schwer 8 4)
            (select Schwer 5 1))))))))))`);
  await writeFn(K, "Schwer", [], `(fn Schwer ()
  ; Server: Rechtsklick gedrückt – gehalten merken (Aufladen), Ladezeit von vorn
  (Variables|Default|SetSchwerGehalten true)
  (Variables|Default|SetLadeZeit 0.0)
  (CallFunction|Eingabe :Schwer true))`);
  await writeFn(K, "SchwerLos", [], `(fn SchwerLos ()
  ; Server: Rechtsklick losgelassen – ein angehaltener schwerer Hieb läuft weiter (LadeTick)
  (Variables|Default|SetSchwerGehalten false))`);
  await writeFn(K, "LadeTick", [], `(fn LadeTick ()
  ; Server, jedes Bild vor dem SchlagZeit-Schritt (HaltungTick): schwerer Hieb am LadePunkt + Taste gehalten + Ladezeit übrig -> anhalten
  (bind s ${V("Schlag")})
  (bind dt (Utilities|Time|GetWorldDeltaSeconds))
  (bind lp (select (and (>= s 19) (< s (Utilities|Array|Length (Variables|Ash|Kampf|GetLadePunkt)))) ${W("LadePunkt", "s")} 0.0))
  (bind halten (and (and (Variables|Default|GetSchwerGehalten) (> lp 0.0)) (and (>= ${V("SchlagZeit")} lp) (< ${V("LadeZeit")} (Variables|Ash|Kampf|GetLadeMax)))))
  (Variables|Default|SetLadePause halten)
  (if halten
    (Variables|Default|SetLadeZeit (+ ${V("LadeZeit")} dt))
    (Variables|Default|SetSchlagZeit (- ${V("SchlagZeit")} dt))
    (Variables|Default|SetAshSchadenFaktor (* ${W("Faktor", "s")} (+ 1.0 (* (Variables|Ash|Kampf|GetLadeBonus) (/ ${V("LadeZeit")} (Variables|Ash|Kampf|GetLadeMax))))))))`);
  await writeFn(K, "LadeOptik", [], `(fn LadeOptik ()
  ; jeder Rechner: beim Wechsel von LadePause die laufende Montage (der schwere Hieb) anhalten bzw. fortsetzen.
  ; 23.10. abends (schwert_laden2_bew): Tempo 0 statt Pause ließ die Montage nach langem Halten kurz nach dem Loslassen verschwinden
  (bind p (Variables|Default|GetLadePause))
  (if (!= p (Variables|Default|GetLadeAlt))
    (bind ai (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})))
    (if p
      (Animation|Montage|MontagePause :self ai :Montage (Animation|Montage|GetCurrentActiveMontage :self ai))
      (else
        (Animation|Montage|MontageResume :self ai :Montage (Animation|Montage|GetCurrentActiveMontage :self ai))))
    (Variables|Default|SetLadeAlt p)))`);
  await writeFn(K, "HaltungTick", [], `(fn HaltungTick ()
  ; Server: im Kampf (Schlag/Block) bleibt die Haltung HaltungDauer s über das Ende hinaus; Waffe in der Hand beendet sie
  ; Teil 3: zuerst das Aufladen (hält SchlagZeit an, bevor KampfTick sie weiterzählt)
  (CallFunction|LadeTick)
  (bind st (Class|BPCharacterPlayer|GetStance :self ${FIG}))
  (bind faust (Utilities|Enum|Equal(Enum) st (Utilities|Enum|BytetoEnumE_Stance 0)))
  (bind schwert (Utilities|Enum|Equal(Enum) st (Utilities|Enum|BytetoEnumE_Stance 1)))
  (Variables|Default|SetHaltungBis (select (or (> ${V("Schlag")} 0) ${V("Blockt")}) (+ ${NOW} (Variables|Ash|Kampf|GetHaltungDauer)) ${V("HaltungBis")}))
  ; Sprinten beendet die Kampfhaltung (zum Weglaufen); sonst wäre die Figur im Sprint zur Kamera gedreht. Kampfhaltung nur mit der Faust.
  (Variables|Default|SetHaltung (and ${V("Haltung")} (not (or (or (not faust) (Class|BPCharacterPlayer|GetShouldSprint :self ${FIG})) (> ${NOW} ${V("HaltungBis")})))))
  ; Bogen-Kapitel 17.10.: Bogen-Schläge (11..15) laufen mit Bogen in der Hand; Schwert Teil 2: Schwert-Block/-Kombo ebenso – nicht beenden.
  ; Ein Faustschlag (1..10) endet mit jeder Waffe, auch dem Schwert (faust_haltung_bew 23.10.: L1 lief nach dem Ziehen weiter)
  (if (or (and (not faust) (and (> ${V("Schlag")} 0) (< ${V("Schlag")} 11))) (and (not (or faust schwert)) ${V("Blockt")}))
    (CallFunction|WaffeGezogen)))`);
  await compile(K, false);
  console.log("ASH-KAMPF schwert5: schwere Schwert-Kombo 23/26/27, Schwer/SchwerLos, LadeTick, LadeOptik, HaltungTick");
}

// ---- Griff der 9CG-Clips (24.10., S7even: „repariere den Griff von Sprint und Block in der echten Figur“): Sprint (Run_Fast_Combat) und
// Block (Block_Loop, Block_Hit) kommen aus 9CG, das das Schwert um 32° steiler und ~8 cm versetzt hält als der heutige BCD-Hand-Sockel.
// Die 9CG-Clips tragen die Kurve AshGriff9CG = 1 (schwert_kampf.py griffkurve); sie blendet mit der Animation über (Bewegungsraum,
// Montagen), GriffKurve versetzt das Schwert jedes Bild um Gewicht × Korrektur des Sockels (Griff9Namen/Griff9Korr, gleiche Teil). Jeder Rechner,
// nur Optik. Danach: schwert4 --only ArmOptik (ruft GriffKurve), schwert_kampf.py griffkurve.
if (STEPS.includes("griff9cg")) {
  await ensureVars(K, [["Griff9Namen", "name", liste], ["Griff9Korr", { refPath: "/Script/CoreUObject.Transform" }, liste],
    ["Griff9Null", { refPath: "/Script/CoreUObject.Transform" }, werte]]);   // Ausgangslage (Standard = keine Verschiebung); Lerp braucht einen angeschlossenen Eingang
  await compile(K, false).catch(e => console.log("Zwischenstand kompiliert noch nicht (GriffKurve wird gleich neu geschrieben)"));
  await writeFn(K, "GriffKurve", [], `(fn GriffKurve ()
  (bind w (Animation|Curves|GetCurveValue :self (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ${FIG})) :CurveName "AshGriff9CG"))
  (for a (Actor|GetAttachedActors :self ${FIG})
    (bind i (Utilities|Array|FindItem (Variables|Ash|Kampf|GetGriff9Namen) (Actor|GetAttachParentSocketName :self a)))
    (if (>= i 0)
      (Transformation|SetActorRelativeTransform :self a :NewRelativeTransform (Math|Transform|Lerp(Transform) :A (Variables|Ash|Kampf|GetGriff9Null) :B (Utilities|Array|Get(acopy) (Variables|Ash|Kampf|GetGriff9Korr) i) :Alpha w)))))`);
  await compile(K, false);
  console.log("ASH-KAMPF griff9cg: GriffKurve");
}


// ---- Schwert-Steuerung aus Powerful Sword (25.10., Plan docs/superpowers/plans/2026-10-25-schwert-ps-bewegung.md Aufgabe 3, S7even nach der
// Lager-Figur BP_PS_Player: „genau so soll sich mein char in ash steuern wenn er ein schwert in der hand hat“). AshSchwertSteuer läuft jedes
// Bild auf allen Rechnern am Ende von AshKomboLenken (bewegung_abp.mjs kombo_lenken), also nach AshGASPMove/AshGehenTempo/AshBogenDrehen.
// Schwert in der Hand (Haltung SWORD), nicht geduckt, nicht im Wasser: Tempo Gehen/Joggen/Sprint, Beschleunigung, Bremsen und Bremsreibung
// der Lager-Figur; Drehung zur Kamera (Desired Rotation, Rate bleibt von AshGASPMove/AshKomboLenken: 540, im Hieb 240), außer im Sprint.
// Was AshGASPMove/AshGehenTempo nicht jedes Bild neu setzen (Bremsreibung, SprintSpeed), wird gemerkt und beim Wegstecken zurückgesetzt.
// Danach: bewegung_abp.mjs kombo_lenken (Aufruf), Werte stehen als Standard in den Variablen (Kategorie Ash|Schwert).
if (STEPS.includes("schwert_steuer")) {
  const cm = "(Variables|Character|GetCharacterMovement)";
  const sw = { category: "Ash|Schwert" };
  await ensureVars(CH, [["AshSchwertTempoGehen", "float", sw], ["AshSchwertTempoJoggen", "float", sw], ["AshSchwertTempoSprint", "float", sw],
    ["AshSchwertBeschl", "float", sw], ["AshSchwertBremsen", "float", sw], ["AshSchwertBremsReibung", "float", sw],
    ["AshSchwertSteuerAn", "bool"], ["AshSchwertAltReibung", "float"], ["AshSchwertAltSprint", "float"]]);
  await compile(CH, false);
  await writeFn(CH, "AshSchwertSteuer", [], `(fn AshSchwertSteuer ()
  (bind an (and (Utilities|Enum|Equal(Enum) (Variables|State|Interactions|GetStance) (Utilities|Enum|BytetoEnumE_Stance 1))
    (not (or (Movement|IsCrouching :self ${cm}) (Movement|IsSwimming :self ${cm})))))
  (if (and an (not (Variables|Default|GetAshSchwertSteuerAn)))
    (Variables|Default|SetAshSchwertAltReibung (Class|CharacterMovementComponent|GetBrakingFrictionFactor ${cm}))
    (Variables|Default|SetAshSchwertAltSprint (Variables|Settings|Interactions|GetSprintSpeed))
    (Variables|Default|SetAshSchwertSteuerAn true))
  (if an
    (bind sprint (Variables|State|Interactions|GetIsSprinting))
    (Variables|Settings|Base|SetRunSpeed (select (Variables|Default|GetAshGehen) (Variables|Ash|Schwert|GetAshSchwertTempoGehen) (Variables|Ash|Schwert|GetAshSchwertTempoJoggen)))
    (Variables|Settings|Interactions|SetSprintSpeed (Variables|Ash|Schwert|GetAshSchwertTempoSprint))
    (Class|CharacterMovementComponent|SetMaxWalkSpeed (select sprint (Variables|Ash|Schwert|GetAshSchwertTempoSprint) (Variables|Settings|Base|GetRunSpeed)) ${cm})
    (Class|CharacterMovementComponent|SetMaxAcceleration (Variables|Ash|Schwert|GetAshSchwertBeschl) ${cm})
    (Class|CharacterMovementComponent|SetBrakingDecelerationWalking (Variables|Ash|Schwert|GetAshSchwertBremsen) ${cm})
    (Class|CharacterMovementComponent|SetBrakingFrictionFactor (Variables|Ash|Schwert|GetAshSchwertBremsReibung) ${cm})
    ; zur Kamera wie die Lager-Figur (8 Richtungen im Bewegungsraum); im Sprint bleibt die Laufrichtung (Kampfhaltung endet dort auch)
    (if (not sprint)
      (Class|CharacterMovementComponent|SetUseControllerDesiredRotation true ${cm})
      (Class|CharacterMovementComponent|SetOrientRotationtoMovement false ${cm})
      (Variables|Default|SetAshGASPRotationMode (select (Variables|State|Interactions|GetShouldAiming) 2 1))))
  (if (and (not an) (Variables|Default|GetAshSchwertSteuerAn))
    (Class|CharacterMovementComponent|SetBrakingFrictionFactor (Variables|Default|GetAshSchwertAltReibung) ${cm})
    (Variables|Settings|Interactions|SetSprintSpeed (Variables|Default|GetAshSchwertAltSprint))
    (Variables|Default|SetAshSchwertSteuerAn false)))`);
  await compile(CH, false);
  console.log("ASH-KAMPF schwert_steuer: AshSchwertSteuer");
}
