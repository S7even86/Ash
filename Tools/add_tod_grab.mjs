// Paket 7e Tod, Grab, Wiederbeleben (Plan docs/superpowers/plans/2026-10-10-paket-7e-tod-grab.md): Blueprint-Logik per DSL.
// Schritte (Argumente): grab aufwachen boden eigenbeschuss anzeige (ohne Argument: alle, in dieser Reihenfolge).
// Editor offen, kein Play. Vorher Tools/setup_tod_grab.py (Assets, Variablen, Funktionsköpfe). Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_tod_grab.mjs grab
// Überschreibungen von ESRPG-Funktionen sind vollständige Kopien (DSL kann keinen Eltern-Aufruf): bei ESRPG-Update abgleichen.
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
  console.log(`ASH-TODGRAB Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-TODGRAB ${short(bp)} kompiliert`); };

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
// Ereignis -> Funktion verdrahten (Muster wireInteract, Tools/add_paket6.mjs); Ereignis-Graphen nie per DSL neu schreiben
async function wireEvent(bp, eventName, fnName) {
  const graph = { refPath: `${bp}:EventGraph` };
  if ((await call("find_nodes", { graph, title: fnName })).length) return;
  const ev = await call("add_event", { blueprint: { refPath: bp }, event_name: eventName, position: { x: 0, y: 900 } });
  const fn = await call("create_node", { graph, type_id: `CallFunction|${fnName}`, pos: { x: 450, y: 900 } });
  const ei = await info(ev), fi = await info(fn);
  await call("connect_pins", { output_pin: pin(ev, "out", idx(ei.output_pins, "then")), input_pin: pin(fn, "in", idx(fi.input_pins, "execute")) });
  console.log(`ASH-TODGRAB ${short(bp)}: ${eventName} -> ${fnName} verdrahtet`);
}
const STEPS = process.argv.slice(2).length ? process.argv.slice(2) : ["grab", "aufwachen", "boden", "eigenbeschuss", "anzeige"];
const CH = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const PS = "/Game/Ash/Core/BP_AshPlayerState.BP_AshPlayerState";
const PS_C = `${PS}_C`;
const GRAVE = "/Game/Ash/Items/BP_AshGrave.BP_AshGrave";
const GRAVE_C = `${GRAVE}_C`;
const CAST_PS = (x, body, fail = "") => `(bind ps (Utilities|Casting|CastToBP_AshPlayerState :Object ${x})
    (:then
      ${body})
    (:CastFailed ${fail}))`;

