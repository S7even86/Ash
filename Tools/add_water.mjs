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
  await call("compile_blueprint", { blueprint: { refPath: ACWATER }, warnings_as_errors: false }).catch(e => console.log("ASH-WATER AC_AshWater Zwischenstand:", String(e).slice(0, 120)));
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
      ; keine Animation: kommt mit dem Animations-Kapitel (05.10. kurz eingebaut und auf Wunsch wieder entfernt – die ESRPG-Zeile
      ; Use_Drink aus DT_Animations_Player ist für das Jess-Skelett; für die MetaHuman-Figur gilt DT_AshAnimations_Player)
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
  // noch nicht streng kompilieren: ServerTick ruft GetDryRate, das erst Abschnitt 5 anlegt (strenger Lauf dort am Ende)
  await call("compile_blueprint", { blueprint: { refPath: ACWATER }, warnings_as_errors: false }).catch(e => console.log("ASH-WATER AC_AshWater Zwischenstand:", String(e).slice(0, 160)));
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
  ; kein Hinweis und kein Trinken beim Schwimmen (läuft auch beim Spieler selbst, für die Anzeige)
  (bind ch (Utilities|Casting|CastToCharacter :Object (Pawn|GetControlledPawn :self PlayerController))
    (:then
      (return (and (Variables|Ash|Wasser|GetDrinkable) (not (Movement|IsSwimming :self (Class|Character|GetCharacterMovement :self ch))))))
    (:CastFailed
      (return false))))` });
  await compile(WATERVOL);
}
// ---------- 4) BP_AshPlayerCharacter: leerer Krug zurück ----------
// Überschreibt ESRPG BP_Character_Player.ItemUsed_Server (Server; läuft, wenn ein Gegenstand benutzt wurde). Inhalt wie das
// Original (04.10.2026 abgelesen: Fähigkeit des Gegenstands auslösen, Verbrauchbares verbrauchen), dazu vor dem Verbrauch
// AC_AshWater.OnItemUsed(ID) und AC_AshProfessions.OnPlanUsed(ID) (Bauplan lernen; bekannt -> nicht verbrauchen, Crafting 06.10.).
// Eintrag in docs/esrpg-changes.md. Ändert ESRPG die Funktion, hier nachziehen.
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
    (bind keep (Class|ACAshProfessions|OnPlanUsed :self (Variables|Default|GetAshProfessions) :ItemID (ItemsLibrary|Property|GetItemID item)))
    (if (and (ItemsLibrary|State|ItemIsConsumable item) (not keep))
      (Interfaces|BPIPlayer|ItemsAndResources|TrytoConsumeItemBPI(Message) (Pawn|GetController) cont slot)
      (return true)
      (else
        (return true)))
    (else
      (return false))))` });
  await compile(PLAYER);
  console.log("ASH-WATER ItemUsed_Server:", await call("read_graph_dsl", { graph }));
}

