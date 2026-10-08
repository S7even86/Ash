// Interface Task 1 (Paket 13), Stil-Grundlage, Editor-Teil. Blueprint-DSL und Editor-Oberfläche über das Unreal MCP.
// Ablauf: Tools/setup_ui_style.py -> dieses Skript (MSYS_NO_PATHCONV=1 node Tools/add_ui_style.mjs) -> setup_ui_style.py (Speichern).
// Editor offen, kein Play, Editor-Oberfläche Englisch (DSL und Slate-Texte vergleichen englische Namen).
//   1) Aufzählungen E_Ash* und Strukturen S_Ash* bekommen ihre Glieder über die Editor-Oberfläche (SlateInspector: Asset-Editor
//      öffnen, „Add Enumerator“/„Add Variable“, Namen tippen, Typ im Typ-Menü suchen). Python und die Blueprint-Werkzeuge des MCP
//      können keine Glieder anlegen. Danach ruft das Skript setup_ui_style.py, das jetzt DT_AshUiStyle und DT_AshPlaces anlegt.
//   2) BFL_AshUI: GetStyle, GetFont, Px, GetBrush, Restyle (+ Helfer je Widget-Typ), StyleText, StyleKeyBox, MakeKeyHint,
//      GetPlaces, GetPlaceName.
//   3) WBP_AshStyleProbe: Testfenster mit ESRPG-Schrift (12/19/28 px), ESRPG-Rahmen, Knopf, Balken; Knopf „Restyle“ ruft
//      BFL_AshUI.Restyle(self, Seen, HUD) über die Funktion DoRestyle (die Prüfung ruft DoRestyle direkt).
// Nachtrag Task 2 (07.10., Review Task 1): Aufzählung E_AshWindow (Fensterzustand des HUD); Restyle steigt in ESRPG-UserWidgets
// über EntryOf (bekannte Variable je Klasse, Tabelle ENTRY) + FindRoot ein (GetRootWidget ist in 5.8 nicht Blueprint-aufrufbar);
// RestyleUserWidget für Klassen ohne Tabellen-Eintrag; RestyleText färbt nur festgelegte Farben (UseColor_Specified) um;
// RestyleButton tauscht nur die drei Pinsel (ESRPG-Klicktöne, Disabled-Optik, Abstände bleiben).
import { execFileSync } from "node:child_process";
import { writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";

const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const UMG = "UMGToolSet.UMGToolSet";
const OT = "editor_toolset.toolsets.object.ObjectTools";
const SLATE = "SlateInspectorToolset.SlateInspectorToolset";
const PY = "G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe";
const CORE = "/Game/Ash/Core";
const BFL = `${CORE}/BFL_AshUI.BFL_AshUI`;
const PROBE = "/Game/Ash/UI/Windows/WBP_AshStyleProbe.WBP_AshStyleProbe";
const TAG = "ASH-UISTYLE";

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
const tmp = mkdtempSync(`${tmpdir()}/ash-uistyle-`);
function editorPy(code, name) {
  const f = `${tmp}/${name}.py`;
  writeFileSync(f, code);
  return execFileSync(PY, ["G:/Game/Tools/ue_remote.py", f, "--project", "Ash", "--timeout", "300"]).toString();
}

// ---------- 1) Glieder der Aufzählungen und Strukturen über die Editor-Oberfläche ----------
const slate = (tool, args) => call(tool, args, SLATE);
const refOf = l => (l.match(/\[ref=([a-z]+\d+)\]/) || [])[1];
const label = l => (l.match(/^\s*\w+ "([^"]*)"/) || [])[1];
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function snapshot() { return String(await slate("Snapshot", { ref: "", maxDepth: 120 })).split(/\r?\n/); }
async function windowLines(title) {
  // Zeilen des Fensters mit diesem Titel (Asset-Editoren teilen sich ein Fenster; der Titel ist der aktive Reiter);
  // ohne Titel ("") = das aufgeklappte Typ-Menü
  const head = title ? `window "${title}"` : "window [pos";
  for (let tries = 0; tries < 20; tries++) {
    const all = await snapshot();
    const i = all.findIndex(l => l.startsWith(head));
    if (i >= 0) { const j = all.findIndex((l, k) => k > i && l.startsWith("window")); return all.slice(i, j < 0 ? undefined : j); }
    await sleep(250);
  }
  throw new Error(`${TAG}: Fenster ${title || "Typ-Menü"} nicht gefunden`);
}
async function until(read, ok, what, act) {
  // Oberfläche bis zu 6 s abfragen, bis ok(Zustand) gilt; act() läuft zu Beginn und nach je 2 s ohne Erfolg erneut
  // (nach jeder Änderung baut sich die Details-Liste neu auf, alte Refs werden ungültig)
  for (let t = 0; t < 30; t++) {
    if (act && t % 10 === 0) await act();
    await sleep(200);
    const v = await read();
    if (ok(v)) return v;
  }
  throw new Error(`${TAG}: ${what} kommt in der Oberfläche nicht an`);
}
const typeInto = (ref, text) => slate("Type", { ref, text: "\b".repeat(60) + text, submit: true });   // \b löscht den alten Namen
const button = async (title, text) => refOf((await windowLines(title)).find(l => l.includes(`button "${text}"`)));
async function openAsset(path) {
  editorPy(`import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("${TAG}: Play läuft")
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([unreal.load_asset("${path}")])
`, "open");
  execFileSync("powershell", ["-NoProfile", "-File", "G:/Game/Tools/editor_foreground.ps1"]);   // verkleinert sieht Slate keine Fenster
  await slate("Observe", { ref: "", maxDepth: 120 });
}

async function ensureEnum(name, values) {
  await openAsset(`${CORE}/${name}`);
  const rows = async () => {
    const w = await windowLines(name);
    return w.flatMap((l, i) => {
      if (!(l.includes('text "Display Name"') && /^\s*textbox/.test(w[i + 1]))) return [];
      const del = w.slice(i + 2).find(x => /^\s*button \[pos=\d+,\d+ size=20,18\]/.test(x) || x.includes('text "Display Name"'));
      return [{ text: label(w[i + 1]), ref: refOf(w[i + 1]), delRef: del && !del.includes("Display Name") ? refOf(del) : null }];
    });
  };
  let r = await rows();
  while (r.length < values.length) {
    const n = r.length, add = await button(name, "Add Enumerator");
    r = await until(rows, x => x.length > n, "Add Enumerator", () => slate("Click", { ref: add }));
  }
  while (r.length > values.length) {   // überzählige (aus einem abgebrochenen Lauf) über das Löschen-Symbol der Zeile
    const n = r.length;
    r = await until(rows, x => x.length < n, "Enumerator löschen", async () => slate("Click", { ref: (await rows())[n - 1].delRef }));
  }
  for (let i = 0; i < values.length; i++) {
    if (r[i].text !== values[i]) r = await until(rows, x => x[i].text === values[i], `Name ${values[i]}`, async () => typeInto((await rows())[i].ref, values[i]));
  }
  console.log(`${TAG} ${name}: ${r.map(x => x.text).join(", ")}`);
}

// Glied: [Name, Typ-Beschriftung im Menü, Suchtext, Container ("Array"/"Map"), Werttyp bei Map: [Beschriftung, Suchtext]]
async function closePopups() {
  // offene Menüs ohne Titel (z. B. von einem abgebrochenen Versuch) schließen, damit das nächste Menü eindeutig ist
  for (const w of [...await slate("Windows", { action: "list" }).then(JSON.parse)].reverse()) if (!w.title) await slate("Windows", { action: "close", index: w.index });
}
async function pickType(comboRef, wanted, search) {
  await closePopups();
  const isBox = l => /textbox "Search"/.test(l);
  const box = (await until(() => windowLines("").catch(() => []), x => x.some(isBox), "Typ-Menü", () => slate("Click", { ref: comboRef }))).find(isBox);
  await slate("Type", { ref: refOf(box), text: search });
  const hit = l => /^\s*generic "/.test(l) && label(l) === wanted;
  await until(() => windowLines(""), x => x.some(hit), `Typ ${wanted} im Menü (Suche ${search})`);
  await sleep(500);   // die Liste filtert noch nach
  const p = await windowLines("");
  const i = p.findIndex(hit);
  await slate("Click", { ref: refOf(/^\s*menu \[/.test(p[i + 1]) ? p[i + 1] : p[i]) });   // Objekt-Typen: Untermenü = Objekt-Referenz
  await sleep(300);
  await closePopups();
}
async function structRows(name) {
  const w = await windowLines(name);
  // Typ-, Container- und (bei Map) Werttyp-Auswahl einer Zeile; die Zeile endet mit ihrem Knopf „Reset to Default“
  const combos = from => { const out = []; for (let k = from + 1; k < w.length && out.length < 3; k++) { if (w[k].includes('button "Reset to Default"')) break; if (/^\s*combobox \[pos=(?!0,0)/.test(w[k])) out.push(k); } return out; };
  const typeLabel = k => { for (let j = k + 1; j < w.length && j < k + 6; j++) { const t = w[j].match(/^\s*text "([^"]*)"/); if (t) return t[1]; } return ""; };
  return w.flatMap((l, i) => {
    if (!/^\s*textbox "/.test(l) || !/^\s*textbox \[/.test(w[i + 1] || "")) return [];
    const c = combos(i);
    if (c.length < 2) return [];
    return [{ name: label(l), nameRef: refOf(l), typeRef: refOf(w[c[0]]), type: typeLabel(c[0]), contRef: refOf(w[c[1]]),
      valueRef: c[2] !== undefined ? refOf(w[c[2]]) : null, value: c[2] !== undefined ? typeLabel(c[2]) : null }];
  });
}
async function memberTypes(name) {
  // Glieder laut ObjectTools (Namen klein geschrieben -> JSON-Typ)
  const props = JSON.parse(await call("list_properties", { instance: { refPath: `${CORE}/${name}.${name}` } }, OT));
  return Object.fromEntries(Object.entries(props).map(([k, v]) => [k.toLowerCase(), v.type]));
}
async function ensureStruct(name, members) {
  await openAsset(`${CORE}/${name}`);
  const rows = () => structRows(name);
  let r = await rows();
  for (let i = 0; i < members.length; i++) {
    const [mn, type, search, container, value] = members[i];
    if (!r[i]) { const n = r.length, add = await button(name, "Add Variable"); r = await until(rows, x => x.length > n, "Add Variable", () => slate("Click", { ref: add })); }
    if (r[i].name !== mn) r = await until(rows, x => x[i].name === mn, `Name ${mn}`, async () => typeInto((await rows())[i].nameRef, mn));
    if (r[i].type !== type) r = await until(rows, x => x[i].type === type, `Typ ${type} für ${mn}`, async () => pickType((await rows())[i].typeRef, type, search));
    const isArray = async () => (await memberTypes(name))[mn.toLowerCase()] === "array";
    if (container === "Array" && !(await isArray())) await until(isArray, x => x, `Array für ${mn}`, async () => slate("SelectOption", { ref: (await rows())[i].contRef, value: "Array" }));
    if (container === "Map" && !r[i].valueRef) r = await until(rows, x => x[i].valueRef, `Map für ${mn}`, async () => slate("SelectOption", { ref: (await rows())[i].contRef, value: "Map" }));
    if (value && r[i].value !== value[0]) r = await until(rows, x => x[i].value === value[0], `Werttyp ${value[0]} für ${mn}`, async () => pickType((await rows())[i].valueRef, value[0], value[1]));
    r = await rows();
  }
  const have = Object.keys(await memberTypes(name)), want = members.map(([mn]) => mn.toLowerCase());
  if (JSON.stringify(have) !== JSON.stringify(want)) throw new Error(`${TAG}: ${name} hat ${have}, erwartet ${want}`);
  console.log(`${TAG} ${name}: ${r.map(x => `${x.name}:${x.type}${x.value ? "->" + x.value : ""}`).join(", ")}`);
}

await ensureEnum("E_AshFontRole", ["Titel", "Fliess", "FliessFett", "Erzaehl"]);
await ensureEnum("E_AshRestyleScope", ["HUD", "Window", "Menu"]);
await ensureEnum("E_AshHudDensity", ["Voll", "Schlank", "Aus"]);
await ensureEnum("E_AshMarkerType", ["Flagge", "Mitspieler", "Grab", "Questziel", "Ort"]);
// Fensterzustand des HUD (Task 2, WBP_AshHUD.OpenWindow); Bauen bleibt für ESRPG-Zustände, ein Bau-Fenster gibt es nicht
await ensureEnum("E_AshWindow", ["None", "Inventar", "Fertigkeiten", "Tagebuch", "Karte", "Herstellen", "Handel", "Bauen", "Beute",
  "Dialog", "Einstellungen", "Berufe", "Zauberbuch"]);   // Berufe/Zauberbuch: Fenster-Ring (Nacharbeit Inventar 08.10.)
const COLOR_MEMBER = name => [name, "Linear Color", "Linear Color"];
await ensureStruct("S_AshUiStyle", [
  ...["Text", "TextDim", "Gold", "Health", "Stamina", "Hunger", "Thirst", "Warmth", "Cold", "XP", "GoodQuality", "Red", "Box", "Window",
    "WindowOpaque", "Tooltip", "Line", "LineSoft", "BuildWood", "BuildStone"].map(COLOR_MEMBER),
  ["BaseFontPx", "Float", "Float"], ["MinFontPx", "Float", "Float"],
  ["EsrpgFrameTextures", "Name", "Name", "Array"],
  ["Brushes", "Name", "Name", "Map", ["Texture 2D", "Texture 2D"]],
  ["BrushMarginPx", "Name", "Name", "Map", ["Float", "Float"]]]);
await ensureStruct("S_AshPlace", [["Id", "Name", "Name"], ["Name", "Text", "Text"], ["Location", "Vector", "Vector"],
  ["Radius", "Float", "Float"], ["Icon", "Texture 2D", "Texture 2D"], ["Services", "Text", "Text"]]);
await ensureStruct("S_AshCompassMarker", [["Location", "Vector", "Vector"], ["Type", "E Ash Marker Type", "E_AshMarkerType"],
  ["Label", "Text", "Text"], ["Color", "Linear Color", "Linear Color"]]);
// Asset-Editoren wieder schließen; dann legt setup_ui_style.py die Tabellen an (die Strukturen haben jetzt ihre Glieder)
editorPy(`import unreal
aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
for n in ("E_AshFontRole", "E_AshRestyleScope", "E_AshHudDensity", "E_AshMarkerType", "E_AshWindow", "S_AshUiStyle", "S_AshPlace", "S_AshCompassMarker"):
    aes.close_all_editors_for_asset(unreal.load_asset("${CORE}/" + n))
`, "close");
console.log(editorPy("exec(open('G:/Game/Tools/setup_ui_style.py', encoding='utf-8').read())", "setup").trim().split(/\r?\n/).filter(l => !/importiert/.test(l)).join("\n"));

// ---------- 2) Funktionsbibliothek BFL_AshUI ----------
// Signaturen setzt Python (BlueprintGraphEditor.add_graph_input_parameter mit EdGraphPinType aus Text): die MCP-Werkzeuge
// kennen keine Aufzählungs- und keine Referenz-Parameter. Danach schreibt die DSL die Körper.
const STYLE_DT = "/Game/Ash/UI/Style/DT_AshUiStyle.DT_AshUiStyle";
const PLACES_DT = `${CORE}/DT_AshPlaces.DT_AshPlaces`;
const ST_ID = `${CORE}/Localization/ST_Ash_UI.ST_Ash_UI`;
const FONT = n => `/Game/Ash/UI/Style/${n}.${n}`;
const T = {
  float: '(PinCategory="real",PinSubCategory="double")', name: '(PinCategory="name")', text: '(PinCategory="text")', bool: '(PinCategory="bool")',
  struct: p => `(PinCategory="struct",PinSubCategoryObject="${p}")`, obj: c => `(PinCategory="object",PinSubCategoryObject="${c}")`,
  enum: e => `(PinCategory="byte",PinSubCategoryObject="${e}")`,
  array: t => t.replace(/\)$/, ",ContainerType=Array)"), ref: t => t.replace(/\)$/, ",bIsReference=True)"),
};
const W = c => T.obj(`/Script/UMG.${c}`);
const S_STYLE = T.struct(`${CORE}/S_AshUiStyle.S_AshUiStyle`), S_PLACE = T.struct(`${CORE}/S_AshPlace.S_AshPlace`);
const BRUSH = T.struct("/Script/SlateCore.SlateBrush"), COLOR = T.struct("/Script/CoreUObject.LinearColor");
const ROLE = T.enum(`${CORE}/E_AshFontRole.E_AshFontRole`), SCOPE = T.enum(`${CORE}/E_AshRestyleScope.E_AshRestyleScope`);
// [Name, rein?, Eingänge, Ausgänge, lokale Variablen]
const SIGS = [
  ["GetStyle", true, [], [["Style", S_STYLE]], []],
  ["GetFont", true, [["Role", ROLE], ["SizePx", T.float]], [["Font", T.struct("/Script/SlateCore.SlateFontInfo")]], []],
  ["Px", true, [["PercentOfWidth", T.float]], [["Pixels", T.float]], []],
  ["GetBrush", true, [["Name", T.name]], [["Brush", BRUSH]], []],
  ["FrameBrush", true, [["Scope", SCOPE]], [["Name", T.name]], []],
  ["IsEsrpgFrame", true, [["Brush", BRUSH]], [["bFrame", T.bool]], []],
  ["StyleText", false, [["Text", W("TextBlock")], ["Role", ROLE], ["SizePx", T.float], ["Color", COLOR]], [], []],
  ["StyleKeyBox", false, [["Text", W("TextBlock")]], [], []],
  ["MakeKeyHint", false, [["Key", T.text], ["Verb", T.text]], [["Hint", W("Widget")]], []],
  ["TextRole", true, [["SizePx", T.float], ["Upper", T.bool], ["Bold", T.bool]], [["Role", ROLE]], []],
  ["RestyleText", false, [["Text", W("TextBlock")]], [], []],
  ["RestyleBorder", false, [["Border", W("Border")], ["Frame", T.name]], [], []],
  ["RestyleImage", false, [["Image", W("Image")], ["Frame", T.name]], [], []],
  ["RestyleButton", false, [["Button", W("Button")]], [], []],
  ["RestyleBar", false, [["Bar", W("ProgressBar")]], [], []],
  ["RestyleSlider", false, [["Slider", W("Slider")]], [], []],
  ["RestyleWidget", false, [["Widget", W("Widget")], ["Scope", SCOPE]], [], []],
  ["FindRoot", false, [["Widget", W("Widget")]], [["Root", W("Widget")]], [["Current", W("Widget")]]],
  ["EntryOf", false, [["UserWidget", W("UserWidget")]], [["Entry", W("Widget")]], []],
  ["Restyle", false, [["Root", W("Widget")], ["Seen", T.ref(T.array(W("Widget")))], ["Scope", SCOPE]], [], []],
  ["RestyleUserWidget", false, [["UserWidget", W("UserWidget")], ["KnownChild", W("Widget")], ["Seen", T.ref(T.array(W("Widget")))],
    ["Scope", SCOPE]], [], []],
  ["GetPlaces", true, [], [["Places", T.array(S_PLACE)]], [["Found", T.array(S_PLACE)]]],
  ["GetPlaceName", true, [["Location", T.struct("/Script/CoreUObject.Vector")]], [["PlaceName", T.text]],
    [["AllPlaces", T.array(S_PLACE)], ["BestDist", T.float], ["BestName", T.text]]],
];
const graphNames = async bp => (await call("list_graphs", { blueprint: { refPath: bp } })).map(g => g.refPath.split(":").pop());
async function ensureSignatures(bp, sigs) {
  // fehlende Funktionen/Parameter/lokale Variablen in einem Python-Lauf anlegen (vorhandene bleiben)
  const have = await graphNames(bp), todo = [];
  for (const [name, pure, ins, outs, locals] of sigs) {
    let hin = [], hout = [];
    if (have.includes(name)) {
      const nodes = (await call("find_nodes", { graph: { refPath: `${bp}:${name}` }, title: "" })).filter(n => /FunctionEntry|FunctionResult/.test(n.refPath));
      for (const i of await call("get_node_infos", { nodes })) {
        if (/FunctionEntry/.test(i.node.refPath)) hin = i.output_pins.map(p => p.name); else hout = i.input_pins.map(p => p.name);
      }
    }
    todo.push({ name, pure, ins: ins.filter(([n]) => !hin.includes(n)), outs: outs.filter(([n]) => !hout.includes(n)), locals });
  }
  const out = editorPy(`import json, unreal
bp = unreal.load_asset("${bp.split(".")[0]}")
def pin(text):
    t = unreal.EdGraphPinType()
    t.import_text(text)
    return t
for f in json.loads(r'''${JSON.stringify(todo)}'''):
    g = unreal.BlueprintEditorLibrary.find_graph(bp, f["name"]) or unreal.BlueprintEditorLibrary.add_function_graph(bp, f["name"])
    ed = unreal.BlueprintGraphEditor.get_graph_editor(g)
    ed.set_is_pure_function(f["pure"])
    for n, t in f["ins"]:
        ed.add_graph_input_parameter(n, pin(t))
    for n, t in f["outs"]:
        ed.add_graph_output_parameter(n, pin(t))
    known = [str(v) for v in ed.list_local_variable_names()]
    for n, t in f["locals"]:
        if n not in known:
            ed.add_local_variable(n, pin(t))
    if f["ins"] or f["outs"]:
        print("${TAG} Signatur", f["name"], [p[0] for p in f["ins"]], "->", [p[0] for p in f["outs"]])
`, "signatures");
  if (out.trim()) console.log(out.trim());
}
async function writeFn(bp, name, code) {
  const graph = { refPath: `${bp}:${name}` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code });
  console.log(`${TAG} ${bp.split(".").pop()}.${name} geschrieben`);
}
const compile = async (bp, strict = true) => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: strict }); console.log(`${TAG} ${bp.split(".").pop()} kompiliert`); };

