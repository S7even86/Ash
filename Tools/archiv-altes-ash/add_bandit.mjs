// Paket 7b (Plan docs/superpowers/plans/2026-10-03-paket7b-banditen.md): Logik der Banditen.
// AC_AshBandit (Bauteil an BP_AshEnemy_Bandit_Base, Tools/create_bandits.py):
//   HideJess (BeginPlay, jeder Rechner): ESRPG-Jess-Teile unsichtbar (bHiddenInGame), das Hauptmesh rechnet die Pose trotzdem
//     jedes Bild (AlwaysTickPoseAndRefreshBones) – das Fantasy-Modell (Tag AshBanditMesh) übernimmt sie (ABP_AshBandit_Retarget).
//   ApplyLook (BeginPlay, jeder Rechner): Fantasy-Modell = AshBanditMeshAsset der Figur (je Rolle anders, Kind-Klassen).
//   ApplyStats (Server, 0,1 s nach BeginPlay – nach dem Start des ESRPG-Attribut-Bauteils): Attribut-Vorlage = AshAttributesRow
//     der Figur (Leben/Schaden, Tabelle DT_AshEnemyAttributes), neu einlesen, Leben auffüllen.
//   RefreshTarget (Server, 0,3 s nach BeginPlay): Ziel aus den ersten 0,1 s (vor ESRPGs RunAI) ins Blackboard nachtragen
//     (Threat + Target), sonst läuft der Bandit nur mit und greift nie an (Review 06.10., ESRPG-Rennen).
//   AllowHitReaction (Server): Treffer-Reaktion höchstens alle HitReactCooldown s (Tutorial-Abgleich: kein Dauer-Taumeln).
//   Stagger(Seconds) / EndStagger (Server): parierter Bandit ohne KI für Seconds s (Aufruf aus AshStagger des Spielers).
//   FleeTick (Server, alle 0,25 s): unter FleeBelowHealth des Lebens -> Flucht: KI aus (keine Angriffe mehr), Ziel/Bedrohung
//     gelöscht und Wahrnehmung aus (06.10. ng7b: sonst läuft er rückwärts mit Gesicht zum Spieler), rennt weg vom
//     Gegner (TargetActor, sonst Spieler 0) bis FleeDistance; kommt der Gegner wieder näher, erneut weg. Kein Zurück in den
//     Kampf (Review-Fokus 7b: keine Schleife). ESRPG kennt keine Lebens-Schwelle zum Fliehen (esrpg-intern §8).
//   WehrlosPruefen (Server, aus FleeTick): unter 25 % Leben einmal 4 s betäubt (KI aus, Paket-Betäubung Ash_Betaeubt_* aus
//     DT_AshAnimations_Bandit über SpieleZeile); in der Zeit von vorn hinrichtbar (BP_AshPlayerCharacter, Handtest 2 Task 9). Danach Flucht.
//   ChargeTick (Server, alle 0,1 s, nur AshCanCharge der Figur = Anführer): Ansturm (Plan 7b Task 6, Fragerunde B3). Ziel in ChargeMinDist–
//     ChargeMaxDist, in Sicht, Abklingzeit vorbei -> 1 Ausholen (KI aus, steht ChargeWindup s zum Ziel gedreht = Ausweich-
//     Fenster) -> 2 Sturm (Tempo ChargeSpeed, läuft durch das Ziel) -> Treffer ChargeDamage über den ESRPG-Schadensweg
//     (Rolle/Block wirken wie immer) einmal unter 180 cm -> Ende nach Treffer oder 1,2 s, KI wieder an.
//   SpreadTick (Server, alle 0,25 s, nur AshSpread der Figur = Nahkämpfer/Anführer): angekommen am Ziel (≤ 3 m) oder davor
//     wartend (≤ 10 m, steht) -> läuft mit KI aus (max. 2,5 s, sonst zieht der ESRPG-Baum dagegen) zum Platz im
//     Ring um das Ziel (Radius 1,3 m, feste Weltrichtungen 0°/360°÷n/…, Reihenfolge aller Banditen mit demselben Ziel). ESRPG-Nahkampf wartet innerhalb MeleeDistance (Banditen 260) – dort stört das Umsetzen den Baum nicht.
//   AttackTick (Server, alle 0,05 s): bei jedem Schlagbeginn die ESRPG-Abklingzeit „Attack“ für AttackPause s (Handtest 04.10.:
//     keine Kombos ohne Pause; das langsamere Ausholen kommt aus der Zeile DT_AshAnimations_Bandit, Tools/setup_bandits.py).
// BP_AshEnemy_Bandit_Base.CheckBlocking (Override, ESRPG-Original + Freund): Treffer von Fraktionsfreunden gelten als geblockt
//   (ESRPG-Gegner treffen beim Schlag jede Figur im Schlagbereich, auch Freunde) – kein Schaden, kurzes Zucken.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_bandit.mjs   (Editor offen, kein Play)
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
  console.log(`ASH-BANDIT Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-BANDIT ${short(bp)} kompiliert`); };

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

const AB = "/Game/Ash/Systems/Combat/AC_AshBandit.AC_AshBandit";
const BB = "/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base.BP_AshEnemy_Bandit_Base";
const combat = { category: "Ash|Combat" };
await ensureVars(BB, [["AshAttributesRow", { refPath: "/Script/Engine.DataTableRowHandle" }, combat],
  ["AshBanditMeshAsset", { class: "/Script/Engine.SkeletalMesh" }, combat]]);
await call("compile_blueprint", { blueprint: { refPath: BB }, warnings_as_errors: false });
const BV = n => `(Class|BPAshEnemyBanditBase|Get${n} :self bandit)`;

