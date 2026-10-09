// Crafting (Plan docs/superpowers/plans/2026-10-05-crafting-stufe1.md): Blueprint-Logik über Epics Unreal MCP (Blueprint-DSL).
// Editor offen, kein Play, Oberfläche Englisch. Aufruf (Git Bash): MSYS_NO_PATHCONV=1 node Tools/add_crafting.mjs
// Reihenfolge: Tools/setup_crafting.py (leere Bauteile) -> dieses Skript -> setup_crafting.py (Standardwerte, Speichern)
//   -> Prüfungen Tools/check_crafting.py. Mehrfach ausführbar. DSL-Regeln wie in Tools/add_water.mjs (Kopf).
// Nach Tools/add_paket6.mjs und Tools/add_water.mjs erneut ausführen, falls die dort die Spielfigur neu schreiben.
// Interface Task 3 (07.10.): danach Tools/add_hud.mjs ausführen (AC_AshProfessions.AddProfessionXP mit Log-Meldung „+2 Erfahrung Holz“).
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";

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
  console.log(`ASH-CRAFT Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-CRAFT ${short(bp)} kompiliert`); };

// Gemeinsame Funktion der Bauteile: Status-Effekt an- oder abschalten (owner = DSL-Ausdruck für die Figur).
// Nie doppelt anwenden: ESRPG schaltet einen Tempo-Effekt sonst wieder aus (docs/reference/esrpg-intern.md §2).
const SET_EFFECT_FN = owner => `(fn SetEffect (Handle bWanted)
  (bind has (AbylitySystemLibrary|StatusEffects|DoesActorHasStatusEffectwithHandle :TargetActor ${owner} :StatusEffectHandle Handle))
  (if (and bWanted (not has))
    (bind pawn (Utilities|Casting|CastToPawn :Object ${owner})
      (:then
        (AbylitySystemLibrary|StatusEffects|ApplyStatusEffecttoActor :TargetActor pawn :StatusEffectHandle Handle :InstigatorPawn pawn))
      (:CastFailed))
    (elif (and has (not bWanted))
      (AbylitySystemLibrary|StatusEffects|RemoveStatusEffectfromActorbyHandle :TargetActor ${owner} :StatusEffectHandle Handle))))`;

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
// Dispatcher anlegen, falls er fehlt. params: [Name, Typ] wie bei ensureVars.
async function ensureDispatcher(bp, have, name, params) {
  if (have.includes(name)) return;
  const g = await call("add_event_dispatcher", { blueprint: { refPath: bp }, name });
  for (const [pn, pt] of params) {
    if (typeof pt === "string") await call("add_function_param", { graph: g, param_name: pn, param_type: pt, input_param: true });
    else await call("add_struct_function_param", { graph: g, param_name: pn, struct_type: pt, input_param: true });
  }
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

const CRAFT = "/Game/Ash/Systems/Crafting";
const PROF = `${CRAFT}/AC_AshProfessions.AC_AshProfessions`;
const MGR_C = "/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent.BP_PlayerManagerComponent_C";
const LISTS = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_CraftingLists.DT_CraftingLists";
const RECIPES = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints.DT_Blueprints";
const TAGTYPE = { refPath: "/Script/GameplayTags.GameplayTag" };

// ---------- 1) AC_AshProfessions: Berufe, Erfahrung, Rezepte lernen ----------
// Bauteil an BP_AshPlayerCharacter, selbst ohne Zustand: Die Erfahrung je Beruf liegt als ESRPG-Spielerwert (PlayerAttributes,
// Kennzeichen Ash.Profession.*) am Controller – dort wird sie an den Spieler übertragen und gespeichert und übersteht den Tod
// (beim Tod entsteht eine neue Figur). Die Stufe ergibt sich aus der Erfahrung und LevelThresholds.
// Rezept-Angaben (gleich lange Listen, gesetzt von Tools/setup_crafting.py aus ash_recipe_info.csv): RecipeNames,
// RecipeProfession, RecipeLevel, RecipeXP, RecipeUnlock, RecipeList1/2 (Listen, in denen das Rezept angeboten wird).
// Lernen = ESRPG AddBlueprintToList_BPI am Controller (je Spieler, übertragen, gespeichert; Versuch Task 1).
{
  const A = { container: "ARRAY", category: "Ash|Tuning" };
  await ensureVars(PROF, [
    ["RecipeNames", "name", A], ["RecipeProfession", "name", A], ["RecipeLevel", "int", A], ["RecipeXP", "float", A],
    ["RecipeUnlock", "name", A], ["RecipeList1", "name", A], ["RecipeList2", "name", A],
    ["ProfessionNames", "name", A], ["ProfessionTags", TAGTYPE, A], ["LevelThresholds", "float", A],
    ["TempLevel", "int"], ["CatchUpTicks", "int"]]);
  await call("compile_blueprint", { blueprint: { refPath: PROF }, warnings_as_errors: false }).catch(e => console.log("ASH-CRAFT Zwischenstand:", String(e).slice(0, 120)));
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const V = n => `(Variables|Default|Get${n})`;
  const GET = (arr, i) => `(Utilities|Array|Get(acopy) ${T(arr)} ${i})`;
  const OWNER = "(Components|GetOwner)";
  const CTRL = "(Pawn|GetController :self pawn)";
  const MGR = `(Utilities|Casting|CastToBP_PlayerManagerComponent :Object (Actor|GetComponentbyClass :self ${CTRL} :ComponentClass "${MGR_C}"))`;
  const HANDLE = (table, row) => `(Utilities|Struct|MakeDataTableRowHandle :DataTable "${table}" :RowName ${row})`;

  await writeFn(PROF, "GetProfessionXP", [["Index", "int"], ["XP", "float", "out"]], `(fn GetProfessionXP (Index)
  ; Erfahrung des Berufs Nr. Index aus den ESRPG-Spielerwerten (0, wenn es noch keinen Wert gibt oder kein Controller da ist –
  ; z. B. die schlafende Figur eines abwesenden Mitspielers: ohne die Prüfung meldete GetComponentByClass „Accessed None“, 09.10.)
  (bind pawn (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (if (not (Utilities|IsValidClass (Utilities|GetClass ${CTRL})))
        (return 0.0))
      (bind mgr ${MGR}
        (:then
          (bind (ok v) (GameLibrary|Attributes|GetAttributeValue :Attributes (Class|BPPlayerManagerComponent|GetPlayerAttributes :self mgr) :Attribute ${GET("ProfessionTags", "Index")}))
          (return v))
        (:CastFailed
          (return 0.0))))
    (:CastFailed
      (return 0.0))))`);

  await writeFn(PROF, "GetLevelForXP", [["XP", "float"], ["Level", "int", "out"]], `(fn GetLevelForXP (XP)
  ; Stufe = Zahl der Schwellen, die erreicht sind (Schwellen 0 / 100 / 300 / 700 / 1500 -> Stufe 1..5)
  (Variables|Default|SetTempLevel 0)
  (for t ${T("LevelThresholds")}
    (if (>= XP t)
      (Variables|Default|SetTempLevel (+ ${V("TempLevel")} 1))))
  (return ${V("TempLevel")}))`);

  await writeFn(PROF, "GetLevel", [["Profession", "name"], ["Level", "int", "out"]], `(fn GetLevel (Profession)
  (bind idx (Utilities|Array|FindItem ${T("ProfessionNames")} Profession))
  (if (>= idx 0)
    (bind xp (CallFunction|GetProfessionXP :Index idx))
    (bind lvl (CallFunction|GetLevelForXP :XP xp))
    (return lvl)
    (else
      (return 0))))`);

  await writeFn(PROF, "GetXP", [["Profession", "name"], ["XP", "float", "out"]], `(fn GetXP (Profession)
  (bind idx (Utilities|Array|FindItem ${T("ProfessionNames")} Profession))
  (if (>= idx 0)
    (bind xp (CallFunction|GetProfessionXP :Index idx))
    (return xp)
    (else
      (return 0.0))))`);

  await writeFn(PROF, "LearnRecipe", [["RecipeName", "name"], ["bOk", "bool", "out"]], `(fn LearnRecipe (RecipeName)
  ; Server: bringt dem Spieler das Rezept für alle Listen bei, in denen es angeboten wird (Figur und/oder Station)
  (bind idx (Utilities|Array|FindItem ${T("RecipeNames")} RecipeName))
  (if (>= idx 0)
    (bind pawn (Utilities|Casting|CastToPawn :Object ${OWNER})
      (:then
        (bind bp ${HANDLE(RECIPES, "RecipeName")})
        (bind l2 ${GET("RecipeList2", "idx")})
        (Interfaces|BPIPlayer|ItemsAndResources|AddBlueprinttoListBPI(Message) :self ${CTRL} :TargetBlueprintList ${HANDLE(LISTS, GET("RecipeList1", "idx"))} :Blueprint bp)
        (if (!= l2 "None")
          (Interfaces|BPIPlayer|ItemsAndResources|AddBlueprinttoListBPI(Message) :self ${CTRL} :TargetBlueprintList ${HANDLE(LISTS, "l2")} :Blueprint bp)
          (return true)
          (else
            (return true))))
      (:CastFailed
        (return false)))
    (else
      (return false))))`);

  await writeFn(PROF, "LearnLevel", [["Profession", "name"], ["Level", "int"]], `(fn LearnLevel (Profession Level)
  ; Server: alle Beruf-Rezepte dieses Berufs mit genau dieser Stufe lernen
  (for n ${T("RecipeNames")}
    (bind i (Utilities|Array|FindItem ${T("RecipeNames")} n))
    (if (and (== ${GET("RecipeProfession", "i")} Profession) (and (== ${GET("RecipeUnlock", "i")} "Beruf") (== ${GET("RecipeLevel", "i")} Level)))
      (bind ok (CallFunction|LearnRecipe :RecipeName n)))))`);

  await writeFn(PROF, "LearnLevels", [["Profession", "name"], ["FromLevel", "int"], ["ToLevel", "int"]], `(fn LearnLevels (Profession FromLevel ToLevel)
  ; Server: alle Beruf-Rezepte der Stufen FromLevel..ToLevel lernen (Lernen ist idempotent). Durchsicht 06.10.: ein Sprung über
  ; mehrere Stufen lernte vorher nur die letzte Stufe
  (for k (range 4)
    (bind lv (+ k 2))
    (if (and (>= lv FromLevel) (<= lv ToLevel))
      (CallFunction|LearnLevel :Profession Profession :Level lv))))`);

  await writeFn(PROF, "CatchUpLearning", [], `(fn CatchUpLearning ()
  ; Server: für jeden Beruf alle Rezepte bis zur erreichten Stufe nachlernen – heilt Spielstände nach Rezept-Änderungen
  ; (ash_recipe_info.csv) und nach dem Laden
  (for p ${T("ProfessionNames")}
    (bind lvl (CallFunction|GetLevel :Profession p))
    (CallFunction|LearnLevels :Profession p :FromLevel 2 :ToLevel lvl)))`);

  await writeFn(PROF, "CatchUpOnce", [], `(fn CatchUpOnce ()
  ; Server, aus WatchStation (alle 0,5 s): 2 s und 10 s nach dem Start der Figur nachlernen (dann sind Controller und geladene
  ; Spielerwerte da)
  (Variables|Default|SetCatchUpTicks (+ ${V("CatchUpTicks")} 1))
  (if (or (== ${V("CatchUpTicks")} 4) (== ${V("CatchUpTicks")} 20))
    (CallFunction|CatchUpLearning)))`);

  await writeFn(PROF, "SetProfessionXP", [["Profession", "name"], ["NewXP", "float"]], `(fn SetProfessionXP (Profession NewXP)
  ; Server: Erfahrung setzen; bei einem Stufenaufstieg die Rezepte der neuen Stufe lernen und melden
  (bind idx (Utilities|Array|FindItem ${T("ProfessionNames")} Profession))
  (if (>= idx 0)
    (bind old (CallFunction|GetProfessionXP :Index idx))
    (bind l0 (CallFunction|GetLevelForXP :XP old))
    (bind l1 (CallFunction|GetLevelForXP :XP NewXP))
    (bind pawn (Utilities|Casting|CastToPawn :Object ${OWNER})
      (:then
        (Interfaces|BPIPlayer|CharacterandAttributes|ChangePlayerAttributeBPI(Message) :self ${CTRL} :AttributeTag ${GET("ProfessionTags", "idx")} :Value NewXP :Operation "NewEnumerator0")
        (if (> l1 l0)
          (bind mgr ${MGR}
            (:then
              (Class|BPPlayerManagerComponent|AddEventMessage(Client) :self mgr
                :Text (Utilities|Text|ToText(String) (Utilities|String|Append (Utilities|String|Append (Utilities|String|ToString(Name) Profession) ": Stufe ") (Utilities|String|ToString(Integer) l1)))
                :TextColor "(R=1.000000,G=0.800000,B=0.200000,A=1.000000)")
              (CallFunction|LearnLevels :Profession Profession :FromLevel (+ l0 1) :ToLevel l1))
            (:CastFailed))))
      (:CastFailed))))`);

  await writeFn(PROF, "DebugSetXPRaw", [["Profession", "name"], ["NewXP", "float"]], `(fn DebugSetXPRaw (Profession NewXP)
  ; nur für die Prüfungen (Server): Erfahrung setzen, ohne zu lernen (wie ein alter Spielstand nach einer Rezept-Änderung)
  (bind idx (Utilities|Array|FindItem ${T("ProfessionNames")} Profession))
  (if (>= idx 0)
    (bind pawn (Utilities|Casting|CastToPawn :Object ${OWNER})
      (:then
        (Interfaces|BPIPlayer|CharacterandAttributes|ChangePlayerAttributeBPI(Message) :self ${CTRL} :AttributeTag ${GET("ProfessionTags", "idx")} :Value NewXP :Operation "NewEnumerator0"))
      (:CastFailed))))`);

  await writeFn(PROF, "AddProfessionXP", [["Profession", "name"], ["Amount", "float"]], `(fn AddProfessionXP (Profession Amount)
  (bind idx (Utilities|Array|FindItem ${T("ProfessionNames")} Profession))
  (if (and (>= idx 0) (Networking|HasAuthority :self ${OWNER}))
    (bind old (CallFunction|GetProfessionXP :Index idx))
    (CallFunction|SetProfessionXP :Profession Profession :NewXP (+ old Amount))))`);

  await writeFn(PROF, "OnCraftDone", [["RecipeID", "name"], ["Amount", "int"]], `(fn OnCraftDone (RecipeID Amount)
  ; Server: ein Auftrag dieses Spielers ist fertig -> Berufs-Erfahrung laut Rezept-Angaben
  (bind idx (Utilities|Array|FindItem ${T("RecipeNames")} RecipeID))
  (if (>= idx 0)
    (CallFunction|AddProfessionXP :Profession ${GET("RecipeProfession", "idx")} :Amount (* ${GET("RecipeXP", "idx")} (Math|Conversions|ToFloat(Integer) Amount)))))`);
  await writeFn(PROF, "DebugCraft", [["RecipeName", "name"], ["Amount", "int"]], `(fn DebugCraft (RecipeName Amount)
  ; nur für die Prüfungen (Server): Auftrag am Herstell-Bauteil der Figur starten, Zutaten aus dem eigenen Inventar – der echte
  ; ESRPG-Weg ab StartCrafting (Warteschlange, Zeit, CompleteCrafting, Ereignis CraftingCompleted)
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
    (:then
      (Crafting|StartCrafting :self (Class|BPCharacterPlayer|GetCraftingComponent :self ch)
        :Blueprint (ItemsLibrary|Utility|Other|GetBlueprintFromHandle :BlueprintHandle ${HANDLE(RECIPES, "RecipeName")})
        :Amount Amount
        :SubContainer (Class|BPCharacterPlayer|GetInventoryContainer :self ch)))
    (:CastFailed)))`);
  await compile(PROF);
}

// ---------- 2) BP_AshPlayerCharacter: Herstellen an der Figur meldet sich beim Beruf ----------
// ESRPG BP_Character_Player.CraftingCompleted ist ein Ereignis (läuft auf dem Server, wenn das Herstell-Bauteil der Figur einen
// Auftrag fertig hat). Die Spielfigur überschreibt es: Ereignis -> eigene Funktion AshCraftingCompleted. Inhalt wie das
// Original (06.10.2026 abgelesen: CompleteCrafting_BPI am Controller), dazu AC_AshProfessions.OnCraftDone.
// Eintrag in docs/esrpg-changes.md. Ändert ESRPG das Original, hier nachziehen. Ereignis-Graphen nie per DSL neu schreiben.
{
  const STR_BLUEPRINT = { refPath: "/Game/EasySurvivalRPG/Blueprints/Structures/Items/STR_Blueprint.STR_Blueprint" };
  await writeFn(PLAYER, "AshCraftingCompleted", [["Blueprint", STR_BLUEPRINT], ["Amount", "int"]], `(fn AshCraftingCompleted (Blueprint Amount)
  (Interfaces|BPIPlayer|ItemsAndResources|CompleteCraftingBPI(Message) :self (Pawn|GetController) :Blueprint Blueprint :Amount Amount)
  (bind (id nm d ic res req t xp tags) (Utilities|Struct|BreakSTRBlueprint Blueprint))
  (Class|ACAshProfessions|OnCraftDone :self (Variables|Default|GetAshProfessions) :RecipeID id :Amount Amount))`);
  await call("compile_blueprint", { blueprint: { refPath: PLAYER }, warnings_as_errors: false });
  const graph = { refPath: `${PLAYER}:EventGraph` };
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
  if (!(await call("find_nodes", { graph, title: "AshCraftingCompleted" })).length) {
    const ev = await call("add_event", { blueprint: { refPath: PLAYER }, event_name: "CraftingCompleted", position: { x: 0, y: 3400 } });
    const fn = await call("create_node", { graph, type_id: "CallFunction|AshCraftingCompleted", pos: { x: 450, y: 3400 } });
    const ei = await info(ev), fi = await info(fn);
    await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
    for (const n of ["Blueprint", "Amount"]) await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, n)), input_pin: pin(fn, "in", idx(fi.input_pins, n)) });
    console.log("ASH-CRAFT Ereignis CraftingCompleted -> AshCraftingCompleted verdrahtet");
  }
  await compile(PLAYER);
}

