// Paket 7a Task 6 (Plan docs/superpowers/plans/2026-10-04-paket7a-bewegung.md): Ausweichen = Rolle (S7even 04.10.).
// AC_AshDodge (Bauteil „AshDodge“ an BP_AshPlayerCharacter): linke Alt-Taste → QueueDodge(Richtung relativ zur Figur) →
// einen Takt später TryDodge → Server-Befehl ServerDodgeF/B/L/R → DoDodge (Server): lebt, Ausdauer ≥ DodgeStaminaCost,
// Abklingzeit DodgeCooldown vorbei, kein Angriff → Ausdauer abziehen, Figur in die Richtung drehen (ESRPG-Drehung zur Kamera
// währenddessen gesperrt), DodgeIFrames s unverwundbar (bCanBeDamaged; ESRPG prüft es vor jedem Treffer), Rolle über ESRPG
// TryPlayMontageOrAnimation (Zeile Ash_Dodge_Roll, an alle Rechner). Nach der Rolle wieder Kamera-Drehung.
// Ablauf: Tools/setup_combat_components.py AC_AshDodge → dieses Skript → node Tools/ash_rpc.mjs (ServerDodge: Run on Server)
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
  // 14.10.: nach dem Kompilieren der Figur meldet der Vorschaubild-Szene-Darsteller (versteckte Editor-Welt) beim Neu-Instanziieren
  // von AC_AshCameraMode „Attempted to access TRASH_AC_AshCameraMode…“ – harmlos, Kompilieren läuft durch (Status prüft kampf_setup.py speichern)
  const nurTrash = c.split("\n").filter(Boolean).every(z => /Attempted to access TRASH_|Accessed None trying to read .*BP_AshPlayerCharacter/.test(z));
  if (nurTrash && res.json.result?.isError) { console.log(`ASH ${tool}: nur TRASH_AC_AshCameraMode-Meldungen – ignoriert`); return null; }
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
  console.log(`ASH-DODGE Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-DODGE ${short(bp)} kompiliert`); };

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

const DG = "/Game/Ash/Systems/Combat/AC_AshDodge.AC_AshDodge";
const CH = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const T = n => `(Variables|Ash|Combat|Get${n})`;
const V = n => `(Variables|Default|Get${n})`;
const combat = { category: "Ash|Combat" };
await ensureVars(DG, [
  ["DodgeStaminaCost", "float", combat], ["DodgeCooldown", "float", combat], ["DodgeIFrames", "float", combat],
  ["DodgeRollSeconds", "float", combat], ["DodgeAnim", { refPath: "/Script/Engine.DataTableRowHandle" }, combat],
  ["LastDodge", "float"], ["PendingDir", { refPath: "/Script/CoreUObject.Vector2D" }], ["DodgeAttackCancel", "float", combat],
  ["AbbruchAb", "float"], ["WartetDir", { refPath: "/Script/CoreUObject.Vector" }],
  // 8 Richtungen (S7even 14.10.: „rückwärts rollen buggt, in alle Richtungen“): Zeile je Richtung, Reihenfolge = DodgeDir
  ["DodgeAnims", { refPath: "/Script/Engine.DataTableRowHandle" }, { container: "ARRAY", category: "Ash|Combat" }], ["WartetWahl", "int"],
  // Liste A2 (S7even 15.10.): in der Kampfhaltung kurzer Ausweichschritt statt Rolle (Tools/kampf_setup.py schritte_kampf)
  ["SchrittAnims", { refPath: "/Script/Engine.DataTableRowHandle" }, { container: "ARRAY", category: "Ash|Combat" }],
  // Bogen-Kapitel Task 8 (17.10.): Ausweichen mit Bogen hinten/links/rechts (Zeilen Ash_Bogen_Ausweichen_*; Werte bogen_setup.py ausweichen)
  ["BogenAnims", { refPath: "/Script/Engine.DataTableRowHandle" }, { container: "ARRAY", category: "Ash|Combat" }],
  ["BogenAnimsCr", { refPath: "/Script/Engine.DataTableRowHandle" }, { container: "ARRAY", category: "Ash|Combat" }],
  ["SchrittSekunden", "float", combat], ["SchrittKosten", "float", combat],
  // S7even 15.10.: Alt kurz tippen = Schritt, gedrückt halten (AltHaltenSek) = Rolle – überall, nicht nur in der Kampfhaltung
  ["SchrittModus", "bool"], ["AltHaltenSek", "float", combat]]);
