// Totholz (holzteile-brief.md §3, 17.10.): Logik von BP_AshDeadwood_Base (Kind von BP_AshTree_Base) + Prüf-Helfer am BP_AshDebugSpawner.
// Totholz liegt von Anfang an: das Bauteil StaticMesh zeigt den liegenden Stamm (DefaultMesh), es gibt keinen Fall, keinen Stumpf, keine Kerbe.
// Aus dem Fäll-System bleiben: Stücke hacken (RestStuecke/StueckLeben, Holz am Boden, Beil-Faktor), Reste verrotten (AshRestTakt,
// AshResteMarkieren), Speichern/Laden (GetFormattedVariables_BPI/LoadData_BPI von BP_AshTree_Base), Koop (RestStuecke ist RepNotify).
// „Destructed“ heißt beim Totholz „angefangen“ (ab dem ersten fertigen Stück): ESRPG gibt es dann nicht mehr an die Foliage zurück.
// Ganz zerlegt (oder verrottet) -> nach RespawnTime (RespawnTage × Spieltag) liegt neues Totholz da, nur ohne Spieler/Bauteil in der Nähe.
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_holzteile.mjs <schritt...>   (Editor offen, kein Play)
// Schritte: totholz (Overrides in BP_AshDeadwood_Base füllen), spawner (DebugSpawnHolz/DebugBeute am BP_AshDebugSpawner, nur Prüfungen)
// Vorher: holzteile_setup.py totholz_basis (legt BP_AshDeadwood_Base mit leeren Overrides an – der DSL kann keine Overrides anlegen).
// Danach: holzteile_setup.py totholz_werte; holzteile_setup.py speichern (der DSL kompiliert nur, speichert nicht).
import { execFileSync } from "node:child_process";
import { writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const PY = "G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe";

// Nie während Play kompilieren (Absturz 09.10.)
{
  const f = `${mkdtempSync(`${tmpdir()}/ash-holz-`)}/guard.py`;
  writeFileSync(f, `import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-HOLZ: Play läuft")
`);
  execFileSync(PY, ["G:/Game/Tools/ue_remote.py", f, "--project", "Ash", "--timeout", "60"]);
}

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
async function writeFn(bp, name, params, code) {
  // vorhandene Funktion (auch Override aus holzteile_setup.py samt Parent-Aufruf) leeren und neu schreiben
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else {
    await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name });
    for (const [pn, pt, dir] of params) {
      const input_param = dir !== "out";
      if (typeof pt === "string") await call("add_function_param", { graph, param_name: pn, param_type: pt, input_param });
      else if (pt.class) await call("add_object_function_param", { graph, param_name: pn, object_class: { refPath: pt.class }, input_param });
      else await call("add_struct_function_param", { graph, param_name: pn, struct_type: pt, input_param });
    }
  }
  await call("write_graph_dsl", { graph, code });
  console.log(`ASH-HOLZ Funktion ${name} geschrieben`);
}
const compile = async (bp, strict = true) => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: strict }); console.log("ASH-HOLZ kompiliert"); };

const DW = "/Game/Ash/Items/Resources/BP_AshDeadwood_Base.BP_AshDeadwood_Base";
const SPAWNER = "/Game/Ash/Dev/BP_AshDebugSpawner.BP_AshDebugSpawner";
const VEC = { refPath: "/Script/CoreUObject.Vector" };
const STEPS = process.argv.slice(2);
const V = n => `(Variables|Ash|Baum|Get${n})`, D = n => `(Variables|Default|Get${n})`;
const IST = x => `(Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName ${x}) "None")`;   // IsValid-Makro schluckt den Rest (Lehre 13.10.)
const LOOT = (h, ort) => `(Interfaces|BPIGameInstance|SaveandLoad|SpawnLootItemsBPI(Message) :self (Game|GetGameInstance) :LootHandle ${h} :Location ${ort} :MinRange 30.0 :MaxRange 80.0 :MinHeight 0.0 :MaxHeight 50.0)`;

