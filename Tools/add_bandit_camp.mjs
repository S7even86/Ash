// Paket 7b Task 7 (Plan docs/superpowers/plans/2026-10-03-paket7b-banditen.md): Banditenlager-Verwalter BP_AshBanditCamp.
// Kind von BP_AshSaveActor (feste negative SaveID am platzierten Actor, Tools/place_bandit_camp.py). Server:
//   StartCamp (BeginPlay): nach SpawnDelay s besetzen, falls nicht leer gespeichert und keine Banditen am Platz (Laden kam zuvor);
//     danach alle CheckInterval s CampTick.
//   CampTick: zählt lebende Banditen (BP_AshEnemy_Bandit_Base) im Umkreis CampRadius. Keiner mehr -> EmptySinceDay = DayCount
//     des Wettermanagers. Leer und RespawnDays Spieltage vergangen -> neu besetzen (MeleeSpots/ArcherSpots/LeaderSpots).
//   Zählen: selbst gesetzte Banditen (Spawned, auch Nachzügler weit weg) plus alle im Umkreis CampRadius (ESRPG speichert die
//   Banditen selbst und erzeugt sie beim Laden neu, ohne Verweis). Wach: DormantAlive 0; ruhend: Anzahl der entfernten Banditen
//   (geladene Banditen werden dazugezählt, nicht überschrieben). Review 05.10.
//   Speichern/Laden: EmptySinceDay (GetFormattedVariables_BPI/LoadData_BPI wie beim Wettermanager).
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_bandit_camp.mjs   (Editor offen, kein Play)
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
  console.log(`ASH-CAMP Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-CAMP ${short(bp)} kompiliert`); };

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

const CAMP = "/Game/Ash/Systems/Combat/BP_AshBanditCamp.BP_AshBanditCamp";
const BANDIT_BASE = "/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_Base.BP_AshEnemy_Bandit_Base_C";
const ROLE = r => `/Game/Ash/Characters/Enemies/BP_AshEnemy_Bandit_${r}.BP_AshEnemy_Bandit_${r}_C`;
const camp = { category: "Ash|Camp" };
const T = { refPath: "/Script/CoreUObject.Transform" };
await ensureVars(CAMP, [["MeleeSpots", T, { ...camp, container: "ARRAY" }], ["ArcherSpots", T, { ...camp, container: "ARRAY" }],
  ["LeaderSpots", T, { ...camp, container: "ARRAY" }], ["RespawnDays", "int", camp], ["CampRadius", "float", camp],
  ["SpawnDelay", "float", camp], ["CheckInterval", "float", camp], ["EmptySinceDay", "int", camp], ["SaveVars", "string", { container: "ARRAY" }], ["AliveCount", "int"],
  // 05.10. (S7even: KI nur in Spielernähe, fps): erst besetzen, wenn ein Spieler näher als ActivateRadius kommt; sind alle weiter als
  // DeactivateRadius weg, schlafen legen (lebende Banditen entfernen, Anzahl in DormantAlive merken, -1 = voll besetzt)
  ["ActivateRadius", "float", camp], ["DeactivateRadius", "float", camp], ["DormantAlive", "int", camp], ["Active", "bool", camp],
  ["SpawnLeft", "int"], ["MinPlayerDist", "float"],
  // 05.10. Review: vom Lager gesetzte Banditen merken -> auch Nachzügler, die einem Spieler hinterherlaufen, gehören zum Lager
  ["Spawned", { class: BANDIT_BASE }, { container: "ARRAY" }]]);
for (const v of ["MeleeSpots", "ArcherSpots", "LeaderSpots", "RespawnDays", "CampRadius", "EmptySinceDay", "ActivateRadius", "DeactivateRadius"])
  await call("set_variable_instance_editable", { blueprint: { refPath: CAMP }, variable_name: v, instance_editable: true });
await call("compile_blueprint", { blueprint: { refPath: CAMP }, warnings_as_errors: false });
const V = n => `(Variables|Ash|Camp|Get${n})`;

await writeFn(CAMP, "SpawnRole", [], `(fn SpawnRole ()
  ; Server: alle Plätze der drei Rollen besetzen, jeder Bandit bekommt seinen KI-Controller
  (for t ${V("MeleeSpots")}
    (bind b (Game|SpawnActorfromClass :Class "${ROLE("Melee")}" :SpawnTransform t :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
    (Pawn|SpawnDefaultController :self b)
    (Utilities|Array|AddUnique (Variables|Default|GetSpawned) b))
  (for t ${V("ArcherSpots")}
    (bind b (Game|SpawnActorfromClass :Class "${ROLE("Archer")}" :SpawnTransform t :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
    (Pawn|SpawnDefaultController :self b)
    (Utilities|Array|AddUnique (Variables|Default|GetSpawned) b))
  (for t ${V("LeaderSpots")}
    (bind b (Game|SpawnActorfromClass :Class "${ROLE("Leader")}" :SpawnTransform t :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
    (Pawn|SpawnDefaultController :self b)
    (Utilities|Array|AddUnique (Variables|Default|GetSpawned) b)))`);