if (STEPS.includes("grab")) {
  await ensureVars(PS, [["AshGraveLocation", "vector", { rep: "Replicated" }], ["bAshHasGrave", "bool", { rep: "Replicated" }]]);
  await ensureVars(CH, [["AfterRespawnDelay", "float", { category: "Ash|Tuning" }]]);
  // die Variablen legt setup_tod_grab.py an – Replikation und Kategorie hier ausdrücklich (ensureVars setzt sie nur beim Anlegen)
  for (const n of ["AshGraveLocation", "bAshHasGrave"])
    await call("set_variable_replication", { blueprint: { refPath: PS }, variable_name: n, replication: "Replicated" });
  await call("set_variable_category", { blueprint: { refPath: CH }, variable_name: "AfterRespawnDelay", category: "Ash|Tuning" });

  await writeFn(PS, "RefreshNewestGrave", [], `(fn RefreshNewestGrave ()
  ; Server: Marke = neuestes noch vorhandenes Grab (letzter gültiger Eintrag); keins -> keine Marke
  (Variables|Default|SetAshHasGrave false)
  (for g (Variables|Default|GetAshGraves)
    (Utilities|IsValid g
      (:"Is Valid"
        (Variables|Default|SetAshGraveLocation (Transformation|GetActorLocation :self g))
        (Variables|Default|SetAshHasGrave true)))))`);
  await writeFn(PS, "AddGrave", [], `(fn AddGrave (Grave)
  (Utilities|Array|Add (Variables|Default|GetAshGraves) Grave)
  (CallFunction|RefreshNewestGrave))`);
  await writeFn(PS, "RemoveGrave", [], `(fn RemoveGrave (Grave)
  (Utilities|Array|RemoveItem (Variables|Default|GetAshGraves) Grave)
  (CallFunction|RefreshNewestGrave))`);
  await writeFn(PS, "NoteDeath", [], `(fn NoteDeath (Items)
  ; Server, beim Tod (MakeDeathLoot): Ausrüstung merken. Schritt aufwachen schreibt diese Funktion mit Schlafplatz-Prüfung neu.
  (Variables|Default|SetAshKeptEquipment Items))`);
  await ensureVars(PS, [["AshTmpItems", { refPath: "/Game/EasySurvivalRPG/Blueprints/Structures/Items/STR_ItemData.STR_ItemData" }, { container: "ARRAY" }]]);
  await writeFn(PS, "TakeKeptEquipment", [], `(fn TakeKeptEquipment ()
  ; einmal abholen: danach leer (zweiter Wiedereinstieg ohne Tod gibt nichts doppelt). Setzen kopiert das Array.
  (Variables|Default|SetAshTmpItems (Variables|Default|GetAshKeptEquipment))
  (Utilities|Array|Clear (Variables|Default|GetAshKeptEquipment))
  (return (Variables|Default|GetAshTmpItems)))`);
  await compile(PS);

  await writeFn(GRAVE, "AshCheckEmpty", [], `(fn AshCheckEmpty ()
  ; Server: Grab leer -> verschwinden; das Austragen beim Besitzer macht AshUnregister (Ereignis Destroyed, auch nach 3 Spieltagen)
  (bind left (Container|Items|GetValidItems (Variables|Default|GetContainerComponent)))
  (if (not (Utilities|Array|IsValidIndex left 0))
    (Actor|DestroyActor :self self)))`);
  await writeFn(GRAVE, "AshUnregister", [], `(fn AshUnregister ()
  ; Server, Ereignis Destroyed (geleert oder DestroyTime = GraveDays abgelaufen): beim Besitzer austragen, Marke springt aufs ältere Grab
  (if (Networking|HasAuthority)
    ${CAST_PS("(Variables|Default|GetOwnerState)", "(Class|BPAshPlayerState|RemoveGrave :self ps :Grave self)")}))`);
  await wireEvent(GRAVE, "ReceiveDestroyed", "AshUnregister");
  await writeFn(GRAVE, "AshInit", [], `(fn AshInit (Owner)
  ; Server, direkt nach dem Anlegen (MakeDeathLoot): Besitzer merken und eintragen. Leer geräumt zerstört ESRPG den Sack beim
  ; Schließen selbst (BP_LootContainer OnClosed) -> Destroyed -> AshUnregister; AshCheckEmpty nur für Prüfungen/Sonderwege.
  (Variables|Default|SetOwnerState Owner)
  ${CAST_PS("Owner", "(Class|BPAshPlayerState|AddGrave :self ps :Grave self)")})`);
  await compile(GRAVE);

  // MakeDeathLoot ist ereignisförmig (keine Rückgabe) -> Ereignis MakeDeathLoot in der Figur ruft AshMakeDeathLoot (ersetzt ESRPG)
  await ensureVars(CH, [["AshDeathItems", { refPath: "/Game/EasySurvivalRPG/Blueprints/Structures/Items/STR_ItemData.STR_ItemData" }, { container: "ARRAY" }]]);
  await writeFn(CH, "AshMakeDeathLoot", [], `(fn AshMakeDeathLoot ()
  ; Kopie ESRPG BP_Character_Player.MakeDeathLoot (Stand V5, 10.10.2026), bei ESRPG-Update abgleichen. Ash 7e: nur Inventar +
  ; Schnellleiste ins Grab (BP_AshGrave statt BP_LootContainer), Ausrüstung bleibt: sie wandert an den PlayerState und kommt beim
  ; Wiedereinstieg zurück (AshAfterRespawn). Leeres Inventar + leere Schnellleiste -> kein Grab.
  ; Ash 7e: kein DropUsableItem – das Ding in der Hand liegt in der Schnellleiste und kommt so mit ins Grab
  (CallFunction|AshNoteDeath)
  (Variables|Default|SetAshDeathItems (Container|Items|GetValidItems (Variables|Default|GetInventoryContainer)))
  (Utilities|Array|AppendArray (Variables|Default|GetAshDeathItems) (Container|Items|GetValidItems (Variables|Default|GetHotbarContainer)))
  (if (Utilities|Array|IsValidIndex (Variables|Default|GetAshDeathItems) 0)
    ; Grab auf den Boden unter der Figur (ohne Physik, setup_tod_grab.py), Blickrichtung wie die Figur
    (bind loc (Transformation|GetActorLocation))
    (bind (hit blocked) (Collision|LineTraceByChannel :Start loc :End (- loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 400.0))))
    (bind (blk ovl tim dis hloc imp nrm impn physmat hitactor hitcomp hitbone bone hititem elem face tstart tend) (Collision|BreakHitResult hit))
    (bind grave (Game|SpawnActorfromClass :Class "${GRAVE_C}"
      :SpawnTransform (Math|Transform|MakeTransform :Location (select blocked hloc loc) :Rotation (Transformation|GetActorRotation))
      :CollisionHandlingOverride "AlwaysSpawn"))
    (LootContainer|AddRealItemsToContainer grave (Variables|Default|GetAshDeathItems))
    (Bindings|UnbindallEventsfromOnEquipmentChanged (Variables|Default|GetEquipmentContainer))
    (Container|Items|ClearItems (Variables|Default|GetInventoryContainer))
    ; Handtest 10.10.: auch die Schnellleiste leeren – sie liegt im Grab (ESRPG leerte nur das Inventar -> Sachen doppelt)
    (Container|Items|ClearItems (Variables|Default|GetHotbarContainer))
    (Class|BPAshGrave|AshInit :self grave :Owner (Variables|Pawn|GetPlayerState))))`);
  await wireEvent(CH, "MakeDeathLoot", "AshMakeDeathLoot");

  await writeFn(CH, "AshNoteDeath", [], `(fn AshNoteDeath ()
  ; Server, beim Tod: Ausrüstung (und ab Task 3 den Schlafplatz) am PlayerState festhalten – er überlebt den Tod
  ${CAST_PS("(Variables|Pawn|GetPlayerState)", "(Class|BPAshPlayerState|NoteDeath :self ps :Items (Container|Items|GetValidItems (Variables|Default|GetEquipmentContainer)))")})`);

  await writeFn(CH, "AddRespawnItems_BPI", [], `(fn AddRespawnItems_BPI ()
  ; Kopie ESRPG BP_Character_Player.AddRespawnItems_BPI (Stand V5, 10.10.2026), bei ESRPG-Update abgleichen. Ash 7e: danach
  ; AshAfterRespawn (Ausrüstung aus dem Tod zurück, Aufwachpunkt) nach AfterRespawnDelay.
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshAfterRespawn" :Time (Math|Float|Max(Float) (Variables|Ash|Tuning|GetAfterRespawnDelay) 0.01) :bLooping false)
  (if (Variables|Settings|Customization|GetClearItemsonRespawn)
    (Container|Items|ClearItems (Variables|Default|GetInventoryContainer))
    (bind (_useinstance _inventoryitems _equipmentitems _hotbaritems) (Interfaces|BPIGameInstance|Game|GetCharacterRespawnItemsBPI(Message) (Game|GetGameInstance)))
    (bind (kitInv kitEquip kitHot) (ItemsLibrary|Utility|MakeItems|MakeStartingEquipment (Variables|Settings|Customization|GetRespawnEquipmentHandle)))
    (Container|Items|TryAddItems (Variables|Default|GetInventoryContainer) (select _useinstance _inventoryitems kitInv))
    (Container|Items|TryAddItems (Variables|Default|GetEquipmentContainer) (select _useinstance _equipmentitems kitEquip))
    (Container|Items|TryAddItems (Variables|Default|GetHotbarContainer) (select _useinstance _hotbaritems kitHot))
    (return true)
    (else
      (return true))))`);

  await writeFn(CH, "AshAfterRespawn", [], `(fn AshAfterRespawn ()
  ; Server, kurz nach dem Wiedereinstieg: gemerkte Ausrüstung zurück (ersetzt die Grundausstattungs-Ausrüstung).
  ; Task 3 hängt hier den Aufwachpunkt an (CallFunction|AshMoveToWakeSpot).
  ${CAST_PS("(Variables|Pawn|GetPlayerState)", `(bind kept (Class|BPAshPlayerState|TakeKeptEquipment :self ps))
      (if (Utilities|Array|IsValidIndex kept 0)
        (Container|Items|ClearItems (Variables|Default|GetEquipmentContainer))
        (for it kept
          (Container|Items|TryAddItem :self (Variables|Default|GetEquipmentContainer) :Item it)))`)})`);
  await compile(CH);
}