const STYLE_FIELDS = ["Text", "TextDim", "Gold", "Health", "Stamina", "Hunger", "Thirst", "Warmth", "Cold", "XP", "GoodQuality", "Red", "Box",
  "Window", "WindowOpaque", "Tooltip", "Line", "LineSoft", "BuildWood", "BuildStone", "BaseFontPx", "MinFontPx", "EsrpgFrameTextures", "Brushes", "BrushMarginPx"];
// Stil-Zeile lesen und zerlegen: danach stehen sText, sTextDim, … sBrushMarginPx bereit
const STYLE = `(bind style (CallFunction|GetStyle))
  (bind (${STYLE_FIELDS.map(f => "s" + f).join(" ")}) (Utilities|Struct|BreakSAshUiStyle style))`;
// Aufzählungs-Glieder heißen intern NewEnumeratorN (Anzeige-Namen siehe ensureEnum); DSL-Schalter und Literale brauchen die internen
const ROLE_ID = { Titel: "NewEnumerator0", Fliess: "NewEnumerator1", FliessFett: "NewEnumerator2", Erzaehl: "NewEnumerator3" };
const SCOPE_ID = { HUD: "NewEnumerator0", Window: "NewEnumerator1", Menu: "NewEnumerator2" };
const BRUSH_OF = n => `(CallFunction|GetBrush :Name "${n}")`;
const WHITE = "(Math|Color|LinearColorWhite)";
const HAS = (s, words) => words.map(w => `(Utilities|String|Contains :SearchIn ${s} :Substring "${w}")`).reduce((a, b) => `(or ${a} ${b})`);
const FONTINFO = (font, typeface) => `(SlateFont|MakeSlateFontInfo :FontObject "${FONT(font)}" :TypefaceFontName "${typeface}" :Size size)`;