await writeFn(CAMP, "CountAlive", [["Alive", "int", "out"]], `(fn CountAlive ()
  ; lebende Banditen des Lagers: selbst gesetzte (auch Nachzügler weit weg) und alle im Umkreis CampRadius (auch die von ESRPG
  ; beim Laden neu erzeugten, die das Lager nicht kennt)
  (Variables|Default|SetAliveCount 0)
  (for a (Actor|GetAllActorsOfClass :ActorClass "${BANDIT_BASE}")
    (if (and (Class|BPCharacterBase|GetIsAlive :self a)
             (or (Utilities|Array|ContainsItem (Variables|Default|GetSpawned) a)
                 (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self a) (Transformation|GetActorLocation)) ${V("CampRadius")})))
      (Variables|Default|SetAliveCount (+ (Variables|Default|GetAliveCount) 1))))
  (return (Variables|Default|GetAliveCount)))`);

const PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter_C";
await writeFn(CAMP, "PlayerDistance", [["Dist", "float", "out"]], `(fn PlayerDistance ()
  ; Abstand des nächsten Spielers zum Lager (sehr groß, wenn keiner da ist)
  (Variables|Default|SetMinPlayerDist 1000000000.0)
  (for p (Actor|GetAllActorsOfClass :ActorClass "${PLAYER}")
    (bind d (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self p) (Transformation|GetActorLocation)))
    (if (< d (Variables|Default|GetMinPlayerDist))
      (Variables|Default|SetMinPlayerDist d)))
  (return (Variables|Default|GetMinPlayerDist)))`);

const SPAWN_IF_LEFT = (arr, role) => `(for t ${V(arr)}
    (if (> (Variables|Default|GetSpawnLeft) 0)
      (bind b (Game|SpawnActorfromClass :Class "${ROLE(role)}" :SpawnTransform t :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
      (Pawn|SpawnDefaultController :self b)
      (Utilities|Array|AddUnique (Variables|Default|GetSpawned) b)
      (Variables|Default|SetSpawnLeft (- (Variables|Default|GetSpawnLeft) 1))))`;
await writeFn(CAMP, "SpawnSome", [["Count", "int"]], `(fn SpawnSome (Count)
  ; Server: nur Count Banditen setzen (die beim Schlafenlegen noch lebten): Anführer, dann Nahkämpfer, dann Bogenschützen
  (Variables|Default|SetSpawnLeft Count)
  ${SPAWN_IF_LEFT("LeaderSpots", "Leader")}
  ${SPAWN_IF_LEFT("MeleeSpots", "Melee")}
  ${SPAWN_IF_LEFT("ArcherSpots", "Archer")})`);

await writeFn(CAMP, "SleepCamp", [], `(fn SleepCamp ()
  ; Server: lebende Banditen des Lagers (wie CountAlive) samt KI-Controller entfernen (Tote bleiben als Beute liegen)
  (for a (Actor|GetAllActorsOfClass :ActorClass "${BANDIT_BASE}")
    (if (and (Class|BPCharacterBase|GetIsAlive :self a)
             (or (Utilities|Array|ContainsItem (Variables|Default|GetSpawned) a)
                 (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self a) (Transformation|GetActorLocation)) ${V("CampRadius")})))
      (bind c (Pawn|GetController :self a))
      ; nach IsValid ist kein Code mehr erreichbar -> den Banditen in beiden Zweigen entfernen
      (Utilities|IsValid c
        (:"Is Valid" (Actor|DestroyActor :self c) (Actor|DestroyActor :self a))
        (:"Is Not Valid" (Actor|DestroyActor :self a)))))
  (Utilities|Array|Clear (Variables|Default|GetSpawned)))`);

await writeFn(CAMP, "TrySpawn", [], `(fn TrySpawn ()
  ; Server, SpawnDelay s nach BeginPlay (nach dem Laden): besetzen, wenn das Lager nicht leer gespeichert ist und niemand da ist
  (bind alive (CallFunction|CountAlive))
  (if (and (< ${V("EmptySinceDay")} 0) (== alive 0))
    (CallFunction|SpawnRole)))`);

