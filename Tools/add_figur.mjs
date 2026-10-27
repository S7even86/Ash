// Charakter-Erstellung (Plan docs/superpowers/plans/2026-10-25-charakter-erstellung-teil1.md): Logik von AC_AshFigur (Bauteil
// „AshFigur“ an BP_AshPlayerCharacter, angelegt mit Tools/setup_combat_components.py AC_AshFigur), SG_AshFigur (setup_figur.py sg)
// und die Felder in BP_AshPlayerState. Muster Tools/add_kleidung.mjs.
// Teile: vars (Aufgabe 1) | rpc (Aufgabe 0 Teil 2: Körper von ServerSetzeFigur, Ereignis von Hand) | logik (Aufgabe 3: Init, FindeTeil, FindeFarbe, FindeBindung, Anwenden, SetzeFigurLokal, OnRep)
//        | datei (Aufgabe 4: Figur-Datei, Kodieren/Dekodieren über ESRPGs vier Anpassungszahlen, Abgleich-Timer)
// Aufruf: MSYS_NO_PATHCONV=1 node Tools/add_figur.mjs <vars|logik|datei ...> [--only Funktion1,Funktion2]   (Editor offen, kein Play)
// Feldfolge der Wahl (Index = Feld), gleich in apply_figur.py / check_figur.py / add_figur_menu.mjs:
export const FELDER = ["Kopf", "Hautton", "Haar", "Haarfarbe", "Bart", "Bartfarbe", "Brauen", "Augenfarbe", "Narbe", "Taetowierung", "Sommersprossen", "Alter", "Schmutz",
  "Taetowierung2", "Taetowierung3", "Tattoofarbe", "Tattoofarbe2", "Tattoofarbe3"];   // 27.10.: drei Tattoos, je eigene Farbe (13–17)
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
  for (const [pn, pt, dir, container] of params) {
    const input_param = dir !== "out";
    const container_type = container ?? null;   // "ARRAY" für Listen-Parameter (26.10.)
    if (typeof pt === "string") await call("add_function_param", { graph, param_name: pn, param_type: pt, input_param, container_type });
    else if (pt.class) await call("add_object_function_param", { graph, param_name: pn, object_class: { refPath: pt.class }, input_param, container_type });
    else await call("add_struct_function_param", { graph, param_name: pn, struct_type: pt, input_param, container_type });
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
    ["TeileStaerke", "float", AR(daten)], ["TeileMaterial", OBJ, AR(daten)],   // Teil 2: Stärke der Auflage, Gesichts-Instanz je Kopf
    ["NarbeZeilen", "name", AR(daten)], ["TaetowierungZeilen", "name", AR(daten)], ["SommersprossenZeilen", "name", AR(daten)], ["AlterZeilen", "name", AR(daten)], ["SchmutzZeilen", "name", AR(daten)], ["TattoofarbeZeilen", "name", AR(daten)],
    ["FarbenArt", "name", AR(daten)], ["FarbenZeile", "name", AR(daten)], ["FarbenName", "string", AR(daten)], ["FarbenFarbe", COLOR, AR(daten)], ["FarbenP1", "float", AR(daten)], ["FarbenP2", "float", AR(daten)],
    ["BindKopf", "name", AR(daten)], ["BindGroom", "name", AR(daten)], ["BindAsset", OBJ, AR(daten)], ["BindGroomAsset", OBJ, AR(daten)], ["BindSchluessel", "name", AR(daten)],
    ["KopfZeilen", "name", AR(daten)], ["HaarZeilen", "name", AR(daten)], ["BartZeilen", "name", AR(daten)], ["BrauenZeilen", "name", AR(daten)], ["HauttonZeilen", "name", AR(daten)], ["HaarfarbeZeilen", "name", AR(daten)], ["AugenZeilen", "name", AR(daten)],
    ["LetzteKodierung", "int", AR({})], ["LeerNamen", "name", AR({})], ["DateiGesendet", "bool"],   // DateiGesendet: eigene Figur-Datei einmal an den Server (26.10.)
    // Laufzeit-Verweise (Init)
    ["Face", SKC], ["Body", SKC], ["Hair", GRC], ["Beard", GRC], ["Brows", GRC], ["Lashes", GRC], ["Mustache", GRC], ["Bereit", "bool"]]);
  await call("compile_blueprint", { blueprint: { refPath: AC }, warnings_as_errors: false });
  await ensureVars(SG, [["Wahl", "name", AR({})], ["FigurName", "string"], ["Version", "int"]]);
  await call("compile_blueprint", { blueprint: { refPath: SG }, warnings_as_errors: false });
  await ensureVars(PSTATE, [["AshFigurWahl", "name", AR({ rep: "Replicated", category: "Ash|Figur" })], ["AshFigurName", "string", { rep: "Replicated", category: "Ash|Figur" }], ["AshFigurGesetzt", "bool", { rep: "Replicated", category: "Ash|Figur" }]]);
  await call("compile_blueprint", { blueprint: { refPath: PSTATE }, warnings_as_errors: false });
  console.log(`${TAG} vars AC`, (await call("list_variables", { blueprint: { refPath: AC } })).length, "SG", (await call("list_variables", { blueprint: { refPath: SG } })).length, "PS", (await call("list_variables", { blueprint: { refPath: PSTATE } })).length);
}

