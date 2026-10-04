// Wasser (Plan docs/superpowers/plans/2026-10-04-wasser.md): Blueprint-Logik über Epics Unreal MCP (Blueprint-DSL).
// Editor offen, kein Play, Oberfläche Englisch. Aufruf (Git Bash): MSYS_NO_PATHCONV=1 node Tools/add_water.mjs
// Reihenfolge: Tools/setup_water.py (leere Assets, Bauteile) -> dieses Skript (Variablen, Funktionen) -> setup_water.py
//   (Standardwerte, Speichern) -> Prüfungen Tools/check_water_volumes.py, Tools/check_water_all.sh.
// Mehrfach ausführbar: Funktionen werden jedes Mal neu geschrieben.
// DSL-Regeln wie in Tools/add_paket6.mjs (Kopf): Verzweigung ist letzte Anweisung ihres Blocks; Graphen mit Eltern-Aufruf
//   nie per DSL neu schreiben (darum hat BP_AshWaterVolume kein eigenes Construction Script – Größe der WaterBox und
//   Sichtbarkeit der Fläche setzen die Werkzeuge je Instanz); eigene Funktionen mit Rückgabe erst per (bind x (CallFunction|…)).
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const WATER = "/Game/Ash/Systems/Water";
const WATERVOL = `${WATER}/BP_AshWaterVolume.BP_AshWaterVolume`;
const WATERVOL_C = `${WATERVOL}_C`;
const ACWATER = `${WATER}/AC_AshWater.AC_AshWater`;
const ACWATER_C = `${ACWATER}_C`;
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
  console.log(`ASH-WATER Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-WATER ${short(bp)} kompiliert`); };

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

// ---------- 1) BP_AshWaterVolume: Daten des Gewässers ----------
// Kind der ESRPG-Schalter-Basis (bringt BPI_InteractionObject mit; ein Interface lässt sich per Skript nicht nachrüsten).
// Eigene Fläche `WaterSurface` (Box, 60 cm dick wie die Kollision der ESRPG-Wasserfläche): Objekttyp Water (Luft/Platscher,
// ESRPG CheckSwimming), WaterTrace = Block (Schritte), Visibility = Block (Blick-Strahl der ESRPG-Interaktion, Tutorial
// „Drinking Zone“). Schwimmen macht das zugehörige Physics Volume <Label>_PV. WaterQuality hat im Slice keine Wirkung.
{
  await ensureVars(WATERVOL, [
    ["WaterType", "name", { category: "Ash|Wasser" }], ["WaterQuality", "name", { category: "Ash|Wasser" }],
    ["bDrinkable", "bool", { category: "Ash|Wasser" }], ["WaterTemperatureOverride", "float", { category: "Ash|Wasser" }]]);
  await call("compile_blueprint", { blueprint: { refPath: WATERVOL }, warnings_as_errors: false });
}