// Kampfhaltung des Besitzers (AC_AshKampf.Haltung, repliziert) – ch muss gebunden sein
const HALT = `(Class|ACAshKampf|GetHaltung :self (Utilities|Casting|CastToAC_AshKampf :Object (Actor|GetComponentByClass :self ch :ComponentClass "/Game/Ash/Systems/Combat/AC_AshKampf.AC_AshKampf_C")))`;
const KAMPF_KOMP = `(Utilities|Casting|CastToAC_AshKampf :Object (Actor|GetComponentByClass :self ch :ComponentClass "/Game/Ash/Systems/Combat/AC_AshKampf.AC_AshKampf_C"))`;
const KOSTEN = `(select ${V("SchrittModus")} ${T("SchrittKosten")} ${T("DodgeStaminaCost")})`;
const DAUER = `(select ${V("SchrittModus")} ${T("SchrittSekunden")} ${T("DodgeRollSeconds")})`;
// Richtung Nr. -> Winkel der Roll-Animation zur Blickrichtung (0 vorn, 1 zurück, 2 links, 3 rechts, 4 vorn-links, 5 vorn-rechts,
// 6 hinten-links, 7 hinten-rechts; rechts = +). Die Survival-Pack-Rollen laufen genau in diese Richtungen und drehen die Figur nicht.
const WINKEL = w => `(select (== ${w} 0) 0.0 (select (== ${w} 1) 180.0 (select (== ${w} 2) -90.0 (select (== ${w} 3) 90.0 (select (== ${w} 4) -45.0 (select (== ${w} 5) 45.0 (select (== ${w} 6) -135.0 135.0)))))))`;
// Abbruch-Punkt des laufenden Schlags: AshKampf setzt AbbruchAb = Spielzeit, ab der ein Faust-Schlag abgebrochen werden darf
// (Kampf Task 2; die Faust-Montage meldet ab ~0,2 s keine Position mehr). 0 = Waffen: Montage-Position ab DodgeAttackCancel.
const FAUST = `(> ${V("AbbruchAb")} 0.0)`;
// S7even 16.10. Handtest Werkzeuge: „Ausweichen geht nicht, erst verzögert“ – Werkzeug-Hiebe (Beil, Spitzhacke, Messer: Gegenstands-BP
// BP_Ash*Hatchet/*Pickaxe/*Knife in der Hand) darf man jederzeit abbrechen, die Treffer-Moment-Regel gilt nur für Waffen
const WZHAND = ch => `(or (or (Utilities|String|Contains (Utilities|GetObjectName (Class|BPCharacterPlayer|GetUsableItemActor :self ${ch})) "Hatchet")
  (Utilities|String|Contains (Utilities|GetObjectName (Class|BPCharacterPlayer|GetUsableItemActor :self ${ch})) "Pickaxe"))
  (Utilities|String|Contains (Utilities|GetObjectName (Class|BPCharacterPlayer|GetUsableItemActor :self ${ch})) "Knife"))`;
// Review 15.10.: Art und Dauer der laufenden Ausweichbewegung beim Start merken – EndRoll und die Schlag-Sperre (add_kampf ROLLT)
// lasen sonst den aktuellen SchrittModus bzw. immer DodgeRollSeconds (Schritt sperrte Schläge 0,7 statt 0,45 s)
await ensureVars(DG, [["AktSchritt", "bool"], ["AktDauer", "float"], ["LockDauer", "float"], ["SchrittSchlagAb", "float", combat]]);
// Prüfer 18.10.: Bogen-Ausweichen (Archer 1,07–1,48 s, Weg zu 99 % nach ~0,8 s) wurde wie ein Ausfallschritt nach SchrittSekunden (0,45 s)
// mit 0,1 s abgewürgt -> eigene Dauer BogenSekunden und weiches Ausblenden BogenAusblend (Werte: bogen_setup.py archer_ausweichen)
await ensureVars(DG, [["BogenSekunden", "float", combat], ["BogenAusblend", "float", combat], ["AktAusblend", "float"]]);
// S7even Handtest 15.10. (k5 „manchmal wird es nicht erkannt“): Sperre = Dauer der laufenden Bewegung (AktDauer/LockDauer) statt fester
// DodgeCooldown 0,8 s; ein Druck in den letzten NACHHOL s davor wird gemerkt und am Ende nachgeholt
const NACHHOL = 0.3;
await call("compile_blueprint", { blueprint: { refPath: DG }, warnings_as_errors: false });