await ensureSignatures(BFL, SIGS);
await writeFn(BFL, "GetStyle", `(fn GetStyle ()
  ; Zeile "Default" aus DT_AshUiStyle – die einzige Stelle für Farben, Schriftgrößen und Pinsel
  (bind row (Utilities|GetDataTableRow :DataTable "${STYLE_DT}" :RowName "Default")
    (:then
      (return row))
    (:RowNotFound
      (return (Utilities|Struct|MakeSAshUiStyle)))))`);
await writeFn(BFL, "Px", `(fn Px (PercentOfWidth)
  ; Prozent der Bildbreite (Vorgabe) in Pixel des 1920er-Rasters; die DPI-Skalierung von UMG rechnet auf die echte Auflösung um
  (return (* PercentOfWidth 19.2)))`);
await writeFn(BFL, "GetFont", `(fn GetFont (Role SizePx)
  ; Titel = Oswald 500, Fliess/FliessFett = Source Sans 400/600, Erzaehl = Cormorant Garamond; nie kleiner als MinFontPx
  ; (der Textgröße-Faktor aus den Einstellungen kommt mit Task 6 dazu, bis dahin 1,0)
  ${STYLE}
  (bind size (Math|Float|Max(Float) SizePx sMinFontPx))
  (switch Utilities|FlowControl|Switch|SwitchonE_AshFontRole Role
    (:${ROLE_ID.Titel}   ; Titel
      (return ${FONTINFO("F_AshOswald", "Regular")}))
    (:${ROLE_ID.Fliess}   ; Fliess
      (return ${FONTINFO("F_AshSourceSans", "Regular")}))
    (:${ROLE_ID.FliessFett}   ; FliessFett
      (return ${FONTINFO("F_AshSourceSans", "Bold")}))
    (:${ROLE_ID.Erzaehl}   ; Erzaehl
      (return ${FONTINFO("F_AshCormorant", "Regular")}))))`);