// ---------- 2) AC_AshWater: Trinken und Krug füllen (Server) ----------
// Bauteil an BP_AshPlayerCharacter. Die Wasserfläche ruft Interact auf dem Server (ESRPG TryInteract_BPI läuft dort).
// Kurz E = trinken (Durst +DrinkThirst, höchstens alle DrinkSeconds), E mindestens HoldToFill s halten = einen leeren Krug
// füllen (Component_Jar -> Usable_WaterJar). Beides nur stehend oder watend. OnItemUsed gibt nach dem Trinken aus dem
// Wasserkrug den leeren Krug zurück (Aufruf aus BP_AshPlayerCharacter.ItemUsed_Server: eigenes Inventar der Figur, damit
// im Koop nicht der Host den Krug bekommt, Tutorial 1067957655924117525).
{
  await ensureVars(ACWATER, [
    ["LastUseTime", "float"], ["PressTime", "float"],
    ["DrinkThirst", "float", { category: "Ash|Tuning" }], ["DrinkSeconds", "float", { category: "Ash|Tuning" }],
    ["FillSeconds", "float", { category: "Ash|Tuning" }], ["DrinkReach", "float", { category: "Ash|Tuning" }],
    ["HoldToFill", "float", { category: "Ash|Tuning" }]]);
  await call("compile_blueprint", { blueprint: { refPath: ACWATER }, warnings_as_errors: false });
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const OWNER = "(Components|GetOwner)";
  const WATERPARAM = ["Water", { class: WATERVOL_C }];
  // STR_Item (Zeile in DT_Items + Anzahl): Form, die TryAddItemsorDrop / Check- und RemoveRequiredItems erwarten
  const MAKE = (id, amount = "1") => `(Utilities|Struct|MakeSTRItem (ItemsLibrary|Utility|Transformations|ItemIDToHandle :ItemID ${id}) ${amount} -1 -1 -1)`;

  await writeFn(ACWATER, "DebugGiveItem", [["ItemID", "name"], ["Amount", "int"]], `(fn DebugGiveItem (ItemID Amount)
  ; nur für Prüfungen: Gegenstand ins Inventar der Figur
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
    (:then
      (bind item ${MAKE("ItemID", "Amount")})
      (Container|Items|TryAddItemsorDrop :self (Class|BPCharacterPlayer|GetInventoryContainer :self ch) :Items (Utilities|Array|MakeArray item)))
    (:CastFailed)))`);

  await writeFn(ACWATER, "DebugCountItem", [["ItemID", "name"], ["Count", "int", "out"]], `(fn DebugCountItem (ItemID)
  ; Anzahl eines Gegenstands im Inventar der Figur
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
    (:then
      (bind list (Container|Items|GetItemList :self (Class|BPCharacterPlayer|GetInventoryContainer :self ch)))
      (return (Utilities|Map|Find list ItemID)))
    (:CastFailed
      (return 0))))`);

  await writeFn(ACWATER, "CanUseWater", [WATERPARAM, ["bOk", "bool", "out"]], `(fn CanUseWater (Water)
  ; Server: lebt, schwimmt nicht, Wasser trinkbar, letzte Nutzung mindestens DrinkSeconds her
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
    (:then
      (bind cm (Class|Character|GetCharacterMovement :self ch))
      (bind rested (>= (- (Utilities|Time|GetGameTimeinSeconds) (Variables|Default|GetLastUseTime)) ${T("DrinkSeconds")}))
      (return (and (and (Class|BPCharacterBase|GetIsAlive :self ch) (not (Movement|IsSwimming :self cm)))
                   (and (Class|BPAshWaterVolume|GetDrinkable :self Water) rested))))
    (:CastFailed
      (return false))))`);

  await writeFn(ACWATER, "Drink", [WATERPARAM], `(fn Drink (Water)
  (bind ok (CallFunction|CanUseWater :Water Water))
  (if ok
    (Variables|Default|SetLastUseTime (Utilities|Time|GetGameTimeinSeconds))
    (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
      (:then
        (State|ChangeThirst :self ch :Value ${T("DrinkThirst")} :Percent false))
      (:CastFailed))))`);

  await writeFn(ACWATER, "FillJar", [WATERPARAM], `(fn FillJar (Water)
  ; genau einen leeren Krug füllen; passt der volle nicht ins Inventar, fällt er vor die Füße (ESRPG TryAddItemsorDrop)
  (bind ok (CallFunction|CanUseWater :Water Water))
  (if ok
    (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
      (:then
        (bind inv (Class|BPCharacterPlayer|GetInventoryContainer :self ch))
        (bind jar ${MAKE('"Component_Jar"')})
        (bind have (Container|Items|CheckRequiredItems :self inv :RequiredItems (Utilities|Array|MakeArray jar)))
        (if have
          (Variables|Default|SetLastUseTime (Utilities|Time|GetGameTimeinSeconds))
          (Container|Items|RemoveRequiredItems :self inv :RequiredItems (Utilities|Array|MakeArray jar))
          (bind full ${MAKE('"Usable_WaterJar"')})
          (Container|Items|TryAddItemsorDrop :self inv :Items (Utilities|Array|MakeArray full))))
      (:CastFailed))))`);

  await writeFn(ACWATER, "Interact", [WATERPARAM, ["bRelease", "bool"]], `(fn Interact (Water bRelease)
  ; Server, von der Wasserfläche: Drücken merkt die Zeit, Loslassen entscheidet kurz = trinken / lang = Krug füllen
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (if bRelease
    (bind held (- now (Variables|Default|GetPressTime)))
    (if (and (>= held ${T("HoldToFill")}) (< held 10.0))
      (CallFunction|FillJar :Water Water)
      (else
        (CallFunction|Drink :Water Water)))
    (else
      (Variables|Default|SetPressTime now))))`);

  await writeFn(ACWATER, "OnItemUsed", [["ItemID", "name"]], `(fn OnItemUsed (ItemID)
  ; Server: nach dem Trinken aus dem Wasserkrug den leeren Krug ins Inventar der Figur
  (if (== ItemID "Usable_WaterJar")
    (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
      (:then
        (bind jar ${MAKE('"Component_Jar"')})
        (Container|Items|TryAddItemsorDrop :self (Class|BPCharacterPlayer|GetInventoryContainer :self ch) :Items (Utilities|Array|MakeArray jar)))
      (:CastFailed))))`);
  await writeFn(ACWATER, "DebugPrepareUse", [["ItemID", "name"], ["bFound", "bool", "out"]], `(fn DebugPrepareUse (ItemID)
  ; nur für Prüfungen (Server): ersten passenden Gegenstand im Inventar als „wird benutzt“ merken (Behälter + Platz), so wie
  ; ESRPG es vor ItemUsed_Server tut. Die Prüfung ruft danach ItemUsed_Server an der Figur.
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
    (:then
      (bind inv (Class|BPCharacterPlayer|GetInventoryContainer :self ch))
      (for i (range 80)
        (bind item (Container|Items|GetItem inv i))
        (if (and (ItemsLibrary|State|ItemIsValid item) (== (ItemsLibrary|Property|GetItemID item) ItemID))
          (Class|BPCharacterPlayer|SetInteractionItemContainer :self ch :InteractionItemContainer inv)
          (Class|BPCharacterPlayer|SetInteractionItemSlot :self ch :InteractionItemSlot i)
          (return true)))
      (return false))
    (:CastFailed
      (return false))))`);
  await compile(ACWATER);
}