// ---------- 5) AC_AshWater: Nässe, Wasser erkennen, Einfluss auf die Temperatur ----------
// Der Server prüft einmal je Sekunde: schwimmt die Figur -> 100 % nass; watet sie (Wasser über den Füßen, Strahl auf die
// Wasserfläche wie ESRPG CheckSwimming) -> +WadeWetnessPerSecond bis WadeWetnessMax; sonst trocknet sie (100 % in
// DrySeconds, in der Wärme eines Feuers in DrySecondsAtFire). Wetness und bInWater replizieren (Anzeige beim Mitspieler).
// Regen ändert die Nässe hier noch nicht (kommt mit Wetter Schritt 4 an denselben Wert).
{
  await ensureVars(ACWATER, [
    ["Wetness", "float", { rep: "Replicated" }], ["bInWater", "bool", { rep: "Replicated" }],
    ["CurrentWater", { class: WATERVOL_C }], ["WaterDepth", "float"],
    ["WadeWetnessPerSecond", "float", { category: "Ash|Tuning" }], ["WadeWetnessMax", "float", { category: "Ash|Tuning" }],
    ["WadeMinDepth", "float", { category: "Ash|Tuning" }], ["FeetOffset", "float", { category: "Ash|Tuning" }],
    ["SurfaceTopOffset", "float", { category: "Ash|Tuning" }],
    ["DrySeconds", "float", { category: "Ash|Tuning" }], ["DrySecondsAtFire", "float", { category: "Ash|Tuning" }], ["DryFullHeat", "float", { category: "Ash|Tuning" }],
    ["WetInsulationLoss", "float", { category: "Ash|Tuning" }], ["WaterExchangeFactor", "float", { category: "Ash|Tuning" }],
    ["WaterTemps", "float", { container: "ARRAY", category: "Ash|Tuning" }], ["WetHudFrom", "float", { category: "Ash|Tuning" }],
    ["bExhaustedSwim", "bool"], ["bWasSwimming", "bool"], ["SavedOxygenRegeneration", "float"], ["SavedEnergyRestoration", "float"],
    ["SwimStaminaPerSecond", "float", { category: "Ash|Tuning" }], ["FastSwimStaminaPerSecond", "float", { category: "Ash|Tuning" }],
    ["ExhaustedBelow", "float", { category: "Ash|Tuning" }], ["ExhaustedOxygenLoss", "float", { category: "Ash|Tuning" }],
    ["bWasSwimmingLocal", "bool"], ["bEnterWater", "bool"], ["EntryMaxSinkSpeed", "float", { category: "Ash|Tuning" }],
    ["bCameraUnderwater", "bool"],
    ["UnderwaterDistort", "float", { category: "Ash|Tuning" }], ["UnderwaterBlur", "float", { category: "Ash|Tuning" }],
    ["UnderwaterMaxDark", "float", { category: "Ash|Tuning" }], ["UnderwaterSurfaceMargin", "float", { category: "Ash|Tuning" }]]);
  // Wasserfläche: Unterwasser-Aussehen je Instanz (Vorgaben je Wassertyp: Tools/water_presets.py)
  await ensureVars(WATERVOL, [
    ["UnderwaterTint", { refPath: "/Script/CoreUObject.LinearColor" }, { category: "Ash|Wasser" }],
    ["UnderwaterVisibility", "float", { category: "Ash|Wasser" }], ["UnderwaterDarkPerMeter", "float", { category: "Ash|Wasser" }]]);
  await call("compile_blueprint", { blueprint: { refPath: WATERVOL }, warnings_as_errors: false }).catch(e => console.log("ASH-WATER BP_AshWaterVolume Zwischenstand:", String(e).slice(0, 120)));
  await call("compile_blueprint", { blueprint: { refPath: ACWATER }, warnings_as_errors: false }).catch(e => console.log("ASH-WATER AC_AshWater Zwischenstand:", String(e).slice(0, 120)));
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const V = n => `(Variables|Default|Get${n})`;
  const OWNER = "(Components|GetOwner)";
  const TEMP_C = "/Game/Ash/Systems/Survival/AC_AshTemperature.AC_AshTemperature_C";

  await writeFn(ACWATER, "FindWater", [], `(fn FindWater ()
  ; Strahl von 4 m über der Figur bis 1 m unter ihre Mitte auf dem Kanal WaterTrace (TraceTypeQuery3 = ECC_GameTraceChannel5,
  ; der erste eigene Strahl-Kanal in DefaultEngine.ini; Wasserflächen blocken ihn, sonst nichts). Trifft er ein
  ; BP_AshWaterVolume: CurrentWater + WaterDepth (cm Wasser über den Füßen; die Fläche ist SurfaceTopOffset cm dick nach oben).
  (bind loc (Transformation|GetActorLocation :self ${OWNER}))
  (bind (hit found) (Collision|LineTraceByChannel
    :Start (+ loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 400.0))
    :End (- loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 100.0))
    :TraceChannel "TraceTypeQuery3"))
  (if found
    (bind (b0 b1 t d hloc ip n inn pm actor) (Collision|BreakHitResult hit))
    (bind w (Utilities|Casting|CastToBP_AshWaterVolume :Object actor)
      (:then
        (Variables|Default|SetCurrentWater w)
        (Variables|Default|SetWaterDepth (- (- (.z hloc) ${T("SurfaceTopOffset")}) (- (.z loc) ${T("FeetOffset")}))))
      (:CastFailed
        (Variables|Default|SetWaterDepth 0.0)))
    (else
      (Variables|Default|SetWaterDepth 0.0))))`);

  await writeFn(ACWATER, "GetDryRate", [["Heat", "float"], ["PerSecond", "float", "out"]], `(fn GetDryRate (Heat)
  ; Trocknen je Sekunde: an der Luft 100/DrySeconds, in voller Feuerwärme (ab DryFullHeat, ca. 3 m am Lagerfeuer)
  ; 100/DrySecondsAtFire, dazwischen anteilig (eine Fackel in der Hand trocknet nur wenig schneller)
  (bind air (/ 100.0 (Math|Float|Max(Float) ${T("DrySeconds")} 1.0)))
  (bind fire (/ 100.0 (Math|Float|Max(Float) ${T("DrySecondsAtFire")} 1.0)))
  (return (+ air (* (- fire air) (Math|Float|Clamp(Float) (/ Heat (Math|Float|Max(Float) ${T("DryFullHeat")} 0.1)) 0.0 1.0)))))`);

  await writeFn(ACWATER, "ForceWetness", [["NewValue", "float"]], `(fn ForceWetness (NewValue)
  ; Server: Wert setzen (Test, Laden, Tod)
  (if (Networking|HasAuthority :self ${OWNER})
    (Variables|Default|SetWetness (Math|Float|Clamp(Float) NewValue 0.0 100.0))))`);

  await writeFn(ACWATER, "SwimStamina", [["bSwimming", "bool"]], `(fn SwimStamina (bSwimming)
  ; Server, je Sekunde: Schwimmen kostet SwimStaminaPerSecond; schnelles Schwimmen zusammen mit dem ESRPG-Sprintverbrauch
  ; (CheckEnergy zieht beim Sprinten schon SprintEnergyConsumption je Sekunde ab) FastSwimStaminaPerSecond.
  ; Im Wasser erholt sich die Ausdauer nicht.
  ; Ausdauer leer und im Wasser: die Luft erholt sich nicht mehr, sondern geht mit ExhaustedOxygenLoss je Sekunde verloren
  ; (ESRPG CheckOxygen rechnet nur auf dem Server mit OxygenRegeneration; der Wert wird gemerkt und zurückgesetzt).
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
    (:then
      (bind fast (Class|BPCharacterPlayer|GetIsSprinting :self ch))
      (bind own (select fast
        (Math|Float|Max(Float) (- ${T("FastSwimStaminaPerSecond")} (Math|Float|Absolute(Float) (Class|BPCharacterPlayer|GetSprintEnergyConsumption :self ch))) 0.0)
        ${T("SwimStaminaPerSecond")}))
      (State|ChangeEnergy :self ch :Value (select bSwimming (* -1.0 own) 0.0) :Percent false)
      ; Erholung im Wasser aus: ESRPG CheckEnergy (nur Server) erholt mit BaseEnergyRestoration je Sekunde – im Wasser 0,
      ; beim Verlassen der gemerkte Wert zurück. (Die ESRPG-Sperre nach einem Abzug reicht nicht: bei Ausdauer 0 gibt es
      ; keinen Abzug mehr, und ihr 1-s-Timer läuft gegen den 1-s-Takt dieses Ticks.)
      (Variables|Default|SetSavedEnergyRestoration (select (and bSwimming (not ${V("WasSwimming")}))
        (Class|BPCharacterPlayer|GetBaseEnergyRestoration :self ch) ${V("SavedEnergyRestoration")}))
      (Class|BPCharacterPlayer|SetBaseEnergyRestoration :self ch :BaseEnergyRestoration
        (select bSwimming 0.0 (select ${V("WasSwimming")} ${V("SavedEnergyRestoration")} (Class|BPCharacterPlayer|GetBaseEnergyRestoration :self ch))))
      (Variables|Default|SetWasSwimming bSwimming)
      (bind exhausted (and bSwimming (<= (Class|BPCharacterBase|GetEnergy :self ch) ${T("ExhaustedBelow")})))
      (if (and exhausted (not ${V("ExhaustedSwim")}))
        (Variables|Default|SetExhaustedSwim true)
        (Variables|Default|SetSavedOxygenRegeneration (Class|BPCharacterPlayer|GetOxygenRegeneration :self ch))
        (Class|BPCharacterPlayer|SetOxygenRegeneration :self ch :OxygenRegeneration (* -1.0 ${T("ExhaustedOxygenLoss")}))
        (elif (and (not exhausted) ${V("ExhaustedSwim")})
          (Variables|Default|SetExhaustedSwim false)
          (Class|BPCharacterPlayer|SetOxygenRegeneration :self ch :OxygenRegeneration ${V("SavedOxygenRegeneration")}))))
    (:CastFailed)))`);

  await writeFn(ACWATER, "ServerTick", [], `(fn ServerTick ()
  ; einmal je Sekunde auf dem Server (Timer aus BeginPlay)
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
    (:then
      ; tote Figur: Nässe weg, Schwimm-Zustand (Erholung, Luft) zurücksetzen
      (if (not (Class|BPCharacterBase|GetIsAlive :self ch))
        (CallFunction|SwimStamina :bSwimming false)
        (Variables|Default|SetInWater false)
        (CallFunction|ForceWetness :NewValue 0.0)
        (else
          (CallFunction|FindWater)
          (bind cm (Class|Character|GetCharacterMovement :self ch))
          (bind swim (Movement|IsSwimming :self cm))
          (bind wade (and (not swim) (> ${V("WaterDepth")} ${T("WadeMinDepth")})))
          (Variables|Default|SetInWater (or swim wade))
          (CallFunction|SwimStamina :bSwimming swim)
          (bind temp (Utilities|Casting|CastToAC_AshTemperature :Object (Actor|GetComponentbyClass :self ch :ComponentClass "${TEMP_C}"))
            (:then
              (bind heat (Class|ACAshTemperature|GetHeatFromSources :self temp))
              (bind dry (CallFunction|GetDryRate :Heat heat))
              (bind w0 ${V("Wetness")})
              (bind w1 (select swim 100.0
                         (select wade (Math|Float|Max(Float) w0 (Math|Float|Min(Float) (+ w0 ${T("WadeWetnessPerSecond")}) ${T("WadeWetnessMax")}))
                                 (Math|Float|Max(Float) (- w0 dry) 0.0))))
              (if (!= w1 w0)
                (Variables|Default|SetWetness w1)))
            (:CastFailed)))))
    (:CastFailed)))`);

  await writeFn(ACWATER, "GetSeasonWaterTemperature", [["Celsius", "float", "out"]], `(fn GetSeasonWaterTemperature ()
  ; WaterTemps in der Reihenfolge der Jahreszeiten des Wettermanagers (Frühling, Sommer, Herbst, Winter)
  (bind manager (Class|BFLAshWorld|GetWeatherManager))
  (Utilities|IsValid manager
    (:"Is Valid"
      (bind idx (Math|Integer|Max(Integer) (Utilities|Array|FindItem (Class|BPAshWeatherManager|GetSeasonStates :self manager) (Class|BPAshWeatherManager|GetSeason :self manager)) 0))
      (return (Utilities|Array|Get(acopy) ${T("WaterTemps")} idx)))
    (:"Is Not Valid"
      (return (Utilities|Array|Get(acopy) ${T("WaterTemps")} 2)))))`);

  await writeFn(ACWATER, "GetTemperatureInfluence",
    [["bWater", "bool", "out"], ["WaterTemp", "float", "out"], ["InsulationFactor", "float", "out"], ["SpeedFactor", "float", "out"]],
    `(fn GetTemperatureInfluence ()
  ; für AC_AshTemperature.StepTemperature: im Wasser zählt die Wassertemperatur und der Körper gleicht schneller an;
  ; nasse Kleidung wärmt schlechter (Faktor 1 – WetInsulationLoss × Nässe)
  (bind season (CallFunction|GetSeasonWaterTemperature))
  (bind factor (- 1.0 (* ${T("WetInsulationLoss")} (/ ${V("Wetness")} 100.0))))
  (if ${V("InWater")}
    (Utilities|IsValid ${V("CurrentWater")}
      (:"Is Valid"
        (bind o (Class|BPAshWaterVolume|GetWaterTemperatureOverride :self ${V("CurrentWater")}))
        (return true (select (> o -900.0) o season) factor ${T("WaterExchangeFactor")}))
      (:"Is Not Valid"
        (return true season factor ${T("WaterExchangeFactor")})))
    (else
      (return false season factor 1.0))))`);

  await writeFn(ACWATER, "GetWetnessText", [["Text", "string", "out"]], `(fn GetWetnessText ()
  ; Anzeige-Zusatz (auch beim Mitspieler: Wetness repliziert); leer unter WetHudFrom
  (if (>= ${V("Wetness")} ${T("WetHudFrom")})
    (return (Utilities|String|Append (Utilities|String|Append "  ·  nass " (Utilities|String|ToString(Integer) (Math|Float|Round ${V("Wetness")}))) " %"))
    (else
      (return ""))))`);

  await writeFn(ACWATER, "EntryBrake", [], `(fn EntryBrake ()
  ; jedes Bild, auf dem Server und beim steuernden Spieler (beide rechnen die Bewegung): im Moment des Wechsels ins Schwimmen
  ; die Fallgeschwindigkeit auf EntryMaxSinkSpeed kappen – sonst taucht die Figur nach einem Sprung über einen Meter ein.
  (bind ch (Utilities|Casting|CastToCharacter :Object ${OWNER})
    (:then
      (bind cm (Class|Character|GetCharacterMovement :self ch))
      (bind swim (Movement|IsSwimming :self cm))
      ; erst merken, dann den Zustand fortschreiben (reine Knoten rechnen bei jeder Abfrage neu)
      (Variables|Default|SetEnterWater (and swim (not ${V("WasSwimmingLocal")})))
      (Variables|Default|SetWasSwimmingLocal swim)
      (bind v (Class|MovementComponent|GetVelocity :self cm))
      (if (and ${V("EnterWater")} (< (.z v) (* -1.0 ${T("EntryMaxSinkSpeed")})))
        (Class|MovementComponent|SetVelocity :self cm :Velocity (Math|Vector|MakeVector :X (.x v) :Y (.y v) :Z (* -1.0 ${T("EntryMaxSinkSpeed")})))))
    (:CastFailed)))`);

  // ----- Unterwasser-Bild und Ton (05.10.): nur beim steuernden Spieler, nach der Kamera -----
  const PP_C = "/Script/Engine.PostProcessComponent";
  const AUDIO_C = "/Script/Engine.AudioComponent";
  // die Figur hat mehrere Ton-Bauteile: das eigene trägt das Kennzeichen AshUnderwater (Tools/setup_water.py)
  const UWSOUND = `(Utilities|Array|Get(acopy) (Actor|GetComponentsbyTag :self ${OWNER} :ComponentClass "${AUDIO_C}" :Tag "AshUnderwater") 0)`;
  const WV = n => `(Class|BPAshWaterVolume|Get${n} :self Water)`;
  const MPC = "/Game/Ash/Systems/Water/MPC_AshUnderwater.MPC_AshUnderwater";
  const SETS = (n, x) => `(Rendering|Material|SetScalarParameterValue :Collection "${MPC}" :ParameterName "${n}" :ParameterValue ${x})`;
  await writeFn(ACWATER, "UnderwaterOff", [], `(fn UnderwaterOff ()
  (if ${V("CameraUnderwater")}
    (Variables|Default|SetCameraUnderwater false)
    (bind pp (Utilities|Casting|CastToPostProcessComponent :Object (Actor|GetComponentbyClass :self ${OWNER} :ComponentClass "${PP_C}"))
      (:then
        (Class|PostProcessComponent|SetEnabled :self pp :bEnabled false)
        ; Ton aus (An-/Ausschalten statt Blenden: die Blenden-Knoten sind für das Werkzeug nicht eindeutig)
        (Components|Activation|SetActive :self ${UWSOUND} :bNewActive false :bReset false))
      (:CastFailed))))`);

  await writeFn(ACWATER, "UnderwaterOn", [["Water", { class: WATERVOL_C }], ["Depth", "float"]], `(fn UnderwaterOn (Water Depth)
  ; Depth = cm, die die Kamera unter dem Spiegel von Water liegt. Werte der Wasserfläche in die Parameter-Sammlung
  ; MPC_AshUnderwater (das Material M_AshUnderwater liest sie; jedes Spielfenster hat seine eigene Kopie), Effekt und Ton an.
  (if (> Depth 0.0)
    (Rendering|Material|SetVectorParameterValue :Collection "${MPC}" :ParameterName "Tint" :ParameterValue ${WV("UnderwaterTint")})
    ${SETS("Visibility", `(* ${WV("UnderwaterVisibility")} 100.0)`)}
    ${SETS("Dark", `(Math|Float|Clamp(Float) (* (/ Depth 100.0) ${WV("UnderwaterDarkPerMeter")}) 0.0 ${T("UnderwaterMaxDark")})`)}
    ${SETS("Distort", T("UnderwaterDistort"))}
    ${SETS("Blur", T("UnderwaterBlur"))}
    (if (not ${V("CameraUnderwater")})
      (Variables|Default|SetCameraUnderwater true)
      (bind pp (Utilities|Casting|CastToPostProcessComponent :Object (Actor|GetComponentbyClass :self ${OWNER} :ComponentClass "${PP_C}"))
        (:then
          (Class|PostProcessComponent|SetEnabled :self pp :bEnabled true)
          (Components|Activation|SetActive :self ${UWSOUND} :bNewActive true :bReset true))
        (:CastFailed)))
    (else
      (CallFunction|UnderwaterOff))))`);

  await writeFn(ACWATER, "ClientLook", [], `(fn ClientLook ()
  ; jedes Bild, nur beim steuernden Spieler: Strahl auf dem Kanal WaterTrace von 30 m über der Kamera bis zur Kamera.
  ; Trifft er eine Wasserfläche, liegt die Kamera darunter (die Fläche ist SurfaceTopOffset cm dick nach oben).
  (bind pawn (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (if (Pawn|IsLocallyControlled :self pawn)
        (bind cam (Camera|GetCameraLocation :self (Game|GetPlayerCameraManager :PlayerIndex 0)))
        (bind (hit found) (Collision|LineTraceByChannel
          :Start (+ cam (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 3000.0))
          :End cam
          :TraceChannel "TraceTypeQuery3"))
        (if found
          (bind (b0 b1 t d hloc ip n inn pm actor) (Collision|BreakHitResult hit))
          (bind w (Utilities|Casting|CastToBP_AshWaterVolume :Object actor)
            (:then
              ; UnderwaterSurfaceMargin: der Effekt beginnt schon so viele cm über dem glatten Spiegel – die sichtbare Fläche
              ; schlägt Wellen, sonst sieht man unter einem Wellenberg kurz ungefärbt unter Wasser (Handtest wa35)
              (CallFunction|UnderwaterOn :Water w :Depth (- (+ (- (.z hloc) ${T("SurfaceTopOffset")}) ${T("UnderwaterSurfaceMargin")}) (.z cam))))
            (:CastFailed
              (CallFunction|UnderwaterOff)))
          (else
            (CallFunction|UnderwaterOff)))
        (else
          ; nicht (mehr) gesteuert, z. B. die alte Figur nach dem Tod: Effekt und Ton sofort aus
          (CallFunction|UnderwaterOff))))
    (:CastFailed)))`);

  {
    const graph = { refPath: `${ACWATER}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (if (Networking|HasAuthority :self ${OWNER})
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ServerTick" :Time 1.0 :bLooping true)))

(event EventTick (DeltaSeconds)
  (CallFunction|EntryBrake)
  (CallFunction|ClientLook))` });
  }
  await compile(ACWATER);
}