if (STEPS.includes("totholz")) {
  const g0 = await graphNames(DW);
  const OV = ["AshKerbeHieb", "DestructTree", "AshStammHieb", "AshStammWeg", "UpdateTreeMesh", "RespawnTree", "OnRep_FallStart", "AshRestTakt"];
  for (const f of OV) if (!g0.includes(f)) throw new Error(`ASH-HOLZ: Override ${f} fehlt – erst holzteile_setup.py totholz_basis`);

  // keine Kerbe, kein Zittern, keine Blätter (der Stamm liegt schon)
  await writeFn(DW, "AshKerbeHieb", [], `(fn AshKerbeHieb (HitLocation Damage Instigator)
  ; Totholz: keine Kerbe, kein Zittern, keine Blätter – der Stamm liegt schon
  )`);
  await writeFn(DW, "DestructTree", [], `(fn DestructTree (Instigator)
  ; Totholz fällt nicht: ESRPGs HitTree ruft das bei Leben 0 und setzt das Leben danach wieder voll – hier nichts tun
  )`);
  await writeFn(DW, "OnRep_FallStart", [], `(fn OnRep_FallStart ()
  ; Totholz hat keinen Fall: LoadData_BPI (BP_AshTree_Base) setzt FallStart beim Laden liegender Bäume – hier nichts tun
  ; (sonst zeigte das Bauteil Stamm das Modell ein zweites Mal)
  )`);

  await writeFn(DW, "UpdateTreeMesh", [], `(fn UpdateTreeMesh ()
  ; jeder Rechner (Konstruktion, OnRep_Destructed): immer der liegende Stamm, nie ein Stumpf; sichtbar ist er, solange Stücke übrig sind
  ; (AshStammWeg)
  (bind m ${D("StaticMesh")})
  (Transformation|SetRelativeScale3D :self m :NewScale3D (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0))
  (Components|StaticMesh|SetStaticMesh :self m :NewMesh (Variables|Settings|GetDefaultMesh)))`);

  await writeFn(DW, "AshStammWeg", [], `(fn AshStammWeg ()
  ; jeder Rechner (OnRep_RestStuecke – auch beim Laden und Spätbeitritt): Stücke übrig -> Stamm sichtbar mit Kollision, sonst weg.
  ; Server, ganz zerlegt oder verrottet: Wiederkehr in RespawnTime starten (einmal; läuft der Timer schon, bleibt er)
  (bind m ${D("StaticMesh")})
  (if (> ${V("RestStuecke")} 0)
    (Rendering|SetVisibility :self m :bNewVisibility true)
    (Collision|SetCollisionProfileName :self m :InCollisionProfileName "BlockAllDynamic")
    (return))
  (Rendering|SetVisibility :self m :bNewVisibility false)
  (Collision|SetCollisionProfileName :self m :InCollisionProfileName "NoCollision")
  (if (and (Networking|HasAuthority) (not (Utilities|Time|IsTimerActivebyHandle :Handle (Variables|State|GetRespawnTimerHandle))))
    (Tree|CheckRespawn :RespawnTime (Variables|Settings|GetRespawnTime))))`);

  await writeFn(DW, "AshTotholzSpaene", [["HitLocation", VEC], ["Instigator", { class: "/Script/Engine.Controller" }]], `(fn AshTotholzSpaene (HitLocation Instigator)
  ; Server: Späne + Hieb-Decal (ESRPGs HitEffects); ESRPG spielt sie selbst nur, solange Destructed aus ist
  (if ${IST("Instigator")}
    (bind p (Pawn|GetControlledPawn :self Instigator))
    (if ${IST("p")}
      (CallFunction|HitEffects(Multicast) :HitLocation HitLocation :Rotation (Transformation|GetActorRotation :self p)))))`);
  await compile(DW, false);

  await writeFn(DW, "AshStammHieb", [], `(fn AshStammHieb (HitLocation Damage Instigator)
  ; Server, nach ESRPGs HitTree (BP_AshTree_Base hängt das an): Holzschaden aufs aktuelle Stück wie beim gefällten Stamm, aber das
  ; Modell liegt schon – Stücke entlang seiner X-Achse (holzteile_setup.py prüft, dass X die längste Seite ist). Stück fertig: Beute
  ; StueckLootHandle an der Stückmitte, mit Wahrscheinlichkeit Faktor − 1 ein zweites Mal (Faktor = Schaden / GrundHolzschaden, 1..2);
  ; das erste fertige Stück macht das Totholz „angefangen“ (Destructed: nicht mehr zur Foliage zurück) und startet den Verrott-Takt.
  (if (< ${V("RestStuecke")} 1)
    (return))
  (bind war (Variables|State|GetDestructed))
  (Variables|Default|SetLetzterFaktor (Math|Float|Max(Float) 1.0 (Math|Float|Min(Float) 2.0 (/ Damage (Math|Float|Max(Float) 1.0 ${V("GrundHolzschaden")})))))
  (Variables|Default|SetStueckLeben (- ${D("StueckLeben")} Damage))
  (if (> ${D("StueckLeben")} 0.0)
    (if war
      (CallFunction|AshTotholzSpaene :HitLocation HitLocation :Instigator Instigator))
    (return))
  (bind r ${V("RestStuecke")})
  (bind (mn mx) (Components|StaticMesh|GetLocalBounds :self ${D("StaticMesh")}))
  (bind x (+ (.x mn) (* (- (.x mx) (.x mn)) (/ (- r 0.5) ${V("Stuecke")}))))
  (bind ort (+ (Math|Transform|TransformLocation (Transformation|GetActorTransform) (Math|Vector|MakeVector :X x :Y (* 0.5 (+ (.y mn) (.y mx))) :Z (.z mx))) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 30.0)))
  ${LOOT(V("StueckLootHandle"), "ort")}
  (if (< (Math|Random|RandomFloat) (- ${D("LetzterFaktor")} 1.0))
    ${LOOT(V("StueckLootHandle"), "ort")})
  (CallFunction|AshResteMarkieren :Ort ort :Radius 300.0)
  (if (not war)
    (Variables|State|SetDestructed true)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshRestTakt" :Time ${V("PruefTakt")} :bLooping true))
  (CallFunction|AshTotholzSpaene :HitLocation HitLocation :Instigator Instigator)
  (Variables|Default|SetStueckLeben ${V("StueckHaltbarkeit")})
  (Variables|Ash|Baum|SetRestStuecke (- r 1)))`);

  await writeFn(DW, "AshRestTakt", [], `(fn AshRestTakt ()
  ; Server, alle PruefTakt s: wie beim Baum (BP_AshTree_Base), aber nur angefangenes Totholz verrottet – unberührtes nie
  ; (LoadData_BPI startet den Takt für alles, was liegt). Ohne Spieler im NachwachsAbstand altern die Reste; ab VerrottReste sind die
  ; Gegenstände weg, ab VerrottStamm der angefangene Stamm (RestStuecke 0 -> AshStammWeg -> Wiederkehr startet)
  (if (not (Variables|State|GetDestructed))
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "AshRestTakt")
    (return))
  (if (not (CallFunction|AshSpielerNah))
    (Variables|Ash|Baum|SetResteAlter (+ ${V("ResteAlter")} ${V("PruefTakt")})))
  (if (>= ${V("ResteAlter")} ${V("VerrottReste")})
    (CallFunction|AshResteWeg))
  (if (and (>= ${V("ResteAlter")} ${V("VerrottStamm")}) (> ${V("RestStuecke")} 0))
    (Variables|Ash|Baum|SetRestStuecke 0))
  (if (and (< ${V("RestStuecke")} 1) (>= ${V("ResteAlter")} ${V("VerrottReste")}))
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "AshRestTakt")))`);

  await writeFn(DW, "RespawnTree", [], `(fn RespawnTree ()
  ; Server, vom ESRPG-Timer (AshStammWeg -> CheckRespawn): neues Totholz an derselben Stelle – nur ohne Spieler im NachwachsAbstand und
  ; ohne Bauteil im BauAbstand (sonst in PruefTakt s neu versuchen). Reste weg, alle Stücke zurück (OnRep -> sichtbar), nicht mehr
  ; angefangen; Foliage-Totholz geht dabei in seine Instanz zurück (ReturnTreeToInstance: AddTreeInstance + DestroyActor)
  (if (or (CallFunction|AshSpielerNah) (CallFunction|AshBauNah))
    (Tree|CheckRespawn :RespawnTime ${V("PruefTakt")})
    (return))
  (CallFunction|AshResteWeg)
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "AshRestTakt")
  (Variables|Ash|Baum|SetResteAlter 0.0)
  (Variables|Default|SetStueckLeben ${V("StueckHaltbarkeit")})
  (Variables|State|SetDestructed false)
  (Variables|State|SetDurability (Variables|Settings|GetMaxDurability))
  (Variables|Ash|Baum|SetRestStuecke ${V("Stuecke")})
  (if (Variables|State|GetSpawnedfromInstance)
    (CallFunction|ReturnTreetoInstance)))`);
  await compile(DW);
  for (const g of ["AshStammHieb", "AshStammWeg", "RespawnTree", "AshRestTakt"]) console.log(await call("read_graph_dsl", { graph: { refPath: `${DW}:${g}` } }));
}

