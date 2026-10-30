# Einmalig (30.10.): ergänzt Tools/add_wolf.mjs um die Abschnitte tiere und abp (Tier-Kapitel). Mehrfach ausführbar.
p = "G:/Game/Tools/add_wolf.mjs"
s = open(p, encoding="utf-8", newline="").read().replace("\r\n", "\n")
if "async function tiere()" not in s:
    s = s.replace('["FleeTick", 0.25, true], ["DeathTick", 0.2, true]]', '["FleeTick", 0.25, true], ["DeathTick", 0.2, true], ["PreyTick", 0.5, true]]')
    s = s.replace('(bind c (Game|SpawnActorfromClass :Class "/Game/Ash/Items/BP_AshCarcass_Wolf.BP_AshCarcass_Wolf_C"', '(bind c (Game|SpawnActorfromClass :Class ${D("CarcassClass")}')
    s = s.replace('''(< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self ${a}) (Transformation|GetActorLocation)) ${W("DenRadius")}))`;''',
                  '''(and (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self ${a}) (Transformation|GetActorLocation)) ${W("DenRadius")})
                      (not (Class|ACAshWolf|GetDenFree :self (Class|BPAshEnemyWolf|GetAshWolf :self ${a})))))`;''')
    neu = r'''
// Tier-Kapitel 30.10.: alle Tiere sind Kinder von BP_AshEnemy_Wolf (Biss, Flucht, Kadaver, Netz wie der Wolf). Verhalten: AC_AshWolf.Behavior
// 0 = greift an (Fraktion Wolf), 1 = wehrt sich nach Treffer (CanAttack, Fraktion Pigs), 2 = flieht vor Spielern und Angreifern.
const HERD = "/Game/Ash/Systems/Combat/BP_AshAnimalHerd.BP_AshAnimalHerd";
const ACTOR = { class: "/Script/Engine.Actor" };
async function tiere() {
  await ensureVars(AW, [["Behavior", "int", wolfCat], ["FearRadius", "float", wolfCat], ["DenFree", "bool", wolfCat], ["ThreatNow", ACTOR], ["ThreatDist", "float"]]);
  await call("compile_blueprint", { blueprint: { refPath: AW }, warnings_as_errors: false });
  await writeFn(AW, "PreyTick", [], `(fn PreyTick ()
  ; Server, alle 0,5 s, nur Fluchttiere: nächster Spieler oder angreifendes Tier in FearRadius (verletzt: dreifach) -> FleeTick läuft davon, sonst wieder ruhig
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)
    (:then
      (bind ch (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object (Components|GetOwner)))
      (if (and (and (Networking|HasAuthority :self ch) (Class|BPCharacterBase|GetIsAlive :self ch)) (== ${W("Behavior")} 2))
        (Variables|Default|SetThreatNow (Utilities|Casting|CastToActor :Object (Class|Character|GetMesh :self ch) (:then) (:CastFailed)))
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
                   (and (== (Class|ACAshWolf|GetBehavior :self (Class|BPAshEnemyWolf|GetAshWolf :self a)) 0) (< d2 ${D("ThreatDist")})))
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
              (AI|EnableAI :self ch))))))
    (:CastFailed)))`);
  // Herde: nur nahe Spielern, Zustand im Herden-Actor (Projektregel 05.10.)
  await ensureVars(HERD, [["Count", "int"], ["SpawnRadius", "float"], ["ActivateRadius", "float"], ["DeactivateRadius", "float"], ["RespawnDays", "int"],
    ["Active", "bool"], ["Alive", "int"], ["Remaining", "int"], ["EmptySinceDay", "int"], ["MinDist", "float"], ["Spawned", ACTOR, { container: "ARRAY" }]]);
  for (const n of ["Count", "SpawnRadius", "ActivateRadius", "DeactivateRadius", "RespawnDays"]) await call("set_variable_instance_editable", { blueprint: { refPath: HERD }, variable_name: n, instance_editable: true });
  await call("compile_blueprint", { blueprint: { refPath: HERD }, warnings_as_errors: false });
  await writeFn(HERD, "SpawnHerd", [["Num", "int"]], `(fn SpawnHerd (Num)
  (Variables|Default|SetRemaining Num)
  (bind i 0)
  (for o (Utilities|Array|MakeArray)
    (Variables|Default|SetRemaining 0)))`).catch(() => {});
  await writeFn(HERD, "SpawnOne", [], `(fn SpawnOne ()
  ; Server: ein Tier zufällig im SpawnRadius, aufs Navigationsnetz gelegt; Pawn bekommt KI-Controller
  (bind (p onnav) (AI|Navigation|ProjectPointtoNavigation
    :Point (+ (Transformation|GetActorLocation) (Math|Random|RandomUnitVector) )
    :QueryExtent (Math|Vector|MakeVector :X ${"$"}{0} :Y 0.0 :Z 500.0)))
  )`).catch(() => {});
  await writeFn(HERD, "SpawnOne", [], `(fn SpawnOne ()
  (bind off (Math|Vector|MakeVector :X (Math|Random|RandomFloatinRange :Min (- 0.0 ${D("SpawnRadius")}) :Max ${D("SpawnRadius")}) :Y (Math|Random|RandomFloatinRange :Min (- 0.0 ${D("SpawnRadius")}) :Max ${D("SpawnRadius")}) :Z 0.0))
  (bind (p onnav) (AI|Navigation|ProjectPointtoNavigation :Point (+ (Transformation|GetActorLocation) off) :QueryExtent (Math|Vector|MakeVector :X 300.0 :Y 300.0 :Z 500.0)))
  (bind a (Game|SpawnActorfromClass :Class ${D("AnimalClass")}
    :SpawnTransform (Math|Transform|MakeTransform :Location (+ (select onnav p (+ (Transformation|GetActorLocation) off)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 80.0)))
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
          (:then (Utilities|IsValid (Pawn|GetController :self (Utilities|Casting|CastToPawn :Object a))
              (:"Is Valid" (Actor|DestroyActor :self (Pawn|GetController :self (Utilities|Casting|CastToPawn :Object a))))))
          (:CastFailed))
        (Actor|DestroyActor :self a))))
  (Utilities|Array|Clear ${D("Spawned")}))`);
  await writeFn(HERD, "HerdTick", [], `(fn HerdTick ()
  ; Server, alle 2 s: Spieler nah -> Lebende (Remaining) neu setzen; alle fern -> Lebende merken, entfernen; leer -> nach RespawnDays wieder voll
  (Variables|Default|SetMinDist 1000000000.0)
  (for p (Actor|GetAllActorsOfClass :ActorClass "${PLAYER}")
    (if (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self p) (Transformation|GetActorLocation)) ${D("MinDist")})
      (Variables|Default|SetMinDist (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self p) (Transformation|GetActorLocation)))))
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (bind day (select (Utilities|IsValid manager) (Class|BPAshWeatherManager|GetDayCount :self manager) 0))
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
        (for i (Math|Range 1 ${D("Remaining")})
          (CallFunction|SpawnOne))
        (Variables|Default|SetActive true)))))`).catch(async e => { console.log("HerdTick Fassung 1:", String(e).slice(0, 300)); throw e; });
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

const SECTIONS = { figur, kampf, rudel, kadaver, revier, tiere, abp };'''
    s = s.replace("\nconst SECTIONS = { figur, kampf, rudel, kadaver, revier };", neu)
    s = s.replace('if (which === "alle" || which === name) await fn();\nawait beginPlay();', 'if (which === "alle" || which === name) await fn();\nif (which !== "abp") await beginPlay();')
    # Entwurfsreste der Herde entfernen
    a = s.index('  await writeFn(HERD, "SpawnHerd"')
    b = s.index('  await writeFn(HERD, "SpawnOne", [], `(fn SpawnOne ()\n  (bind off')
    s = s[:a] + s[b:]
    s = s.replace('        (Variables|Default|SetThreatNow (Utilities|Casting|CastToActor :Object (Class|Character|GetMesh :self ch) (:then) (:CastFailed)))\n', '')
    s = s.replace('''(for i (Math|Range 1 ${D("Remaining")})
          (CallFunction|SpawnOne))''', '''(Utilities|FlowControl|ForLoop :FirstIndex 1 :LastIndex ${D("Remaining")}
          (:LoopBody (CallFunction|SpawnOne)))''')
    s = s.replace('(bind day (select (Utilities|IsValid manager) (Class|BPAshWeatherManager|GetDayCount :self manager) 0))\n', '(bind day (Class|BPAshWeatherManager|GetDayCount :self manager))\n')
    open(p, "w", encoding="utf-8", newline="").write(s)
print("ok")
