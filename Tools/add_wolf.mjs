// Paket 7d (Plan docs/superpowers/plans/2026-10-10-paket-7d-wolf.md): Logik des Wolfs. Abschnitte (Argument):
//   figur   (Task 3) Variablen der Figur, AC_AshWolf HideHumanParts/ApplyStats, ABP (Ereignisse + AnimGraph),
//           BP_AshDebugSpawner.DebugSpawn (nur Prüfungen)
//   kampf   (Task 4) Biss, Treffer-Richtung, Ziel nachtragen          rudel   (Task 5) Einkreisen, Flucht
//   kadaver (Task 6) Tod -> Kadaver                                    revier  (Task 7) BP_AshWolfDen
// Netz: Biss/Treffer/Tod setzt der Server als replizierte Serverzeit an der Figur; ABP_AshWolf liest sie auf jedem Rechner selbst.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_wolf.mjs <abschnitt|alle>   (Editor offen, kein Play)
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
  console.log(`ASH-WOLF Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-WOLF ${short(bp)} kompiliert`); };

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
const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
const link = async (a, ao, an, b, bi, bn) => call("connect_pins", { output_pin: pin(a, "out", idx(ao.output_pins, an)), input_pin: pin(b, "in", idx(bi.input_pins, bn)) });
const EN = "/Game/Ash/Characters/Enemies";
const WOLF = `${EN}/BP_AshEnemy_Wolf.BP_AshEnemy_Wolf`;
const WOLF_C = `${EN}/BP_AshEnemy_Wolf.BP_AshEnemy_Wolf_C`;
const ABP = `${EN}/ABP_AshWolf.ABP_AshWolf`;
const AW = "/Game/Ash/Systems/Combat/AC_AshWolf.AC_AshWolf";
const SPAWNER = "/Game/Ash/Dev/BP_AshDebugSpawner.BP_AshDebugSpawner";   // Prüf-Helfer (Wolfsrevier-Ordner, Testkarte)
const VEC = { refPath: "/Script/CoreUObject.Vector" };
const ANIM = n => `/Game/Vendor/AnimalVarietyPack/Wolf/Animations/${n}.${n}`;
const wolfCat = { category: "Ash|Wolf" };
const ROW = { refPath: "/Script/Engine.DataTableRowHandle" };
const W = n => `(Variables|Ash|Wolf|Get${n})`;       // eigene Variable der Kategorie Ash|Wolf
const D = n => `(Variables|Default|Get${n})`;         // eigene Variable ohne Kategorie
// Knoten-Kennungen im AnimGraph (nachgeschlagen 10.10. mit find_node_types): je Sequenz ein fertiger Abspiel-Knoten,
// Mischen = TwoWayBlend (Pins A, B, Alpha)
const T = { seq: a => `Animation|Sequences|Play'${a}'`, blend: "Animation|Blends|TwoWayBlend", slot: "Animation|Montage|Slot'DefaultSlot'",
  bool: "Animation|Blends|BlendPosesbybool" };

async function figur() {
  // --- Figur: replizierte Zeitwerte (Serverzeit, 0 = nie) und Ash-Werte
  await ensureVars(WOLF, [["AshAttributesRow", ROW, wolfCat], ["AshHitReactNone", ROW, wolfCat],
    ["AshBiteStart", "float", { ...wolfCat, rep: "Replicated" }], ["AshHitStart", "float", { ...wolfCat, rep: "Replicated" }],
    ["AshHitDir", "int", { ...wolfCat, rep: "Replicated" }], ["AshDeathStart", "float", { ...wolfCat, rep: "Replicated" }]]);
  await call("compile_blueprint", { blueprint: { refPath: WOLF }, warnings_as_errors: false });
  // Construction Script bleibt: die Grundfigur setzt dort kein Modell (Vorab V2), nur die Zustands-Anzeige

  // --- AC_AshWolf: Jess-Teile aus (jeder Rechner), Werte (Server)
  await writeFn(AW, "HideHumanParts", [], `(fn HideHumanParts ()
  ; jeder Rechner, BeginPlay: alle Skelett-Modelle der ESRPG-Grundfigur außer dem Hauptmodell (SK_Wolf) unsichtbar – die
  ; Vorlage ist schon leer (create_wolf.py), das hier fängt Laufzeit-Setzungen von ESRPG ab
  (Utilities|Casting|CastToCharacter :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToCharacter :Object (Components|GetOwner)))
      (for c (Actor|GetComponentsByClass :self ch :ComponentClass "/Script/Engine.SkeletalMeshComponent")
        (if (!= c (Class|Character|GetMesh :self ch))
          (Rendering|SetVisibility :self c :bNewVisibility false :bPropagateToChildren false))))
    (:CastFailed)))`);
  await writeFn(AW, "ApplyStats", [], `(fn ApplyStats ()
  ; Server, 0,1 s nach BeginPlay (nach dem ESRPG-Attribut-Bauteil): Vorlage Ash_Wolf (80 Leben), neu einlesen, Leben voll.
  ; Bauteil über die Klasse holen (Getter GetAttributesComponent ist mehrdeutig – Lehre 7b)
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind wolf (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (if (Networking|HasAuthority :self wolf)
        (Utilities|Casting|CastToBP_AttributesComponent :Object (Actor|GetComponentByClass :self wolf :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_AttributesComponent.BP_AttributesComponent_C")
          (:then
            (bind attrs (Utilities|Casting|CastToBP_AttributesComponent :Object (Actor|GetComponentByClass :self wolf :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_AttributesComponent.BP_AttributesComponent_C")))
            (Class|BPAttributesComponent|SetAttributesPreset :self attrs :AttributesPreset (Class|BPAshEnemyWolf|GetAshAttributesRow :self wolf))
            (Class|BPAttributesComponent|InitComponent :self attrs)
            (State|ChangeHealth :self wolf :Value 100000.0 :Percent false))
          (:CastFailed))))
    (:CastFailed)))`);

  // --- ABP_AshWolf: Variablen, Ereignisse
  await ensureVars(ABP, [["WalkAlpha", "float"], ["RunAlpha", "float"], ["Dead", "bool"], ["LastBiteSeen", "float"], ["LastHitSeen", "float"]]);
  await call("compile_blueprint", { blueprint: { refPath: ABP }, warnings_as_errors: false });
  const OWNER = "(Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Animation|TryGetPawnOwner))";
  const MONT = a => `(bind m (Animation|Montage|PlaySlotAnimationasDynamicMontage :self self :Asset "${ANIM(a)}" :SlotNodeName "DefaultSlot" :BlendInTime 0.1 :BlendOutTime 0.2 :InPlayRate 1.0))`;
  {
    const graph = { refPath: `${ABP}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBlueprintInitializeAnimation
  ; spät beigetretener Mitspieler: alte Bisse/Treffer nicht nachspielen
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Animation|TryGetPawnOwner)
    (:then
      (bind w ${OWNER})
      (Variables|Default|SetLastBiteSeen (Class|BPAshEnemyWolf|GetAshBiteStart :self w))
      (Variables|Default|SetLastHitSeen (Class|BPAshEnemyWolf|GetAshHitStart :self w)))
    (:CastFailed)))
(event EventBlueprintUpdateAnimation (DeltaTimeX)
  ; jeder Rechner: Tempo -> Mischung Stehen/Gehen/Rennen; replizierte Serverzeiten der Figur -> Biss/Treffer einmal abspielen
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Animation|TryGetPawnOwner)
    (:then
      (bind w ${OWNER})
      (bind speed (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self w)))
      (Variables|Default|SetWalkAlpha (Math|Float|Clamp(Float) (/ speed 200.0) 0.0 1.0))
      (Variables|Default|SetRunAlpha (Math|Float|Clamp(Float) (/ (- speed 200.0) 300.0) 0.0 1.0))
      (Variables|Default|SetDead (> (Class|BPAshEnemyWolf|GetAshDeathStart :self w) 0.0))
      (if (and (not ${D("Dead")}) (> (Class|BPAshEnemyWolf|GetAshBiteStart :self w) ${D("LastBiteSeen")}))
        (Variables|Default|SetLastBiteSeen (Class|BPAshEnemyWolf|GetAshBiteStart :self w))
        ${MONT("ANIM_Wolf_Bite")})
      (if (and (not ${D("Dead")}) (> (Class|BPAshEnemyWolf|GetAshHitStart :self w) ${D("LastHitSeen")}))
        (Variables|Default|SetLastHitSeen (Class|BPAshEnemyWolf|GetAshHitStart :self w))
        (if (== (Class|BPAshEnemyWolf|GetAshHitDir :self w) 1)
          ${MONT("ANIM_Wolf_GetHitLeft")}
          (else
            (if (== (Class|BPAshEnemyWolf|GetAshHitDir :self w) 2)
              ${MONT("ANIM_Wolf_GetHitRight")}
              (else
                ${MONT("ANIM_Wolf_GetHitFront")}))))))
    (:CastFailed)))` });
  }
  // --- AnimGraph: Stehen -Blend(WalkAlpha)- Gehen -Blend(RunAlpha)- Rennen -> Slot DefaultSlot -> Tod? (Todes-Pose) -> Ausgang
  {
    const graph = { refPath: `${ABP}:AnimGraph` };
    // jedes Mal neu: alles außer dem Ausgang (AnimGraphNode_Root) löschen
    const nodes = await call("find_nodes", { graph, title: "" });
    const root = nodes.find(n => /AnimGraphNode_Root/.test(n.refPath));
    for (const n of nodes) if (n !== root) await call("delete_node", { node: n });
    {
      const make = (type_id, x, y) => call("create_node", { graph, type_id, pos: { x, y } });
      // Sequenz-Knoten nach Höhe (y): Stehen, Gehen, Rennen, Tod – setup_wolf_anim.py setzt danach Schleife (Tod ohne)
      const idle = await make(T.seq("ANIM_Wolf_IdleBreathe"), -1600, 0), walk = await make(T.seq("ANIM_Wolf_Walk"), -1600, 200),
        run = await make(T.seq("ANIM_Wolf_Run"), -1600, 400), death = await make(T.seq("ANIM_Wolf_Death"), -1600, 600);
      const b1 = await make(T.blend, -1200, 100), b2 = await make(T.blend, -900, 250), slot = await make(T.slot, -600, 250), pick = await make(T.bool, -300, 300);
      const gW = await make("Variables|Default|GetWalkAlpha", -1400, 320), gR = await make("Variables|Default|GetRunAlpha", -1100, 420), gD = await make("Variables|Default|GetDead", -500, 520);
      const [ri, ii, wi, rui, di, b1i, b2i, si, pi, gWi, gRi, gDi] = await Promise.all([root, idle, walk, run, death, b1, b2, slot, pick, gW, gR, gD].map(info));
      const out = n => n.output_pins[0].name;
      await link(idle, ii, out(ii), b1, b1i, "A"); await link(walk, wi, out(wi), b1, b1i, "B"); await link(gW, gWi, out(gWi), b1, b1i, "Alpha");
      await link(b1, b1i, out(b1i), b2, b2i, "A"); await link(run, rui, out(rui), b2, b2i, "B"); await link(gR, gRi, out(gRi), b2, b2i, "Alpha");
      await link(b2, b2i, out(b2i), slot, si, "Source");
      await link(slot, si, out(si), pick, pi, "BlendPose_1"); await link(death, di, out(di), pick, pi, "BlendPose_0");   // 0 = wahr (tot)
      await link(gD, gDi, out(gDi), pick, pi, "bActiveValue");
      await link(pick, pi, out(pi), root, ri, "Result");
      console.log("ASH-WOLF AnimGraph gebaut");
    }
  }
  await call("compile_blueprint", { blueprint: { refPath: ABP }, warnings_as_errors: false });

  // --- BP_AshDebugSpawner.DebugSpawn (nur Prüfskripte; Funktions-Bibliotheken dürfen nichts erzeugen, Python im Play auch nicht)
  await writeFn(SPAWNER, "DebugSpawn", [["Which", "int"], ["Location", VEC], ["Spawned", { class: "/Script/Engine.Actor" }, "out"]], `(fn DebugSpawn (Which Location)
  ; NUR für Prüfskripte (Tools/check_wolf.py): Wolf (0), Banditen-Nahkämpfer (1) oder ESRPG-Schwein (2) im laufenden Spiel
  ; erzeugen, mit KI-Controller. Im Spiel ruft das niemand auf.
  (bind tf (Math|Transform|MakeTransform :Location Location))
  (if (== Which 1)
    (bind b (Game|SpawnActorfromClass :Class "/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Melee.BP_AshEnemy_Bandit_Melee_C" :SpawnTransform tf :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
    (Pawn|SpawnDefaultController :self b)
    (return b)
    (else
      (if (== Which 2)
        (bind p (Game|SpawnActorfromClass :Class "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Pig.BP_Character_Pig_C" :SpawnTransform tf :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
        (Pawn|SpawnDefaultController :self p)
        (return p)
        (else
          (bind w (Game|SpawnActorfromClass :Class "${WOLF_C}" :SpawnTransform tf :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
          (Pawn|SpawnDefaultController :self w)
          (return w))))))`);
  await compile(SPAWNER);
}

// BeginPlay von AC_AshWolf: Takte für alle Funktionen, die es schon gibt (die Abschnitte kommen nacheinander, Task 3–6)
const TIMERS = [["ApplyStats", 0.1, false], ["RefreshTarget", 0.3, false], ["BiteTick", 0.1, true], ["RingTick", 0.25, true],
  ["FleeTick", 0.25, true], ["DeathTick", 0.2, true], ["PreyTick", 0.5, true], ["LureTick", 0.5, true]];
async function beginPlay() {
  const have = await graphNames(AW);
  const graph = { refPath: `${AW}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  const lines = TIMERS.filter(([f]) => have.includes(f))
    .map(([f, t, loop]) => `  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "${f}" :Time ${t} :bLooping ${loop})`);
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (CallFunction|HideHumanParts)
${lines.join("\n")})` });
  await compile(AW);
  await compile(WOLF);
}