await writeFn(AB, "ApplyLook", [], `(fn ApplyLook ()
  ; Fantasy-Modell je Rolle (Variable der Figur); leer = Modell aus der Grundfigur behalten.
  ; IsValid als Verzweigung (der DSL baut Utilities|IsValid in Ausdrücken als Makro mit Ausführungs-Pins)
  (Utilities|Casting|CastToBP_AshEnemy_Bandit_Base :Object (Components|GetOwner)
    (:then
      (bind bandit (Utilities|Casting|CastToBP_AshEnemy_Bandit_Base :Object (Components|GetOwner)))
      (Utilities|IsValid ${BV("AshBanditMeshAsset")}
        (:"Is Valid"
          (for c (Actor|GetComponentsByClass :self bandit :ComponentClass "/Script/Engine.SkeletalMeshComponent")
            (if (Components|ComponentHasTag :self c :Tag "AshBanditMesh")
              (Components|SkeletalMesh|SetSkeletalMeshAsset :self c :NewMesh ${BV("AshBanditMeshAsset")}))))))
    (:CastFailed)))`);
await writeFn(AB, "SetupMovement", [], `(fn SetupMovement ()
  ; S7even 03.10. „bewegen sich wie Bots“: ESRPG-Menschen fahren mit 2048 cm/s² an und bremsen ebenso (gemessen bis
  ; 16 000 cm/s² über 0,1 s) -> weicher, wie ein Mensch mit Gewicht
  (Utilities|Casting|CastToCharacter :Object (Components|GetOwner)
    (:then
      (bind cm (Class|Character|GetCharacterMovement :self (Utilities|Casting|CastToCharacter :Object (Components|GetOwner))))
      (Class|CharacterMovementComponent|SetMaxAcceleration :self cm :MaxAcceleration 1000.0)
      (Class|CharacterMovementComponent|SetBrakingDecelerationWalking :self cm :BrakingDecelerationWalking 1000.0))
    (:CastFailed)))`);
await writeFn(AB, "ApplyStats", [], `(fn ApplyStats ()
  ; Server: ESRPG-Attribut-Vorlage der Rolle setzen, neu einlesen, Leben auf das neue Maximum.
  ; Bauteil über die Klasse holen – der Getter GetAttributesComponent ist mehrdeutig (gleichnamige Variable am
  ; ESRPG-Schadens-Bauteil, der DSL nahm die falsche Klasse; Lehre wie LastHitBy 03.10.)
  (Utilities|Casting|CastToBP_AshEnemy_Bandit_Base :Object (Components|GetOwner)
    (:then
      (bind bandit (Utilities|Casting|CastToBP_AshEnemy_Bandit_Base :Object (Components|GetOwner)))
      (if (Networking|HasAuthority :self bandit)
        (Utilities|Casting|CastToBP_AttributesComponent :Object (Actor|GetComponentByClass :self bandit :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_AttributesComponent.BP_AttributesComponent_C")
          (:then
            (bind attrs (Utilities|Casting|CastToBP_AttributesComponent :Object (Actor|GetComponentByClass :self bandit :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_AttributesComponent.BP_AttributesComponent_C")))
            (Class|BPAttributesComponent|SetAttributesPreset :self attrs :AttributesPreset ${BV("AshAttributesRow")})
            (Class|BPAttributesComponent|InitComponent :self attrs)
            (State|ChangeHealth :self bandit :Value 100000.0 :Percent false))
          (:CastFailed))))
    (:CastFailed)))`);
await ensureVars(AB, [["HitReactCooldown", "float", combat], ["LastHitReact", "float"], ["StaggerUntil", "float"],
  ["Repositioning", "bool"], ["Fleeing", "bool"], ["ChargeState", "int"]]);
await call("compile_blueprint", { blueprint: { refPath: AB }, warnings_as_errors: false });
await writeFn(AB, "AllowHitReaction", [["Allowed", "bool", "out"]], `(fn AllowHitReaction ()
  ; Server, bei jedem Treffer: Reaktion erlaubt, wenn die letzte mindestens HitReactCooldown s her ist (merkt sich dann die Zeit)
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (if (>= (- now (Variables|Default|GetLastHitReact)) (Variables|Ash|Combat|GetHitReactCooldown))
    (Variables|Default|SetLastHitReact now)
    (return true)
    (else
      (return false))))`);
await writeFn(AB, "Stagger", [["Seconds", "float"]], `(fn Stagger (Seconds)
  ; Server: pariert -> KI aus (keine Angriffe), nach Seconds wieder an
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (AI|DisableAI :self (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
      (Variables|Default|SetStaggerUntil (+ (Utilities|Time|GetGameTimeinSeconds) Seconds))
      ; Review 06.10.: pariert im Ausholen/Sturm -> Ansturm abbrechen (EndCharge lässt die KI wegen StaggerUntil aus)
      (if (!= (Variables|Default|GetChargeState) 0)
        (CallFunction|EndCharge))
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "EndStagger" :Time Seconds :bLooping false))
    (:CastFailed)))`);
await writeFn(AB, "EndStagger", [], `(fn EndStagger ()
  ; Server: KI wieder an – nur wenn der Bandit noch lebt (Tod schaltet die KI selbst ab) und nicht gerade umsetzt oder flieht
  ; (das Ende des Umsetzens schaltet sie dann ein)
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
      ; Review 06.10.: während eines Ansturms (Ausholen/Sturm) nicht – sonst zieht der ESRPG-Baum gegen den Ansturm; dessen
      ; Ende schaltet die KI ein
      (if (and (and (Class|BPCharacterBase|GetIsAlive :self ch) (== (Variables|Default|GetChargeState) 0))
               (and (not (Variables|Default|GetRepositioning)) (not (Variables|Default|GetFleeing))))
        (AI|EnableAI :self ch)))
    (:CastFailed)))`);
await ensureVars(AB, [["FleeBelowHealth", "float", combat], ["FleeDistance", "float", combat], ["Fleeing", "bool"],
  ["FleeFrom", { class: "/Script/Engine.Actor" }]]);