// Prüf-Helfer (Python kann im Play nichts erzeugen, Lehre Paket 7d): beliebige Klasse erzeugen, Beute-Liste am Ort auswerfen
if (STEPS.includes("spawner")) {
  // Klassen fest (der MCP kann keine Klassen-Parameter anlegen): 0–2 Ast A–C, 3 Totholz Tanne, 4 Totholz Kiefer
  const KL = ["BP_AshCollectable_Branch_A", "BP_AshCollectable_Branch_B", "BP_AshCollectable_Branch_C", "BP_AshDeadwood_FallenFir", "BP_AshDeadwood_FallenPine"]
    .map(n => `/Game/Ash/Items/Resources/${n}.${n}_C`);
  const kette = i => i === KL.length - 1 ? `(bind a${i} (Game|SpawnActorfromClass :Class "${KL[i]}" :SpawnTransform tf :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
    (return a${i})`
    : `(if (== Which ${i})
    (bind a${i} (Game|SpawnActorfromClass :Class "${KL[i]}" :SpawnTransform tf :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
    (return a${i})
    (else
      ${kette(i + 1)}))`;
  await writeFn(SPAWNER, "DebugSpawnHolz", [["Which", "int"], ["Location", VEC], ["Yaw", "float"], ["Spawned", { class: "/Script/Engine.Actor" }, "out"]], `(fn DebugSpawnHolz (Which Location Yaw)
  ; NUR für Prüfskripte (check_gasp_bewegung.py ast_sammeln_bew/totholz_bew): 0–2 Ast A–C, 3 Totholz Tanne, 4 Totholz Kiefer
  (bind tf (Math|Transform|MakeTransform :Location Location :Rotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw Yaw)))
  ${kette(0)})`);
  await writeFn(SPAWNER, "DebugBeute", [["LootHandle", { refPath: "/Script/Engine.DataTableRowHandle" }], ["Location", VEC]], `(fn DebugBeute (LootHandle Location)
  ; NUR für Prüfskripte (holz_boden_bew): Beute-Liste wie ein Baum-Stück am Ort auswerfen (BP_Item am Boden)
  (Interfaces|BPIGameInstance|SaveandLoad|SpawnLootItemsBPI(Message) :self (Game|GetGameInstance) :LootHandle LootHandle :Location Location :MinRange 40.0 :MaxRange 60.0 :MinHeight 0.0 :MaxHeight 20.0))`);
  await compile(SPAWNER, false);   // Warnungen der Spawn-Knoten (Expose-on-Spawn-Vorgaben) wie bei DebugSpawn
  for (const g of ["DebugSpawnHolz", "DebugBeute"]) console.log(await call("read_graph_dsl", { graph: { refPath: `${SPAWNER}:${g}` } }));
}
