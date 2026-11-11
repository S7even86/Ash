// Paket 7c Task 4 (Plan docs/superpowers/plans/2026-10-10-paket-7c-waffen-pfeil.md): Aufprall des Pfeils.
// ESRPG BP_Projectile_Arrow legt beim Aufprall (PlayHitEffects, Vorab-Test 7c Weg A) einen BP_Item „Ammo_Arrow“ ab – Physik aus bei
// statischem Treffer (steckt), an bei beweglichem (fällt) – und ruft danach DestroyProjectile. BP_AshArrowProjectile (Kind) hängt sich
// in das Ereignis DestroyProjectile: AshArrowLanded sucht den eben abgelegten Pfeil (≤ 40 cm, jünger als 0,2 s), AshArrowFate:
//   steckt (Physik aus): mit BreakChanceWorld (0,10) -> Bruchstück BP_AshArrowBroken statt Pfeil, sonst Lebensdauer StuckLifetime (600 s);
//   fällt (Physik an, Figur getroffen): mit BreakChanceCharacter (0,25) -> Bruchstück, sonst bleibt er liegen.
// Eigenes Erzeugen des Gegenstands ging nicht (DSL kennt die „Expose on Spawn“-Anschlüsse von BP_Item nicht) – so bleibt ESRPGs Weg.
// Bruch 10 %/25 %: S7even 10.10. (Annahmen-Seite). Nur Server (PlayHitEffects läuft aus CheckHit unter Authority).
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_arrow.mjs   (Editor offen, kein Play)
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
  console.log(`ASH-ARROW Funktion ${short(bp)}.${name} geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); console.log(`ASH-ARROW ${short(bp)} kompiliert`); };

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


const P = "/Game/Ash/Items/Arrow/BP_AshArrowProjectile.BP_AshArrowProjectile";
const ITEM_C = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Items/BP_Item.BP_Item_C";
const arrow = { category: "Ash|Pfeil" };
await ensureVars(P, [["BreakChanceWorld", "float", arrow], ["BreakChanceCharacter", "float", arrow], ["StuckLifetime", "float", arrow], ["StuckDepth", "float", arrow],
  ["TmpItem", { class: ITEM_C.replace(/_C$/, "").replace(/\.BP_Item$/, ".BP_Item_C") }, arrow], ["TmpDist", "float", arrow]]);

// Pfeilarten (Werkzeug-Leiter 11.10.): ESRPG legt immer „Ammo_Arrow“ ab und kennt nur den Schaden des Bogens. AmmoItem (aus dem
// Aufbau-Skript, von BP_AshPlayerCharacter.AshLastAmmo) stellt den abgelegten Pfeil um und gibt den Schadens-Faktor der Art.
await ensureVars(P, [["AmmoItem", "name", arrow], ["ArrowNames", "name", { container: "ARRAY", ...arrow }], ["ArrowFactors", "float", { container: "ARRAY", ...arrow }]]);
await writeFn(P, "AshArrowFate", [], `(fn AshArrowFate ()
  (bind item (Variables|Ash|Pfeil|GetTmpItem))
  (Utilities|IsValid item
    (:"Is Valid"
      ; andere Pfeilart als Feuerstein: abgelegten Gegenstand umstellen (ESRPG ConstructionInit liest ItemHandle neu)
      (if (and (!= (Variables|Ash|Pfeil|GetAmmoItem) "None") (!= (Variables|Ash|Pfeil|GetAmmoItem) "Ammo_Arrow"))
        (Class|BPItem|SetItemHandle :self item :ItemHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items.DT_Items" :RowName (Variables|Ash|Pfeil|GetAmmoItem)))
        (Item|ConstructionInit :self item))
      (bind falls (Physics|IsSimulatingPhysics :self (Class|BPItem|GetStaticMesh :self item)))
      (if (<= (Math|Random|RandomFloat) (select falls (Variables|Ash|Pfeil|GetBreakChanceCharacter) (Variables|Ash|Pfeil|GetBreakChanceWorld)))
        ; 02.11.: Die Lage wird beim Erzeugen gelesen (bind speichert nichts), der Pfeil darf also erst danach weg; Kollision vorher aus, sonst trifft
        ; der Strahl des Bruchstücks zum Boden den Pfeil selbst (Review 7c)
        (Collision|SetActorEnableCollision :self item :bNewActorEnableCollision false)
        (Game|SpawnActorfromClass :Class "/Game/Ash/Items/Arrow/BP_AshArrowBroken.BP_AshArrowBroken_C" :SpawnTransform (Transformation|GetActorTransform :self item) :CollisionHandlingOverride "AlwaysSpawn")
        (Actor|DestroyActor :self item)
        (else
          (if (not falls)
            (Actor|SetLifeSpan :self item :InLifespan (Variables|Ash|Pfeil|GetStuckLifetime))
            ; Handtest S7even 10.10.: „könnten tiefer stecken“ – ESRPG legt den Pfeil mit der Spitze an die Fläche; StuckDepth cm hinein
            (Transformation|SetActorLocation :self item :NewLocation (+ (Transformation|GetActorLocation :self item) (* (Transformation|GetActorForwardVector :self item) (Variables|Ash|Pfeil|GetStuckDepth))) :bSweep false :bTeleport true)))))
    (:"Is Not Valid")))`);

await writeFn(P, "AshArrowLanded", [], `(fn AshArrowLanded ()
  ; eben von ESRPG abgelegter Pfeil: nächster BP_Item ≤ 40 cm, jünger als 0,2 s
  (Variables|Ash|Pfeil|SetTmpItem 0)
  (Variables|Ash|Pfeil|SetTmpDist 40.0)
  (for a (Actor|GetAllActorsOfClass :ActorClass "${ITEM_C}")
    (bind d (Transformation|GetDistanceTo :self a :OtherActor self))
    (if (and (< d (Variables|Ash|Pfeil|GetTmpDist)) (< (Actor|GetGameTimeSinceCreation :self a) 0.2))
      (Variables|Ash|Pfeil|SetTmpDist d)
      (Variables|Ash|Pfeil|SetTmpItem a)))
  (CallFunction|AshArrowFate))`);

// Ereignis DestroyProjectile (ESRPG: nur DestroyActor) – EventGraph des Kinds enthält nur Vorgabe-Knoten (BeginPlay mit
// Eltern-Aufruf = wie ohne Knoten), darum leeren und neu schreiben
const EG = { refPath: `${P}:EventGraph` };
for (const n of await call("find_nodes", { graph: EG, title: "" })) await call("delete_node", { node: n });
await call("write_graph_dsl", { graph: EG, code: `(event Projectile|EventDestroyProjectile
  ; ESRPG ruft DestroyProjectile nur auf dem Server (CheckHit aus EventHit unter Authority)
  (CallFunction|AshArrowLanded)
  (Actor|DestroyActor))` });
console.log("ASH-ARROW EventGraph: DestroyProjectile");
await call("compile_blueprint", { blueprint: { refPath: P }, warnings_as_errors: false });
console.log("ASH-ARROW BP_AshArrowProjectile kompiliert");
console.log(await call("read_graph_dsl", { graph: EG }));

// ---- Pfeilarten (Werkzeug-Leiter 11.10., Plan docs/superpowers/plans/2026-10-11-werkzeug-leiter.md Task 3)
// a) BP_AshPlayerCharacter überschreibt ESRPG CheckAmmo (Inhalt wie das Original, 11.10. abgelesen) und merkt sich in AshLastAmmo,
//    welcher Pfeil gleich verbraucht wird (Shoot ruft CheckAmmo direkt vor ConsumeItem).
const PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
await ensureVars(PLAYER, [["AshLastAmmo", "name", { category: "Ash|Pfeil" }]]);
if (!(await graphNames(PLAYER)).includes("CheckAmmo")) await call("add_function_graph", { blueprint: { refPath: PLAYER }, graph_name: "CheckAmmo" });
{
  const graph = { refPath: `${PLAYER}:CheckAmmo` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(fn CheckAmmo (AmmoType)
  ; wie ESRPG: erst Schnellleiste, dann Inventar; dazu die ID des gefundenen Pfeils merken (AshLastAmmo)
  (bind (h1 s1 a1) (Interactions|Combat|CheckAmmoInContainer :self self :AmmoType AmmoType :Container (Variables|Default|GetHotbarContainer)))
  (if h1
    (Variables|Ash|Pfeil|SetAshLastAmmo (ItemsLibrary|Property|GetItemID (Container|Items|GetItem (Variables|Default|GetHotbarContainer) s1)))
    (return h1 (Variables|Default|GetHotbarContainer) s1 a1))
  (bind (h2 s2 a2) (Interactions|Combat|CheckAmmoInContainer :self self :AmmoType AmmoType :Container (Variables|Default|GetInventoryContainer)))
  (if h2
    (Variables|Ash|Pfeil|SetAshLastAmmo (ItemsLibrary|Property|GetItemID (Container|Items|GetItem (Variables|Default|GetInventoryContainer) s2)))
    (return h2 (Variables|Default|GetInventoryContainer) s2 a2))
  (return false 0 0 0))` });
  await compile(PLAYER);
  console.log("ASH-ARROW CheckAmmo:\n" + await call("read_graph_dsl", { graph }));
}
// b) Aufbau-Skript des Geschosses: Pfeilart vom Schützen übernehmen, Schaden mit dem Faktor der Art (ArrowNames/ArrowFactors,
//    Werte aus Tools/setup_arrow.py) – Eltern-Aufbau-Skripte (Arrow, Base) sind leer, darum ohne Eltern-Aufruf
{
  const graph = { refPath: `${P}:UserConstructionScript` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(fn ConstructionScript ()
  (bind pl (Utilities|Casting|CastToBP_AshPlayerCharacter :Object (Game|GetInstigator))
    (:then
      (Variables|Ash|Pfeil|SetAmmoItem (Class|BPAshPlayerCharacter|GetAshLastAmmo :self pl))
      (bind i (Utilities|Array|FindItem (Variables|Ash|Pfeil|GetArrowNames) (Variables|Ash|Pfeil|GetAmmoItem)))
      (if (>= i 0)
        (bind f (Utilities|Array|Get(acopy) (Variables|Ash|Pfeil|GetArrowFactors) i))
        (Variables|Settings|Damage|SetMinDamageMultiplier (* (Variables|Settings|Damage|GetMinDamageMultiplier) f))
        (Variables|Settings|Damage|SetMaxDamageMultiplier (* (Variables|Settings|Damage|GetMaxDamageMultiplier) f))))
    (:CastFailed)))` });
  await compile(P);
  console.log("ASH-ARROW Aufbau-Skript:\n" + await call("read_graph_dsl", { graph }));
}