// ---------- 3) Stations-Aufträge: Erfahrung an den, der den Auftrag gestartet hat ----------
// ESRPG merkt sich in der Warteschlange einer Station keinen Besitzer und gibt Erfahrung nur an Spieler mit offenem Fenster.
// AC_AshCraftTracker hängt sich beim ersten Auftrag zur Laufzeit an die Station (nur Server), führt neben der ESRPG-Warteschlange
// eine Liste der Starter (gleiche Reihenfolge) und prüft alle 0,1 s die vorderste Zeile: Sinkt deren Restmenge oder verschwindet
// sie, ist ein Stück fertig -> Berufs-Erfahrung an den Starter. Aufträge, die die Station selbst beginnt (Ofen, Lagerfeuer:
// Autocrafting), bekommen keinen Starter. Nicht gespeichert: nach Laden gehören offene Aufträge niemandem.
// Einhängepunkt: ESRPG BP_PlayerManagerComponent.StartCrafting_Server / CancelCrafting_Server (Abschnitt 4).
const CRAFT_C = "/Game/EasySurvivalRPG/Blueprints/Components/BP_CraftingComponent.BP_CraftingComponent_C";
const TRACKER = `${CRAFT}/AC_AshCraftTracker.AC_AshCraftTracker`;
const TRACKER_C = `${TRACKER}_C`;
const PROF_C = `${PROF}_C`;
{
  await ensureVars(TRACKER, [
    ["Craft", { class: CRAFT_C }], ["Owners", { class: "/Script/Engine.Controller" }, { container: "ARRAY" }],
    ["LastLen", "int"], ["LastFront", "int"], ["LastRecipe", "name"], ["NoOwner", { class: "/Script/Engine.Controller" }],
    ["LastActive", { class: "/Script/Engine.Controller" }]]);
  await call("compile_blueprint", { blueprint: { refPath: TRACKER }, warnings_as_errors: false }).catch(e => console.log("ASH-CRAFT Zwischenstand:", String(e).slice(0, 120)));
  const V = n => `(Variables|Default|Get${n})`;
  const Q = `(Crafting|GetBlueprintsQueue :self ${V("Craft")})`;

  await writeFn(TRACKER, "Front", [["Amount", "int", "out"], ["Recipe", "name", "out"]], `(fn Front ()
  ; Restmenge und Rezept der vordersten Zeile der Warteschlange (0 / None, wenn leer)
  (bind q ${Q})
  (if (> (Utilities|Array|Length q) 0)
    (bind (bp amt t) (Utilities|Struct|BreakSTRQueueBlueprint (Utilities|Array|Get(acopy) q 0)))
    (bind (id nm d ic res req rt xp tags) (Utilities|Struct|BreakSTRBlueprint bp))
    (return amt id)
    (else
      (return 0 "None"))))`);

  await writeFn(TRACKER, "Remember", [], `(fn Remember ()
  (Variables|Default|SetLastLen (Utilities|Array|Length ${Q}))
  (bind (a r) (CallFunction|Front))
  (Variables|Default|SetLastFront a)
  (Variables|Default|SetLastRecipe r))`);

  await writeFn(TRACKER, "Init", [["NewCraft", { class: CRAFT_C }]], `(fn Init (NewCraft)
  ; vorhandene Zeilen (z. B. nach Laden) gehören niemandem
  (Variables|Default|SetCraft NewCraft)
  (Utilities|Array|Clear ${V("Owners")})
  (for e ${Q}
    (Utilities|Array|Add ${V("Owners")} ${V("NoOwner")}))
  (CallFunction|Remember)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Poll" :Time 0.1 :bLooping true))`);

  await writeFn(TRACKER, "Credit", [["Owner", { class: "/Script/Engine.Controller" }], ["Recipe", "name"], ["Units", "int"]], `(fn Credit (Owner Recipe Units)
  (Utilities|IsValid Owner
    (:"Is Valid"
      (bind ap (Utilities|Casting|CastToAC_AshProfessions :Object (Actor|GetComponentbyClass :self (Pawn|GetControlledPawn :self Owner) :ComponentClass "${PROF_C}"))
        (:then
          (Class|ACAshProfessions|OnCraftDone :self ap :RecipeID Recipe :Amount Units))
        (:CastFailed)))
    (:"Is Not Valid")))`);

  await writeFn(TRACKER, "Poll", [], `(fn Poll ()
  ; alle 0,1 s: vorderste Zeile fertig geworden? Neue Zeilen ohne Starter (Autocrafting: Ofen, Lagerfeuer) gehören dem Spieler,
  ; der die Station zuletzt offen hatte (LastActive, gemeldet von AC_AshProfessions.WatchStation)
  (bind len (Utilities|Array|Length ${Q}))
  (bind (a r) (CallFunction|Front))
  (if (< len ${V("LastLen")})
    (if (> (Utilities|Array|Length ${V("Owners")}) 0)
      (CallFunction|Credit :Owner (Utilities|Array|Get(acopy) ${V("Owners")} 0) :Recipe ${V("LastRecipe")} :Units 1)
      (Utilities|Array|RemoveIndex ${V("Owners")} 0))
    (elif (and (== len ${V("LastLen")}) (and (> len 0) (< a ${V("LastFront")})))
      (if (> (Utilities|Array|Length ${V("Owners")}) 0)
        (CallFunction|Credit :Owner (Utilities|Array|Get(acopy) ${V("Owners")} 0) :Recipe r :Units (- ${V("LastFront")} a)))))
  (while (< (Utilities|Array|Length ${V("Owners")}) len)
    (Utilities|Array|Add ${V("Owners")} ${V("LastActive")}))
  ; Selbstheilung (Durchsicht 06.10.): mehr Starter als Zeilen (z. B. zwei Zeilen in einem Takt fertig) -> vorderste vergessen
  (while (> (Utilities|Array|Length ${V("Owners")}) len)
    (Utilities|Array|RemoveIndex ${V("Owners")} 0))
  (CallFunction|Remember))`);

  await writeFn(TRACKER, "RememberOpener", [["Ctrl", { class: "/Script/Engine.Controller" }]], `(fn RememberOpener (Ctrl)
  (Variables|Default|SetLastActive Ctrl))`);

  await writeFn(TRACKER, "Started", [["Owner", { class: "/Script/Engine.Controller" }], ["LenBefore", "int"]], `(fn Started (Owner LenBefore)
  ; direkt nach ESRPG StartCrafting: ist eine Zeile dazugekommen, gehört sie Owner. Der Abgleich zählt nur diese Zeile dazu – eine
  ; Zeile, die kurz vor dem Klick fertig wurde, sieht Poll so trotzdem noch (Durchsicht 06.10.: vorher ging ihre Erfahrung verloren
  ; und die nächste Zeile wurde dem falschen Spieler gutgeschrieben)
  (bind len (Utilities|Array|Length ${Q}))
  (if (== len (+ LenBefore 1))
    (Utilities|Array|Add ${V("Owners")} Owner)
    (if (== ${V("LastLen")} 0)
      (CallFunction|Remember)
      (else
        (Variables|Default|SetLastLen (+ ${V("LastLen")} 1))))))`);

  await writeFn(TRACKER, "Canceled", [["Index", "int"]], `(fn Canceled (Index)
  ; direkt nach ESRPG CancelCrafting: Starter dieser Zeile vergessen, Abgleich um eine Zeile kürzen (eine kurz vorher fertig
  ; gewordene Zeile bleibt für Poll sichtbar); die vorderste Zeile nur neu merken, wenn sie abgebrochen wurde
  (if (Utilities|Array|IsValidIndex ${V("Owners")} Index)
    (Utilities|Array|RemoveIndex ${V("Owners")} Index))
  (Variables|Default|SetLastLen (Math|Integer|Max(Integer) (- ${V("LastLen")} 1) 0))
  (if (== Index 0)
    (bind (a r) (CallFunction|Front))
    (Variables|Default|SetLastFront a)
    (Variables|Default|SetLastRecipe r)))`);

  await writeFn(TRACKER, "DebugPausePoll", [["bPause", "bool"]], `(fn DebugPausePoll (bPause)
  ; nur für die Prüfungen: Abgleich anhalten / fortsetzen (Rennen „Zeile fertig und neuer Klick vor dem nächsten Abgleich“)
  (if bPause
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "Poll")
    (else
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Poll" :Time 0.1 :bLooping true))))`);
  await compile(TRACKER);
}