await call("compile_blueprint", { blueprint: { refPath: AB }, warnings_as_errors: false });
await writeFn(AB, "FleeTick", [], `(fn FleeTick ()
  ; Server, lebend: Flucht beginnen (unter FleeBelowHealth) bzw. weiter weglaufen, solange der Gegner näher als FleeDistance ist
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
      ; Handtest 2 Task 9: erst betäuben (unter 25 %), solange betäubt/hingerichtet keine Flucht
      (CallFunction|WehrlosPruefen)
      (if (and (and (Networking|HasAuthority :self ch) (Class|BPCharacterBase|GetIsAlive :self ch))
               (and (not (Variables|Default|GetWehrlos)) (not (Variables|Default|GetWirdHingerichtet))))
        (if (and (not (Variables|Default|GetFleeing))
                 (< (Class|BPCharacterBase|GetHealth :self ch) (* (Class|BPCharacterBase|GetMaxHealth :self ch) (Variables|Ash|Combat|GetFleeBelowHealth))))
          (Variables|Default|SetFleeing true)
          ; Review 06.10.: Flucht mitten im Ansturm – Sturmtempo, Beschleunigung und Blick zurücksetzen (ChargeTick läuft beim
          ; Fliehen nicht mehr und hätte sie sonst nie beendet: Anführer floh im Sturmtempo rückwärts)
          (if (!= (Variables|Default|GetChargeState) 0)
            (CallFunction|EndCharge))
          (AI|DisableAI :self ch)
          ; laufenden Schlag abbrechen – sonst trifft der Schwung noch nach Fluchtbeginn (Test 03.10.: 23 Schaden). Mit der
          ; Schlag-Animation enden ihre Zustands-Notifies (IsAttacking …). ResetInteractionStates gibt es zweimal mit derselben
          ; DSL-Kennung (06.10.: der DSL griff die falsche Klasse) -> nicht mehr aufgerufen
          (Animation|StopAnimMontage :self ch)
          (Class|BPCharacterBase|SetShouldRun :self ch :ShouldRun true)
          ; Handtest 06.10. (ng7b/g7): er lief rückwärts weg, Gesicht zum Spieler – ESRPG dreht die Figur zum TargetActor.
          ; Beim Fliehen Wahrnehmung aus (sonst setzt sie das Ziel sofort wieder), dann Ziel und Bedrohung löschen
          ; (erst FleeFrom merken; der IsValid-Zweig beendet den Ablauf, darum in beiden Zweigen)
          (Class|BPCharacterBase|SetIsEnabledPerception :self ch :IsEnabledPerception false)
          (Utilities|IsValid (Class|BPCharacterBase|GetTargetActor :self ch)
            (:"Is Valid"
              (Variables|Default|SetFleeFrom (Class|BPCharacterBase|GetTargetActor :self ch))
              (AI|ClearTargetActor :self ch)
              (AI|ClearThreatActor :self ch))
            (:"Is Not Valid"
              (Variables|Default|SetFleeFrom (Game|GetPlayerPawn :PlayerIndex 0))
              (AI|ClearThreatActor :self ch)))
          (else
            (if (Variables|Default|GetFleeing)
              ; ESRPG schaltet die KI bei Alarm/neuem Controller wieder ein -> während der Flucht immer aus (Test 03.10.)
              (if (Class|BPCharacterBase|GetIsEnabledAI :self ch)
                (AI|DisableAI :self ch))
              ; ein neuer Treffer setzt das Ziel wieder (AddAggressiveActor) -> beim Fliehen jedes Mal löschen
              (AI|ClearTargetActor :self ch)
              (Utilities|IsValid (Variables|Default|GetFleeFrom)
                (:"Is Valid"
                  (bind away (- (Transformation|GetActorLocation :self ch) (Transformation|GetActorLocation :self (Variables|Default|GetFleeFrom))))
                  ; in Etappen von 8 m weg (ein Ziel 25 m weit läge oft außerhalb des Navigationsnetzes -> kein Weg);
                  ; Etappenziel aufs Netz legen (Test 03.10.: ohne das stand der Bandit am Rand des Testbodens still)
                  (bind (navpoint onnav) (AI|Navigation|ProjectPointtoNavigation
                    :Point (+ (Transformation|GetActorLocation :self ch) (* (Math|Vector|Normalize away) 800.0))
                    :QueryExtent (Math|Vector|MakeVector :X 600.0 :Y 600.0 :Z 300.0)))
                  (if (and onnav (< (Math|Vector|VectorLength away) (Variables|Ash|Combat|GetFleeDistance)))
                    (AI|Navigation|SimpleMovetoLocation :Controller (Pawn|GetController :self ch) :Goal navpoint)
                    ; Handtest 06.10. (ng7b): ohne Fokus hält der KI-Controller die alte Blickrichtung (zum Spieler) und die
                    ; Figur rennt rückwärts -> Fokuspunkt = Etappenziel, dann schaut sie in Laufrichtung
                    (AI|SetFocalPoint :self (Utilities|Casting|CastToAIController :Object (Pawn|GetController :self ch)) :FP navpoint)))))))))
    (:CastFailed)))`);
// Handtest 2 Task 9 (S7even 12.10.): wehrlos unter 25 % (einmal 4 s), Zeilen-Abspieler für Betäubung und Hinrichtung
// Teil-Lauf ohne den Rest dieses Skripts: MSYS_NO_PATHCONV=1 node Tools/bewegung_abp.mjs bandit_wehrlos (liest die Funktionen hier)
await ensureVars(AB, [["Wehrlos", "bool"], ["WarWehrlos", "bool"], ["WirdHingerichtet", "bool"]]);
await ensureFn(AB, "SpieleZeile", [["Zeile", "name"]]);
await writeFn(AB, "SpieleZeile", [["Zeile", "name"]], `(fn SpieleZeile (Zeile)
  ; Server: Zeile aus DT_AshAnimations_Bandit sofort abspielen (ESRPG-Weg mit Multicast; ohne IsCanInteract – nach Treffern sonst gesperrt)
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
      (bind (found pd) (Interactions|Base|FindInteractionPlayData :self ch :InteractionHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "/Game/Ash/Characters/Enemies/DT_AshAnimations_Bandit.DT_AshAnimations_Bandit" :RowName Zeile)))
      (if found
        (bind (mp ap) (Utilities|Struct|BreakSTRInteractionPlayData pd))
        (Interactions|Base|TryPlayMontageorAnimation :self ch :MontagePlayData mp :AnimationPlayData ap)))
    (:CastFailed)))`);