async function kampf() {
  await ensureVars(AW, [["BiteRange", "float", wolfCat], ["BiteMinDot", "float", wolfCat], ["BiteCooldown", "float", wolfCat],
    ["BiteHitDelay", "float", wolfCat], ["BiteDamage", "float", wolfCat], ["PackBiteGap", "float", wolfCat],
    ["HitReactCooldown", "float", wolfCat], ["BiteTarget", { class: "/Script/Engine.Actor" }], ["PackBlocked", "bool"],
    ["LastHitReact", "float"], ["Fleeing", "bool"]]);
  await call("compile_blueprint", { blueprint: { refPath: AW }, warnings_as_errors: false });
  await writeFn(WOLF, "MarkBite", [], `(fn MarkBite ()
  ; Server: Biss beginnt jetzt – repliziert, ABP_AshWolf spielt ANIM_Wolf_Bite auf jedem Rechner
  (Variables|Ash|Wolf|SetAshBiteStart (Utilities|Time|GetGameTimeinSeconds)))`);
  await compile(WOLF);
  await writeFn(AW, "RefreshTarget", [], `(fn RefreshTarget ()
  ; Server, 0,3 s nach BeginPlay (ESRPG-Rennen, Review 7b 06.10.): ein Ziel aus den ersten 0,1 s steht nur an der Figur, nicht im
  ; Blackboard -> nachtragen (Threat + Target), sonst läuft der Wolf mit, greift aber nie an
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
  await writeFn(AW, "AllowHitReaction", [["Allowed", "bool", "out"]], `(fn AllowHitReaction ()
  ; Server, bei jedem Treffer: Reaktion nur, wenn die letzte mindestens HitReactCooldown s her ist (kein Dauer-Zucken)
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (if (>= (- now ${D("LastHitReact")}) ${W("HitReactCooldown")})
    (Variables|Default|SetLastHitReact now)
    (return true)
    (else
      (return false))))`);
  await writeFn(AW, "BiteTick", [], `(fn BiteTick ()
  ; Server, alle 0,1 s: lebt, flieht nicht, Abklingzeit vorbei, Ziel lebt, in BiteRange und vor dem Maul (BiteMinDot) und im
  ; Rudel hat in den letzten PackBiteGap s niemand dasselbe Ziel gebissen -> Biss beginnt (Zeitwert für die Animation),
  ; Schaden folgt nach BiteHitDelay (BiteHit), damit Block und Rolle eine Chance haben
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind w (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (bind now (Utilities|Time|GetGameTimeinSeconds))
      (if (and (and (Networking|HasAuthority :self w) (Class|BPCharacterBase|GetIsAlive :self w))
               (and (not ${D("Fleeing")}) (>= (- now (Class|BPAshEnemyWolf|GetAshBiteStart :self w)) ${W("BiteCooldown")})))
        (Utilities|Casting|CastToBP_Character_Base :Object (Class|BPCharacterBase|GetTargetActor :self w)
          (:then
            (bind tgt (Utilities|Casting|CastToBP_Character_Base :Object (Class|BPCharacterBase|GetTargetActor :self w)))
            (bind to (- (Transformation|GetActorLocation :self tgt) (Transformation|GetActorLocation :self w)))
            (bind facing (Math|Vector|DotProduct (Math|Vector|Normalize2D(Vector) to) (Transformation|GetActorForwardVector :self w)))
            (if (and (and (Class|BPCharacterBase|GetIsAlive :self tgt) (<= (Math|Vector|VectorLengthXY to) ${W("BiteRange")}))
                     (>= facing ${W("BiteMinDot")}))
              ; Rudel: hat ein anderer Wolf dasselbe Ziel gerade gebissen?
              (Variables|Default|SetPackBlocked false)
              (for b (Actor|GetAllActorsOfClass :ActorClass "${WOLF_C}")
                (if (and (!= b w) (== (Class|BPCharacterBase|GetTargetActor :self b) tgt))
                  (if (< (- now (Class|BPAshEnemyWolf|GetAshBiteStart :self b)) ${W("PackBiteGap")})
                    (Variables|Default|SetPackBlocked true))))
              (if (not ${D("PackBlocked")})
                (Variables|Default|SetBiteTarget tgt)
                (Class|BPAshEnemyWolf|MarkBite :self w)
                (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "BiteHit" :Time ${W("BiteHitDelay")} :bLooping false))))
          (:CastFailed))))
    (:CastFailed)))`);
  await writeFn(AW, "BiteHit", [], `(fn BiteHit ()
  ; Server, BiteHitDelay s nach Biss-Beginn: lebt der Wolf noch, flieht nicht, und ist das Ziel noch nah (BiteRange + 60 cm)
  ; und grob vorn -> Schaden über den ESRPG-Schadensweg (Block, Rolle, Rüstung wirken wie bei jedem Treffer)
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind w (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (if (and (Class|BPCharacterBase|GetIsAlive :self w) (not ${D("Fleeing")}))
        (Utilities|IsValid ${D("BiteTarget")}
          (:"Is Valid"
            (bind to (- (Transformation|GetActorLocation :self ${D("BiteTarget")}) (Transformation|GetActorLocation :self w)))
            (if (and (<= (Math|Vector|VectorLengthXY to) (+ ${W("BiteRange")} 60.0))
                     (>= (Math|Vector|DotProduct (Math|Vector|Normalize2D(Vector) to) (Transformation|GetActorForwardVector :self w)) 0.5))
              (DamageSystemLibrary|ApplyDamage|ApplyAdvancedPointDamage :DamagedActor ${D("BiteTarget")}
                :DamageData (DamageSystemLibrary|MakeDamageData|MakeCommonDamageData :Damage ${W("BiteDamage")} :DamageTypeClass "/Game/EasySurvivalRPG/Blueprints/Misc/DamageTypes/BP_DamageType_Melee.BP_DamageType_Melee_C")
                :HitFromDirection (Transformation|GetActorLocation :self w) :EventInstigator (Pawn|GetController :self w) :DamageCauser w))))))
    (:CastFailed)))`);
  // Treffer am Wolf: nie ESRPG-Block, Freunde zählen nicht, Reaktion nach Richtung über AshHitStart/AshHitDir (ABP spielt sie)
  if (!(await graphNames(WOLF)).includes("CheckBlocking")) await call("add_function_graph", { blueprint: { refPath: WOLF }, graph_name: "CheckBlocking" });
  await writeFn(WOLF, "CheckBlocking", [], `(fn CheckBlocking (DamageData InstigatedBy DamageCauser HitInfo)
  ; Wolfs-Reaktion spielt ABP_AshWolf aus AshHitStart/AshHitDir (die Grundfigur hat keine Treffer-Animationen – Vorab V2)
  (if (AI|TargetIsFriendly DamageCauser)
    (return true)
    (else
      ; erst prüfen, ob der Treffer überhaupt unterbricht, dann die Abklingzeit fragen (sie merkt sich die Zeit – Review 7b 06.10.)
      (if (DamageSystemLibrary|DamageProperties|DoesDamageInterruptAnimations DamageData)
        (bind allowed (Class|ACAshWolf|AllowHitReaction :self (Variables|Default|GetAshWolf)))
        (if allowed
          (Utilities|IsValid DamageCauser
            (:"Is Valid"
              ; Richtung des Angreifers: vorn (Kegel ±45°), sonst links/rechts nach Seite; erst Richtung, dann Zeit (ABP liest beide)
              (bind to (Math|Vector|Normalize2D(Vector) (- (Transformation|GetActorLocation :self DamageCauser) (Transformation|GetActorLocation))))
              (bind f (Math|Vector|DotProduct to (Transformation|GetActorForwardVector)))
              (bind r (Math|Vector|DotProduct to (Transformation|GetActorRightVector)))
              (Variables|Ash|Wolf|SetAshHitDir (select (>= f 0.7) 0 (select (< r 0.0) 1 2)))
              (Variables|Ash|Wolf|SetAshHitStart (Utilities|Time|GetGameTimeinSeconds))
              (return false))
            (:"Is Not Valid"
              (Variables|Ash|Wolf|SetAshHitDir 0)
              (Variables|Ash|Wolf|SetAshHitStart (Utilities|Time|GetGameTimeinSeconds))
              (return false)))
          (else
            (return false)))
        (else
          (return false))))))`);
  await compile(WOLF);
}

async function rudel() {
  await ensureVars(AW, [["RingRadius", "float", wolfCat], ["RingSpin", "float", wolfCat], ["FleeBelowHealth", "float", wolfCat],
    ["FleeDistance", "float", wolfCat], ["SlotIndex", "int"], ["SlotCount", "int"], ["Repositioning", "bool"], ["RepoStart", "float"],
    ["RepoEnd", "float"], ["RepoGoal", VEC], ["FleeFrom", { class: "/Script/Engine.Actor" }]]);
  await call("compile_blueprint", { blueprint: { refPath: AW }, warnings_as_errors: false });
  // Muster AC_AshBandit.SpreadTick (7b, geprüft): Plätze im Ring um das Ziel, Baum pausieren statt KI aus. Unterschied: der Ring
  // dreht sich langsam (RingSpin °/s) -> das Rudel umkreist das Ziel; gebissen wird aus dem Ring (BiteTick).
  // ponytail: Ring-Logik doppelt zu AC_AshBandit.SpreadTick – zusammenlegen, wenn eine dritte Gegnerart sie braucht.
  await writeFn(AW, "RingTick", [], `(fn RingTick ()
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (bind now (Utilities|Time|GetGameTimeinSeconds))
      (if ${D("Repositioning")}
        ; unterwegs zum Platz: angekommen (< 0,6 m waagrecht), 2 s um, Flucht oder tot -> Baum wieder an
        (if (or (< (Math|Vector|VectorLengthXY (- (Transformation|GetActorLocation :self ch) ${D("RepoGoal")})) 60.0)
                (or (> (- now ${D("RepoStart")}) 2.0) (or ${D("Fleeing")} (not (Class|BPCharacterBase|GetIsAlive :self ch)))))
          (Variables|Default|SetRepositioning false)
          (Variables|Default|SetRepoEnd now)
          (AI|ClearFocus :self (Utilities|Casting|CastToAIController :Object (Pawn|GetController :self ch)))
          (if (and (Class|BPCharacterBase|GetIsAlive :self ch) (not ${D("Fleeing")}))
            (AI|EnableAI :self ch)))
        (else
          (if (and (and (Networking|HasAuthority :self ch) (Class|BPCharacterBase|GetIsAlive :self ch))
                   (and (Class|BPCharacterBase|GetIsEnabledAI :self ch) (not ${D("Fleeing")})))
            (Utilities|IsValid (Class|BPCharacterBase|GetTargetActor :self ch)
              (:"Is Valid"
                (bind tgt (Class|BPCharacterBase|GetTargetActor :self ch))
                ; Plätze: alle lebenden Wölfe mit demselben Ziel (KI an), Reihenfolge der Welt
                (Variables|Default|SetSlotIndex -1)
                (Variables|Default|SetSlotCount 0)
                (for b (Actor|GetAllActorsOfClass :ActorClass "${WOLF_C}")
                  (if (and (Class|BPCharacterBase|GetIsAlive :self b)
                           (and (== (Class|BPCharacterBase|GetTargetActor :self b) tgt) (or (Class|BPCharacterBase|GetIsEnabledAI :self b) (== b ch))))
                    (if (== b ch)
                      (Variables|Default|SetSlotIndex ${D("SlotCount")}))
                    (Variables|Default|SetSlotCount (+ ${D("SlotCount")} 1))))
                (bind dist (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self ch) (Transformation|GetActorLocation :self tgt)))
                ; nur nah am Ziel (≤ 4 m), nicht im Biss (0,8 s nach Biss-Beginn), höchstens alle 2 s neu
                (if (and (and (<= dist 400.0) (and (>= ${D("SlotCount")} 2) (>= ${D("SlotIndex")} 0)))
                         (and (> (- now (Class|BPAshEnemyWolf|GetAshBiteStart :self ch)) 0.8) (> (- now ${D("RepoEnd")}) 2.0)))
                  (bind yaw (+ (/ (* 360.0 ${D("SlotIndex")}) ${D("SlotCount")}) (* now ${W("RingSpin")})))
                  (bind (slot onnav) (AI|Navigation|ProjectPointtoNavigation
                    :Point (+ (Transformation|GetActorLocation :self tgt) (Math|Vector|RotateVectorAroundAxis :InVect (Math|Vector|MakeVector :X ${W("RingRadius")} :Y 0.0 :Z 0.0) :AngleDeg yaw :Axis (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 1.0)))
                    :QueryExtent (Math|Vector|MakeVector :X 100.0 :Y 100.0 :Z 200.0)))
                  (if (and onnav (> (Math|Vector|VectorLengthXY (- (Transformation|GetActorLocation :self ch) slot)) 90.0))
                    (bind bb (AI|GetBlackboard :Target ch))
                    (if (Utilities|IsValidClass (Utilities|GetClass bb))
                      (Variables|Default|SetRepoGoal slot)
                      (Variables|Default|SetRepoStart now)
                      (Variables|Default|SetRepositioning true)
                      ; Baum pausieren (Merkzettel IsEnabledAI), Blick aufs Ziel -> seitlich laufen, nicht wegdrehen
                      (AI|Components|Blackboard|SetValueasBool :self bb :KeyName (Utilities|Name|MakeLiteralName "IsEnabledAI") :BoolValue false)
                      (AI|SetFocus :self (Utilities|Casting|CastToAIController :Object (Pawn|GetController :self ch)) :NewFocus tgt)
                      (AI|Navigation|SimpleMovetoLocation :Controller (Pawn|GetController :self ch) :Goal slot))))))))))
    (:CastFailed)))`);
  // Muster AC_AshBandit.FleeTick (7b, geprüft, Handtest 06.10.): KI und Wahrnehmung aus, Ziel löschen, in 8-m-Etappen weg,
  // Blick in Laufrichtung; kein Zurück in den Kampf. ponytail: doppelt zu AC_AshBandit.FleeTick – zusammenlegen wie oben.
  await writeFn(AW, "FleeTick", [], `(fn FleeTick ()
  (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Components|GetOwner)))
      (if (and (Networking|HasAuthority :self ch) (Class|BPCharacterBase|GetIsAlive :self ch))
        (if (and (not ${D("Fleeing")})
                 (< (Class|BPCharacterBase|GetHealth :self ch) (* (Class|BPCharacterBase|GetMaxHealth :self ch) ${W("FleeBelowHealth")})))
          (Variables|Default|SetFleeing true)
          (AI|DisableAI :self ch)
          (Animation|StopAnimMontage :self ch)
          (Class|BPCharacterBase|SetShouldRun :self ch :ShouldRun true)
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
            (if ${D("Fleeing")}
              (if (Class|BPCharacterBase|GetIsEnabledAI :self ch)
                (AI|DisableAI :self ch))
              (AI|ClearTargetActor :self ch)
              (Utilities|IsValid ${D("FleeFrom")}
                (:"Is Valid"
                  (bind away (- (Transformation|GetActorLocation :self ch) (Transformation|GetActorLocation :self ${D("FleeFrom")})))
                  (bind (navpoint onnav) (AI|Navigation|ProjectPointtoNavigation
                    :Point (+ (Transformation|GetActorLocation :self ch) (* (Math|Vector|Normalize away) 800.0))
                    :QueryExtent (Math|Vector|MakeVector :X 600.0 :Y 600.0 :Z 300.0)))
                  (if (and onnav (< (Math|Vector|VectorLength away) ${W("FleeDistance")}))
                    (AI|Navigation|SimpleMovetoLocation :Controller (Pawn|GetController :self ch) :Goal navpoint)
                    (AI|SetFocalPoint :self (Utilities|Casting|CastToAIController :Object (Pawn|GetController :self ch)) :FP navpoint)))))))))
    (:CastFailed)))`);
}

async function kadaver() {
  await ensureVars(AW, [["CarcassDelay", "float", wolfCat]]);
  await call("compile_blueprint", { blueprint: { refPath: AW }, warnings_as_errors: false });
  await writeFn(WOLF, "MarkDeath", [], `(fn MarkDeath ()
  ; Server: Tod jetzt – repliziert, ABP_AshWolf blendet auf jedem Rechner in die Todes-Pose
  (Variables|Ash|Wolf|SetAshDeathStart (Utilities|Time|GetGameTimeinSeconds)))`);
  await compile(WOLF);
  await writeFn(AW, "DeathTick", [], `(fn DeathTick ()
  ; Server, alle 0,2 s: ESRPG hat den Wolf getötet (IsAlive aus) und der Tod ist noch nicht vermerkt -> Zeitwert setzen, nach
  ; CarcassDelay (Länge der Todes-Animation) Kadaver. Abfragen statt Ereignisverteiler: ein einziger, sicherer Weg.
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind w (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (if (and (Networking|HasAuthority :self w)
               (and (not (Class|BPCharacterBase|GetIsAlive :self w)) (<= (Class|BPAshEnemyWolf|GetAshDeathStart :self w) 0.0)))
        (Class|BPAshEnemyWolf|MarkDeath :self w)
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "SpawnCarcass" :Time ${W("CarcassDelay")} :bLooping false)))
    (:CastFailed)))`);
  await writeFn(AW, "SpawnCarcass", [], `(fn SpawnCarcass ()
  ; Server: Kadaver genau an Ort und Drehung des Wolf-Modells (Pose = letztes Bild der Todes-Animation), dann Wolf und
  ; KI-Controller entfernen. Läuft je Wolf genau einmal (DeathTick setzt AshDeathStart vorher).
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind w (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (if (Networking|HasAuthority :self w)
        (bind m (Class|Character|GetMesh :self w))
        (bind c (Game|SpawnActorfromClass :Class ${D("CarcassClass")}
          :SpawnTransform (Math|Transform|MakeTransform :Location (Transformation|GetWorldLocation :self m) :Rotation (Transformation|GetWorldRotation :self m))
          :CollisionHandlingOverride "AlwaysSpawn"))
        (bind ctl (Pawn|GetController :self w))
        (Utilities|IsValid ctl
          (:"Is Valid" (Actor|DestroyActor :self ctl) (Actor|DestroyActor :self w))
          (:"Is Not Valid" (Actor|DestroyActor :self w)))))
    (:CastFailed)))`);
}

const DEN = "/Game/Ash/Systems/Combat/BP_AshWolfDen.BP_AshWolfDen";
const PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter_C";
async function revier() {
  const ed = { ...wolfCat };
  await ensureVars(DEN, [["PackMin", "int", ed], ["PackMax", "int", ed], ["PackSpots", VEC, { ...ed, container: "ARRAY" }],
    ["DenRadius", "float", ed], ["RespawnDays", "int", ed], ["ActiveFromHour", "float", ed], ["ActiveToHour", "float", ed],
    ["ActivateRadius", "float", ed], ["DeactivateRadius", "float", ed], ["HuntRadius", "float", ed], ["CheckInterval", "float", ed],
    ["EmptySinceDay", "int", ed], ["DormantAlive", "int", ed], ["Active", "bool", ed],
    ["Spawned", { class: WOLF_C }, { container: "ARRAY" }], ["SaveVars", "string", { container: "ARRAY" }], ["AliveCount", "int"],
    ["FightingCount", "int"], ["AwayCount", "int"], ["SpawnLeft", "int"], ["MinPlayerDist", "float"], ["NearestPlayer", { class: "/Script/Engine.Actor" }]]);
  for (const n of ["PackMin", "PackMax", "PackSpots", "DenRadius", "RespawnDays", "ActiveFromHour", "ActiveToHour", "ActivateRadius",
    "DeactivateRadius", "HuntRadius", "EmptySinceDay", "DormantAlive"])
    await call("set_variable_instance_editable", { blueprint: { refPath: DEN }, variable_name: n, instance_editable: true });
  await call("compile_blueprint", { blueprint: { refPath: DEN }, warnings_as_errors: false });
  const OWNED = a => `(or (Utilities|Array|ContainsItem ${D("Spawned")} ${a})
                 (and (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self ${a}) (Transformation|GetActorLocation)) ${W("DenRadius")})
                      (not (Class|ACAshWolf|IsDenFree :self (Class|BPAshEnemyWolf|GetAshWolf :self ${a})))))`;

  await writeFn(DEN, "IsNight", [["Hour", "float"], ["Night", "bool", "out"]], `(fn IsNight (Hour)
  ; Nacht = ActiveFromHour bis ActiveToHour (21–5 geht über Mitternacht)
  (if (> ${W("ActiveFromHour")} ${W("ActiveToHour")})
    (return (or (>= Hour ${W("ActiveFromHour")}) (< Hour ${W("ActiveToHour")})))
    (else
      (return (and (>= Hour ${W("ActiveFromHour")}) (< Hour ${W("ActiveToHour")}))))))`);
  await writeFn(DEN, "CountAlive", [["Alive", "int", "out"]], `(fn CountAlive ()
  ; lebende Wölfe des Reviers: selbst gesetzte (auch weit gelaufene) und alle im DenRadius (auch von ESRPG beim Laden neu
  ; erzeugte, die das Revier nicht kennt); FightingCount = davon mit Ziel
  (Variables|Default|SetAliveCount 0)
  (Variables|Default|SetFightingCount 0)
  (for a (Actor|GetAllActorsOfClass :ActorClass "${WOLF_C}")
    (if (and (Class|BPCharacterBase|GetIsAlive :self a) ${OWNED("a")})
      (Variables|Default|SetAliveCount (+ ${D("AliveCount")} 1))
      ; IsValid als letzte Anweisung (danach ist im DSL kein Code mehr erreichbar)
      (Utilities|IsValid (Class|BPCharacterBase|GetTargetActor :self a)
        (:"Is Valid" (Variables|Default|SetFightingCount (+ ${D("FightingCount")} 1))))))
  (return ${D("AliveCount")}))`);
  await writeFn(DEN, "PlayerDistance", [["Dist", "float", "out"]], `(fn PlayerDistance ()
  ; Abstand des nächsten lebenden, gesteuerten Spielers (sehr groß, wenn keiner da ist); merkt ihn in NearestPlayer
  (Variables|Default|SetMinPlayerDist 1000000000.0)
  (for p (Actor|GetAllActorsOfClass :ActorClass "${PLAYER}")
    (bind d (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self p) (Transformation|GetActorLocation)))
    (if (and (and (Class|BPCharacterBase|GetIsAlive :self p) (Pawn|IsPlayerControlled :self p)) (< d ${D("MinPlayerDist")}))
      (Variables|Default|SetMinPlayerDist d)
      (Variables|Default|SetNearestPlayer p)))
  (return ${D("MinPlayerDist")}))`);
  await writeFn(DEN, "SpawnWolves", [["Count", "int"]], `(fn SpawnWolves (Count)
  ; Server: Count Wölfe auf die ersten Plätze PackSpots (relativ zum Revier, aufs Navigationsnetz gelegt), mit KI-Controller
  (Variables|Default|SetSpawnLeft Count)
  (for o ${W("PackSpots")}
    (if (> ${D("SpawnLeft")} 0)
      (bind (p onnav) (AI|Navigation|ProjectPointtoNavigation :Point (+ (Transformation|GetActorLocation) o)
        :QueryExtent (Math|Vector|MakeVector :X 300.0 :Y 300.0 :Z 500.0)))
      (bind w (Game|SpawnActorfromClass :Class "${WOLF_C}"
        :SpawnTransform (Math|Transform|MakeTransform :Location (+ (select onnav p (+ (Transformation|GetActorLocation) o)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 80.0)))
        :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
      (Pawn|SpawnDefaultController :self w)
      (Utilities|Array|AddUnique ${D("Spawned")} w)
      (Variables|Default|SetSpawnLeft (- ${D("SpawnLeft")} 1)))))`);
  await writeFn(DEN, "SendHome", [], `(fn SendHome ()
  ; Server (S7even 10.10.: „er soll zurück gehen“): eigene Wölfe ohne Ziel, die nicht fliehen und weiter als DenRadius weg sind,
  ; laufen zum Revier zurück – Baum dabei pausiert (Merkzettel IsEnabledAI, Muster RingTick), sonst überschreibt ESRPG den Laufbefehl.
  ; Daheim oder wieder mit Ziel (und nicht beim Umstellen im Ring): Baum wieder an. AwayCount = noch unterwegs.
  (Variables|Default|SetAwayCount 0)
  (for a (Actor|GetAllActorsOfClass :ActorClass "${WOLF_C}")
    (if (and (Class|BPCharacterBase|GetIsAlive :self a) (Utilities|Array|ContainsItem ${D("Spawned")} a))
      (bind aw (Class|BPAshEnemyWolf|GetAshWolf :self a))
      (bind bb (AI|GetBlackboard :Target a))
      (bind away (> (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self a) (Transformation|GetActorLocation)) ${W("DenRadius")}))
      (Utilities|IsValid (Class|BPCharacterBase|GetTargetActor :self a)
        (:"Is Valid"
          (if (not (Class|ACAshWolf|GetRepositioning :self aw))
            (AI|Components|Blackboard|SetValueasBool :self bb :KeyName (Utilities|Name|MakeLiteralName "IsEnabledAI") :BoolValue true)))
        (:"Is Not Valid"
          (if (and away (not (Class|ACAshWolf|GetFleeing :self aw)))
            (Variables|Default|SetAwayCount (+ ${D("AwayCount")} 1))
            (AI|Components|Blackboard|SetValueasBool :self bb :KeyName (Utilities|Name|MakeLiteralName "IsEnabledAI") :BoolValue false)
            ; in 6-m-Etappen (Netz entsteht nur um Figuren herum – das Revier selbst liegt oft außerhalb, Muster FleeTick)
            (bind to (- (Transformation|GetActorLocation) (Transformation|GetActorLocation :self a)))
            (bind (step onnav) (AI|Navigation|ProjectPointtoNavigation
              :Point (+ (Transformation|GetActorLocation :self a) (* (Math|Vector|Normalize2D(Vector) to) (Math|Float|Min(Float) (Math|Vector|VectorLengthXY to) 600.0)))
              :QueryExtent (Math|Vector|MakeVector :X 300.0 :Y 300.0 :Z 300.0)))
            (AI|Navigation|SimpleMovetoLocation :Controller (Pawn|GetController :self a) :Goal (select onnav step (Transformation|GetActorLocation)))
            (else
              (AI|Components|Blackboard|SetValueasBool :self bb :KeyName (Utilities|Name|MakeLiteralName "IsEnabledAI") :BoolValue true))))))))`);
  await writeFn(DEN, "SleepDen", [], `(fn SleepDen ()
  ; Server: lebende Wölfe des Reviers samt KI-Controller entfernen (Kadaver bleiben liegen)
  (for a (Actor|GetAllActorsOfClass :ActorClass "${WOLF_C}")
    (if (and (Class|BPCharacterBase|GetIsAlive :self a) ${OWNED("a")})
      (bind c (Pawn|GetController :self a))
      (Utilities|IsValid c
        (:"Is Valid" (Actor|DestroyActor :self c) (Actor|DestroyActor :self a))
        (:"Is Not Valid" (Actor|DestroyActor :self a)))))
  (Utilities|Array|Clear ${D("Spawned")}))`);
  await writeFn(DEN, "Hunt", [], `(fn Hunt ()
  ; Server, nachts und wach: Wölfe ohne Ziel (nicht fliehend) nehmen den nächsten Spieler im HuntRadius ins Ziel
  ; (ESRPG: aggressiv gegen ihn + Ziel setzen, Override – Namen aus BP_Character_Base)
  (Utilities|IsValid ${D("NearestPlayer")}
    (:"Is Valid"
      (if (<= ${D("MinPlayerDist")} ${W("HuntRadius")})
        (for a (Actor|GetAllActorsOfClass :ActorClass "${WOLF_C}")
          (if (and (and (Class|BPCharacterBase|GetIsAlive :self a) (Utilities|Array|ContainsItem ${D("Spawned")} a))
                   (not (Class|ACAshWolf|GetFleeing :self (Class|BPAshEnemyWolf|GetAshWolf :self a))))
            (Utilities|IsValid (Class|BPCharacterBase|GetTargetActor :self a)
              (:"Is Not Valid"
                (AI|AddAggressiveActor :self a :Actor ${D("NearestPlayer")})
                (AI|UpdateTargetActor :self a :TargetActor ${D("NearestPlayer")} :Override true)))))))))`);
  await writeFn(DEN, "DenTick", [], `(fn DenTick ()
  ; Server, alle CheckInterval s. Wach: alle Spieler fern ODER Tag ohne Kampf -> schlafen legen (Lebende zählen, entfernen);
  ; sonst Leerstand merken, nachts jagen. Ruhend: von ESRPG beim Laden erzeugte Wölfe wieder schlafen legen; Nacht und ein
  ; Spieler näher als ActivateRadius -> neues Rudel (PackMin–PackMax), Überlebende oder nach RespawnDays wieder ein Rudel.
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (Utilities|IsValid manager
    (:"Is Valid"
      (bind day (Class|BPAshWeatherManager|GetDayCount :self manager))
      (bind night (CallFunction|IsNight :Hour (Class|BPAshWeatherManager|GetTimeOfDay :self manager)))
      (bind dist (CallFunction|PlayerDistance))
      (bind alive (CallFunction|CountAlive))
      (if ${W("Active")}
        ; schlafen, wenn alle Spieler fern sind oder Tag ist – aber erst, wenn kein Wolf mehr jagt und alle daheim sind (S7even 10.10.);
        ; Notbremse: Spieler weiter als 2 × DeactivateRadius -> sofort (ein festhängender Wolf hielte sonst das Revier ewig wach)
        (CallFunction|SendHome)
        (if (or (> dist (* 2.0 ${W("DeactivateRadius")}))
                (and (or (> dist ${W("DeactivateRadius")}) (not night))
                     (and (== ${D("FightingCount")} 0) (== ${D("AwayCount")} 0))))
          (Variables|Ash|Wolf|SetDormantAlive alive)
          (if (and (== alive 0) (< ${W("EmptySinceDay")} 0))
            (Variables|Ash|Wolf|SetEmptySinceDay day))
          (CallFunction|SleepDen)
          (Variables|Ash|Wolf|SetActive false)
          (else
            ; wach geblieben (Spieler nah): leer geworden -> Tag merken; leer seit RespawnDays und Nacht -> neues Rudel
            ; (Muster Banditenlager: auch ein waches Revier besetzt neu, sonst bliebe es bei einem Spieler daneben für immer leer)
            (if (< ${W("EmptySinceDay")} 0)
              (if (== alive 0)
                (Variables|Ash|Wolf|SetEmptySinceDay day))
              (else
                (if (and night (>= (- day ${W("EmptySinceDay")}) ${W("RespawnDays")}))
                  (Variables|Ash|Wolf|SetEmptySinceDay -1)
                  (CallFunction|SpawnWolves :Count (Math|Random|RandomIntegerinRange :Min ${W("PackMin")} :Max ${W("PackMax")})))))
            (if night
              (CallFunction|Hunt))))
        (else
          (if (> alive 0)
            (Variables|Ash|Wolf|SetDormantAlive (+ (Math|Integer|Max(Integer) ${W("DormantAlive")} 0) alive))
            (CallFunction|SleepDen))
          (if (and night (< dist ${W("ActivateRadius")}))
            (if (< ${W("EmptySinceDay")} 0)
              (if (< ${W("DormantAlive")} 0)
                (CallFunction|SpawnWolves :Count (Math|Random|RandomIntegerinRange :Min ${W("PackMin")} :Max ${W("PackMax")}))
                (Variables|Ash|Wolf|SetDormantAlive 0)
                (Variables|Ash|Wolf|SetActive true)
                (else
                  (if (> ${W("DormantAlive")} 0)
                    (CallFunction|SpawnWolves :Count ${W("DormantAlive")})
                    (Variables|Ash|Wolf|SetDormantAlive 0)
                    (Variables|Ash|Wolf|SetActive true))))
              (else
                (if (>= (- day ${W("EmptySinceDay")}) ${W("RespawnDays")})
                  (Variables|Ash|Wolf|SetEmptySinceDay -1)
                  (CallFunction|SpawnWolves :Count (Math|Random|RandomIntegerinRange :Min ${W("PackMin")} :Max ${W("PackMax")}))
                  (Variables|Ash|Wolf|SetDormantAlive 0)
                  (Variables|Ash|Wolf|SetActive true))))))))
    (:"Is Not Valid")))`);
  await writeFn(DEN, "StartDen", [], `(fn StartDen ()
  (if (Networking|HasAuthority)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "DenTick" :Time ${W("CheckInterval")} :bLooping true)))`);
  // Speichern wie BP_AshBanditCamp (Weg 1 der ESRPG-Doku: formatierte Variablen); geladen = ruhend
  // Review 7d: wach gespeichert -> die lebenden Wölfe als ruhend merken (höchstens PackMax), sonst wäre das Revier nach dem
  // Laden ruhend mit 0 Überlebenden und ohne Leerstand-Tag – es käme nie wieder ein Rudel. Die Wölfe selbst speichert ESRPG
  // nicht (DoesIgnoreSaveLoad_BPI am Wolf), das Revier setzt sie nach dem Laden neu.
  await writeFn(DEN, "GetFormattedVariables_BPI", [], `(fn GetFormattedVariables_BPI ()
  (bind dorm (select ${W("Active")} (Math|Integer|Min(Integer) (CallFunction|CountAlive) ${W("PackMax")}) ${W("DormantAlive")}))
  (Utilities|Array|Clear ${D("SaveVars")})
  (Utilities|Array|Add ${D("SaveVars")} (SaveLibrary|Conversions|Integer|FormatIntegerVariabletoString "EmptySinceDay" ${W("EmptySinceDay")}))
  (Utilities|Array|Add ${D("SaveVars")} (SaveLibrary|Conversions|Integer|FormatIntegerVariabletoString "DormantAlive" dorm))
  (return ${D("SaveVars")}))`);
  // Wölfe nie einzeln speichern (Review 7d: geladene Wölfe außerhalb DenRadius blieben sonst für immer wach)
  if (!(await graphNames(WOLF)).includes("DoesIgnoreSaveLoad_BPI")) await call("add_function_graph", { blueprint: { refPath: WOLF }, graph_name: "DoesIgnoreSaveLoad_BPI" });
  await writeFn(WOLF, "DoesIgnoreSaveLoad_BPI", [], `(fn DoesIgnoreSaveLoad_BPI ()
  ; Wölfe gehören dem Revier: es merkt die Zahl und setzt sie neu
  (return true))`);
  await compile(WOLF);
  await writeFn(DEN, "LoadData_BPI", [], `(fn LoadData_BPI (SaveData)
  ; fehlt der Eintrag (neues Spiel), bleibt alles; immer true (ESRPG meldet false als Fehler)
  (bind (found data) (Interfaces|BPIGameSave|Load|GetActorSaveDataBPI(Message) SaveData (Variables|SaveSystem|GetSaveID)))
  (if found
    (bind (cls transform vars) (Utilities|Struct|BreakSTRSaveDataActor data))
    (bind (okEmpty empty) (SaveLibrary|Conversions|Integer|GetFormattedVariableIntegerValue vars "EmptySinceDay"))
    (Variables|Ash|Wolf|SetEmptySinceDay (select okEmpty empty ${W("EmptySinceDay")}))
    (bind (okDorm dorm) (SaveLibrary|Conversions|Integer|GetFormattedVariableIntegerValue vars "DormantAlive"))
    (Variables|Ash|Wolf|SetDormantAlive (select okDorm dorm ${W("DormantAlive")}))
    (Variables|Ash|Wolf|SetActive false)
    (Utilities|Array|Clear ${D("Spawned")})
    (return true)
    (else
      (return true))))`);
  {
    const graph = { refPath: `${DEN}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (CallFunction|StartDen))` });
  }
  await compile(DEN);
}

// Tier-Kapitel 30.10.: alle Tiere sind Kinder von BP_AshEnemy_Wolf (Biss, Flucht, Kadaver, Netz wie der Wolf). Verhalten: AC_AshWolf.Behavior
// 0 = greift an (Fraktion Wolf), 1 = wehrt sich nach Treffer (CanAttack, Fraktion Pigs), 2 = flieht vor Spielern und Angreifern.
const HERD = "/Game/Ash/Systems/Combat/BP_AshAnimalHerd.BP_AshAnimalHerd";
const ACTOR = { class: "/Script/Engine.Actor" };
async function tiere() {
  await ensureVars(AW, [["Behavior", "int", wolfCat], ["FearRadius", "float", wolfCat], ["DenFree", "bool", wolfCat], ["ThreatNow", ACTOR], ["ThreatDist", "float"]]);
  for (const v of ["Behavior", "DenFree"]) await call("set_variable_category", { blueprint: { refPath: AW }, variable_name: v, category: "Default" });
  await call("compile_blueprint", { blueprint: { refPath: AW }, warnings_as_errors: false });
  await writeFn(AW, "IsAttacker", [["Yes", "bool", "out"]], `(fn IsAttacker ()
  (return (== ${D("Behavior")} 0)))`);
  await writeFn(AW, "IsDenFree", [["Yes", "bool", "out"]], `(fn IsDenFree ()
  (return ${D("DenFree")}))`);
  await call("compile_blueprint", { blueprint: { refPath: AW }, warnings_as_errors: false });
  await writeFn(AW, "PreyTick", [], `(fn PreyTick ()
  ; Server, alle 0,5 s, nur Fluchttiere: nächster Spieler oder angreifendes Tier in FearRadius (verletzt: dreifach) -> FleeTick läuft davon, sonst wieder ruhig
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (if (and (and (Networking|HasAuthority :self ch) (Class|BPCharacterBase|GetIsAlive :self ch)) (and (== ${D("Behavior")} 2) (not ${D("Luring")})))
        (Variables|Default|SetThreatDist (* ${W("FearRadius")} (select (< (Class|BPCharacterBase|GetHealth :self ch) (Class|BPCharacterBase|GetMaxHealth :self ch)) 3.0 1.0)))
        (Variables|Default|SetThreatNow ch)
        (for p (Actor|GetAllActorsOfClass :ActorClass "${PLAYER}")
          (bind d (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self p) (Transformation|GetActorLocation :self ch)))
          (if (and (Class|BPCharacterBase|GetIsAlive :self p) (< d ${D("ThreatDist")}))
            (Variables|Default|SetThreatDist d)
            (Variables|Default|SetThreatNow p)))
        (for a (Actor|GetAllActorsOfClass :ActorClass "${WOLF_C}")
          (bind d2 (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self a) (Transformation|GetActorLocation :self ch)))
          (if (and (and (!= a ch) (Class|BPCharacterBase|GetIsAlive :self a))
                   (and (CallFunction|IsAttacker :self (Class|BPAshEnemyWolf|GetAshWolf :self a)) (< d2 ${D("ThreatDist")})))
            (Variables|Default|SetThreatDist d2)
            (Variables|Default|SetThreatNow a)))
        (if (!= ${D("ThreatNow")} ch)
          (Variables|Default|SetFleeFrom ${D("ThreatNow")})
          (if (not ${D("Fleeing")})
            (Variables|Default|SetFleeing true)
            (AI|DisableAI :self ch)
            (Class|BPCharacterBase|SetShouldRun :self ch :ShouldRun true)
            (Class|BPCharacterBase|SetIsEnabledPerception :self ch :IsEnabledPerception false))
          (else
            (if ${D("Fleeing")}
              (Variables|Default|SetFleeing false)
              (Class|BPCharacterBase|SetShouldRun :self ch :ShouldRun false)
              (Class|BPCharacterBase|SetIsEnabledPerception :self ch :IsEnabledPerception true)
              ; neuer Heimatort, sonst rennt das Tier zurück in die Gefahr
              (AI|Components|Blackboard|SetValueasVector :self (AI|GetBlackboard :Target ch) :KeyName (Utilities|Name|MakeLiteralName "GuardLocation") :VectorValue (Transformation|GetActorLocation :self ch))
              (AI|EnableAI :self ch))))))
    (:CastFailed)))`);
  // Herde: nur nahe Spielern, Zustand im Herden-Actor (Projektregel 05.10.)
  await ensureVars(HERD, [["Count", "int"], ["SpawnRadius", "float"], ["ActivateRadius", "float"], ["DeactivateRadius", "float"], ["RespawnDays", "int"],
    ["Active", "bool"], ["Alive", "int"], ["Remaining", "int"], ["EmptySinceDay", "int"], ["MinDist", "float"], ["Spawned", ACTOR, { container: "ARRAY" }]]);
  for (const n of ["AnimalClass", "Count", "SpawnRadius", "ActivateRadius", "DeactivateRadius", "RespawnDays"]) await call("set_variable_instance_editable", { blueprint: { refPath: HERD }, variable_name: n, instance_editable: true });
  await call("compile_blueprint", { blueprint: { refPath: HERD }, warnings_as_errors: false });
  await writeFn(HERD, "SpawnOne", [], `(fn SpawnOne ()
  (bind off (Math|Vector|MakeVector :X (Math|Random|RandomFloatinRange :Min (- 0.0 ${D("SpawnRadius")}) :Max ${D("SpawnRadius")}) :Y (Math|Random|RandomFloatinRange :Min (- 0.0 ${D("SpawnRadius")}) :Max ${D("SpawnRadius")}) :Z 0.0))
  (bind (p onnav) (AI|Navigation|ProjectPointtoNavigation :Point (+ (Transformation|GetActorLocation) off) :QueryExtent (Math|Vector|MakeVector :X 300.0 :Y 300.0 :Z 500.0)))
  (bind a (Game|SpawnActorfromClass :Class ${D("AnimalClass")}
    :SpawnTransform (Math|Transform|MakeTransform :Location (+ (select onnav p (+ (Transformation|GetActorLocation) off)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 160.0)))
    :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
  (Utilities|Array|AddUnique ${D("Spawned")} a)
  (Utilities|Casting|CastToPawn :Object a
    (:then (Pawn|SpawnDefaultController :self (Utilities|Casting|CastToPawn :Object a)))
    (:CastFailed)))`);
  await writeFn(HERD, "CountAlive", [["Num", "int", "out"]], `(fn CountAlive ()
  (Variables|Default|SetAlive 0)
  (for a ${D("Spawned")}
    (Utilities|IsValid a
      (:"Is Valid"
        (Utilities|Casting|CastToBP_Character_Base :Object a
          (:then (if (Class|BPCharacterBase|GetIsAlive :self (Utilities|Casting|CastToBP_Character_Base :Object a))
              (Variables|Default|SetAlive (+ ${D("Alive")} 1))))
          (:CastFailed (Variables|Default|SetAlive (+ ${D("Alive")} 1)))))))
  (return ${D("Alive")}))`);
  await writeFn(HERD, "Sleep", [], `(fn Sleep ()
  (for a ${D("Spawned")}
    (Utilities|IsValid a
      (:"Is Valid"
        (Utilities|Casting|CastToPawn :Object a
          (:then
            (bind c (Pawn|GetController :self (Utilities|Casting|CastToPawn :Object a)))
            (Utilities|IsValid c
              (:"Is Valid" (Actor|DestroyActor :self c) (Actor|DestroyActor :self a))
              (:"Is Not Valid" (Actor|DestroyActor :self a))))
          (:CastFailed (Actor|DestroyActor :self a))))))
  (Utilities|Array|Clear ${D("Spawned")}))`);
  await writeFn(HERD, "HerdTick", [], `(fn HerdTick ()
  ; Server, alle 2 s: Spieler nah -> Lebende (Remaining) neu setzen; alle fern -> Lebende merken, entfernen; leer -> nach RespawnDays wieder voll
  (Variables|Default|SetMinDist 1000000000.0)
  (for p (Actor|GetAllActorsOfClass :ActorClass "${PLAYER}")
    (if (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self p) (Transformation|GetActorLocation)) ${D("MinDist")})
      (Variables|Default|SetMinDist (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self p) (Transformation|GetActorLocation)))))
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (bind day (Class|BPAshWeatherManager|GetDayCount :self manager))
  (if ${D("Active")}
    (bind alive (CallFunction|CountAlive))
    (if (> ${D("MinDist")} ${D("DeactivateRadius")})
      (Variables|Default|SetRemaining alive)
      (if (and (== alive 0) (< ${D("EmptySinceDay")} 0))
        (Variables|Default|SetEmptySinceDay day))
      (CallFunction|Sleep)
      (Variables|Default|SetActive false))
    (else
      (if (and (<= ${D("Remaining")} 0) (and (>= ${D("EmptySinceDay")} 0) (>= (- day ${D("EmptySinceDay")}) ${D("RespawnDays")})))
        (Variables|Default|SetRemaining ${D("Count")})
        (Variables|Default|SetEmptySinceDay -1))
      (if (and (< ${D("MinDist")} ${D("ActivateRadius")}) (> ${D("Remaining")} 0))
        (Variables|Default|SetActive true)
        (Utilities|FlowControl|ForLoop :FirstIndex 1 :LastIndex ${D("Remaining")}
          (:LoopBody (CallFunction|SpawnOne)))))))`).catch(async e => { console.log("HerdTick Fassung 1:", String(e).slice(0, 300)); throw e; });
  {
    const graph = { refPath: `${HERD}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (Variables|Default|SetRemaining ${D("Count")})
  (Variables|Default|SetEmptySinceDay -1)
  (if (Networking|HasAuthority)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "HerdTick" :Time 2.0 :bLooping true)))` });
  }
  await compile(HERD);
}

// ABP je Tierart aus Saved/tiere_anims.json (Tools/create_tiere.py): gleicher Aufbau wie ABP_AshWolf
async function abp() {
  const fs = await import("node:fs");
  const liste = JSON.parse(fs.readFileSync("G:/Game/Ash/Saved/tiere_anims.json", "utf8"));
  const nur = process.argv[3];
  for (const t of liste) {
    if (nur && !nur.split(",").includes(t.id)) continue;
    const B = t.abp;
    await ensureVars(B, [["WalkAlpha", "float"], ["RunAlpha", "float"], ["Dead", "bool"], ["LastBiteSeen", "float"], ["LastHitSeen", "float"]]);
    await call("compile_blueprint", { blueprint: { refPath: B }, warnings_as_errors: false });
    const OWNER = "(Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Animation|TryGetPawnOwner))";
    const MONT = a => `(bind m (Animation|Montage|PlaySlotAnimationasDynamicMontage :self self :Asset "${a}" :SlotNodeName "DefaultSlot" :BlendInTime 0.1 :BlendOutTime 0.2 :InPlayRate 1.0))`;
    const graph = { refPath: `${B}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBlueprintInitializeAnimation
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Animation|TryGetPawnOwner)
    (:then
      (bind w ${OWNER})
      (Variables|Default|SetLastBiteSeen (Class|BPAshEnemyWolf|GetAshBiteStart :self w))
      (Variables|Default|SetLastHitSeen (Class|BPAshEnemyWolf|GetAshHitStart :self w)))
    (:CastFailed)))