// Server: eigentliche Rolle. Prüfungen, Ausdauer, Blickrichtung, Unverwundbarkeit, Animation, Timer.
await writeFn(DG, "Rollen", [["WorldDir", { refPath: "/Script/CoreUObject.Vector" }], ["Wahl", "int"]], `(fn Rollen (WorldDir Wahl)
  ; Server: lebt, genug Ausdauer, Abklingzeit vorbei, kein Angriff, steht (nicht in der Luft, nicht im Wasser), kein
  ; Übergewicht (Abgleich Tutorials 03.10., pmJIRqKzI_U) -> Roll-Animation der Richtung Wahl. Die Figur dreht sich NICHT mehr
  ; in die Rollrichtung (14.10.: rückwärts riss sie 180° herum) – nur um die Abweichung WorldDir zur Animation (Bogen um Gegner).
  (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner)))
      (bind cm (Class|Character|GetCharacterMovement :self ch))
      (bind halt ${HALT})
      ; Bogen-Kapitel Task 8: Bogen in der Hand -> Bogen-Ausweichen; Diagonalen -> vorn/hinten (Figur dreht um die Abweichung wie bei den
      ; Rollen). Archer 18.10.: aufrecht alle vier Richtungen (Archer-Satz, BogenAnims + 8 beim Zielen/Spannen), geduckt nur hinten/links/rechts
      ; (Mocap-Kopien, BogenAnimsCr), vorn geduckt die normale Rolle
      (bind bogenk (Utilities|Casting|CastToAC_AshBogen :Object (Actor|GetComponentByClass :self ch :ComponentClass "/Game/Ash/Systems/Combat/AC_AshBogen.AC_AshBogen_C")))
      (bind bwahl (select (or (== Wahl 6) (== Wahl 7)) 1 (select (or (== Wahl 4) (== Wahl 5)) 0 Wahl)))
      (bind bogenweg (and (>= (Class|ACAshBogen|GetZustand :self bogenk) 1) (or (not (Movement|IsCrouching :self cm)) (and (>= bwahl 1) (<= bwahl 3)))))
      (bind bz (Class|ACAshBogen|GetZustand :self bogenk))
      (bind bziel (select (and (>= bz 2) (<= bz 4)) 8 0))
      (bind wahl2 (select bogenweg bwahl Wahl))
      (bind schritt (or ${V("SchrittModus")} bogenweg))
      (bind now (Utilities|Time|GetGameTimeinSeconds))
      ; Handtest 15.10. (k1/k5): der schnelle Ausweichschritt hebt die Figur auf unebenem Boden kurz vom Boden (IsFalling, Wurzel-Höhe 0) –
      ; bis 0,3 s nach Ende einer Ausweichbewegung zählt das noch als Boden (sonst verfiel das nachgeholte Ausweichen)
      (bind grounded (and (not (Movement|IsSwimming :self cm)) (or (not (Movement|IsFalling :self cm)) (< (- now ${V("LastDodge")}) (+ ${V("AktDauer")} 0.3)))))
      ; Handtest 04.10. (k5): aus dem eigenen Schlag heraus rollen, sobald dessen Treffer-Moment vorbei ist (Schlag-Animation
      ; weiter als DodgeAttackCancel s) – davor gesperrt (kein Schlagen und Ausweichen zugleich)
      (bind animi (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ch)))
      ; Faust: der Schlag zählt ab Starte (AbbruchAb) – IsAttacking kommt erst mit der Marke 1–2 Bilder später
      (bind attacking (or (Class|BPCharacterBase|GetIsAttacking :self ch) (and ${FAUST} (< now ${V("AbbruchAb")}))))
      (bind pos (Animation|Montage|MontageGetPosition :self animi :Montage (Animation|Montage|GetCurrentActiveMontage :self animi)))
      ; Werkzeug-Hiebe setzen bei ESRPG UpperBody, nicht IsAttacking (Prüfung 16.10.) -> Werkzeug in der Hand gibt immer frei
      (bind cancel (or (and attacking (select ${FAUST} (>= now ${V("AbbruchAb")}) (>= pos ${T("DodgeAttackCancel")}))) ${WZHAND("ch")}))
      ; 14.10. (check_combat „früh“): Animation eben gestartet, ihre Zustands-Marken (IsAttacking, Oberkörper) noch nicht da –
      ; einmal 0,12 s warten und neu entscheiden (sonst rutscht die Rolle durch und verschluckt den Schlag). Nur eine aktive
      ; Animation zählt: ohne (oder beim Ausblenden) liefert MontageGetPosition 0 – das ist nicht „frisch“
      (bind frisch (and (and (Animation|Montage|MontageIsActive :self animi :Montage (Animation|Montage|GetCurrentActiveMontage :self animi)) (< pos 0.1))
                        (not (or attacking (Class|BPCharacterBase|GetUpperBody :self ch)))))
      (bind ok (and (and (and (Class|BPCharacterBase|GetIsAlive :self ch) (>= (Class|BPCharacterBase|GetEnergy :self ch) (select schritt ${T("SchrittKosten")} ${T("DodgeStaminaCost")})))
                         (and grounded (not (Class|BPCharacterPlayer|GetIsOverloaded :self ch))))
                    (and (>= (- now ${V("LastDodge")}) ${V("AktDauer")})
                         (or cancel (not (or attacking (Class|BPCharacterBase|GetUpperBody :self ch)))))))
      (if frisch
        (Variables|Default|SetWartetDir WorldDir)
        (Variables|Default|SetWartetWahl Wahl)
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "DodgeNachholen" :Time 0.12 :bLooping false)
      (elif ok
        (Variables|Default|SetLastDodge now)
        (Variables|Default|SetAktSchritt schritt)
        (Variables|Default|SetAktDauer (select bogenweg ${T("BogenSekunden")} (select schritt ${T("SchrittSekunden")} ${T("DodgeRollSeconds")})))
        (Variables|Default|SetAktAusblend (select bogenweg ${T("BogenAusblend")} 0.1))
        ; Schlag abbrechen: mit der Schlag-Animation enden auch ihre Zustands-Notifies (IsAttacking, Slot-Sperre)
        (if cancel
          (Animation|StopAnimMontage :self ch))
        (State|ChangeEnergy :self ch :Value (* -1.0 (select schritt ${T("SchrittKosten")} ${T("DodgeStaminaCost")})) :Percent false)
        (Class|BPCharacterBase|SetIsBlockRotation :self ch :IsBlockRotation true)
        ; Prüfer 18.10.: mit Bogen keine Drehung (schräg riss die Figur in einem Bild 45° herum) – Diagonalen laufen gerade vor/zurück
        (Transformation|SetActorRotation :self ch :NewRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw (select bogenweg (.yaw (Transformation|GetActorRotation :self ch)) (- (.yaw (Math|Rotator|MakeRotfromX WorldDir)) ${WINKEL("wahl2")}))) :bTeleportPhysics false)
        (Class|Actor|SetCanbeDamaged :self ch :bCanBeDamaged false)
        ; Bogen-Kapitel: Ausweichen beendet ein laufendes Spannen (nichts verbraucht)
        (if (>= (Class|ACAshBogen|GetZustand :self bogenk) 3)
          (Class|ACAshBogen|BgAbbrechen :self bogenk))
        (bind (found playdata) (Interactions|Base|FindInteractionPlayData :self ch :InteractionHandle (select bogenweg (select (Movement|IsCrouching :self cm) (Utilities|Array|Get(acopy) ${T("BogenAnimsCr")} bwahl) (Utilities|Array|Get(acopy) ${T("BogenAnims")} (+ bwahl bziel)))
          (select ${V("SchrittModus")} (Utilities|Array|Get(acopy) ${T("SchrittAnims")} Wahl) (Utilities|Array|Get(acopy) ${T("DodgeAnims")} Wahl)))))
        (bind (montage anim) (Utilities|Struct|BreakSTRInteractionPlayData playdata))
        (Interactions|Base|TryPlayMontageorAnimation :self ch :MontagePlayData montage :AnimationPlayData anim)
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "EndIFrames" :Time ${T("DodgeIFrames")} :bLooping false)
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "EndRoll" :Time ${V("AktDauer")} :bLooping false)
        ; Ausweichen hält die Kampfhaltung wach wie ein Schlag (sonst endet sie nach HaltungDauer und Alt rollt plötzlich 4,5 m)
        (if halt
          (Class|ACAshKampf|SetHaltungBis :self ${KAMPF_KOMP} :HaltungBis (+ now (Class|ACAshKampf|GetHaltungDauer :self ${KAMPF_KOMP}))))
        (else
          ; Kampf Task 2: Rolle vor dem Abbruch-Punkt des eigenen Schlags -> merken und am Abbruch-Punkt nachholen
          ; ponytail: der eigene Rechner sperrt die Bewegungseingabe für die nachgeholte Rolle nicht (LockMoveInput kennt AbbruchAb nicht)
          (if (and attacking (not cancel))
            ; Review 15.10.: wartende Rolle geht vor – gemerkten Schlag verwerfen (sonst startete er am Weiter-Fenster und schob die Rolle
            ; an den Abbruch-Punkt des nächsten Schlags)
            (Class|ACAshKampf|SetPuffer :self ${KAMPF_KOMP} :Puffer 0)
            (Variables|Default|SetWartetDir WorldDir)
            (Variables|Default|SetWartetWahl Wahl)
            (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "DodgeNachholen" :Time (+ 0.02 (select ${FAUST} (- ${V("AbbruchAb")} now) (- ${T("DodgeAttackCancel")} pos))) :bLooping false)
            (elif (< (- ${V("AktDauer")} (- now ${V("LastDodge")})) ${NACHHOL})
              ; Handtest k5: kurz vor dem Ende der laufenden Rolle/des Schritts gedrückt -> merken und direkt danach ausführen
              (if (> (- ${V("AktDauer")} (- now ${V("LastDodge")})) 0.0)
                (Variables|Default|SetWartetDir WorldDir)
                (Variables|Default|SetWartetWahl Wahl)
                (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "DodgeNachholen" :Time (+ 0.02 (- ${V("AktDauer")} (- now ${V("LastDodge")}))) :bLooping false))))))))
    (:CastFailed)))`);