await writeFn(AB, "WehrlosPruefen", [], `(fn WehrlosPruefen ()
  ; Server: einmal unter 25 % Leben (Stellknopf hier) -> 4 s betäubt: Ansturm ab, KI aus, Schlag ab, Betäubung Start -> Schleife -> Ende
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
      (if (and (and (Networking|HasAuthority :self ch) (Class|BPCharacterBase|GetIsAlive :self ch))
               (and (not (Variables|Default|GetWarWehrlos)) (< (Class|BPCharacterBase|GetHealth :self ch) (* (Class|BPCharacterBase|GetMaxHealth :self ch) 0.25))))
        (Variables|Default|SetWarWehrlos true)
        (Variables|Default|SetWehrlos true)
        (if (!= (Variables|Default|GetChargeState) 0)
          (CallFunction|EndCharge))
        (AI|DisableAI :self ch)
        (Animation|StopAnimMontage :self ch)
        (CallFunction|SpieleZeile :Zeile "Ash_Betaeubt_Start")
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "WehrlosSchleife" :Time 0.8 :bLooping false)
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "WehrlosEnde" :Time 4.0 :bLooping false)))
    (:CastFailed)))`);
await ensureFn(AB, "HinrichtbarInfo", [["Lebt", "bool", "out"], ["Ahnungslos", "bool", "out"], ["Leben", "float", "out"]]);
await writeFn(AB, "HinrichtbarInfo", [], `(fn HinrichtbarInfo ()
  ; für BP_AshPlayerCharacter AshHinrichtungSuchen (fremde ESRPG-Werte sind dort nicht lesbar): lebt, ahnungslos (kein TargetActor), Leben
  (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
  ; „ahnungslos“ als Wert über IsValidClass(GetClass …): „Utilities|IsValid“ baut der DSL nur als Verzweigungs-Makro, als Wert wurde es
  ; „(not false)“ = jeder Bandit ahnungslos (Schleichangriff auch auf kämpfende Banditen; Fund 17.10., Tools/dsl_isvalid_pruefen.py)
  (return (Class|BPCharacterBase|GetIsAlive :self ch) (not (Utilities|IsValidClass (Utilities|GetClass (Class|BPCharacterBase|GetTargetActor :self ch)))) (Class|BPCharacterBase|GetHealth :self ch)))`);
await writeFn(AB, "WehrlosSchleife", [], `(fn WehrlosSchleife ()
  (if (and (Variables|Default|GetWehrlos) (not (Variables|Default|GetWirdHingerichtet)))
    (CallFunction|SpieleZeile :Zeile "Ash_Betaeubt_Schleife")))`);
await writeFn(AB, "WehrlosEnde", [], `(fn WehrlosEnde ()
  ; Server: Betäubung vorbei (nicht, wenn er gerade hingerichtet wird) -> aufstehen, KI nach dem Aufstehen wieder an (EndStagger-Regeln)
  (if (and (Variables|Default|GetWehrlos) (not (Variables|Default|GetWirdHingerichtet)))
    (Variables|Default|SetWehrlos false)
    ; 01.11.: in den 4 s erholt er sich über die Fluchtgrenze -> nach der Betäubung flieht er immer (nur wer überhaupt flieht)
    (Variables|Ash|Combat|SetFleeBelowHealth (select (> (Variables|Ash|Combat|GetFleeBelowHealth) 0.0) 1.0 (Variables|Ash|Combat|GetFleeBelowHealth)))
    (CallFunction|SpieleZeile :Zeile "Ash_Betaeubt_Ende")
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "EndStagger" :Time 0.85 :bLooping false)))`);
await ensureVars(BB, [["AshCanCharge", "bool", combat]]);   // je Rolle (Anführer an) – an der Figur, nicht am geerbten Bauteil
await call("compile_blueprint", { blueprint: { refPath: BB }, warnings_as_errors: false });
await ensureVars(AB, [["ChargeMinDist", "float", combat], ["ChargeMaxDist", "float", combat],
  ["ChargeCooldown", "float", combat], ["ChargeWindup", "float", combat], ["ChargeSpeed", "float", combat],
  ["ChargeDamage", "float", combat], ["LastCharge", "float"], ["ChargeState", "int"], ["ChargeStart", "float"], ["ChargeHit", "bool"],
  ["ChargeTarget", { class: "/Script/Engine.Actor" }], ["Repositioning", "bool"]]);
