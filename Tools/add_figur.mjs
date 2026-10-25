// Charakter-Erstellung (Plan docs/superpowers/plans/2026-10-25-charakter-erstellung-teil1.md): Logik von AC_AshFigur (Bauteil
// „AshFigur“ an BP_AshPlayerCharacter, angelegt mit Tools/setup_combat_components.py AC_AshFigur), SG_AshFigur (setup_figur.py sg)
// und die Felder in BP_AshPlayerState. Muster Tools/add_kleidung.mjs.
// Teile: vars (Aufgabe 1) | logik (Aufgabe 3: Init, FindeTeil, FindeFarbe, FindeBindung, Anwenden, SetzeFigurLokal, OnRep)
//        | datei (Aufgabe 4: Figur-Datei, NamePruefen, Server-Ereignis, BeginPlay-/AshAfterRespawn-Anhänge)
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_figur.mjs <vars|logik|datei ...> [--only Funktion1,Funktion2]   (Editor offen, kein Play)
// Feldfolge der Wahl (Index = Feld), gleich in apply_figur.py / check_figur.py / add_figur_menu.mjs:
export const FELDER = ["Kopf", "Hautton", "Haar", "Haarfarbe", "Bart", "Bartfarbe", "Brauen", "Augenfarbe", "Narbe", "Taetowierung", "Sommersprossen", "Alter", "Schmutz"];
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const TAG = "ASH-FIGUR";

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
    if (!have.includes(name)) {
      const container_type = opt.container ?? null;
      if (typeof type === "string") await call("add_variable", { blueprint, name, type_name: type, container_type });
      else if (type.class) await call("add_object_variable", { blueprint, name, object_class: { refPath: type.class }, container_type });
      else await call("add_struct_variable", { blueprint, name, struct_type: type, container_type });
      if (opt.category) await call("set_variable_category", { blueprint, variable_name: name, category: opt.category });
      console.log(`${TAG} Variable ${bp.split(".").pop()}.${name}`);
    }
    if (opt.rep) await call("set_variable_replication", { blueprint, variable_name: name, replication: opt.rep });
  }
}

const FOLDER = "/Game/Ash/Characters/Player/Figur";
const AC = `${FOLDER}/AC_AshFigur.AC_AshFigur`;
const SG = `${FOLDER}/SG_AshFigur.SG_AshFigur`;
const PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter.BP_AshPlayerCharacter";
const PSTATE = "/Game/Ash/Core/BP_AshPlayerState.BP_AshPlayerState";
const SKC = { class: "/Script/Engine.SkeletalMeshComponent" }, GRC = { class: "/Script/HairStrandsCore.GroomComponent" };
const OBJ = { class: "/Script/CoreUObject.Object" };
const COLOR = { refPath: "/Script/CoreUObject.LinearColor" };
const AR = o => ({ container: "ARRAY", ...o });
const daten = { category: "Ash|Figur|Listen" };
const STEPS = process.argv.slice(2).filter(a => !a.startsWith("--") && a !== (ONLY || []).join(","));
const step = s => STEPS.includes(s);

if (step("vars")) {
  await ensureVars(AC, [
    // Wahl des Spielers (Feldfolge FELDER) und Name – repliziert, OnRep_Wahl wendet an
    ["Wahl", "name", AR({ rep: "RepNotify", category: "Ash|Figur" })], ["FigurName", "string", { rep: "Replicated", category: "Ash|Figur" }],
    ["Vorschau", "bool", { category: "Ash|Figur" }],
    // Listen aus den CSV (apply_figur.py), gleiche Reihenfolge je Gruppe
    ["TeileArt", "name", AR(daten)], ["TeileZeile", "name", AR(daten)], ["TeileName", "string", AR(daten)], ["TeileGeschlecht", "name", AR(daten)], ["TeileAsset", OBJ, AR(daten)],
    ["FarbenArt", "name", AR(daten)], ["FarbenZeile", "name", AR(daten)], ["FarbenName", "string", AR(daten)], ["FarbenFarbe", COLOR, AR(daten)], ["FarbenP1", "float", AR(daten)], ["FarbenP2", "float", AR(daten)],
    ["BindKopf", "name", AR(daten)], ["BindGroom", "name", AR(daten)], ["BindAsset", OBJ, AR(daten)], ["BindGroomAsset", OBJ, AR(daten)],
    // Laufzeit-Verweise (Init)
    ["Face", SKC], ["Body", SKC], ["Hair", GRC], ["Beard", GRC], ["Brows", GRC], ["Bereit", "bool"]]);
  await call("compile_blueprint", { blueprint: { refPath: AC }, warnings_as_errors: false });
  await ensureVars(SG, [["Wahl", "name", AR({})], ["FigurName", "string"], ["Version", "int"]]);
  await call("compile_blueprint", { blueprint: { refPath: SG }, warnings_as_errors: false });
  await ensureVars(PSTATE, [["AshFigurWahl", "name", AR({ rep: "Replicated", category: "Ash|Figur" })], ["AshFigurName", "string", { rep: "Replicated", category: "Ash|Figur" }], ["AshFigurGesetzt", "bool", { rep: "Replicated", category: "Ash|Figur" }]]);
  await call("compile_blueprint", { blueprint: { refPath: PSTATE }, warnings_as_errors: false });
  console.log(`${TAG} vars AC`, (await call("list_variables", { blueprint: { refPath: AC } })).length, "SG", (await call("list_variables", { blueprint: { refPath: SG } })).length, "PS", (await call("list_variables", { blueprint: { refPath: PSTATE } })).length);
}