// S7even Handtest 15.10. (k1 „Schlag kommt zu spät“): ein Schlag bricht den Ausweichschritt ab SchrittSchlagAb s ab (AC_AshKampf.Starte
// ruft das vor dem Abspielen; ROLLT in add_kampf gibt den Schlag ab dann frei). Server.
await writeFn(DG, "SchrittAbbrechen", [], `(fn SchrittAbbrechen ()
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (if (and ${V("AktSchritt")} (< (- now ${V("LastDodge")}) ${V("AktDauer")}))
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "EndRoll")
    (Variables|Default|SetAktDauer (- now ${V("LastDodge")}))
    (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
      (:then
        (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
        (Class|BPCharacterBase|SetIsBlockRotation :self ch :IsBlockRotation false)
        (Animation|StopAnimMontage :self ch))
      (:CastFailed))))`);
await writeFn(DG, "DodgeNachholen", [], `(fn DodgeNachholen ()
  (CallFunction|Rollen :WorldDir ${V("WartetDir")} :Wahl ${V("WartetWahl")}))`);

await writeFn(DG, "EndIFrames", [], `(fn EndIFrames ()
  ; Server: wieder verwundbar - aber nur, wenn die Figur noch lebt (Tod setzt bCanBeDamaged selbst auf aus)
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
      (Class|Actor|SetCanbeDamaged :self ch :bCanBeDamaged (Class|BPCharacterBase|GetIsAlive :self ch)))
    (:CastFailed)))`);