// ---------- Aufgabe 3: Anwenden ----------
// Variablen-Getter: Listen in Kategorie Ash|Figur|Listen, Wahl/FigurName/Vorschau in Ash|Figur, Laufzeit-Verweise in Default.
// DSL-Regeln (26.10.): Rückgaben positional, eine je Funktion -> Suchfunktionen liefern einen Index (-1 = nicht gefunden).
const V = n => `(Variables|Default|Get${n})`;
const F = n => `(Variables|Ash|Figur|Get${n})`;
const L = n => `(Variables|Ash|Figur|Listen|Get${n})`;
const AT = (liste, i) => `(Utilities|Array|Get(acopy) ${L(liste)} ${i})`;
const OK = x => `(Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName ${x}) "None")`;
const NAME_LEER = x => `(Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) ${x}) "None")`;
const WAHL = i => `(Utilities|Array|Get(acopy) ${F("Wahl")} ${i})`;
const SKIN = '"Basecolor Global Multiply Post-Bake"';
// Groom-Bauteil: Groom + Bindung setzen oder leeren, danach Haarfarbe (Melanin/Rötung) als dynamische Instanzen auf alle Plätze.
// Leere Zeile = Bauteil bleibt wie im Blueprint (Standardfigur). Zeile ohne Asset (Haar_Keins/Bart_Keiner) = Groom leeren.
const GROOM = (comp, feld, farbfeld) => `
  (bind z${comp} ${WAHL(feld)})
  (if (not ${NAME_LEER(`z${comp}`)})
    (bind i${comp} (CallFunction|FindeTeilIndex :Zeile z${comp}))
    (if (>= i${comp} 0)
      (bind j${comp} (CallFunction|FindeBindungIndex :Kopf kopf :Groom z${comp}))
      (bind ga${comp} (select (>= j${comp} 0) ${AT("BindGroomAsset", `j${comp}`)} ${AT("TeileAsset", `i${comp}`)}))
      (if ${OK(`ga${comp}`)}
        (Groom|SetGroomAsset :self ${V(comp)} :Asset (Utilities|Casting|CastToGroomAsset :Object ga${comp}))
        (if (>= j${comp} 0)
          (Groom|SetBindingAsset :self ${V(comp)} :InBinding (Utilities|Casting|CastToGroomBindingAsset :Object ${AT("BindAsset", `j${comp}`)})))
        (else
          (Groom|SetGroomAsset :self ${V(comp)})))))
  (bind f${comp} (CallFunction|FindeFarbeIndex :Zeile ${WAHL(farbfeld)}))
  (if (>= f${comp} 0)
    ; Haarfarbe auf alle Material-Plätze des Grooms (Strähnen, Karten, Helm); legt dynamische Instanzen selbst an.
    ; Epics M_hair_v4 heißt die Parameter hairMelanin/hairRedness (26.10.: "Melanin"/"Redness" griffen ins Leere, alle Farben sahen gleich aus);
    ; Ombre/Highlights/Region sind Schichten mit eigenem Melanin, die folgen derselben Farbe, sonst bleiben Spitzen und Strähnchen braun.
    ${["hair", "Ombre", "Highlights", "Region"].map(pre => `(Rendering|Material|SetScalarParameterValueonMaterials :self ${V(comp)} :ParameterName "${pre}Melanin" :ParameterValue (+ (* ${AT("FarbenP1", `f${comp}`)} grau) (* 0.12 alterA)))
    (Rendering|Material|SetScalarParameterValueonMaterials :self ${V(comp)} :ParameterName "${pre}Redness" :ParameterValue (* ${AT("FarbenP2", `f${comp}`)} grau))`).join("\n    ")})`;