(event EventBlueprintUpdateAnimation (DeltaTimeX)
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Animation|TryGetPawnOwner)
    (:then
      (bind w ${OWNER})
      (bind speed (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self w)))
      (Variables|Default|SetWalkAlpha (Math|Float|Clamp(Float) (/ speed ${t.walk.toFixed(1)}) 0.0 1.0))
      (Variables|Default|SetRunAlpha (Math|Float|Clamp(Float) (/ (- speed ${t.walk.toFixed(1)}) ${(t.run - t.walk).toFixed(1)}) 0.0 1.0))
      (Variables|Default|SetDead (> (Class|BPAshEnemyWolf|GetAshDeathStart :self w) 0.0))
      (if (and (not ${D("Dead")}) (> (Class|BPAshEnemyWolf|GetAshBiteStart :self w) ${D("LastBiteSeen")}))
        (Variables|Default|SetLastBiteSeen (Class|BPAshEnemyWolf|GetAshBiteStart :self w))
        ${MONT(t.a.attack)})
      (if (and (not ${D("Dead")}) (> (Class|BPAshEnemyWolf|GetAshHitStart :self w) ${D("LastHitSeen")}))
        (Variables|Default|SetLastHitSeen (Class|BPAshEnemyWolf|GetAshHitStart :self w))
        ${MONT(t.a.hit)}))
    (:CastFailed)))` });
    const ag = { refPath: `${B}:AnimGraph` };
    const nodes = await call("find_nodes", { graph: ag, title: "" });
    const root = nodes.find(n => /AnimGraphNode_Root/.test(n.refPath));
    for (const n of nodes) if (n !== root) await call("delete_node", { node: n });
    const make = (type_id, x, y) => call("create_node", { graph: ag, type_id, pos: { x, y } });
    const nm = p => p.split(".").pop();
    const idle = await make(T.seq(nm(t.a.idle)), -1600, 0), walk = await make(T.seq(nm(t.a.walk)), -1600, 200), run = await make(T.seq(nm(t.a.run)), -1600, 400), death = await make(T.seq(nm(t.a.death)), -1600, 600);
    const b1 = await make(T.blend, -1200, 100), b2 = await make(T.blend, -900, 250), slot = await make(T.slot, -600, 250), pick = await make(T.bool, -300, 300);
    const gW = await make("Variables|Default|GetWalkAlpha", -1400, 320), gR = await make("Variables|Default|GetRunAlpha", -1100, 420), gD = await make("Variables|Default|GetDead", -500, 520);
    const [ri, ii, wi, rui, di, b1i, b2i, si, pi, gWi, gRi, gDi] = await Promise.all([root, idle, walk, run, death, b1, b2, slot, pick, gW, gR, gD].map(info));
    const out = n => n.output_pins[0].name;
    await link(idle, ii, out(ii), b1, b1i, "A"); await link(walk, wi, out(wi), b1, b1i, "B"); await link(gW, gWi, out(gWi), b1, b1i, "Alpha");
    await link(b1, b1i, out(b1i), b2, b2i, "A"); await link(run, rui, out(rui), b2, b2i, "B"); await link(gR, gRi, out(gRi), b2, b2i, "Alpha");
    await link(b2, b2i, out(b2i), slot, si, "Source");
    await link(slot, si, out(si), pick, pi, "BlendPose_1"); await link(death, di, out(di), pick, pi, "BlendPose_0");
    await link(gD, gDi, out(gDi), pick, pi, "bActiveValue");
    await link(pick, pi, out(pi), root, ri, "Result");
    await call("compile_blueprint", { blueprint: { refPath: B }, warnings_as_errors: false });
    console.log("ASH-TIER ABP", t.id);
  }
}

// Tiere ohne Boden (Adler, Fische): ziehen Kreise um den Erscheinungsort, Server rechnet, Bewegung repliziert. Treffer -> Kadaver.
const AMB = "/Game/Ash/Characters/Animals/BP_AshAmbientAnimal.BP_AshAmbientAnimal";
async function ambient() {
  await ensureVars(AMB, [["CircleRadius", "float"], ["CircleSpeed", "float"], ["Home", VEC], ["Angle", "float"], ["Dead", "bool"]]);
  await call("compile_blueprint", { blueprint: { refPath: AMB }, warnings_as_errors: false });
  await writeFn(AMB, "MoveTick", [], `(fn MoveTick ()
  ; Server, 20-mal je Sekunde: nächster Punkt auf dem Kreis, Blick in Flugrichtung (Tempo in cm/s)
  (Variables|Default|SetAngle (+ ${D("Angle")} (/ (* (* ${D("CircleSpeed")} 0.05) 57.3) ${D("CircleRadius")})))
  (Transformation|SetActorLocationAndRotation :NewLocation (+ ${D("Home")} (Math|Vector|RotateVectorAroundAxis :InVect (Math|Vector|MakeVector :X ${D("CircleRadius")} :Y 0.0 :Z 0.0) :AngleDeg ${D("Angle")} :Axis (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 1.0)))
    :NewRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw (+ ${D("Angle")} 90.0))
    :bSweep false :bTeleport false))`);
  await writeFn(AMB, "Die", [], `(fn Die ()
  ; Server, einmal: Kadaver am Boden unter dem Tier, Tier weg
  (if (not ${D("Dead")})
    (Variables|Default|SetDead true)
    (bind c (Game|SpawnActorfromClass :Class ${D("CarcassClass")} :SpawnTransform (Math|Transform|MakeTransform :Location (Transformation|GetActorLocation)) :CollisionHandlingOverride "AlwaysSpawn"))
    (Actor|DestroyActor :self self)))`);
  const graph = { refPath: `${AMB}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (Variables|Default|SetHome (Transformation|GetActorLocation))
  (Variables|Default|SetAngle (Math|Random|RandomFloatinRange :Min 0.0 :Max 360.0))
  (if (Networking|HasAuthority)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "MoveTick" :Time 0.05 :bLooping true)))