// ---------- 6) AC_AshTemperature: Wasser und Nässe einrechnen ----------
// Schreibt StepTemperature und GetFatigueText aus Tools/add_paket6.mjs neu (sonst gleich) und legt GetWaterInfo/GetWetText an.
// ACHTUNG: Tools/add_paket6.mjs schreibt beide Funktionen ohne Wasser – nach einem erneuten Lauf dieses Skript wieder ausführen.
{
  const SURVIVAL = "/Game/Ash/Systems/Survival";
  const TEMP = `${SURVIVAL}/AC_AshTemperature.AC_AshTemperature`;
  const FATIGUE_C = `${SURVIVAL}/AC_AshFatigue.AC_AshFatigue_C`;
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const OWNER = "(Components|GetOwner)";
  const S = (a, b) => `(Utilities|String|Append ${a} ${b})`;
  const ROUND = x => `(Utilities|String|ToString(Integer) (Math|Float|Round ${x}))`;

  await writeFn(TEMP, "GetWaterInfo",
    [["bWater", "bool", "out"], ["WaterTemp", "float", "out"], ["InsulationFactor", "float", "out"], ["SpeedFactor", "float", "out"]],
    `(fn GetWaterInfo ()
  ; Werte des Wasser-Bauteils der Figur (ohne Bauteil: kein Einfluss)
  (bind water (Utilities|Casting|CastToAC_AshWater :Object (Actor|GetComponentbyClass :self ${OWNER} :ComponentClass "${ACWATER_C}"))
    (:then
      (bind (inwater wtemp ifactor sfactor) (Class|ACAshWater|GetTemperatureInfluence :self water))
      (return inwater wtemp ifactor sfactor))
    (:CastFailed
      (return false 0.0 1.0 1.0))))`);

  await writeFn(TEMP, "GetWetText", [["Text", "string", "out"]], `(fn GetWetText ()
  (bind water (Utilities|Casting|CastToAC_AshWater :Object (Actor|GetComponentbyClass :self ${OWNER} :ComponentClass "${ACWATER_C}"))
    (:then
      (bind text (Class|ACAshWater|GetWetnessText :self water))
      (return text))
    (:CastFailed
      (return ""))))`);

  await writeFn(TEMP, "StepTemperature", [["BaseTemp", "float"], ["WeatherMod", "float"]], `(fn StepTemperature (BaseTemp WeatherMod)
  ; wie Tools/add_paket6.mjs, dazu Wasser: im Wasser zählt die Wassertemperatur ohne Wetter und ohne Dach (die Wasserfläche
  ; ist kein Dach), der Körper gleicht SpeedFactor-mal so schnell an; nasse Kleidung wärmt nur mit InsulationFactor
  (bind heat (CallFunction|GetHeatFromSources))
  (bind insulation (CallFunction|GetInsulation))
  (bind sheltered (CallFunction|IsSheltered))
  (bind (inwater wtemp ifactor sfactor) (CallFunction|GetWaterInfo))
  (bind target (Class|BFLAshTemperature|CalcBodyTemperature :BaseTemp (select inwater wtemp BaseTemp) :WeatherMod (select inwater 0.0 WeatherMod)
    :HeatFromSources heat :Insulation (* insulation ifactor) :bSheltered (and sheltered (not inwater))))
  (Variables|Default|SetTargetTemperature target)
  (Variables|Default|SetBodyTemperature (Math|Interpolation|FInterptoConstant :Current (Variables|Default|GetBodyTemperature)
    :Target (Variables|Default|GetTargetTemperature) :DeltaTime 1.0 :InterpSpeed (* ${T("ChangePerSecond")} sfactor)))
  (CallFunction|UpdateState)
  (CallFunction|ReconcileEffects))`);

  await writeFn(TEMP, "GetFatigueText", [["Text", "string", "out"]], `(fn GetFatigueText ()
  ; wie Tools/add_paket6.mjs, dahinter der Nässe-Zusatz
  (bind wet (CallFunction|GetWetText))
  (bind fatigue (Utilities|Casting|CastToAC_AshFatigue :Object (Actor|GetComponentbyClass :self ${OWNER} :ComponentClass "${FATIGUE_C}"))
    (:then
      (return ${S(S('"Müdigkeit "', ROUND("(Class|ACAshFatigue|GetFatigue :self fatigue)")), "wet")}))
    (:CastFailed
      (return wet))))`);
  await compile(TEMP);
}
console.log("ASH-WATER fertig");