// ---------- 3) BP_AshWaterVolume: Kollision der Fläche + Interaktion ----------
{
  const graph = { refPath: `${WATERVOL}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  ; Fläche wie ESRPG BP_WaterPlane.InitCollisionSettings, dazu Visibility = Block für den Blick-Strahl der Interaktion
  (bind s (Variables|Default|GetWaterSurface))
  (Collision|SetCollisionEnabled :self s :NewType "QueryOnly")
  (Collision|SetCollisionObjectType :self s :Channel (FootstepSystemLibrary|GetWaterObjectType))
  (Collision|SetCollisionResponseToAllChannels :self s :NewResponse "ECR_Ignore")
  (Collision|SetCollisionResponseToChannel :self s :Channel "ECC_GameTraceChannel5" :NewResponse "ECR_Block")
  (Collision|SetCollisionResponseToChannel :self s :Channel "ECC_Visibility" :NewResponse "ECR_Block")
  (Collision|SetCollisionResponseToChannel :self s :Channel "ECC_WorldDynamic" :NewResponse "ECR_Overlap"))

(event Interfaces|BPIInteractionObject|EventTryInteract_BPI (Release PlayerController)
  ; läuft auf dem Server (ESRPG BP_InteractionComponent.TryInteract(Server))
  (bind pawn (Pawn|GetControlledPawn :self PlayerController))
  (Utilities|IsValid pawn
    (:"Is Valid"
      (bind comp (Utilities|Casting|CastToAC_AshWater :Object (Actor|GetComponentbyClass :self pawn :ComponentClass "${ACWATER_C}"))
        (:then
          (Class|ACAshWater|Interact :self comp :Water self :bRelease Release))
        (:CastFailed)))
    (:"Is Not Valid")))` });
  if (!(await graphNames(WATERVOL)).includes("GetInteractionText_BPI")) await call("add_function_graph", { blueprint: { refPath: WATERVOL }, graph_name: "GetInteractionText_BPI" });
  await call("write_graph_dsl", { graph: { refPath: `${WATERVOL}:GetInteractionText_BPI` }, code: `(fn GetInteractionText_BPI (PlayerController)
  (return (Utilities|Text|ToText(String) "Trinken (halten: Krug füllen)")))` });
  if (!(await graphNames(WATERVOL)).includes("CheckCanInteract_BPI")) await call("add_function_graph", { blueprint: { refPath: WATERVOL }, graph_name: "CheckCanInteract_BPI" });
  await call("write_graph_dsl", { graph: { refPath: `${WATERVOL}:CheckCanInteract_BPI` }, code: `(fn CheckCanInteract_BPI (PlayerController)
  (return (Variables|Ash|Wasser|GetDrinkable)))` });
  await compile(WATERVOL);
}
// ---------- 4) BP_AshPlayerCharacter: leerer Krug zurück ----------
// Überschreibt ESRPG BP_Character_Player.ItemUsed_Server (Server; läuft, wenn ein Gegenstand benutzt wurde). Inhalt wie das
// Original (04.10.2026 abgelesen: Fähigkeit des Gegenstands auslösen, Verbrauchbares verbrauchen), dazu vor dem Verbrauch
// AC_AshWater.OnItemUsed(ID). Eintrag in docs/esrpg-changes.md. Ändert ESRPG die Funktion, hier nachziehen.
{
  if (!(await graphNames(PLAYER)).includes("ItemUsed_Server")) await call("add_function_graph", { blueprint: { refPath: PLAYER }, graph_name: "ItemUsed_Server" });
  const graph = { refPath: `${PLAYER}:ItemUsed_Server` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(fn ItemUsed_Server ()
  (bind cont (Variables|State|Interactions|GetInteractionItemContainer))
  (bind slot (Variables|State|Interactions|GetInteractionItemSlot))
  (bind item (Container|Items|GetItem cont slot))
  (bind ok (Abilities|TrytoUseAbility (Variables|Default|GetAbilitySystemComponent) (ItemsLibrary|Property|GetItemAbilityHandle item) (ItemsLibrary|Property|GetItemUseAbility item)))
  (if ok
    (Class|ACAshWater|OnItemUsed :self (Variables|Default|GetAshWater) :ItemID (ItemsLibrary|Property|GetItemID item))
    (if (ItemsLibrary|State|ItemIsConsumable item)
      (Interfaces|BPIPlayer|ItemsAndResources|TrytoConsumeItemBPI(Message) (Pawn|GetController) cont slot)
      (return true)
      (else
        (return true)))
    (else
      (return false))))` });
  await compile(PLAYER);
  console.log("ASH-WATER ItemUsed_Server:", await call("read_graph_dsl", { graph }));
}
console.log("ASH-WATER fertig");