await call("compile_blueprint", { blueprint: { refPath: AB }, warnings_as_errors: false });
const CV = n => `(Variables|Ash|Combat|Get${n})`;
const DV = n => `(Variables|Default|Get${n})`;
await ensureVars(AB, [["AttackPause", "float", combat], ["StaggerUntil", "float"]]);
await call("compile_blueprint", { blueprint: { refPath: AB }, warnings_as_errors: false });
await writeFn(AB, "EndCharge", [], `(fn EndCharge ()
  ; Ansturm beenden: Tempo zurück, stehen, KI an (wenn lebendig, nicht taumelnd, nicht fliehend – Review 06.10.: ein parierter
  ; Ansturm ließ den Anführer sonst nie taumeln). Danach AttackPause s kein Schlag (Review 06.10.: sonst folgte 0,5 s nach dem
  ; Sturmtreffer 30 ein Schwerthieb 25 – kaum ausweichbar)
  (Variables|Default|SetChargeState 0)
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
      (State|OverrideWalkSpeed :self ch :ShouldOverrideWalkSpeed false :OverridedWalkSpeed 0.0 :OverridedWalkInterpSpeed 10.0)
      (Class|CharacterMovementComponent|SetMaxAcceleration :self (Class|Character|GetCharacterMovement :self ch) :MaxAcceleration 1000.0)
      (AI|ClearFocus :self (Utilities|Casting|CastToAIController :Object (Pawn|GetController :self ch)))
      (AI|Navigation|StopMovement :self (Pawn|GetController :self ch))
      (if (and (and (Class|BPCharacterBase|GetIsAlive :self ch) (not (Variables|Default|GetFleeing)))
               (>= (Utilities|Time|GetGameTimeinSeconds) (Variables|Default|GetStaggerUntil)))
        (AI|EnableAI :self ch))
      (Utilities|Casting|CastToBP_AbilitySystemComponent :Object (Actor|GetComponentByClass :self ch :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_AbilitySystemComponent.BP_AbilitySystemComponent_C")
        (:then
          (bind asc (Utilities|Casting|CastToBP_AbilitySystemComponent :Object (Actor|GetComponentByClass :self ch :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_AbilitySystemComponent.BP_AbilitySystemComponent_C")))
          (bind ok (Abilities|StartAbilityCooldown asc (Utilities|Name|MakeLiteralName "Attack") ${CV("AttackPause")})))
        (:CastFailed)))
    (:CastFailed)))`);
await writeFn(AB, "ChargeTick", [], `(fn ChargeTick ()
  (Utilities|Casting|CastToBP_AshEnemy_Bandit_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_AshEnemy_Bandit_Base :Object (Components|GetOwner)))
      (bind now (Utilities|Time|GetGameTimeinSeconds))
      (if (and (and (Networking|HasAuthority :self ch) (Class|BPAshEnemyBanditBase|GetAshCanCharge :self ch))
               (and (and (Class|BPCharacterBase|GetIsAlive :self ch) (not ${DV("Fleeing")})) (not ${DV("Repositioning")})))
        (if (== ${DV("ChargeState")} 0)
          ; bereit? Ziel gültig, Abstand passt, Abklingzeit vorbei, in Sicht
          ; nur mit Steuerung (ohne Controller – Tod, Test ohne KI – keine Sichtprüfung; sonst Laufzeitfehler 03.10.)
          (Utilities|IsValid (Pawn|GetController :self ch)
            (:"Is Valid"
          (Utilities|IsValid (Class|BPCharacterBase|GetTargetActor :self ch)
            (:"Is Valid"
              (bind tgt (Class|BPCharacterBase|GetTargetActor :self ch))
              (bind d (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self ch) (Transformation|GetActorLocation :self tgt)))
              ; Review 06.10.: nicht während des Taumelns (pariert) und nur mit eingeschalteter KI
              (if (and (and (and (>= d ${CV("ChargeMinDist")}) (<= d ${CV("ChargeMaxDist")}))
                            (and (>= now ${DV("StaggerUntil")}) (Class|BPCharacterBase|GetIsEnabledAI :self ch)))
                       (and (>= (- now ${DV("LastCharge")}) ${CV("ChargeCooldown")})
                            (Controller|LineOfSightTo :self (Pawn|GetController :self ch) :Other tgt)))
                (Variables|Default|SetChargeTarget tgt)
                (Variables|Default|SetLastCharge now)
                (Variables|Default|SetChargeStart now)
                (Variables|Default|SetChargeState 1)
                (AI|DisableAI :self ch)
                ; zum Ziel drehen über den Blickfokus (ESRPG dreht weich) statt SetActorRotation (Messung: 6500 °/s Ruck)
                (AI|SetFocus :self (Utilities|Casting|CastToAIController :Object (Pawn|GetController :self ch)) :NewFocus tgt))))))
          (else
            (if (== ${DV("ChargeState")} 1)
              ; Ausholen vorbei -> stürmen: Tempo hoch, durch das Ziel hindurch (2 m dahinter)
              (if (>= (- now ${DV("ChargeStart")}) ${CV("ChargeWindup")})
                (Variables|Default|SetChargeState 2)
                (Variables|Default|SetChargeStart now)
                (Variables|Default|SetChargeHit false)
                (State|OverrideWalkSpeed :self ch :ShouldOverrideWalkSpeed true :OverridedWalkSpeed ${CV("ChargeSpeed")} :OverridedWalkInterpSpeed 100.0)
                ; Sturm explosiv: volle Beschleunigung (sonst 1000 – SetupMovement – und der Anführer käme in 1,2 s nicht an)
                (Class|CharacterMovementComponent|SetMaxAcceleration :self (Class|Character|GetCharacterMovement :self ch) :MaxAcceleration 4000.0)
                (AI|Navigation|SimpleMovetoLocation :Controller (Pawn|GetController :self ch)
                  :Goal (+ (Transformation|GetActorLocation :self ${DV("ChargeTarget")})
                           (* (Math|Vector|Normalize (- (Transformation|GetActorLocation :self ${DV("ChargeTarget")}) (Transformation|GetActorLocation :self ch))) 200.0))))
              (else
                ; Sturm: einmal treffen, wenn nah genug; Ende nach Treffer oder 1,2 s
                (if (and (not ${DV("ChargeHit")})
                         (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self ch) (Transformation|GetActorLocation :self ${DV("ChargeTarget")})) 180.0))
                  (Variables|Default|SetChargeHit true)
                  (DamageSystemLibrary|ApplyDamage|ApplyAdvancedPointDamage :DamagedActor ${DV("ChargeTarget")}
                    :DamageData (DamageSystemLibrary|MakeDamageData|MakeCommonDamageData :Damage ${CV("ChargeDamage")} :DamageTypeClass "/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee.BP_DamageType_Melee_C")
                    :HitFromDirection (Transformation|GetActorLocation :self ch) :EventInstigator (Pawn|GetController :self ch) :DamageCauser ch)
                  (CallFunction|EndCharge)
                  (else
                    (if (>= (- now ${DV("ChargeStart")}) 1.2)
                      (CallFunction|EndCharge))))))))))
    (:CastFailed)))`);
