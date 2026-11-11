// Wasser (Plan docs/superpowers/plans/2026-10-04-wasser.md): Blueprint-Logik über Epics Unreal MCP (Blueprint-DSL).
// Editor offen, kein Play, Oberfläche Englisch. Aufruf (Git Bash): MSYS_NO_PATHCONV=1 node Tools/add_water.mjs
// Reihenfolge: Tools/setup_water.py (leere Assets, Bauteile) -> dieses Skript (Variablen, Funktionen) -> setup_water.py
//   (Standardwerte, Speichern) -> Prüfungen Tools/check_water_volumes.py, Tools/check_water_all.sh.
// Mehrfach ausführbar: Funktionen werden jedes Mal neu geschrieben.
// Nur einzelne Abschnitte: Nummern anhängen, z. B. `node Tools/add_water.mjs 2 3 4 5 7` (Crafting Task 10 – Abschnitt 6 schreibt
//   AC_AshTemperature, das gehört P6/Wetter). Ohne Nummern laufen alle.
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
// --only Name1,Name2: nur diese Funktionen neu schreiben (29.10.: AC_AshWater trägt Haken von add_kampf.mjs, ein ganzer
// Abschnitt schriebe fremde Funktionen mit dem alten Stand neu). Variablen werden trotzdem ergänzt.
const ONLY_FN = process.argv.includes("--only") ? process.argv[process.argv.indexOf("--only") + 1].split(",") : null;
const ONLY = process.argv.slice(2).filter((a, i, all) => a !== "--only" && all[i - 1] !== "--only");
const run = n => !ONLY.length || ONLY.includes(String(n));
const CONT_C = "/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent.BP_ContainerComponent_C";
const MGR_C = "/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent.BP_PlayerManagerComponent_C";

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
  if (ONLY_FN && !ONLY_FN.includes(name)) return;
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
if (run(1)) {
  await ensureVars(WATERVOL, [
    ["WaterType", "name", { category: "Ash|Wasser" }], ["WaterQuality", "name", { category: "Ash|Wasser" }],
    ["bDrinkable", "bool", { category: "Ash|Wasser" }], ["WaterTemperatureOverride", "float", { category: "Ash|Wasser" }],
    // 29.10. Wasser-Plugins: Unterwasser-Bild kommt vom Plugin (Oceanology/Riverology), das eigene bleibt aus
    ["bPluginUnderwater", "bool", { category: "Ash|Wasser" }],
    // 29.10. Strömung: Anteil der Schwimm-Eingabe flussabwärts (Blickrichtung der Fläche), 0 = stehendes Wasser
    ["FlowInput", "float", { category: "Ash|Wasser" }],
    // 30.10. Wellen: Oceanology-Gewässer, dessen Wellenhöhe Schwimmer an der Oberfläche mitnimmt (leer = keine Wellen)
    ["WaveSource", { class: "/Script/Oceanology_Plugin.OceanologyWaterParent" }, { category: "Ash|Wasser" }]]);
  await call("compile_blueprint", { blueprint: { refPath: WATERVOL }, warnings_as_errors: false });
}