if (STEPS.includes("aufwachen")) {
  const BEDROLL_C = "/Game/Ash/Items/BP_AshBedroll.BP_AshBedroll_C";
  const FATIGUE = "/Game/Ash/Systems/Survival/AC_AshFatigue.AC_AshFatigue";
  // Variablen legt setup_tod_grab.py an – Replikation hier ausdrücklich
  for (const n of ["AshWakeLocation", "AshWakeKind"])
    await call("set_variable_replication", { blueprint: { refPath: PS }, variable_name: n, replication: "Replicated" });
  await writeFn(PS, "SetWakeSpot", [], `(fn SetWakeSpot (Spot)
  ; Server: zuletzt benutzter Schlafplatz (beim Hinlegen). Art: 2 = Schlafrolle, 1 = Bett. Schlafen ohne Bett (Spot leer) ändert nichts
  (Utilities|IsValid Spot
    (:"Is Valid"
      (Variables|Default|SetAshWakeSpot Spot)
      (Variables|Default|SetAshWakeLocation (Transformation|GetActorLocation :self Spot))
      (Variables|Default|SetAshWakeKind (select (Utilities|ClassIsChildOf (Utilities|GetClass Spot) "${BEDROLL_C}") 2 1)))))`);
  await writeFn(PS, "CheckWakeSpot", [], `(fn CheckWakeSpot ()
  ; Server: Schlafplatz abgebaut/aufgenommen -> Startpunkt (Art 0). Läuft beim Tod, damit der Todesbildschirm stimmt.
  ; IsValid (nicht die Klasse prüfen: ein abgebauter Schlafplatz hat noch eine gültige Klasse)
  (Utilities|IsValid (Variables|Default|GetAshWakeSpot)
    (:"Is Not Valid" (Variables|Default|SetAshWakeKind 0))))`);
  await compile(PS);

  // AC_AshFatigue.StartSleep (Original: Tools/add_paket6.mjs) + Aufwachpunkt merken
  await writeFn(FATIGUE, "StartSleep", [["Bed", { class: "/Script/Engine.Actor" }], ["Quality", "float"]], `(fn StartSleep (Bed Quality)
  (Variables|Default|SetSleepQuality Quality)
  (Variables|Default|SetSleepBed Bed)
  (Variables|Default|SetSleeping true)
  (Interfaces|BPIPlayerCharacter|Interactions|FallAsleepBPI(Message) :self (Components|GetOwner))
  (CallFunction|NotifyGameState :bNowSleeping true)
  ; Paket 7e: hier aufwachen nach dem Tod (zuletzt benutzter Schlafplatz)
  (bind pawn (Utilities|Casting|CastToPawn :Object (Components|GetOwner))
    (:then
      ${CAST_PS("(Class|Pawn|GetPlayerState :self pawn)", "(Class|BPAshPlayerState|SetWakeSpot :self ps :Spot Bed)")})
    (:CastFailed)))`);
  await compile(FATIGUE);

  await writeFn(CH, "AshMoveToWakeSpot", [], `(fn AshMoveToWakeSpot ()
  ; Server: Schlafplatz gültig -> an dessen ESRPG-Aufwachpunkt (BPI_RespawnPoint, den das Bett selbst kennt – Review 7e: „1 m
  ; daneben“ konnte in der Wand landen), sonst am Startpunkt (FindPlayerStart), egal wo ESRPG uns hingesetzt hat
  ${CAST_PS("(Variables|Pawn|GetPlayerState)", `(Class|BPAshPlayerState|CheckWakeSpot :self ps)
      (bind spot (Class|BPAshPlayerState|GetAshWakeSpot :self ps))
      (if (> (Class|BPAshPlayerState|GetAshWakeKind :self ps) 0)
        (bind (wloc wrot wscale) (Math|Transform|BreakTransform (Interfaces|BPIRespawnPoint|GetRespawnTransformBPI(Message) spot)))
        (Transformation|SetActorLocation :self self :NewLocation wloc :bSweep false :bTeleport true)
        (else
          (bind start (Game|FindPlayerStart :self (Game|GetGameMode) :Player (Pawn|GetController) :IncomingName ""))
          (Transformation|SetActorLocation :self self :NewLocation (+ (Transformation|GetActorLocation :self start) (Math|Vector|MakeVector 0.0 0.0 95.0)) :bSweep false :bTeleport true)))`)})`);

  // AshAfterRespawn um den Aufwachpunkt ergänzen (ganze Funktion neu, wie in Schritt grab + eine Zeile)
  await writeFn(CH, "AshAfterRespawn", [], `(fn AshAfterRespawn ()
  ; Server, kurz nach dem Wiedereinstieg: gemerkte Ausrüstung zurück, dann an den Aufwachpunkt (Paket 7e Task 2+3)
  ${CAST_PS("(Variables|Pawn|GetPlayerState)", `(bind kept (Class|BPAshPlayerState|TakeKeptEquipment :self ps))
      (if (Utilities|Array|IsValidIndex kept 0)
        (Container|Items|ClearItems (Variables|Default|GetEquipmentContainer))
        (for it kept
          (Container|Items|TryAddItem :self (Variables|Default|GetEquipmentContainer) :Item it)))
      (CallFunction|AshMoveToWakeSpot)`, "(CallFunction|AshMoveToWakeSpot)")})`);

  // beim Tod den Schlafplatz prüfen (Todesbildschirm liest AshWakeKind): NoteDeath aus Schritt grab um CheckWakeSpot erweitern
  await writeFn(PS, "NoteDeath", [], `(fn NoteDeath (Items)
  ; Server, beim Tod (MakeDeathLoot): Ausrüstung merken; Schlafplatz noch da? (sonst Startpunkt, Todesbildschirm liest AshWakeKind)
  (Variables|Default|SetAshKeptEquipment Items)
  (CallFunction|CheckWakeSpot))`);
  await compile(PS);
  await compile(CH);
}