{
  const OWNER = "(Components|GetOwner)";
  const TR = craft => `(Utilities|Casting|CastToAC_AshCraftTracker :Object (Actor|GetComponentbyClass :self (Components|GetOwner :self ${craft}) :ComponentClass "${TRACKER_C}"))`;
  await writeFn(PROF, "PreStation", [["Craft", { class: CRAFT_C }], ["LenBefore", "int", "out"]], `(fn PreStation (Craft)
  ; Server, vor ESRPG StartCrafting: gehört Craft zu einer Station (nicht zur Figur), Merkliste anhängen; -1 = keine Station
  (Utilities|IsValid Craft
    (:"Is Valid"
      (bind st (Components|GetOwner :self Craft))
      (bind p (Utilities|Casting|CastToPawn :Object st)
        (:then
          (return -1))
        (:CastFailed
          (bind tr ${TR("Craft")}
            (:then
              (return (Utilities|Array|Length (Crafting|GetBlueprintsQueue :self Craft))))
            (:CastFailed
              (bind nt (Utilities|Casting|CastToAC_AshCraftTracker :Object (Game|AddComponentbyClass :self st :Class "${TRACKER_C}"))
                (:then
                  (Class|ACAshCraftTracker|Init :self nt :NewCraft Craft)
                  (return (Utilities|Array|Length (Crafting|GetBlueprintsQueue :self Craft))))
                (:CastFailed
                  (return -1))))))))
    (:"Is Not Valid"
      (return -1))))`);

  await writeFn(PROF, "PostStation", [["Craft", { class: CRAFT_C }], ["LenBefore", "int"]], `(fn PostStation (Craft LenBefore)
  (if (>= LenBefore 0)
    (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
      (:then
        (bind tr ${TR("Craft")}
          (:then
            (Class|ACAshCraftTracker|Started :self tr :Owner (Pawn|GetController :self p) :LenBefore LenBefore))
          (:CastFailed)))
      (:CastFailed))))`);

  await writeFn(PROF, "PostCancel", [["Craft", { class: CRAFT_C }], ["Index", "int"]], `(fn PostCancel (Craft Index)
  (Utilities|IsValid Craft
    (:"Is Valid"
      (bind tr ${TR("Craft")}
        (:then
          (Class|ACAshCraftTracker|Canceled :self tr :Index Index))
        (:CastFailed)))
    (:"Is Not Valid")))`);
  const MGR = `(Utilities|Casting|CastToBP_PlayerManagerComponent :Object (Actor|GetComponentbyClass :self (Pawn|GetController :self p) :ComponentClass "${MGR_C}"))`;
  await writeFn(PROF, "DebugStationCraft", [["RecipeName", "name"], ["Amount", "int"]], `(fn DebugStationCraft (RecipeName Amount)
  ; nur für die Prüfungen (Server): wie ein Klick auf „Herstellen“ im offenen Stationsfenster – ESRPG StartCrafting_Server des
  ; Spielers (nimmt dessen CurrentCraftingComponent; die Prüfung setzt sie vorher)
  (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (bind mgr ${MGR}
        (:then
          (Crafting|StartCraftingServer :self mgr
            :Blueprint (ItemsLibrary|Utility|Other|GetBlueprintFromHandle :BlueprintHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${RECIPES}" :RowName RecipeName))
            :Amount Amount))
        (:CastFailed)))
    (:CastFailed)))`);
  await writeFn(PROF, "WatchStation", [], `(fn WatchStation ()
  ; Server, alle 0,5 s: hat dieser Spieler ein Stationsfenster offen, merkt sich die Station ihn (für Autocrafting).
  ; Ohne Controller (tote Figur) nichts tun. Außerdem: Nachlernen kurz nach dem Start (CatchUpOnce).
  (CallFunction|CatchUpOnce)
  (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (bind c (Pawn|GetController :self p))
      (Utilities|IsValid c
        (:"Is Valid"
          (bind mgr (Utilities|Casting|CastToBP_PlayerManagerComponent :Object (Actor|GetComponentbyClass :self c :ComponentClass "${MGR_C}"))
            (:then
              (bind cc (Class|BPPlayerManagerComponent|GetCurrentCraftingComponent :self mgr))
              (bind n (CallFunction|PreStation :Craft cc))
              (if (>= n 0)
                (bind tr ${TR("cc")}
                  (:then
                    (Class|ACAshCraftTracker|RememberOpener :self tr :Ctrl c))
                  (:CastFailed))))
            (:CastFailed)))
        (:"Is Not Valid")))
    (:CastFailed)))`);
  await writeFn(PROF, "DebugAutoStart", [["Craft", { class: CRAFT_C }], ["RecipeName", "name"]], `(fn DebugAutoStart (Craft RecipeName)
  ; nur für die Prüfungen (Server): Auftrag an der Station so starten wie das ESRPG-Autocrafting (ohne StartCrafting_Server),
  ; Zutaten aus dem Inventar dieser Figur
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
    (:then
      (Crafting|StartCrafting :self Craft
        :Blueprint (ItemsLibrary|Utility|Other|GetBlueprintFromHandle :BlueprintHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${RECIPES}" :RowName RecipeName))
        :Amount 1
        :SubContainer (Class|BPCharacterPlayer|GetInventoryContainer :self ch)))
    (:CastFailed)))`);
  await writeFn(PROF, "DebugSetStation", [["Craft", { class: CRAFT_C }]], `(fn DebugSetStation (Craft)
  ; nur für die Prüfungen (Server): Stationsfenster „öffnen“ (Craft) bzw. „schließen“ (leer)
  (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (bind mgr ${MGR}
        (:then
          (Class|BPPlayerManagerComponent|SetCurrentCraftingComponent :self mgr :CurrentCraftingComponent Craft))
        (:CastFailed)))
    (:CastFailed)))`);
  await writeFn(PROF, "DebugStationCancel", [["Index", "int"]], `(fn DebugStationCancel (Index)
  (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (bind mgr ${MGR}
        (:then
          (Crafting|CancelCraftingServer :self mgr :IndexInQueue Index))
        (:CastFailed)))
    (:CastFailed)))`);
  await compile(PROF);
}

// ---------- 3b) Baupläne: Gegenstand Ash_Plan_<Rezept> lehrt beim Benutzen das Rezept (einmal gelernt, immer herstellbar) ----------
// Die Gegenstände legt Tools/ash_tables/apply_plans.py an. Ihre Fähigkeit BP_AshAbility_Plan beendet sich nur (Benutzen gelingt,
// ESRPG verbraucht dann den Gegenstand); gelernt wird in BP_AshPlayerCharacter.ItemUsed_Server über OnPlanUsed (Tools/add_water.mjs
// Abschnitt 4). Kennt der Spieler das Rezept schon: Meldung, der Bauplan bleibt liegen.
{
  const ABILITY = `${CRAFT}/BP_AshAbility_Plan.BP_AshAbility_Plan`;
  const graph = { refPath: `${ABILITY}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(event EventUse
  (Actor|DestroyActor))` });
  await compile(ABILITY);

  const OWNER = "(Components|GetOwner)";
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const GET = (arr, i) => `(Utilities|Array|Get(acopy) ${T(arr)} ${i})`;
  const HANDLE = (table, row) => `(Utilities|Struct|MakeDataTableRowHandle :DataTable "${table}" :RowName ${row})`;
  const MGR = `(Utilities|Casting|CastToBP_PlayerManagerComponent :Object (Actor|GetComponentbyClass :self (Pawn|GetController :self p) :ComponentClass "${MGR_C}"))`;
  await writeFn(PROF, "KnowsRecipe", [["RecipeName", "name"], ["bKnown", "bool", "out"]], `(fn KnowsRecipe (RecipeName)
  ; hat der Spieler das Rezept (für seine erste Liste) schon gelernt? Start-Rezepte gelten als bekannt
  (bind idx (Utilities|Array|FindItem ${T("RecipeNames")} RecipeName))
  (if (>= idx 0)
    (if (== ${GET("RecipeUnlock", "idx")} "Start")
      (return true)
      (else
        (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
          (:then
            (bind mgr ${MGR}
              (:then
                (return (Utilities|Array|ContainsItem (Class|BPPlayerManagerComponent|GetAdditionalBlueprints :self mgr)
                  (Utilities|Struct|MakeSTRAdditionalBlueprint ${HANDLE(LISTS, GET("RecipeList1", "idx"))} ${HANDLE(RECIPES, "RecipeName")}))))
              (:CastFailed
                (return false))))
          (:CastFailed
            (return false)))))
    (else
      (return false))))`);
  await writeFn(PROF, "OnPlanUsed", [["ItemID", "name"], ["bKeep", "bool", "out"]], `(fn OnPlanUsed (ItemID)
  ; Server, aus ItemUsed_Server: Ash_Plan_<Rezept> -> Rezept lernen; schon bekannt -> Meldung und bKeep (nicht verbrauchen)
  (bind s (Utilities|String|ToString(Name) ItemID))
  (if (Utilities|String|StartsWith :SourceString s :InPrefix "Ash_Plan_")
    (bind r (Utilities|String|StringToName (Utilities|String|RightChop :SourceString s :Count 9)))
    (bind known (CallFunction|KnowsRecipe :RecipeName r))
    (if known
      (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
        (:then
          (bind mgr ${MGR}
            (:then
              (Class|BPPlayerManagerComponent|AddEventMessage(Client) :self mgr :Text (Utilities|Text|ToText(String) "Diesen Bauplan kennst du schon.") :TextColor "(R=1.000000,G=0.800000,B=0.200000,A=1.000000)")
              (return true))
            (:CastFailed
              (return true))))
        (:CastFailed
          (return true)))
      (else
        (bind ok (CallFunction|LearnRecipe :RecipeName r))
        (return false)))
    (else
      (return false))))`);
  await compile(PROF);
}