// ---------- 2) AC_AshWater: Trinken und Behälter füllen (Server) ----------
// Bauteil an BP_AshPlayerCharacter. Die Wasserfläche ruft Interact auf dem Server (ESRPG TryInteract_BPI läuft dort).
// Kurz E = trinken (Durst +DrinkThirst, höchstens alle DrinkSeconds), E mindestens HoldToFill s halten = alle getragenen
// Wasserbehälter füllen (Crafting Task 10, Entscheidungen 06.10.): Trinkschlauch 3, Tonkrug 5, Glasflasche 8 Schlucke
// (ESRPG-Ladungen, MaxCharges in DT_Items; IDs in ContainerIDs). Leere ESRPG-Krüge (Component_Jar) werden dabei volle
// Glasflaschen. Beides nur stehend oder watend. Ein Schluck = einmal benutzen (Sip aus ItemUsed_Server; leer bleibt der Behälter
// im Inventar, Kennzeichen Consumable.Rechargeable wie bei ESRPG-Waffen mit Ladungen). Brunnen/Wasserspeicher: Knopf (Abschnitt 7).
if (run(2)) {
  await ensureVars(ACWATER, [
    ["LastUseTime", "float"], ["PressTime", "float"],
    ["DrinkThirst", "float", { category: "Ash|Tuning" }], ["DrinkSeconds", "float", { category: "Ash|Tuning" }],
    ["SaltThirst", "float", { category: "Ash|Tuning" }],
    ["FillSeconds", "float", { category: "Ash|Tuning" }], ["DrinkReach", "float", { category: "Ash|Tuning" }],
    ["HoldToFill", "float", { category: "Ash|Tuning" }],
    ["ContainerIDs", "name", { container: "ARRAY", category: "Ash|Tuning" }], ["FillStations", "name", { container: "ARRAY", category: "Ash|Tuning" }],
    ["TempCount", "int"], ["TempMin", "int"], ["TempMax", "int"], ["TempJars", "int"],
    // E tippen/halten (09.10.): Server merkt das Wasser des ESRPG-Tastendrucks vor, der Spieler entscheidet tippen/halten
    ["PendingWater", { class: WATERVOL_C }], ["PendingTime", "float"], ["HoldOn", "bool"], ["HoldDone", "bool"], ["HoldStart", "float"],
    // Aufheben unter Wasser (09.10., wa31): diese Wasserfläche lässt beim eigenen Spieler gerade den Blick durch
    ["SeeWater", { class: WATERVOL_C }], ["SeeThrough", "bool"], ["SeeHit", { class: "/Script/Engine.Actor" }]]);
  await call("compile_blueprint", { blueprint: { refPath: ACWATER }, warnings_as_errors: false }).catch(e => console.log("ASH-WATER AC_AshWater Zwischenstand:", String(e).slice(0, 120)));
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const V = n => `(Variables|Default|Get${n})`;
  const OWNER = "(Components|GetOwner)";
  const WATERPARAM = ["Water", { class: WATERVOL_C }];
  const CONT = ["Cont", { class: CONT_C }];
  const MGR = `(Utilities|Casting|CastToBP_PlayerManagerComponent :Object (Actor|GetComponentbyClass :self (Pawn|GetController :self p) :ComponentClass "${MGR_C}"))`;
  const MSG = text => `(Class|BPPlayerManagerComponent|AddEventMessage(Client) :self mgr :Text (Utilities|Text|ToText(String) ${text}) :TextColor "(R=0.400000,G=0.800000,B=1.000000,A=1.000000)")`;
  const LOG = text => `(Development|PrintString :InString ${text} :bPrintToScreen false :bPrintToLog true)`;
  const ISCONT = id => `(>= (Utilities|Array|FindItem ${T("ContainerIDs")} ${id}) 0)`;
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

  await writeFn(ACWATER, "Note", [["Text", "string"]], `(fn Note (Text)
  ; Server: kurze Meldung beim Spieler (29.10., Meerwasser)
  (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (bind mgr ${MGR}
        (:then
          ${MSG("Text")})
        (:CastFailed)))
    (:CastFailed)))`);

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
  ; Ufer-Animation (add_kampf.mjs hängt sie sonst vorn ein und erkennt sie hier als vorhanden)
  (CallFunction|UferTrinkenAnim :Water Water)
  (bind ok (CallFunction|CanUseWater :Water Water))
  (if ok
    (Variables|Default|SetLastUseTime (Utilities|Time|GetGameTimeinSeconds))
    (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
      (:then
        ; Meerwasser (Entscheidung 04.10.): macht durstiger statt den Durst zu stillen
        (if (== (Class|BPAshWaterVolume|GetWaterType :self Water) "Meer")
          (State|ChangeThirst :self ch :Value ${T("SaltThirst")} :Percent false)
          (CallFunction|Note :Text "Salzwasser – davon wirst du nur durstiger.")
          (else
            (State|ChangeThirst :self ch :Value ${T("DrinkThirst")} :Percent false))))
      ; keine Animation: kommt mit dem Animations-Kapitel (05.10. kurz eingebaut und auf Wunsch wieder entfernt – die ESRPG-Zeile
      ; Use_Drink aus DT_Animations_Player ist für das Jess-Skelett; für die MetaHuman-Figur gilt DT_AshAnimations_Player)
      (:CastFailed))))`);

  await writeFn(ACWATER, "FillIn", [CONT], `(fn FillIn (Cont)
  ; Server: jeden Wasserbehälter in Cont ganz füllen; TempCount zählt die, die vorher nicht voll waren
  (for i (range 80)
    (bind item (Container|Items|GetItem :self Cont :Slot i))
    (bind c (ItemsLibrary|Property|GetItemCharges :Item item))
    (bind mx (ItemsLibrary|Property|GetItemMaxCharges :Item item))
    (if (and (ItemsLibrary|State|ItemIsValid item) (and ${ISCONT("(ItemsLibrary|Property|GetItemID item)")} (< c mx)))
      (Container|Items|SetItem Cont i (ItemsLibrary|Utility|Calculations|SetItemCharges item mx))
      (Variables|Default|SetTempCount (+ ${V("TempCount")} 1)))))`);

  await writeFn(ACWATER, "ConvertJars", [["Inv", { class: CONT_C }]], `(fn ConvertJars (Inv)
  ; Server: leere ESRPG-Krüge (Component_Jar) werden volle Glasflaschen (Usable_WaterJar, Stapel 1: je Krug ein Platz).
  ; Anzahl erst merken – die Abfrage ist ein reiner Knoten und ergäbe nach dem Entfernen 0
  (Variables|Default|SetTempJars (Utilities|Map|Find (Container|Items|GetItemList :self Inv) "Component_Jar"))
  (if (> ${V("TempJars")} 0)
    (Container|Items|RemoveRequiredItems :self Inv :RequiredItems (Utilities|Array|MakeArray ${MAKE('"Component_Jar"', V("TempJars"))}))
    (Container|Items|TryAddItemsorDrop :self Inv :Items (Utilities|Array|MakeArray ${MAKE('"Usable_WaterJar"', V("TempJars"))}))
    (Variables|Default|SetTempCount (+ ${V("TempCount")} ${V("TempJars")}))))`);

  await writeFn(ACWATER, "FillAll", [["Count", "int", "out"]], `(fn FillAll ()
  ; Server: alle Wasserbehälter in Inventar und Schnellleiste ganz füllen, leere Krüge umwandeln; Rückgabe = wie viele
  (Variables|Default|SetTempCount 0)
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
    (:then
      (bind inv (Class|BPCharacterPlayer|GetInventoryContainer :self ch))
      (CallFunction|FillIn :Cont inv)
      (bind hb (Utilities|Casting|CastToBP_ContainerComponent :Object (Class|BPCharacterPlayer|GetHotbarContainer :self ch))
        (:then
          (CallFunction|FillIn :Cont hb)
          (CallFunction|ConvertJars :Inv inv)
          (return ${V("TempCount")}))
        (:CastFailed
          (CallFunction|ConvertJars :Inv inv)
          (return ${V("TempCount")}))))
    (:CastFailed
      (return 0))))`);

  await writeFn(ACWATER, "FillNote", [["Count", "int"]], `(fn FillNote (Count)
  ; Server: Meldung beim Spieler nach dem Füllen
  ${LOG(`(Utilities|String|Append "ASH-FILL gefüllt: " (Utilities|String|ToString(Integer) Count))`)}
  (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (bind mgr ${MGR}
        (:then
          (if (> Count 0)
            ${MSG('"Behälter gefüllt."')}
            (else
              ${MSG('"Du hast keinen leeren Behälter dabei."')})))
        (:CastFailed)))
    (:CastFailed)))`);

  await writeFn(ACWATER, "Sip", [CONT, ["Slot", "int"], ["bSip", "bool", "out"]], `(fn Sip (Cont Slot)
  ; Server, aus BP_AshPlayerCharacter.ItemUsed_Server nach dem Trinken: Wasserbehälter verliert einen Schluck und bleibt liegen
  ; (eigener Abzug statt ESRPG ConsumeItem – dessen Verhalten bei Ladungen ist aus dem Graphen nicht sicher ablesbar)
  (bind item (Container|Items|GetItem Cont Slot))
  (bind c (ItemsLibrary|Property|GetItemCharges :Item item))
  (if ${ISCONT("(ItemsLibrary|Property|GetItemID item)")}
    (Container|Items|SetItem Cont Slot (ItemsLibrary|Utility|Calculations|SetItemCharges item (Math|Integer|Max(Integer) (- c 1) 0)))
    (return true)
    (else
      (return false))))`);

  await writeFn(ACWATER, "FillContainers", [WATERPARAM], `(fn FillContainers (Water)
  ; E halten am Wasser: alle getragenen Behälter füllen (Entscheidung 06.10.)
  (bind ok (CallFunction|CanUseWater :Water Water))
  (if ok
    ; Meerwasser (29.10.): kein Füllen, keine Animation
    (if (== (Class|BPAshWaterVolume|GetWaterType :self Water) "Meer")
      (CallFunction|Note :Text "Meerwasser taugt nicht für deine Behälter.")
      (else
        ; Ufer-Animation (add_kampf.mjs) vor dem Merken der Nutzung – sie prüft selbst CanUseWater
        (CallFunction|UferFuellenAnim :Water Water)
        (Variables|Default|SetLastUseTime (Utilities|Time|GetGameTimeinSeconds))
        (bind n (CallFunction|FillAll))
        (CallFunction|FillNote :Count n)))))`);

  await writeFn(ACWATER, "Interact", [WATERPARAM, ["bRelease", "bool"]], `(fn Interact (Water bRelease)
  ; Server, von der Wasserfläche. ESRPG schickt pro E-Druck genau EIN Signal (kein Loslassen, 09.10. gemessen). Darum:
  ; erstes Signal = Wasser vormerken; zweites Signal binnen 2 s (vom Spieler bei kurzem Tippen, ClientHold) = trinken.
  ; Halten füllt über ServerFill (FillAtStation nimmt das vorgemerkte Wasser).
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (if (and (== (Variables|Default|GetPendingWater) Water) (< (- now (Variables|Default|GetPendingTime)) 2.0))
    (Variables|Default|SetPendingTime -100.0)
    (CallFunction|Drink :Water Water)
    (else
      (Variables|Default|SetPendingWater Water)
      (Variables|Default|SetPendingTime now))))`);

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
  await writeFn(ACWATER, "ScanCharges", [CONT, ["ItemID", "name"]], `(fn ScanCharges (Cont ItemID)
  ; nur für Prüfungen: Anzahl, kleinste und größte Schluckzahl eines Gegenstands in Cont (in TempCount/TempMin/TempMax)
  (for i (range 80)
    (bind item (Container|Items|GetItem :self Cont :Slot i))
    (if (and (ItemsLibrary|State|ItemIsValid item) (== (ItemsLibrary|Property|GetItemID item) ItemID))
      (bind c (ItemsLibrary|Property|GetItemCharges :Item item))
      (Variables|Default|SetTempCount (+ ${V("TempCount")} (ItemsLibrary|Property|GetItemAmount item)))
      (Variables|Default|SetTempMin (Math|Integer|Min(Integer) ${V("TempMin")} c))
      (Variables|Default|SetTempMax (Math|Integer|Max(Integer) ${V("TempMax")} c)))))`);
  await writeFn(ACWATER, "DebugChargesIn", [CONT, ["ItemID", "name"], ["Count", "int", "out"], ["MinCharges", "int", "out"], ["MaxCharges", "int", "out"]], `(fn DebugChargesIn (Cont ItemID)
  ; nur für Prüfungen: (Anzahl, kleinste, größte Schluckzahl) eines Gegenstands in einem Behälter; ohne Treffer (0, 9999, -1)
  (Variables|Default|SetTempCount 0)
  (Variables|Default|SetTempMin 9999)
  (Variables|Default|SetTempMax -1)
  (CallFunction|ScanCharges :Cont Cont :ItemID ItemID)
  (return ${V("TempCount")} ${V("TempMin")} ${V("TempMax")}))`);
  await writeFn(ACWATER, "DebugCharges", [["ItemID", "name"], ["Count", "int", "out"], ["MinCharges", "int", "out"], ["MaxCharges", "int", "out"]], `(fn DebugCharges (ItemID)
  ; nur für Prüfungen: wie DebugChargesIn über Inventar und Schnellleiste der Figur (läuft auch im Fenster des Mitspielers)
  (Variables|Default|SetTempCount 0)
  (Variables|Default|SetTempMin 9999)
  (Variables|Default|SetTempMax -1)
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
    (:then
      (CallFunction|ScanCharges :Cont (Class|BPCharacterPlayer|GetInventoryContainer :self ch) :ItemID ItemID)
      (bind hb (Utilities|Casting|CastToBP_ContainerComponent :Object (Class|BPCharacterPlayer|GetHotbarContainer :self ch))
        (:then
          (CallFunction|ScanCharges :Cont hb :ItemID ItemID)
          (return ${V("TempCount")} ${V("TempMin")} ${V("TempMax")}))
        (:CastFailed
          (return ${V("TempCount")} ${V("TempMin")} ${V("TempMax")}))))
    (:CastFailed
      (return 0 9999 -1))))`);
  await writeFn(ACWATER, "DebugGiveCharged", [["ItemID", "name"], ["Charges", "int"], ["bHotbar", "bool"]], `(fn DebugGiveCharged (ItemID Charges bHotbar)
  ; nur für Prüfungen (Server): einen Gegenstand mit Schluckzahl (-1 = voll) ins Inventar oder in die Schnellleiste
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object ${OWNER})
    (:then
      (bind item (Utilities|Struct|MakeSTRItem (ItemsLibrary|Utility|Transformations|ItemIDToHandle :ItemID ItemID) 1 Charges -1 -1))
      (if bHotbar
        (bind hb (Utilities|Casting|CastToBP_ContainerComponent :Object (Class|BPCharacterPlayer|GetHotbarContainer :self ch))
          (:then
            (Container|Items|TryAddItemsorDrop :self hb :Items (Utilities|Array|MakeArray item)))
          (:CastFailed))
        (else
          (Container|Items|TryAddItemsorDrop :self (Class|BPCharacterPlayer|GetInventoryContainer :self ch) :Items (Utilities|Array|MakeArray item)))))
    (:CastFailed)))`);
  await writeFn(ACWATER, "DebugGiveChargedTo", [CONT, ["ItemID", "name"], ["Charges", "int"]], `(fn DebugGiveChargedTo (Cont ItemID Charges)
  ; nur für Prüfungen (Server): einen Gegenstand mit Schluckzahl in einen beliebigen Behälter (z. B. Werkbank)
  (Container|Items|TryAddItemsorDrop :self Cont :Items (Utilities|Array|MakeArray (Utilities|Struct|MakeSTRItem (ItemsLibrary|Utility|Transformations|ItemIDToHandle :ItemID ItemID) 1 Charges -1 -1))))`);
  // noch nicht streng kompilieren: ServerTick ruft GetDryRate, das erst Abschnitt 5 anlegt (strenger Lauf dort am Ende)
  await call("compile_blueprint", { blueprint: { refPath: ACWATER }, warnings_as_errors: false }).catch(e => console.log("ASH-WATER AC_AshWater Zwischenstand:", String(e).slice(0, 160)));
}

// ---------- 3) BP_AshWaterVolume: Kollision der Fläche + Interaktion ----------
if (run(3)) {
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
  (return (Utilities|Text|ToText(String) "Trinken (halten: Behälter füllen)")))` });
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
// ---------- 4) BP_AshPlayerCharacter: Benutzen (Baupläne, Behälter mit Schlucken) ----------
// Überschreibt ESRPG BP_Character_Player.ItemUsed_Server (Server; läuft, wenn ein Gegenstand benutzt wurde). Inhalt wie das
// Original (04.10.2026 abgelesen: Fähigkeit des Gegenstands auslösen, Verbrauchbares verbrauchen), dazu vor dem Verbrauch
// AC_AshProfessions.OnPlanUsed(ID) (Bauplan lernen; bekannt -> nicht verbrauchen, Crafting 06.10.) und eine Sperre für leere
// Behälter (Schlucke 0, wie ESRPG TryUseItem mit ItemHasCharges). Seit Crafting Task 10 kommt kein leerer Krug mehr zurück:
// Wasserbehälter verlieren einen Schluck (AC_AshWater.Sip) und werden nicht verbraucht. Eintrag in docs/esrpg-changes.md. Ändert ESRPG die Funktion, hier nachziehen.
if (run(4)) {
  if (!(await graphNames(PLAYER)).includes("ItemUsed_Server")) await call("add_function_graph", { blueprint: { refPath: PLAYER }, graph_name: "ItemUsed_Server" });
  const graph = { refPath: `${PLAYER}:ItemUsed_Server` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(fn ItemUsed_Server ()
  (bind cont (Variables|State|Interactions|GetInteractionItemContainer))
  (bind slot (Variables|State|Interactions|GetInteractionItemSlot))
  (bind item (Container|Items|GetItem cont slot))
  (if (and (> (ItemsLibrary|Property|GetItemMaxCharges :Item item) 0) (<= (ItemsLibrary|Property|GetItemCharges :Item item) 0))
    (return false)
    (else
      (bind ok (Abilities|TrytoUseAbility (Variables|Default|GetAbilitySystemComponent) (ItemsLibrary|Property|GetItemAbilityHandle item) (ItemsLibrary|Property|GetItemUseAbility item)))
      (if ok
        (bind keep (Class|ACAshProfessions|OnPlanUsed :self (Variables|Default|GetAshProfessions) :ItemID (ItemsLibrary|Property|GetItemID item)))
        (bind sip (Class|ACAshWater|Sip :self (Variables|Default|GetAshWater) :Cont cont :Slot slot))
        (if (and (ItemsLibrary|State|ItemIsConsumable item) (not (or keep sip)))
          (Interfaces|BPIPlayer|ItemsAndResources|TrytoConsumeItemBPI(Message) (Pawn|GetController) cont slot)
          (return true)
          (else
            (return true)))
        (else
          (return false))))))` });
  await compile(PLAYER);
  console.log("ASH-WATER ItemUsed_Server:", await call("read_graph_dsl", { graph }));
  // seit Task 10 ungenutzt (erst entfernen, wenn ItemUsed_Server und Interact sie nicht mehr aufrufen)
  for (const g of ["OnItemUsed", "FillJar"]) if ((await graphNames(ACWATER)).includes(g)) {
    await call("remove_function_graph", { blueprint: { refPath: ACWATER }, graph_name: g });
    console.log(`ASH-WATER AC_AshWater.${g} entfernt`);
  }
}

// ---------- 5) AC_AshWater: Nässe, Wasser erkennen, Einfluss auf die Temperatur ----------
// Der Server prüft einmal je Sekunde: schwimmt die Figur -> 100 % nass; watet sie (Wasser über den Füßen, Strahl auf die
// Wasserfläche wie ESRPG CheckSwimming) -> +WadeWetnessPerSecond bis WadeWetnessMax; sonst trocknet sie (100 % in
// DrySeconds, in der Wärme eines Feuers in DrySecondsAtFire). Wetness und bInWater replizieren (Anzeige beim Mitspieler).
// Regen ändert die Nässe hier noch nicht (kommt mit Wetter Schritt 4 an denselben Wert).
if (run(5)) {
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
    // 29.10. Schwimm-Ton (WaterFx); StrokeCount zählt die Platscher dieses Rechners (für Prüfungen)
    ["NextStrokeTime", "float"], ["StrokeCount", "int"], ["StrokeSeconds", "float", { category: "Ash|Tuning" }],
    ["StrokeMinSpeed", "float", { category: "Ash|Tuning" }], ["FxSurfaceDepth", "float", { category: "Ash|Tuning" }],
    // 30.10. Auf den Wellen treiben (WaveBob): aktueller Versatz des Körpers in cm
    ["WaveBobOffset", "float"], ["WaveBobMax", "float", { category: "Ash|Tuning" }], ["WaveBobMaxDepth", "float", { category: "Ash|Tuning" }],
    ["WaveBobSpeed", "float", { category: "Ash|Tuning" }],
    // 30.10. Wasser-Effekte (Easy-Swim-Spritzer, Oceanology-Blasen); EntryFxCount/BubbleCount zählen für Prüfungen
    ["EntrySplashSpeed", "float", { category: "Ash|Tuning" }], ["EntryFxScale", "float", { category: "Ash|Tuning" }],
    ["StrokeFxScale", "float", { category: "Ash|Tuning" }], ["BubbleDepth", "float", { category: "Ash|Tuning" }],
    ["BubblesFx", { class: "/Script/Niagara.NiagaraComponent" }], ["bBubbles", "bool"], ["EntryFxCount", "int"], ["BubbleCount", "int"],
    // 30.10. nasse Haut (WetLook): zuletzt angewandte Nässe, Haut-Rauheit und -Glanz bei 100 % nass (Faktoren)
    ["LastWetLook", "float"], ["WetSkinRoughness", "float", { category: "Ash|Tuning" }], ["WetSkinSpecular", "float", { category: "Ash|Tuning" }],
    ["bCameraUnderwater", "bool"],
    ["UnderwaterDistort", "float", { category: "Ash|Tuning" }], ["UnderwaterBlur", "float", { category: "Ash|Tuning" }],
    ["UnderwaterMaxDark", "float", { category: "Ash|Tuning" }], ["UnderwaterSurfaceMargin", "float", { category: "Ash|Tuning" }],
    ["LeakIDs", "name", { container: "ARRAY", category: "Ash|Tuning" }], ["LeakSeconds", "float", { category: "Ash|Tuning" }],
    ["LeakOffset", "float"], ["LastLeakPeriod", "int"]]);
  // Wasserfläche: Unterwasser-Aussehen je Instanz (Vorgaben je Wassertyp: Tools/water_presets.py)
  await ensureVars(WATERVOL, [
    ["UnderwaterTint", { refPath: "/Script/CoreUObject.LinearColor" }, { category: "Ash|Wasser" }],
    ["UnderwaterVisibility", "float", { category: "Ash|Wasser" }], ["UnderwaterDarkPerMeter", "float", { category: "Ash|Wasser" }]]);
  await call("compile_blueprint", { blueprint: { refPath: WATERVOL }, warnings_as_errors: false }).catch(e => console.log("ASH-WATER BP_AshWaterVolume Zwischenstand:", String(e).slice(0, 120)));
  await call("compile_blueprint", { blueprint: { refPath: ACWATER }, warnings_as_errors: false }).catch(e => console.log("ASH-WATER AC_AshWater Zwischenstand:", String(e).slice(0, 120)));
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const V = n => `(Variables|Default|Get${n})`;
  const OWNER = "(Components|GetOwner)";
  const FX = "/Game/Vendor/EasySwim/WaterVisuals/EpicContent";   // 30.10. aus dem Lager (Easy Swim, gekauft), nur die Effekte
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

  // ----- Leck-Uhr der Trinkschläuche (Crafting Task 10, Entscheidung S7even 06.10.: gemeinsamer Takt) -----
  // Alle LeakSeconds (40 min) verliert jeder Trinkschlauch (LeakIDs) überall einen Schluck: Inventar, Schnellleiste, Truhen,
  // Stationen, Brunnen, schlafende Figuren – alle BP_ContainerComponent aller Actors. Am Boden liegende Schläuche (BP_Item) nicht.
  // Es zählt nur die Figur des ersten Spielers auf dem Server (Host), damit kein Schluck doppelt abgeht. Uhr = Spielzeit +
  // LeakOffset; Abschnitt = ganze LeakSeconds. Ein frisch gefüllter Schlauch hält so 80–120 statt genau 120 Minuten.
  const MGR = `(Utilities|Casting|CastToBP_PlayerManagerComponent :Object (Actor|GetComponentbyClass :self (Pawn|GetController :self p) :ComponentClass "${MGR_C}"))`;
  const MSG = text => `(Class|BPPlayerManagerComponent|AddEventMessage(Client) :self mgr :Text (Utilities|Text|ToText(String) ${text}) :TextColor "(R=0.400000,G=0.800000,B=1.000000,A=1.000000)")`;
  const LOG = text => `(Development|PrintString :InString ${text} :bPrintToScreen false :bPrintToLog true)`;
  const CONT = ["Cont", { class: CONT_C }];
  await writeFn(ACWATER, "LeakIn", [CONT, ["Sips", "int"]], `(fn LeakIn (Cont Sips)
  ; Server: jeder Trinkschlauch in Cont verliert Sips Schlucke, nicht unter 0
  (for i (range 80)
    (bind item (Container|Items|GetItem :self Cont :Slot i))
    (bind c (ItemsLibrary|Property|GetItemCharges :Item item))
    (if (and (ItemsLibrary|State|ItemIsValid item) (and (>= (Utilities|Array|FindItem ${T("LeakIDs")} (ItemsLibrary|Property|GetItemID item)) 0) (> c 0)))
      (Container|Items|SetItem Cont i (ItemsLibrary|Utility|Calculations|SetItemCharges item (- c (Math|Integer|Min(Integer) c Sips)))))))`);
  await writeFn(ACWATER, "LeakSweep", [["Sips", "int"]], `(fn LeakSweep (Sips)
  ; Server: alle Behälter aller Actors (läuft nur alle LeakSeconds, darum darf die Suche über alle Actors gehen)
  ${LOG(`(Utilities|String|Append "ASH-LEAK Trinkschläuche verlieren Schlucke: " (Utilities|String|ToString(Integer) Sips))`)}
  (for a (Actor|GetAllActorsOfClass :ActorClass "/Script/Engine.Actor")
    (for c (Actor|GetComponentsByClass :self a :ComponentClass "${CONT_C}")
      (bind cont (Utilities|Casting|CastToBP_ContainerComponent :Object c)
        (:then
          (CallFunction|LeakIn :Cont cont :Sips Sips))
        (:CastFailed)))))`);
  await writeFn(ACWATER, "LeakTick", [], `(fn LeakTick ()
  ; Server, je Sekunde (aus ServerTick): nur die Figur des ersten Spielers zählt die gemeinsame Uhr
  (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (if (== (Pawn|GetController :self p) (Game|GetPlayerController :PlayerIndex 0))
        (bind period (Math|Float|Floor (/ (+ (Utilities|Time|GetGameTimeinSeconds) ${V("LeakOffset")}) (Math|Float|Max(Float) ${T("LeakSeconds")} 1.0))))
        (if (and (>= ${V("LastLeakPeriod")} 0) (> period ${V("LastLeakPeriod")}))
          (CallFunction|LeakSweep :Sips (- period ${V("LastLeakPeriod")}))
          (Variables|Default|SetLastLeakPeriod period)
          (else
            (Variables|Default|SetLastLeakPeriod period)))))
    (:CastFailed)))`);
  await writeFn(ACWATER, "DebugSetLeakClock", [["Seconds", "float"]], `(fn DebugSetLeakClock (Seconds)
  ; nur für Prüfungen (Server, am Bauteil des Hosts): die Leck-Uhr steht ab jetzt auf Seconds
  (Variables|Default|SetLeakOffset (- Seconds (Utilities|Time|GetGameTimeinSeconds))))`);

  // ----- Brunnen und Wasserspeicher: Knopf „Behälter füllen“ (Abschnitt 7, Entscheidung S7even 06.10.) -----
  await writeFn(ACWATER, "FillAtStation", [], `(fn FillAtStation ()
  ; Server: E am Wasser gehalten (ClientHold, binnen 5 s nach dem vorgemerkten ESRPG-Tastendruck) -> an diesem Wasser füllen.
  ; Sonst: ist ein Stationsfenster offen, dessen Rezeptliste in FillStations steht (Brunnen, Wasserspeicher), alle getragenen
  ; Behälter füllen
  ${LOG('"ASH-FILL Server: Füllen angefragt"')}
  (bind pw (Variables|Default|GetPendingWater))
  (if (and (Utilities|IsValidClass (Utilities|GetClass pw)) (< (- (Utilities|Time|GetGameTimeinSeconds) (Variables|Default|GetPendingTime)) 5.0))
    (Variables|Default|SetPendingTime -100.0)
    (CallFunction|FillContainers :Water pw)
    (return))
  (bind p (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (bind mgr ${MGR}
        (:then
          (bind cc (Class|BPPlayerManagerComponent|GetCurrentCraftingComponent :self mgr))
          (Utilities|IsValid cc
            (:"Is Valid"
              (bind (lt lrow) (Utilities|Struct|BreakDataTableRowHandle (Class|BPCraftingComponent|GetCraftingListHandle :self cc)))
              (if (>= (Utilities|Array|FindItem ${T("FillStations")} lrow) 0)
                (bind n (CallFunction|FillAll))
                (CallFunction|FillNote :Count n)
                (else
                  ${MSG('"Behälter füllen geht nur am Brunnen oder am Wasserspeicher."')})))
            (:"Is Not Valid"
              ${MSG('"Öffne einen Brunnen oder Wasserspeicher (E) und klicke dort auf „Behälter füllen“."')})))
        (:CastFailed)))
    (:CastFailed)))`);

  await writeFn(ACWATER, "ServerTick", [], `(fn ServerTick ()
  ; einmal je Sekunde auf dem Server (Timer aus BeginPlay)
  (CallFunction|LeakTick)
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

  await writeFn(ACWATER, "RiverCurrent", [], `(fn RiverCurrent ()
  ; 29.10. Strömung, jedes Bild (aus EntryBrake), nur beim steuernden Spieler: schwimmt die Figur in Wasser mit FlowInput > 0,
  ; kommt FlowInput als Bewegungs-Eingabe in Blickrichtung der Wasserfläche (flussabwärts) dazu. Als Eingabe geht sie mit der
  ; Bewegung an den Server (Koop ohne Korrekturen). Treiben = FlowInput × Schwimmtempo, gegen den Strom entsprechend langsamer.
  (bind ch (Utilities|Casting|CastToCharacter :Object ${OWNER})
    (:then
      (if (and (Pawn|IsLocallyControlled :self ch) (Movement|IsSwimming :self (Class|Character|GetCharacterMovement :self ch)))
        (bind loc (Transformation|GetActorLocation :self ch))
        (bind (hit found) (Collision|LineTraceByChannel
          :Start (+ loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 400.0))
          :End (- loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 100.0))
          :TraceChannel "TraceTypeQuery3"))
        (if found
          (bind (b0 b1 t d hloc ip n inn pm actor) (Collision|BreakHitResult hit))
          (bind w (Utilities|Casting|CastToBP_AshWaterVolume :Object actor)
            (:then
              (bind f (Class|BPAshWaterVolume|GetFlowInput :self w))
              (if (> f 0.0)
                (Pawn|Input|AddMovementInput :self ch :WorldDirection (Transformation|GetActorForwardVector :self w) :ScaleValue f)))
            (:CastFailed)))))
    (:CastFailed)))`);

  await writeFn(ACWATER, "WaterFx", [], `(fn WaterFx ()
  ; 29.10. Schwimm-Ton, jedes Bild (aus EntryBrake) auf jedem Rechner – nur Ton, nichts repliziert, den Schwimm-Modus der anderen
  ; Figuren kennt jeder Rechner aus der Bewegung. Schwimmt die Figur schneller als StrokeMinSpeed, alle StrokeSeconds (schneller
  ; geschwommen öfter, leicht zufällig) ein Platschen am Wasserspiegel (Riverology), aber nur an der Oberfläche: Spiegel höchstens
  ; FxSurfaceDepth cm über der Körpermitte. Den Platscher beim Hineinfallen spielt ESRPG (FallIntoWater, ab 3 m/s).
  ; 30.10.: dazu ein kleiner Spritzer (Easy Swim P_SmallSplash, StrokeFxScale).
  (bind ch (Utilities|Casting|CastToCharacter :Object ${OWNER})
    (:then
      (bind cm (Class|Character|GetCharacterMovement :self ch))
      (bind speed (Math|Vector|VectorLengthXY (Class|MovementComponent|GetVelocity :self cm)))
      (bind now (Utilities|Time|GetGameTimeinSeconds))
      (if (and (Movement|IsSwimming :self cm) (and (> speed ${T("StrokeMinSpeed")}) (>= now ${V("NextStrokeTime")})))
        (bind loc (Transformation|GetActorLocation :self ch))
        (Variables|Default|SetNextStrokeTime (+ now (* (* ${T("StrokeSeconds")} (Math|Float|Clamp(Float) (/ 150.0 speed) 0.5 1.5)) (Math|Random|RandomFloatinRange 0.85 1.15))))
        (bind (hit found) (Collision|LineTraceByChannel
          :Start (+ loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 400.0))
          :End (- loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 100.0))
          :TraceChannel "TraceTypeQuery3"))
        (if found
          (bind (b0 b1 t d hloc ip n inn pm actor) (Collision|BreakHitResult hit))
          (bind sz (- (.z hloc) ${T("SurfaceTopOffset")}))
          (if (< (- sz (.z loc)) ${T("FxSurfaceDepth")})
            (Variables|Default|SetStrokeCount (+ ${V("StrokeCount")} 1))
            (Effects|SpawnEmitteratLocation :EmitterTemplate "${FX}/P_SmallSplash.P_SmallSplash"
              :Location (Math|Vector|MakeVector :X (.x loc) :Y (.y loc) :Z sz) :Scale (Math|Vector|MakeVector :X ${T("StrokeFxScale")} :Y ${T("StrokeFxScale")} :Z ${T("StrokeFxScale")}))
            (Audio|PlaySoundatLocation :Sound "/Riverology_Plugin/Structure/Audio/Cue/Cue_Water_Splash_Touch_Cue.Cue_Water_Splash_Touch_Cue"
              :Location (Math|Vector|MakeVector :X (.x loc) :Y (.y loc) :Z sz)
              :AttenuationSettings "/Game/EasySurvivalRPG/Audio/Attenuations/SA_Attenuation_Default.SA_Attenuation_Default")))))
    (:CastFailed)))`);

  await writeFn(ACWATER, "GetWaveOffset", [["Offset", "float", "out"]], `(fn GetWaveOffset ()
  ; 30.10. Wellenhöhe gegenüber dem ruhigen Spiegel (cm) an der Figur, nur beim steuernden Spieler, schwimmend und höchstens
  ; WaveBobMaxDepth cm unter dem Spiegel (Körpermitte); sonst 0. Die Wellen rechnet das Oceanology-Gewässer der Wasserfläche
  ; (WaveSource) mit seiner eigenen Uhr – also so, wie dieser Rechner sie gerade zeichnet.
  (bind ch (Utilities|Casting|CastToCharacter :Object ${OWNER})
    (:then
      (if (and (Pawn|IsLocallyControlled :self ch) (Movement|IsSwimming :self (Class|Character|GetCharacterMovement :self ch)))
        (bind loc (Transformation|GetActorLocation :self ch))
        (bind (hit found) (Collision|LineTraceByChannel
          :Start (+ loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 400.0))
          :End (- loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 100.0))
          :TraceChannel "TraceTypeQuery3"))
        (if found
          (bind (b0 b1 t d hloc ip n inn pm actor) (Collision|BreakHitResult hit))
          (bind w (Utilities|Casting|CastToBP_AshWaterVolume :Object actor)
            (:then
              (bind src (Class|BPAshWaterVolume|GetWaveSource :self w))
              (bind sz (- (.z hloc) ${T("SurfaceTopOffset")}))
              (Utilities|IsValid src
                (:"Is Valid"
                  (if (< (- sz (.z loc)) ${T("WaveBobMaxDepth")})
                    (bind h (.z (Waves|GetWaveHeightatLocation :self (Class|OceanologyWaterParent|GetWaveSolver :self src) :Location loc)))
                    (return (Math|Float|Clamp(Float) (- h sz) (* -1.0 ${T("WaveBobMax")}) ${T("WaveBobMax")}))
                    (else
                      (return 0.0))))
                (:"Is Not Valid"
                  (return 0.0))))
            (:CastFailed
              (return 0.0)))
          (else
            (return 0.0)))
        (else
          (return 0.0))))
    (:CastFailed
      (return 0.0))))`);

  await writeFn(ACWATER, "WaveBob", [], `(fn WaveBob ()
  ; 30.10. Auf den Wellen treiben, jedes Bild (aus EntryBrake): der Körper (und mit ihm die Kamera an den Augen) folgt beim
  ; steuernden Spieler weich der Wellenhöhe (GetWaveOffset). Nur das Bild: die Kapsel und damit Schwimmen, Luft und Netz bleiben
  ; unberührt. Mitspieler sehen die Figur auf ruhiger Höhe (deren Körper glättet die Bewegungs-Übertragung, ein Versatz dort
  ; würde ruckeln). Ohne Welle bleibt der Körper ganz unberührt.
  (bind target (CallFunction|GetWaveOffset))
  (bind cur (Math|Interpolation|FInterpTo :Current ${V("WaveBobOffset")} :Target target :DeltaTime (Utilities|Time|GetWorldDeltaSeconds) :InterpSpeed ${T("WaveBobSpeed")}))
  (bind next (select (and (== target 0.0) (< (Math|Float|Absolute(Float) cur) 0.5)) 0.0 cur))
  ; erst den Körper setzen, dann den Wert merken: next ist ein reiner Knoten und rechnet nach dem Merken einen Schritt weiter
  (if (or (!= next 0.0) (!= ${V("WaveBobOffset")} 0.0))
    (bind ch (Utilities|Casting|CastToCharacter :Object ${OWNER})
      (:then
        (Transformation|SetRelativeLocation :self (Class|Character|GetMesh :self ch)
          :NewLocation (+ (Character|GetBaseTranslationOffset :self ch) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z next)))
        (Variables|Default|SetWaveBobOffset next))
      (:CastFailed))))`);

  await writeFn(ACWATER, "EntrySplash", [["Velocity", { refPath: "/Script/CoreUObject.Vector" }]], `(fn EntrySplash (Velocity)
  ; 30.10. Spritzer beim Hineinspringen, auf jedem Rechner (nur Bild): im Bild des Wechsels ins Schwimmen (bEnterWater) bei
  ; Fallgeschwindigkeit über EntrySplashSpeed (wie der Ton von ESRPG FallIntoWater) Easy Swim P_BigSplash am Wasserspiegel.
  (if (and ${V("EnterWater")} (< (.z Velocity) (* -1.0 ${T("EntrySplashSpeed")})))
    (bind loc (Transformation|GetActorLocation :self ${OWNER}))
    (bind (hit found) (Collision|LineTraceByChannel
      :Start (+ loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 400.0))
      :End (- loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 100.0))
      :TraceChannel "TraceTypeQuery3"))
    (if found
      (bind (b0 b1 t d hloc ip n inn pm actor) (Collision|BreakHitResult hit))
      (Variables|Default|SetEntryFxCount (+ ${V("EntryFxCount")} 1))
      (Effects|SpawnEmitteratLocation :EmitterTemplate "${FX}/P_BigSplash.P_BigSplash"
        :Location (Math|Vector|MakeVector :X (.x loc) :Y (.y loc) :Z (- (.z hloc) ${T("SurfaceTopOffset")}))
        :Scale (Math|Vector|MakeVector :X ${T("EntryFxScale")} :Y ${T("EntryFxScale")} :Z ${T("EntryFxScale")})))))`);

  await writeFn(ACWATER, "DiveBubbles", [], `(fn DiveBubbles ()
  ; 30.10. Blasen beim Tauchen, jedes Bild auf jedem Rechner (nur Bild): liegt der Kopf schwimmend mehr als BubbleDepth cm unter
  ; dem Spiegel, hängen Oceanology-Kopfblasen (NS_Head_Bubbles) am Kopf; taucht er auf, verschwinden sie.
  (bind ch (Utilities|Casting|CastToCharacter :Object ${OWNER})
    (:then
      (bind head (Transformation|GetSocketLocation :self (Class|Character|GetMesh :self ch) :InSocketName "head"))
      (bind (hit found) (Collision|LineTraceByChannel
        :Start (+ head (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 400.0))
        :End head
        :TraceChannel "TraceTypeQuery3"))
      (bind (b0 b1 t d hloc ip n inn pm actor) (Collision|BreakHitResult hit))
      (bind under (and (Movement|IsSwimming :self (Class|Character|GetCharacterMovement :self ch))
                       (and found (> (- (- (.z hloc) ${T("SurfaceTopOffset")}) (.z head)) ${T("BubbleDepth")}))))
      (if (and under (not ${V("Bubbles")}))
        (Variables|Default|SetBubbles true)
        (Variables|Default|SetBubbleCount (+ ${V("BubbleCount")} 1))
        (Variables|Default|SetBubblesFx (Niagara|SpawnSystemAttached :SystemTemplate "/Oceanology_Plugin/Effects/Particles/Water/NS_Head_Bubbles.NS_Head_Bubbles"
          :AttachToComponent (Class|Character|GetMesh :self ch) :AttachPointName "head" :LocationType "SnapToTarget"))
        (else
          (if (and (not under) ${V("Bubbles")})
            (Variables|Default|SetBubbles false)
            (Components|DestroyComponent :self ${V("BubblesFx")})))))
    (:CastFailed)))`);

  await writeFn(ACWATER, "DebugSetWetness", [["Value", "float"]], `(fn DebugSetWetness (Value)
  ; nur für Prüfungen (Server): Nässe direkt setzen (repliziert)
  (Variables|Default|SetWetness Value))`);

  await writeFn(ACWATER, "WetLook", [], `(fn WetLook ()
  ; 30.10. Nasse Haut auf jedem Rechner (Wetness repliziert): die MetaHuman-Haut (Körper und Gesicht) wird mit der Nässe glatter
  ; und glänzt mehr – Rauheit × Lerp(1, WetSkinRoughness), Glanz × Lerp(1, WetSkinSpecular) – und trocknet mit der Nässe zurück.
  ; Nur bei Änderung ab 2 Punkten (und einmal bei ganz trocken); vorher bleiben die Materialien unberührt. Kleidung: nicht (deren
  ; Materialien haben keinen gemeinsamen Regler).
  (if (or (>= (Math|Float|Absolute(Float) (- ${V("Wetness")} ${V("LastWetLook")})) 2.0) (and (== ${V("Wetness")} 0.0) (!= ${V("LastWetLook")} 0.0)))
    (Variables|Default|SetLastWetLook ${V("Wetness")})
    (for c (Actor|GetComponentsByClass ${OWNER} "/Script/Engine.SkeletalMeshComponent")
      (Rendering|Material|SetScalarParameterValueonMaterials :self c :ParameterName "Roughness Global Multiply Post-Bake"
        :ParameterValue (Math|Float|Lerp 1.0 ${T("WetSkinRoughness")} (/ ${V("Wetness")} 100.0)))
      (Rendering|Material|SetScalarParameterValueonMaterials :self c :ParameterName "Specular Global Multiply Post-Bake"
        :ParameterValue (Math|Float|Lerp 1.0 ${T("WetSkinSpecular")} (/ ${V("Wetness")} 100.0))))))`);

  await writeFn(ACWATER, "EntryBrake", [], `(fn EntryBrake ()
  ; jedes Bild, auf dem Server und beim steuernden Spieler (beide rechnen die Bewegung): im Moment des Wechsels ins Schwimmen
  ; die Fallgeschwindigkeit auf EntryMaxSinkSpeed kappen – sonst taucht die Figur nach einem Sprung über einen Meter ein.
  (CallFunction|RiverCurrent)
  (CallFunction|WaterFx)
  (CallFunction|WaveBob)
  (CallFunction|DiveBubbles)
  (CallFunction|WetLook)
  (bind ch (Utilities|Casting|CastToCharacter :Object ${OWNER})
    (:then
      (bind cm (Class|Character|GetCharacterMovement :self ch))
      (bind swim (Movement|IsSwimming :self cm))
      ; erst merken, dann den Zustand fortschreiben (reine Knoten rechnen bei jeder Abfrage neu)
      (Variables|Default|SetEnterWater (and swim (not ${V("WasSwimmingLocal")})))
      (Variables|Default|SetWasSwimmingLocal swim)
      (bind v (Class|MovementComponent|GetVelocity :self cm))
      (CallFunction|EntrySplash :Velocity v)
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
          ; Plugin-Wasser (29.10.): dessen eigenes Unterwasser-Bild gilt, unseres bleibt aus; der Ton läuft trotzdem
          (Class|PostProcessComponent|SetEnabled :self pp :bEnabled (not ${WV("PluginUnderwater")}))
          (Components|Activation|SetActive :self ${UWSOUND} :bNewActive true :bReset true))
        (:CastFailed)))
    (else
      (CallFunction|UnderwaterOff))))`);

  await writeFn(ACWATER, "ClientHold", [], `(fn ClientHold ()
  ; jedes Bild, nur beim steuernden Spieler (09.10., S7even: E halten füllt, Tippen trinkt): ESRPG schickt pro E-Druck nur EIN
  ; Signal an den Server (dort vorgemerkt, Interact). Zielt die Interaktion aufs Wasser und ist E gedrückt, misst der Spieler:
  ; HoldToFill s gehalten -> RequestFill (Server füllt am vorgemerkten Wasser); vorher losgelassen -> ESRPG TryInteract(Client)
  ; ein zweites Mal (Server trinkt). Kosten: zwei Abfragen je Bild, nur beim eigenen Spieler.
  (bind pawn (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (if (Pawn|IsLocallyControlled :self pawn)
        (bind pc (Utilities|Casting|CastToBP_PlayerController :Object (Pawn|GetController :self pawn))
          (:then
            (bind ic (Class|BPPlayerController|GetInteractionComponent :self pc))
            (bind tgt (Class|BPInteractionComponent|GetTargetActor :self ic))
            (bind isWater (Utilities|ClassIsChildOf :TestClass (Utilities|GetClass tgt) :ParentClass "${WATERVOL_C}"))
            (bind down (Game|Player|IsInputKeyDown :self pc :Key "E"))
            (bind now (Utilities|Time|GetGameTimeinSeconds))
            (if down
              (if (Variables|Default|GetHoldOn)
                (if (and (not (Variables|Default|GetHoldDone)) (>= (- now (Variables|Default|GetHoldStart)) ${T("HoldToFill")}))
                  (Variables|Default|SetHoldDone true)
                  (CallFunction|RequestFill))
                (else
                  (if isWater
                    (Variables|Default|SetHoldOn true)
                    (Variables|Default|SetHoldDone false)
                    (Variables|Default|SetHoldStart now))))
              (else
                (if (Variables|Default|GetHoldOn)
                  (Variables|Default|SetHoldOn false)
                  (if (and (not (Variables|Default|GetHoldDone)) isWater)
                    (Class|BPInteractionComponent|TryInteract(Client) :self ic :Release true))))))
          (:CastFailed))))
    (:CastFailed)))`);
  await writeFn(ACWATER, "ClientSeeWater", [["Target", { class: "/Script/Engine.Actor" }]], `(fn ClientSeeWater (Target)
  ; Teil von ClientSeeThrough (eigene Funktion, weil eine Verzweigung im DSL die letzte Anweisung ihres Blocks sein muss):
  ; zielt die ESRPG-Interaktion aufs Wasser und lässt gerade keine Fläche den Blick durch, diese Fläche merken
  (if (and (not (Variables|Default|GetSeeThrough)) (Utilities|ClassIsChildOf :TestClass (Utilities|GetClass Target) :ParentClass "${WATERVOL_C}"))
    (bind tw (Utilities|Casting|CastToBP_AshWaterVolume :Object Target)
      (:then
        (Variables|Default|SetSeeWater tw))
      (:CastFailed))))`);
  await writeFn(ACWATER, "ClientSeeThrough", [], `(fn ClientSeeThrough ()
  ; jedes Bild, nur beim steuernden Spieler (09.10., Abnahme wa31): Die Wasserfläche blockt Visibility, damit ESRPG sie zum
  ; Trinken anvisiert – ein Gegenstand darunter war so nie erreichbar. Zielt die Interaktion aufs Wasser, schaut ein zweiter
  ; Strahl (ESRPG-Reichweite, Wasser und Figur ausgenommen) dahinter: liegt dort ein BP_Item, lässt die Fläche den Blick durch
  ; (nur auf diesem Rechner), ESRPG findet den Gegenstand und E hebt ihn auf. Sonst blockt sie wieder.
  ; ponytail: auf dem Host wirkt das Durchlassen kurz auch für Server-Strahlen (Sicht der Gegner), solange er so schaut.
  (bind pawn (Utilities|Casting|CastToPawn :Object ${OWNER})
    (:then
      (if (Pawn|IsLocallyControlled :self pawn)
        (bind pc (Utilities|Casting|CastToBP_PlayerController :Object (Pawn|GetController :self pawn))
          (:then
            (bind ic (Class|BPPlayerController|GetInteractionComponent :self pc))
            (bind tgt (Class|BPInteractionComponent|GetTargetActor :self ic))
            (CallFunction|ClientSeeWater :Target tgt)
            (bind w (Variables|Default|GetSeeWater))
            (if (Utilities|IsValidClass (Utilities|GetClass w))
              (bind cm (Game|GetPlayerCameraManager :PlayerIndex 0))
              (bind cam (Camera|GetCameraLocation :self cm))
              (bind (hit found) (Collision|LineTraceByChannel
                :Start cam
                :End (+ cam (* (Math|Vector|GetForwardVector (Camera|GetCameraRotation :self cm)) (Class|BPInteractionComponent|GetTraceRangefromCamera :self ic)))
                :TraceChannel "TraceTypeQuery1"
                :ActorsToIgnore (Utilities|Array|MakeArray w)))   ; die Figur nimmt bIgnoreSelf (Besitzer dieses Bauteils) aus
              (bind (b0 b1 t d hloc ip n inn pm actor) (Collision|BreakHitResult hit))
              (Variables|Default|SetSeeHit actor)
              (bind item (and found (Utilities|ClassIsChildOf :TestClass (Utilities|GetClass actor) :ParentClass "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item.BP_Item_C")))
              (if (!= item (Variables|Default|GetSeeThrough))
                (Variables|Default|SetSeeThrough item)
                (bind surf (Class|BPAshWaterVolume|GetWaterSurface :self w))
                (if item
                  (Collision|SetCollisionResponseToChannel :self surf :Channel "ECC_Visibility" :NewResponse "ECR_Ignore")
                  (else
                    (Collision|SetCollisionResponseToChannel :self surf :Channel "ECC_Visibility" :NewResponse "ECR_Block"))))))
          (:CastFailed))))
    (:CastFailed)))`);
  await writeFn(ACWATER, "ClientLook", [], `(fn ClientLook ()
  ; jedes Bild, nur beim steuernden Spieler: Strahl auf dem Kanal WaterTrace von 30 m über der Kamera bis zur Kamera.
  ; Trifft er eine Wasserfläche, liegt die Kamera darunter (die Fläche ist SurfaceTopOffset cm dick nach oben).
  (CallFunction|ClientSeeThrough)
  (CallFunction|ClientHold)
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
    // Ereignis-Graph nur beim ersten Mal schreiben (wie AC_AshProfessions): das Server-Kennzeichen von ServerFill setzt
    // Tools/ash_rpc.mjs über die Editor-Oberfläche und ginge beim Neuschreiben verloren. Muss sich BeginPlay/Tick ändern:
    // Graph im Editor leeren, dieses Skript laufen lassen, dann node Tools/ash_rpc.mjs /Game/Ash/Systems/Water/AC_AshWater ServerFill
    const graph = { refPath: `${ACWATER}:EventGraph` };
    if (!(await call("find_nodes", { graph, title: "ServerFill" })).length) {
      for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
      await call("add_event", { blueprint: { refPath: ACWATER }, event_name: "ServerFill", position: { x: 0, y: 600 } });
      await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (if (Networking|HasAuthority :self ${OWNER})
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ServerTick" :Time 1.0 :bLooping true)))

(event EventTick (DeltaSeconds)
  (CallFunction|EntryBrake)
  (CallFunction|ClientLook))

(event Custom|ServerFill
  (CallFunction|FillAtStation))` });
      // der Schreiber legt den Tick auf dieselbe Höhe wie ServerFill – sonst verdeckt er ihn (ash_rpc.mjs klickt den Titel an)
      for (const [title, x] of [["ServerFill", 1000], ["FillAtStation", 1280]])
        for (const n of await call("find_nodes", { graph, title })) await call("set_node_position", { node: n, pos: { x, y: 600 } });
      console.log("ASH-WATER Ereignis-Graph AC_AshWater neu – jetzt: node Tools/ash_rpc.mjs /Game/Ash/Systems/Water/AC_AshWater ServerFill");
    }
  }
  await writeFn(ACWATER, "RequestFill", [], `(fn RequestFill ()
  ; beim Spieler (Knopf „Behälter füllen“ im Fenster von Brunnen/Wasserspeicher): Server-Befehl ServerFill
  ${LOG('"ASH-FILL Anfrage an den Server"')}
  (CallFunction|ServerFill))`);
  await compile(ACWATER);
}