await writeFn(DG, "EndRoll", [], `(fn EndRoll ()
  ; Server: Figur folgt wieder der Kamera
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (Class|BPCharacterBase|SetIsBlockRotation :self (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)) :IsBlockRotation false)
      ; Schritt (S7even 15.10.: „nach dem Ausfallschritt reagiert der Char kurz nicht“): Weg ist nach ~0,42 s fertig, die Animation
      ; läuft bis 0,83 s -> bei SchrittSekunden ausblenden (an alle Rechner), damit die Figur sofort wieder reagiert
      (if ${V("AktSchritt")}
        (Class|BPCharacterBase|StopAnimation(Multicast) :self (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)) :InBlendOutTime ${V("AktAusblend")} :SlotNodeName "None")))
    (:CastFailed)))`);

// Server-Ereignisse je Richtung (der DSL legt keine Ereignis-Parameter an): ServerDodgeF/B/L/R rechnen die Weltrichtung
// auf dem Server aus der (replizierten) Blickrichtung der Figur. Kennzeichen „Run on Server“: Tools/ash_rpc.mjs.
// Handtest 04.10. (l2: mit Lock-on „rolle einfach seitlich, nicht um das Ziel“): Seitrolle, während ein lebender Gegner vor
// der Figur steht (≤ DodgeOrbitRange, ±35° – mit Lock-on schaut die Figur aufs Ziel; der Server kennt das Lock-on-Ziel
// nicht, es läuft nur lokal) -> Richtung um den Winkel der Kreissehne nach innen drehen (sin = Rollweite / 2·Abstand,
// höchstens 64°, 14.10.: bei der 4,5-m-Rolle reichten 45° nicht): der Abstand zum Gegner bleibt gleich, die Figur rollt um ihn herum statt von ihm weg.
await ensureVars(DG, [["DodgeOrbitRange", "float", combat], ["DodgeRollDistance", "float", combat], ["OrbitDist", "float"],
  ["OrbitPos", { refPath: "/Script/CoreUObject.Vector" }]]);
await call("compile_blueprint", { blueprint: { refPath: DG }, warnings_as_errors: false });
await writeFn(DG, "OrbitDir", [["WorldDir", { refPath: "/Script/CoreUObject.Vector" }], ["Out", { refPath: "/Script/CoreUObject.Vector" }, "out"]], `(fn OrbitDir (WorldDir)
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
      (bind me (Transformation|GetActorLocation :self ch))
      (Variables|Default|SetOrbitDist 1000000.0)
      (for c (Actor|GetAllActorsOfClass :ActorClass "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Base.BP_Character_Base_C")
        (if (and (not (Pawn|IsPlayerControlled :self c)) (Class|BPCharacterBase|GetIsAlive :self c))
          (bind to (- (Transformation|GetActorLocation :self c) me))
          (bind flat (Math|Vector|MakeVector (.x to) (.y to) 0.0))
          (bind d (Math|Vector|VectorLength flat))
          (if (and (< d (Variables|Default|GetOrbitDist))
                   (and (< d ${T("DodgeOrbitRange")}) (> (Math|Vector|DotProduct (Math|Vector|Normalize flat) (Transformation|GetActorForwardVector :self ch)) 0.82)))
            (Variables|Default|SetOrbitDist d)
            (Variables|Default|SetOrbitPos (Transformation|GetActorLocation :self c)))))
      (if (< (Variables|Default|GetOrbitDist) ${T("DodgeOrbitRange")})
        (bind to2 (- (Variables|Default|GetOrbitPos) me))
        (bind inward (Math|Vector|Normalize (Math|Vector|MakeVector (.x to2) (.y to2) 0.0)))
        (bind s (Math|Float|Clamp(Float) (/ ${T("DodgeRollDistance")} (* 2.0 (Variables|Default|GetOrbitDist))) 0.0 0.9))
        (return (Math|Vector|Normalize (+ (* WorldDir (Math|Float|Sqrt (- 1.0 (* s s)))) (* inward s))))
        (else
          (return WorldDir))))
    (:CastFailed (return WorldDir))))`);