// ---------- 3c) Zutaten gemischt aus Werkbank-Fach und Inventar (S7even 09.10., Abnahme cf9) ----------
// ESRPG BP_CraftingComponent.StartCrafting nimmt alle Zutaten aus dem Fach der Station ODER alle aus dem Inventar, nie gemischt.
// MixIngredients läuft auf dem Server direkt davor (Aufruf in StartCrafting_Server, Abschnitt 4): reicht keiner der beiden allein,
// aber beide zusammen, legt es je Zutat genau die fehlende Menge aus dem Inventar ins Fach – ESRPG findet dann alles im Fach.
// ponytail: ist das Fach voll, fällt der Überschuss neben die Station (TryAddItemsOrDrop) und ESRPG startet nicht – selten, sichtbar.
{
  const OWNER = "(Components|GetOwner)";
  const STR_BLUEPRINT = { refPath: "/Game/EasySurvivalRPG/Blueprints/Structures/Items/STR_Blueprint.STR_Blueprint" };
  await writeFn(PROF, "MixIngredients", [["Craft", { class: CRAFT_C }], ["Blueprint", STR_BLUEPRINT], ["Amount", "int"]], `(fn MixIngredients (Craft Blueprint Amount)
  ; Server, vor ESRPG StartCrafting an einer Station: fehlende Zutaten aus dem Inventar ins Fach legen (siehe Kopf Abschnitt 3c)
  (bind owner (Components|GetOwner :self Craft))
  (if (Utilities|ClassIsChildOf :TestClass (Utilities|GetClass owner) :ParentClass "/Script/Engine.Pawn")
    (return))
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
    (:then
      (bind inv (Class|BPCharacterPlayer|GetInventoryContainer :self ch))
      (bind station (Utilities|Casting|CastToBP_ContainerComponent :Object (Actor|GetComponentbyClass :self owner :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent.BP_ContainerComponent_C"))
        (:then
        (bind (id nm d ic res req rt xp tags) (Utilities|Struct|BreakSTRBlueprint Blueprint))
        (Utilities|Array|Clear (Variables|Default|GetTempCost))
        (for r req
          (bind (h a c du de) (Utilities|Struct|BreakSTRItem r))
          (Utilities|Array|Add (Variables|Default|GetTempCost) (Utilities|Struct|MakeSTRItem h (* a Amount) -1 -1.0 -1.0)))
        (if (or (Container|Items|CheckRequiredItems :self station :RequiredItems (Variables|Default|GetTempCost))
                (Container|Items|CheckRequiredItems :self inv :RequiredItems (Variables|Default|GetTempCost)))
          (return))
        (bind sl (Container|Items|GetItemList :self station))
        (bind il (Container|Items|GetItemList :self inv))
        (for r (Variables|Default|GetTempCost)
          (bind (h2 need c2 du2 de2) (Utilities|Struct|BreakSTRItem r))
          (bind (dt row) (Utilities|Struct|BreakDataTableRowHandle h2))
          (bind (inStation f1) (Utilities|Map|Find sl row))
          (bind (inInv f2) (Utilities|Map|Find il row))
          (bind miss (- need inStation))
          (if (and (> miss 0) (>= inInv miss))
            (bind one (Utilities|Array|MakeArray (Utilities|Struct|MakeSTRItem h2 miss -1 -1.0 -1.0)))
            (Container|Items|RemoveRequiredItems :self inv :RequiredItems one)
            (Container|Items|TryAddItemsorDrop :self station :Items one))))
        (:CastFailed)))
    (:CastFailed)))`);
  await compile(PROF);
}

// ---------- 4) ESRPG BP_PlayerManagerComponent: Starten/Abbrechen an Stationen meldet sich bei AC_AshProfessions ----------
// Eingriff in ESRPG (docs/esrpg-changes.md, Sicherung Ash/Saved/VendorBackup/2026-10-06-crafting). Original (06.10. abgelesen):
//   StartCrafting_Server = (Crafting|StartCrafting (GetCurrentCraftingComponent) Blueprint Amount (GetPlayerInventory))
//   CancelCrafting_Server = (Crafting|CancelCrafting (GetCurrentCraftingComponent) IndexInQueue)
// Ohne AC_AshProfessions an der Figur läuft genau das Original.
{
  const MANAGER = "/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent.BP_PlayerManagerComponent";
  const AP = `(Utilities|Casting|CastToAC_AshProfessions :Object (Actor|GetComponentbyClass :self (Variables|References|GetPlayerCharacter) :ComponentClass "${PROF_C}"))`;
  const START = `(Crafting|StartCrafting :self cc :Blueprint Blueprint :Amount Amount :SubContainer (Variables|References|GetPlayerInventory))`;
  const fns = {
    StartCrafting_Server: `(fn StartCrafting_Server (Blueprint Amount)
  ; Ash Crafting (06.10.): Merkliste der Station führen, damit der Starter die Berufs-Erfahrung bekommt
  (bind cc (Variables|References|GetCurrentCraftingComponent))
  (bind ap ${AP}
    (:then
      (bind n (Class|ACAshProfessions|PreStation :self ap :Craft cc))
      (Class|ACAshProfessions|MixIngredients :self ap :Craft cc :Blueprint Blueprint :Amount Amount)
      ${START}
      (Class|ACAshProfessions|PostStation :self ap :Craft cc :LenBefore n))
    (:CastFailed
      ${START})))`,
    CancelCrafting_Server: `(fn CancelCrafting_Server (IndexInQueue)
  ; Ash Crafting (06.10.): abgebrochene Zeile aus der Merkliste der Station nehmen
  (bind cc (Variables|References|GetCurrentCraftingComponent))
  (Crafting|CancelCrafting :self cc :IndexInQueue IndexInQueue)
  (bind ap ${AP}
    (:then
      (Class|ACAshProfessions|PostCancel :self ap :Craft cc :Index IndexInQueue))
    (:CastFailed)))`,
  };
  for (const [name, code] of Object.entries(fns)) {
    const graph = { refPath: `${MANAGER}:${name}` };
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code });
  }
  await call("compile_blueprint", { blueprint: { refPath: MANAGER }, warnings_as_errors: false });
  for (const name of Object.keys(fns)) console.log(`ASH-CRAFT ${name}:`, await call("read_graph_dsl", { graph: { refPath: `${MANAGER}:${name}` } }));
}