await writeFn(BFL, "GetBrush", `(fn GetBrush (Name)
  ; Pinsel T_AshUI_<Name> (Liste Brushes in DT_AshUiStyle): Bildgröße = halbe Texturgröße (2×-Auflösung); mit 9-Slice-Rand
  ; (BrushMarginPx, 2×-Pixel, Margin = Rand ÷ Texturseite je Achse) als Box, DashedGold als Border, sonst als Image
  ${STYLE}
  (bind (tex found) (Utilities|Map|Find sBrushes Name))
  (bind (px sliced) (Utilities|Map|Find sBrushMarginPx Name))
  (if (not found)
    (return (Utilities|Struct|MakeSlateBrush)))
  (bind w (Rendering|Texture|GetSizeX :self tex))
  (bind h (Rendering|Texture|GetSizeY :self tex))
  (bind size (Math|Vector2D|MakeVector2D (* w 0.5) (* h 0.5)))
  (bind margin (Utilities|Struct|MakeMargin (/ px w) (/ px h) (/ px w) (/ px h)))
  (bind tint (Utilities|Struct|MakeSlateColor :SpecifiedColor ${WHITE} :ColorUseRule "UseColor_Specified"))
  (if (not sliced)
    (return (Utilities|Struct|MakeSlateBrush :TintColor tint :DrawAs "Image" :ImageSize size :ResourceObject tex))
    (elif (== Name "DashedGold")
      (return (Utilities|Struct|MakeSlateBrush :TintColor tint :DrawAs "Border" :ImageSize size :Margin margin :ResourceObject tex))
      (else
        (return (Utilities|Struct|MakeSlateBrush :TintColor tint :DrawAs "Box" :ImageSize size :Margin margin :ResourceObject tex))))))`);