// 27.10.: ein Tattoo (Zeile feld, Farbe farbfeld) auf Schicht n ("", "2", "3"): Gesichtsmaske (TeileAsset) und Körpermaske (TeileMaterial),
// Stärke, Farbe aus FarbenFarbe (fehlt die Farbe: Tinte). Felder ab 13 über WahlFeld, alte Figur-Dateien haben nur 13 Felder.
const TATTOO = (feld, farbfeld, n) => `
    (bind tz${n} (CallFunction|WahlFeld :I ${feld}))
    (bind ti${n} (CallFunction|FindeTeilIndex :Zeile tz${n}))
    (bind tq${n} (Math|Integer|Max(Integer) ti${n} 0))
    (bind tg${n} ${AT("TeileAsset", `tq${n}`)})
    (bind tk${n} ${AT("TeileMaterial", `tq${n}`)})
    (bind og${n} (and (>= ti${n} 0) ${OK(`tg${n}`)}))
    (bind ok${n} (and (>= ti${n} 0) ${OK(`tk${n}`)}))
    (Rendering|Material|SetScalarParameterValueonMaterials :self ${V("Face")} :ParameterName "AshTattooStrength${n}" :ParameterValue (select og${n} ${AT("TeileStaerke", `tq${n}`)} 0.0))
    (if og${n} (CallFunction|SetzeMaske :Comp ${V("Face")} :Param "AshTattoo${n}" :Tex tg${n}))
    (Rendering|Material|SetScalarParameterValueonMaterials :self ${V("Body")} :ParameterName "AshTattooStrength${n}" :ParameterValue (select ok${n} 1.0 0.0))
    (if ok${n} (CallFunction|SetzeMaske :Comp ${V("Body")} :Param "AshTattoo${n}" :Tex tk${n}))
    (bind cz${n} (CallFunction|WahlFeld :I ${farbfeld}))
    (bind cf${n} (CallFunction|FindeFarbeIndex :Zeile cz${n}))
    (bind ci${n} (select (>= cf${n} 0) cf${n} tinte))
    (if (>= ci${n} 0)
      (Rendering|Material|SetVectorParameterValueonMaterials :self ${V("Face")} :ParameterName "AshTattooColor${n}" :ParameterValue ${AT("FarbenFarbe", `ci${n}`)})
      (Rendering|Material|SetVectorParameterValueonMaterials :self ${V("Body")} :ParameterName "AshTattooColor${n}" :ParameterValue ${AT("FarbenFarbe", `ci${n}`)}))`;

// Teil 2: eine Auflage (Feld der Wahl) auf das Gesicht legen: Index -> Maske (TeileAsset) + Stärke (TeileStaerke); i<feld>/t<feld>/s<feld> bleiben gebunden
const AUFLAGE = (feld, maske, staerke) => `
    (bind z${feld} ${WAHL(feld)})
    (bind i${feld} (CallFunction|FindeTeilIndex :Zeile z${feld}))
    (bind t${feld} (select (>= i${feld} 0) ${AT("TeileAsset", `i${feld}`)} ${AT("TeileAsset", "0")}))
    (bind s${feld} (select (and (>= i${feld} 0) ${OK(`t${feld}`)}) ${AT("TeileStaerke", `i${feld}`)} 0.0))
    (if (>= i${feld} 0)
      (Rendering|Material|SetScalarParameterValueonMaterials :self ${V("Face")} :ParameterName "${staerke}" :ParameterValue s${feld})
      (if ${OK(`t${feld}`)}
        (CallFunction|SetzeMaske :Comp ${V("Face")} :Param "${maske}" :Tex t${feld})))`;