await ensureVars(BB, [["AshSpread", "bool", combat]]);
await call("compile_blueprint", { blueprint: { refPath: BB }, warnings_as_errors: false });
await ensureVars(AB, [["SlotIndex", "int"], ["SlotCount", "int"], ["SlotFirst", { class: "/Script/Engine.Actor" }],
  ["Repositioning", "bool"], ["RepoStart", "float"], ["RepoGoal", { refPath: "/Script/CoreUObject.Vector" }], ["RepoEnd", "float"]]);
await call("compile_blueprint", { blueprint: { refPath: AB }, warnings_as_errors: false });
await writeFn(AB, "SpreadTick", [], `(fn SpreadTick ()
  (Utilities|Casting|CastToBP_AshEnemy_Bandit_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_AshEnemy_Bandit_Base :Object (Components|GetOwner)))
      (if (Variables|Default|GetRepositioning)
        ; unterwegs zum Ring-Platz (KI aus, damit der ESRPG-Baum nicht dagegen zieht): angekommen (< 0,8 m) oder 2,5 s -> KI an;
        ; neu gesetzt erst ab 1,1 m Abweichung und frühestens 3 s nach dem letzten Umsetzen (sonst setzten sich Banditen,
        ; vom Spieler weggeschoben, dauernd neu und schlugen nie zu)
        ; waagrecht messen (Review 06.10.: der Platz liegt auf dem Navigationsnetz = Bodenhöhe, die Figur ca. 90 cm höher ->
        ; „angekommen < 0,8 m“ war nie erfüllt, jedes Umsetzen lief die vollen 2,5 s mit pausiertem Baum)
        (if (or (< (Math|Vector|VectorLengthXY (- (Transformation|GetActorLocation :self ch) (Variables|Default|GetRepoGoal))) 80.0)
                (or (> (- (Utilities|Time|GetGameTimeinSeconds) (Variables|Default|GetRepoStart)) 2.5)
                    (or (Variables|Default|GetFleeing) (not (Class|BPCharacterBase|GetIsAlive :self ch)))))
          (Variables|Default|SetRepositioning false)
          (Variables|Default|SetRepoEnd (Utilities|Time|GetGameTimeinSeconds))
          (AI|ClearFocus :self (Utilities|Casting|CastToAIController :Object (Pawn|GetController :self ch)))
          (if (and (and (Class|BPCharacterBase|GetIsAlive :self ch) (not (Variables|Default|GetFleeing)))
                   (>= (Utilities|Time|GetGameTimeinSeconds) (Variables|Default|GetStaggerUntil)))   ; Taumeln nicht verkürzen
            (AI|EnableAI :self ch)))
        (else
      (if (and (and (Networking|HasAuthority :self ch) (Class|BPAshEnemyBanditBase|GetAshSpread :self ch))
               (and (and (Class|BPCharacterBase|GetIsAlive :self ch) (Class|BPCharacterBase|GetIsEnabledAI :self ch))
                    (and (not (Variables|Default|GetFleeing)) (== (Variables|Default|GetChargeState) 0))))
        (Utilities|IsValid (Class|BPCharacterBase|GetTargetActor :self ch)
          (:"Is Valid"
            (bind tgt (Class|BPCharacterBase|GetTargetActor :self ch))
            ; Plätze: alle lebenden Ring-Banditen mit demselben Ziel, in Reihenfolge der Welt (Richtungen fest, s. u.)
            (Variables|Default|SetSlotIndex -1)
            (Variables|Default|SetSlotCount 0)
            (for b (Actor|GetAllActorsOfClass :ActorClass "/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base.BP_AshEnemy_Bandit_Base_C")
              ; nur wer wirklich kämpft (KI an; beim Umsetzen bleibt der Schalter an, nur der Baum pausiert) – alarmierte
              ; Banditen ohne KI zählten sonst mit (Test 03.10.)
              (if (and (and (Class|BPCharacterBase|GetIsAlive :self b) (Class|BPAshEnemyBanditBase|GetAshSpread :self b))
                       (and (== (Class|BPCharacterBase|GetTargetActor :self b) tgt)
                            (or (Class|BPCharacterBase|GetIsEnabledAI :self b) (== b ch))))
                (if (== (Variables|Default|GetSlotCount) 0)
                  (Variables|Default|SetSlotFirst b))
                (if (== b ch)
                  (Variables|Default|SetSlotIndex (Variables|Default|GetSlotCount)))
                (Variables|Default|SetSlotCount (+ (Variables|Default|GetSlotCount) 1))))
            ; angekommen (≤ 3 m, innerhalb MeleeDistance 260 wartet der ESRPG-Baum) oder wartend vor dem Ziel (≤ 10 m, steht – ESRPG-Dienst CheckTargetIsBlocked lässt hinter
            ; Verbündeten warten, Test 03.10.): dann zum Ring-Platz, also um den Verbündeten herum
            (bind dist (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self ch) (Transformation|GetActorLocation :self tgt)))
            ; wer stürmen kann, setzt in Ansturm-Reichweite nicht um (der Ansturm hat dort Vorrang)
            (bind chargezone (and (Class|BPAshEnemyBanditBase|GetAshCanCharge :self ch) (>= dist ${CV("ChargeMinDist")})))
            (bind arrived (or (<= dist 300.0) (and (and (<= dist 1000.0) (not chargezone)) (< (Math|Vector|VectorLength (Transformation|GetVelocity :self ch)) 20.0))))
            ; feste Plätze in Weltrichtung (0°, 360/n, …): ein Bezug auf einen kämpfenden Banditen wanderte mit (Test 03.10.)
            (if (and arrived (and (>= (Variables|Default|GetSlotCount) 2) (>= (Variables|Default|GetSlotIndex) 0)))
              (bind yaw (/ (* 360.0 (Variables|Default|GetSlotIndex)) (Variables|Default|GetSlotCount)))
              (bind (slot onnav) (AI|Navigation|ProjectPointtoNavigation
                :Point (+ (Transformation|GetActorLocation :self tgt) (Math|Vector|RotateVectorAroundAxis :InVect (Math|Vector|MakeVector :X 130.0 :Y 0.0 :Z 0.0) :AngleDeg yaw :Axis (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 1.0)))
                :QueryExtent (Math|Vector|MakeVector :X 100.0 :Y 100.0 :Z 200.0)))
              ; waagrecht (Höhe s. o.), nicht mitten im Schlag (Review 06.10.: sonst rutscht der Bandit, während der Hieb trifft)
              (if (and (and onnav (> (Math|Vector|VectorLengthXY (- (Transformation|GetActorLocation :self ch) slot)) 110.0))
                       (and (> (- (Utilities|Time|GetGameTimeinSeconds) (Variables|Default|GetRepoEnd)) 3.0)
                            (not (Class|BPCharacterBase|GetIsAttacking :self ch))))
                (Variables|Default|SetRepoGoal slot)
                (Variables|Default|SetRepoStart (Utilities|Time|GetGameTimeinSeconds))
                (Variables|Default|SetRepositioning true)
                ; Baum pausieren (nur Merkzettel IsEnabledAI, der Schalter der Figur bleibt an – sonst zählt sie für die Ring-
                ; Plätze der anderen nicht mit), ohne ESRPGs StopMovement (harter Stopp); Blick bleibt aufs Ziel
                ; gerichtet -> seitlich gehen statt wegdrehen (Messung 03.10.: Drehungen bis 1050 °/s beim Umsetzen)
                ; 09.10.: ohne KI-Steuerung (ruhender Bandit fern der Spieler) kein Blackboard – sonst „Accessed None“ bei jedem Takt
                (bind bb (AI|GetBlackboard :Target ch))
                (if (Utilities|IsValidClass (Utilities|GetClass bb))
                  (AI|Components|Blackboard|SetValueasBool :self bb :KeyName (Utilities|Name|MakeLiteralName "IsEnabledAI") :BoolValue false)
                  (AI|SetFocus :self (Utilities|Casting|CastToAIController :Object (Pawn|GetController :self ch)) :NewFocus tgt)
                  (AI|Navigation|SimpleMovetoLocation :Controller (Pawn|GetController :self ch) :Goal slot))))))))))
    (:CastFailed)))`);