if (STEPS.includes("boden")) {
  const DN = "/Game/Ash/Systems/Combat/AC_AshDowned.AC_AshDowned";
  const DN_C = `${DN}_C`;
  const CHAR_C = `${CH}_C`;
  const tune = { category: "Ash|Tuning" };
  // Variablen legt setup_tod_grab.py an – Replikation und Kategorie hier ausdrücklich
  for (const [n, r] of [["bDowned", "RepNotify"], ["DownedStart", "Replicated"], ["ReviveProgress", "Replicated"]])
    await call("set_variable_replication", { blueprint: { refPath: DN }, variable_name: n, replication: r });
  for (const n of ["DownedSeconds", "ReviveHoldSeconds", "ReviveHealth", "ReviveRange", "PingInterval", "PingTimeout", "GiveUpSeconds"])
    await call("set_variable_category", { blueprint: { refPath: DN }, variable_name: n, category: "Ash|Tuning" });
  const OWNER = "(Components|GetOwner)";
  const NOW = "(GameState|GetServerWorldTimeSeconds :self (Game|GetGameState))";
  const T = n => `(Variables|Ash|Tuning|Get${n})`;
  const OWNCH = body => `(bind ch (Utilities|Casting|CastToBP_AshPlayerCharacter :Object ${OWNER})
    (:then
      ${body})
    (:CastFailed))`;
  const DOWNED_OF = (x, body) => `(bind other (Utilities|Casting|CastToAC_AshDowned :Object (Actor|GetComponentbyClass :self ${x} :ComponentClass "${DN_C}"))
        (:then
          ${body})
        (:CastFailed))`;

  await writeFn(DN, "CanGoDown", [], `(fn CanGoDown ()
  ; Server: am Boden nur im Koop, wenn ein anderer Spieler steht (lebt, nicht am Boden) und man nicht schwimmt (Annahme 6)
  (Variables|Default|SetAnyStanding false)
  (bind ch (Utilities|Casting|CastToBP_AshPlayerCharacter :Object ${OWNER})
    (:then
      (for ps (Class|GameStateBase|GetPlayerArray :self (Game|GetGameState))
        (Utilities|Casting|CastToBP_AshPlayerCharacter :Object (PlayerState|GetPawn :self ps)
          (:then
            (bind p (Utilities|Casting|CastToBP_AshPlayerCharacter :Object (PlayerState|GetPawn :self ps)))
            (if (!= p ch)
              (bind od (Class|BPAshPlayerCharacter|AshIsDowned :self p))
              (if (and (Class|BPCharacterBase|GetIsAlive :self p) (not od))
                (Variables|Default|SetAnyStanding true))))
          (:CastFailed)))
      (return (and (Variables|Default|GetAnyStanding)
                   (not (AI|Components|NavMovement|IsSwimming (Class|Character|GetCharacterMovement :self ch))))))
    (:CastFailed
      (return false))))`);

  await writeFn(DN, "EnterDowned", [], `(fn EnterDowned (Instigator)
  ; Server: hinlegen statt sterben. Weg A (Vorabtest e): IsAlive aus -> Gegner lassen ab, kein weiterer Schaden, keine Aktionen
  (Variables|Default|SetLastInstigator Instigator)
  (Variables|Default|SetDownedStart ${NOW})
  (Variables|Default|SetReviveProgress 0.0)
  (Variables|Default|SetHelper 0)
  ; RepNotify: Setzen auf dem Server ruft OnRep_bDowned dort selbst auf
  (Variables|Default|SetDowned true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ServerTick" :Time 0.1 :bLooping true)
  ${OWNCH(`(Class|BPCharacterBase|SetIsAlive :self ch :IsAlive false)
      (Interfaces|BPIPlayerCharacter|Interactions|FallAsleepBPI(Message) :self ch)`)})`);

  await writeFn(DN, "OnRep_bDowned", [], `(fn OnRep_bDowned ()
  ; jeder Rechner: liegend keine Bewegung. Nur falls der Vorabtest zeigt, dass der Kamerastrahl eine schlafende Figur NICHT trifft
  ; (Schlaf schaltet die Kapsel ab), nach DisableMovement die Zeile
  ;   (Collision|SetCollisionResponsetoChannel :self (Class|Character|GetMesh :self ch) :Channel "Visibility" :NewResponse "Block")
  ; einfügen und im else-Zweig auf den gemessenen Ausgangswert zurückstellen. Für das Aufheben selbst ist der Strahl nicht nötig
  ; (ClientTick sucht die Figur über den Abstand), nur für den Hinweis „Aufhelfen (E halten)“.
  ${OWNCH(`(if (Variables|Default|GetDowned)
        (Pawn|Components|CharacterMovement|DisableMovement :self (Class|Character|GetCharacterMovement :self ch))
        (else
          (Pawn|Components|CharacterMovement|SetMovementMode :self (Class|Character|GetCharacterMovement :self ch) :NewMovementMode "MOVE_Walking")))`)})`);

  await writeFn(DN, "HelperPing", [], `(fn HelperPing (HelperPC)
  ; Server: der Helfer hält E (kommt alle PingInterval s über die ESRPG-Interaktion). Neuer Helfer -> Fortschritt von vorn.
  ; Kommt der „Ping“ vom eigenen Spieler, ist es Aufgeben (Leertaste halten, Handtest 10.10.) -> sofort sterben
  (if (and (Variables|Default|GetDowned) (== HelperPC (Pawn|GetController :self (Utilities|Casting|CastToPawn :Object ${OWNER}))))
    (CallFunction|Expire)
    (return))
  (if (Variables|Default|GetDowned)
    (Variables|Default|SetHelperLastPing ${NOW})
    (if (!= HelperPC (Variables|Default|GetHelper))
      (Variables|Default|SetReviveProgress 0.0)
      (Variables|Default|SetHelper HelperPC))))`);

  await writeFn(DN, "ServerTick", [], `(fn ServerTick ()
  ; Server, alle 0,1 s solange am Boden: Ablauf -> Tod; Helfer nah und hält -> Fortschritt, sonst 0; voll -> aufstehen
  (bind now ${NOW})
  (if (>= (- now (Variables|Default|GetDownedStart)) ${T("DownedSeconds")})
    (CallFunction|Expire)
    (else
      ; Review 7e: erst prüfen, ob es einen Helfer gibt (das UND wertet beide Seiten aus -> sonst „Accessed None“ alle 0,1 s)
      (Utilities|IsValid (Variables|Default|GetHelper)
        (:"Is Valid"
          (bind hp (Pawn|GetControlledPawn :self (Variables|Default|GetHelper)))
          (bind near (<= (Transformation|GetDistanceTo :self hp :OtherActor ${OWNER}) ${T("ReviveRange")}))
          (if (and near (<= (- now (Variables|Default|GetHelperLastPing)) ${T("PingTimeout")}))
            (Variables|Default|SetReviveProgress (+ (Variables|Default|GetReviveProgress) (/ 0.1 (Math|Float|Max(Float) ${T("ReviveHoldSeconds")} 0.1))))
            (if (>= (Variables|Default|GetReviveProgress) 1.0)
              (CallFunction|Revive))
            (else
              (Variables|Default|SetReviveProgress 0.0)
              (Variables|Default|SetHelper 0))))
        (:"Is Not Valid"
          (Variables|Default|SetReviveProgress 0.0))))))`);

  await writeFn(DN, "Revive", [], `(fn Revive ()
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "ServerTick")
  (Variables|Default|SetDowned false)
  (Variables|Default|SetReviveProgress 0.0)
  ${OWNCH(`(Class|BPCharacterBase|SetIsAlive :self ch :IsAlive true)
      (State|ChangeHealth :self ch :Value ${T("ReviveHealth")} :Percent true :InstigatedBy 0)
      (Interfaces|BPIPlayerCharacter|Interactions|WakeUpBPI(Message) :self ch)`)})`);

  await writeFn(DN, "Expire", [], `(fn Expire ()
  ; Zeit abgelaufen: richtiger Tod (ESRPG Death -> Grab, Todesbildschirm). Die Figur liegt schon in der Schlaf-Haltung; ESRPG Death
  ; spielt bei IsSleep keine Tod-Animation, sie bleibt also liegen, bis ESRPG sie entfernt
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "ServerTick")
  ; Review 7e: nur aus dem Liegen sterben (wer schon anders gestorben ist, stirbt nicht ein zweites Mal)
  (if (not (Variables|Default|GetDowned)) (return))
  (Variables|Default|SetDowned false)
  (Variables|Default|SetReviveProgress 0.0)
  ${OWNCH(`(Interactions|Base|Death :self ch :KillerController (Variables|Default|GetLastInstigator))`)})`);

  await writeFn(DN, "DebugHoldRevive", [], `(fn DebugHoldRevive (Seconds)
  ; nur Prüfung: so tun, als hielte der eigene Spieler Seconds lang E (ClientTick schickt dann die Pings)
  (Variables|Default|SetDebugHoldUntil (+ (Utilities|Time|GetGameTimeinSeconds) Seconds)))`);

  await writeFn(DN, "DebugGiveUp", [], `(fn DebugGiveUp (Seconds)
  ; nur Prüfung: so tun, als hielte der eigene (liegende) Spieler Seconds lang die Leertaste
  (Variables|Default|SetDebugGiveUpUntil (+ (Utilities|Time|GetGameTimeinSeconds) Seconds)))`);

  await writeFn(DN, "ClientTick", [], `(fn ClientTick ()
  ; eigener Rechner, alle 0,1 s: E gehalten (oder Prüf-Halten) und ein liegender Mitspieler in Reichweite -> alle PingInterval s
  ; die ESRPG-Interaktion mit ihm an den Server schicken (Transport wie AC_AshFatigue.RequestWake; geht ohne eigenen Server-Befehl)
  ${OWNCH(`(if (Pawn|IsLocallyControlled :self ch)
        (bind pc (Utilities|Casting|CastToBP_PlayerController :Object (Pawn|GetController :self ch))
          (:then
            (bind now (Utilities|Time|GetGameTimeinSeconds))
            ; Aufgeben (Handtest 10.10.): liegend die Leertaste GiveUpSeconds lang halten -> Interaktion mit sich selbst an den Server
            (if (Variables|Default|GetDowned)
              (if (or (Game|Player|IsInputKeyDown :self pc :Key "SpaceBar") (< now (Variables|Default|GetDebugGiveUpUntil)))
                (Variables|Default|SetGiveUpHeld (+ (Variables|Default|GetGiveUpHeld) 0.1))
                (if (and (>= (Variables|Default|GetGiveUpHeld) ${T("GiveUpSeconds")}) (< (Variables|Default|GetGiveUpHeld) 100.0))
                  (Variables|Default|SetGiveUpHeld 1000.0)
                  (Class|BPInteractionComponent|TryInteract(Server) :self (Class|BPPlayerController|GetInteractionComponent :self pc) :Release true :TargetActor ch))
                (else
                  (Variables|Default|SetGiveUpHeld 0.0)))
              (else
                (Variables|Default|SetGiveUpHeld 0.0)))
            (bind held (or (Game|Player|IsInputKeyDown :self pc :Key "E") (< now (Variables|Default|GetDebugHoldUntil))))
            (if (and held (and (not (Variables|Default|GetDowned)) (>= now (Variables|Default|GetNextPing))))
              (for a (Actor|GetAllActorsOfClass :ActorClass "${CHAR_C}")
                (if (and (!= a ch) (<= (Transformation|GetDistanceTo :self a :OtherActor ch) ${T("ReviveRange")}))
                  (bind od (Class|BPAshPlayerCharacter|AshIsDowned :self a))
                  (if od
                    (Variables|Default|SetNextPing (+ now ${T("PingInterval")}))
                    (Variables|Default|SetHelpTarget a)
                    (Variables|Default|SetHelpSeen now)
                    (Class|BPInteractionComponent|TryInteract(Server) :self (Class|BPPlayerController|GetInteractionComponent :self pc) :Release true :TargetActor a))))))
          (:CastFailed)))`)})`);

  // Ereignis-Graph des Bauteils: Takt auf jedem Rechner (Ereignis per add_event, nie per DSL neu schreiben)
  await writeFn(DN, "AshStartClientTick", [], `(fn AshStartClientTick ()
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ClientTick" :Time 0.1 :bLooping true))`);
  await wireEvent(DN, "ReceiveBeginPlay", "AshStartClientTick");
  await compile(DN);

  // --- Spielfigur ---
  await ensureVars(CH, [["BogenTod", { refPath: "/Script/Engine.DataTableRowHandle" }, { container: "ARRAY", category: "Ash|Combat" }], ["BogenTodCr", { refPath: "/Script/Engine.DataTableRowHandle" }, { container: "ARRAY", category: "Ash|Combat" }], ["AshTodNormal", { refPath: "/Script/Engine.DataTableRowHandle" }, { category: "Ash|Combat" }], ["AshLetzteRichtung", "int", { category: "Ash|Combat" }]]);   // Bogen-Kapitel 17.10.
  await writeFn(CH, "AshHealthZero", [], `(fn AshHealthZero (InstigatedBy)
  ; Server, Leben auf 0: im Koop am Boden, sonst Tod (ESRPG Death)
  ; Bogen-Kapitel 17.10.: mit Bogen in der Hand spielt ESRPGs Tod-Zeile den Bogen-Tod der letzten Trefferrichtung (AshLetzteRichtung aus
  ; AshSetHitReaction; Treffer von vorn -> fällt nach hinten), sonst die gemerkte normale Tod-Zeile (AshTodNormal)
  (bind w (Variables|Ash|Combat|GetAshLetzteRichtung))
  (bind bogen (>= (Class|ACAshBogen|GetZustand :self (Variables|Default|GetAshBogen)) 1))
  (bind cr (Movement|IsCrouching :self (Variables|Character|GetCharacterMovement)))
  (Variables|Settings|Anims|SetDeathDefaultAnim (select bogen (select cr (Utilities|Array|Get(acopy) (Variables|Ash|Combat|GetBogenTodCr) w) (Utilities|Array|Get(acopy) (Variables|Ash|Combat|GetBogenTod) w)) (Variables|Ash|Combat|GetAshTodNormal)))
  (bind dn (Utilities|Casting|CastToAC_AshDowned :Object (Actor|GetComponentbyClass :self self :ComponentClass "${DN_C}"))
    (:then
      (bind can (Class|ACAshDowned|CanGoDown :self dn))
      (if can
        (Class|ACAshDowned|EnterDowned :self dn :Instigator InstigatedBy)
        (else
          (Interactions|Base|Death :KillerController InstigatedBy))))
    (:CastFailed
      (Interactions|Base|Death :KillerController InstigatedBy))))`);

  await writeFn(CH, "ChangeHealth", [], `(fn ChangeHealth (Value Percent InstigatedBy)
  ; Kopie ESRPG BP_Character_Base.ChangeHealth (Stand V5, 10.10.2026), bei ESRPG-Update abgleichen.
  ; Ash 7e: bei 0 Leben AshHealthZero statt Death (Koop: am Boden). Task 5 ergänzt: kein Schaden von Mitspielern.
  (if (Variables|State|Interactions|GetIsAlive)
    (bind h (Variables|Default|SetAshNewHealth (Math|Float|Clamp(Float) (+ (Variables|State|Health|GetHealth) (select Percent (* Value (Variables|State|Health|GetMaxHealth)) Value)) 0.0 (Variables|State|Health|GetMaxHealth))))
    (if (!= h (Variables|State|Health|GetHealth))
      (Variables|State|Health|SetHealth h)
      (if (<= (Variables|Default|GetAshNewHealth) 0.0)
        (CallFunction|AshHealthZero :InstigatedBy InstigatedBy)
        (return true)
        (else
          (return true))))))`);

  await writeFn(CH, "AshIsDowned", [], `(fn AshIsDowned ()
  (bind dn (Utilities|Casting|CastToAC_AshDowned :Object (Actor|GetComponentbyClass :self self :ComponentClass "${DN_C}"))
    (:then
      (return (Class|ACAshDowned|GetDowned :self dn)))
    (:CastFailed
      (return false))))`);

  await writeFn(CH, "TryInteract", [], `(fn TryInteract (Release PlayerController)
  ; Kopie ESRPG BP_Character_Base.TryInteract (Stand V5, 10.10.2026), bei ESRPG-Update abgleichen. Ash 7e: liegt diese Figur am
  ; Boden, ist jede Interaktion eines anderen Spielers ein „E gehalten“-Ping zum Aufheben
  (bind down (CallFunction|AshIsDowned))
  (if down
    (bind dn (Utilities|Casting|CastToAC_AshDowned :Object (Actor|GetComponentbyClass :self self :ComponentClass "${DN_C}"))
      (:then
        (Class|ACAshDowned|HelperPing :self dn :HelperPC PlayerController)
        (return true))
      (:CastFailed
        (return false)))
    (else
      (if Release
        (bind _caninteract (Interfaces|BPIInteractionObject|CheckCanInteractBPI(Message) self PlayerController))
        (if (and _caninteract (Interactions|Base|IsCanInteract))
          (Interfaces|BPIPlayer|Interactions|TrytoStartDialogueBPI(Message) PlayerController (Variables|Settings|AI|GetDialogueHandle) self)
          (return true)
          (else
            (return false)))
        (else
          (return false))))))`);

  await writeFn(CH, "CheckCanInteract_BPI", [], `(fn CheckCanInteract_BPI (PlayerController)
  ; Kopie ESRPG BP_Character_Base (Stand V5, 10.10.2026) + Ash 7e: am Boden darf jeder interagieren (Aufhelfen)
  (bind down (CallFunction|AshIsDowned))
  (return (or down (and (Variables|State|Interactions|GetIsAlive) (GameLibrary|Utility|HandleIsValid (Variables|Settings|AI|GetDialogueHandle))))))`);

  await writeFn(CH, "GetInteractionText_BPI", [], `(fn GetInteractionText_BPI (PlayerController)
  ; Kopie ESRPG BP_Character_Base (Stand V5, 10.10.2026) + Ash 7e: am Boden „Aufhelfen (E halten)“
  (bind down (CallFunction|AshIsDowned))
  (if down
    (return (Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "/Game/Ash/Core/Localization/ST_Ash_UI.ST_Ash_UI" :Key "downed_revive"))
    (else
      (return (select (GameLibrary|Utility|HandleIsValid (Variables|Settings|AI|GetDialogueHandle)) "NSLOCTEXT(\\"[A0F7F3094D3AC1D3D83D6B96A7E2AECC]\\", \\"83955B604E8DABD8E7F42CAB1B8A3FCD\\", \\"Talk\\")" "")))))`);
  await compile(CH);
}