await writeFn(DG, "DodgeDir", [["Dir", "int"]], `(fn DodgeDir (Dir)
  ; 0 vorn, 1 hinten, 2 links, 3 rechts, 4 vorn-links, 5 vorn-rechts, 6 hinten-links, 7 hinten-rechts;
  ; Seitrollen (links/rechts) vor einem Gegner im Bogen um ihn (OrbitDir)
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
      (bind fwd (Transformation|GetActorForwardVector :self ch))
      (bind right (Transformation|GetActorRightVector :self ch))
      (bind world (select (== Dir 0) fwd (select (== Dir 1) (* fwd -1.0) (select (== Dir 2) (* right -1.0) (select (== Dir 3) right
        (Math|Vector|Normalize (select (== Dir 4) (- fwd right) (select (== Dir 5) (+ fwd right) (select (== Dir 6) (- (* fwd -1.0) right) (- right fwd))))))))))
      (bind orbit (CallFunction|OrbitDir :WorldDir world))
      (bind halt ${HALT})
      (CallFunction|Rollen :WorldDir (select (and (or (== Dir 2) (== Dir 3)) (not ${V("SchrittModus")})) orbit world) :Wahl Dir))
    (:CastFailed)))`);
await call("compile_blueprint", { blueprint: { refPath: DG }, warnings_as_errors: false });
if (!ONLY) {
  const graph = { refPath: `${DG}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  let y = 0;
  for (const ev of ["ServerDodgeF", "ServerDodgeB", "ServerDodgeL", "ServerDodgeR", "ServerDodgeFL", "ServerDodgeFR", "ServerDodgeBL", "ServerDodgeBR"]) {
    await call("add_event", { blueprint: { refPath: DG }, event_name: ev, position: { x: 0, y } });
    y += 300;
  }
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  ; Bauteil muss replizieren, sonst kommen die Server-Befehle nicht an
  (Components|SetIsReplicated :ShouldReplicate true))

(event Custom|ServerDodgeF
  (CallFunction|DodgeDir :Dir 0))

(event Custom|ServerDodgeB
  (CallFunction|DodgeDir :Dir 1))

(event Custom|ServerDodgeL
  (CallFunction|DodgeDir :Dir 2))

(event Custom|ServerDodgeR
  (CallFunction|DodgeDir :Dir 3))

(event Custom|ServerDodgeFL
  (CallFunction|DodgeDir :Dir 4))

(event Custom|ServerDodgeFR
  (CallFunction|DodgeDir :Dir 5))

(event Custom|ServerDodgeBL
  (CallFunction|DodgeDir :Dir 6))

(event Custom|ServerDodgeBR
  (CallFunction|DodgeDir :Dir 7))` });
} else {
  // 14.10.: fehlende Diagonal-Ereignisse ergänzen, ohne die vorhandenen (mit gesetztem „Run on Server“) anzufassen
  const graph = { refPath: `${DG}:EventGraph` };
  const pinOf = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  for (const [ev, dir, y] of [["ServerDodgeFL", 4, 1300], ["ServerDodgeFR", 5, 1500], ["ServerDodgeBL", 6, 1700], ["ServerDodgeBR", 7, 1900]]) {
    if ((await call("find_nodes", { graph, title: ev })).length) continue;
    const e = await call("add_event", { blueprint: { refPath: DG }, event_name: ev, position: { x: 0, y } });
    const f = await call("create_node", { graph, type_id: "CallFunction|DodgeDir", pos: { x: 400, y } });
    const ei = (await call("get_node_infos", { nodes: [e] }))[0], fi = (await call("get_node_infos", { nodes: [f] }))[0];
    await call("connect_pins", { output_pin: pinOf(e, "out", ei.output_pins.findIndex(p => p.name === "then")), input_pin: pinOf(f, "in", fi.input_pins.findIndex(p => p.name === "execute")) });
    await call("set_pin_value", { pin: pinOf(f, "in", fi.input_pins.findIndex(p => p.name === "Dir")), value: String(dir) });
    console.log(`ASH-DODGE Ereignis ${ev} -> DodgeDir ${dir} (Run on Server: Tools/ash_rpc.mjs)`);
  }
}
await call("compile_blueprint", { blueprint: { refPath: DG }, warnings_as_errors: false });

// Eigener Rechner: Taste -> QueueDodge (ein Takt später TryDodge; so kommt der Server-Befehl auch aus Prüfungen an)
await writeFn(DG, "ReleaseMoveInput", [], `(fn ReleaseMoveInput ()
  ; eigener Rechner, nach der Rolle: Bewegungseingabe wieder an (Zähler zurücksetzen, nicht nur einmal abziehen)
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (Input|ResetIgnoreMoveInput :self (Pawn|GetController :self (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))))
    (:CastFailed)))`);