await writeFn(BFL, "FrameBrush", `(fn FrameBrush (Scope)
  ; ESRPG-Rahmen werden im HUD zum Kasten, in Fenstern und Menüs zum Fenster-Grund
  (switch Utilities|FlowControl|Switch|SwitchonE_AshRestyleScope Scope
    (:${SCOPE_ID.HUD}   ; HUD
      (return "Box"))
    (:${SCOPE_ID.Window}   ; Window
      (return "Window"))
    (:${SCOPE_ID.Menu}   ; Menu
      (return "Window"))))`);
await writeFn(BFL, "IsEsrpgFrame", `(fn IsEsrpgFrame (Brush)
  ; liegt auf dem Pinsel eine ESRPG-Rahmen-Textur (Liste EsrpgFrameTextures in DT_AshUiStyle)?
  ${STYLE}
  (bind (tint drawAs tiling mirroring imageSize margin res outline) (Utilities|Struct|BreakSlateBrush Brush))
  (return (Utilities|Array|ContainsItem sEsrpgFrameTextures (Utilities|String|StringToName (Utilities|GetObjectName :Object res)))))`);
await writeFn(BFL, "StyleText", `(fn StyleText (Text Role SizePx Color)
  ; Text in Ash-Schrift und -Farbe, Schlagschatten (0,1) schwarz
  (bind font (CallFunction|GetFont :Role Role :SizePx SizePx))
  (Class|Text|SetFont :self Text :Font font)
  (Class|Text|SetColorandOpacity :self Text :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor Color :ColorUseRule "UseColor_Specified"))
  (Class|Text|SetShadowOffset :self Text :ShadowOffset (Math|Vector2D|MakeVector2D 0.0 1.0))
  (Class|Text|SetShadowColor :self Text :ShadowColorAndOpacity (Math|Color|LinearColorBlack)))`);
await writeFn(BFL, "StyleKeyBox", `(fn StyleKeyBox (Text)
  ; Taste als Kästchen: Oswald in Grundfarbe; liegt der Text in einem Border, bekommt dieser den Pinsel Key
  ${STYLE}
  (CallFunction|StyleText :Text Text :Role "${ROLE_ID.Titel}" :SizePx sMinFontPx :Color sText)
  (bind box (Utilities|Casting|CastToBorder :Object (Widget|GetParent :self Text))
    (:then
      (Appearance|SetBrush :self box :InBrush ${BRUSH_OF("Key")})
      (Class|Border|SetBrushColor :self box :BrushColor ${WHITE})
      (Class|Border|SetPadding :self box :Padding (Utilities|Struct|MakeMargin 6.0 1.0 6.0 1.0)))
    (:CastFailed)))`);
await writeFn(BFL, "MakeKeyHint", `(fn MakeKeyHint (Key Verb)
  ; Fußzeilen-Hinweis: [Taste] Verb – waagerechte Reihe aus Tasten-Kästchen und Verb (Fliess, TextDim)
  ${STYLE}
  (bind outer (Game|GetGameInstance))
  (bind row (Game|ConstructObjectfromClass :Class "/Script/UMG.HorizontalBox" :self outer))
  (bind keyBox (Game|ConstructObjectfromClass :Class "/Script/UMG.Border" :self outer))
  (bind keyText (Game|ConstructObjectfromClass :Class "/Script/UMG.TextBlock" :self outer))
  (bind verbText (Game|ConstructObjectfromClass :Class "/Script/UMG.TextBlock" :self outer))
  (Widget|SetText(Text) :self keyText :InText Key)
  (Widget|Panel|AddChild :self keyBox :Content keyText)
  (CallFunction|StyleKeyBox :Text keyText)
  (Widget|SetText(Text) :self verbText :InText Verb)
  (CallFunction|StyleText :Text verbText :Role "${ROLE_ID.Fliess}" :SizePx sMinFontPx :Color sTextDim)
  (Widget|AddChildtoHorizontalBox :self row :Content keyBox)
  (bind verbSlot (Widget|AddChildtoHorizontalBox :self row :Content verbText))
  (Class|HorizontalBoxSlot|SetPadding :self verbSlot :Padding (Utilities|Struct|MakeMargin 6.0 0.0 0.0 0.0))
  (return row))`);
await writeFn(BFL, "TextRole", `(fn TextRole (SizePx Upper Bold)
  ; Rolle eines ESRPG-Textes: ab 24 px oder in Versalien Titel, sonst Fliess (FliessFett, wenn die Schrift "Bold" heißt)
  (if (or (>= SizePx 24.0) Upper)
    (return "${ROLE_ID.Titel}")
    (elif Bold
      (return "${ROLE_ID.FliessFett}")
      (else
        (return "${ROLE_ID.Fliess}")))))`);
await writeFn(BFL, "RestyleText", `(fn RestyleText (Text)
  ; Rolle über TextRole; Größe bleibt (mindestens MinFontPx). Farbe nur, wenn sie festgelegt ist (UseColor_Specified): Weiß
  ; (sRGB ab 247 je Kanal = linear 0,930) -> Text, Grau (R=G=B, sRGB 120–200 = linear 0,188–0,578) -> TextDim, andere bleiben.
  ; Geerbte Farben (Inherited/Foreground) bleiben unangetastet – ihr SpecifiedColor ist intern Magenta und würde sonst sichtbar.
  ${STYLE}
  (bind (fobj fmat foutline typeface size spacing skew mono stencil monoWidth) (Utilities|Struct|BreakSlateFontInfo (Class|Text|GetFont :self Text)))
  (bind original (Class|Text|GetColorandOpacity :self Text))
  (bind (color rule) (Utilities|Struct|BreakSlateColor original))
  (bind (r g b a) (Utilities|Struct|BreakLinearColor color))
  (bind str (Utilities|String|ToString(Text) (Widget|GetText(Text) :self Text)))
  (bind upper (and (Utilities|String|EqualExactly(String) str (Utilities|String|ToUpper str)) (not (Utilities|String|EqualExactly(String) str (Utilities|String|ToLower str)))))
  (bind bold (Utilities|String|Contains :SearchIn (Utilities|String|ToString(Name) typeface) :Substring "Bold"))
  (bind white (and (and (>= r 0.93) (>= g 0.93)) (>= b 0.93)))
  (bind grey (and (and (< (Math|Float|Absolute(Float) (- r g)) 0.01) (< (Math|Float|Absolute(Float) (- g b)) 0.01)) (and (>= r 0.188) (<= r 0.578))))
  (bind newColor (Math|Color|SelectColor :A sText :B (Math|Color|SelectColor :A sTextDim :B color :bPickA grey) :bPickA white))
  (bind role (CallFunction|TextRole :SizePx size :Upper upper :Bold bold))
  (CallFunction|StyleText :Text Text :Role role :SizePx size :Color newColor)
  (if (Utilities|Enum|NotEqual(Enum) rule (Utilities|Enum|LiteralenumESlateColorStylingMode "UseColor_Specified"))
    (Class|Text|SetColorandOpacity :self Text :ColorAndOpacity original)))`);