if (STEPS.includes("eigenbeschuss")) {
  await writeFn(CH, "ChangeHealth", [], `(fn ChangeHealth (Value Percent InstigatedBy)
  ; Kopie ESRPG BP_Character_Base.ChangeHealth (Stand V5, 10.10.2026), bei ESRPG-Update abgleichen.
  ; Ash 7e: bei 0 Leben AshHealthZero statt Death (Koop: am Boden); Schaden von einem anderen Spieler zählt nicht (Spec: kein
  ; Eigenbeschuss). ponytail: Treffer-Zucken und Haltbarkeitsverlust der Ausrüstung bleiben (laufen vor ChangeHealth); bei Bedarf
  ; in CheckBlocking (Tools/add_combat.mjs) abfangen.
  (bind friendly (and (< Value 0.0)
                      (and (Utilities|ClassIsChildOf (Utilities|GetClass InstigatedBy) "/Script/Engine.PlayerController")
                           (!= InstigatedBy (Pawn|GetController :self self)))))
  (if (and (Variables|State|Interactions|GetIsAlive) (not friendly))
    (bind h (Variables|Default|SetAshNewHealth (Math|Float|Clamp(Float) (+ (Variables|State|Health|GetHealth) (select Percent (* Value (Variables|State|Health|GetMaxHealth)) Value)) 0.0 (Variables|State|Health|GetMaxHealth))))
    (if (!= h (Variables|State|Health|GetHealth))
      (Variables|State|Health|SetHealth h)
      (if (<= (Variables|Default|GetAshNewHealth) 0.0)
        (CallFunction|AshHealthZero :InstigatedBy InstigatedBy)
        (return true)
        (else
          (return true))))))`);
  await compile(CH);
}