await ensureVars(DG, [["LastLock", "float"]]);
await writeFn(DG, "LockMoveInput", [], `(fn LockMoveInput ()
  ; Handtest 06.10. (k7): A/D während der Rolle gehalten und losgelassen = kleiner Teleport zurück (die Vorhersage des eigenen
  ; Rechners bewegt gegen die Wurzelbewegung der Rolle, der Server korrigiert). Darum auf dem eigenen Rechner die Bewegungs-
  ; eingabe für DodgeRollSeconds aus – aber nur, wenn der Server die Rolle voraussichtlich annimmt (Durchsicht 07.10.:
  ; dieselben Bedingungen wie DoDodge: lebt, Ausdauer, am Boden, nicht im Wasser, nicht überladen, kein Schlag vor dem
  ; Treffer-Moment, Abklingzeit über LastLock), sonst stünde die Figur 0,95 s still. Timer immer neu laden (verkettete Rollen).
  (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner)))
      (bind ctrl (Pawn|GetController :self ch))
      (bind cm (Class|Character|GetCharacterMovement :self ch))
      (bind halt ${HALT})
      (bind now (Utilities|Time|GetGameTimeinSeconds))
      (bind animi (Components|SkeletalMesh|GetAnimInstance :self (Class|Character|GetMesh :self ch)))
      (bind attacking (Class|BPCharacterBase|GetIsAttacking :self ch))
      (bind pos (Animation|Montage|MontageGetPosition :self animi :Montage (Animation|Montage|GetCurrentActiveMontage :self animi)))
      (bind cancel (or (and attacking (>= pos ${T("DodgeAttackCancel")})) ${WZHAND("ch")}))
      (bind frisch (and (and (Animation|Montage|MontageIsActive :self animi :Montage (Animation|Montage|GetCurrentActiveMontage :self animi)) (< pos 0.1))
                        (not (or attacking (Class|BPCharacterBase|GetUpperBody :self ch)))))
      (bind ok (and (and (and (Class|BPCharacterBase|GetIsAlive :self ch) (>= (Class|BPCharacterBase|GetEnergy :self ch) ${KOSTEN}))
                         (and (and (not (Movement|IsSwimming :self cm)) (or (not (Movement|IsFalling :self cm)) (< (- now ${V("LastLock")}) (+ ${V("LockDauer")} 0.3))))
                              (not (Class|BPCharacterPlayer|GetIsOverloaded :self ch))))
                    (and (>= (- now ${V("LastLock")}) ${V("LockDauer")})
                         (or cancel (not (or attacking (Class|BPCharacterBase|GetUpperBody :self ch)))))))
      (if frisch
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "LockMoveInput" :Time 0.12 :bLooping false)
      (elif ok
        (Variables|Default|SetLastLock now)
        (Variables|Default|SetLockDauer ${DAUER})
        (if (not (Input|IsMoveInputIgnored :self ctrl))
          (Input|SetIgnoreMoveInput :self ctrl :bNewMoveInput true))
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ReleaseMoveInput" :Time ${DAUER} :bLooping false)
        (elif (and (< (- ${V("LockDauer")} (- now ${V("LastLock")})) ${NACHHOL}) (> (- ${V("LockDauer")} (- now ${V("LastLock")})) 0.0))
          ; wie der Server (Rollen): kurz vor Ende gedrückt -> Sperre der nachgeholten Bewegung direkt danach
          (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "LockMoveInput" :Time (+ 0.02 (- ${V("LockDauer")} (- now ${V("LastLock")}))) :bLooping false)))))
    (:CastFailed)))`);
await writeFn(DG, "TryDodge", [], `(fn TryDodge ()
  (CallFunction|LockMoveInput)
  ; Richtung aus PendingDir (X rechts, Y vorn, relativ zur Figur) -> eine von 8 (je 45°); ohne Eingabe nach hinten
  (bind (dx dy) (Math|Vector2D|BreakVector2D ${V("PendingDir")}))
  (bind none (and (< (Math|Float|Absolute(Float) dx) 0.1) (< (Math|Float|Absolute(Float) dy) 0.1)))
  (bind a (Math|Trig|Atan2(Degrees) dx dy))
  (bind b (Math|Float|Absolute(Float) a))
  (if (or none (> b 157.5))
    (CallFunction|ServerDodgeB)
    (elif (< b 22.5)
      (CallFunction|ServerDodgeF)
      (elif (< a -112.5)
        (CallFunction|ServerDodgeBL)
        (elif (< a -67.5)
          (CallFunction|ServerDodgeL)
          (elif (< a 0.0)
            (CallFunction|ServerDodgeFL)
            (elif (< a 67.5)
              (CallFunction|ServerDodgeFR)
              (elif (< a 112.5)
                (CallFunction|ServerDodgeR)
                (else
                  (CallFunction|ServerDodgeBR))))))))))`);
await writeFn(DG, "QueueDodge", [["Direction", { refPath: "/Script/CoreUObject.Vector2D" }]], `(fn QueueDodge (Direction)
  (Variables|Default|SetPendingDir Direction)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "TryDodge" :Time 0.01 :bLooping false))`);
await compile(DG);