// ---------- 7) Brunnen und Wasserspeicher: Knopf „Behälter füllen“ im Fenster ----------
// Fenster-Bauteile /Game/Ash/UI/WBP_AshWellContainer (Kopie ESRPG UI_LootContainer) und /Game/Ash/UI/WBP_AshWaterStorageContainer
// (Kopie ESRPG UI_Container_WaterStorage) legt Tools/setup_water.py an und trägt sie bei BP_Well und BP_Building_WaterStorage als
// ContainerWidgetClass ein (Entscheidung S7even 06.10.: Knopf statt E halten; Muster: Werkbank-Knopf „Reparieren“,
// Tools/add_crafting.mjs Abschnitt 6). Hier: Knopf neben „Take all“, Titel, Klick-Logik. Bei offenem ESRPG-Fenster erreichen
// Tasten die Figur nicht – deshalb ein Knopf.
if (run(7)) {
  const UMG = "UMGToolSet.UMGToolSet", OT = "editor_toolset.toolsets.object.ObjectTools";
  const BUTTON_C = "/Game/EasySurvivalRPG/Blueprints/UserInterface/Elements/UI_Button.UI_Button_C";
  const LOG = text => `(Development|PrintString :InString ${text} :bPrintToScreen false :bPrintToLog true)`;
  for (const [W, takeBox, title] of [["/Game/Ash/UI/WBP_AshWellContainer.WBP_AshWellContainer", "SizeBox_2", "BRUNNEN"],
                                      ["/Game/Ash/UI/WBP_AshWaterStorageContainer.WBP_AshWaterStorageContainer", "SizeBox_1", "Wasserspeicher"]]) {
    const wb = { refPath: W };
    const wref = n => ({ refPath: `${W}:WidgetTree.${n}` });
    const setp = (n, v) => call("set_properties", { instance: wref(n), values: JSON.stringify(v) }, OT);
    const names = (await call("GetWidgetDescription", { widgetBlueprint: wb, maxDepth: 12 }, UMG)).widgets.map(w => w.widgetName);
    if (!names.includes("BtnFill")) {
      if (!names.includes("ButtonRow")) {
        const row = (await call("WrapWidgets", { widgetBlueprint: wb, widgets: [wref(takeBox)], wrapperClass: { refPath: "/Script/UMG.HorizontalBox" } }, UMG))[0];
        await call("RenameWidget", { widgetBlueprint: wb, widget: row.widget, newDisplayName: "ButtonRow" }, UMG);
      }
      await call("AddWidget", { widgetBlueprint: wb, widgetClass: { refPath: "/Script/UMG.SizeBox" }, widgetDisplayName: "SizeBox_Fill", parentWidget: wref("ButtonRow"), childIndex: 0 }, UMG);
      await call("AddWidget", { widgetBlueprint: wb, widgetClass: { refPath: BUTTON_C }, widgetDisplayName: "BtnFill", parentWidget: wref("SizeBox_Fill") }, UMG);
      console.log(`ASH-WATER Knopf BtnFill in ${short(W)} angelegt`);
    }
    // Aussehen wie „Take all“ (Schrift 24, Breite 200), Abstand 20 dazwischen, deutscher Titel
    const font = JSON.parse(await call("get_properties", { instance: wref("BtnTakeAll"), properties: ["textFont"] }, OT)).textFont;
    await setp("BtnFill", { text: "Behälter füllen", textFont: font,
      toolTipText: "Alle Wasserbehälter in Inventar und Schnellleiste ganz füllen (Trinkschlauch, Tonkrug, Glasflasche; leere Krüge werden Glasflaschen)" });
    await setp("SizeBox_Fill", { widthOverride: 200, bOverride_WidthOverride: true });
    const slots = (await call("GetWidgetDescription", { widgetBlueprint: wb, startWidget: wref("ButtonRow"), maxDepth: 1 }, UMG)).widgets.filter(w => w.widgetName !== "ButtonRow");
    for (const sl of slots)
      await call("set_properties", { instance: sl.slot, values: JSON.stringify({ padding: { left: 0, top: 0, right: sl.widgetName === "SizeBox_Fill" ? 20 : 0, bottom: 0 }, horizontalAlignment: "HAlign_Center", verticalAlignment: "VAlign_Center" }) }, OT);
    await setp("TextBlock_0", { text: title });
    await call("CompileWidgetBlueprint", { widgetBlueprint: wb }, UMG);

    await writeFn(W, "AshFillClicked", [], `(fn AshFillClicked ()
  ; Knopf „Behälter füllen“ (läuft beim Spieler): Anfrage über AC_AshWater an den Server (ServerFill -> FillAtStation)
  ${LOG('"ASH-FILL Knopf Behälter füllen geklickt"')}
  (bind w (Utilities|Casting|CastToAC_AshWater :Object (Actor|GetComponentbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass "${ACWATER_C}"))
    (:then
      (Class|ACAshWater|RequestFill :self w))
    (:CastFailed
      ${LOG('"ASH-FILL Knopf: keine AC_AshWater an der eigenen Figur"')})))`);
    await writeFn(W, "DebugQueueFillClick", [], `(fn DebugQueueFillClick ()
  ; nur für die Prüfungen: Klick über einen Zeitgeber auslösen (Server-Befehle aus Python kommen sonst nicht an)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshFillClicked" :Time 0.05 :bLooping false))`);
    const eg = { refPath: `${W}:EventGraph` };
    if (!(await call("find_nodes", { graph: eg, title: "AshFillClicked" })).length) {
      const ev = await call("BindToEventProperty", { widgetBlueprint: wb, eventName: "OnClicked", propertyName: "BtnFill", propertyClass: { refPath: BUTTON_C } }, UMG);
      const evNode = (await call("find_nodes", { graph: eg, title: "BtnFill" }))[0] ?? ev;
      const fn = await call("create_node", { graph: eg, type_id: "CallFunction|AshFillClicked", pos: { x: 500, y: 300 } });
      const pin = (node, dir, i) => ({ direction: dir === "out" ? "EGPD_Output" : "EGPD_Input", index_id: i, node });
      const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
      const idx = (pins, name) => { const i = pins.findIndex(q => q.name === name); if (i < 0) throw new Error(`Pin ${name} fehlt: ${pins.map(q => q.name)}`); return i; };
      const ei = await info(evNode), fi = await info(fn);
      await call("connect_pins", { output_pin: pin(evNode, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
      console.log(`ASH-WATER OnClicked(BtnFill) -> AshFillClicked in ${short(W)} verdrahtet`);
    }
    await call("CompileWidgetBlueprint", { widgetBlueprint: wb }, UMG);
    console.log(await call("read_graph_dsl", { graph: eg }));
  }
}

// ---------- 6) AC_AshTemperature: Wasser und Nässe einrechnen ----------
// Schreibt StepTemperature und GetFatigueText aus Tools/add_paket6.mjs neu (sonst gleich) und legt GetWaterInfo/GetWetText an.
// ACHTUNG: Tools/add_paket6.mjs schreibt beide Funktionen ohne Wasser – nach einem erneuten Lauf dieses Skript wieder ausführen.
if (run(6)) {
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
// ---------- 8) AC_AshFloat: Gegenstände schwimmen (30.10.) ----------
// Bauteil an ESRPG BP_Item (Tools/setup_water.py, Eintrag docs/esrpg-changes.md). Fällt ein herausgefallener Gegenstand (Physik an)
// in eine Wasserfläche (BP_AshWaterVolume), treibt er auf: Auftrieb nach Eintauchtiefe, Bremsen im Wasser, im Fluss nimmt ihn die
// Strömung mit (FlowInput × FlowSpeed flussabwärts). Läuft auf jedem Rechner, auf dem der Körper Physik rechnet (BP_Item
// repliziert seine Bewegung, die Lage des Servers gilt). Ohne Physik (von Hand gesetzte Gegenstände) passiert nichts.
if (run(8)) {
  const FLOAT = `${WATER}/AC_AshFloat.AC_AshFloat`;
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const OWNER = "(Components|GetOwner)";
  await ensureVars(FLOAT, [["bInWater", "bool"],
    ["SurfaceTopOffset", "float", { category: "Ash|Tuning" }], ["FloatSurfaceOffset", "float", { category: "Ash|Tuning" }],
    ["FloatDepth", "float", { category: "Ash|Tuning" }], ["FloatBuoyancy", "float", { category: "Ash|Tuning" }],
    ["FloatDrag", "float", { category: "Ash|Tuning" }], ["FloatAngularDrag", "float", { category: "Ash|Tuning" }],
    ["FloatFlowGain", "float", { category: "Ash|Tuning" }], ["FlowSpeed", "float", { category: "Ash|Tuning" }]]);
  await call("compile_blueprint", { blueprint: { refPath: FLOAT }, warnings_as_errors: false }).catch(e => console.log("ASH-WATER AC_AshFloat Zwischenstand:", String(e).slice(0, 120)));
  await writeFn(FLOAT, "GetSurfaceZ", [["Water", { class: WATERVOL_C }], ["Loc", { refPath: "/Script/CoreUObject.Vector" }], ["HitZ", "float"], ["SurfaceZ", "float", "out"]],
    `(fn GetSurfaceZ (Water Loc HitZ)
  ; Wasserspiegel an Loc: Treffer auf der Fläche minus SurfaceTopOffset, im Meer (WaveSource) mit der Oceanology-Welle (±40 cm)
  (bind sz (- HitZ ${T("SurfaceTopOffset")}))
  (bind src (Class|BPAshWaterVolume|GetWaveSource :self Water))
  (Utilities|IsValid src
    (:"Is Valid"
      (return (+ sz (Math|Float|Clamp(Float) (- (.z (Waves|GetWaveHeightatLocation :self (Class|OceanologyWaterParent|GetWaveSolver :self src) :Location Loc)) sz) -40.0 40.0))))
    (:"Is Not Valid"
      (return sz))))`);
  await writeFn(FLOAT, "FloatStep", [["DeltaSeconds", "float"]], `(fn FloatStep (DeltaSeconds)
  ; jedes Bild: Körper des Gegenstands (erstes Static-Mesh-Bauteil) mit Physik unter dem Spiegel einer Wasserfläche ->
  ; Beschleunigung nach oben 980 × FloatBuoyancy × Eintauchen (0..1 über FloatDepth cm, Mitte FloatSurfaceOffset cm unter dem
  ; Spiegel = 0), Bremsen senkrecht (FloatDrag, je Bild höchstens die ganze Geschwindigkeit) und waagrecht zur Strömung hin
  ; (FloatFlowGain), Drehung gebremst.
  ; Schwebt bei Eintauchen 1/FloatBuoyancy.
  (bind body (Utilities|Casting|CastToPrimitiveComponent :Object (Actor|GetComponentbyClass :self ${OWNER} :ComponentClass "/Script/Engine.StaticMeshComponent"))
    (:then
      (if (Physics|IsSimulatingPhysics :self body)
        (bind loc (Transformation|GetWorldLocation :self body))
        (bind (hit found) (Collision|LineTraceByChannel
          :Start (+ loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 400.0))
          :End (- loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 200.0))
          :TraceChannel "TraceTypeQuery3"))
        (bind (b0 b1 t d hloc ip n inn pm actor) (Collision|BreakHitResult hit))
        (bind w (Utilities|Casting|CastToBP_AshWaterVolume :Object actor)
          (:then
            (bind sz (CallFunction|GetSurfaceZ :Water w :Loc loc :HitZ (.z hloc)))
            (bind sub (Math|Float|Clamp(Float) (/ (+ (- sz (.z loc)) ${T("FloatSurfaceOffset")}) ${T("FloatDepth")}) 0.0 1.0))
            (Variables|Default|SetInWater (> sub 0.0))
            (if (> sub 0.0)
              (bind v (Physics|GetPhysicsLinearVelocity :self body))
              (bind f (* (Class|BPAshWaterVolume|GetFlowInput :self w) ${T("FlowSpeed")}))
              (bind fwd (Transformation|GetActorForwardVector :self w))
              (bind k (* ${T("FloatFlowGain")} sub))
              (Physics|AddForce :self body :bAccelChange true :Force (Math|Vector|MakeVector
                :X (* (- (* (.x fwd) f) (.x v)) k)
                :Y (* (- (* (.y fwd) f) (.y v)) k)
                :Z (- (* 980.0 (* ${T("FloatBuoyancy")} sub)) (* (.z v) (* (Math|Float|Min(Float) ${T("FloatDrag")} (/ 1.0 DeltaSeconds)) sub)))))
              (Physics|SetPhysicsAngularVelocityinDegrees :self body :NewAngVel
                (* (Physics|GetPhysicsAngularVelocityinDegrees :self body) (- 1.0 (Math|Float|Min(Float) 1.0 (* (* ${T("FloatAngularDrag")} sub) DeltaSeconds)))))))
          (:CastFailed
            (Variables|Default|SetInWater false)))))
    (:CastFailed)))`);
  const graph = { refPath: `${FLOAT}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(event EventTick (DeltaSeconds)
  (CallFunction|FloatStep :DeltaSeconds DeltaSeconds))` });
  await compile(FLOAT);
}
console.log("ASH-WATER fertig");