// ---------- Aufgabe 3: Anwenden ----------
// Variablen-Getter: Listen in Kategorie Ash|Figur|Listen, Wahl/FigurName/Vorschau in Ash|Figur, Laufzeit-Verweise in Default.
const V = n => `(Variables|Default|Get${n})`;
const F = n => `(Variables|Ash|Figur|Get${n})`;
const L = n => `(Variables|Ash|Figur|Listen|Get${n})`;
const OK = x => `(Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName ${x}) "None")`;
const NAME_LEER = x => `(Utilities|String|EqualExactly(String) (Utilities|Name|NameToString ${x}) "None")`;
const WAHL = i => `(Utilities|Array|Get(acopy) ${F("Wahl")} ${i})`;
const SKC_CAST = x => `(Utilities|Casting|CastToSkeletalMeshComponent :Object ${x})`;
const GRC_CAST = x => `(Utilities|Casting|CastToGroomComponent :Object ${x})`;
// Groom-Bauteil: Groom + Bindung setzen oder leeren, danach Haarfarbe (Melanin/Rötung) auf alle Material-Plätze als dynamische Instanz.
// Leere Zeile = Bauteil bleibt wie im Blueprint (Standardfigur). Zeile ohne Asset (Haar_Keins/Bart_Keiner) = Groom leeren.
const GROOM = (comp, feld, farbfeld) => `
  (bind z${comp} ${WAHL(feld)})
  (if (not ${NAME_LEER(`z${comp}`)})
    (bind t${comp} (CallFunction|FindeTeil :Zeile z${comp}))
    (if (CallFunction|FindeTeil|Gefunden t${comp})
      (bind g${comp} (CallFunction|FindeGroomKopf :Kopf kopf :Groom z${comp}))
      (bind ga${comp} (select ${OK(`(CallFunction|FindeGroomKopf|GroomAsset g${comp})`)} (CallFunction|FindeGroomKopf|GroomAsset g${comp}) (CallFunction|FindeTeil|Asset t${comp})))
      (if ${OK(`ga${comp}`)}
        (Groom|SetGroomAsset :self ${V(comp)} :Asset ga${comp})
        (Groom|SetBindingAsset :self ${V(comp)} :InBinding (CallFunction|FindeGroomKopf|Bindung g${comp}))
        (else
          (Groom|SetGroomAsset :self ${V(comp)})))))
  (bind f${comp} (CallFunction|FindeFarbe :Art "Haarfarbe" :Zeile ${WAHL(farbfeld)}))
  (if (CallFunction|FindeFarbe|Gefunden f${comp})
    (for k (Utilities|Array|Range 0 (- (Rendering|Material|GetNumMaterials :self ${V(comp)}) 1))
      (bind m${comp} (Rendering|Material|CreateDynamicMaterialInstance :self ${V(comp)} :ElementIndex k))
      (Rendering|Material|SetScalarParameterValue :self m${comp} :ParameterName "Melanin" :Value (CallFunction|FindeFarbe|P1 f${comp}))
      (Rendering|Material|SetScalarParameterValue :self m${comp} :ParameterName "Redness" :Value (CallFunction|FindeFarbe|P2 f${comp}))))`;