(event Game|Damage|EventAnyDamage (Damage DamageType InstigatedBy DamageCauser)
  (if (Networking|HasAuthority)
    (CallFunction|Die)))` });
  await compile(AMB);
}

// Zucht (30.10.): AC_AshZucht an der Zuchtstelle (Futtertrog). Server, alle 5 s: täglich 1 Futter aus dem Behälter -> mit Weibchen und Männchen alle BreedDays ein Jungtier,
// Jungtier nach GrowDays erwachsen (Zufall männlich/weiblich), täglich ein Erzeugnis. Tiere stehen nur nahe am Spieler, die Zahlen liegen hier; tote Tiere zählen ab.
const ZU = "/Game/Ash/Systems/Farming/AC_AshZucht.AC_AshZucht";
const DT_ITEMS_Z = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items.DT_Items";
const CONT_Z = "/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent.BP_ContainerComponent_C";
const BLD_Z = "Utilities|Casting|CastToBP_Building_BaseObject";
async function zucht() {
  await writeFn(AW, "SetTame", [], `(fn SetTame ()
  ; Zuchttier: flieht nicht, greift nicht an
  (Variables|Default|SetBehavior 3))`);
  await call("compile_blueprint", { blueprint: { refPath: AW }, warnings_as_errors: false });
  await ensureVars(ZU, [["Females", "int"], ["Males", "int"], ["Young", "int"], ["MaxAnimals", "int"], ["BreedDays", "int"], ["GrowDays", "int"], ["LastFedDay", "int"], ["LastBirthDay", "int"], ["NextGrowDay", "int"], ["LastProductDay", "int"],
    ["FoodRow", "name"], ["ProductRow", "name"], ["HasProduct", "bool"], ["ActivateRadius", "float"], ["DeactivateRadius", "float"], ["Active", "bool"], ["MinDist", "float"],
    ["SpawnF", ACTOR, { container: "ARRAY" }], ["SpawnM", ACTOR, { container: "ARRAY" }], ["SpawnK", ACTOR, { container: "ARRAY" }], ["Temp", ACTOR, { container: "ARRAY" }]]);
  await call("compile_blueprint", { blueprint: { refPath: ZU }, warnings_as_errors: false });
  const ITEM = (row, n) => `(Utilities|Struct|MakeSTRItem (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS_Z}" :RowName ${row}) ${n} -1 -1.0 -1.0)`;
  const CONT = `(Utilities|Casting|CastToBP_ContainerComponent :Object (Actor|GetComponentbyClass :self (Components|GetOwner) :ComponentClass "${CONT_Z}"))`;
  await writeFn(ZU, "SpawnAnimal", [["Which", "int"]], `(fn SpawnAnimal (Which)
  ; 0 Weibchen, 1 Männchen, 2 Jungtier: neben dem Trog, zahm, mit KI-Controller
  (bind off (Math|Vector|MakeVector :X (Math|Random|RandomFloatinRange :Min -500.0 :Max 500.0) :Y (Math|Random|RandomFloatinRange :Min -500.0 :Max 500.0) :Z 0.0))
  (bind (p onnav) (AI|Navigation|ProjectPointtoNavigation :Point (+ (Transformation|GetActorLocation :self (Components|GetOwner)) off) :QueryExtent (Math|Vector|MakeVector :X 300.0 :Y 300.0 :Z 500.0)))
  (bind a (Game|SpawnActorfromClass :Class (select (== Which 0) ${D("FemaleClass")} (select (== Which 1) ${D("MaleClass")} ${D("ChildClass")}))
    :SpawnTransform (Math|Transform|MakeTransform :Location (+ (select onnav p (+ (Transformation|GetActorLocation :self (Components|GetOwner)) off)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 160.0)))
    :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
  (if (== Which 0) (Utilities|Array|AddUnique ${D("SpawnF")} a))
  (if (== Which 1) (Utilities|Array|AddUnique ${D("SpawnM")} a))
  (if (== Which 2) (Utilities|Array|AddUnique ${D("SpawnK")} a))
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object a
    (:then
      (bind w (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object a))
      (Class|ACAshWolf|SetTame :self (Class|BPAshEnemyWolf|GetAshWolf :self w))
      (Pawn|SpawnDefaultController :self w))
    (:CastFailed)))`);
  const PRUNE = (arr, zahl) => `(Utilities|Array|Clear ${D("Temp")})
  (for a ${D(arr)}
    (Utilities|Casting|CastToBP_Character_Base :Object a
      (:then (if (Class|BPCharacterBase|GetIsAlive :self (Utilities|Casting|CastToBP_Character_Base :Object a))
          (Utilities|Array|Add ${D("Temp")} a)))
      (:CastFailed)))
  (Variables|Default|Set${arr} ${D("Temp")})
  (Variables|Default|Set${zahl} (Utilities|Array|Length ${D(arr)}))`;
  await writeFn(ZU, "Prune", [], `(fn Prune ()
  ; tote oder fehlende Tiere zählen ab (nur wenn die Tiere gerade stehen)
  ${PRUNE("SpawnF", "Females")}
  ${PRUNE("SpawnM", "Males")}
  ${PRUNE("SpawnK", "Young")})`);
  await writeFn(ZU, "Fill", [], `(fn Fill ()
  ; alle Tiere aufstellen, die die Zahlen verlangen, in einem Takt (Prune zählt danach wieder die stehenden)
  (Utilities|FlowControl|ForLoop :FirstIndex (+ (Utilities|Array|Length ${D("SpawnF")}) 1) :LastIndex ${D("Females")}
    (:LoopBody (CallFunction|SpawnAnimal :Which 0))
    (:Completed
      (Utilities|FlowControl|ForLoop :FirstIndex (+ (Utilities|Array|Length ${D("SpawnM")}) 1) :LastIndex ${D("Males")}
        (:LoopBody (CallFunction|SpawnAnimal :Which 1))
        (:Completed
          (Utilities|FlowControl|ForLoop :FirstIndex (+ (Utilities|Array|Length ${D("SpawnK")}) 1) :LastIndex ${D("Young")}
            (:LoopBody (CallFunction|SpawnAnimal :Which 2))))))))`);
  const DROP = arr => `(for a ${D(arr)}
    (Utilities|Casting|CastToPawn :Object a
      (:then
        (bind c (Pawn|GetController :self (Utilities|Casting|CastToPawn :Object a)))
        (Utilities|IsValid c
          (:"Is Valid" (Actor|DestroyActor :self c) (Actor|DestroyActor :self a))
          (:"Is Not Valid" (Actor|DestroyActor :self a))))
      (:CastFailed)))
  (Utilities|Array|Clear ${D(arr)})`;
  await writeFn(ZU, "SleepAll", [], `(fn SleepAll ()
  ${DROP("SpawnF")}
  ${DROP("SpawnM")}
  ${DROP("SpawnK")})`);
  await writeFn(ZU, "OneChildGrows", [], `(fn OneChildGrows ()
  ; ältestes Jungtier wird erwachsen: stehendes entfernen, Zufall Weibchen/Männchen
  (Variables|Default|SetYoung (- ${D("Young")} 1))
  (if (> (Utilities|Array|Length ${D("SpawnK")}) 0)
    (bind a (Utilities|Array|Get(acopy) ${D("SpawnK")} 0))
    (Utilities|Array|RemoveIndex ${D("SpawnK")} 0)
    (Actor|DestroyActor :self a))
  (if (Math|Random|RandomBool)
    (Variables|Default|SetFemales (+ ${D("Females")} 1))
    (else
      (Variables|Default|SetMales (+ ${D("Males")} 1)))))`);
  await writeFn(ZU, "DayStep", [["Day", "int"]], `(fn DayStep (Day)
  ; Füttern, Geburt, Wachsen, Erzeugnis
  ${CONT.replace(/^\(/, "(").slice(0, -1)}
    (:then
      (bind c ${CONT})
      (if (> Day ${D("LastFedDay")})
        (bind futter (Utilities|Array|MakeArray ${ITEM(D("FoodRow"), 1)}))
        (if (Container|Items|CheckRequiredItems :self c :RequiredItems futter)
          (Container|Items|RemoveRequiredItems :self c :RequiredItems futter)
          (Variables|Default|SetLastFedDay Day)))
      (bind gefuettert (== ${D("LastFedDay")} Day))
      (if (and gefuettert (and (and (> ${D("Females")} 0) (> ${D("Males")} 0))
            (and (< (+ (+ ${D("Females")} ${D("Males")}) ${D("Young")}) ${D("MaxAnimals")}) (>= (- Day ${D("LastBirthDay")}) ${D("BreedDays")}))))
        (Variables|Default|SetLastBirthDay Day)
        (if (<= ${D("Young")} 0)
          (Variables|Default|SetNextGrowDay (+ Day ${D("GrowDays")})))
        (Variables|Default|SetYoung (+ ${D("Young")} 1)))
      (if (and (> ${D("Young")} 0) (>= Day ${D("NextGrowDay")}))
        (CallFunction|OneChildGrows)
        (Variables|Default|SetNextGrowDay (+ Day ${D("GrowDays")})))
      (if (and ${D("HasProduct")} (and gefuettert (> Day ${D("LastProductDay")})))
        (if (> ${D("Females")} 0)
          (Variables|Default|SetLastProductDay Day)
          (bind ok (Container|Items|TryAddItem :self c :Item (ItemsLibrary|Utility|MakeItems|MakeItembyHandle :ItemHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS_Z}" :RowName ${D("ProductRow")}) :Amount 1 :Charges -1 :Durability -1 :Decay -1))))))
    (:CastFailed)))`);
  await writeFn(ZU, "TestFutter", [["Amount", "int"]], `(fn TestFutter (Amount)
  ; nur Prüfskripte: Futter in den Trog
  ${CONT.slice(0, -1)}
    (:then
      (bind c ${CONT})
      (bind ok (Container|Items|TryAddItem :self c :Item (ItemsLibrary|Utility|MakeItems|MakeItembyHandle :ItemHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS_Z}" :RowName ${D("FoodRow")}) :Amount Amount :Charges -1 :Durability -1 :Decay -1))))
    (:CastFailed)))`);
  // ZUCHT_SAVE: Zahlen liegen in der Werteliste des Bauobjekts (BP_Building_BaseObject.SaveData_BPI nimmt GetFormattedVariables_BPI). LoadData_BPI der Bau-Basis
  // merkt den Spielstand in LocalSaveData; ZuchtTick liest ihn von dort, das erspart ein Überschreiben mit Parent-Aufruf.
  await ensureVars(ZU, [["ReadSave", { class: "/Script/Engine.SaveGame" }], ["SaveVars", "string", { container: "ARRAY" }]]);
  await call("compile_blueprint", { blueprint: { refPath: ZU }, warnings_as_errors: false });
  const FMT = (n, v) => `(Utilities|Array|Add ${D("SaveVars")} (SaveLibrary|Conversions|Integer|FormatIntegerVariabletoString "${n}" ${v}))`;
  await writeFn(ZU, "BuildSaveVars", [["Vars", "string", { }]].slice(0, 0), `(fn BuildSaveVars ()
  (Utilities|Array|Clear ${D("SaveVars")})
  ${FMT("ZFemales", D("Females"))}
  ${FMT("ZMales", D("Males"))}
  ${FMT("ZYoung", D("Young"))}
  ${FMT("ZLastFedDay", D("LastFedDay"))}
  ${FMT("ZLastBirthDay", D("LastBirthDay"))}
  ${FMT("ZNextGrowDay", D("NextGrowDay"))}
  ${FMT("ZLastProductDay", D("LastProductDay"))})`);
  const LIES = (n, set) => `(bind (ok${n} v${n}) (SaveLibrary|Conversions|Integer|GetFormattedVariableIntegerValue vars "${n}"))
        (if ok${n} (Variables|Default|Set${set} v${n}))`;
  if ((await graphNames(ZU)).includes("ReadFromSave")) {   // Altlast eines Versuchs ohne Eingänge
    const g = { refPath: `${ZU}:ReadFromSave` };
    await call("add_object_function_param", { graph: g, param_name: "Sg", object_class: { refPath: "/Script/Engine.SaveGame" }, input_param: true }).catch(() => {});
    await call("add_function_param", { graph: g, param_name: "Id", param_type: "string", input_param: true }).catch(() => {});
  }
  await writeFn(ZU, "ReadFromSave", [["Sg", { class: "/Script/Engine.SaveGame" }], ["Id", "string"]], `(fn ReadFromSave (Sg Id)
  ; Server, aus LoadData_BPI der Zuchtstelle: Zahlen übernehmen; stehende Tiere neu aufstellen
  (bind (found daten) (Interfaces|BPIGameSave|Load|GetActorSaveDataBPI(Message) :self Sg :SaveID Id))
  (if found
    (bind (kl tr vars) (Utilities|Struct|BreakSTRSaveDataActor daten))
    ${LIES("ZFemales", "Females")}
    ${LIES("ZMales", "Males")}
    ${LIES("ZYoung", "Young")}
    ${LIES("ZLastFedDay", "LastFedDay")}
    ${LIES("ZLastBirthDay", "LastBirthDay")}
    ${LIES("ZNextGrowDay", "NextGrowDay")}
    ${LIES("ZLastProductDay", "LastProductDay")}
    (CallFunction|SleepAll)
    (Variables|Default|SetActive false)))`);
  await call("compile_blueprint", { blueprint: { refPath: ZU }, warnings_as_errors: false });
  {
    const BASEZ = "/Game/Ash/Systems/Farming/BP_AshZuchtBase.BP_AshZuchtBase";
    if (!(await graphNames(BASEZ)).includes("GetFormattedVariables_BPI")) await call("add_function_graph", { blueprint: { refPath: BASEZ }, graph_name: "GetFormattedVariables_BPI" });
    await ensureVars(BASEZ, [["AshSaveVars", "string", { container: "ARRAY" }]]);
    await call("compile_blueprint", { blueprint: { refPath: BASEZ }, warnings_as_errors: false });
    await writeFn(BASEZ, "GetFormattedVariables_BPI", [], `(fn GetFormattedVariables_BPI ()
  ; wie die Bau-Basis (ShouldCheckSupport), dazu die Zahlen der Zucht
  (Class|ACAshZucht|BuildSaveVars :self (Variables|Default|GetAshZucht))
  (Variables|Default|SetAshSaveVars (Class|ACAshZucht|GetSaveVars :self (Variables|Default|GetAshZucht)))
  (Utilities|Array|Add ${D("AshSaveVars")} (SaveLibrary|Conversions|Boolean|FormatBooleanVariableToString "ShouldCheckSupport" (Variables|ManualBuild|GetShouldCheckSupport)))
  (return ${D("AshSaveVars")}))`);
    await call("compile_blueprint", { blueprint: { refPath: BASEZ }, warnings_as_errors: false });
    if (!(await graphNames(BASEZ)).includes("LoadData_BPI")) await call("add_function_graph", { blueprint: { refPath: BASEZ }, graph_name: "LoadData_BPI" });
    await writeFn(BASEZ, "LoadData_BPI", [], `(fn LoadData_BPI (SaveData)
  ; Ablauf wie BP_Building_BaseObject.LoadData_BPI (Parent-Knoten gehen im DSL nicht; die Basis behält LocalSaveData privat, gelesen wird es nur dort), dazu die Zucht
  (bind (_success _savedata) (Interfaces|BPIGameSave|Load|GetBuildingSaveDataBPI(Message) :self SaveData :SaveID (Variables|State|GetSaveID)))
  (if _success
    (bind (_kl _tr _hd _dur _floor) (Utilities|Struct|BreakSTRSaveDataBuildingObject _savedata))
    (Variables|State|SetDurability _dur)
    (Variables|State|SetFloorNumber _floor))
  (bind (_success_1 _savedata_1) (Interfaces|BPIGameSave|Load|GetActorSaveDataBPI(Message) :self SaveData :SaveID (Variables|State|GetSaveID)))
  (if _success_1
    (bind (_kl1 _tr1 _fv) (Utilities|Struct|BreakSTRSaveDataActor _savedata_1))
    (bind (_success_2 _value) (SaveLibrary|Conversions|Boolean|GetFormattedVariableBooleanValue _fv "ShouldCheckSupport"))
    (if _success_2
      (Variables|ManualBuild|SetShouldCheckSupport _value)))
  (for _array_element (Actor|GetComponentsByClass "/Script/Engine.ActorComponent")
    (if (Utilities|DoesObjectImplementInterface _array_element "/Game/EasySurvivalRPG/Blueprints/Interfaces/BPI_SaveData.BPI_SaveData_C")
      (Interfaces|BPISaveData|LoadDataBPI(Message) :self _array_element :SaveData SaveData)))
  (Class|ACAshZucht|ReadFromSave :self (Variables|Default|GetAshZucht) :Sg SaveData :Id (Variables|State|GetSaveID))
  (return true))`);
    await call("compile_blueprint", { blueprint: { refPath: BASEZ }, warnings_as_errors: true });
  }
  await writeFn(ZU, "ZuchtTick", [], `(fn ZuchtTick ()
  (${BLD_Z} :Object (Components|GetOwner)
    (:then
      (bind b (${BLD_Z} :Object (Components|GetOwner)))
      (if (Class|BPBuildingBaseObject|GetBuilt :self b)
        (Variables|Default|SetMinDist 1000000000.0)
        (for p (Actor|GetAllActorsOfClass :ActorClass "${PLAYER}")
          (bind d (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self p) (Transformation|GetActorLocation :self b)))
          (if (< d ${D("MinDist")})
            (Variables|Default|SetMinDist d)))
        (if ${D("Active")}
          (CallFunction|Prune))
        (bind manager (Class|BFLAshWorld|GetWeatherManager))
        (Utilities|IsValid manager
          (:"Is Valid"
            (CallFunction|DayStep :Day (Class|BPAshWeatherManager|GetDayCount :self manager))
            (if ${D("Active")}
              (if (> ${D("MinDist")} ${D("DeactivateRadius")})
                (CallFunction|SleepAll)
                (Variables|Default|SetActive false)
                (else
                  (CallFunction|Fill)))
              (else
                (if (< ${D("MinDist")} ${D("ActivateRadius")})
                  (Variables|Default|SetActive true)
                  (CallFunction|Fill))))))))
    (:CastFailed)))`);
  {
    const graph = { refPath: `${ZU}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (if (Networking|HasAuthority :self (Components|GetOwner))
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ZuchtTick" :Time 5.0 :bLooping true)))` });
  }
  await call("compile_blueprint", { blueprint: { refPath: ZU }, warnings_as_errors: true });
  console.log("ASH-ZUCHT Logik fertig");
}