// Alt tippen/halten (S7even 15.10.): beim Drücken Richtung merken + Uhr AltHaltenSek; Uhr läuft ab (noch gedrückt) -> Rolle,
// vorher losgelassen -> Schritt. Den Modus erfährt der Server über ServerModusRolle/-Schritt (Run on Server, zuverlässig, also vor
// dem ServerDodge-Befehl); der eigene Rechner setzt SchrittModus selbst (LockMoveInput rechnet damit).
if (!ONLY || ONLY.includes("AltLos")) {
  const graph = { refPath: `${DG}:EventGraph` };
  const pinOf = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  for (const [ev, wert, y] of [["ServerModusRolle", "false", 2300], ["ServerModusSchritt", "true", 2500]]) {
    if ((await call("find_nodes", { graph, title: ev })).filter(n => !/CallFunction/.test(n.refPath)).length) continue;
    const e = await call("add_event", { blueprint: { refPath: DG }, event_name: ev, position: { x: 0, y } });
    const f = await call("create_node", { graph, type_id: "Variables|Default|SetSchrittModus", pos: { x: 400, y } });
    const ei = (await call("get_node_infos", { nodes: [e] }))[0], fi = (await call("get_node_infos", { nodes: [f] }))[0];
    await call("connect_pins", { output_pin: pinOf(e, "out", ei.output_pins.findIndex(p => p.name === "then")), input_pin: pinOf(f, "in", fi.input_pins.findIndex(p => p.name === "execute")) });
    await call("set_pin_value", { pin: pinOf(f, "in", fi.input_pins.findIndex(p => p.name === "SchrittModus")), value: wert });
    console.log(`ASH-DODGE Ereignis ${ev} -> SchrittModus ${wert} (Run on Server: Tools/ash_rpc.mjs)`);
  }
  await compile(DG);
}
await writeFn(DG, "AltDruck", [["Direction", { refPath: "/Script/CoreUObject.Vector2D" }]], `(fn AltDruck (Direction)
  (Variables|Default|SetPendingDir Direction)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AltGehalten" :Time ${T("AltHaltenSek")} :bLooping false))`);
await writeFn(DG, "AltGehalten", [], `(fn AltGehalten ()
  (Variables|Default|SetSchrittModus false)
  (CallFunction|ServerModusRolle)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "TryDodge" :Time 0.01 :bLooping false))`);
await writeFn(DG, "AltLos", [], `(fn AltLos ()
  (if (Utilities|Time|IsTimerActivebyFunctionName :Object self :FunctionName "AltGehalten")
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "AltGehalten")
    (Variables|Default|SetSchrittModus true)
    (CallFunction|ServerModusSchritt)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "TryDodge" :Time 0.01 :bLooping false)))`);

// Spielfigur: linke Alt-Taste -> Bewegungsrichtung relativ zur Figur -> AshDodge.AltDruck / AltLos
if (!ONLY || ONLY.includes("AshDodgePressed")) {
await writeFn(CH, "AshDodgePressed", [], `(fn AshDodgePressed ()
  ; linke Alt-Taste (Paket 7a): Ausweichen in Bewegungsrichtung, ohne Bewegung nach hinten
  (bind input (Pawn|Input|GetLastMovementInputVector))
  (bind x (Math|Vector|DotProduct input (Transformation|GetActorRightVector)))
  (bind y (Math|Vector|DotProduct input (Transformation|GetActorForwardVector)))
  (Class|ACAshDodge|AltDruck :self (Variables|Default|GetAshDodge) :Direction (Math|Vector2D|MakeVector2D :X x :Y y)))`);
await writeFn(CH, "AshDodgeLos", [], `(fn AshDodgeLos ()
  (Class|ACAshDodge|AltLos :self (Variables|Default|GetAshDodge)))`);
await call("compile_blueprint", { blueprint: { refPath: CH }, warnings_as_errors: false });
{
  const graph = { refPath: `${CH}:EventGraph` };
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
  if (!(await call("find_nodes", { graph, title: "AshDodgePressed" })).length) {
    const key = await call("create_node", { graph, type_id: "Input|KeyboardEvents|LeftAlt", pos: { x: 0, y: 3000 } });
    const fn = await call("create_node", { graph, type_id: "CallFunction|AshDodgePressed", pos: { x: 400, y: 3000 } });
    const ki = await info(key), fi = await info(fn);
    await call("connect_pins", { output_pin: pin(key, "out", idx(ki.output_pins, "Pressed")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
    console.log("ASH-DODGE Taste linke Alt-Taste -> AshDodgePressed verdrahtet");
  }
  // Loslassen -> AshDodgeLos (Alt tippen = Schritt)
  if (!(await call("find_nodes", { graph, title: "AshDodgeLos" })).length) {
    const key = (await call("find_nodes", { graph, title: "Left Alt" })).concat(await call("find_nodes", { graph, title: "LeftAlt" }))[0];
    const fn = await call("create_node", { graph, type_id: "CallFunction|AshDodgeLos", pos: { x: 400, y: 3150 } });
    const ki = await info(key), fi = await info(fn);
    await call("connect_pins", { output_pin: pin(key, "out", idx(ki.output_pins, "Released")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
    console.log("ASH-DODGE Loslassen linke Alt-Taste -> AshDodgeLos verdrahtet");
  }
}
await compile(CH);
}
// Review 15.10.: ohne --only wird der Ereignis-Graph neu angelegt – dann ALLE Server-Ereignisse wieder auf Run on Server stellen
console.log(ONLY ? "ASH-DODGE fertig (nur " + ONLY.join(",") + ", Ereignis-Graph unberührt)"
  : "ASH-DODGE fertig - jetzt Tools/ash_rpc.mjs (Run on Server) für ServerDodge, ServerDodgeF/B/L/R/FL/FR/BL/BR, ServerModusRolle, ServerModusSchritt; dann Tools/setup_combat.py");