if (step("logik")) {
  await writeFn(AC, "SetzeMaske", [["Comp", SKC], ["Param", "name"], ["Tex", OBJ]], `(fn SetzeMaske (Comp Param Tex)
  ; Textur-Parameter auf alle dynamischen Instanzen eines Meshes (die legt SetScalarParameterValueOnMaterials vorher an)
  (for i (range (Rendering|Material|GetNumMaterials :self Comp))
    (bind mid (Utilities|Casting|CastToMaterialInstanceDynamic :Object (Rendering|Material|GetMaterial :self Comp :ElementIndex i)))
    (if ${OK("mid")}
      (Rendering|Material|SetTextureParameterValue :self mid :ParameterName Param :Value (Utilities|Casting|CastToTexture :Object Tex)))))`);
  await writeFn(AC, "Init", [], `(fn Init ()
  ; Bauteile des Besitzers nach Namen merken (Spielfigur und Vorschau-Aktor)
  (for c (Actor|GetComponentsByClass :self (Components|GetOwner) :ComponentClass "/Script/Engine.ActorComponent")
    (bind n (Utilities|GetObjectName c))
    (if (or (Utilities|String|EqualExactly(String) n "CharacterMesh0") (Utilities|String|EqualExactly(String) n "Mesh"))
      (Variables|Default|SetBody (Utilities|Casting|CastToSkeletalMeshComponent :Object c)))
    (if (Utilities|String|EqualExactly(String) n "MH_Face")
      (Variables|Default|SetFace (Utilities|Casting|CastToSkeletalMeshComponent :Object c)))
    (if (Utilities|String|EqualExactly(String) n "MH_Hair")
      (Variables|Default|SetHair (Utilities|Casting|CastToGroomComponent :Object c)))
    (if (Utilities|String|EqualExactly(String) n "MH_Beard")
      (Variables|Default|SetBeard (Utilities|Casting|CastToGroomComponent :Object c)))
    (if (Utilities|String|EqualExactly(String) n "MH_Eyebrows")
      (Variables|Default|SetBrows (Utilities|Casting|CastToGroomComponent :Object c)))
    (if (Utilities|String|EqualExactly(String) n "MH_Eyelashes")
      (Variables|Default|SetLashes (Utilities|Casting|CastToGroomComponent :Object c)))
    (if (Utilities|String|EqualExactly(String) n "MH_Mustache")
      (Variables|Default|SetMustache (Utilities|Casting|CastToGroomComponent :Object c))))
  (Variables|Default|SetBereit (and ${OK(V("Face"))} ${OK(V("Body"))})))`);

  await writeFn(AC, "WahlFeld", [["I", "int"], ["Zeile", "name", "out"]], `(fn WahlFeld (I)
  ; Feld I der Wahl; fehlt es (Figur-Datei mit 13 Feldern von vor dem 27.10.) -> leerer Name statt Zugriff hinter dem Listenende
  (if (< I (Utilities|Array|Length ${F("Wahl")}))
    (return (Utilities|Array|Get(acopy) ${F("Wahl")} I)))
  (return))`);

  await writeFn(AC, "FindeTeilIndex", [["Zeile", "name"], ["Index", "int", "out"]], `(fn FindeTeilIndex (Zeile)
  ; Zeilenname -> Index in TeileZeile/TeileAsset, -1 = unbekannt
  (return (Utilities|Array|FindItem ${L("TeileZeile")} Zeile)))`);

  await writeFn(AC, "FindeBindungIndex", [["Kopf", "name"], ["Groom", "name"], ["Index", "int", "out"]], `(fn FindeBindungIndex (Kopf Groom)
  ; Kopf × Groom -> Index in BindSchluessel (Schlüssel "<Kopf>+<Groom>", von apply_figur.py), -1 = keine angepasste Kopie
  (return (Utilities|Array|FindItem ${L("BindSchluessel")} (Utilities|String|StringToName (Utilities|String|Append (Utilities|String|Append (Utilities|String|ToString(Name) Kopf) "+") (Utilities|String|ToString(Name) Groom))))))`);

  await writeFn(AC, "FindeFarbeIndex", [["Zeile", "name"], ["Index", "int", "out"]], `(fn FindeFarbeIndex (Zeile)
  ; Zeilenname -> Index in FarbenZeile (Hautton/Haarfarbe/Augenfarbe sind über die Namen eindeutig), -1 = unbekannt
  (return (Utilities|Array|FindItem ${L("FarbenZeile")} Zeile)))`);

  await writeFn(AC, "Anwenden", [], `(fn Anwenden ()
  ; Wahl (Feldfolge Kopf, Hautton, Haar, Haarfarbe, Bart, Bartfarbe, Brauen, Augenfarbe, …) auf die Bauteile anwenden; wiederholbar.
  (if (not ${V("Bereit")}) (CallFunction|Init))
  (if ${V("Bereit")}
    (bind w0 ${WAHL(0)})
    (bind kopf (select ${NAME_LEER("w0")} "Kopf_K1" w0))
    (bind ik (CallFunction|FindeTeilIndex :Zeile kopf))
    (if (>= ik 0)
      (bind km ${AT("TeileAsset", "ik")})
      (if ${OK("km")}
        (Components|SkeletalMesh|SetSkeletalMeshAsset :self ${V("Face")} :NewMesh (Utilities|Casting|CastToSkeletalMesh :Object km))
        ; Teil 2: Gesichts-Instanz des Kopfes (MI_AshFace_K<n>, Elternmaterial M_AshFaceBaked mit Ash-Schicht) auf den Haut-Platz
        (bind kmat ${AT("TeileMaterial", "ik")})
        (if ${OK("kmat")}
          (Rendering|Material|SetMaterialbyName :self ${V("Face")} :MaterialSlotName "head_LOD1_shader_shader" :Material (Utilities|Casting|CastToMaterialInterface :Object kmat)))
        (bind skin0 (Rendering|Material|GetMaterial :self ${V("Face")} :ElementIndex (Rendering|Material|GetMaterialIndex :self ${V("Face")} :MaterialSlotName "head_LOD1_shader_shader")))
        (Rendering|Material|SetMaterialbyName :self ${V("Face")} :MaterialSlotName "head_LOD3_shader_shader" :Material skin0)
        (Rendering|Material|SetMaterialbyName :self ${V("Face")} :MaterialSlotName "head_LOD57_shader_shader" :Material skin0)))
    (bind fh (CallFunction|FindeFarbeIndex :Zeile ${WAHL(1)}))
    (if (>= fh 0)
      (bind p1 ${AT("FarbenP1", "fh")})
      (bind p2 ${AT("FarbenP2", "fh")})
      (bind tint (Utilities|Struct|MakeLinearColor :R p1 :G (* p2 0.95) :B (* p2 0.85) :A 1.0))
      ; Multiplikator auf alle Plätze von Gesicht (Kopf-Slots LOD1/3/57, Augen/Zähne ohne den Parameter bleiben unberührt) und Körper
      ; (die Instanz von AshKleidung mit den Masken wird weiterverwendet)
      (Rendering|Material|SetVectorParameterValueonMaterials :self ${V("Face")} :ParameterName ${SKIN} :ParameterValue tint)
      (Rendering|Material|SetVectorParameterValueonMaterials :self ${V("Body")} :ParameterName ${SKIN} :ParameterValue tint))
    ; Teil 2, Alter (Feld 11): Stufe 0–1 aus TeileStaerke; Haar-, Bart- und Brauen-Melanin werden Richtung Grau gezogen
    (bind alterZ ${WAHL(11)})
    (bind alterI (CallFunction|FindeTeilIndex :Zeile alterZ))
    (bind alterS (select (>= alterI 0) ${AT("TeileStaerke", "alterI")} 0.0))
    ; Grau = Melanin und Rötung aller Schichten Richtung 0,12/0 ziehen (gemessen 26.10.: 0,15 ohne Rötung = weißgrau; halbe Werte wirken blond)
    ; nichtlinear (Stufe³): Mittel kaum, Reif angegraut, Alt weiß; dazwischen wirkt gleichmäßig gesenktes Melanin sonst blond
    (bind alterA (* alterS (* alterS alterS)))
    (bind grau (- 1.0 alterA))
    ${GROOM("Hair", 2, 3)}
    ${GROOM("Beard", 4, 5)}
    ${GROOM("Brows", 6, 3)}
    ; Wimpern je Kopf aus dem Kopf-Bake (Schlüssel "<Kopf>+Wimpern", Tabellen); Schnurrbart der Standardfigur aus: er ist an das
    ; K1-Gesicht gebunden und zerrte auf K2–K4 Strähnen über die Wange (26.10.), die Bärte des Fensters decken die Oberlippe selbst ab
    (bind jl (CallFunction|FindeBindungIndex :Kopf kopf :Groom "Wimpern"))
    (if (and (>= jl 0) ${OK(V("Lashes"))})
      (Groom|SetGroomAsset :self ${V("Lashes")} :Asset (Utilities|Casting|CastToGroomAsset :Object ${AT("BindGroomAsset", "jl")}))
      (Groom|SetBindingAsset :self ${V("Lashes")} :InBinding (Utilities|Casting|CastToGroomBindingAsset :Object ${AT("BindAsset", "jl")})))
    (if ${OK(V("Mustache"))}
      (Groom|SetGroomAsset :self ${V("Mustache")}))
    (bind fa (CallFunction|FindeFarbeIndex :Zeile ${WAHL(7)}))
    (if (>= fa 0)
      ; Augen: Epics gebackene Augen-Instanzen (MI_Eye*_Baked, Schalter "Use Baked Material") ignorieren Hue/Value. Deshalb eigene
      ; Instanzen ohne Bake-Schalter (MI_AshEye_L/R unter Player/Figur, prozedurale Iris) auf die Augen-Slots, dann Hue/Value (26.10.)
      (Rendering|Material|SetMaterialbyName :self ${V("Face")} :MaterialSlotName "eyeLeft_shader_shader" :Material "/Game/Ash/Characters/Player/Figur/MI_AshEye_L.MI_AshEye_L")
      (Rendering|Material|SetMaterialbyName :self ${V("Face")} :MaterialSlotName "eyeRight_shader_shader" :Material "/Game/Ash/Characters/Player/Figur/MI_AshEye_R.MI_AshEye_R")
      (Rendering|Material|SetScalarParameterValueonMaterials :self ${V("Face")} :ParameterName "Iris Primary Color Hue" :ParameterValue ${AT("FarbenP1", "fa")})
      (Rendering|Material|SetScalarParameterValueonMaterials :self ${V("Face")} :ParameterName "Iris Primary Color Value" :ParameterValue ${AT("FarbenP2", "fa")}))
    ; Teil 2: Auflagen (Felder 8 Narbe, 9 Tätowierung, 10 Sommersprossen, 12 Schmutz): Maske aus TeileAsset über die dynamischen Instanzen
    ; (SetTextureParameterValueOnMaterials gibt es am Mesh nicht), Stärke aus TeileStaerke; leere Zeile (Keine) = Stärke 0
    ${AUFLAGE(8, "AshScar", "AshScarStrength")}
    ; 27.10.: drei Tattoos (Felder 9/13/14), je Gesicht und Körper, Farbe je Tattoo (Felder 15/16/17); Standardfarbe Tinte
    (bind tinte (CallFunction|FindeFarbeIndex :Zeile "Tattoo_Tinte"))
    ${TATTOO(9, 15, "")}
    ${TATTOO(13, 16, "2")}
    ${TATTOO(14, 17, "3")}
    ${AUFLAGE(10, "AshFreckles", "AshFrecklesStrength")}
    ${AUFLAGE(12, "AshDirt", "AshDirtStrength")}
    (if (>= i12 0)
      (Rendering|Material|SetScalarParameterValueonMaterials :self ${V("Body")} :ParameterName "AshDirtStrength" :ParameterValue s12)
      (if ${OK("t12")}
        (CallFunction|SetzeMaske :Comp ${V("Body")} :Param "AshDirt" :Tex "/Game/Ash/Characters/Player/Figur/Masken/T_AshDirt_Body.T_AshDirt_Body")))
    ; Alter: Haut entsättigen (AshAge) und Hautdetail-Normalen verstärken
    (Rendering|Material|SetScalarParameterValueonMaterials :self ${V("Face")} :ParameterName "AshAge" :ParameterValue alterS)
    (Rendering|Material|SetScalarParameterValueonMaterials :self ${V("Body")} :ParameterName "AshAge" :ParameterValue alterS)
    (Rendering|Material|SetScalarParameterValueonMaterials :self ${V("Face")} :ParameterName "Micro Skin Normal Strength" :ParameterValue (+ 1.0 (* alterS 2.0)))))`);

  await writeFn(AC, "SetzeFigurLokal", [["NeueWahl", "name", "in", "ARRAY"], ["NeuerName", "string", "in"]], `(fn SetzeFigurLokal (NeueWahl NeuerName)
  ; Wahl und Name setzen und sofort anwenden (Server, Vorschau)
  (Variables|Ash|Figur|SetWahl NeueWahl)
  (Variables|Ash|Figur|SetFigurName NeuerName)
  (CallFunction|Anwenden))`);

  await writeFn(AC, "OnRep_Wahl", [], `(fn OnRep_Wahl ()
  ; Replikation angekommen (auch Spätbeitritt) -> anwenden
  (CallFunction|Anwenden))`);

  // BeginPlay schreibt nur Schritt „datei“ (mit Abgleich-Timer). 26.10.: ein späterer „logik“-Lauf hatte den Timer überschrieben,
  // im Tal kam keine Figur mehr an (Ins-Tal-Prüfung). Darum hier nichts mehr am Ereignisgraphen.
  await call("compile_blueprint", { blueprint: { refPath: AC }, warnings_as_errors: true });
  console.log(`${TAG} logik geschrieben und kompiliert`);
}