await call("compile_blueprint", { blueprint: { refPath: AB }, warnings_as_errors: false });
// Handtest 04.10. („Ausweichen kaum möglich“): ESRPG-Nahkampfbaum ruft TryAttack alle 0,1 s (Dienst Action_Attack, Abklingzeit
// „Attack“ 0 s) -> Kombos ohne Pause. Bei jedem Schlagbeginn die ESRPG-Abklingzeit „Attack“ selbst für AttackPause s starten:
// der Dienst prüft sie (CheckCooldown) und schlägt erst danach wieder -> keine Kombo, Pause zum Gegenangriff.
await ensureVars(AB, [["AttackPause", "float", combat], ["WasAttacking", "bool"], ["AttackEdge", "bool"]]);
await call("compile_blueprint", { blueprint: { refPath: AB }, warnings_as_errors: false });
await writeFn(AB, "AttackTick", [], `(fn AttackTick ()
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
      (if (Networking|HasAuthority :self ch)
        (bind att (Class|BPCharacterBase|GetIsAttacking :self ch))
        ; Flanke erst in eine Variable (ein reiner Getter würde nach dem Setzen neu gelesen). Nacht 06.10. geprüft: keine Kombo –
        ; die „16 Treffer in 12 s“ waren ein Messfehler der Prüfung (Editor im Hintergrund, ca. 3 Bilder/s, Prüf-Uhr zu langsam)
        (Variables|Default|SetAttackEdge (and att (not (Variables|Default|GetWasAttacking))))
        (Variables|Default|SetWasAttacking att)
        (if (Variables|Default|GetAttackEdge)
          (Utilities|Casting|CastToBP_AbilitySystemComponent :Object (Actor|GetComponentByClass :self ch :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_AbilitySystemComponent.BP_AbilitySystemComponent_C")
            (:then
              (bind asc (Utilities|Casting|CastToBP_AbilitySystemComponent :Object (Actor|GetComponentByClass :self ch :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_AbilitySystemComponent.BP_AbilitySystemComponent_C")))
              (bind ok (Abilities|StartAbilityCooldown asc (Utilities|Name|MakeLiteralName "Attack") (Variables|Ash|Combat|GetAttackPause))))
            (:CastFailed)))))
    (:CastFailed)))`);