// Gehege (31.10., Entwurf docs/superpowers/specs/2026-10-31-stall-gehege-design.md): Stall statt Trog. Der Stall misst rundum (72 Richtungen, reine Rechnung über die Lage der Zaunteile,
// damit Hänge nicht stören); Radien = Umriss. Nur Tröge im Umriss füttern seine Tiere, Paarung nur im geschlossenen Gehege, wilde Tiere im Umriss werden aufgenommen. Ersetzt DayStep, SpawnAnimal, ZuchtTick aus zucht().
async function gehege() {
  const ITEM_Z = (row, n) => `(Utilities|Struct|MakeSTRItem (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS_Z}" :RowName ${row}) ${n} -1 -1.0 -1.0)`;
  const CONT_V = n => `(Utilities|Casting|CastToBP_ContainerComponent :Object (Actor|GetComponentbyClass :self ${n} :ComponentClass "${CONT_Z}"))`;
  const EIGEN = CONT_V("(Components|GetOwner)");
  await ensureVars(AW, [["LureFood", "name"], ["LureRadius", "float"], ["Luring", "bool"], ["Verwaist", "bool"], ["LureGoal", ACTOR], ["LureDist", "float"]]);
  await call("set_variable_instance_editable", { blueprint: { refPath: AW }, variable_name: "LureFood", instance_editable: true });
  await call("compile_blueprint", { blueprint: { refPath: AW }, warnings_as_errors: false });
  await writeFn(AW, "LureTick", [], `(fn LureTick ()
  ; Server, alle 0,5 s: Spieler mit dem Futter der Art in der Hand im Umkreis -> Tier folgt ihm, statt zu fliehen
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (if (and (Networking|HasAuthority :self ch) (and (Class|BPCharacterBase|GetIsAlive :self ch) (!= ${D("Behavior")} 3)))
        (Variables|Default|SetLureDist ${D("LureRadius")})
        (Variables|Default|SetLureGoal ch)
        (for p (Actor|GetAllActorsOfClass :ActorClass "${PLAYER}")
          (bind d (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self p) (Transformation|GetActorLocation :self ch)))
          (if (< d ${D("LureDist")})
            (bind hb (Class|BPCharacterPlayer|GetHotbarContainer :self p))
            (bind item (Container|Items|GetItem :self hb :Slot (Class|BPHotbarComponent|GetSelectedItemSlot :self hb)))
            (if (== (ItemsLibrary|Property|GetItemID :Item item) ${D("LureFood")})
              (Variables|Default|SetLureDist d)
              (Variables|Default|SetLureGoal p))))
        (if (!= ${D("LureGoal")} ch)
          (if (not ${D("Luring")})
            (Variables|Default|SetLuring true)
            (Variables|Default|SetFleeing false)
            (AI|DisableAI :self ch)
            (Class|BPCharacterBase|SetShouldRun :self ch :ShouldRun false)
            (Class|BPCharacterBase|SetIsEnabledPerception :self ch :IsEnabledPerception false))
          (AI|Navigation|SimpleMovetoActor :Controller (Pawn|GetController :self ch) :Goal ${D("LureGoal")})
          (else
            (if ${D("Luring")}
              (Variables|Default|SetLuring false)
              (Class|BPCharacterBase|SetIsEnabledPerception :self ch :IsEnabledPerception true)
              (AI|Components|Blackboard|SetValueasVector :self (AI|GetBlackboard :Target ch) :KeyName (Utilities|Name|MakeLiteralName "GuardLocation") :VectorValue (Transformation|GetActorLocation :self ch))
              (AI|EnableAI :self ch))
            ; aus der Herde gelöst und stehen gelassen: verschwindet weit weg von allen Spielern
            (if ${D("Verwaist")}
              (Variables|Default|SetLureDist 1000000000.0)
              (for q (Actor|GetAllActorsOfClass :ActorClass "${PLAYER}")
                (bind d3 (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self q) (Transformation|GetActorLocation :self ch)))
                (if (< d3 ${D("LureDist")})
                  (Variables|Default|SetLureDist d3)))
              (if (> ${D("LureDist")} 6000.0)
                (Actor|DestroyActor :self ch)))))))
    (:CastFailed)))`);
  await call("compile_blueprint", { blueprint: { refPath: AW }, warnings_as_errors: true });
  await writeFn(HERD, "Sleep", [], `(fn Sleep ()
  (for a ${D("Spawned")}
    (Utilities|IsValid a
      (:"Is Valid"
        (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object a
          (:then
            (bind w (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object a))
            (if (Class|ACAshWolf|GetLuring :self (Class|BPAshEnemyWolf|GetAshWolf :self w))
              ; folgt gerade einem Spieler: bleibt und gehört nicht mehr zur Herde
              (Class|ACAshWolf|SetVerwaist :self (Class|BPAshEnemyWolf|GetAshWolf :self w) :Verwaist true)
              (else
                (bind c (Pawn|GetController :self w))
                (Utilities|IsValid c
                  (:"Is Valid" (Actor|DestroyActor :self c) (Actor|DestroyActor :self a))
                  (:"Is Not Valid" (Actor|DestroyActor :self a))))))
          (:CastFailed (Actor|DestroyActor :self a))))))
  (Utilities|Array|Clear ${D("Spawned")}))`);
  await call("compile_blueprint", { blueprint: { refPath: HERD }, warnings_as_errors: true });

  await ensureVars("/Game/Ash/Systems/Farming/BP_AshStall.BP_AshStall", [["StartArt", "name"]]);
  await call("compile_blueprint", { blueprint: { refPath: "/Game/Ash/Systems/Farming/BP_AshStall.BP_AshStall" }, warnings_as_errors: false }).catch(() => {});
  for (const name of ["MissGehege", "TorOffenAn", "Anzeige", "Startpaar", "DayStep", "Aufnehmen", "ZuchtTick"]) if ((await graphNames(ZU)).includes(name))   // Reste eines abgebrochenen Laufs
    for (const n of await call("find_nodes", { graph: { refPath: `${ZU}:${name}` }, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await ensureVars(ZU, [["Radien", "float", { container: "ARRAY" }], ["Geschlossen", "bool"], ["Troege", ACTOR, { container: "ARRAY" }], ["Bester", "float"], ["FressenTicks", "int"], ["PaarungTicks", "int"], ["ZielOrt", "vector"], ["Schritt", "int"], ["Art", "name"], ["Flaeche", "float"], ["Gesamt", "float"], ["Belegt", "float"], ["StartFertig", "bool"]]);
  await call("compile_blueprint", { blueprint: { refPath: ZU }, warnings_as_errors: false }).catch(() => {});   // Reste eines abgebrochenen Laufs dürfen hier nicht stoppen
  const MITTE = "(Transformation|GetActorLocation :self (Components|GetOwner))";
  await writeFn(ZU, "InPen", [["P", "vector"], ["Ja", "bool", "out"]], `(fn InPen (P)
  ; liegt der Punkt im Umriss? Richtung vom Stall aus, Vergleich mit dem Radius dieser Richtung
  (bind v (- P ${MITTE}))
  (if (<= (Utilities|Array|Length ${D("Radien")}) 0)
    (return false))
  (bind (vx vy vz) (Math|Vector|BreakVector v))
  (bind i (Math|Integer|%(Integer) (Math|Float|Round (/ (+ (Math|Trig|Atan2(Degrees) vy vx) 360.0) 5.0)) 72))
  (return (and ${D("Geschlossen")} (< (Math|Vector|VectorLength (Math|Vector|MakeVector :X vx :Y vy :Z 0.0)) (Utilities|Array|Get(acopy) ${D("Radien")} i)))))`);
  await writeFn(ZU, "MeinBedarf", [["M2", "float", "out"]], `(fn MeinBedarf ()
  (return (* (+ (+ ${D("Females")} ${D("Males")}) ${D("Young")}) ${D("Flaeche")})))`);
  await writeFn(ZU, "PlatzFrei", [["Ja", "bool", "out"]], `(fn PlatzFrei ()
  ; Fläche des Umrisses in m² gegen den Platzbedarf aller Arten im Stall; je Art höchstens MaxAnimals
  (Variables|Default|SetGesamt 0.0)
  (for r ${D("Radien")}
    (Variables|Default|SetGesamt (+ ${D("Gesamt")} (* (* r r) 0.0000043633))))
  (Variables|Default|SetBelegt 0.0)
  (for k (Actor|GetComponentsByClass :self (Components|GetOwner) :ComponentClass "${ZU}_C")
    (Utilities|Casting|CastToAC_AshZucht :Object k
      (:then
        (bind z (Utilities|Casting|CastToAC_AshZucht :Object k))
        (bind bedarf (CallFunction|MeinBedarf :self z))
        (Variables|Default|SetBelegt (+ ${D("Belegt")} bedarf)))
      (:CastFailed)))
  (return (and (<= (+ ${D("Belegt")} ${D("Flaeche")}) ${D("Gesamt")}) (< (+ (+ ${D("Females")} ${D("Males")}) ${D("Young")}) ${D("MaxAnimals")}))))`);
  await writeFn(ZU, "TorOffenAn", [["Z", ACTOR], ["Ja", "bool", "out"]], `(fn TorOffenAn (Z)
  (Utilities|Casting|CastToBP_Building_Fence_Gate_Base :Object Z
    (:then
      (bind tor (Utilities|Casting|CastToBP_Building_Fence_Gate_Base :Object Z))
      (bind auf (Class|BPBuildingFenceGateBase|GetGateIsOpened :self tor))
      (return auf))
    (:CastFailed (return false))))`);
  await writeFn(ZU, "MissGehege", [], `(fn MissGehege ()
  ; rundum alle 5 Grad den nächsten Zaun suchen. Offenes Tor zählt nicht, weiter als 30 m gilt als offen.
  (bind (ox oy oz) (Math|Vector|BreakVector ${MITTE}))
  ; nur Zaunteile in Reichweite, sonst stößt die Rechnung bei vielen Gehegen an die Schleifengrenze der Engine
  (Utilities|Array|Clear ${D("Temp")})
  (for a (Actor|GetAllActorsOfClass :ActorClass "/Game/Ash/Systems/Farming/BP_AshZaun.BP_AshZaun_C")
    (if (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self a) ${MITTE}) 3300.0)
      (Utilities|Array|Add ${D("Temp")} a)))
  (for a (Actor|GetAllActorsOfClass :ActorClass "/Game/Ash/Systems/Farming/BP_AshZaunTor.BP_AshZaunTor_C")
    (if (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self a) ${MITTE}) 3300.0)
      (Utilities|Array|Add ${D("Temp")} a)))
  (bind zaeune ${D("Temp")})
  (Utilities|Array|Clear ${D("Radien")})
  (Variables|Default|SetGeschlossen true)
  (Variables|Default|SetSchritt 0)
  (Utilities|FlowControl|ForLoop :FirstIndex 0 :LastIndex 71
    (:LoopBody
      (bind dx (Math|Trig|Cos(Degrees) (* ${D("Schritt")} 5.0)))
      (bind dy (Math|Trig|Sin(Degrees) (* ${D("Schritt")} 5.0)))
      (Variables|Default|SetBester 3000.0)
      (for z zaeune
        (bind toroffen (CallFunction|TorOffenAn :Z z))
        (bind (mx my mz) (Math|Vector|BreakVector (Transformation|GetActorLocation :self z)))
        (bind (fx fy fz) (Math|Vector|BreakVector (Transformation|GetActorForwardVector :self z)))
        (if (and (not toroffen) (< (Math|Float|Absolute(Float) (- mz oz)) 600.0))
          (bind ex (* fx 300.0))
          (bind ey (* fy 300.0))
          (bind qx (- (- mx (/ ex 2.0)) ox))
          (bind qy (- (- my (/ ey 2.0)) oy))
          (bind n (- (* dx ey) (* dy ex)))
          (if (> (Math|Float|Absolute(Float) n) 0.001)
            (bind t (/ (- (* qx ey) (* qy ex)) n))
            (bind u (/ (- (* qx dy) (* qy dx)) n))
            (if (and (and (> t 0.0) (< t ${D("Bester")})) (and (>= u -0.02) (<= u 1.02)))
              (Variables|Default|SetBester t)))))
      (Variables|Default|SetSchritt (+ ${D("Schritt")} 1))
      (Utilities|Array|Add ${D("Radien")} ${D("Bester")})
      (if (>= ${D("Bester")} 3000.0)
        (Variables|Default|SetGeschlossen false)))
    (:Completed
      (Utilities|Array|Clear ${D("Troege")})
      (if ${D("Geschlossen")}
        (for tr (Actor|GetAllActorsOfClass :ActorClass "/Game/Ash/Systems/Farming/BP_AshTrog.BP_AshTrog_C")
          (bind drin (CallFunction|InPen :P (Transformation|GetActorLocation :self tr)))
          (if drin
            (Utilities|Array|Add ${D("Troege")} tr)))))))`);
  await writeFn(ZU, "SpawnAnimal", [["Which", "int"]], `(fn SpawnAnimal (Which)
  ; 0 Weibchen, 1 Männchen, 2 Jungtier: im Umriss, zahm, mit KI-Controller
  (bind i (Math|Random|RandomIntegerinRange :Min 0 :Max 71))
  (Variables|Default|SetBester 500.0)
  (if (> (Utilities|Array|Length ${D("Radien")}) 0)
    (Variables|Default|SetBester (Utilities|Array|Get(acopy) ${D("Radien")} i)))
  (bind r (* (Math|Float|Min(Float) ${D("Bester")} 1500.0) (Math|Random|RandomFloatinRange :Min 0.7 :Max 0.92)))
  (bind off (Math|Vector|MakeVector :X (* r (Math|Trig|Cos(Degrees) (* i 5.0))) :Y (* r (Math|Trig|Sin(Degrees) (* i 5.0))) :Z 0.0))
  (bind (p onnav) (AI|Navigation|ProjectPointtoNavigation :Point (+ ${MITTE} off) :QueryExtent (Math|Vector|MakeVector :X 300.0 :Y 300.0 :Z 500.0)))
  (bind a (Game|SpawnActorfromClass :Class (select (== Which 0) ${D("FemaleClass")} (select (== Which 1) ${D("MaleClass")} ${D("ChildClass")}))
    :SpawnTransform (Math|Transform|MakeTransform :Location (+ (select onnav p (+ ${MITTE} off)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 160.0)))
    :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
  (if (== Which 0) (Utilities|Array|AddUnique ${D("SpawnF")} a))
  (if (== Which 1) (Utilities|Array|AddUnique ${D("SpawnM")} a))
  (if (== Which 2) (Utilities|Array|AddUnique ${D("SpawnK")} a))
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object a
    (:then
      (bind w (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object a))
      (Class|ACAshWolf|SetTame :self (Class|BPAshEnemyWolf|GetAshWolf :self w))
      (Pawn|SpawnDefaultController :self w))
    (:CastFailed)))`);
  const AUF = (kl, zahl) => `(for a (Actor|GetAllActorsOfClass :ActorClass ${D(kl)})
    (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object a
      (:then
        (bind w (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object a))
        (bind drin (CallFunction|InPen :P (Transformation|GetActorLocation :self w)))
        (bind platz (CallFunction|PlatzFrei))
        (if (and (and drin (Class|BPCharacterBase|GetIsAlive :self w))
                 (and (!= (Class|ACAshWolf|GetBehavior :self (Class|BPAshEnemyWolf|GetAshWolf :self w)) 3) platz))
          (Variables|Default|Set${zahl} (+ ${D(zahl)} 1))
          (bind c (Pawn|GetController :self w))
          (Utilities|IsValid c
            (:"Is Valid" (Actor|DestroyActor :self c) (Actor|DestroyActor :self a))
            (:"Is Not Valid" (Actor|DestroyActor :self a)))))
      (:CastFailed)))`;
  await writeFn(ZU, "Aufnehmen", [], `(fn Aufnehmen ()
  ; wilde Tiere der Art, die im Umriss stehen, gehören jetzt zum Stall (erscheinen zahm über Fill)
  ${AUF("FemaleClass", "Females")}
  ${AUF("MaleClass", "Males")}
  ${AUF("ChildClass", "Young")})`);
  const GUARD = (arr, ziel) => `(for a ${D(arr)}
    (Utilities|Casting|CastToBP_Character_Base :Object a
      (:then (AI|Components|Blackboard|SetValueasVector :self (AI|GetBlackboard :Target (Utilities|Casting|CastToBP_Character_Base :Object a)) :KeyName (Utilities|Name|MakeLiteralName "GuardLocation") :VectorValue ${ziel}))
      (:CastFailed)))`;
  await writeFn(ZU, "Ziele", [], `(fn Ziele ()
  ; nach dem Füttern laufen alle zum eigenen Trog, zur Paarung gehen die Eltern zum Stall, sonst bleiben sie beim Stall
  ; Stall-Ziel ist der Platz vor dem Haupttor (vorn, +y), denn das Innere ist nicht begehbar geplant
  (bind stall (+ ${MITTE} (* (Transformation|GetActorRightVector :self (Components|GetOwner)) 800.0)))
  (Variables|Default|SetZielOrt stall)
  (if (and (> ${D("FressenTicks")} 0) (> (Utilities|Array|Length ${D("Troege")}) 0))
    (Variables|Default|SetZielOrt (Transformation|GetActorLocation :self (Utilities|Array|Get(acopy) ${D("Troege")} 0))))
  (bind ziel ${D("ZielOrt")})
  (bind eltern (select (> ${D("PaarungTicks")} 0) stall ziel))
  ${GUARD("SpawnF", "eltern")}
  ${GUARD("SpawnM", "eltern")}
  ${GUARD("SpawnK", "ziel")}
  (if (> ${D("FressenTicks")} 0)
    (Variables|Default|SetFressenTicks (- ${D("FressenTicks")} 1))))`);
  const SICHT = aus => `(if (> (Utilities|Array|Length ${D("SpawnF")}) 0) (Rendering|SetActorHiddenInGame :self (Utilities|Array|Get(acopy) ${D("SpawnF")} 0) :bNewHidden ${aus}))
    (if (> (Utilities|Array|Length ${D("SpawnM")}) 0) (Rendering|SetActorHiddenInGame :self (Utilities|Array|Get(acopy) ${D("SpawnM")} 0) :bNewHidden ${aus}))`;
  await writeFn(ZU, "PaarungSchritt", [], `(fn PaarungSchritt ()
  ; 6 Takte (30 s): hingehen, im Stall verschwinden, wieder herauskommen, Jungtier
  (if (> ${D("PaarungTicks")} 0)
    (Variables|Default|SetPaarungTicks (- ${D("PaarungTicks")} 1))
    (if (== ${D("PaarungTicks")} 3) ${SICHT("true")})
    (if (== ${D("PaarungTicks")} 0)
      ${SICHT("false")}
      (if (<= ${D("Young")} 0)
        (Variables|Default|SetNextGrowDay (+ ${D("LastBirthDay")} ${D("GrowDays")})))
      (Variables|Default|SetYoung (+ ${D("Young")} 1)))))`);
  await writeFn(ZU, "DayStep", [["Day", "int"]], `(fn DayStep (Day)
  ; Füttern nur aus den Trögen im eigenen Gehege, Paarung nur im geschlossenen Gehege, Wachsen, Erzeugnis im Stall
  (bind platz (CallFunction|PlatzFrei))
  (if (and (and ${D("Geschlossen")} (> Day ${D("LastFedDay")})) (> (+ (+ ${D("Females")} ${D("Males")}) ${D("Young")}) 0))
    (for t ${D("Troege")}
      ${CONT_V("t").slice(0, -1)}
        (:then
          (bind c ${CONT_V("t")})
          (bind futter (Utilities|Array|MakeArray ${ITEM_Z(D("FoodRow"), 1)}))
          (if (and (> Day ${D("LastFedDay")}) (Container|Items|CheckRequiredItems :self c :RequiredItems futter))
            (Container|Items|RemoveRequiredItems :self c :RequiredItems futter)
            (Variables|Default|SetLastFedDay Day)
            (Variables|Default|SetFressenTicks 6)))
        (:CastFailed))))
  (bind gefuettert (== ${D("LastFedDay")} Day))
  (if (and (and ${D("Geschlossen")} gefuettert) (and (and (> ${D("Females")} 0) (> ${D("Males")} 0))
        (and (and (<= ${D("PaarungTicks")} 0) platz) (>= (- Day ${D("LastBirthDay")}) ${D("BreedDays")}))))
    (Variables|Default|SetLastBirthDay Day)
    (Variables|Default|SetPaarungTicks 6))
  (if (and (> ${D("Young")} 0) (>= Day ${D("NextGrowDay")}))
    (CallFunction|OneChildGrows)
    (Variables|Default|SetNextGrowDay (+ Day ${D("GrowDays")})))
  (if (and ${D("HasProduct")} (and gefuettert (> Day ${D("LastProductDay")})))
    (if (> ${D("Females")} 0)
      ${EIGEN.slice(0, -1)}
        (:then
          (Variables|Default|SetLastProductDay Day)
          (bind ok (Container|Items|TryAddItem :self ${EIGEN} :Item (ItemsLibrary|Utility|MakeItems|MakeItembyHandle :ItemHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS_Z}" :RowName ${D("ProductRow")}) :Amount 1 :Charges -1 :Durability -1 :Decay -1))))
        (:CastFailed)))))`);
  await writeFn(ZU, "TestFutter", [["Amount", "int"]], `(fn TestFutter (Amount)
  ; nur Prüfskripte: Futter in jeden Trog des Geheges
  (for t ${D("Troege")}
    ${CONT_V("t").slice(0, -1)}
      (:then
        (bind c ${CONT_V("t")})
        (bind ok (Container|Items|TryAddItem :self c :Item (ItemsLibrary|Utility|MakeItems|MakeItembyHandle :ItemHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS_Z}" :RowName ${D("FoodRow")}) :Amount Amount :Charges -1 :Durability -1 :Decay -1))))
      (:CastFailed))))`);
  await writeFn(ZU, "Anzeige", [], `(fn Anzeige ()
  ; Klartext über dem Stall, nur das erste Bauteil schreibt: woran es fehlt, sonst der belegte Platz
  (if (== ${D("Art")} (Utilities|Name|MakeLiteralName "Huhn"))
    (bind frei (CallFunction|PlatzFrei))
    (bind platz (Utilities|String|Append "Platz belegt: " (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round ${D("Belegt")})) (Utilities|String|Append " von " (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Round ${D("Gesamt")})) " m²")))))
    (bind s (select (not ${D("Geschlossen")}) "Gehege offen" (select (<= (Utilities|Array|Length ${D("Troege")}) 0) "Kein Trog im Gehege" platz)))
    (Rendering|Components|TextRender|SetText :self (Utilities|Casting|CastToTextRenderComponent :Object (Actor|GetComponentbyClass :self (Components|GetOwner) :ComponentClass "/Script/Engine.TextRenderComponent")) :Value (Utilities|Text|ToText(String) s))))`);
  await writeFn(ZU, "TestHand", [], `(fn TestHand ()
  ; nur Prüfskripte: Futter dieser Art in die Schnellleiste des ersten Spielers
  (for p (Actor|GetAllActorsOfClass :ActorClass "${PLAYER}")
    (bind ok (Container|Items|TryAddItem :self (Class|BPCharacterPlayer|GetHotbarContainer :self p) :Item (ItemsLibrary|Utility|MakeItems|MakeItembyHandle :ItemHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS_Z}" :RowName ${D("FoodRow")}) :Amount 10 :Charges -1 :Durability -1 :Decay -1)))))`);
  await writeFn(ZU, "TestZahl", [["N", "int"]], `(fn TestZahl (N)
  ; nur Prüfskripte: Platzbedarf je Tier setzen (Platzgrenze prüfen)
  (Variables|Default|SetFlaeche N))`);
  await writeFn(ZU, "Startpaar", [], `(fn Startpaar ()
  ; nur Testkarte: BP_AshStall.StartArt stellt einmal ein Paar dieser Art auf
  (Utilities|Casting|CastToBP_AshStall :Object (Components|GetOwner)
    (:then
      (bind st (Utilities|Casting|CastToBP_AshStall :Object (Components|GetOwner)))
      (if (and (not ${D("StartFertig")}) (== (Class|BPAshStall|GetStartArt :self st) ${D("Art")}))
        (Variables|Default|SetStartFertig true)
        (Variables|Default|SetFemales 1)
        (Variables|Default|SetMales 1)))
    (:CastFailed)))`);
  await writeFn(ZU, "ZuchtTick", [], `(fn ZuchtTick ()
  (${BLD_Z} :Object (Components|GetOwner)
    (:then
      (bind b (${BLD_Z} :Object (Components|GetOwner)))
      (if (Class|BPBuildingBaseObject|GetBuilt :self b)
        (Variables|Default|SetMinDist 1000000000.0)
        (for p (Actor|GetAllActorsOfClass :ActorClass "${PLAYER}")
          (bind d (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self p) (Transformation|GetActorLocation :self b)))
          (if (< d ${D("MinDist")})
            (Variables|Default|SetMinDist d)))
        (CallFunction|Startpaar)
        ; ponytail: jede Art misst selbst (5 x 72 x Zaunteile alle 5 s, nur nahe Spielern); gemeinsamer Umriss, falls das in der Leistung auffällt
        (if (or ${D("Active")} (<= (Utilities|Array|Length ${D("Radien")}) 0))
          (CallFunction|MissGehege))
        (if ${D("Active")}
          (CallFunction|Prune)
          (CallFunction|Aufnehmen))
        (bind manager (Class|BFLAshWorld|GetWeatherManager))
        (Utilities|IsValid manager
          (:"Is Valid"
            (CallFunction|DayStep :Day (Class|BPAshWeatherManager|GetDayCount :self manager))
            (CallFunction|PaarungSchritt)
            (CallFunction|Anzeige)
            (if ${D("Active")}
              (if (> ${D("MinDist")} ${D("DeactivateRadius")})
                (CallFunction|SleepAll)
                (Variables|Default|SetActive false)
                (else
                  (CallFunction|Fill)
                  (CallFunction|Ziele)))
              (else
                (if (< ${D("MinDist")} ${D("ActivateRadius")})
                  (Variables|Default|SetActive true)
                  (CallFunction|Fill))))))))
    (:CastFailed)))`);
  // Türen und Fensterläden: gehen auf, sobald ein Spieler nah ist. Läuft auf jedem Rechner selbst, Spielerlagen kommen ohnehin an, also nichts zu übertragen.
  const TU = "/Game/Ash/Systems/Farming/AC_AshStallTuer.AC_AshStallTuer";
  await ensureVars(TU, [["Weg", "float", { container: "ARRAY" }], ["Zu", "float", { container: "ARRAY" }], ["Stand", "float", { container: "ARRAY" }], ["Teile", { class: "/Script/Engine.SceneComponent" }, { container: "ARRAY" }], ["Nr", "int"], ["Nah", "bool"]]);
  await call("set_variable_instance_editable", { blueprint: { refPath: TU }, variable_name: "Weg", instance_editable: true });
  await call("compile_blueprint", { blueprint: { refPath: TU }, warnings_as_errors: false }).catch(() => {});
  await writeFn(TU, "TuerStart", [], `(fn TuerStart ()
  ; Teile über ihren Merker Beweg0..n suchen, Zu-Winkel merken
  (Variables|Default|SetNr 0)
  (for w ${D("Weg")}
    (bind liste (Actor|GetComponentsbyTag :self (Components|GetOwner) :ComponentClass "/Script/Engine.SceneComponent" :Tag (Utilities|String|StringToName (Utilities|String|Append "Beweg" (Utilities|String|ToString(Integer) ${D("Nr")})))))
    (if (> (Utilities|Array|Length liste) 0)
      (bind k (Utilities|Casting|CastToSceneComponent :Object (Utilities|Array|Get(acopy) liste 0)))
      (Utilities|Array|Add ${D("Teile")} k)
      (bind (rr rp ry) (Math|Rotator|BreakRotator (Class|SceneComponent|GetRelativeRotation :self k)))
      (Utilities|Array|Add ${D("Zu")} ry)
      (Utilities|Array|Add ${D("Stand")} 0.0))
    (Variables|Default|SetNr (+ ${D("Nr")} 1))))`);
  await writeFn(TU, "TuerTakt", [], `(fn TuerTakt ()
  ; alle 0,05 s: je Teil Stand Richtung 1 (Spieler näher als 4 m) oder 0, in rund einer Sekunde. Weiter als 30 m sind alle zu, dann nichts rechnen
  (Variables|Default|SetNah false)
  (for p (Actor|GetAllActorsOfClass :ActorClass "${PLAYER}")
    (if (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self p) (Transformation|GetActorLocation :self (Components|GetOwner))) 3000.0)
      (Variables|Default|SetNah true)))
  (if (not ${D("Nah")})
    (return))
  (Variables|Default|SetNr 0)
  (for k ${D("Teile")}
    (Variables|Default|SetNah false)
    (bind ort (Transformation|GetWorldLocation :self k))
    (for p (Actor|GetAllActorsOfClass :ActorClass "${PLAYER}")
      (if (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self p) ort) 400.0)
        (Variables|Default|SetNah true)))
    (bind alt (Utilities|Array|Get(acopy) ${D("Stand")} ${D("Nr")}))
    (bind neu (Math|Float|Clamp(Float) :Value (+ alt (select ${D("Nah")} 0.05 -0.05)) :Min 0.0 :Max 1.0))
    (if (!= neu alt)
      (Utilities|Array|SetArrayElem ${D("Stand")} ${D("Nr")} neu)
      (bind gier (+ (Utilities|Array|Get(acopy) ${D("Zu")} ${D("Nr")}) (* (Utilities|Array|Get(acopy) ${D("Weg")} ${D("Nr")}) neu)))
      (bind ok (Transformation|SetRelativeRotation :self k :NewRotation (Math|Rotator|MakeRotator :Yaw gier))))
    (Variables|Default|SetNr (+ ${D("Nr")} 1))))`);
  {
    const graph = { refPath: `${TU}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (CallFunction|TuerStart)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "TuerTakt" :Time 0.05 :bLooping true))` });
  }
  await call("compile_blueprint", { blueprint: { refPath: TU }, warnings_as_errors: true });
  // Speichern: je Art eigene Namen, die Stall-Basis geht alle Bauteile durch
  const NAME = n => `(Utilities|String|Append (Utilities|String|ToString(Name) :InName ${D("Art")}) "${n}")`;
  const FMT2 = (n, v) => `(Utilities|Array|Add ${D("SaveVars")} (SaveLibrary|Conversions|Integer|FormatIntegerVariabletoString ${NAME(n)} ${v}))`;
  await writeFn(ZU, "BuildSaveVars", [], `(fn BuildSaveVars ()
  (Utilities|Array|Clear ${D("SaveVars")})
  ${[["ZFemales", "Females"], ["ZMales", "Males"], ["ZYoung", "Young"], ["ZLastFedDay", "LastFedDay"], ["ZLastBirthDay", "LastBirthDay"], ["ZNextGrowDay", "NextGrowDay"], ["ZLastProductDay", "LastProductDay"]].map(([n, v]) => FMT2(n, D(v))).join("\n  ")})`);
  const LIES2 = (n, set) => `(bind (ok${n} v${n}) (SaveLibrary|Conversions|Integer|GetFormattedVariableIntegerValue vars ${NAME(n)}))
    (if ok${n} (Variables|Default|Set${set} v${n}))`;
  await writeFn(ZU, "ReadFromSave", [["Sg", { class: "/Script/Engine.SaveGame" }], ["Id", "string"]], `(fn ReadFromSave (Sg Id)
  ; Server, aus LoadData_BPI des Stalls: Zahlen übernehmen; stehende Tiere neu aufstellen
  (bind (found daten) (Interfaces|BPIGameSave|Load|GetActorSaveDataBPI(Message) :self Sg :SaveID Id))
  (if found
    (Variables|Default|SetStartFertig true)
    (bind (kl tr vars) (Utilities|Struct|BreakSTRSaveDataActor daten))
    ${[["ZFemales", "Females"], ["ZMales", "Males"], ["ZYoung", "Young"], ["ZLastFedDay", "LastFedDay"], ["ZLastBirthDay", "LastBirthDay"], ["ZNextGrowDay", "NextGrowDay"], ["ZLastProductDay", "LastProductDay"]].map(([n, v]) => LIES2(n, v)).join("\n    ")}
    (CallFunction|SleepAll)
    (Variables|Default|SetActive false)))`);
  await call("compile_blueprint", { blueprint: { refPath: ZU }, warnings_as_errors: true });
  const BASE_G = "/Game/Ash/Systems/Farming/BP_AshZuchtBase.BP_AshZuchtBase";
  await writeFn(BASE_G, "GetFormattedVariables_BPI", [], `(fn GetFormattedVariables_BPI ()
  ; wie die Bau-Basis (ShouldCheckSupport), dazu die Zahlen aller Arten
  (Utilities|Array|Clear ${D("AshSaveVars")})
  (for k (Actor|GetComponentsByClass :ComponentClass "${ZU}_C")
    (Utilities|Casting|CastToAC_AshZucht :Object k
      (:then
        (bind z (Utilities|Casting|CastToAC_AshZucht :Object k))
        (Class|ACAshZucht|BuildSaveVars :self z)
        (Utilities|Array|AppendArray ${D("AshSaveVars")} (Class|ACAshZucht|GetSaveVars :self z)))
      (:CastFailed)))
  (Utilities|Array|Add ${D("AshSaveVars")} (SaveLibrary|Conversions|Boolean|FormatBooleanVariableToString "ShouldCheckSupport" (Variables|ManualBuild|GetShouldCheckSupport)))
  (return ${D("AshSaveVars")}))`);
  await writeFn(BASE_G, "LoadData_BPI", [], `(fn LoadData_BPI (SaveData)
  ; Ablauf wie BP_Building_BaseObject.LoadData_BPI (Parent-Knoten gehen im DSL nicht), dazu alle Arten
  (bind (_success _savedata) (Interfaces|BPIGameSave|Load|GetBuildingSaveDataBPI(Message) :self SaveData :SaveID (Variables|State|GetSaveID)))
  (if _success
    (bind (_kl _tr _hd _dur _floor) (Utilities|Struct|BreakSTRSaveDataBuildingObject _savedata))
    (Variables|State|SetDurability _dur)
    (Variables|State|SetFloorNumber _floor))
  (bind (_success_1 _savedata_1) (Interfaces|BPIGameSave|Load|GetActorSaveDataBPI(Message) :self SaveData :SaveID (Variables|State|GetSaveID)))
  (if _success_1
    (bind (_kl1 _tr1 _fv) (Utilities|Struct|BreakSTRSaveDataActor _savedata_1))
    (bind (_success_2 _value) (SaveLibrary|Conversions|Boolean|GetFormattedVariableBooleanValue _fv "ShouldCheckSupport"))
    (if _success_2
      (Variables|ManualBuild|SetShouldCheckSupport _value)))
  (for _array_element (Actor|GetComponentsByClass "/Script/Engine.ActorComponent")
    (if (Utilities|DoesObjectImplementInterface _array_element "/Game/EasySurvivalRPG/Blueprints/Interfaces/BPI_SaveData.BPI_SaveData_C")
      (Interfaces|BPISaveData|LoadDataBPI(Message) :self _array_element :SaveData SaveData)))
  (for k (Actor|GetComponentsByClass :ComponentClass "${ZU}_C")
    (Utilities|Casting|CastToAC_AshZucht :Object k
      (:then
        (bind z (Utilities|Casting|CastToAC_AshZucht :Object k))
        (Class|ACAshZucht|ReadFromSave :self z :Sg SaveData :Id (Variables|State|GetSaveID)))
      (:CastFailed)))
  (return true))`);
  await call("compile_blueprint", { blueprint: { refPath: BASE_G }, warnings_as_errors: true });
  await ensureVars("/Game/Ash/Systems/Farming/BP_AshStall.BP_AshStall", [["StartArt", "name"]]);
  await call("set_variable_instance_editable", { blueprint: { refPath: "/Game/Ash/Systems/Farming/BP_AshStall.BP_AshStall" }, variable_name: "StartArt", instance_editable: true });
  await call("compile_blueprint", { blueprint: { refPath: "/Game/Ash/Systems/Farming/BP_AshStall.BP_AshStall" }, warnings_as_errors: true });
  console.log("ASH-GEHEGE Logik fertig");
}

const SECTIONS = { figur, kampf, rudel, kadaver, revier, tiere, abp, ambient, zucht, gehege };
const which = process.argv[2] ?? "alle";
for (const [name, fn] of Object.entries(SECTIONS)) if (which === "alle" || which === name) await fn();
if (which !== "abp" && which !== "ambient" && which !== "zucht") await beginPlay();
console.log("ASH-WOLF fertig");