// ---------- 5) Reparieren an der Werkbank (Taste G bei offenem Werkbank-Fenster) ----------
// Server: jeder beschädigte, reparierbare Gegenstand im Werkbank-Behälter, in der Schnellleiste und im Inventar wird voll
// repariert (06.10.: S7even wollte die Keule aus der Hand reparieren). Kosten = Anteil der fehlenden
// Haltbarkeit × RepairShare (0,5) × Zutaten seines Rezepts, aufgerundet, mindestens 1 der ersten Zutat. Material zuerst aus der
// Werkbank, sonst aus dem Inventar (wie ESRPG beim Herstellen: je Behälter alles oder nichts). Meldung je Gegenstand.
// Gegenstand -> Rezept: RepairItemIDs / RepairRecipes (Tools/setup_crafting.py aus DT_Blueprints).
const STR_ITEM = { refPath: "/Game/EasySurvivalRPG/Blueprints/Structures/Items/STR_Item.STR_Item" };
const CONT_C = "/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent.BP_ContainerComponent_C";
{
  const A = { container: "ARRAY", category: "Ash|Tuning" };
  await ensureVars(PROF, [["RepairItemIDs", "name", A], ["RepairRecipes", "name", A], ["RepairShare", "float", { category: "Ash|Tuning" }],
    ["TempCost", STR_ITEM, { container: "ARRAY" }], ["TempFound", "bool"], ["TempBench", { class: "/Script/Engine.Actor" }],
    ["TempText", "string"], ["LastRepairCost", "string"], ["AshRepairPick", "int"]]);
  await call("compile_blueprint", { blueprint: { refPath: PROF }, warnings_as_errors: false }).catch(e => console.log("ASH-CRAFT Zwischenstand:", String(e).slice(0, 120)));
  const OWNER = "(Components|GetOwner)";
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const V = n => `(Variables|Default|Get${n})`;
  const GET = (arr, i) => `(Utilities|Array|Get(acopy) ${T(arr)} ${i})`;
  const HANDLE = (table, row) => `(Utilities|Struct|MakeDataTableRowHandle :DataTable "${table}" :RowName ${row})`;
  const MGR = `(Utilities|Casting|CastToBP_PlayerManagerComponent :Object (Actor|GetComponentbyClass :self (Pawn|GetController :self p) :ComponentClass "${MGR_C}"))`;
  const MSG = text => `(Class|BPPlayerManagerComponent|AddEventMessage(Client) :self mgr :Text ${text} :TextColor "(R=1.000000,G=0.800000,B=0.200000,A=1.000000)")`;
  // Text zusammensetzen: vor + Name + nach (Text-Format-Knoten mit Platzhaltern legt der DSL nicht an)
  const FMT = (pattern, arg) => {
    const [pre, post] = pattern.split("{0}");
    return `(Utilities|Text|ToText(String) (Utilities|String|Append (Utilities|String|Append "${pre}" (Utilities|String|ToString(Text) ${arg})) "${post}"))`;
  };

  await writeFn(PROF, "GetRepairCost", [["ItemID", "name"], ["Fraction", "float"], ["bOk", "bool", "out"]], `(fn GetRepairCost (ItemID Fraction)
  ; füllt TempCost mit den Reparaturkosten; falsch, wenn es zum Gegenstand kein Rezept gibt
  (Utilities|Array|Clear ${V("TempCost")})
  (bind idx (Utilities|Array|FindItem ${T("RepairItemIDs")} ItemID))
  (if (>= idx 0)
    (bind bp (ItemsLibrary|Utility|Other|GetBlueprintFromHandle :BlueprintHandle ${HANDLE(RECIPES, GET("RepairRecipes", "idx"))}))
    (bind (id nm d ic res req rt xp tags) (Utilities|Struct|BreakSTRBlueprint bp))
    (for e req
      (bind (h a c du de) (Utilities|Struct|BreakSTRItem e))
      (bind n (Math|Float|Ceil (* (Math|Conversions|ToFloat(Integer) a) (* ${T("RepairShare")} Fraction))))
      (if (> n 0)
        (Utilities|Array|Add ${V("TempCost")} (Utilities|Struct|MakeSTRItem h n -1 -1 -1))))
    (if (and (== (Utilities|Array|Length ${V("TempCost")}) 0) (> (Utilities|Array|Length req) 0))
      (bind (h0 a0 c0 du0 de0) (Utilities|Struct|BreakSTRItem (Utilities|Array|Get(acopy) req 0)))
      (Utilities|Array|Add ${V("TempCost")} (Utilities|Struct|MakeSTRItem h0 1 -1 -1 -1)))
    (return true)
    (else
      (return false))))`);

  const LOG = text => `(Development|PrintString :InString ${text} :bPrintToScreen false :bPrintToLog true)`;
  await writeFn(PROF, "CostText", [["Text", "string", "out"]], `(fn CostText ()
  ; TempCost als Text „2 Holz, 1 Stein“ (für die Meldung beim Reparieren; Durchsicht 06.10., Spec 4.6 „Kosten werden angezeigt“)
  (Variables|Default|SetTempText "")
  (for e ${V("TempCost")}
    (bind (h a c du de) (Utilities|Struct|BreakSTRItem e))
    (bind part (Utilities|String|Append (Utilities|String|Append (Utilities|String|ToString(Integer) a) " ") (Utilities|String|ToString(Text) (ItemsLibrary|Property|GetItemName :Item (ItemsLibrary|Utility|MakeItems|MakeItembyHandle :ItemHandle h :Amount a :Charges -1 :Durability -1 :Decay -1)))))
    (if (Utilities|String|IsEmpty ${V("TempText")})
      (Variables|Default|SetTempText part)
      (else
        (Variables|Default|SetTempText (Utilities|String|Append (Utilities|String|Append ${V("TempText")} ", ") part)))))
  (return ${V("TempText")}))`);
  await writeFn(PROF, "MissingText", [["Station", { class: CONT_C }], ["Inv", { class: CONT_C }], ["Text", "string", "out"]], `(fn MissingText (Station Inv)
  ; was zu TempCost fehlt, gezählt über Werkbank-Fach und Inventar zusammen, als „1 Leinen, 2 Holz“ (leer = nichts fehlt;
  ; S7even 07.10.: „anzeigen, was zum Reparieren fehlt“) – läuft auf Server und beim Spieler (Kosten-Zeile im Fenster)
  (Variables|Default|SetTempText "")
  (for e ${V("TempCost")}
    (bind (h a c du de) (Utilities|Struct|BreakSTRItem e))
    (bind (dt id) (Utilities|Struct|BreakDataTableRowHandle h))
    (bind have (+ (Utilities|Map|Find (Container|Items|GetItemList :self Station) id) (Utilities|Map|Find (Container|Items|GetItemList :self Inv) id)))
    (if (> a have)
      (bind part (Utilities|String|Append (Utilities|String|Append (Utilities|String|ToString(Integer) (- a have)) " ") (Utilities|String|ToString(Text) (ItemsLibrary|Property|GetItemName :Item (ItemsLibrary|Utility|MakeItems|MakeItembyHandle :ItemHandle h)))))
      (if (Utilities|String|IsEmpty ${V("TempText")})
        (Variables|Default|SetTempText part)
        (else
          (Variables|Default|SetTempText (Utilities|String|Append (Utilities|String|Append ${V("TempText")} ", ") part))))))
  (return ${V("TempText")}))`);
  const PAID = `(Utilities|Text|ToText(String) (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|ToString(Text) name) " repariert (") ${V("LastRepairCost")}) ")."))`;
  await writeFn(PROF, "RepairIn", [["Cont", { class: CONT_C }], ["Station", { class: CONT_C }], ["Inv", { class: CONT_C }]], `(fn RepairIn (Cont Station Inv)
  ; Server: alle beschädigten, reparierbaren Gegenstände in Cont reparieren; Material erst aus Station, sonst aus Inv
  (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (bind mgr ${MGR}
        (:then
          (for i (range 80)
            (bind item (Container|Items|GetItem :self Cont :Slot i))
            (bind dur (ItemsLibrary|Property|GetItemDurability :Item item))
            (bind mx (ItemsLibrary|Property|GetItemMaxDurability :Item item))
            (if (and (or (== ${V("AshRepairPick")} 0) (== i (- ${V("AshRepairPick")} 1))) (and (ItemsLibrary|State|ItemIsValid item) (and (ItemsLibrary|State|ItemIsRepairable :Item item) (and (> mx 0.0) (< dur mx)))))
              (Variables|Default|SetTempFound true)
              (bind name (ItemsLibrary|Property|GetItemName :Item item))
              (bind ok (CallFunction|GetRepairCost :ItemID (ItemsLibrary|Property|GetItemID item) :Fraction (- 1.0 (/ dur mx))))
              ${LOG(`(Utilities|String|Append "ASH-REPAIR Gegenstand " (Utilities|String|ToString(Name) (ItemsLibrary|Property|GetItemID item)))`)}
              (if (and ok (Container|Items|CheckRequiredItems :self Station :RequiredItems ${V("TempCost")}))
                (bind cost1 (CallFunction|CostText))
                (Variables|Default|SetLastRepairCost cost1)
                (Container|Items|RemoveRequiredItems :self Station :RequiredItems ${V("TempCost")})
                (Container|Items|ChangeItemDurability :self Cont :Slot i :Value (- mx dur))
                ${LOG(`(Utilities|String|Append "ASH-REPAIR Kosten: " ${V("LastRepairCost")})`)}
                ${MSG(PAID)}
                (elif (and ok (Container|Items|CheckRequiredItems :self Inv :RequiredItems ${V("TempCost")}))
                  (bind cost2 (CallFunction|CostText))
                  (Variables|Default|SetLastRepairCost cost2)
                  (Container|Items|RemoveRequiredItems :self Inv :RequiredItems ${V("TempCost")})
                  (Container|Items|ChangeItemDurability :self Cont :Slot i :Value (- mx dur))
                  ${LOG(`(Utilities|String|Append "ASH-REPAIR Kosten: " ${V("LastRepairCost")})`)}
                  ${MSG(PAID)}
                  (else
                    (if ok
                      (bind miss (CallFunction|MissingText :Station Station :Inv Inv))
                      (if (Utilities|String|IsEmpty miss)
                        ${MSG(FMT("Für {0} fehlt Material: alles zusammen in die Werkbank oder ins Inventar legen.", "name"))}
                        (else
                          ${MSG(`(Utilities|Text|ToText(String) (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append "Für " (Utilities|String|ToString(Text) name)) " fehlt: ") miss))`)}))
                      (else
                        ${MSG(FMT("{0} lässt sich hier nicht reparieren.", "name"))}))))))))
        (:CastFailed)))
    (:CastFailed)))`);

  await writeFn(PROF, "RepairNothingNote", [], `(fn RepairNothingNote ()
  (if (not ${V("TempFound")})
    (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
      (:then
        (bind mgr ${MGR}
          (:then
            (if (> ${V("AshRepairPick")} 0)
              ${MSG(`(Utilities|Text|ToText(String) "Der gewählte Gegenstand ist nicht beschädigt.")`)}
              (else
                ${MSG(`(Utilities|Text|ToText(String) "Nichts Beschädigtes im Werkbank-Fach. Leg es hinein und klicke dann auf „Alle reparieren“.")`)})))
          (:CastFailed)))
      (:CastFailed))))`);

  await writeFn(PROF, "RepairAtStation", [], `(fn RepairAtStation ()
  ; Server: an der offenen Werkbank alles Beschädigte im Werkbank-Fach reparieren (06.10. nachts, S7even: „man muss es in die Werkbank
  ; legen“ – Inventar und Schnellleiste nicht mehr); Material erst aus der Werkbank, sonst aus dem Inventar
  (Variables|Default|SetTempFound false)
  ${LOG(`"ASH-REPAIR Server: Reparieren angefragt"`)}
  (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (bind mgr ${MGR}
        (:then
          (bind cc (Class|BPPlayerManagerComponent|GetCurrentCraftingComponent :self mgr))
          (Utilities|IsValid cc
            (:"Is Valid"
              (bind (lt lrow) (Utilities|Struct|BreakDataTableRowHandle (Class|BPCraftingComponent|GetCraftingListHandle :self cc)))
              (if (== lrow "Workbench")
                (bind cont (Utilities|Casting|CastToBP_ContainerComponent :Object (Actor|GetComponentbyClass :self (Components|GetOwner :self cc) :ComponentClass "${CONT_C}"))
                  (:then
                    (bind ch (Utilities|Casting|CastToBP_Character_Player :Object p)
                      (:then
                        (bind inv (Class|BPCharacterPlayer|GetInventoryContainer :self ch))
                        (CallFunction|RepairIn :Cont cont :Station cont :Inv inv)
                        (CallFunction|RepairNothingNote))
                      (:CastFailed)))
                  (:CastFailed))
                (else
                  ${MSG(`(Utilities|Text|ToText(String) "Reparieren geht nur an der Werkbank.")`)})))
            (:"Is Not Valid"
              ${MSG(`(Utilities|Text|ToText(String) "Öffne eine Werkbank (E) und klicke dort auf „Reparieren“.")`)})))
        (:CastFailed)))
    (:CastFailed)))`);

  // Ereignis-Graph: nur beim ersten Mal schreiben – das Server-Kennzeichen von ServerRepair setzt Tools/ash_rpc.mjs über die
  // Editor-Oberfläche und ginge beim Neuschreiben verloren
  const graph = { refPath: `${PROF}:EventGraph` };
  if (!(await call("find_nodes", { graph, title: "ServerRepair" })).length) {
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("add_event", { blueprint: { refPath: PROF }, event_name: "ServerRepair", position: { x: 0, y: 400 } });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  ; Bauteil repliziert (Server-Befehl ServerRepair); der Server beobachtet offene Stationsfenster
  (Components|SetIsReplicated :ShouldReplicate true)
  (if (Networking|HasAuthority :self ${OWNER})
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "WatchStation" :Time 0.5 :bLooping true)))

