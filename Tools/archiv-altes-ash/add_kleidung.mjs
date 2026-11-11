// Kleidung (Plan docs/superpowers/plans/2026-10-25-kleidung.md, Aufgabe 3): Logik von AC_AshKleidung (Bauteil „AshKleidung“ an
// BP_AshPlayerCharacter, angelegt mit Tools/setup_combat_components.py AC_AshKleidung).
// Jeder Rechner, alle 0,5 s (Zeitgeber statt Ereignis-Bindung: fängt auch Beitritt, Wiederbelebung und Laden ab):
//   Server: ESRPG-Ausrüstungs-Container lesen und die Zeilen replizieren (RepIdBody/Legs/Feet; Mitspieler haben den Controller nicht);
//   alle Rechner: replizierte Zeilen lesen (Plätze Body/Pants/Feet = E_EquipmentSlot NewEnumerator1/2/4), bei Wechsel der Gegenstands-Zeile:
//   Modell aus der Zuordnung (Arrays Zeilen/Modelle/Masken/Materialien/Plaetze, gefüllt von Tools/ash_tables/apply_kleidung.py aus
//   ash_kleidung.csv) auf das Bauteil AshCloth_Body/Legs/Feet setzen, Ausblend-Maske in die dynamische Körper-Materialinstanz
//   (M_AshSkinBaked: AshMask_Body/Legs/Feet), Bruche des Standardstücks (MH_Outfit, Materialplätze 0/2/4/6) unsichtbar, sobald eine Hose an ist.
//   Leader Pose der drei Bauteile auf den Körper (CharacterMesh0) wird hier gesetzt (nicht in SetupMetaHuman).
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_kleidung.mjs <vars|logik ...> [--only Funktion1,Funktion2]   (Editor offen, kein Play)
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const TAG = "ASH-KLEIDUNG";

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
const ONLY = process.argv.includes("--only") ? process.argv[process.argv.indexOf("--only") + 1].split(",") : null;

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
async function writeFn(bp, name, params, code) {
  if (ONLY && !ONLY.includes(name)) return;
  const graph = { refPath: `${bp}:${name}` };
  if ((await graphNames(bp)).includes(name)) {
    for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  } else await ensureFn(bp, name, params);
  await call("write_graph_dsl", { graph, code });
  console.log(`${TAG} Funktion ${name} geschrieben`);
}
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
}

const K = "/Game/Ash/Characters/Player/Kleidung/AC_AshKleidung.AC_AshKleidung";
const SKC = { class: "/Script/Engine.SkeletalMeshComponent" }, SKM = { class: "/Script/Engine.SkeletalMesh" };
const GRC = { class: "/Script/HairStrandsCore.GroomComponent" };
const TEX = { class: "/Script/Engine.Texture2D" }, MAT = { class: "/Script/Engine.MaterialInterface" }, MID = { class: "/Script/Engine.MaterialInstanceDynamic" };
const AR = o => ({ container: "ARRAY", ...o });
const daten = { category: "Ash|Kleidung" };
const STEPS = process.argv.slice(2).filter(a => !a.startsWith("--") && a !== (ONLY || []).join(","));
const step = s => STEPS.includes(s);
const V = n => `(Variables|Default|Get${n})`;
const D = n => `(Variables|Ash|Kleidung|Get${n})`;
const OK = x => `(Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName ${x}) "None")`;
const OWNER = "(Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))";
const ITEM = slot => `(ItemsLibrary|Property|GetItemID (Equipment|GetEquipmentItem :self cont :EquipmentSlot "${slot}"))`;

if (step("vars")) {
  await ensureVars(K, [
    // Zuordnung (apply_kleidung.py füllt die Vorgaben aus ash_kleidung.csv; gleiche Reihenfolge in allen fünf Listen)
    ["Zeilen", "name", AR(daten)], ["Plaetze", "name", AR(daten)], ["Modelle", SKM, AR(daten)], ["Masken", TEX, AR(daten)], ["Materialien", MAT, AR(daten)],
    ["Weiss", TEX, daten], ["Unsichtbar", MAT, daten], ["Bruche", MAT, daten], ["BrucheMaske", TEX, daten],
    // jeder Rechner
    ["TeilBody", SKC], ["TeilLegs", SKC], ["TeilFeet", SKC], ["Outfit", SKC], ["KoerperMID", MID],
    ["IdBody", "name"], ["IdLegs", "name"], ["IdFeet", "name"], ["Bereit", "bool"],
    // Koop (27.10.): der ESRPG-Ausrüstungs-Container hängt am Spieler-Controller, den Mitspieler nicht haben -> der Server liest ihn und
    // repliziert die drei Gegenstands-Zeilen über das Bauteil (SetIsReplicated in BeginPlay, Muster AC_AshBogen)
    ["RepIdBody", "name", { rep: "Replicated" }], ["RepIdLegs", "name", { rep: "Replicated" }], ["RepIdFeet", "name", { rep: "Replicated" }],
    // Kopf (27.10., Test-Helm): Bauteil AshCloth_Head, Haar (Groom MH_Hair) aus, solange ein bekanntes Kopfstück an ist
    ["TeilHead", SKC], ["IdHead", "name"], ["Haar", GRC], ["RepIdHead", "name", { rep: "Replicated" }],
    // Hände (28.10., Lederhandschuhe): Bauteil AshCloth_Hands, ESRPG-Platz NewEnumerator3, Hautmaske AshMask_Hands (kleidung_setup.py material_haende)
    ["TeilHands", SKC], ["IdHands", "name"], ["RepIdHands", "name", { rep: "Replicated" }]]);
  await call("compile_blueprint", { blueprint: { refPath: K }, warnings_as_errors: false });
  console.log(`${TAG} vars`, (await call("list_variables", { blueprint: { refPath: K } })).length);
}