// ---------- Aufgabe 4: Figur-Datei, Übergabe über ESRPGs Anpassungszahlen ----------
// Kein eigenes Server-Ereignis (die DSL kann eigenen Ereignissen keine typisierten Parameter geben, 26.10.). Stattdessen der ESRPG-Weg:
// UI_MainMenu hält HairTypeIndex/HairColorIndex/PantsColorIndex/SkinColorIndex -> MakeStartingPlayerData -> TransferPlayerData ->
// BP_Character_Player (repliziert, im Weltspielstand, nach dem Tod zurück). Wir packen je zwei Felder in eine Zahl (Index*100+Index):
//   HairTypeIndex = Haar*100+Haarfarbe | HairColorIndex = Bart*100+Bartfarbe | PantsColorIndex = Brauen*100+Augen | SkinColorIndex = Kopf*100+Hautton
// Index = Stelle in KopfZeilen/HaarZeilen/… (apply_figur.py), 0 = Standardfigur. Das Bauteil gleicht die vier Zahlen alle 0,5 s ab.
const SG_C = `${FOLDER}/SG_AshFigur.SG_AshFigur_C`;
const CHP = "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player.BP_Character_Player";
const ZEILE = (liste, i) => `(Utilities|Array|Get(acopy) ${L(liste)} ${i})`;