// Nacht 06.10. (Handtest g8: „Bogenschütze trifft selten“): der ESRPG-Pfeil fliegt in die Blickrichtung des Schützen, die
// nur weich (RInterpTo) zum Ziel dreht; der Baum schießt schon bei ±10° (gemessen 4–17° daneben, erster Pfeil 158°).
// Schützen (AshAimArrows der Figur) richten den Controller-Blick fest aufs Ziel (SetFocus) -> Schussrichtung = Ziel.
// Nahkämpfer bleiben bei der weichen Drehung (S7even 03.10. „wie Bots“). Flucht: Blick frei.
await ensureVars(BB, [["AshAimArrows", "bool", combat]]);
await call("compile_blueprint", { blueprint: { refPath: BB }, warnings_as_errors: false });
await writeFn(AB, "AimTick", [], `(fn AimTick ()
  (Utilities|Casting|CastToBP_AshEnemy_Bandit_Base :Object (Components|GetOwner)
    (:then
      (bind bandit (Utilities|Casting|CastToBP_AshEnemy_Bandit_Base :Object (Components|GetOwner)))
      (if (and (Networking|HasAuthority :self bandit) ${BV("AshAimArrows")})
        (Utilities|Casting|CastToAIController :Object (Pawn|GetController :self bandit)
          (:then
            (bind ai (Utilities|Casting|CastToAIController :Object (Pawn|GetController :self bandit)))
            ; beim Fliehen setzt FleeTick den Fokuspunkt (Etappenziel) – hier nicht anfassen
            (if (not (Variables|Default|GetFleeing))
              (Utilities|IsValid (Class|BPCharacterBase|GetTargetActor :self bandit)
                (:"Is Valid"
                  (AI|SetFocus :self ai :NewFocus (Class|BPCharacterBase|GetTargetActor :self bandit)))
                (:"Is Not Valid"
                  (AI|ClearFocus :self ai)))))
          (:CastFailed))))
    (:CastFailed)))`);
await writeFn(AB, "RefreshTarget", [], `(fn RefreshTarget ()
  ; Server, 0,3 s nach BeginPlay (Review 06.10., ESRPG-Rennen): ein Ziel, das vor RunAI (0,1 s nach BeginPlay) gesetzt wurde,
  ; steht nur an der Figur, nicht im Blackboard (UpdateTargetActor schreibt nur bei leerem Ziel) -> der Bandit läuft mit,
  ; greift aber nie an. Einmal nachtragen (Threat + Target, wie ESRPG beim Erkennen).
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
      (if (and (Networking|HasAuthority :self ch) (Class|BPCharacterBase|GetIsAlive :self ch))
        (Utilities|IsValid (Class|BPCharacterBase|GetTargetActor :self ch)
          (:"Is Valid"
            (bind bb (AI|GetBlackboard :Target ch))
            (Utilities|IsValid (AI|Components|Blackboard|GetValueasObject :self bb :KeyName (Utilities|Name|MakeLiteralName "TargetActor"))
              (:"Is Not Valid"
                (AI|Components|Blackboard|SetValueasObject :self bb :KeyName (Utilities|Name|MakeLiteralName "ThreatActor") :ObjectValue (Class|BPCharacterBase|GetTargetActor :self ch))
                (AI|Components|Blackboard|SetValueasObject :self bb :KeyName (Utilities|Name|MakeLiteralName "TargetActor") :ObjectValue (Class|BPCharacterBase|GetTargetActor :self ch))))))))
    (:CastFailed)))`);
await call("compile_blueprint", { blueprint: { refPath: AB }, warnings_as_errors: false });
{
  const graph = { refPath: `${AB}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (CallFunction|HideJess)
  (CallFunction|ApplyLook)
  (CallFunction|SetupMovement)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ApplyStats" :Time 0.1 :bLooping false)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "RefreshTarget" :Time 0.3 :bLooping false)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "FleeTick" :Time 0.25 :bLooping true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ChargeTick" :Time 0.1 :bLooping true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "SpreadTick" :Time 0.25 :bLooping true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AttackTick" :Time 0.05 :bLooping true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AimTick" :Time 0.1 :bLooping true))` });
}
await compile(AB);

// Freundestreffer: ESRPG-Original (IsBlocking und Treffer bricht den Block nicht) oder Angreifer ist Fraktionsfreund
if (!(await graphNames(BB)).includes("CheckBlocking")) await call("add_function_graph", { blueprint: { refPath: BB }, graph_name: "CheckBlocking" });
await ensureVars(BB, [["AshHitReactNone", { refPath: "/Script/Engine.DataTableRowHandle" }, combat]]);
await call("compile_blueprint", { blueprint: { refPath: BB }, warnings_as_errors: false });
await writeFn(BB, "CheckBlocking", [], `(fn CheckBlocking (DamageData InstigatedBy DamageCauser HitInfo)
  ; Banditen schlagen nicht auf Freunde durch (TargetIsFriendly ist bei leerem Angreifer false); sonst ESRPG-Block.
  ; Nicht geblockt: Treffer-Reaktion nur, wenn AshBandit sie erlaubt (Abklingzeit) – sonst zeigt der Haltungs-Eintrag auf
  ; eine leere Zeile und ESRPG spielt nichts (wie beim Spieler, 7a).
  (bind friendly (AI|TargetIsFriendly DamageCauser))
  (bind blocked (and (Variables|State|Interactions|GetIsBlocking) (not (DamageSystemLibrary|DamageProperties|DoesDamageBreakBlock DamageData))))
  (if (or friendly blocked)
    (return true)
    (else
      ; Review 06.10.: erst prüfen, ob der Treffer überhaupt unterbricht – sonst verbrauchte z. B. ein Schaden ohne Reaktion
      ; das 2,5-s-Fenster (AllowHitReaction merkt sich die Zeit) und der nächste echte Hieb zeigte keine Reaktion
      (if (DamageSystemLibrary|DamageProperties|DoesDamageInterruptAnimations DamageData)
        (bind allowed (Class|ACAshBandit|AllowHitReaction :self (Variables|Default|GetAshBandit)))
        (if allowed
          (Utilities|Map|Add (Variables|Settings|Anims|GetHitReactionAnims) (Variables|State|Interactions|GetStance) (Variables|Settings|Anims|GetDefaultHitReactionAnim))
          (return false)
          (else
            (Utilities|Map|Add (Variables|Settings|Anims|GetHitReactionAnims) (Variables|State|Interactions|GetStance) (Variables|Ash|Combat|GetAshHitReactNone))
            (return false)))
        (else
          (Utilities|Map|Add (Variables|Settings|Anims|GetHitReactionAnims) (Variables|State|Interactions|GetStance) (Variables|Ash|Combat|GetAshHitReactNone))
          (return false))))))`);
await compile(BB);
console.log("ASH-BANDIT fertig");