await writeFn(BFL, "RestyleBorder", `(fn RestyleBorder (Border Frame)
  ; ESRPG-Rahmen-Textur -> Ash-Pinsel (Box im HUD, Window in Fenstern); der Pinsel bringt seine Farbe selbst mit
  (if (CallFunction|IsEsrpgFrame :Brush (Class|Border|GetBrush :self Border))
    (Appearance|SetBrush :self Border :InBrush (CallFunction|GetBrush :Name Frame))
    (Class|Border|SetBrushColor :self Border :BrushColor ${WHITE})))`);
await writeFn(BFL, "RestyleImage", `(fn RestyleImage (Image Frame)
  ; wie RestyleBorder, für Bilder mit ESRPG-Rahmen-Textur (z. B. Fach-Hintergrund T_UI_Button_001)
  (if (CallFunction|IsEsrpgFrame :Brush (Class|Image|GetBrush :self Image))
    (Class|Image|SetBrush :self Image :Brush (CallFunction|GetBrush :Name Frame))
    (Class|Image|SetColorandOpacity :self Image :ColorAndOpacity ${WHITE})))`);
await writeFn(BFL, "RestyleButton", `(fn RestyleButton (Button)
  ; Knopf: nur Normal/Hover/Pressed tauschen (Pinsel Btn, BtnHover mit Goldlinie, BtnPressed); Disabled-Optik, Vordergrundfarben,
  ; Abstände und die ESRPG-Klick-/Hover-Töne bleiben aus dem bestehenden Stil
  (bind (n h p disabled nf hf pf df np pp pressSound clickSound hoverSound) (Utilities|Struct|BreakButtonStyle (Class|Button|GetStyle :self Button)))
  (Class|Button|SetStyle :self Button :WidgetStyle (Utilities|Struct|MakeButtonStyle :Normal ${BRUSH_OF("Btn")} :Hovered ${BRUSH_OF("BtnHover")}
    :Pressed ${BRUSH_OF("BtnPressed")} :Disabled disabled :NormalForeground nf :HoveredForeground hf :PressedForeground pf
    :DisabledForeground df :NormalPadding np :PressedPadding pp :PressedSlateSound pressSound :ClickedSlateSound clickSound
    :HoveredSlateSound hoverSound)))`);
await writeFn(BFL, "RestyleBar", `(fn RestyleBar (Bar)
  ; Balken: Füllfarbe nach Rolle im Namen (Health, Energy/Stamina, Food/Hunger, Water/Thirst, Durability, XP), sonst Gold;
  ; Grund BarBack, Füllung BarFill
  ${STYLE}
  (bind n (Utilities|GetObjectName :Object Bar))
  (bind c (Math|Color|SelectColor :A sHealth :bPickA ${HAS("n", ["Health"])} :B (Math|Color|SelectColor :A sStamina :bPickA ${HAS("n", ["Energy", "Stamina"])}
    :B (Math|Color|SelectColor :A sHunger :bPickA ${HAS("n", ["Food", "Hunger"])} :B (Math|Color|SelectColor :A sThirst :bPickA ${HAS("n", ["Water", "Thirst"])}
    :B (Math|Color|SelectColor :A sGoodQuality :bPickA ${HAS("n", ["Durability"])} :B (Math|Color|SelectColor :A sXP :bPickA ${HAS("n", ["XP", "Experience"])} :B sGold)))))))
  (Class|ProgressBar|SetFillColorandOpacity :self Bar :FillColorAndOpacity c)
  (Class|ProgressBar|SetStyle :self Bar :WidgetStyle (Utilities|Struct|MakeProgressBarStyle :BackgroundImage ${BRUSH_OF("BarBack")} :FillImage ${BRUSH_OF("BarFill")} :MarqueeImage ${BRUSH_OF("BarFill")})))`);
await writeFn(BFL, "RestyleSlider", `(fn RestyleSlider (Slider)
  ; Schieber: Leiste LineSoft, Griff Gold
  ${STYLE}
  (Class|Slider|SetSliderBarColor :self Slider :SliderBarColor sLineSoft)
  (Class|Slider|SetSliderHandleColor :self Slider :SliderHandleColor sGold))`);
await writeFn(BFL, "RestyleWidget", `(fn RestyleWidget (Widget Scope)
  ; Stil je Widget-Typ (CheckBox und ComboBox bekommen ihre Ash-Stile mit den Einstellungen in Task 6)
  (bind frame (CallFunction|FrameBrush :Scope Scope))
  (bind tb (Utilities|Casting|CastToTextBlock :Object Widget)
    (:then
      (CallFunction|RestyleText :Text tb))
    (:CastFailed
      (bind bd (Utilities|Casting|CastToBorder :Object Widget)
        (:then
          (CallFunction|RestyleBorder :Border bd :Frame frame))
        (:CastFailed
          (bind im (Utilities|Casting|CastToImage :Object Widget)
            (:then
              (CallFunction|RestyleImage :Image im :Frame frame))
            (:CastFailed
              (bind bt (Utilities|Casting|CastToButton :Object Widget)
                (:then
                  (CallFunction|RestyleButton :Button bt))
                (:CastFailed
                  (bind pb (Utilities|Casting|CastToProgressBar :Object Widget)
                    (:then
                      (CallFunction|RestyleBar :Bar pb))
                    (:CastFailed
                      (bind sl (Utilities|Casting|CastToSlider :Object Widget)
                        (:then
                          (CallFunction|RestyleSlider :Slider sl))
                        (:CastFailed)))))))))))))`);