if (step("datei")) {
  await writeFn(AC, "Dekodieren", [["H", "int"], ["HC", "int"], ["PC", "int"], ["SC", "int"]], `(fn Dekodieren (H HC PC SC)
  ; vier ESRPG-Zahlen -> Wahl (8 Felder) -> anwenden. Kein Ganzzahl-Rest in der DSL: Hunderter per Abrunden, Rest per Differenz.
  (bind scH (Math|Float|Floor (/ SC 100.0)))
  (bind hH (Math|Float|Floor (/ H 100.0)))
  (bind hcH (Math|Float|Floor (/ HC 100.0)))
  (bind pcH (Math|Float|Floor (/ PC 100.0)))
  ; MakeArray hat in der DSL nur einen Pin -> Liste leeren und acht Einträge anhängen
  (Utilities|Array|Clear ${F("Wahl")})
  (Utilities|Array|Add ${F("Wahl")} ${ZEILE("KopfZeilen", "scH")})
  (Utilities|Array|Add ${F("Wahl")} ${ZEILE("HauttonZeilen", "(- SC (* scH 100))")})
  (Utilities|Array|Add ${F("Wahl")} ${ZEILE("HaarZeilen", "hH")})
  (Utilities|Array|Add ${F("Wahl")} ${ZEILE("HaarfarbeZeilen", "(- H (* hH 100))")})
  (Utilities|Array|Add ${F("Wahl")} ${ZEILE("BartZeilen", "hcH")})
  (Utilities|Array|Add ${F("Wahl")} ${ZEILE("HaarfarbeZeilen", "(- HC (* hcH 100))")})
  (Utilities|Array|Add ${F("Wahl")} ${ZEILE("BrauenZeilen", "pcH")})
  (Utilities|Array|Add ${F("Wahl")} ${ZEILE("AugenZeilen", "(- PC (* pcH 100))")})
  (CallFunction|Anwenden))`);

  await writeFn(AC, "Kodieren", [["W", "name", "in", "ARRAY"], ["H", "int", "out"], ["HC", "int", "out"], ["PC", "int", "out"], ["SC", "int", "out"]], `(fn Kodieren (W)
  ; Wahl -> vier ESRPG-Zahlen (unbekannte Zeile = 0 = Standard; FindItem liefert -1 -> Max mit 0)
  (bind kopf (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${L("KopfZeilen")} (Utilities|Array|Get(acopy) W 0)) 0))
  (bind haut (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${L("HauttonZeilen")} (Utilities|Array|Get(acopy) W 1)) 0))
  (bind haar (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${L("HaarZeilen")} (Utilities|Array|Get(acopy) W 2)) 0))
  (bind haarf (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${L("HaarfarbeZeilen")} (Utilities|Array|Get(acopy) W 3)) 0))
  (bind bart (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${L("BartZeilen")} (Utilities|Array|Get(acopy) W 4)) 0))
  (bind bartf (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${L("HaarfarbeZeilen")} (Utilities|Array|Get(acopy) W 5)) 0))
  (bind brauen (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${L("BrauenZeilen")} (Utilities|Array|Get(acopy) W 6)) 0))
  (bind augen (Math|Integer|Max(Integer) (Utilities|Array|FindItem ${L("AugenZeilen")} (Utilities|Array|Get(acopy) W 7)) 0))
  (return (+ (* haar 100) haarf) (+ (* bart 100) bartf) (+ (* brauen 100) augen) (+ (* kopf 100) haut)))`);

  await writeFn(AC, "Abgleich", [], `(fn Abgleich ()
  ; alle 0,5 s: die vier ESRPG-Zahlen der Figur lesen (repliziert; Spielstart, Beitritt, Spätbeitritt, Tod, Laden) und bei Änderung anwenden
  (bind ch (Utilities|Casting|CastToBP_Character_Player :Object (Components|GetOwner))
    (:then
      (bind h (Class|BPCharacterPlayer|GetHairTypeIndex :self ch))
      (bind hc (Class|BPCharacterPlayer|GetHairColorIndex :self ch))
      (bind pc (Class|BPCharacterPlayer|GetPantsColorIndex :self ch))
      (bind sc (Class|BPCharacterPlayer|GetSkinColorIndex :self ch))
      ; einmal je Figur: die eigene Figur-Datei (13 Felder + Name) an den Server, Gast wie Host (Aufgabe 0, Teil 2). Nicht an die vier
      ; ESRPG-Zahlen gekoppelt: ein Gast mit Standardfigur hat vier Nullen, die sich nie „ändern“ (Koop-Prüfung 26.10.). Wartet, bis die Figur
      ; dem eigenen Spieler gehört (sonst verwirft der Server den Aufruf).
      (if (and (not ${V("DateiGesendet")}) (Pawn|IsLocallyControlled :self ch))
        (Variables|Default|SetDateiGesendet true)
        (bind (w n g) (CallFunction|LadeFigurDatei))
        (if g (CallFunction|ServerSetzeFigur :NeueWahl w :NeuerName n)))
      (bind alt ${V("LetzteKodierung")})
      ; Teil 2: sobald eine volle Wahl (13 Felder, Server-Ereignis/Replikation) da ist, nicht mehr aus den vier ESRPG-Zahlen überschreiben
      (if (and (< (Utilities|Array|Length ${F("Wahl")}) 13) (or (or (!= h (Utilities|Array|Get(acopy) alt 0)) (!= hc (Utilities|Array|Get(acopy) alt 1))) (or (!= pc (Utilities|Array|Get(acopy) alt 2)) (!= sc (Utilities|Array|Get(acopy) alt 3)))))
        (Utilities|Array|Clear ${V("LetzteKodierung")})
        (Utilities|Array|Add ${V("LetzteKodierung")} h)
        (Utilities|Array|Add ${V("LetzteKodierung")} hc)
        (Utilities|Array|Add ${V("LetzteKodierung")} pc)
        (Utilities|Array|Add ${V("LetzteKodierung")} sc)
        (CallFunction|Dekodieren :H h :HC hc :PC pc :SC sc)))
    (:CastFailed)))`);

  await writeFn(AC, "SpeichereFigurDatei", [["W", "name", "in", "ARRAY"], ["Name", "string"]], `(fn SpeichereFigurDatei (W Name)
  ; Figur-Datei je Spieler (Slot AshFigur, Nutzer 0)
  (bind sg (Utilities|Casting|CastToSG_AshFigur :Object (SaveGame|CreateSaveGameObject :SaveGameClass "${SG_C}"))
    (:then
      (Class|SGAshFigur|SetWahl :self sg :Wahl W)
      (Class|SGAshFigur|SetFigurName :self sg :FigurName Name)
      (Class|SGAshFigur|SetVersion :self sg :Version 1)
      (SaveGame|SaveGametoSlot :SaveGameObject sg :SlotName "AshFigur" :UserIndex 0))
    (:CastFailed)))`);

  await writeFn(AC, "LadeFigurDatei", [["W", "name", "out", "ARRAY"], ["Name", "string", "out"], ["Gefunden", "bool", "out"]], `(fn LadeFigurDatei ()
  ; Figur-Datei lesen; fehlt sie -> Gefunden false (Standardfigur)
  (if (SaveGame|DoesSaveGameExist :SlotName "AshFigur" :UserIndex 0)
    (bind sg (Utilities|Casting|CastToSG_AshFigur :Object (SaveGame|LoadGamefromSlot :SlotName "AshFigur" :UserIndex 0))
      (:then
        (return (Class|SGAshFigur|GetWahl :self sg) (Class|SGAshFigur|GetFigurName :self sg) true))
      (:CastFailed
        (return ${V("LeerNamen")} "" false)))
    (else
      (return ${V("LeerNamen")} "" false))))`);

  if (!ONLY) await call("write_graph_dsl", { graph: { refPath: `${AC}:EventGraph` }, code: `(event EventBeginPlay
  (CallFunction|Init)
  (if (> (Utilities|Array|Length ${F("Wahl")}) 0) (CallFunction|Anwenden))
  (if (not ${F("Vorschau")})
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Abgleich" :Time 0.5 :bLooping true)))` });
  await call("compile_blueprint", { blueprint: { refPath: AC }, warnings_as_errors: true });
  console.log(`${TAG} datei geschrieben und kompiliert`);
}

if (step("rpc")) {
  // Aufgabe 0 (Teil 2): Ereignis ServerSetzeFigur (NeueWahl Name[], NeuerName String; Run on Server, Reliable) hat S7even von Hand angelegt
  // (Anleitung §55, 26.10.) – Werkzeuge und DSL können keine typisierten Pins/Server-Flags. Hier nur den Körper: Wahl + Name setzen und anwenden;
  // Wahl ist RepNotify, OnRep_Wahl wendet bei allen Mitspielern an.
  await call("write_graph_dsl", { graph: { refPath: `${AC}:EventGraph` }, code: `(event Custom|ServerSetzeFigur (NeueWahl NeuerName)
  (CallFunction|SetzeFigurLokal :NeueWahl NeueWahl :NeuerName NeuerName))` });
  await call("compile_blueprint", { blueprint: { refPath: AC }, warnings_as_errors: true });
  console.log(`${TAG} rpc geschrieben und kompiliert`);
}