await writeFn(CAMP, "CampTick", [], `(fn CampTick ()
  ; Server. Aktiv: alle weiter als DeactivateRadius -> schlafen legen (Lebende zählen, entfernen); sonst wie bisher:
  ; leer geworden -> Tag merken, leer seit RespawnDays Spieltagen -> neu besetzen.
  ; Ruhend: von ESRPG beim Laden neu erzeugte Banditen wieder schlafen legen; kommt ein Spieler näher als ActivateRadius ->
  ; besetzen (voll, nur die Überlebenden oder nach RespawnDays wieder voll).
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (Utilities|IsValid manager
    (:"Is Valid"
      (bind day (Class|BPAshWeatherManager|GetDayCount :self manager))
      (bind dist (CallFunction|PlayerDistance))
      (bind alive (CallFunction|CountAlive))
      (if ${V("Active")}
        (if (> dist ${V("DeactivateRadius")})
          (Variables|Ash|Camp|SetDormantAlive alive)
          (if (and (== alive 0) (< ${V("EmptySinceDay")} 0))
            (Variables|Ash|Camp|SetEmptySinceDay day))
          (CallFunction|SleepCamp)
          (Variables|Ash|Camp|SetActive false)
          (else
            (if (< ${V("EmptySinceDay")} 0)
              (if (== alive 0)
                (Variables|Ash|Camp|SetEmptySinceDay day))
              (else
                (if (>= (- day ${V("EmptySinceDay")}) ${V("RespawnDays")})
                  (Variables|Ash|Camp|SetEmptySinceDay -1)
                  (CallFunction|SpawnRole)
                  (Variables|Ash|Camp|SetDormantAlive 0))))))
        (else
          (if (> alive 0)
            (Variables|Ash|Camp|SetDormantAlive (+ (Math|Integer|Max(Integer) ${V("DormantAlive")} 0) alive))
            (CallFunction|SleepCamp))
          (if (< dist ${V("ActivateRadius")})
            (Variables|Ash|Camp|SetActive true)
            (if (< ${V("EmptySinceDay")} 0)
              (if (< ${V("DormantAlive")} 0)
                (CallFunction|SpawnRole)
                (else
                  (if (> ${V("DormantAlive")} 0)
                    (CallFunction|SpawnSome :Count ${V("DormantAlive")}))))
              (else
                (if (>= (- day ${V("EmptySinceDay")}) ${V("RespawnDays")})
                  (Variables|Ash|Camp|SetEmptySinceDay -1)
                  (CallFunction|SpawnRole))))
            ; wach: nichts mehr ruhend, die Lebenden stehen in der Welt (ESRPG speichert sie selbst)
            (Variables|Ash|Camp|SetDormantAlive 0)))))
    (:"Is Not Valid")))`);

await writeFn(CAMP, "StartCamp", [], `(fn StartCamp ()
  (if (Networking|HasAuthority)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "CampTick" :Time ${V("CheckInterval")} :bLooping true)))`);

await writeFn(CAMP, "GetFormattedVariables_BPI", [], `(fn GetFormattedVariables_BPI ()
  (Utilities|Array|Clear (Variables|Default|GetSaveVars))
  (Utilities|Array|Add (Variables|Default|GetSaveVars) (SaveLibrary|Conversions|Integer|FormatIntegerVariabletoString "EmptySinceDay" ${V("EmptySinceDay")}))
  (Utilities|Array|Add (Variables|Default|GetSaveVars) (SaveLibrary|Conversions|Integer|FormatIntegerVariabletoString "DormantAlive" ${V("DormantAlive")}))
  (return (Variables|Default|GetSaveVars)))`);

await writeFn(CAMP, "LoadData_BPI", [], `(fn LoadData_BPI (SaveData)
  ; Fehlt der Eintrag (neues Spiel), bleibt alles wie es ist. Immer "true" (ESRPG meldet "false" als Fehler).
  (bind (found data) (Interfaces|BPIGameSave|Load|GetActorSaveDataBPI(Message) SaveData (Variables|SaveSystem|GetSaveID)))
  (if found
    (bind (cls transform vars) (Utilities|Struct|BreakSTRSaveDataActor data))
    (bind (okEmpty empty) (SaveLibrary|Conversions|Integer|GetFormattedVariableIntegerValue vars "EmptySinceDay"))
    (Variables|Ash|Camp|SetEmptySinceDay (select okEmpty empty ${V("EmptySinceDay")}))
    (bind (okDorm dorm) (SaveLibrary|Conversions|Integer|GetFormattedVariableIntegerValue vars "DormantAlive"))
    (Variables|Ash|Camp|SetDormantAlive (select okDorm dorm ${V("DormantAlive")}))
    ; geladen = ruhend (Review 05.10.): sonst überschreibt ein noch waches Lager die geladene Zahl mit 0; die von ESRPG
    ; neu erzeugten Banditen zählt der nächste Takt dazu und legt sie schlafen
    (Variables|Ash|Camp|SetActive false)
    (Utilities|Array|Clear (Variables|Default|GetSpawned))
    (return true)
    (else
      (return true))))`);

{
  const graph = { refPath: `${CAMP}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (CallFunction|StartCamp))` });
}
await compile(CAMP);
console.log("ASH-CAMP fertig");