// ---------- Schritt anzeige (Task 6): Anzeigen lesen replizierte Werte ----------
// Die Funktionstexte stehen EINMAL in den Interface-Skripten (add_windows2.mjs: WBP_AshDowned.Watch, WBP_AshDeathScreen.AshWakeTexts/
// Begin/Step; add_hud.mjs: BFL_AshUI.GetCompassMarkers; add_windows.mjs: WBP_AshMapView.Refresh) und werden hier gelesen – nur diese
// Funktionen werden geschrieben (kein voller Lauf der Interface-Skripte, Tools/README-ui-skripte.md).
if (STEPS.includes("anzeige")) {
  const { readFileSync } = await import("node:fs");
  const { execFileSync } = await import("node:child_process");
  const WIN = "/Game/Ash/UI/Windows";
  const BFLUI = "/Game/Ash/Core/BFL_AshUI.BFL_AshUI";
  const UMG = "UMGToolSet.UMGToolSet";
  const compileWidget = async bp => { await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: bp } }, UMG); console.log(`ASH-TODGRAB ${bp.split(".").pop()} kompiliert`); };
  // Takt eines vorhandenen „Set Timer by Function Name“ im EventGraph ändern (EventConstruct nie per DSL neu schreiben)
  async function setTimerPin(bp, fnName, seconds) {
    const graph = { refPath: `${bp}:EventGraph` };
    const timers = await call("find_nodes", { graph, title: "Set Timer by Function Name" });
    if (timers.length !== 1) throw new Error(`${bp}: ${timers.length} Zeitgeber statt 1 (${fnName})`);
    const ti = await info(timers[0]);
    await call("set_pin_value", { pin: pin(timers[0], "in", idx(ti.input_pins, "Time")), value: String(seconds) });
    console.log(`ASH-TODGRAB ${bp.split(".").pop()}: Takt ${fnName} = ${seconds} s`);
  }
  // Template-Text nach `head` (endet mit Backtick) aus einer Quelldatei holen und mit den Hilfen in `scope` auswerten
  function fromSource(file, head, scope, after = "") {
    const src = readFileSync(file, "utf8");
    const from = after ? src.indexOf(after) : 0;
    if (from < 0) throw new Error(`${file}: Anker „${after}“ fehlt`);
    const a = src.indexOf(head, from);
    if (a < 0) throw new Error(`${file}: „${head}“ fehlt`);
    const start = a + head.length;
    let j = start;
    const stack = ["t"];                                   // "t" = im Template, Zahl = Klammertiefe in ${ … }
    while (stack.length) {
      const c = src[j], top = stack[stack.length - 1];
      if (top === "t") {
        if (c === "\\") j += 2;
        else if (c === "`") { stack.pop(); j++; }
        else if (c === "$" && src[j + 1] === "{") { stack.push(1); j += 2; }
        else j++;
      } else if (c === "`") { stack.push("t"); j++; }
      else if (c === "'" || c === '"') { j++; while (src[j] !== c) j += src[j] === "\\" ? 2 : 1; j++; }
      else if (c === "{") { stack[stack.length - 1]++; j++; }
      else if (c === "}") { if (top === 1) stack.pop(); else stack[stack.length - 1]--; j++; }
      else j++;
    }
    return new Function(...Object.keys(scope), "return `" + src.slice(start, j - 1) + "`;")(...Object.values(scope));
  }
  // Hilfen wie in den Interface-Skripten
  const ST_ID = "/Game/Ash/Core/Localization/ST_Ash_UI.ST_Ash_UI";
  const STYLE_FIELDS = ["Text", "TextDim", "Gold", "Health", "Stamina", "Hunger", "Thirst", "Warmth", "Cold", "XP", "GoodQuality", "Red", "Box",
    "Window", "WindowOpaque", "Tooltip", "Line", "LineSoft", "BuildWood", "BuildStone", "BaseFontPx", "MinFontPx", "EsrpgFrameTextures", "Brushes", "BrushMarginPx"];
  const STYLE = `(bind style (Class|BFLAshUI|GetStyle))
  (bind (${STYLE_FIELDS.map(f => "s" + f).join(" ")}) (Utilities|Struct|BreakSAshUiStyle style))`;
  const V2 = (x, y) => `(Math|Vector2D|MakeVector2D ${x} ${y})`;
  const ST = key => `(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "${ST_ID}" :Key "${key}")`;
  const TXT = s => `(Utilities|Text|ToText(String) ${s})`;
  const STR = t => `(Utilities|String|ToString(Text) ${t})`;
  const FMT = (key, ...args) => args.reduce((acc, x, i) => `(Utilities|String|Replace :SourceString ${acc} :From "{${i}}" :To ${x})`, STR(ST(key)));
  const INT = f => `(Utilities|String|ToString(Integer) (Math|Float|Round ${f}))`;
  const CAT = (...p) => p.reduce((x, y) => `(Utilities|String|Append ${x} ${y})`);
  const UP = t => `(Utilities|Text|TexttoUpper ${t})`;
  const VALID = x => `(Utilities|IsValidClass (Utilities|GetClass ${x}))`;
  const VISLIT = v => `(Utilities|Enum|LiteralenumESlateVisibility "${v}")`;
  const VIS = (w, v) => `(Widget|SetVisibility :self ${w} :InVisibility ${v.startsWith("(")
    ? v.replace(/"(HitTestInvisible|SelfHitTestInvisible|Collapsed|Hidden|Visible)"/g, (_, n) => VISLIT(n)) : `"${v}"`})`;
  const MARK = { Flagge: "NewEnumerator0", Mitspieler: "NewEnumerator1", Grab: "NewEnumerator2", Questziel: "NewEnumerator3", Ort: "NewEnumerator4" };
  const MARKER = (type, label, color) => `(Utilities|Array|Add (Variables|Default|GetFound) (Utilities|Struct|MakeSAshCompassMarker (Transformation|GetActorLocation :self a)
            "${MARK[type]}" ${label} ${color}))`;

  // 1) Grab-Ort für Kompass und Karte (statt Actor-Tags AshGrave/AshGraveOf: Tags kommen beim Mitspieler nicht an)
  await writeFn(BFLUI, "GetMyGrave", [["Player", { class: "/Script/Engine.PlayerController" }], ["Location", { refPath: "/Script/CoreUObject.Vector" }, "out"], ["bFound", "bool", "out"]], `(fn GetMyGrave (Player)
  ; Paket 7e: neuestes eigenes Grab aus BP_AshPlayerState (repliziert, auch weit weg)
  (Utilities|Casting|CastToBP_AshPlayerState :Object (Class|Controller|GetPlayerState :self Player)
    (:then
      (bind ps (Utilities|Casting|CastToBP_AshPlayerState :Object (Class|Controller|GetPlayerState :self Player)))
      (return (Class|BPAshPlayerState|GetAshGraveLocation :self ps) (Class|BPAshPlayerState|GetAshHasGrave :self ps)))
    (:CastFailed
      (return (Math|Vector|MakeVector 0.0 0.0 0.0) false))))`);
  await writeFn(BFLUI, "GetCompassMarkers", [], fromSource("G:/Game/Tools/add_hud.mjs", 'await writeFn(BFL, "GetCompassMarkers", `',
    { STYLE, VALID, TXT, CAT, MARK, MARKER }));
  await compile(BFLUI);

  // 2) Am Boden: Watch zieht den Zustand selbst (Takt 0,1 s: der Balken des Helfers läuft in 3 s)
  execFileSync("node", ["G:/Game/Tools/add_windows2.mjs", "WBP_AshDowned", "WBP_AshDeathScreen"], { env: { ...process.env, PLAN_ONLY: "1" } });
  const plan = JSON.parse(readFileSync("G:/Game/Ash/Saved/ash_windows2_plan.json", "utf8"));
  const graphsOf = n => Object.fromEntries(plan.assets.find(x => x.name === n).graphs);
  const DOWNED_W = `${WIN}/WBP_AshDowned.WBP_AshDowned`;
  const dwg = graphsOf("WBP_AshDowned");
  await writeFn(DOWNED_W, "ShowDowned", [], dwg.ShowDowned);
  await writeFn(DOWNED_W, "ShowHelping", [["Progress", "float"]], dwg.ShowHelping);
  await writeFn(DOWNED_W, "ShowGivingUp", [["Progress", "float"]], dwg.ShowGivingUp);
  await writeFn(DOWNED_W, "Watch", [], dwg.Watch);
  await setTimerPin(DOWNED_W, "Watch", 0.1);
  await compileWidget(DOWNED_W);

  // 3) Karte: genau eine Grab-Marke aus GetMyGrave
  const MAP = `${WIN}/WBP_AshMapView.WBP_AshMapView`;
  await writeFn(MAP, "Refresh", [], fromSource("G:/Game/Tools/add_windows.mjs", 'await writeFn(BPP(B), "Refresh", `',
    { STYLE, E: n => `(Variables|WBP_AshMapView|Get${n})`, HV: n => `(Variables|Default|Get${n})`, VALID, CLS: n => `${WIN}/${n}.${n}_C`, V2, ST, UP, TXT, STR, FMT, INT, CAT, VIS, VISLIT },
    'if (go("WBP_AshMapView")) {'));
  await compileWidget(MAP);

  // 4) Todesbildschirm: Aufwach-Zeilen aus BP_AshPlayerState (AshWakeTexts), in Step die ersten 3 s nachgezogen
  const SCREEN = `${WIN}/WBP_AshDeathScreen.WBP_AshDeathScreen`;
  const ds = graphsOf("WBP_AshDeathScreen");
  await writeFn(SCREEN, "AshWakeTexts", [], ds.AshWakeTexts);
  await writeFn(SCREEN, "Begin", [], ds.Begin);
  await writeFn(SCREEN, "Step", [], ds.Step);
  await compileWidget(SCREEN);
}