if (step("logik")) {
  await writeFn(AC, "Init", [], `(fn Init ()
  ; Bauteile des Besitzers nach Namen merken (Spielfigur und Vorschau-Aktor): Mesh/CharacterMesh0, MH_Face, MH_Hair, MH_Beard, MH_Eyebrows
  (for c (Actor|GetComponentsByClass :self (Components|GetOwner) :ComponentClass "/Script/Engine.ActorComponent")
    (bind n (Utilities|GetObjectName c))
    (if (or (Utilities|String|EqualExactly(String) n "CharacterMesh0") (Utilities|String|EqualExactly(String) n "Mesh"))
      (Variables|Default|SetBody ${SKC_CAST("c")}))
    (if (Utilities|String|EqualExactly(String) n "MH_Face")
      (Variables|Default|SetFace ${SKC_CAST("c")}))
    (if (Utilities|String|EqualExactly(String) n "MH_Hair")
      (Variables|Default|SetHair ${GRC_CAST("c")}))
    (if (Utilities|String|EqualExactly(String) n "MH_Beard")
      (Variables|Default|SetBeard ${GRC_CAST("c")}))
    (if (Utilities|String|EqualExactly(String) n "MH_Eyebrows")
      (Variables|Default|SetBrows ${GRC_CAST("c")})))
  (Variables|Default|SetBereit (and ${OK(V("Face"))} ${OK(V("Body"))})))`);

  await writeFn(AC, "FindeTeil", [["Zeile", "name"], ["Asset", OBJ, "out"], ["Gefunden", "bool", "out"]], `(fn FindeTeil (Zeile)
  ; Zeilenname -> Asset aus TeileZeile/TeileAsset; unbekannt -> Gefunden false
  (bind i (Utilities|Array|FindItem ${L("TeileZeile")} Zeile))
  (if (>= i 0)
    (return :Asset (Utilities|Array|Get(acopy) ${L("TeileAsset")} i) :Gefunden true)
    (else (return :Gefunden false))))`);

  await writeFn(AC, "FindeGroomKopf", [["Kopf", "name"], ["Groom", "name"], ["GroomAsset", OBJ, "out"], ["Bindung", OBJ, "out"]], `(fn FindeGroomKopf (Kopf Groom)
  ; Kopf × Groom -> angepasste Groom-Kopie (BindGroomAsset, leer = Groom aus TeileAsset) und Bindung
  (for i (Utilities|Array|Range 0 (- (Utilities|Array|Length ${L("BindKopf")}) 1))
    (if (and (Utilities|Name|Equal(Name) (Utilities|Array|Get(acopy) ${L("BindKopf")} i) Kopf) (Utilities|Name|Equal(Name) (Utilities|Array|Get(acopy) ${L("BindGroom")} i) Groom))
      (return :GroomAsset (Utilities|Array|Get(acopy) ${L("BindGroomAsset")} i) :Bindung (Utilities|Array|Get(acopy) ${L("BindAsset")} i))))
  (return))`);

  await writeFn(AC, "FindeFarbe", [["Art", "name"], ["Zeile", "name"], ["P1", "float", "out"], ["P2", "float", "out"], ["Gefunden", "bool", "out"]], `(fn FindeFarbe (Art Zeile)
  ; Art + Zeilenname -> P1/P2 (Hautton: Rot-/Helligkeitsfaktor, Haar: Melanin/Rötung, Augen: Hue/Value)
  (bind i (Utilities|Array|FindItem ${L("FarbenZeile")} Zeile))
  (if (and (>= i 0) (Utilities|Name|Equal(Name) (Utilities|Array|Get(acopy) ${L("FarbenArt")} i) Art))
    (return :P1 (Utilities|Array|Get(acopy) ${L("FarbenP1")} i) :P2 (Utilities|Array|Get(acopy) ${L("FarbenP2")} i) :Gefunden true)
    (else (return :Gefunden false))))`);

  await writeFn(AC, "Anwenden", [], `(fn Anwenden ()
  ; Wahl (Feldfolge Kopf, Hautton, Haar, Haarfarbe, Bart, Bartfarbe, Brauen, Augenfarbe, …) auf die Bauteile anwenden; wiederholbar.
  (if (not ${V("Bereit")}) (CallFunction|Init))
  (if ${V("Bereit")}
    (bind kopf ${WAHL(0)})
    (if ${NAME_LEER("kopf")} (bind kopf "Kopf_K1"))
    (bind tk (CallFunction|FindeTeil :Zeile kopf))
    (if (and (CallFunction|FindeTeil|Gefunden tk) ${OK("(CallFunction|FindeTeil|Asset tk)")})
      (Components|SkeletalMesh|SetSkeletalMeshAsset :self ${V("Face")} :NewMesh (Utilities|Casting|CastToSkeletalMesh :Object (CallFunction|FindeTeil|Asset tk)))
      (bind skin0 (Rendering|Material|GetMaterial :self ${V("Face")} :ElementIndex (Rendering|Material|GetMaterialIndex :self ${V("Face")} :MaterialSlotName "head_LOD1_shader_shader")))
      (Rendering|Material|SetMaterialbyName :self ${V("Face")} :MaterialSlotName "head_LOD3_shader_shader" :Material skin0)
      (Rendering|Material|SetMaterialbyName :self ${V("Face")} :MaterialSlotName "head_LOD57_shader_shader" :Material skin0))
    (bind fh (CallFunction|FindeFarbe :Art "Hautton" :Zeile ${WAHL(1)}))
    (if (CallFunction|FindeFarbe|Gefunden fh)
      (bind p1 (CallFunction|FindeFarbe|P1 fh))
      (bind p2 (CallFunction|FindeFarbe|P2 fh))
      (bind tint (Math|Color|MakeColor :R p1 :G (* p2 0.95) :B (* p2 0.85) :A 1.0))
      (bind i1 (Rendering|Material|GetMaterialIndex :self ${V("Face")} :MaterialSlotName "head_LOD1_shader_shader"))
      (bind fm (Rendering|Material|CreateDynamicMaterialInstance :self ${V("Face")} :ElementIndex i1))
      (Rendering|Material|SetVectorParameterValue :self fm :ParameterName "AshSkinTint" :Value tint)
      (Rendering|Material|SetMaterialbyName :self ${V("Face")} :MaterialSlotName "head_LOD3_shader_shader" :Material fm)
      (Rendering|Material|SetMaterialbyName :self ${V("Face")} :MaterialSlotName "head_LOD57_shader_shader" :Material fm)
      (bind bm0 (Rendering|Material|GetMaterial :self ${V("Body")} :ElementIndex 0))
      (Utilities|Casting|CastToMaterialInstanceDynamic :Object bm0
        (:then (Rendering|Material|SetVectorParameterValue :self (Utilities|Casting|CastToMaterialInstanceDynamic :Object bm0) :ParameterName "AshSkinTint" :Value tint))
        (:CastFailed (Rendering|Material|SetVectorParameterValue :self (Rendering|Material|CreateDynamicMaterialInstance :self ${V("Body")} :ElementIndex 0) :ParameterName "AshSkinTint" :Value tint))))
    ${GROOM("Hair", 2, 3)}
    ${GROOM("Beard", 4, 5)}
    ${GROOM("Brows", 6, 3)}
    (bind fa (CallFunction|FindeFarbe :Art "Augenfarbe" :Zeile ${WAHL(7)}))
    (if (CallFunction|FindeFarbe|Gefunden fa)
      (for s (Utilities|Array|MakeArray "eyeLeft_shader_shader" "eyeRight_shader_shader")
        (bind em (Rendering|Material|CreateDynamicMaterialInstance :self ${V("Face")} :ElementIndex (Rendering|Material|GetMaterialIndex :self ${V("Face")} :MaterialSlotName s)))
        (Rendering|Material|SetScalarParameterValue :self em :ParameterName "Iris Primary Color Hue" :Value (CallFunction|FindeFarbe|P1 fa))
        (Rendering|Material|SetScalarParameterValue :self em :ParameterName "Iris Primary Color Value" :Value (CallFunction|FindeFarbe|P2 fa))))))`);

  await writeFn(AC, "SetzeFigurLokal", [["NeueWahl", "name", "in"], ["NeuerName", "string", "in"]], `(fn SetzeFigurLokal (NeueWahl NeuerName)
  ; Wahl und Name setzen und sofort anwenden (Server, Vorschau)
  (Variables|Ash|Figur|SetWahl NeueWahl)
  (Variables|Ash|Figur|SetFigurName NeuerName)
  (CallFunction|Anwenden))`);

  await writeFn(AC, "OnRep_Wahl", [], `(fn OnRep_Wahl ()
  ; Replikation angekommen (auch Spätbeitritt) -> anwenden
  (CallFunction|Anwenden))`);

  if (!ONLY) await call("write_graph_dsl", { graph: { refPath: `${AC}:EventGraph` }, code: `(event EventBeginPlay
  (CallFunction|Init)
  (if (> (Utilities|Array|Length ${F("Wahl")}) 0) (CallFunction|Anwenden)))` });
  await call("compile_blueprint", { blueprint: { refPath: AC }, warnings_as_errors: true });
  console.log(`${TAG} logik geschrieben und kompiliert`);
}