// Einstieg in ESRPG-UserWidgets: GetRootWidget/GetWidgetFromName sind in 5.8 nicht Blueprint-aufrufbar, darum je Klasse eine
// bekannte Widget-Variable (die erste Variable laut Designer, gelesen 07.10. mit UMGToolSet.GetWidgets); FindRoot steigt von dort
// mit GetParent bis zur Wurzel. Ordner unter /Game/EasySurvivalRPG/Blueprints/UserInterface; nicht drin: Debug, UI_HUD (Wurzel des
// HUD selbst), UI_DraggedItem/UI_ItemDropBorder (keine Variable), UI_BuildingMenuSegment (Kind von UI_MenuSegment, wird mitgefangen).
const ENTRY = {
  Elements: "UI_ItemSlot:ButtonItem UI_Button:Btn UI_ItemSlotsBox:ItemSlotsGridBox UI_Item:ItemSizeBox UI_ItemToolTip:ItemIcon " +
    "UI_DescriptionToolTip:DescriptionLabel UI_ToolTip:TitleLabel UI_AbilityItemSlot:ButtonItem UI_AbilityItemToolTip:ItemIcon " +
    "UI_ActiveQuest:QuestNameLabel UI_AttributeValue:AttributeName UI_Blueprint:SelectedBorder UI_CategorySelector:BtnSelectCategory " +
    "UI_ChatMessage:MessageTitleLabel UI_DialogueReply:BtnReply UI_EventMessage:TextLabel UI_GameSave:BtnSelect UI_ImageButton:Button " +
    "UI_InputSelector:InputNameLabel UI_JournalNote:NoteButton UI_MapMark:BtnSelectMark UI_MenuSegment:SegmentOverlay " +
    "UI_QueueBlueprint:BlueprintSizeBox UI_RequiredItem:ItemSizeBox UI_Session:BtnSelect UI_SkillLevelDescription:LevelLabel " +
    "UI_SkillSlot:ButtonItem UI_SkillToolTip:NameLabel UI_SkillTree:CharacterLevel UI_SpellBook:CharacterLevel " +
    "UI_StatusEffect:BlueprintSizeBox UI_StatusEffectToolTip:EffectNameText UI_TradingItem:SelectedBorder UI_Value:NameText",
  HUD: "UI_Inventory:CoinsText UI_Character:BtnStats UI_Hotbar:ItemSlotsBox UI_LootContainer:ItemSlotsBox UI_CraftingList:CategoryAll " +
    "UI_CraftingQueue:CraftingQueueBox UI_SelectedBlueprintInfo:SelectedBlueprintIcon UI_TradeList:CategoryAll " +
    "UI_SelectedTradingItemInfo:SelectedItemIcon UI_Journal:BtnActiveQuests UI_Map:MapImage UI_Dialogue:CharacterIcon " +
    "UI_ActiveQuests:TitleTextBox UI_BuildingMenu:BackgroundImage UI_MalletMenu:RotateSegment UI_EmoteMenu:GreatingsEmoteSegment " +
    "UI_CharacterState:BreathingBox UI_Chat:MessagesBox UI_Codelock:BtnLock UI_InteractionSwitcher:NameText UI_Minimap:MinimapImage " +
    "UI_DurabilityBar:DurabilityBar UI_GrowthBar:GrowthBar UI_InterestPoint:InterestPointText UI_LoadingScreen:LoadingScreenImage " +
    "UI_Container_Campfire:FuelItemSlot1 UI_Container_CompostBin:ItemSlotsBox UI_Container_Fringe:ItemSlotsBox " +
    "UI_Container_Furnace:FuelItemSlot1 UI_Container_MillStone:ItemSlot1 UI_Container_WaterStorage:ItemSlot1",
  Menus: "UI_MessageBox:MessageLabel UI_PauseMenu:MenuWidgetSwitcher UI_DeathMenu:BtnRespawn UI_MainMenu:MenuSwitcher " +
    "UI_GameSettings:AutosaveComboBox UI_GraphicSettings:CbWindowMode UI_AudioSettings:MasterVolumeSlider UI_InputSettings:MoveForward " +
    "UI_LoadGameMenu:GameSaves UI_SaveGameMenu:GameSaves UI_SessionsMenu:BtnUpdateSessions",
  World: "UI_WorldCharacterState:CharacterNameLabel UI_FloatingText:PositionSizeBox UI_WorldMark:MarkIcon UI_WorldProgressState:ProgressBox",
};
const ENTRIES = Object.entries(ENTRY).flatMap(([dir, list]) => list.split(" ").map(e => [dir, ...e.split(":")]));
// die Klassen müssen geladen sein, damit die Cast-Knoten im Knotenkatalog stehen
editorPy(`import unreal
for p in ${JSON.stringify(ENTRIES.map(([dir, cls]) => `/Game/EasySurvivalRPG/Blueprints/UserInterface/${dir}/${cls}`))}:
    unreal.load_asset(p)
`, "load_entry_classes");
const castChain = i => i >= ENTRIES.length ? "(return)" : `(bind w${i} (Utilities|Casting|CastTo${ENTRIES[i][1]} :Object UserWidget)
    (:then
      (return (Class|${ENTRIES[i][1].replace(/_/g, "")}|Get${ENTRIES[i][2]} :self w${i})))
    (:CastFailed
      ${castChain(i + 1)}))`;
await writeFn(BFL, "EntryOf", `(fn EntryOf (UserWidget)
  ; bekannte Widget-Variable eines ESRPG-UserWidgets (Tabelle ENTRY in Tools/add_ui_style.mjs); None für andere Klassen
  ${castChain(0)})`);
await writeFn(BFL, "FindRoot", `(fn FindRoot (Widget)
  ; Wurzel des Widget-Baums, in dem Widget steckt: GetParent bis null (die Wurzel eines UserWidgets hat keinen Slot);
  ; höchstens 64 Ebenen
  (Utilities|IsValid Widget
    (:"Is Valid"
      (Variables|Default|SetCurrent Widget)
      (for i (range 64)
        (Utilities|IsValid (Widget|GetParent :self (Variables|Default|GetCurrent))
          (:"Is Valid"
            (Variables|Default|SetCurrent (Widget|GetParent :self (Variables|Default|GetCurrent))))
          (:"Is Not Valid"
            (return (Variables|Default|GetCurrent)))))
      (return (Variables|Default|GetCurrent)))
    (:"Is Not Valid"
      (return))))`);
await writeFn(BFL, "Restyle", `(fn Restyle (Root Seen Scope)
  ; Ash-Optik für Root und alles darunter: Panels und Inhalts-Widgets über GetAllChildren, ESRPG-UserWidgets über EntryOf +
  ; FindRoot. Seen (Array, Referenz) merkt sich die bearbeiteten Widgets: ein zweiter Durchlauf ändert nichts.
  (Utilities|IsValid Root
    (:"Is Valid"
      (if (not (Utilities|Array|ContainsItem Seen Root))
        (Utilities|Array|Add Seen Root)
        (CallFunction|RestyleWidget :Widget Root :Scope Scope)
        (bind panel (Utilities|Casting|CastToPanelWidget :Object Root)
          (:then
            (for child (Widget|Panel|GetAllChildren :self panel)
              (CallFunction|Restyle :Root child :Seen Seen :Scope Scope)))
          (:CastFailed
            (bind uw (Utilities|Casting|CastToUserWidget :Object Root)
              (:then
                (bind entry (CallFunction|EntryOf :UserWidget uw))
                (bind inner (CallFunction|FindRoot :Widget entry))
                (CallFunction|Restyle :Root inner :Seen Seen :Scope Scope))
              (:CastFailed))))))
    (:"Is Not Valid")))`);
await writeFn(BFL, "RestyleUserWidget", `(fn RestyleUserWidget (UserWidget KnownChild Seen Scope)
  ; für UserWidgets ohne Eintrag in EntryOf (z. B. Ash-Kopien von ESRPG-Widgets): Wurzel über ein bekanntes Kind
  (Utilities|Array|AddUnique Seen UserWidget)
  (bind inner (CallFunction|FindRoot :Widget KnownChild))
  (CallFunction|Restyle :Root inner :Seen Seen :Scope Scope))`);