if (step("logik")) {
  await writeFn(K, "Finden", [], `(fn Finden ()
  ; Bauteile der Figur merken, Leader Pose auf den Körper, dynamische Körper-Materialinstanz (Masken)
  (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner)
    (:then
      (bind ch ${OWNER})
      (bind mesh (Class|Character|GetMesh :self ch))
      (for c (Actor|GetComponentsByClass :self ch :ComponentClass "/Script/Engine.SkeletalMeshComponent")
        (bind n (Utilities|GetObjectName c))
        (bind sk (Utilities|Casting|CastToSkeletalMeshComponent :Object c))
        (if (Utilities|String|EqualExactly(String) n "AshCloth_Body")
          (Variables|Default|SetTeilBody sk))
        (if (Utilities|String|EqualExactly(String) n "AshCloth_Legs")
          (Variables|Default|SetTeilLegs sk))
        (if (Utilities|String|EqualExactly(String) n "AshCloth_Feet")
          (Variables|Default|SetTeilFeet sk))
        (if (Utilities|String|EqualExactly(String) n "AshCloth_Head")
          (Variables|Default|SetTeilHead sk))
        (if (Utilities|String|EqualExactly(String) n "AshCloth_Hands")
          (Variables|Default|SetTeilHands sk))
        (if (Utilities|String|EqualExactly(String) n "MH_Outfit")
          (Variables|Default|SetOutfit sk)))
      (for g (Actor|GetComponentsByClass :self ch :ComponentClass "/Script/HairStrandsCore.GroomComponent")
        (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName g) "MH_Hair")
          (Variables|Default|SetHaar (Utilities|Casting|CastToGroomComponent :Object g))))
      (if (and (and ${OK(V("TeilBody"))} ${OK(V("TeilLegs"))}) ${OK(V("TeilFeet"))})
        (Components|SkinnedMesh|SetLeaderPoseComponent :self ${V("TeilBody")} :NewLeaderBoneComponent mesh :bForceUpdate true :bInFollowerShouldTickPose false)
        (Components|SkinnedMesh|SetLeaderPoseComponent :self ${V("TeilLegs")} :NewLeaderBoneComponent mesh :bForceUpdate true :bInFollowerShouldTickPose false)
        (Components|SkinnedMesh|SetLeaderPoseComponent :self ${V("TeilFeet")} :NewLeaderBoneComponent mesh :bForceUpdate true :bInFollowerShouldTickPose false)
        (Variables|Default|SetKoerperMID (Rendering|Material|CreateDynamicMaterialInstance :self mesh :ElementIndex 0))
        (Variables|Default|SetIdBody "AshNochNie")
        (Variables|Default|SetIdLegs "AshNochNie")
        (Variables|Default|SetIdFeet "AshNochNie")
        (Variables|Default|SetIdHead "AshNochNie")
        (Variables|Default|SetIdHands "AshNochNie")
        (if ${OK(V("TeilHead"))}
          (Components|SkinnedMesh|SetLeaderPoseComponent :self ${V("TeilHead")} :NewLeaderBoneComponent mesh :bForceUpdate true :bInFollowerShouldTickPose false))
        (if ${OK(V("TeilHands"))}
          (Components|SkinnedMesh|SetLeaderPoseComponent :self ${V("TeilHands")} :NewLeaderBoneComponent mesh :bForceUpdate true :bInFollowerShouldTickPose false))
        (Variables|Default|SetBereit true)))
    (:CastFailed)))`);

  await writeFn(K, "Anziehen", [["Teil", SKC], ["Id", "name"], ["Maske", "name"]], `(fn Anziehen (Teil Id Maske)
  ; Gegenstands-Zeile -> Modell, Material, Maske; unbekannte Zeile oder leer -> Bauteil leer, Maske weiß
  (bind i (Utilities|Array|FindItem ${D("Zeilen")} Id))
  ; 28.10.: Ersatzmaterial des vorigen Stücks (z. B. Wollmütze auf der Leinenhauben-Form) nicht auf das nächste Stück übertragen
  (for k (range 6)
    (Rendering|Material|SetMaterial :self Teil :ElementIndex k))
  (if (>= i 0)
    (Components|SkeletalMesh|SetSkeletalMeshAsset :self Teil :NewMesh (Utilities|Array|Get(acopy) ${D("Modelle")} i))
    (bind mat (Utilities|Array|Get(acopy) ${D("Materialien")} i))
    (if ${OK("mat")}
      (Rendering|Material|SetMaterial :self Teil :ElementIndex 0 :Material mat))
    (bind mk (Utilities|Array|Get(acopy) ${D("Masken")} i))
    (Rendering|Material|SetTextureParameterValue :self ${V("KoerperMID")} :ParameterName Maske :Value (select ${OK("mk")} mk ${D("Weiss")}))
    (else
      (Components|SkeletalMesh|SetSkeletalMeshAsset :self Teil)
      (Rendering|Material|SetTextureParameterValue :self ${V("KoerperMID")} :ParameterName Maske :Value ${D("Weiss")}))))`);

  await writeFn(K, "Aktualisieren", [], `(fn Aktualisieren ()
  ; alle 0,5 s: Ausrüstung lesen, nur bei Wechsel anziehen; Bruche (Materialplätze 0/2/4/6 des Standardstücks) nur ohne Hose
  (if (not ${V("Bereit")})
    (CallFunction|Finden))
  (if ${V("Bereit")}
    (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner)
      (:then
        ; nur der Server kennt den Container; Mitspieler bekommen die Zeilen über RepIdBody/Legs/Feet
        (if (Networking|HasAuthority :self ${OWNER})
          (bind cont (Class|BPCharacterPlayer|GetEquipmentContainer :self ${OWNER}))
          (Variables|Default|SetRepIdBody ${ITEM("NewEnumerator1")})
          (Variables|Default|SetRepIdLegs ${ITEM("NewEnumerator2")})
          (Variables|Default|SetRepIdFeet ${ITEM("NewEnumerator4")})
          (Variables|Default|SetRepIdHead ${ITEM("NewEnumerator0")})
          (Variables|Default|SetRepIdHands ${ITEM("NewEnumerator3")}))
        (bind idb ${V("RepIdBody")})
        (bind idl ${V("RepIdLegs")})
        (bind idf ${V("RepIdFeet")})
        (if (!= idb ${V("IdBody")})
          (Variables|Default|SetIdBody idb)
          (CallFunction|Anziehen :Teil ${V("TeilBody")} :Id idb :Maske "AshMask_Body"))
        (if (!= idl ${V("IdLegs")})
          (Variables|Default|SetIdLegs idl)
          (CallFunction|Anziehen :Teil ${V("TeilLegs")} :Id idl :Maske "AshMask_Legs")
          (bind hose (!= idl "None"))
          ; ohne Hose: Haut am Becken unter der Bruche weg (die MetaHuman-Haut trägt dort gemalte Unterwäsche, 25.10.)
          (if (not hose)
            (Rendering|Material|SetTextureParameterValue :self ${V("KoerperMID")} :ParameterName "AshMask_Legs" :Value ${D("BrucheMaske")}))
          ; Bruche: seit dem Lumpen-Modell SK_AshBruche ein Materialplatz (0); beim alten Standardstück waren es 0/2/4/6 (je Detailstufe)
          (for k (range 4)
            (Rendering|Material|SetMaterial :self ${V("Outfit")} :ElementIndex (* k 2) :Material (select hose ${D("Unsichtbar")} ${D("Bruche")}))))
        (if (!= idf ${V("IdFeet")})
          (Variables|Default|SetIdFeet idf)
          (CallFunction|Anziehen :Teil ${V("TeilFeet")} :Id idf :Maske "AshMask_Feet"))
        ; Kopf: Haar jede Runde neu schalten (AC_AshFigur setzt beim Laden/Wiederbeleben die Grooms neu), Bart und Brauen bleiben
        (if ${OK(V("TeilHead"))}
          (bind idh ${V("RepIdHead")})
          (if (!= idh ${V("IdHead")})
            (Variables|Default|SetIdHead idh)
            (CallFunction|Anziehen :Teil ${V("TeilHead")} :Id idh :Maske "AshMask_Head"))
          (if ${OK(V("Haar"))}
            (Rendering|SetVisibility :self ${V("Haar")} :bNewVisibility (< (Utilities|Array|FindItem ${D("Zeilen")} idh) 0))))
        ; Hände: Haut unter den Handschuhen über AshMask_Hands weg
        (if ${OK(V("TeilHands"))}
          (bind idg ${V("RepIdHands")})
          (if (!= idg ${V("IdHands")})
            (Variables|Default|SetIdHands idg)
            (CallFunction|Anziehen :Teil ${V("TeilHands")} :Id idg :Maske "AshMask_Hands"))))
      (:CastFailed))))`);

  if (!ONLY) await call("write_graph_dsl", { graph: { refPath: `${K}:EventGraph` }, code: `(event EventBeginPlay
  (Components|SetIsReplicated :ShouldReplicate true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Aktualisieren" :Time 0.5 :bLooping true))` });
  await call("compile_blueprint", { blueprint: { refPath: K }, warnings_as_errors: true });
  console.log(`${TAG} logik geschrieben und kompiliert`);
}