(event Custom|ServerRepair
  (CallFunction|RepairAtStation))` });
    console.log("ASH-CRAFT Ereignis-Graph AC_AshProfessions neu – jetzt: node Tools/ash_rpc.mjs /Game/Ash/Systems/Crafting/AC_AshProfessions ServerRepair");
  }
  await writeFn(PROF, "RequestRepair", [], `(fn RequestRepair ()
  ; vom Spieler (Knopf „Reparieren“ im Werkbank-Fach, ohne offenes Fenster auch Taste G): Server-Befehl ServerRepair
  ${LOG(`"ASH-REPAIR Anfrage an den Server"`)}
  (CallFunction|ServerRepair))`);

  // Einzeln reparieren (S7even 07.10.: „Auswählen + Knopf“): Server-Befehle ohne Angaben (DSL kann keine anlegen) -> der
  // Platz geht als Zähler hinüber: ServerRepairSelReset (Platz 0), ServerRepairSelInc je weiterem Platz, ServerRepairSelected
  // repariert nur diesen Platz. Zuverlässige Server-Befehle desselben Bauteils kommen in Reihenfolge an.
  await writeFn(PROF, "RepairSelReset", [], `(fn RepairSelReset ()
  (Variables|Default|SetAshRepairPick 1))`);
  await writeFn(PROF, "RepairSelInc", [], `(fn RepairSelInc ()
  (Variables|Default|SetAshRepairPick (+ ${V("AshRepairPick")} 1)))`);
  await writeFn(PROF, "RepairSelectedAtStation", [], `(fn RepairSelectedAtStation ()
  ; Server: nur den übertragenen Platz reparieren, danach wieder „alle“
  (CallFunction|RepairAtStation)
  (Variables|Default|SetAshRepairPick 0))`);
  for (const [ev, fn] of [["ServerRepairSelReset", "RepairSelReset"], ["ServerRepairSelInc", "RepairSelInc"], ["ServerRepairSelected", "RepairSelectedAtStation"]]) {
    if ((await call("find_nodes", { graph, title: ev })).length) continue;
    const e = await call("add_event", { blueprint: { refPath: PROF }, event_name: ev, position: { x: 0, y: 900 + 200 * ["ServerRepairSelReset", "ServerRepairSelInc", "ServerRepairSelected"].indexOf(ev) } });
    const evNode = (await call("find_nodes", { graph, title: ev }))[0] ?? e;
    const fnNode = await call("create_node", { graph, type_id: `CallFunction|${fn}`, pos: { x: 400, y: 900 + 200 * ["ServerRepairSelReset", "ServerRepairSelInc", "ServerRepairSelected"].indexOf(ev) } });
    const pinOf = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
    const ei = (await call("get_node_infos", { nodes: [evNode] }))[0], fi = (await call("get_node_infos", { nodes: [fnNode] }))[0];
    await call("connect_pins", { output_pin: pinOf(evNode, "out", ei.output_pins.findIndex(x => x.name === "then")), input_pin: pinOf(fnNode, "in", fi.input_pins.findIndex(x => x.name === "execute")) });
    console.log(`ASH-CRAFT Ereignis ${ev} -> ${fn} neu – jetzt: node Tools/ash_rpc.mjs /Game/Ash/Systems/Crafting/AC_AshProfessions ${ev}`);
  }
  await writeFn(PROF, "RequestRepairSlot", [["Slot", "int"]], `(fn RequestRepairSlot (Slot)
  ; vom Spieler (Knopf „Reparieren“ mit gewähltem Platz im Werkbank-Fach)
  ${LOG(`(Utilities|String|Append "ASH-REPAIR Anfrage Platz " (Utilities|String|ToString(Integer) Slot))`)}
  (CallFunction|ServerRepairSelReset)
  (for i (range Slot)
    (CallFunction|ServerRepairSelInc))
  (CallFunction|ServerRepairSelected))`);

  await writeFn(PROF, "DebugGiveToStation", [["Craft", { class: CRAFT_C }], ["ItemID", "name"], ["Amount", "int"], ["Durability", "float"]], `(fn DebugGiveToStation (Craft ItemID Amount Durability)
  ; nur für die Prüfungen (Server): Gegenstand in den Behälter der Station legen (Durability < 0 = Standard)
  (bind cont (Utilities|Casting|CastToBP_ContainerComponent :Object (Actor|GetComponentbyClass :self (Components|GetOwner :self Craft) :ComponentClass "${CONT_C}"))
    (:then
      (Container|Items|TryAddItemsorDrop :self cont :Items (Utilities|Array|MakeArray (Utilities|Struct|MakeSTRItem (ItemsLibrary|Utility|Transformations|ItemIDToHandle :ItemID ItemID) Amount -1 Durability -1))))
    (:CastFailed)))`);

  await writeFn(PROF, "DebugGiveDamaged", [["ItemID", "name"], ["Durability", "float"]], `(fn DebugGiveDamaged (ItemID Durability)
  ; nur für die Prüfungen (Server): beschädigten Gegenstand ins Inventar der Figur
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
    (:then
      (Container|Items|TryAddItemsorDrop :self (Class|BPCharacterPlayer|GetInventoryContainer :self ch) :Items (Utilities|Array|MakeArray (Utilities|Struct|MakeSTRItem (ItemsLibrary|Utility|Transformations|ItemIDToHandle :ItemID ItemID) 1 -1 Durability -1))))
    (:CastFailed)))`);
  await writeFn(PROF, "DebugInvDurability", [["ItemID", "name"], ["Durability", "float", "out"]], `(fn DebugInvDurability (ItemID)
  ; nur für die Prüfungen: Haltbarkeit des ersten passenden Gegenstands im Inventar (-1 = keiner)
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
    (:then
      (bind inv (Class|BPCharacterPlayer|GetInventoryContainer :self ch))
      (for i (range 80)
        (bind item (Container|Items|GetItem :self inv :Slot i))
        (if (and (ItemsLibrary|State|ItemIsValid item) (== (ItemsLibrary|Property|GetItemID item) ItemID))
          (return (ItemsLibrary|Property|GetItemDurability :Item item))))
      (return -1.0))
    (:CastFailed
      (return -1.0))))`);
  await writeFn(PROF, "DebugStationCount", [["Craft", { class: CRAFT_C }], ["ItemID", "name"], ["Count", "int", "out"], ["Durability", "float", "out"]], `(fn DebugStationCount (Craft ItemID)
  ; nur für die Prüfungen: Anzahl eines Gegenstands im Behälter der Station und Haltbarkeit des ersten
  (Variables|Default|SetTempLevel 0)
  (bind cont (Utilities|Casting|CastToBP_ContainerComponent :Object (Actor|GetComponentbyClass :self (Components|GetOwner :self Craft) :ComponentClass "${CONT_C}"))
    (:then
      (for i (range 80)
        (bind item (Container|Items|GetItem :self cont :Slot i))
        (if (and (ItemsLibrary|State|ItemIsValid item) (== (ItemsLibrary|Property|GetItemID item) ItemID))
          (Variables|Default|SetTempLevel (+ ${V("TempLevel")} (ItemsLibrary|Property|GetItemAmount item)))))
      (for j (range 80)
        (bind it2 (Container|Items|GetItem :self cont :Slot j))
        (if (and (ItemsLibrary|State|ItemIsValid it2) (== (ItemsLibrary|Property|GetItemID it2) ItemID))
          (return ${V("TempLevel")} (ItemsLibrary|Property|GetItemDurability :Item it2))))
      (return ${V("TempLevel")} -1.0))
    (:CastFailed
      (return 0 -1.0))))`);

  await writeFn(PROF, "DebugQueueOpenBench", [["Bench", { class: "/Script/Engine.Actor" }]], `(fn DebugQueueOpenBench (Bench)
  ; nur für die Prüfungen (Server): Werkbank gleich über den echten Weg öffnen (Server-Befehle aus Python kommen sonst nicht an)
  (Variables|Default|SetTempBench Bench)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "DebugOpenBench" :Time 0.05 :bLooping false))`);
  await writeFn(PROF, "DebugOpenBench", [], `(fn DebugOpenBench ()
  ; wie die Taste E an der Werkbank: ESRPG TryInteract_BPI -> OpenCraftingPlace_BPI -> Fenster beim Spieler
  (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (bind pc (Utilities|Casting|CastToPlayerController :Object (Pawn|GetController :self p))
        (:then
          (Interfaces|BPIInteractionObject|TryInteractBPI(Message) :self ${V("TempBench")} :Release true :PlayerController pc))
        (:CastFailed)))
    (:CastFailed)))`);
  await compile(PROF);

  // Spielfigur: Taste G -> AshRepairPressed -> RequestRepair
  await writeFn(PLAYER, "AshRepairPressed", [], `(fn AshRepairPressed ()
  (Class|ACAshProfessions|RequestRepair :self (Variables|Default|GetAshProfessions)))`);
  await call("compile_blueprint", { blueprint: { refPath: PLAYER }, warnings_as_errors: false });
  const pg = { refPath: `${PLAYER}:EventGraph` };
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
  if (!(await call("find_nodes", { graph: pg, title: "AshRepairPressed" })).length) {
    const key = await call("create_node", { graph: pg, type_id: "Input|KeyboardEvents|G", pos: { x: 0, y: 3800 } });
    const fn = await call("create_node", { graph: pg, type_id: "CallFunction|AshRepairPressed", pos: { x: 400, y: 3800 } });
    const ki = await info(key), fi = await info(fn);
    await call("connect_pins", { output_pin: pin(key, "out", idx(ki.output_pins, "Pressed")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
    console.log("ASH-CRAFT Taste G -> AshRepairPressed verdrahtet");
  }
  await compile(PLAYER);
}

// ---------- 6) Werkbank-Fach mit Knopf „Reparieren“ ----------
// Fenster-Bauteil /Game/Ash/UI/WBP_AshWorkbenchContainer = Kopie von ESRPG UI_LootContainer (legt Tools/setup_crafting.py an
// und trägt es bei BP_Building_Workbench als ContainerWidgetClass ein). Hier: Knopf neben „Take all“, Titel, Klick-Logik.
// Bei offenem ESRPG-Fenster erreichen Tasten die Figur nicht (OpenHUD_Client schaltet die Eingabe ab) – deshalb ein Knopf.
{
  const W = "/Game/Ash/UI/WBP_AshWorkbenchContainer.WBP_AshWorkbenchContainer";
  const LOG = text => `(Development|PrintString :InString ${text} :bPrintToScreen false :bPrintToLog true)`;
  const UMG = "UMGToolSet.UMGToolSet", OT = "editor_toolset.toolsets.object.ObjectTools";
  const wb = { refPath: W };
  const wref = n => ({ refPath: `${W}:WidgetTree.${n}` });
  const setp = (n, v) => call("set_properties", { instance: wref(n), values: JSON.stringify(v) }, OT);
  const names = (await call("GetWidgetDescription", { widgetBlueprint: wb, maxDepth: 12 }, UMG)).widgets.map(w => w.widgetName);
  if (!names.includes("BtnRepair")) {
    const row = names.includes("ButtonRow") ? null : (await call("WrapWidgets", { widgetBlueprint: wb, widgets: [wref("SizeBox_2")], wrapperClass: { refPath: "/Script/UMG.HorizontalBox" } }, UMG))[0];
    if (row) await call("RenameWidget", { widgetBlueprint: wb, widget: row.widget, newDisplayName: "ButtonRow" }, UMG);
    await call("AddWidget", { widgetBlueprint: wb, widgetClass: { refPath: "/Script/UMG.SizeBox" }, widgetDisplayName: "SizeBox_Repair", parentWidget: wref("ButtonRow"), childIndex: 0 }, UMG);
    await call("AddWidget", { widgetBlueprint: wb, widgetClass: { refPath: "/Game/EasySurvivalRPG/Blueprints/UserInterface/Elements/UI_Button.UI_Button_C" }, widgetDisplayName: "BtnRepair", parentWidget: wref("SizeBox_Repair") }, UMG);
    console.log("ASH-CRAFT Knopf BtnRepair im Werkbank-Fach angelegt");
  }
  // 07.10. (S7even „Auswählen + Knopf“): zweiter Knopf „Alle reparieren“ und eine Zeile mit Auswahl und Kosten über den Knöpfen
  if (!names.includes("BtnRepairAll")) {
    await call("AddWidget", { widgetBlueprint: wb, widgetClass: { refPath: "/Script/UMG.SizeBox" }, widgetDisplayName: "SizeBox_RepairAll", parentWidget: wref("ButtonRow"), childIndex: 1 }, UMG);
    await call("AddWidget", { widgetBlueprint: wb, widgetClass: { refPath: "/Game/EasySurvivalRPG/Blueprints/UserInterface/Elements/UI_Button.UI_Button_C" }, widgetDisplayName: "BtnRepairAll", parentWidget: wref("SizeBox_RepairAll") }, UMG);
    console.log("ASH-CRAFT Knopf BtnRepairAll angelegt");
  }
  if (!names.includes("RepairInfo")) {
    const kids = (await call("GetWidgetDescription", { widgetBlueprint: wb, startWidget: wref("VerticalBox_0"), maxDepth: 1 }, UMG)).widgets.filter(w => w.widgetName !== "VerticalBox_0").map(w => w.widgetName);
    await call("AddWidget", { widgetBlueprint: wb, widgetClass: { refPath: "/Script/UMG.TextBlock" }, widgetDisplayName: "RepairInfo", parentWidget: wref("VerticalBox_0"), childIndex: kids.indexOf("ButtonRow") }, UMG);
    console.log("ASH-CRAFT Zeile RepairInfo angelegt");
  }
  // Aussehen wie „Take all“ (Schrift 24, Breite 200), Abstand 20 dazwischen, Titel WERKBANK
  const font = (await call("get_properties", { instance: wref("BtnTakeAll"), properties: ["textFont"] }, OT));
  await setp("BtnRepair", { text: "Reparieren", textFont: JSON.parse(font).textFont,
    toolTipText: "Beschädigte Sachen im Werkbank-Fach reparieren (kostet die Hälfte des fehlenden Materials, erst aus der Werkbank, sonst aus dem Inventar)" });
  await setp("SizeBox_Repair", { widthOverride: 200, bOverride_WidthOverride: true });
  await setp("BtnRepair", { text: "Reparieren", toolTipText: "Den gewählten Gegenstand reparieren: erst im Fach anklicken (Rahmen), die Kosten stehen darüber" });
  await setp("BtnRepairAll", { text: "Alle reparieren", textFont: JSON.parse(font).textFont,
    toolTipText: "Alles Beschädigte im Werkbank-Fach reparieren (kostet die Hälfte des fehlenden Materials, erst aus der Werkbank, sonst aus dem Inventar)" });
  await setp("SizeBox_RepairAll", { widthOverride: 240, bOverride_WidthOverride: true });
  await setp("RepairInfo", { text: "Gegenstand im Fach anklicken, um ihn einzeln zu reparieren.", justification: "ETextJustify::Center", autoWrapText: true });
  for (const n of ["RepairInfo", "BtnRepairAll"]) await call("ToggleWidgetAsVariable", { widgetBlueprint: wb, widget: wref(n), bIsVariable: true }, UMG);
  const slots = (await call("GetWidgetDescription", { widgetBlueprint: wb, startWidget: wref("ButtonRow"), maxDepth: 1 }, UMG)).widgets.filter(w => w.widgetName !== "ButtonRow");
  for (const s of slots)
    await call("set_properties", { instance: s.slot, values: JSON.stringify({ padding: { left: 0, top: 0, right: s.widgetName === "SizeBox_2" ? 0 : 20, bottom: 0 }, horizontalAlignment: "HAlign_Center", verticalAlignment: "VAlign_Center" }) }, OT);
  await setp("TextBlock_0", { text: "WERKBANK" });
  await call("CompileWidgetBlueprint", { widgetBlueprint: wb }, UMG);

  const AP = `(Utilities|Casting|CastToAC_AshProfessions :Object (Actor|GetComponentbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass "${PROF_C}"))`;
  const INFO = t => `(Widget|SetText(Text) :self (Variables|WBP_AshWorkbenchContainer|GetRepairInfo) :InText (Utilities|Text|ToText(String) ${t}))`;
  const PICK = "(Variables|Default|GetAshSelPlus1)";   // gewählter Platz + 1 (0 = keiner)
  await ensureVars(W, [["AshSelPlus1", "int"], ["AshMissing", "string"]]);
  await writeFn(W, "AshCalcMissing", [["AP", { class: PROF_C }]], `(fn AshCalcMissing (AP)
  ; AshMissing = was zu den eben berechneten Kosten (AP.TempCost) in Werkbank-Fach und Inventar zusammen fehlt
  (Variables|Default|SetAshMissing "")
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object (Player|GetOwningPlayerPawn))
    (:then
      (Variables|Default|SetAshMissing (Class|ACAshProfessions|MissingText :self AP :Station (Variables|State|GetContainerComponent) :Inv (Class|BPCharacterPlayer|GetInventoryContainer :self ch))))
    (:CastFailed)))`);
  await writeFn(W, "AshUpdateRepairInfo", [], `(fn AshUpdateRepairInfo ()
  ; Zeile über den Knöpfen: gewählter Gegenstand und was das Reparieren kostet (gleiche Rechnung wie auf dem Server)
  (if (== ${PICK} 0)
    ${INFO('"Gegenstand im Fach anklicken, um ihn einzeln zu reparieren."')}
    (else
      (bind item (Container|Items|GetItem :self (Variables|State|GetContainerComponent) :Slot (- ${PICK} 1)))
      (bind dur (ItemsLibrary|Property|GetItemDurability :Item item))
      (bind mx (ItemsLibrary|Property|GetItemMaxDurability :Item item))
      (bind name (Utilities|String|ToString(Text) (ItemsLibrary|Property|GetItemName :Item item)))
      (if (not (ItemsLibrary|State|ItemIsValid item))
        ${INFO('"Gegenstand im Fach anklicken, um ihn einzeln zu reparieren."')}
        (elif (or (not (ItemsLibrary|State|ItemIsRepairable :Item item)) (or (<= mx 0.0) (>= dur mx)))
          ${INFO('(Utilities|String|Append name " ist nicht beschädigt.")')}
          (else
            (bind ap ${AP}
              (:then
                (bind ok (Class|ACAshProfessions|GetRepairCost :self ap :ItemID (ItemsLibrary|Property|GetItemID item) :Fraction (- 1.0 (/ dur mx))))
                (bind cost (Class|ACAshProfessions|CostText :self ap))
                (CallFunction|AshCalcMissing :AP ap)
                (if (and ok (Utilities|String|IsEmpty (Variables|Default|GetAshMissing)))
                  ${INFO('(Utilities|String|Append (Utilities|String|Append name " reparieren: ") cost)')}
                  (elif ok
                    ${INFO('(Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append name " reparieren: ") cost) "  –  fehlt: ") (Variables|Default|GetAshMissing))')}
                  (else
                    ${INFO('(Utilities|String|Append name " lässt sich hier nicht reparieren.")')}))))
              (:CastFailed))))))))`);
  await writeFn(W, "AshSelectSlot", [["Slot", "int"]], `(fn AshSelectSlot (Slot)
  ; Platz wählen: Rahmen nur an diesem Platz, Kosten-Zeile auffrischen
  (Variables|Default|SetAshSelPlus1 (+ Slot 1))
  (for s (Class|UIItemSlotsBox|GetItemSlots :self (Variables|WBP_AshWorkbenchContainer|GetItemSlotsBox))
    (Slot|SetSelected :self s :Selected (== (Class|UIItemSlot|GetSlotNumber :self s) Slot)))
  (CallFunction|AshUpdateRepairInfo))`);
  await writeFn(W, "OnPreviewMouseButtonDown", [], `(fn OnPreviewMouseButtonDown (MyGeometry MouseEvent)
  ; Linksklick ins Fach wählt den Platz unter der Maus; der Klick geht trotzdem an den Platz weiter (Ziehen bleibt möglich)
  (if (Input|PointerEvent|IsMouseButtonDown MouseEvent "LeftMouseButton")
    (for s (Class|UIItemSlotsBox|GetItemSlots :self (Variables|WBP_AshWorkbenchContainer|GetItemSlotsBox))
      (if (Widget|IsHovered :self s)
        (CallFunction|AshSelectSlot :Slot (Class|UIItemSlot|GetSlotNumber :self s)))))
  (return (Widget|EventReply|Unhandled)))`);
  await writeFn(W, "AshRepairClicked", [], `(fn AshRepairClicked ()
  ; Knopf „Reparieren“ (läuft beim Spieler): nur den gewählten Platz (RequestRepairSlot -> ServerRepairSel*)
  ${LOG(`"ASH-REPAIR Knopf Reparieren geklickt"`)}
  (if (== ${PICK} 0)
    ${INFO('"Erst einen Gegenstand im Fach anklicken, dann auf Reparieren."')}
    (else
      (bind ap ${AP}
        (:then
          (Class|ACAshProfessions|RequestRepairSlot :self ap :Slot (- ${PICK} 1))
          (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshUpdateRepairInfo" :Time 0.5 :bLooping false))
        (:CastFailed
          ${LOG(`"ASH-REPAIR Knopf: keine AC_AshProfessions an der eigenen Figur"`)})))))`);
  await writeFn(W, "AshRepairAllClicked", [], `(fn AshRepairAllClicked ()
  ; Knopf „Alle reparieren“: alles Beschädigte im Fach (ServerRepair -> RepairAtStation)
  ${LOG(`"ASH-REPAIR Knopf Alle reparieren geklickt"`)}
  (bind ap ${AP}
    (:then
      (Class|ACAshProfessions|RequestRepair :self ap)
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshUpdateRepairInfo" :Time 0.5 :bLooping false))
    (:CastFailed
      ${LOG(`"ASH-REPAIR Knopf: keine AC_AshProfessions an der eigenen Figur"`)})))`);
  await writeFn(W, "DebugQueueRepairClick", [], `(fn DebugQueueRepairClick ()
  ; nur für die Prüfungen: Klick auf „Alle reparieren“ über einen Zeitgeber auslösen (Server-Befehle aus Python kommen sonst nicht an)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshRepairAllClicked" :Time 0.05 :bLooping false))`);
  await writeFn(W, "DebugQueueRepairOneClick", [], `(fn DebugQueueRepairOneClick ()
  ; nur für die Prüfungen: Klick auf „Reparieren“ (gewählter Platz) über einen Zeitgeber
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshRepairClicked" :Time 0.05 :bLooping false))`);
  const eg = { refPath: `${W}:EventGraph` };
  if (!(await call("find_nodes", { graph: eg, title: "AshRepairClicked" })).length) {
    const ev = await call("BindToEventProperty", { widgetBlueprint: wb, eventName: "OnClicked", propertyName: "BtnRepair", propertyClass: { refPath: "/Game/EasySurvivalRPG/Blueprints/UserInterface/Elements/UI_Button.UI_Button_C" } }, UMG);
    const evNode = (await call("find_nodes", { graph: eg, title: "BtnRepair" }))[0] ?? ev;
    const fn = await call("create_node", { graph: eg, type_id: "CallFunction|AshRepairClicked", pos: { x: 500, y: 300 } });
    const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
    const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
    const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
    const ei = await info(evNode), fi = await info(fn);
    await call("connect_pins", { output_pin: pin(evNode, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
    console.log("ASH-CRAFT OnClicked(BtnRepair) -> AshRepairClicked verdrahtet");
  }
  if (!(await call("find_nodes", { graph: eg, title: "AshRepairAllClicked" })).length) {
    const ev = await call("BindToEventProperty", { widgetBlueprint: wb, eventName: "OnClicked", propertyName: "BtnRepairAll", propertyClass: { refPath: "/Game/EasySurvivalRPG/Blueprints/UserInterface/Elements/UI_Button.UI_Button_C" } }, UMG);
    const evNode = (await call("find_nodes", { graph: eg, title: "BtnRepairAll" }))[0] ?? ev;
    const fn = await call("create_node", { graph: eg, type_id: "CallFunction|AshRepairAllClicked", pos: { x: 500, y: 600 } });
    const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
    const ei = (await call("get_node_infos", { nodes: [evNode] }))[0], fi = (await call("get_node_infos", { nodes: [fn] }))[0];
    await call("connect_pins", { output_pin: pin(evNode, "out", ei.output_pins.findIndex(p => p.name === "then")), input_pin: pin(fn, "in", fi.input_pins.findIndex(p => p.name === "execute")) });
    console.log("ASH-CRAFT OnClicked(BtnRepairAll) -> AshRepairAllClicked verdrahtet");
  }
  await call("CompileWidgetBlueprint", { widgetBlueprint: wb }, UMG);
  console.log(await call("read_graph_dsl", { graph: eg }));
}

// ---------- 7) Berufs-Übersicht (Task 11) ----------
// Fenster /Game/Ash/UI/WBP_AshProfessions (Aufbau: Tools/setup_crafting.py legt es an, Abschnitt 7 baut Elemente und Logik):
// rechts in der Bildmitte, Titel BERUFE, je Beruf Name, „Stufe N · XP / nächste Schwelle“ und ein Balken. Taste B an der Figur
// öffnet und schließt es (nur beim steuernden Spieler; ohne Maus, das Spiel läuft weiter). Werte kommen aus
// AC_AshProfessions.GetProgress (Erfahrung aus den ESRPG-Spielerwerten am Controller) und werden alle 0,5 s aufgefrischt.
{
  const PW = "/Game/Ash/UI/WBP_AshProfessions.WBP_AshProfessions";
  const PW_C = `${PW}_C`;
  const UMG = "UMGToolSet.UMGToolSet", OT = "editor_toolset.toolsets.object.ObjectTools";
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const GETT = i => `(Utilities|Array|Get(acopy) ${T("LevelThresholds")} ${i})`;
  const S = (a, b) => `(Utilities|String|Append ${a} ${b})`;
  const INT = x => `(Utilities|String|ToString(Integer) ${x})`;

  await writeFn(PROF, "GetProgress", [["Index", "int"], ["Level", "int", "out"], ["Fraction", "float", "out"], ["XP", "float", "out"], ["NextXP", "float", "out"]],
    `(fn GetProgress (Index)
  ; für die Berufs-Übersicht: Stufe, Anteil bis zur nächsten Stufe (0..1), Erfahrung und nächste Schwelle (auf der letzten
  ; Stufe: Anteil 1, NextXP = Erfahrung)
  (bind xp (CallFunction|GetProfessionXP :Index Index))
  (bind lvl (CallFunction|GetLevelForXP :XP xp))
  (if (>= lvl (Utilities|Array|Length ${T("LevelThresholds")}))
    (return lvl 1.0 xp xp)
    (else
      (bind lo ${GETT("(- lvl 1)")})
      (bind hi ${GETT("lvl")})
      (return lvl (Math|Float|Clamp(Float) (/ (- xp lo) (Math|Float|Max(Float) (- hi lo) 1.0)) 0.0 1.0) xp hi))))`);
  await compile(PROF);

  // Fenster-Elemente: Aufbau beim ersten Lauf (wie Werkbank-Knopf), danach nur Logik
  const wb = { refPath: PW };
  const wref = n => ({ refPath: `${PW}:WidgetTree.${n}` });
  const names = (await call("GetWidgetDescription", { widgetBlueprint: wb, maxDepth: 12 }, UMG)).widgets.map(w => w.widgetName);
  if (!names.includes("Bar2")) {
    const add = (cls, name, parent) => call("AddWidget", { widgetBlueprint: wb, widgetClass: { refPath: cls }, widgetDisplayName: name, ...(parent ? { parentWidget: wref(parent) } : {}) }, UMG);
    const steps = [["/Script/UMG.CanvasPanel", "Root", null], ["/Script/UMG.Border", "Panel", "Root"], ["/Script/UMG.SizeBox", "PanelSize", "Panel"],
      ["/Script/UMG.VerticalBox", "Rows", "PanelSize"], ["/Script/UMG.TextBlock", "Title", "Rows"]];
    for (const i of [0, 1, 2]) steps.push(["/Script/UMG.TextBlock", `TxtName${i}`, "Rows"], ["/Script/UMG.TextBlock", `TxtLevel${i}`, "Rows"],
      ["/Script/UMG.SizeBox", `BarBox${i}`, "Rows"], ["/Script/UMG.ProgressBar", `Bar${i}`, `BarBox${i}`], ["/Script/UMG.Spacer", `Gap${i}`, "Rows"]);
    for (const [cls, name, parent] of steps) if (!names.includes(name)) await add(cls, name, parent);
    console.log("ASH-CRAFT Berufs-Fenster: Elemente angelegt");
  }
  {
    const getp = async (inst, props) => JSON.parse(await call("get_properties", { instance: inst, properties: props }, OT));
    const setp = (inst, v) => call("set_properties", { instance: inst, values: JSON.stringify(v) }, OT);
    const d = await call("GetWidgetDescription", { widgetBlueprint: wb, maxDepth: 12 }, UMG);
    const slotOf = n => d.widgets.find(w => w.widgetName === n).slot;
    const ld = (await getp(slotOf("Panel"), ["layoutData"])).layoutData;
    ld.anchors.minimum = { x: 1, y: 0.5 }; ld.anchors.maximum = { x: 1, y: 0.5 };
    ld.alignment = { x: 1, y: 0.5 }; ld.offsets = { left: -40, top: 0, right: 0, bottom: 0 };
    await setp(slotOf("Panel"), { layoutData: ld, bAutoSize: true });
    await setp(wref("Panel"), { brushColor: { r: 0.02, g: 0.02, b: 0.02, a: 0.8 }, padding: { left: 16, top: 14, right: 16, bottom: 6 } });
    await setp(wref("PanelSize"), { widthOverride: 340, bOverride_WidthOverride: true });
    const font = (await getp(wref("Title"), ["font"])).font;
    font.fontObject = { refPath: "/Game/EasySurvivalRPG/Textures/Fonts/F_ESRPG__RU_EN__Font.F_ESRPG__RU_EN__Font" };
    font.typefaceFontName = "Default";
    const f = size => ({ ...font, size });
    const col = (r, g, b) => ({ specifiedColor: { r, g, b, a: 1 }, colorUseRule: "UseColor_Specified" });
    await setp(wref("Title"), { text: "BERUFE", font: f(20), colorAndOpacity: col(1, 1, 1) });
    await setp(slotOf("Title"), { padding: { left: 0, top: 0, right: 0, bottom: 10 } });
    const titles = ["Holz und Bauhandwerk", "Leder und Schneidern", "Schmieden"];
    for (const i of [0, 1, 2]) {
      await setp(wref(`TxtName${i}`), { text: titles[i], font: f(16), colorAndOpacity: col(1, 1, 1) });
      await setp(wref(`TxtLevel${i}`), { text: "Stufe 1", font: f(13), colorAndOpacity: col(0.72, 0.72, 0.72) });
      await setp(slotOf(`TxtLevel${i}`), { padding: { left: 0, top: 0, right: 0, bottom: 4 } });
      await setp(wref(`BarBox${i}`), { heightOverride: 10, bOverride_HeightOverride: true });
      await setp(wref(`Bar${i}`), { percent: 0, fillColorAndOpacity: { r: 0.99, g: 0.54, b: 0.003, a: 1 } });
      await setp(wref(`Gap${i}`), { size: { x: 0, y: 12 } });
      for (const n of [`TxtLevel${i}`, `Bar${i}`]) await call("ToggleWidgetAsVariable", { widgetBlueprint: wb, widget: wref(n), bIsVariable: true }, UMG);
    }
    await call("CompileWidgetBlueprint", { widgetBlueprint: wb }, UMG);
  }
  if ((await graphNames(PW)).includes("ProbeGetter")) await call("remove_function_graph", { blueprint: wb, graph_name: "ProbeGetter" });

  const VW = n => `(Variables|WBP_AshProfessions|Get${n})`;
  const ROW = i => `
      (bind (l${i} f${i} x${i} n${i}) (Class|ACAshProfessions|GetProgress :self ap :Index ${i}))
      (Widget|SetText(Text) :self ${VW(`TxtLevel${i}`)} :InText (Utilities|Text|ToText(String)
        ${S(S(S('"Stufe "', INT(`l${i}`)), S('" · "', INT(`(Math|Float|Round x${i})`))), `(select (>= l${i} 5) " Erfahrung" ${S('" / "', INT(`(Math|Float|Round n${i})`))})`)}))
      (Class|ProgressBar|SetPercent :self ${VW(`Bar${i}`)} :Percent f${i})`;
  await writeFn(PW, "Refresh", [], `(fn Refresh ()
  ; Werte der eigenen Figur (beim Mitspieler seine eigenen) in die drei Zeilen
  (bind ap (Utilities|Casting|CastToAC_AshProfessions :Object (Actor|GetComponentbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass "${PROF_C}"))
    (:then${ROW(0)}${ROW(1)}${ROW(2)})
    (:CastFailed)))`);
  await writeFn(PW, "DebugRow", [["Index", "int"], ["Percent", "float", "out"], ["LevelText", "string", "out"]], `(fn DebugRow (Index)
  ; nur für die Prüfungen: was Zeile Index gerade zeigt (Balken-Anteil, Stufen-Text)
  (if (== Index 0)
    (return (Class|ProgressBar|GetPercent :self ${VW("Bar0")}) (Utilities|String|ToString(Text) (Widget|GetText(Text) :self ${VW("TxtLevel0")})))
    (elif (== Index 1)
      (return (Class|ProgressBar|GetPercent :self ${VW("Bar1")}) (Utilities|String|ToString(Text) (Widget|GetText(Text) :self ${VW("TxtLevel1")})))
      (else
        (return (Class|ProgressBar|GetPercent :self ${VW("Bar2")}) (Utilities|String|ToString(Text) (Widget|GetText(Text) :self ${VW("TxtLevel2")})))))))`);
  {
    const graph = { refPath: `${PW}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event UserInterface|EventConstruct
  (CallFunction|Refresh)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Refresh" :Time 0.5 :bLooping true))` });
  }
  await call("CompileWidgetBlueprint", { widgetBlueprint: wb }, UMG);
  console.log("ASH-CRAFT Berufs-Fenster: Logik geschrieben");

  // Spielfigur: Taste B -> AshProfessionsToggle (öffnen/schließen, nur beim steuernden Spieler)
  await ensureVars(PLAYER, [["AshProfessionsWidget", { class: PW_C }]]);
  await call("compile_blueprint", { blueprint: { refPath: PLAYER }, warnings_as_errors: false }).catch(e => console.log("ASH-CRAFT Zwischenstand:", String(e).slice(0, 120)));
  await writeFn(PLAYER, "AshProfessionsToggle", [], `(fn AshProfessionsToggle ()
  ; Taste B: Berufs-Übersicht auf/zu (nur der eigene Bildschirm)
  (if (Pawn|IsLocallyControlled :self self)
    (Utilities|IsValid (Variables|Default|GetAshProfessionsWidget)
      (:"Is Valid"
        ; schon einmal angelegt: dasselbe Fenster ausblenden bzw. wieder zeigen
        (if (Appearance|IsinViewport :self (Variables|Default|GetAshProfessionsWidget))
          (Widget|RemovefromParent :self (Variables|Default|GetAshProfessionsWidget))
          (else
            (UserInterface|Viewport|AddtoViewport :self (Variables|Default|GetAshProfessionsWidget)))))
      (:"Is Not Valid"
        (bind pc (Utilities|Casting|CastToPlayerController :Object (Pawn|GetController :self self))
          (:then
            (bind w (UserInterface|CreateWidget :Class "${PW_C}" :OwningPlayer pc))
            (UserInterface|Viewport|AddtoViewport :self w)
            (Variables|Default|SetAshProfessionsWidget w))
          (:CastFailed))))))`);
  await call("compile_blueprint", { blueprint: { refPath: PLAYER }, warnings_as_errors: false });
  const pg = { refPath: `${PLAYER}:EventGraph` };
  const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const idx = (pins, name) => { const i = pins.findIndex(p => p.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(p => p.name)}`); return i; };
  if (!(await call("find_nodes", { graph: pg, title: "AshProfessionsToggle" })).length) {
    const key = await call("create_node", { graph: pg, type_id: "Input|KeyboardEvents|B", pos: { x: 0, y: 4000 } });
    const fn = await call("create_node", { graph: pg, type_id: "CallFunction|AshProfessionsToggle", pos: { x: 400, y: 4000 } });
    const ki = await info(key), fi = await info(fn);
    await call("connect_pins", { output_pin: pin(key, "out", idx(ki.output_pins, "Pressed")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
    console.log("ASH-CRAFT Taste B -> AshProfessionsToggle verdrahtet");
  }
  await compile(PLAYER);
}
console.log("ASH-CRAFT fertig");