await writeFn(BFL, "GetPlaces", `(fn GetPlaces ()
  ; alle Orte des Tals (DT_AshPlaces)
  (bind names (DataTable|GetDataTableRowNames :Table "${PLACES_DT}"))
  (for n names
    (bind row (Utilities|GetDataTableRow :DataTable "${PLACES_DT}" :RowName n)
      (:then
        (Utilities|Array|Add (Variables|Default|GetFound) row))
      (:RowNotFound)))
  (return (Variables|Default|GetFound)))`);
await writeFn(BFL, "GetPlaceName", `(fn GetPlaceName (Location)
  ; nächster Ort im 2D-Abstand (Z zählt nicht), wenn innerhalb seines Radius; sonst „im Tal“ (ST_Ash_UI place_valley)
  (Variables|Default|SetAllPlaces (CallFunction|GetPlaces))
  (Variables|Default|SetBestDist 1.0e12)
  (Variables|Default|SetBestName (Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "${ST_ID}" :Key "place_valley"))
  (for p (Variables|Default|GetAllPlaces)
    (bind (id name loc radius icon services) (Utilities|Struct|BreakSAshPlace p))
    (bind d (Math|Vector|Distance2D(Vector) Location loc))
    (if (and (<= d radius) (< d (Variables|Default|GetBestDist)))
      (Variables|Default|SetBestDist d)
      (Variables|Default|SetBestName name)))
  (return (Variables|Default|GetBestName)))`);
await compile(BFL);

// ---------- 3) Testfenster WBP_AshStyleProbe ----------
// ESRPG-Schrift in drei Größen, ein Border mit ESRPG-Rahmen-Textur, ein Knopf „Restyle“ (mit Textblock), ein Lebensbalken.
// DoRestyle ruft Restyle(Root, Seen, HUD): das Wurzel-Panel statt self, weil Blueprint den Baum eines UserWidgets nicht öffnen kann.
{
  const wb = { refPath: PROBE };
  const wref = n => ({ refPath: `${PROBE}:WidgetTree.${n}` });
  const getp = async (inst, props) => JSON.parse(await call("get_properties", { instance: inst, properties: props }, OT));
  const setp = (inst, v) => call("set_properties", { instance: inst, values: JSON.stringify(v) }, OT);
  const names = (await call("GetWidgets", { widgetBlueprint: wb }, UMG)).widgets.map(w => w.widgetName);
  const steps = [["VerticalBox", "Root", null], ["TextBlock", "Txt12", "Root"], ["TextBlock", "Txt19", "Root"], ["TextBlock", "Txt28", "Root"],
    ["Border", "Frame", "Root"], ["TextBlock", "FrameText", "Frame"], ["Button", "BtnRestyle", "Root"], ["TextBlock", "BtnLabel", "BtnRestyle"],
    ["SizeBox", "BarBox", "Root"], ["ProgressBar", "HealthBar", "BarBox"]];
  for (const [cls, name, parent] of steps) if (!names.includes(name))
    await call("AddWidget", { widgetBlueprint: wb, widgetClass: { refPath: `/Script/UMG.${cls}` }, widgetDisplayName: name, ...(parent ? { parentWidget: wref(parent) } : {}) }, UMG);
  const esrpgFont = { ...(await getp(wref("Txt12"), ["font"])).font, fontObject: { refPath: "/Game/EasySurvivalRPG/Textures/Fonts/F_ESRPG__RU_EN__Font.F_ESRPG__RU_EN__Font" }, typefaceFontName: "Default" };
  const white = { specifiedColor: { r: 1, g: 1, b: 1, a: 1 }, colorUseRule: "UseColor_Specified" };
  for (const [n, size, text] of [["Txt12", 12, "Kleiner Text (12 px)"], ["Txt19", 19, "Fließtext mit Umlauten: Größe, Übung (19 px)"], ["Txt28", 28, "Überschrift (28 px)"],
    ["FrameText", 19, "Kasten mit ESRPG-Rahmen"], ["BtnLabel", 19, "Restyle"]])
    await setp(wref(n), { text, font: { ...esrpgFont, size }, colorAndOpacity: white });
  const frame = (await getp(wref("Frame"), ["background"])).background;
  await setp(wref("Frame"), { background: { ...frame, resourceObject: { refPath: "/Game/EasySurvivalRPG/Textures/UI/T_UI_Button_LongFrame_001.T_UI_Button_LongFrame_001" }, drawAs: "Box" },
    padding: { left: 16, top: 10, right: 16, bottom: 10 } });
  await setp(wref("BarBox"), { heightOverride: 27, bOverride_HeightOverride: true });
  await setp(wref("HealthBar"), { percent: 0.6 });
  for (const n of ["Root", "Txt12", "Txt19", "Txt28", "Frame", "BtnRestyle", "HealthBar"]) await call("ToggleWidgetAsVariable", { widgetBlueprint: wb, widget: wref(n), bIsVariable: true }, UMG);
  if (!(await call("list_variables", { blueprint: wb })).includes("Seen"))
    await call("add_object_variable", { blueprint: wb, name: "Seen", object_class: { refPath: "/Script/UMG.Widget" }, container_type: "ARRAY" });
  await call("CompileWidgetBlueprint", { widgetBlueprint: wb }, UMG);
  if (!(await graphNames(PROBE)).includes("DoRestyle")) await call("add_function_graph", { blueprint: wb, graph_name: "DoRestyle" });
  await writeFn(PROBE, "DoRestyle", `(fn DoRestyle ()
  ; Knopf „Restyle“ und die Prüfung Tools/check_ui_style.py: Ash-Optik im HUD-Bereich; Seen verhindert doppelte Arbeit
  (Class|BFLAshUI|Restyle :Root (Variables|WBP_AshStyleProbe|GetRoot) :Seen (Variables|Default|GetSeen) :Scope "${SCOPE_ID.HUD}"))`);
  const graph = { refPath: `${PROBE}:EventGraph` };
  if (!(await call("find_nodes", { graph, title: "" })).some(n => /ComponentBoundEvent/.test(n.refPath)))
    await call("BindToEventProperty", { widgetBlueprint: wb, eventName: "OnClicked", propertyName: "BtnRestyle", propertyClass: { refPath: "/Script/UMG.Button" } }, UMG);
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/ComponentBoundEvent/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code: `(event OnClicked(BtnRestyle)
  (CallFunction|DoRestyle))` });
  await compile(PROBE);
  console.log(`${TAG} WBP_AshStyleProbe: Elemente und DoRestyle`);
}
console.log(editorPy("exec(open('G:/Game/Tools/setup_ui_style.py', encoding='utf-8').read())", "save").trim().split(/\r?\n/).pop());
