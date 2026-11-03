// Interface Task 3 (Paket 13), HUD „Hexer-Grundriss“: Elemente der neuen HUD-Widgets (UMG-Toolset) und ihre Logik (Blueprint-DSL
// des Unreal MCP); Umbau von WBP_AshHUD (Weg A, Entscheidung 0008: ESRPG-Teile zur Laufzeit verschieben, ausblenden, umfärben).
// Ablauf (Editor offen, kein Play, Editor-Oberfläche Englisch):
//   Tools/setup_hud.py -> MSYS_NO_PATHCONV=1 node Tools/add_hud.mjs [Schritte] -> (ruft setup_hud.py zum Speichern)
//   Schritte (ohne Angabe alle): helpers designer widgets bfl hud survival misc hooks
// Reihenfolge mit den älteren Skripten: add_hud_shell.mjs (Task 2) -> add_hud.mjs; add_paket6.mjs/add_sleep_fade.mjs ->
// add_hud.mjs (baut WBP_AshSurvivalInfo zur Pille um, schreibt UpdateInfo neu, setzt die Schrift der Schlafblende);
// add_crafting.mjs -> add_hud.mjs (AC_AshProfessions.AddProfessionXP mit Log-Meldung). Mehrfach ausführbar: jede Funktion
// wird geleert und neu geschrieben, Elemente nur angelegt, wenn sie fehlen, der eigene Aufruf hinter Eltern-Aufrufen nur einmal.
// Takte: Zeitgeber in WBP_AshHUD (HudTick 0,1 s, CompassTick 0,05 s, SlowTick 0,5 s), kein Widget-Tick (außer dem geerbten
// Tick von UI_WorldCharacterState). Farben, Pinsel, Schriften nur aus DT_AshUiStyle/BFL_AshUI (Task 1).
import { execFileSync } from "node:child_process";
import { writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";

const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const UMG = "UMGToolSet.UMGToolSet";
const OT = "editor_toolset.toolsets.object.ObjectTools";
const PY = "G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe";
const TAG = "ASH-HUD";
const STEPS = process.argv.slice(2);
const step = s => !STEPS.length || STEPS.includes(s);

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
const tmp = mkdtempSync(`${tmpdir()}/ash-hud-`);
function editorPy(code, name) {
  const f = `${tmp}/${name}.py`;
  writeFileSync(f, code);
  return execFileSync(PY, ["G:/Game/Tools/ue_remote.py", f, "--project", "Ash", "--timeout", "300"]).toString();
}
const graphNames = async bp => (await call("list_graphs", { blueprint: { refPath: bp } })).map(g => g.refPath.split(":").pop());
async function writeFn(bp, name, code) {
  const graph = { refPath: `${bp}:${name}` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code });
  console.log(`${TAG} ${bp.split(".").pop()}.${name} geschrieben`);
}
async function writeEvents(bp, code) {
  // Ereignisgraph eines EIGENEN Widgets (keine Eltern-Aufrufe darin) ganz neu
  const graph = { refPath: `${bp}:EventGraph` };
  for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code });
  console.log(`${TAG} ${bp.split(".").pop()}.EventGraph geschrieben`);
}
const compile = async bp => { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); SAVE.add(bp.split(".")[0]); console.log(`${TAG} ${bp.split(".").pop()} kompiliert`); };
const SAVE = new Set();
async function ensureFn(bp, name) {
  if (!(await graphNames(bp)).includes(name)) { await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name }); console.log(`${TAG} Funktion ${bp.split(".").pop()}.${name}`); }
}
async function ensureVar(bp, name, type, objClass = null, container = null) {
  if ((await call("list_variables", { blueprint: { refPath: bp } })).includes(name)) return;
  if (objClass) await call("add_object_variable", { blueprint: { refPath: bp }, name, object_class: { refPath: objClass }, container_type: container });
  else await call("add_variable", { blueprint: { refPath: bp }, name, type_name: type, container_type: container });
  console.log(`${TAG} Variable ${bp.split(".").pop()}.${name}`);
}

editorPy(`import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("${TAG}: Play läuft")
`, "guard");

// ---------- Pfade und DSL-Bausteine ----------
const HUDDIR = "/Game/Ash/UI/HUD";
const BPP = n => `${HUDDIR}/${n}.${n}`;
const CLS = n => `${HUDDIR}/${n}.${n}_C`;
const WBP = "/Game/Ash/UI/WBP_AshHUD.WBP_AshHUD";
const BFL = "/Game/Ash/Core/BFL_AshUI.BFL_AshUI";
const BFLS = "/Game/Ash/Core/BFL_AshSettings.BFL_AshSettings";
const SURV = "/Game/Ash/UI/WBP_AshSurvivalInfo.WBP_AshSurvivalInfo";
const FADE = "/Game/Ash/UI/WBP_AshSleepFade.WBP_AshSleepFade";
const ST_ID = "/Game/Ash/Core/Localization/ST_Ash_UI.ST_Ash_UI";
const ICON = n => `"/Game/Ash/UI/Icons/T_AshIcon_UI_${n}.T_AshIcon_UI_${n}"`;
const M_BAR = `"/Game/Ash/UI/Style/M_AshBar.M_AshBar"`, M_RING = `"/Game/Ash/UI/Style/M_AshRing.M_AshRing"`;
const COMP = n => `"/Game/Ash/Systems/${n}_C"`;
const TEMP_C = COMP("Survival/AC_AshTemperature.AC_AshTemperature"), WATER_C = COMP("Water/AC_AshWater.AC_AshWater");
const FATIGUE_C = COMP("Survival/AC_AshFatigue.AC_AshFatigue"), LOCK_C = COMP("Combat/AC_AshLockOn.AC_AshLockOn");
const ROLE = { Titel: "NewEnumerator0", Fliess: "NewEnumerator1", FliessFett: "NewEnumerator2", Erzaehl: "NewEnumerator3" };
const DENS = { Voll: "NewEnumerator0", Schlank: "NewEnumerator1", Aus: "NewEnumerator2" };
const MARK = { Flagge: "NewEnumerator0", Mitspieler: "NewEnumerator1", Grab: "NewEnumerator2", Questziel: "NewEnumerator3", Ort: "NewEnumerator4" };
const SCOPE_HUD = "NewEnumerator0";
const STYLE_FIELDS = ["Text", "TextDim", "Gold", "Health", "Stamina", "Hunger", "Thirst", "Warmth", "Cold", "XP", "GoodQuality", "Red", "Box",
  "Window", "WindowOpaque", "Tooltip", "Line", "LineSoft", "BuildWood", "BuildStone", "BaseFontPx", "MinFontPx", "EsrpgFrameTextures", "Brushes", "BrushMarginPx"];
const STYLE = `(bind style (Class|BFLAshUI|GetStyle))
  (bind (${STYLE_FIELDS.map(f => "s" + f).join(" ")}) (Utilities|Struct|BreakSAshUiStyle style))`;
const V2 = (x, y) => `(Math|Vector2D|MakeVector2D ${x} ${y})`;
const ST = key => `(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "${ST_ID}" :Key "${key}")`;
const STR = t => `(Utilities|String|ToString(Text) ${t})`;
const TXT = s => `(Utilities|Text|ToText(String) ${s})`;
const CAT = (...p) => p.reduce((a, b) => `(Utilities|String|Append ${a} ${b})`);
const INT = f => `(Utilities|String|ToString(Integer) (Math|Float|Round ${f}))`;
const FMT = (key, ...args) => args.reduce((acc, a, i) => `(Utilities|String|Replace :SourceString ${acc} :From "{${i}}" :To ${a})`, STR(ST(key)));
const STYLE_TEXT = (t, role, px, color) => `(Class|BFLAshUI|StyleText :Text ${t} :Role "${ROLE[role]}" :SizePx ${px} :Color ${color})`;
const BRUSH = n => `(Class|BFLAshUI|GetBrush :Name "${n}")`;
const SETBRUSH = (img, n) => `(Class|Image|SetBrush :self ${img} :Brush ${BRUSH(n)})`;
const SETTEX = (img, tex) => `(Class|BFLAshUI|SetImageTexture :Image ${img} :Texture ${tex})`;
const MID = (img, mat) => `(Class|BFLAshUI|SetImageMaterial :Image ${img} :Material ${mat})`;
const SCALAR = (mid, p, v) => `(Class|BFLAshUI|SetMaterialScalar :MID ${mid} :Param "${p}" :Value ${v})`;
const COLOR = (mid, p, c) => `(Class|BFLAshUI|SetMaterialColor :MID ${mid} :Param "${p}" :Color ${c})`;
const VALID = x => `(Utilities|IsValidClass (Utilities|GetClass ${x}))`;    // reines IsValid (der DSL-Knoten IsValid ist das Makro)
const VISLIT = v => `(Utilities|Enum|LiteralenumESlateVisibility "${v}")`;
// Sichtbarkeit setzen; in Ausdrücken (select …) werden die Namen zu Aufzählungs-Literalen (ein Select mit Texten passt nicht)
const VIS = (w, v) => `(Widget|SetVisibility :self ${w} :InVisibility ${v.startsWith("(")
  ? v.replace(/"(HitTestInvisible|SelfHitTestInvisible|Collapsed|Hidden|Visible)"/g, (_, n) => VISLIT(n)) : `"${v}"`})`;
const CLAMP01 = x => `(Math|Float|Clamp(Float) ${x} 0.0 1.0)`;
const RATIO = (a, b) => CLAMP01(`(/ ${a} (Math|Float|Max(Float) ${b} 1.0))`);
const WV = (bp, w) => `(Variables|${bp}|Get${w})`;          // Designer-Element (Widget-Variable)
const HV = n => `(Variables|Default|Get${n})`;               // eigene Variable
const UIHUD = n => `(Variables|UI_HUD|Get${n})`;             // geerbtes ESRPG-Bauteil in WBP_AshHUD
const IS_DENS = (d, name) => `(Utilities|Enum|Equal(Enum) ${d} (Utilities|Enum|LiteralenumE_AshHudDensity "${DENS[name]}"))`;
const PLACE = (slot, ax, ay, lx, ly, x, y, w, h) => `(Layout|CanvasSlot|SetAnchors :self ${slot} :InAnchors (Utilities|Struct|MakeAnchors :Minimum ${V2(ax, ay)} :Maximum ${V2(ax, ay)}))
  (Layout|CanvasSlot|SetAlignment :self ${slot} :InAlignment ${V2(lx, ly)})
  (Layout|CanvasSlot|SetPosition :self ${slot} :InPosition ${V2(x, y)})
  ${w === null ? `(Layout|CanvasSlot|SetAutoSize :self ${slot} :InbAutoSize true)` : `(Layout|CanvasSlot|SetSize :self ${slot} :InSize ${V2(w, h)})`}`;
const BPI = (fn, pc) => `(Interfaces|BPIPlayer|CharacterAndAttributes|${fn}BPI(Message) :self ${pc})`;
const SURV_C = `${SURV}_C`, FADE_C = `${FADE}_C`;
const NL4 = String.fromCharCode(10) + "    ";

// ---------- 0) Hilfsfunktionen in BFL_AshUI, von Hand (mehrdeutige DSL-Knoten: Image/Border, MID/Parameter-Sammlung) ----------
if (step("helpers")) {
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const pin = (node, dir, pins, name) => {
    const i = pins.findIndex(p => p.name === name);
    if (i < 0) throw new Error(`${TAG}: Pin ${name} fehlt (${pins.map(p => p.name)})`);
    return { direction: dir, index_id: i, node };
  };
  const OUT = "EGPD_Output", IN = "EGPD_Input";
  // [Funktion, Knoten: [type_id, declaring_class, {Eingang: Parameter der Funktion}], Rückgabe-Pin des letzten Knotens -> Ausgang]
  const HELPERS = [
    ["SetImageMaterial", [["Appearance|SetBrushfromMaterial", "/Script/UMG.Image", { self: "Image", Material: "Material" }],
      ["Appearance|GetDynamicMaterial", "/Script/UMG.Image", { self: "Image" }]], ["ReturnValue", "MID"]],
    ["SetMaterialScalar", [["Rendering|Material|SetScalarParameterValue", "/Script/Engine.MaterialInstanceDynamic", { self: "MID", ParameterName: "Param", Value: "Value" }]], null],
    ["SetMaterialColor", [["Rendering|Material|SetVectorParameterValue", "/Script/Engine.MaterialInstanceDynamic", { self: "MID", ParameterName: "Param", Value: "Color" }]], null],
    ["SetImageTexture", [["Appearance|SetBrushfromTexture", "/Script/UMG.Image", { self: "Image", Texture: "Texture" }]], null],
  ];
  for (const [fn, chain, ret] of HELPERS) {
    const graph = { refPath: `${BFL}:${fn}` };
    const all = await call("find_nodes", { graph, title: "" });
    for (const n of all) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
    const entry = all.find(n => /FunctionEntry/.test(n.refPath));
    let result = all.find(n => /FunctionResult/.test(n.refPath));
    const ei = await info(entry);
    let prev = entry, prevInfo = ei, x = 300, last = null, lastInfo = null;
    for (const [type, cls, wires] of chain) {
      const node = await call("create_node", { graph, type_id: type, pos: { x, y: 0 }, declaring_class: { refPath: cls } });
      const ni = await info(node);
      if (ni.input_pins.some(p => p.name === "execute")) {
        await call("connect_pins", { output_pin: pin(prev, OUT, prevInfo.output_pins, "then"), input_pin: pin(node, IN, ni.input_pins, "execute") });
        prev = node; prevInfo = ni;
      }
      for (const [p, param] of Object.entries(wires)) await call("connect_pins", { output_pin: pin(entry, OUT, ei.output_pins, param), input_pin: pin(node, IN, ni.input_pins, p) });
      last = node; lastInfo = ni; x += 300;
    }
    if (ret) {
      if (!result) throw new Error(`${TAG}: ${fn} ohne Rückgabe-Knoten`);
      const ri = await info(result);
      await call("connect_pins", { output_pin: pin(prev, OUT, prevInfo.output_pins, "then"), input_pin: pin(result, IN, ri.input_pins, "execute") });
      await call("connect_pins", { output_pin: pin(last, OUT, lastInfo.output_pins, ret[0]), input_pin: pin(result, IN, ri.input_pins, ret[1]) });
    }
    console.log(`${TAG} BFL_AshUI.${fn} verdrahtet`);
  }
  // GetCompassMarkers bekommt die markierten Actors (Tags, Review Task 3) vom Kompass: Eingang Tagged (Array<Actor>), falls er fehlt
  {
    const nodes = await call("find_nodes", { graph: { refPath: `${BFL}:GetCompassMarkers` }, title: "" });
    const entry = nodes.find(n => /FunctionEntry/.test(n.refPath));
    const have = (await call("get_node_infos", { nodes: [entry] }))[0].output_pins.map(p => p.name);
    if (!have.includes("Tagged")) {
      editorPy(`import unreal
t = unreal.EdGraphPinType()
t.import_text('(PinCategory="object",PinSubCategoryObject="/Script/Engine.Actor",ContainerType=Array)')
g = unreal.BlueprintEditorLibrary.find_graph(unreal.load_asset("/Game/Ash/Core/BFL_AshUI"), "GetCompassMarkers")
unreal.BlueprintGraphEditor.get_graph_editor(g).add_graph_input_parameter("Tagged", t)
`, "tagged");
      console.log(`${TAG} BFL_AshUI.GetCompassMarkers: Eingang Tagged`);
    }
  }
  await compile(BFL);
  SAVE.add("/Game/Ash/Core/BFL_AshUI");
}

// ---------- 1) Elemente (Designer) ----------
const tree = async wbp => (await call("GetWidgets", { widgetBlueprint: { refPath: wbp } }, UMG)).widgets;
async function build(wbp, spec) {
  // spec: [Klasse, Name, Eltern (null = Wurzel), Eigenschaften, Slot-Eigenschaften, Variable?]
  let ws = await tree(wbp);
  const find = n => ws.find(w => w.widgetName === n);
  for (const [cls, name, parent, props, slot, isVar] of spec) {
    if (!find(name)) {
      const klass = cls.startsWith("/") ? cls : `/Script/UMG.${cls}`;
      await call("AddWidget", { widgetBlueprint: { refPath: wbp }, widgetClass: { refPath: klass }, widgetDisplayName: name, ...(parent ? { parentWidget: find(parent).widget } : {}) }, UMG);
      ws = await tree(wbp);
    }
    const w = find(name);
    if (props) await call("set_properties", { instance: w.widget, values: JSON.stringify(props) }, OT);
    if (slot && w.slot && w.slot !== "None") await call("set_properties", { instance: w.slot, values: JSON.stringify(slot) }, OT);
    if (isVar && !w.bIsVariable) await call("ToggleWidgetAsVariable", { widgetBlueprint: { refPath: wbp }, widget: w.widget, bIsVariable: true }, UMG);
  }
  await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: wbp } }, UMG);
  SAVE.add(wbp.split(".")[0]);
  console.log(`${TAG} Elemente ${wbp.split(".").pop()}`);
}
const SIZE = (w, h) => ({ ...(w !== null ? { widthOverride: w, bOverride_WidthOverride: true } : {}), ...(h !== null ? { heightOverride: h, bOverride_HeightOverride: true } : {}) });
const AT = (x, y) => ({ horizontalAlignment: "HAlign_Left", verticalAlignment: "VAlign_Top", padding: { left: x, top: y, right: 0, bottom: 0 } });
const FILL = { horizontalAlignment: "HAlign_Fill", verticalAlignment: "VAlign_Fill" };
const CENTER = { horizontalAlignment: "HAlign_Center", verticalAlignment: "VAlign_Center" };
const PAD = (l, t, r, b, extra = {}) => ({ padding: { left: l, top: t, right: r, bottom: b }, ...extra });
const MID_V = { verticalAlignment: "VAlign_Center" };

if (step("designer")) {
  await build(BPP("WBP_AshReticle"), [["SizeBox", "Root", null, SIZE(9, 9)], ["Image", "Dot", "Root", null, null, true]]);
  await build(BPP("WBP_AshStatusRing"), [["SizeBox", "Root", null, SIZE(46, 46)], ["Overlay", "Stack", "Root"],
    ["Image", "RingImage", "Stack", null, FILL, true], ["SizeBox", "IconBox", "Stack", SIZE(24, 24), CENTER], ["Image", "Icon", "IconBox", null, null, true]]);
  await build(BPP("WBP_AshStatusRings"), [["HorizontalBox", "Row", null],
    ...["RingHunger", "RingThirst", "RingTemp", "RingWet", "RingFatigue"].map((n, i) => [CLS("WBP_AshStatusRing"), n, "Row", null, PAD(0, 0, i < 4 ? 11 : 0, 0), true])]);
  // Vitals: Overlay mit Abständen statt Canvas (Positionen relativ zu 42, 38 laut Tabelle)
  await build(BPP("WBP_AshVitals"), [["Overlay", "Root", null],
    ["SizeBox", "Medallion", "Root", SIZE(108, 108), AT(0, 0), true], ["Image", "MedallionImage", "Medallion", null, null, true],
    ["SizeBox", "HealthBar", "Root", SIZE(346, 27), AT(100, 31), true], ["Overlay", "HealthStack", "HealthBar"],
    ["Image", "HealthFill", "HealthStack", null, FILL, true], ["Image", "HealthFrame", "HealthStack", null, FILL, true],
    ["TextBlock", "HealthText", "Root", { text: "100 / 100" }, AT(456, 25), true],
    ["SizeBox", "StaminaBar", "Root", SIZE(192, 13), AT(135, 70), true], ["Overlay", "StaminaStack", "StaminaBar"],
    ["Image", "StaminaBack", "StaminaStack", null, FILL, true], ["Image", "StaminaFill", "StaminaStack", null, FILL, true],
    ["TextBlock", "StaminaText", "Root", { text: "100 / 100" }, AT(335, 57), true],
    ["SizeBox", "AirBar", "Root", { ...SIZE(192, 8), visibility: "Collapsed" }, AT(135, 86), true], ["Overlay", "AirStack", "AirBar"],
    ["Image", "AirBack", "AirStack", null, FILL, true], ["Image", "AirFill", "AirStack", null, FILL, true]]);
  await build(BPP("WBP_AshPartyRow"), [["HorizontalBox", "Row", null],
    ["SizeBox", "IconBox", "Row", SIZE(24, 24), MID_V], ["Image", "Icon", "IconBox", null, null, true],
    ["TextBlock", "NameText", "Row", { text: "Mitspieler" }, PAD(6, 0, 8, 0, MID_V), true],
    ["SizeBox", "BarBox", "Row", SIZE(115, 8), MID_V], ["Overlay", "BarStack", "BarBox"],
    ["Image", "BarBack", "BarStack", null, FILL, true], ["Image", "BarFill", "BarStack", null, FILL, true],
    ["SizeBox", "MoonBox", "Row", SIZE(20, 20), PAD(6, 0, 0, 0, MID_V)], ["Image", "Moon", "MoonBox", { visibility: "Collapsed" }, null, true]]);
  await build(BPP("WBP_AshParty"), [["VerticalBox", "Rows", null],
    ...["Row0", "Row1", "Row2"].map(n => [CLS("WBP_AshPartyRow"), n, "Rows", { visibility: "Collapsed" }, PAD(0, 0, 0, 4), true])]);
  await build(BPP("WBP_AshCompass"), [["SizeBox", "Root", null, { ...SIZE(538, 50), clipping: "ClipToBounds" }], ["CanvasPanel", "Canvas", "Root", null, null, true]]);
  await build(BPP("WBP_AshHint"), [["Border", "Frame", null, { padding: { left: 12, top: 6, right: 14, bottom: 6 }, visibility: "Collapsed" }, null, true],
    ["HorizontalBox", "Row", "Frame"], ["Border", "KeyBox", "Row", null, MID_V, true], ["TextBlock", "KeyText", "KeyBox", { text: "E" }, null, true],
    ["TextBlock", "HintText", "Row", { text: "Hinweis" }, PAD(8, 0, 0, 0, MID_V), true]]);
  await build(BPP("WBP_AshSleepHint"), [["Border", "Frame", null, { padding: { left: 14, top: 6, right: 14, bottom: 6 }, visibility: "Collapsed" }, null, true],
    ["TextBlock", "SleepText", "Frame", { text: "Du schläfst" }, null, true]]);
  await build(BPP("WBP_AshToolBox"), [["Border", "Frame", null, { padding: { left: 8, top: 8, right: 14, bottom: 8 }, visibility: "Collapsed" }, null, true],
    ["HorizontalBox", "Row", "Frame"], ["SizeBox", "IconBox", "Row", SIZE(48, 48), MID_V], ["Image", "Icon", "IconBox", null, null, true],
    ["VerticalBox", "Info", "Row", null, PAD(10, 0, 0, 0, MID_V)], ["TextBlock", "NameText", "Info", { text: "Werkzeug" }, null, true],
    ["SizeBox", "DurBox", "Info", SIZE(120, 4), PAD(0, 5, 0, 0), true], ["ProgressBar", "Durability", "DurBox", { percent: 1.0 }, null, true]]);
  await build(BPP("WBP_AshKeyHints"), [["VerticalBox", "Lines", null, null, null, true]]);
  await build(BPP("WBP_AshPinnedRecipe"), [["TextBlock", "RecipeText", null, { text: "Rezept", justification: "Right", visibility: "Collapsed" }, null, true]]);
  await build(BPP("WBP_AshHotbarLabels"), [["CanvasPanel", "Canvas", null, null, null, true]]);
  await build(BPP("WBP_AshLogLine"), [["HorizontalBox", "Row", null], ["SizeBox", "IconBox", "Row", SIZE(24, 24), MID_V], ["Image", "Icon", "IconBox", null, null, true],
    ["TextBlock", "LineText", "Row", { text: "+ 1× Stein" }, PAD(8, 0, 0, 0, MID_V), true]]);
  await build(BPP("WBP_AshManaFrame"), [["Overlay", "Root", null, { visibility: "Collapsed" }, null, true], ["Image", "Vignette", "Root", null, FILL, true],
    ["TextBlock", "ManaText", "Root", { text: "Mana" }, { horizontalAlignment: "HAlign_Center", verticalAlignment: "VAlign_Bottom", padding: { left: 0, top: 0, right: 0, bottom: 60 } }, true]]);
  // Zeit/Wetter-Pille in WBP_AshSurvivalInfo: ClockText wandert in die Pille, Temperatur- und Müdigkeitszeile bleiben (Collapsed),
  // damit Tools/add_paket6.mjs und Tools/add_sleep_fade.mjs weiter laufen (danach dieses Skript wieder ausführen)
  await build(SURV, [["Border", "Pill", "InfoBox", { padding: { left: 16, top: 4, right: 6, bottom: 4 } },
    { horizontalAlignment: "HAlign_Right", padding: { left: 0, top: 42, right: 42, bottom: 0 } }, true],
    ["HorizontalBox", "PillRow", "Pill"], ["SizeBox", "WeatherBox", "PillRow", SIZE(31, 31), PAD(10, 0, 0, 0, MID_V)],
    ["Overlay", "WeatherStack", "WeatherBox"], ["Image", "WeatherRing", "WeatherStack", null, FILL, true],
    ["Image", "WeatherIcon", "WeatherStack", null, { ...FILL, padding: { left: 5, top: 5, right: 5, bottom: 5 } }, true]]);
  {
    let ws = await tree(SURV);
    const f = n => ws.find(w => w.widgetName === n);
    if (!/PillRow/.test(f("ClockText").parent?.refPath ?? "")) {
      await call("MoveWidget", { widgetBlueprint: { refPath: SURV }, widget: f("ClockText").widget, newParent: f("PillRow").widget, index: 0 }, UMG);
      ws = await tree(SURV);
      console.log(`${TAG} ClockText in die Pille verschoben`);
    }
    // Reihenfolge in der Pille: Text, dann Wettersymbol im Kreis
    const rowKids = ws.filter(w => /PillRow/.test(w.parent?.refPath ?? "")).map(w => w.widgetName);
    if (rowKids[0] !== "ClockText") {
      await call("MoveWidget", { widgetBlueprint: { refPath: SURV }, widget: f("WeatherBox").widget, newParent: f("PillRow").widget, index: 1 }, UMG);
      ws = await tree(SURV);
      console.log(`${TAG} Wettersymbol hinter die Uhrzeit`);
    }
    await call("set_properties", { instance: f("ClockText").slot, values: JSON.stringify({ padding: { left: 0, top: 0, right: 0, bottom: 0 }, verticalAlignment: "VAlign_Center" }) }, OT);
    for (const n of ["TempText", "FatigueText"]) await call("set_properties", { instance: f(n).widget, values: JSON.stringify({ visibility: "Collapsed" }) }, OT);
    await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: SURV } }, UMG);
  }
  // Schlafblende: Erzähltext Cormorant 1,5 em = 29 px
  {
    const fw = (await tree(FADE)).find(w => w.widgetName === "SleepText");
    await call("set_properties", { instance: fw.widget, values: JSON.stringify({ font: { fontObject: { refPath: "/Game/Ash/UI/Style/F_AshCormorant.F_AshCormorant" }, typefaceFontName: "Regular", size: 29 } }) }, OT);
    await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: FADE } }, UMG);
    SAVE.add("/Game/Ash/UI/WBP_AshSleepFade");
  }
}

// ---------- 2) Logik der neuen Widgets ----------
if (step("widgets")) {
  await ensureVar(BPP("WBP_AshParty"), "Count", "int");
  await ensureVar(BPP("WBP_AshKeyHints"), "Sig", "string");
  await ensureVar(BPP("WBP_AshKeyHints"), "Row", null, "/Script/UMG.HorizontalBox");
  await ensureVar(BPP("WBP_AshPinnedRecipe"), "Ok", "int");
  await ensureVar(BPP("WBP_AshSleepHint"), "Sleepers", "int");
  await ensureVar(BPP("WBP_AshSleepHint"), "Total", "int");
  await ensureVar(BPP("WBP_AshHotbarLabels"), "LightGhost", null, "/Script/UMG.Image");
  await ensureVar(BPP("WBP_AshStatusRing"), "FullIsBad", "bool");
  await ensureFn(BPP("WBP_AshKeyHints"), "FlushRow");
  // PinnedRow setzt Task 4 (PinRecipe); instanz-editierbar, damit die Prüfung es aus Python setzen kann
  await call("set_variable_instance_editable", { blueprint: { refPath: BPP("WBP_AshPinnedRecipe") }, variable_name: "PinnedRow", instance_editable: true });

  // Zielpunkt
  {
    const B = "WBP_AshReticle";
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; weißer Punkt mit Schatten, Ø 9, immer sichtbar (auch Dichte „Aus“)
  ${SETBRUSH(WV(B, "Dot"), "Reticle")})`);
    await compile(BPP(B));
  }
  // Statuskreis
  {
    const B = "WBP_AshStatusRing";
    await writeFn(BPP(B), "Setup", `(fn Setup (Color Icon)
  ; einmal je Kreis (WBP_AshStatusRings): M_AshRing als dynamische Instanz (Fill von unten, Critical = roter Schein), Farbe,
  ; Symbol weiß darüber
  (bind mid ${MID(WV(B, "RingImage"), M_RING)})
  (Variables|Default|SetMID mid)
  ${COLOR("mid", "Color", "Color")}
  ${SETTEX(WV(B, "Icon"), "Icon")}
  (Variables|Default|SetRefFill -1.0))`);
    await writeFn(BPP(B), "SetValue", `(fn SetValue (NewFill)
  ; Füllstand 0–1 (voll = gut, bei FullIsBad voll = schlecht); kritisch unter 25 % bzw. über 75 %; merkt Zeitpunkt jeder Änderung
  ; ab 5 % (Dichte „Schlank“)
  (bind crit (or (and ${HV("FullIsBad")} (> NewFill 0.75)) (and (not ${HV("FullIsBad")}) (< NewFill 0.25))))
  (Variables|Default|SetFill NewFill)
  (Variables|Default|SetCritical crit)
  ${SCALAR(HV("MID"), "Fill", "NewFill")}
  ${SCALAR(HV("MID"), "Critical", "(select crit 1.0 0.0)")}
  (if (>= (Math|Float|Absolute(Float) (- NewFill ${HV("RefFill")})) 0.05)
    (Variables|Default|SetRefFill NewFill)
    (Variables|Default|SetChangedAt (Utilities|Time|GetGameTimeinSeconds))))`);
    await compile(BPP(B));
  }
  // Statuskreise
  {
    const B = "WBP_AshStatusRings";
    const R = n => WV(B, n);
    const RINGS = [["RingHunger", "sHunger", "Hunger"], ["RingThirst", "sThirst", "Durst"], ["RingTemp", "sWarmth", "Temperatur"],
      ["RingWet", "sCold", "Naesse"], ["RingFatigue", "sTextDim", "Muedigkeit"]];
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Reihenfolge fest: Hunger, Durst, Temperatur, Nässe, Müdigkeit (HUD-Vorgabe §1)
  ${STYLE}
  ${RINGS.map(([r, c, i]) => `(Class|WBPAshStatusRing|Setup :self ${R(r)} :Color ${c} :Icon ${ICON(i)})`).join("\n  ")}
  ; Nässe: voll = nass (S7even 09.10., Abnahme hu4)
  (Class|WBPAshStatusRing|SetFullIsBad :self ${R("RingWet")} :FullIsBad true))`);
    await writeFn(BPP(B), "Refresh", `(fn Refresh ()
  ; alle 0,1 s (WBP_AshHUD.HudTick); Kreis voll = gut: Hunger, Durst, Wärme (AC_AshTemperature.GetWarmth01), ausgeruht
  ; (1 − AC_AshFatigue.Fatigue/100); Nässe umgekehrt: voll = nass (AC_AshWater.Wetness/100)
  (bind pc (Widget|GetOwningPlayer))
  (bind pawn (Player|GetOwningPlayerPawn))
  (bind temp (Actor|GetComponentbyClass :self pawn :ComponentClass ${TEMP_C}))
  (bind water (Actor|GetComponentbyClass :self pawn :ComponentClass ${WATER_C}))
  (bind fatigue (Actor|GetComponentbyClass :self pawn :ComponentClass ${FATIGUE_C}))
  (if (and (and ${VALID("temp")} ${VALID("water")}) ${VALID("fatigue")})
    (bind (hunger hmax) ${BPI("GetCharacterHunger", "pc")})
    (bind (thirst tmax) ${BPI("GetCharacterThirst", "pc")})
    (Class|WBPAshStatusRing|SetValue :self ${R("RingHunger")} :NewFill ${RATIO("hunger", "hmax")})
    (Class|WBPAshStatusRing|SetValue :self ${R("RingThirst")} :NewFill ${RATIO("thirst", "tmax")})
    (Class|WBPAshStatusRing|SetValue :self ${R("RingTemp")} :NewFill (Class|ACAshTemperature|GetWarmth01 :self temp))
    (Class|WBPAshStatusRing|SetValue :self ${R("RingWet")} :NewFill ${CLAMP01("(/ (Class|ACAshWater|GetWetness :self water) 100.0)")})
    (Class|WBPAshStatusRing|SetValue :self ${R("RingFatigue")} :NewFill (- 1.0 ${CLAMP01("(/ (Class|ACAshFatigue|GetFatigue :self fatigue) 100.0)")})))
  ${RINGS.map(([r]) => `(CallFunction|ShowRing :Ring ${R(r)})`).join("\n  ")})`);
    await writeFn(BPP(B), "ShowRing", `(fn ShowRing (Ring)
  ; Dichte „Schlank“: nur 3 s nach einer Änderung ab 5 % oder solange kritisch (Hidden hält den Platz); sonst immer
  (bind show (or (not ${HV("Slim")}) (or (Class|WBPAshStatusRing|GetCritical :self Ring) (< (- (Utilities|Time|GetGameTimeinSeconds) (Class|WBPAshStatusRing|GetChangedAt :self Ring)) 3.0))))
  ${VIS("Ring", `(select show "HitTestInvisible" "Hidden")`)})`);
    await compile(BPP(B));
  }
  // Leben, Ausdauer, Luft
  {
    const B = "WBP_AshVitals";
    const E = n => WV(B, n);
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Medaillon, Lebensleiste (Rahmen mit Pfeilende und Kerben über M_AshBar), Ausdauer, Luft (Kälte-Blau, nur beim Tauchen)
  ${STYLE}
  ${SETBRUSH(E("MedallionImage"), "Medallion")}
  ${SETBRUSH(E("HealthFrame"), "HealthBar")}
  ${SETBRUSH(E("StaminaBack"), "BarBack")}
  ${SETBRUSH(E("AirBack"), "BarBack")}
  (bind health ${MID(E("HealthFill"), M_BAR)})
  (Variables|Default|SetHealthMID health)
  ${COLOR("health", "Color", "sHealth")}
  (bind stamina ${MID(E("StaminaFill"), M_BAR)})
  (Variables|Default|SetStaminaMID stamina)
  ${COLOR("stamina", "Color", "sStamina")}
  (bind air ${MID(E("AirFill"), M_BAR)})
  (Variables|Default|SetAirMID air)
  ${COLOR("air", "Color", "sCold")}
  ${STYLE_TEXT(E("HealthText"), "Titel", "19.0", "sText")}
  ${STYLE_TEXT(E("StaminaText"), "Titel", "19.0", "sText")})`);
    await writeFn(BPP(B), "Refresh", `(fn Refresh ()
  ; alle 0,1 s (WBP_AshHUD.HudTick): Werte über BPI_Player am eigenen Controller, Zahlen „72 / 100“ ohne Nachkommastellen
  (bind pc (Widget|GetOwningPlayer))
  (bind (hp hpmax) ${BPI("GetCharacterHealth", "pc")})
  (bind (en enmax) ${BPI("GetCharacterEnergy", "pc")})
  (bind (ox oxmax) ${BPI("GetCharacterOxygen", "pc")})
  ${SCALAR(HV("HealthMID"), "Fill", RATIO("hp", "hpmax"))}
  ${SCALAR(HV("StaminaMID"), "Fill", RATIO("en", "enmax"))}
  ${SCALAR(HV("AirMID"), "Fill", RATIO("ox", "oxmax"))}
  (Widget|SetText(Text) :self ${E("HealthText")} :InText ${TXT(CAT(INT("hp"), '" / "', INT("hpmax")))})
  (Widget|SetText(Text) :self ${E("StaminaText")} :InText ${TXT(CAT(INT("en"), '" / "', INT("enmax")))})
  ${VIS(E("AirBar"), `(select (< ox (- oxmax 0.01)) "HitTestInvisible" "Collapsed")`)})`);
    await compile(BPP(B));
  }
  // Gruppe
  {
    const B = "WBP_AshPartyRow";
    const E = n => WV(B, n);
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Zeile: Symbol 24, Name Source Sans 17, Leiste 115 × 8 (Erfahrungs-Grün gedämpft), Mond wenn der Mitspieler schläft
  ${STYLE}
  ${SETBRUSH(E("Icon"), "Mark_Player")}
  (Class|Image|SetColorandOpacity :self ${E("Icon")} :ColorAndOpacity sXP)
  ${SETBRUSH(E("BarBack"), "BarBack")}
  (bind mid ${MID(E("BarFill"), M_BAR)})
  (Variables|Default|SetMID mid)
  ${COLOR("mid", "Color", "(Math|Color|Lerp(LinearColor) sXP sTextDim 0.35)")}
  ${SETTEX(E("Moon"), ICON("Mond"))}
  ${STYLE_TEXT(E("NameText"), "Fliess", "17.0", "sText")})`);
    await writeFn(BPP(B), "SetMate", `(fn SetMate (Mate)
  ; Name, Leben des fremden Pawns (Health/MaxHealth, repliziert; nur Anzeige), Mond aus AC_AshFatigue.bSleeping (repliziert)
  (Widget|SetText(Text) :self ${E("NameText")} :InText ${TXT("(PlayerState|GetPlayerName :self Mate)")})
  (bind pawn (PlayerState|GetPawn :self Mate))
  (if ${VALID("pawn")}
    (bind ch (Utilities|Casting|CastToBP_Character_Base :Object pawn)
      (:then
        ${SCALAR(HV("MID"), "Fill", RATIO("(Class|BPCharacterBase|GetHealth :self ch)", "(Class|BPCharacterBase|GetMaxHealth :self ch)"))}
        (bind fat (Actor|GetComponentbyClass :self pawn :ComponentClass ${FATIGUE_C}))
        (if ${VALID("fat")}
          ${VIS(E("Moon"), `(select (Class|ACAshFatigue|GetSleeping :self fat) "HitTestInvisible" "Collapsed")`)}))
      (:CastFailed))))`);
    await compile(BPP(B));
    const P = "WBP_AshParty";
    const ROWS = ["Row0", "Row1", "Row2"];
    await writeFn(BPP(P), "Refresh", `(fn Refresh ()
  ; alle 0,5 s (SlowTick): bis 3 Mitspieler aus GameState.PlayerArray, ohne den eigenen Spieler
  (Variables|Default|SetCount 0)
  (bind me (Player|GetOwningPlayerPawn))
  (for ps (Class|GameStateBase|GetPlayerArray :self (Game|GetGameState))
    (if (and (Utilities|Operators|NotEqual(!=) (PlayerState|GetPawn :self ps) me) (< ${HV("Count")} 3))
      ; erst zählen, dann verteilen (der Schalter beendet den Zweig)
      (Variables|Default|SetCount (+ ${HV("Count")} 1))
      (switch int (- ${HV("Count")} 1)
        ${ROWS.map((r, i) => `(:${i}
          (Class|WBPAshPartyRow|SetMate :self ${WV(P, r)} :Mate ps))`).join("\n        ")})))
  ${ROWS.map((r, i) => VIS(WV(P, r), `(select (> ${HV("Count")} ${i}) "HitTestInvisible" "Collapsed")`)).join("\n  ")})`);
    await compile(BPP(P));
  }
  // Kompass
  {
    const B = "WBP_AshCompass";
    const CANVAS = WV(B, "Canvas");
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Streifen CompassStrip zweimal (Umlauf), 2048 × 50, N bei x = 0
  (bind outer (Game|GetGameInstance))
  (for i (range 2)
    (bind img (Game|ConstructObjectfromClass :Class "/Script/UMG.Image" :self outer))
    ${SETBRUSH("img", "CompassStrip")}
    (bind s (CanvasPanel|AddChildtoCanvas :self ${CANVAS} :Content img))
    (Layout|CanvasSlot|SetSize :self s :InSize ${V2(2048.0, 50.0)})))`);
    await writeFn(BPP(B), "Refresh", `(fn Refresh ()
  ; alle 0,05 s (CompassTick): Streifen um −Gier/360 × 2048 px, zweite Kopie links oder rechts daneben; Marker aus
  ; BFL_AshUI.GetCompassMarkers, nicht gebrauchte Marker aus
  (bind cm (Player|GetOwningPlayerCameraManager))
  (bind yaw (* (Math|Float|Fraction (/ (.yaw (Camera|GetCameraRotation :self cm)) 360.0)) 360.0))
  (Variables|Default|SetYaw yaw)
  (bind x0 (- 269.0 (* (/ yaw 360.0) 2048.0)))
  (Layout|CanvasSlot|SetPosition :self (Slot|SlotasCanvasSlot :Widget (Widget|Panel|GetChildAt :self ${CANVAS} :Index 0)) :InPosition ${V2("x0", "0.0")})
  (Layout|CanvasSlot|SetPosition :self (Slot|SlotasCanvasSlot :Widget (Widget|Panel|GetChildAt :self ${CANVAS} :Index 1)) :InPosition ${V2(`(select (> x0 0.0) (- x0 2048.0) (+ x0 2048.0))`, "0.0")})
  ; Marker-Quellen über Actor-Tags (selbstaktivierend, kein harter Verweis): AshFlag (Flagge, Paket 8), AshGrave (+ AshGraveOf:<Name>,
  ; Grab 7e), AshQuestTarget (Paket 12); höchstens alle 5 s neu gesucht
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (if (or (== ${HV("TaggedAt")} 0.0) (>= (- now ${HV("TaggedAt")}) 5.0))
    (Variables|Default|SetTaggedAt now)
    (Utilities|Array|Clear ${HV("Tagged")})
    ${["AshFlag", "AshGrave", "AshQuestTarget"].map((t, i) => `(bind found${i} (Actor|GetAllActorswithTag :Tag "${t}"))
    (Utilities|Array|AppendArray :TargetArray ${HV("Tagged")} :SourceArray found${i})`).join(NL4)})
  (bind markers (Class|BFLAshUI|GetCompassMarkers :Player (Widget|GetOwningPlayer) :Tagged ${HV("Tagged")}))
  (for i (range (Utilities|Array|Length markers))
    (CallFunction|PlaceMarker :Index i :Marker (Utilities|Array|Get(acopy) markers i)))
  (for i (range (Utilities|Array|Length markers) (Utilities|Array|Length ${HV("MarkerImages")}))
    ${VIS(`(Utilities|Array|Get(acopy) ${HV("MarkerImages")} i)`, "Collapsed")}
    ${VIS(`(Utilities|Array|Get(acopy) ${HV("MarkerLabels")} i)`, "Collapsed")}))`);
    const markBrush = Object.entries({ Flagge: "Mark_Flag", Mitspieler: "Mark_Player", Grab: "Mark_Grave", Questziel: "Mark_Quest", Ort: "Mark_Place" });
    await writeFn(BPP(B), "PlaceMarker", `(fn PlaceMarker (Index Marker)
  ; Marker Nummer Index (Bild + Name, bei Bedarf neu angelegt) auf x = 269 + Δgier/90 × 269, sichtbar bei |Δgier| ≤ 90°;
  ; Name (15 px) nur bei Mitspielern; Pinsel je Typ: Flagge, Mitspieler, Grab, Questziel (gestrichelter Kreis), Ort
  ${STYLE}
  (if (>= Index (Utilities|Array|Length ${HV("MarkerImages")}))
    (bind outer (Game|GetGameInstance))
    (bind newImg (Game|ConstructObjectfromClass :Class "/Script/UMG.Image" :self outer))
    (bind newLab (Game|ConstructObjectfromClass :Class "/Script/UMG.TextBlock" :self outer))
    (bind is (CanvasPanel|AddChildtoCanvas :self ${CANVAS} :Content newImg))
    (Layout|CanvasSlot|SetSize :self is :InSize ${V2(20.0, 20.0)})
    (bind ls (CanvasPanel|AddChildtoCanvas :self ${CANVAS} :Content newLab))
    (Layout|CanvasSlot|SetAutoSize :self ls :InbAutoSize true)
    (Layout|CanvasSlot|SetAlignment :self ls :InAlignment ${V2(0.5, 0.0)})
    ${STYLE_TEXT("newLab", "Fliess", "15.0", "sText")}
    (Utilities|Array|Add ${HV("MarkerImages")} newImg)
    (Utilities|Array|Add ${HV("MarkerLabels")} newLab))
  (bind img (Utilities|Array|Get(acopy) ${HV("MarkerImages")} Index))
  (bind lab (Utilities|Array|Get(acopy) ${HV("MarkerLabels")} Index))
  (bind (loc type label color) (Utilities|Struct|BreakSAshCompassMarker Marker))
  (bind cm (Player|GetOwningPlayerCameraManager))
  (bind d (Math|Rotator|NormalizeAxis (- (.yaw (Math|Rotator|FindLookatRotation (Camera|GetCameraLocation :self cm) loc)) ${HV("Yaw")})))
  (bind show (<= (Math|Float|Absolute(Float) d) 90.0))
  (bind x (+ 269.0 (* (/ d 90.0) 269.0)))
  (Class|Image|SetColorandOpacity :self img :ColorAndOpacity color)
  (Layout|CanvasSlot|SetPosition :self (Slot|SlotasCanvasSlot :Widget img) :InPosition ${V2("(- x 10.0)", "2.0")})
  (Widget|SetText(Text) :self lab :InText label)
  (Class|Text|SetColorandOpacity :self lab :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor color :ColorUseRule "UseColor_Specified"))
  (Layout|CanvasSlot|SetPosition :self (Slot|SlotasCanvasSlot :Widget lab) :InPosition ${V2("x", "24.0")})
  ${VIS("img", `(select show "HitTestInvisible" "Collapsed")`)}
  ${VIS("lab", `(select (and show (Utilities|Enum|Equal(Enum) type (Utilities|Enum|LiteralenumE_AshMarkerType "${MARK.Mitspieler}"))) "HitTestInvisible" "Collapsed")`)}
  (switch Utilities|FlowControl|Switch|SwitchonE_AshMarkerType type
    ${markBrush.map(([t, b]) => `(:${MARK[t]}
      ${SETBRUSH("img", b)})`).join("\n    ")}))`);
    await compile(BPP(B));
  }
  // Interaktions-Hinweis
  {
    const B = "WBP_AshHint";
    const E = n => WV(B, n);
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Kasten, Taste im Kästchen (StyleKeyBox), Text 19 px
  ${STYLE}
  (Appearance|SetBrush :self ${E("Frame")} :InBrush ${BRUSH("Box")})
  (Class|BFLAshUI|StyleKeyBox :Text ${E("KeyText")})
  ${STYLE_TEXT(E("HintText"), "Fliess", "19.0", "sText")})`);
    await writeFn(BPP(B), "ShowFrom", `(fn ShowFrom (Source)
  ; spiegelt den ESRPG-Hinweis (InteractionTextLabel, „[E] Text“; unsichtbar gestellt): Taste ins Kästchen, Rest als Text
  (bind s ${STR("(Widget|GetText(Text) :self Source)")})
  (bind close (Utilities|String|FindSubstring :SearchIn s :Substring "] "))
  (bind keyed (and (Utilities|String|StartsWith :SourceString s :InPrefix "[") (> close 0)))
  ${VIS(E("Frame"), `(select (and (Widget|IsVisible :self Source) (> (Utilities|String|Len s) 0)) "HitTestInvisible" "Collapsed")`)}
  ${VIS(E("KeyBox"), `(select keyed "HitTestInvisible" "Collapsed")`)}
  (Widget|SetText(Text) :self ${E("KeyText")} :InText ${TXT("(Utilities|String|GetSubstring :SourceString s :StartIndex 1 :Length (- close 1))")})
  (Widget|SetText(Text) :self ${E("HintText")} :InText ${TXT(`(select keyed (Utilities|String|RightChop :SourceString s :Count (+ close 2)) s)`)}))`);
    await compile(BPP(B));
  }
  // Schlafhinweis
  {
    const B = "WBP_AshSleepHint";
    const E = n => WV(B, n);
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ${STYLE}
  (Appearance|SetBrush :self ${E("Frame")} :InBrush ${BRUSH("Box")})
  ${STYLE_TEXT(E("SleepText"), "Fliess", "19.0", "sText")})`);
    await writeFn(BPP(B), "Refresh", `(fn Refresh ()
  ; alle 0,5 s: „Du schläfst · 1 von 3 · WASD Aufstehen“, solange die eigene Figur schläft; gezählt über AC_AshFatigue.bSleeping
  ; aller Spieler (repliziert, stimmt auch beim Mitspieler)
  (Variables|Default|SetSleepers 0)
  (Variables|Default|SetTotal 0)
  (for ps (Class|GameStateBase|GetPlayerArray :self (Game|GetGameState))
    (bind other (PlayerState|GetPawn :self ps))
    (if ${VALID("other")}
      (bind of (Actor|GetComponentbyClass :self other :ComponentClass ${FATIGUE_C}))
      (if ${VALID("of")}
        (Variables|Default|SetTotal (+ ${HV("Total")} 1))
        (if (Class|ACAshFatigue|GetSleeping :self of)
          (Variables|Default|SetSleepers (+ ${HV("Sleepers")} 1))))))
  (bind me (Player|GetOwningPlayerPawn))
  (if ${VALID("me")}
    (bind fat (Actor|GetComponentbyClass :self me :ComponentClass ${FATIGUE_C}))
    (if ${VALID("fat")}
    ${VIS(E("Frame"), `(select (Class|ACAshFatigue|GetSleeping :self fat) "HitTestInvisible" "Collapsed")`)}
    (Widget|SetText(Text) :self ${E("SleepText")} :InText ${TXT(FMT("hud_sleep_hint", `(Utilities|String|ToString(Integer) ${HV("Sleepers")})`, `(Utilities|String|ToString(Integer) ${HV("Total")})`))}))))`);
    await compile(BPP(B));
  }
  // Werkzeugkasten
  {
    const B = "WBP_AshToolBox";
    const E = n => WV(B, n);
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ${STYLE}
  (Appearance|SetBrush :self ${E("Frame")} :InBrush ${BRUSH("Box")})
  ${STYLE_TEXT(E("NameText"), "Fliess", "17.0", "sText")}
  (Class|BFLAshUI|RestyleBar :Bar ${E("Durability")}))`);
    await writeFn(BPP(B), "SetItem", `(fn SetItem (ItemTransfer)
  ; gehaltenes Werkzeug / gehaltene Waffe (WBP_AshHUD.UpdateSelectedItem, beim Wechsel): Symbol 48, Name 17 px, Haltbarkeitsstrich
  (bind data (ItemsLibrary|Utility|Transformations|ItemTransfertoData :Item ItemTransfer))
  (bind valid (ItemsLibrary|State|ItemIsValid data))
  ${VIS(E("Frame"), `(select valid "HitTestInvisible" "Collapsed")`)}
  (if valid
    ${SETTEX(E("Icon"), "(ItemsLibrary|Property|GetItemIcon data)")}
    (Widget|SetText(Text) :self ${E("NameText")} :InText (ItemsLibrary|Property|GetItemName data))
    (bind max (ItemsLibrary|Property|GetItemMaxDurability data))
    ${VIS(E("DurBox"), `(select (> max 0.0) "HitTestInvisible" "Collapsed")`)}
    (Progress|SetPercent :self ${E("Durability")} :InPercent ${RATIO("(ItemsLibrary|Property|GetItemDurability data)", "max")})))`);
    await compile(BPP(B));
  }
  // Tasten-Hinweise
  {
    const B = "WBP_AshKeyHints";
    await writeFn(BPP(B), "Refresh", `(fn Refresh ()
  ; alle 0,5 s: Hinweise aus BFL_AshUI.GetKeyHints; neu gebaut nur, wenn sich die Liste ändert; "" in Keys = neue Zeile
  (bind (keys verbs) (Class|BFLAshUI|GetKeyHints :Player (Widget|GetOwningPlayer)))
  (Variables|Default|SetSig "")
  (for i (range (Utilities|Array|Length keys))
    (Variables|Default|SetSig ${CAT(HV("Sig"), STR("(Utilities|Array|Get(acopy) keys i)"), STR("(Utilities|Array|Get(acopy) verbs i)"), '"|"')}))
  (if (not (Utilities|String|EqualExactly(String) ${HV("Sig")} ${HV("Last")}))
    (Variables|Default|SetLast ${HV("Sig")})
    (Widget|Panel|ClearChildren :self ${WV(B, "Lines")})
    (Variables|Default|SetRow (Game|ConstructObjectfromClass :Class "/Script/UMG.HorizontalBox" :self (Game|GetGameInstance)))
    (for i (range (Utilities|Array|Length keys))
      (bind k (Utilities|Array|Get(acopy) keys i))
      (if (Utilities|String|EqualExactly(String) ${STR("k")} "")
        (CallFunction|FlushRow)
        (else
          (bind hint (Class|BFLAshUI|MakeKeyHint :Key k :Verb (Utilities|Array|Get(acopy) verbs i)))
          (bind hs (Widget|AddChildtoHorizontalBox :self ${HV("Row")} :Content hint))
          (Layout|HorizontalBoxSlot|SetPadding :self hs :InPadding (Utilities|Struct|MakeMargin 14.0 0.0 0.0 0.0)))))
    (CallFunction|FlushRow)))`);
    await writeFn(BPP(B), "FlushRow", `(fn FlushRow ()
  ; fertige Zeile rechtsbündig anhängen, neue Zeile beginnen
  (bind rs (Panel|AddChildtoVerticalBox :self ${WV(B, "Lines")} :Content ${HV("Row")}))
  (Layout|VerticalBoxSlot|SetHorizontalAlignment :self rs :InHorizontalAlignment "HAlign_Right")
  (Variables|Default|SetRow (Game|ConstructObjectfromClass :Class "/Script/UMG.HorizontalBox" :self (Game|GetGameInstance))))`);
    await compile(BPP(B));
  }
  // angeheftetes Rezept
  {
    const B = "WBP_AshPinnedRecipe";
    const T = WV(B, "RecipeText");
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ${STYLE}
  ${STYLE_TEXT(T, "Fliess", "15.0", "sText")})`);
    await writeFn(BPP(B), "Refresh", `(fn Refresh ()
  ; alle 0,5 s: „Steinaxt · 2 von 3 Zutaten“ aus DT_Blueprints.RequiredItems gegen den Inventar-Bestand (GetItemList), grün
  ; wenn vollständig; PinnedRow setzt Task 4 (PinRecipe) – leer = unsichtbar
  ${STYLE}
  (if (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) ${HV("PinnedRow")}) "None")
    ${VIS(T, "Collapsed")}
    (else
      (bind row (Utilities|GetDataTableRow :DataTable "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints.DT_Blueprints" :RowName ${HV("PinnedRow")})
        (:then
          (bind (rid name desc icon result required rtime xp tags) (Utilities|Struct|BreakSTRBlueprint row))
          (bind inv ${BPI("GetInventoryContainer", "(Widget|GetOwningPlayer)")})
          (bind have (Container|Items|GetItemList :self inv))
          (Variables|Default|SetOk 0)
          (for r required
            (bind (handle amount charges dur decay) (Utilities|Struct|BreakSTRItem r))
            (bind (table rowName) (Utilities|Struct|BreakDataTableRowHandle handle))
            (bind (count found) (Utilities|Map|Find have rowName))
            (if (and found (>= count amount))
              (Variables|Default|SetOk (+ ${HV("Ok")} 1))))
          (bind total (Utilities|Array|Length required))
          (Widget|SetText(Text) :self ${T} :InText ${TXT(FMT("hud_recipe", STR("name"), `(Utilities|String|ToString(Integer) ${HV("Ok")})`, "(Utilities|String|ToString(Integer) total)"))})
          (Class|Text|SetColorandOpacity :self ${T} :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor (Math|Color|SelectColor :A sGoodQuality :B sText :bPickA (>= ${HV("Ok")} total)) :ColorUseRule "UseColor_Specified"))
          ${VIS(T, "HitTestInvisible")})
        (:RowNotFound
          ${VIS(T, "Collapsed")})))))`);
    await compile(BPP(B));
  }
  // Platznummern und -namen der Schnellleiste
  {
    // ACHTUNG: Tools/fix_hotbar_namen.mjs hängt NamenLayout in den Ereignisgraphen von WBP_AshHotbarLabels (nur der Name des aktiven Platzes, S7even 01.11.). Dieser Schritt schreibt den Graphen neu:
    // nach einem Lauf hier fix_hotbar_namen.mjs wiederholen, beide Widgets speichern, dann run_check.sh "Tools/check_hausteile.py leiste" ASH-HAUSTEILE
    const B = "WBP_AshHotbarLabels";
    const CANVAS = WV(B, "Canvas");
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  (CallFunction|Build))`);
    await writeFn(BPP(B), "Build", `(fn Build ()
  ; Nummern 1–9 oben links in den Plätzen (Oswald 15), Lichtplatz rechts abgesetzt (Spalte 10, Lücke 1 Platz): Fackel-Symbol
  ; statt Nummer, leer blasse Fackel in der Mitte; Namen 15 px unter jedem Platz (nur „Voll“)
  ${STYLE}
  (bind outer (Game|GetGameInstance))
  (for i (range 10)
    (bind x (* (Math|Conversions|ToFloat(Integer) (select (< i 9) i 10)) 81.0))
    (bind num (Game|ConstructObjectfromClass :Class "/Script/UMG.TextBlock" :self outer))
    (Widget|SetText(Text) :self num :InText (Utilities|Text|ToText(Integer) (+ i 1)))
    ${STYLE_TEXT("num", "Titel", "15.0", "sTextDim")}
    (bind ns (CanvasPanel|AddChildtoCanvas :self ${CANVAS} :Content num))
    (Layout|CanvasSlot|SetAutoSize :self ns :InbAutoSize true)
    (Layout|CanvasSlot|SetPosition :self ns :InPosition ${V2("(+ x 6.0)", "2.0")})
    (Utilities|Array|Add ${HV("Numbers")} num)
    (bind label (Game|ConstructObjectfromClass :Class "/Script/UMG.TextBlock" :self outer))
    ${STYLE_TEXT("label", "Fliess", "15.0", "sText")}
    (Class|TextLayoutWidget|SetJustification :self label :Justification "Center")
    (Widget|SetClipping :self label :InClipping "ClipToBounds")
    (bind ms (CanvasPanel|AddChildtoCanvas :self ${CANVAS} :Content label))
    ; der Name des Lichtplatzes („Fackel oder Laterne“) darf in die Lücke links reichen
    (Layout|CanvasSlot|SetSize :self ms :InSize ${V2("(select (== i 9) 180.0 81.0)", "21.0")})
    (Layout|CanvasSlot|SetPosition :self ms :InPosition ${V2("(select (== i 9) (- x 99.0) x)", "82.0")})
    (Utilities|Array|Add ${HV("Names")} label))
  ${VIS(`(Utilities|Array|Get(acopy) ${HV("Numbers")} 9)`, "Collapsed")}
  (bind small (Game|ConstructObjectfromClass :Class "/Script/UMG.Image" :self outer))
  ${SETTEX("small", ICON("Fackel"))}
  (Class|Image|SetColorandOpacity :self small :ColorAndOpacity sTextDim)
  (bind ss (CanvasPanel|AddChildtoCanvas :self ${CANVAS} :Content small))
  (Layout|CanvasSlot|SetSize :self ss :InSize ${V2(16.0, 16.0)})
  (Layout|CanvasSlot|SetPosition :self ss :InPosition ${V2(815.0, 4.0)})
  (Variables|Default|SetLightIcon small)
  (bind ghost (Game|ConstructObjectfromClass :Class "/Script/UMG.Image" :self outer))
  ${SETTEX("ghost", ICON("Fackel"))}
  (Widget|SetRenderOpacity :self ghost :InOpacity 0.25)
  (bind gs (CanvasPanel|AddChildtoCanvas :self ${CANVAS} :Content ghost))
  (Layout|CanvasSlot|SetSize :self gs :InSize ${V2(44.0, 44.0)})
  (Layout|CanvasSlot|SetPosition :self gs :InPosition ${V2(828.5, 18.5)})
  (Variables|Default|SetLightGhost ghost))`);
    await writeFn(BPP(B), "Refresh", `(fn Refresh (Bar)
  ; alle 0,5 s (SlowTick): Namen aus den Fächern der Schnellleiste (DT_Items-Name), leerer Lichtplatz „Fackel oder Laterne“;
  ; Nummern übernehmen die Deckkraft ihres Platzes (Schlank: inaktive Plätze unsichtbar)
  (bind slots (Class|UIItemSlotsBox|GetItemSlots :self (Class|UIHotbar|GetItemSlotsBox :self Bar)))
  (if (>= (Utilities|Array|Length slots) 10)
    (for i (range 10)
      (bind s (Utilities|Array|Get(acopy) slots i))
      (bind data (Class|UIItemSlot|GetItemData :self s))
      (bind valid (ItemsLibrary|State|ItemIsValid data))
      (bind label (Utilities|Array|Get(acopy) ${HV("Names")} i))
      (Widget|SetText(Text) :self label :InText (select valid (ItemsLibrary|Property|GetItemName data) (select (== i 9) ${ST("hud_light_slot")} ${TXT('""')})))
      (Widget|SetRenderOpacity :self label :InOpacity (* (Widget|GetRenderOpacity :self s) (select valid 1.0 0.6)))
      (Widget|SetRenderOpacity :self (Utilities|Array|Get(acopy) ${HV("Numbers")} i) :InOpacity (Widget|GetRenderOpacity :self s)))
    (bind light (Utilities|Array|Get(acopy) slots 9))
    (Widget|SetRenderOpacity :self ${HV("LightIcon")} :InOpacity (Widget|GetRenderOpacity :self light))
    (Widget|SetRenderOpacity :self ${HV("LightGhost")} :InOpacity (* 0.25 (Widget|GetRenderOpacity :self light)))
    ${VIS(HV("LightGhost"), `(select (ItemsLibrary|State|ItemIsValid (Class|UIItemSlot|GetItemData :self light)) "Hidden" "HitTestInvisible")`)}))`);
    await compile(BPP(B));
  }
  // Log-Zeile
  {
    const B = "WBP_AshLogLine";
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; blendet nach 6 s aus
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Expire" :Time 6.0 :bLooping false))`);
    await writeFn(BPP(B), "Setup", `(fn Setup (Icon Line)
  ; Symbol 24 + Text 17 px, kein Kursiv („+ 3× Stein“, „+2 Erfahrung Holz“)
  ${STYLE}
  ${SETTEX(WV(B, "Icon"), "Icon")}
  (Widget|SetText(Text) :self ${WV(B, "LineText")} :InText Line)
  ${STYLE_TEXT(WV(B, "LineText"), "Fliess", "17.0", "sText")})`);
    await writeFn(BPP(B), "Expire", `(fn Expire ()
  (Widget|RemovefromParent :self self))`);
    await compile(BPP(B));
  }
  // Welt-Mana-Rahmen (Paket 10)
  {
    const B = "WBP_AshManaFrame";
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ; Glut-Rahmen in Kälte-Blau, kleine Zahl Regions-Mana unten Mitte (HUD-Vorgabe §5 Punkt 3: nur in der Mana-Sicht)
  ${STYLE}
  ${SETBRUSH(WV(B, "Vignette"), "Vignette")}
  (Class|Image|SetColorandOpacity :self ${WV(B, "Vignette")} :ColorAndOpacity sCold)
  ${STYLE_TEXT(WV(B, "ManaText"), "Titel", "19.0", "sCold")})`);
    await writeFn(BPP(B), "Refresh", `(fn Refresh ()
  ; sichtbar nur bei aktiver Mana-Sicht: AC_AshManaSight kommt mit Paket 10 (Asset-Registry, kein harter Verweis); bis dahin aus.
  ; Paket 10 setzt hier Sichtbarkeit und Zahl aus AC_AshManaSight/BFL_AshWorldState.
  (bind data (AssetRegistry|GetAssetByObjectPath :self (AssetRegistry|GetAssetRegistry)
    :ObjectPath (Utilities|MakeSoftObjectPath :PathString "/Game/Ash/Systems/Magic/AC_AshManaSight.AC_AshManaSight")))
  (if (not (AssetData|IsValidAssetData :InAssetData data))
    ${VIS(WV(B, "Root"), "Collapsed")}))`);
    await compile(BPP(B));
  }
  // Gegner-Leiste (Kind von UI_WorldCharacterState)
  {
    const B = "WBP_AshWorldCharacterState";
    await writeEvents(BPP(B), `(event UserInterface|EventTick (MyGeometry InDeltaTime)
  ; wie ESRPG (Tick: UpdateHealth), dazu einmal die Ash-Optik und „Name · Stufe“ (neu nach jedem ESRPG UpdateCharacterName);
  ; sichtbar macht die Leiste AC_AshLockOn.UpdateBars (Lock-on oder Treffer vor weniger als TargetBarSeconds, Paket 7a)
  (CallFunction|UpdateHealth)
  ; gemessene Größe der Leiste in Widget-Einheiten (für Tools/check_hud.py: Python misst Welt-Widgets nicht selbst, Absturz 07.10.)
  (Variables|Default|SetBarSize (UserInterface|Geometry|GetLocalSize (Widget|GetCachedGeometry :self (Variables|UI_WorldCharacterState|GetHealthBar))))
  (if (not ${HV("Styled")})
    (CallFunction|AshStyle))
  (if (not ${HV("Named")})
    (CallFunction|AshName)))`);
    await writeFn(BPP(B), "AshStyle", `(fn AshStyle ()
  ; Name + Stufe 17 px, Leiste genau 115 × 9 (Health; alle ESRPG-Abstände um die Leiste auf 0), keine Zahl
  (Variables|Default|SetStyled true)
  ${STYLE}
  (bind label (Variables|UI_WorldCharacterState|GetCharacterNameLabel))
  ${STYLE_TEXT("label", "Fliess", "17.0", "sText")}
  (Class|TextLayoutWidget|SetJustification :self label :Justification "Center")
  (bind bar (Variables|UI_WorldCharacterState|GetHealthBar))
  (Class|BFLAshUI|RestyleBar :Bar bar)
  (bind (tint drawAs tiling mirroring imageSize margin res outline) (Utilities|Struct|BreakSlateBrush ${BRUSH("BarBack")}))
  (bind (ftint fdrawAs ftiling fmirroring fimageSize fmargin fres foutline) (Utilities|Struct|BreakSlateBrush ${BRUSH("BarFill")}))
  (Class|ProgressBar|SetStyle :self bar :WidgetStyle (Utilities|Struct|MakeProgressBarStyle
    :BackgroundImage (Utilities|Struct|MakeSlateBrush :TintColor tint :DrawAs drawAs :ImageSize ${V2(115.0, 9.0)} :Margin margin :ResourceObject res)
    :FillImage (Utilities|Struct|MakeSlateBrush :TintColor ftint :DrawAs fdrawAs :ImageSize ${V2(115.0, 9.0)} :Margin fmargin :ResourceObject fres)
    :MarqueeImage (Utilities|Struct|MakeSlateBrush :TintColor ftint :DrawAs fdrawAs :ImageSize ${V2(115.0, 9.0)} :Margin fmargin :ResourceObject fres)))
  ${VIS("(Variables|UI_WorldCharacterState|GetHealthLabel)", "Collapsed")}
  ; Leiste > Overlay_0 (BorderSlot L2 R2) > Border_1 (Innenabstand L2 R2, HorizontalBoxSlot 2 rundum) > HealthBox: alles 0
  (bind overlay (Widget|GetParent :self bar))
  (Layout|BorderSlot|SetPadding :self (Slot|SlotasBorderSlot :Widget overlay) :InPadding (Utilities|Struct|MakeMargin 0.0 0.0 0.0 0.0))
  ; Wurzel SizeBox_0 auf 115 breit (vor den Casts: ein Cast beendet den Ablauf)
  (bind root (Class|BFLAshUI|FindRoot :Widget label))
  (bind frameWidget (Widget|GetParent :self overlay))
  (bind box (Utilities|Casting|CastToSizeBox :Object root)
    (:then
      (Layout|SizeBox|SetWidthOverride :self box :InWidthOverride 115.0)
      (bind frame (Utilities|Casting|CastToBorder :Object frameWidget)
        (:then
          (Class|Border|SetPadding :self frame :Padding (Utilities|Struct|MakeMargin 0.0 0.0 0.0 0.0))
          (Layout|HorizontalBoxSlot|SetPadding :self (Slot|SlotasHorizontalBoxSlot :Widget frame) :InPadding (Utilities|Struct|MakeMargin 0.0 0.0 0.0 0.0)))
        (:CastFailed)))
    (:CastFailed)))`);
    await writeFn(BPP(B), "AshName", `(fn AshName ()
  ; „Name · Stufe N“ (ST_Ash_UI hud_enemy_level): Name aus BP_Character_Base.CharacterName, Stufe CurrentCharacterLevel
  ; (0 = noch nicht gesetzt -> CharacterLevel); erst wenn die Figur bekannt ist (ESRPG SetCharacter)
  (bind ch (Utilities|Casting|CastToBP_Character_Base :Object (Variables|References|GetCharacter))
    (:then
      (Variables|Default|SetNamed true)
      (bind cur (Class|BPCharacterBase|GetCurrentCharacterLevel :self ch))
      (bind level (select (> cur 0) cur (Class|BPCharacterBase|GetCharacterLevel :self ch)))
      (Widget|SetText(Text) :self (Variables|UI_WorldCharacterState|GetCharacterNameLabel)
        :InText ${TXT(FMT("hud_enemy_level", STR("(Class|BPCharacterBase|GetCharacterName :self ch)"), "(Utilities|String|ToString(Integer) level)"))}))
    (:CastFailed)))`);
    await compile(BPP(B));
  }
}

// ---------- 3) Bibliotheken ----------
if (step("bfl")) {
  editorPy(`import unreal
def pin(t):
    p = unreal.EdGraphPinType()
    p.import_text(t)
    return p
bp = unreal.load_asset("/Game/Ash/Core/BFL_AshUI")
for fn, locals_ in (("GetCompassMarkers", [("Found", '(PinCategory="struct",PinSubCategoryObject="/Game/Ash/Core/S_AshCompassMarker.S_AshCompassMarker",ContainerType=Array)'),
                                           ("MyName", '(PinCategory="string")')]),
                    ("GetKeyHints", [("OutKeys", '(PinCategory="text",ContainerType=Array)'), ("OutVerbs", '(PinCategory="text",ContainerType=Array)')])):
    ed = unreal.BlueprintGraphEditor.get_graph_editor(unreal.BlueprintEditorLibrary.find_graph(bp, fn))
    have = [str(n) for n in ed.list_local_variable_names()]
    for n, t in locals_:
        if n not in have:
            ed.add_local_variable(n, pin(t))
            print("${TAG} lokale Variable", fn, n)
`, "locals");
  await writeFn(BFL, "ScreenRect", `(fn ScreenRect (Widget)
  ; Bildschirm-Rechteck eines Widgets in Pixeln der Ansicht (für Tools/check_hud.py: FGeometry ist aus Python nicht lesbar)
  (bind g (Widget|GetCachedGeometry :self Widget))
  (bind (p0 v0) (UserInterface|Geometry|LocaltoViewport :Geometry g :LocalCoordinate ${V2("0.0", "0.0")}))
  (bind (p1 v1) (UserInterface|Geometry|LocaltoViewport :Geometry g :LocalCoordinate (UserInterface|Geometry|GetLocalSize g)))
  (return p0 (- p1 p0)))`);
  const MARKER = (type, label, color) => `(Utilities|Array|Add (Variables|Default|GetFound) (Utilities|Struct|MakeSAshCompassMarker (Transformation|GetActorLocation :self a)
            "${MARK[type]}" ${label} ${color}))`;
  // ACHTUNG: ab Paket 7e schreibt Tools/add_tod_grab.mjs anzeige diese Funktion neu (aus diesem Text) und legt GetMyGrave an –
  // nach einem Lauf hier add_tod_grab.mjs anzeige wiederholen
  await writeFn(BFL, "GetCompassMarkers", `(fn GetCompassMarkers (Player Tagged)
  ; Kompass-Marker (WBP_AshCompass): Mitspieler grün mit Name aus GameState.PlayerArray (ohne den eigenen Pawn); keine Gegner.
  ; Tagged = Actors mit Marker-Tag (der Kompass sucht sie alle 5 s): AshFlag -> Flagge (Gold; Paket 8 vergibt den Tag),
  ; AshQuestTarget -> Questziel, gestrichelter Kreis (Paket 12). Ohne getaggte Actors bleibt es bei den Mitspielern.
  ; Grab (Paket 7e): neuestes eigenes Grab aus BP_AshPlayerState (repliziert, auch 300 m weit) über GetMyGrave.
  ${STYLE.replace("Class|BFLAshUI|GetStyle", "CallFunction|GetStyle")}
  (Utilities|Array|Clear (Variables|Default|GetFound))
  (Variables|Default|SetMyName "")
  (bind own (Pawn|GetControlledPawn :self Player))
  (for ps (Class|GameStateBase|GetPlayerArray :self (Game|GetGameState))
    (bind pawn (PlayerState|GetPawn :self ps))
    (if ${VALID("pawn")}
      (if (Utilities|Operators|NotEqual(!=) pawn own)
        (Utilities|Array|Add (Variables|Default|GetFound) (Utilities|Struct|MakeSAshCompassMarker (Transformation|GetActorLocation :self pawn)
          "${MARK.Mitspieler}" ${TXT("(PlayerState|GetPlayerName :self ps)")} sXP))
        (else
          (Variables|Default|SetMyName (PlayerState|GetPlayerName :self ps))))))
  (bind (gLoc gFound) (CallFunction|GetMyGrave :Player Player))
  (if gFound
    (Utilities|Array|Add (Variables|Default|GetFound) (Utilities|Struct|MakeSAshCompassMarker gLoc "${MARK.Grab}" ${TXT('""')} sText)))
  (for a Tagged
    (if ${VALID("a")}
      (if (Actor|ActorHasTag :self a :Tag "AshFlag")
        ${MARKER("Flagge", TXT('""'), "sGold")}
        (elif (Actor|ActorHasTag :self a :Tag "AshQuestTarget")
          ${MARKER("Questziel", TXT('""'), "sGold")}))))
  (return (Variables|Default|GetFound)))`);
  const ADD = (k, v) => `(Utilities|Array|Add (Variables|Default|GetOutKeys) ${k})
      (Utilities|Array|Add (Variables|Default|GetOutVerbs) ${v})`;
  const ROWEND = ADD(TXT('""'), TXT('""'));
  const KEY = k => TXT(`"${k}"`);
  const ASSET = p => `(AssetData|IsValidAssetData :InAssetData (AssetRegistry|GetAssetByObjectPath :self (AssetRegistry|GetAssetRegistry) :ObjectPath (Utilities|MakeSoftObjectPath :PathString "${p}")))`;
  const ALWAYS = `(if ${ASSET("/Game/Ash/Systems/Magic/AC_AshManaSight.AC_AshManaSight")}
        ${ADD(KEY("Q"), ST("key_mana_sight"))}
        ${ROWEND})
      ${ADD(KEY("Tab"), ST("win_inventory"))}
      (if ${ASSET("/Game/Ash/UI/Windows/WBP_AshSkillsWindow.WBP_AshSkillsWindow")}
        ${ADD(KEY("K"), ST("win_skills"))})
      ${ADD(KEY("J"), ST("win_journal"))}
      ${ADD(KEY("M"), ST("win_map"))}
      (return (Variables|Default|GetOutKeys) (Variables|Default|GetOutVerbs))`;
  const IS_CLASS = (t, c) => `(Utilities|ClassIsChildOf :TestClass (Utilities|GetClass ${t}) :ParentClass "${c}")`;
  await writeFn(BFL, "GetKeyHints", `(fn GetKeyHints (Player)
  ; Tasten-Hinweise unten rechts (WBP_AshKeyHints, alle 0,5 s). Erst der Zusammenhang (je eine Zeile; "" trennt Zeilen), zuletzt
  ; immer Tab Inventar · J Tagebuch · M Karte; K Fertigkeiten und Q Mana-Sicht erscheinen, sobald ihre Assets da sind (Paket 9/10).
  ; Im Wasser „Leer Auftauchen“; mit Lock-on „Alt Rolle“; am Bett/an der Bettrolle „E Schlafen · überspringt die Nacht“, wenn der
  ; Wettermanager das Durchschlafen erlaubt (abends/nachts), sonst „E Ausruhen“. „F Lösen“ (angeheftetes Rezept) entfällt in der
  ; Welt: F ist seit 07.10. die Licht-Taste (Lichtplatz der Schnellleiste).
  (Utilities|Array|Clear (Variables|Default|GetOutKeys))
  (Utilities|Array|Clear (Variables|Default|GetOutVerbs))
  (bind pawn (Pawn|GetControlledPawn :self Player))
  (bind water (Actor|GetComponentbyClass :self pawn :ComponentClass ${WATER_C}))
  (if ${VALID("water")}
    (if (Class|ACAshWater|GetInWater :self water)
      ${ADD(ST("key_name_space"), ST("key_surface"))}
      ${ROWEND}))
  (bind lock (Actor|GetComponentbyClass :self pawn :ComponentClass ${LOCK_C}))
  (if ${VALID("lock")}
    (if ${VALID("(Class|ACAshLockOn|GetLockedTarget :self lock)")}
      ${ADD(KEY("Alt"), ST("key_roll"))}
      ${ROWEND}))
  (bind mgr (Class|BFLAshWorld|GetWeatherManager))
  (bind hud (Utilities|Casting|CastToBP_HUD_Game :Object (HUD|GetHUD :self Player))
    (:then
      (bind widget (Utilities|Casting|CastToUI_HUD :Object (Class|BPHUDGame|GetHUD :self hud))
        (:then
          (bind t (Class|UIHUD|GetTargetActor :self widget))
          (if (or ${IS_CLASS("t", "/Game/Ash/Items/BP_AshBed.BP_AshBed_C")} ${IS_CLASS("t", "/Game/Ash/Items/BP_AshBedroll.BP_AshBedroll_C")})
            (if ${VALID("mgr")}
              (bind night (Class|BPAshWeatherManager|CanSleepThroughNight :self mgr))
              ${ADD(KEY("E"), `(select night ${ST("key_sleep_night")} ${ST("key_rest")})`)}
              ${ROWEND}))
          ${ALWAYS})
        (:CastFailed
          ${ALWAYS})))
    (:CastFailed
      ${ALWAYS})))`);
  await compile(BFL);
  SAVE.add("/Game/Ash/Core/BFL_AshUI");
}
// ---------- 4) WBP_AshHUD: Umbau, Takte, Dichte, Schnellleiste, Tasten ----------
const ASHW = ["WBP_AshVitals", "WBP_AshStatusRings", "WBP_AshParty", "WBP_AshCompass", "WBP_AshPinnedRecipe", "WBP_AshHotbarLabels",
  "WBP_AshToolBox", "WBP_AshKeyHints", "WBP_AshReticle", "WBP_AshHint", "WBP_AshSleepHint", "WBP_AshManaFrame"];
const A = n => `(Variables|Default|Get${n.replace(/_/g, "")})`;   // DSL-Namen ohne Unterstrich
// [Widget, Anker x/y, Ausrichtung x/y, Position x/y, Größe (null = automatisch)] – Werte aus der HUD-Tabelle (Brief Task 3)
const ASH_PLACE = [
  ["WBP_AshVitals", 0, 0, 0, 0, 42, 38, null], ["WBP_AshStatusRings", 0, 0, 0, 0, 161, 134, null], ["WBP_AshParty", 0, 0, 0, 0, 46, 204, null],
  ["WBP_AshCompass", 0.5, 0, 0.5, 0, 0, 23, 538, 50], ["WBP_AshPinnedRecipe", 1, 0, 1, 0, -42, 173, 499, 22],
  ["WBP_AshHotbarLabels", 0.5, 1, 0.5, 1, 0, -20, 891, 103], ["WBP_AshToolBox", 1, 1, 1, 1, -42, -165, null],
  ["WBP_AshKeyHints", 1, 1, 1, 1, -46, -50, null], ["WBP_AshReticle", 0.5, 0.5, 0.5, 0.5, 0, 0, 9, 9],
  ["WBP_AshHint", 0.5, 0.5704, 0.5, 0, 0, 0, null], ["WBP_AshSleepHint", 0.5, 0.5704, 0.5, 0, 0, 0, null]];
const ESRPG_PLACE = [
  ["ActiveStatusEffectsBox", 0, 0, 0, 0, 446, 134, null], ["EventMessagesBox", 0.5, 0, 0.5, 0, 0, 88, null],
  ["ActiveQuests", 1, 0, 1, 0, -42, 165, 499, 150], ["PickedItemsBox", 0, 1, 0, 1, 42, -50, null], ["HotBar", 0.5, 1, 0.5, 1, 0, -42, null]];
const F1 = v => (Number.isInteger(v) ? `${v}.0` : `${v}`);
const PL = (slot, [, ax, ay, lx, ly, x, y, w, h]) => PLACE(slot, F1(ax), F1(ay), F1(lx), F1(ly), F1(x), F1(y), w === null ? null : F1(w), w === null ? null : F1(h));
const HUD_PARTS = ["WBP_AshVitals", "WBP_AshStatusRings", "WBP_AshParty", "WBP_AshCompass", "WBP_AshHotbarLabels", "WBP_AshToolBox", "WBP_AshKeyHints"];
const ALWAYS_PARTS = ["WBP_AshReticle", "WBP_AshHint", "WBP_AshSleepHint", "WBP_AshManaFrame"];
const TIMERS = [["HudTick", 0.1], ["CompassTick", 0.05], ["SlowTick", 0.5]];
const SLOTS = `(Class|UIItemSlotsBox|GetItemSlots :self (Class|UIHotbar|GetItemSlotsBox :self ${UIHUD("HotBar")}))`;
const NONE_WINDOW = `(Utilities|Enum|LiteralenumE_AshWindow "NewEnumerator0")`;

if (step("hud")) {
  await ensureFn(WBP, "FindCanvas");
  await ensureFn(WBP, "SyncSleepFade");
  if ((await graphNames(WBP)).includes("HudParts")) await call("remove_function_graph", { blueprint: { refPath: WBP }, graph_name: "HudParts" });
  editorPy(`import unreal
g = unreal.BlueprintEditorLibrary.find_graph(unreal.load_asset("/Game/Ash/UI/WBP_AshHUD"), "SelectedSlot")
unreal.BlueprintGraphEditor.get_graph_editor(g).set_is_pure_function(False)
`, "impure");
  await writeFn(WBP, "FindCanvas", `(fn FindCanvas ()
  ; Wurzel-Leinwand von UI_HUD (keine Variable; Eltern des Fadenkreuzes)
  (bind c (Utilities|Casting|CastToCanvasPanel :Object (Widget|GetParent :self ${UIHUD("CrosshairImage")}))
    (:then
      (Variables|Default|SetHudCanvas c))
    (:CastFailed)))`);
  await writeFn(WBP, "AshBuild", `(fn AshBuild ()
  ; Umbau der geerbten ESRPG-Bauteile nach CreateHUD (BP_AshHUD): 1) Fenster-Anordnung (Probe aus Task 2, Task 4 ersetzt sie),
  ; 2) HUD „Hexer-Grundriss“ (Task 3, AshBuildHud), 3) Stil, 4) Tasten und Fenster-Wächter (Task 2; Fokus siehe 0008)
  (Development|PrintString :InString "Ash: HUD-Gerüst" :bPrintToScreen false :bPrintToLog true)
  (bind inv (Slot|SlotasCanvasSlot :Widget ${UIHUD("InventoryContainer")}))
  ${PLACE("inv", "0.0", "0.0", "0.0", "0.0", "58.0", "128.0", "576.0", "820.0")}
  (bind chr (Slot|SlotasCanvasSlot :Widget ${UIHUD("CharacterInformation")}))
  ${PLACE("chr", "0.5", "0.0", "0.0", "0.0", "-192.0", "128.0", "690.0", "820.0")}
  (CallFunction|AshBuildHud)
  (CallFunction|AshStyleHUD)
  (CallFunction|AshStyleWindows)
  (Variables|Interaction|SetIsFocusable true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "WatchWindows" :Time 0.1 :bLooping true))`);
  await writeFn(WBP, "AshBuildHud", `(fn AshBuildHud ()
  ; Interface Task 3, HUD „Hexer-Grundriss“ (Werte: HUD-Tabelle Brief Task 3, HUD-Vorgabe §1): ESRPG-Teile aus bzw. an ihre Plätze,
  ; Ash-Widgets in die Wurzel-Leinwand von UI_HUD, Schnellleiste 9 + Lichtplatz, Tasten 7–9 und F, Dichte aus den Einstellungen
  ; dieses Rechners, Zeitgeber (AshHud)
  (CallFunction|FindCanvas)
  (bind pc (Widget|GetOwningPlayer))
  (bind canvas ${HV("HudCanvas")})
  (Variables|Default|SetPrevSlot -1)
  ; aus: alle ESRPG-Balken, Minikarte, Fadenkreuz, Auswahl-Text (Tasten zeigt WBP_AshKeyHints), Versions-Banner (Border_0)
  ${VIS(UIHUD("Minimap"), "Collapsed")}
  ${VIS(UIHUD("CharacterStateBar"), "Collapsed")}
  ${VIS(UIHUD("SelectedItemLabel"), "Collapsed")}
  ${VIS(UIHUD("CrosshairImage"), "Hidden")}
  (for w (Widget|Panel|GetAllChildren :self canvas)
    (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName :Object w) "Border_0")
      ${VIS("w", "Collapsed")}))
  ; ESRPG-Hinweis bleibt die Quelle (unsichtbar), gezeigt wird er von WBP_AshHint
  (Widget|SetRenderOpacity :self ${UIHUD("InteractionTextLabel")} :InOpacity 0.0)
  (Widget|SetText(Text) :self ${UIHUD("InteractionTextLabel")} :InText ${TXT('""')})
  ; ESRPG-Teile an ihre Plätze
  ${ESRPG_PLACE.map((p, i) => `(bind e${i} (Slot|SlotasCanvasSlot :Widget ${UIHUD(p[0])}))
  ${PL(`e${i}`, p)}`).join("\n  ")}
  ; Ash-Widgets
  ${ASH_PLACE.map((p, i) => `(bind w${i} (UserInterface|CreateWidget :Class "${CLS(p[0])}" :OwningPlayer pc))
  (Variables|Default|Set${p[0].replace(/_/g, "")} w${i})
  (bind c${i} (CanvasPanel|AddChildtoCanvas :self canvas :Content w${i}))
  ${PL(`c${i}`, p)}`).join("\n  ")}
  (bind mana (UserInterface|CreateWidget :Class "${CLS("WBP_AshManaFrame")}" :OwningPlayer pc))
  (Variables|Default|SetWBPAshManaFrame mana)
  (bind cm (CanvasPanel|AddChildtoCanvas :self canvas :Content mana))
  (Layout|CanvasSlot|SetAnchors :self cm :InAnchors (Utilities|Struct|MakeAnchors :Minimum ${V2("0.0", "0.0")} :Maximum ${V2("1.0", "1.0")}))
  (Layout|CanvasSlot|SetOffsets :self cm :InOffset (Utilities|Struct|MakeMargin 0.0 0.0 0.0 0.0))
  (CallFunction|ArrangeHotbar)
  ; Tasten 7–9 und F (Lichtplatz) über Actions aus Ash/Config/DefaultInput.ini (Rückrufe OnHotbar7/8/9, OnLight)
  ${["Hotbar7", "Hotbar8", "Hotbar9", "AshLight"].map(a => `(Input|ListenforInputAction :ActionName "${a}" :EventType "IE_Pressed" :bConsume false :Callback (EventDispatchers|CreateEvent))`).join("\n  ")}
  ; Dichte aus BP_AshSettingsSave (Standard Voll), dann Zeitgeber und Sichtbarkeiten
  (bind density (Class|BFLAshSettings|GetHudDensity))
  (Variables|Default|SetDensity density)
  (CallFunction|AshHud :On true))`);
  // Rückrufe der ListenForInputAction-Knoten (CreateEvent) an die Funktionen binden
  {
    const graph = { refPath: `${WBP}:AshBuildHud` };
    const want = { Hotbar7: "OnHotbar7", Hotbar8: "OnHotbar8", Hotbar9: "OnHotbar9", AshLight: "OnLight" };
    let bound = 0;
    const infos = [];
    for (const n of await call("find_nodes", { graph, title: "" })) infos.push((await call("get_node_infos", { nodes: [n] }))[0]);
    // die DSL legt die CreateEvent-Knoten an, verbindet sie aber nicht mit dem Callback-Eingang -> hier von Hand
    const free = infos.filter(i => /CreateDelegate/.test(i.node.refPath));
    for (const ni of infos.filter(i => /ListenForInputAction/i.test(i.type_id))) {
      const action = ni.input_pins.find(p => p.name === "ActionName").value;
      const cbIndex = ni.input_pins.findIndex(p => p.name === "Callback");
      let delegateNode = ni.input_pins[cbIndex].connected_pins[0]?.node;
      if (!delegateNode) {
        const d = free.shift();
        const outIndex = d.output_pins.findIndex(p => /Delegate/i.test(p.name) || /Delegate/i.test(p.type_id));
        await call("connect_pins", { output_pin: { direction: "EGPD_Output", index_id: outIndex, node: d.node }, input_pin: { direction: "EGPD_Input", index_id: cbIndex, node: ni.node } });
        delegateNode = d.node;
      }
      await call("set_create_event_function", { node: delegateNode, function_name: want[action] });
      console.log(`${TAG} Taste ${action} -> ${want[action]}`);
      bound++;
    }
    if (bound !== 4) throw new Error(`${TAG}: ${bound} von 4 Tasten-Rückrufen gebunden`);
  }
  await writeFn(WBP, "AshHud", `(fn AshHud (On)
  ; Ash-HUD an/aus (Bildraten-Vergleich der Prüfung, Konsole „ke * AshHud 0/1“; eine echte Konsolenvariable „Ash.HUD“ kann ein
  ; reines Blueprint-Projekt nicht anlegen): aus = Zeitgeber stehen, alle Ash-Widgets Collapsed; an = Zeitgeber und Dichte
  (Variables|Default|SetAshHudOn On)
  (if On
    ${TIMERS.map(([f, t]) => `(Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "${f}" :Time ${t} :bLooping true)`).join("\n    ")}
    ${ALWAYS_PARTS.map(n => VIS(A(n), "HitTestInvisible")).join("\n    ")}
    (CallFunction|ApplyDensity :NewDensity ${HV("Density")})
    (else
      ${TIMERS.map(([f]) => `(Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "${f}")`).join("\n      ")}
      ${ASHW.map(n => VIS(A(n), "Collapsed")).join("\n      ")})))`);
  await writeFn(WBP, "ApplyDensity", `(fn ApplyDensity (NewDensity)
  ; HUD-Dichte (BP_AshSettingsSave.AshHudDensity, schreibt hier nichts): Voll alles; Schlank ohne Meldung, zweite Quest,
  ; Platznamen, angeheftetes Rezept, inaktive Schnellplätze, Statuskreise nur bei Änderung/kritisch; Aus nur Zielpunkt,
  ; Hinweis, Gegner. Sichtbarkeit der Widgets selbst; ihre innere Logik schaltet nur ihre Inhalte
  (Variables|Default|SetDensity NewDensity)
  (bind voll ${IS_DENS("NewDensity", "Voll")})
  (bind aus ${IS_DENS("NewDensity", "Aus")})
  (if ${HV("AshHudOn")}
    ${HUD_PARTS.map(n => VIS(A(n), `(select aus "Collapsed" "HitTestInvisible")`)).join("\n    ")}
    ${VIS(A("WBP_AshPinnedRecipe"), `(select voll "HitTestInvisible" "Collapsed")`)}
    (Class|WBPAshStatusRings|SetSlim :self ${A("WBP_AshStatusRings")} :Slim ${IS_DENS("NewDensity", "Schlank")})
    (for n (Class|WBPAshHotbarLabels|GetNames :self ${A("WBP_AshHotbarLabels")})
      ${VIS("n", `(select voll "HitTestInvisible" "Collapsed")`)}))
  ${["ActiveStatusEffectsBox", "PickedItemsBox", "HotBar"].map(n => VIS(UIHUD(n), `(select aus "Collapsed" "SelfHitTestInvisible")`)).join("\n  ")}
  ${VIS(UIHUD("EventMessagesBox"), `(select voll "SelfHitTestInvisible" "Collapsed")`)}
  (bind questRoot (Class|BFLAshUI|FindRoot :Widget (Class|UIActiveQuests|GetTitleTextBox :self ${UIHUD("ActiveQuests")})))
  ${VIS("questRoot", `(select aus "Collapsed" "SelfHitTestInvisible")`)}
  (for pill (Widget|GetAllWidgetsOfClass :WidgetClass "${SURV_C}" :TopLevelOnly true)
    ${VIS("pill", `(select aus "Collapsed" "SelfHitTestInvisible")`)})
  (CallFunction|AshAfterQuests)
  (CallFunction|AshAfterHotbarSelected))`);
  await writeFn(WBP, "SetCinematic", `(fn SetCinematic (On)
  ; alles außer dem Zielpunkt aus (Schlafblende, später Vision) bzw. wieder an – über die Deckkraft, damit Dichte (Sichtbarkeit)
  ; und ESRPG-Bindungen unberührt bleiben; nur HUD-Teile, keine Fenster
  (Variables|Default|SetCinematic On)
  (bind o (select On 0.0 1.0))
  ${[...ASHW.filter(n => n !== "WBP_AshReticle").map(A), ...["ActiveStatusEffectsBox", "EventMessagesBox", "PickedItemsBox", "HotBar", "ActiveQuests", "DurabilityBar", "GrowthBar"].map(UIHUD)]
    .map(w => `(Widget|SetRenderOpacity :self ${w} :InOpacity o)`).join("\n  ")}
  (for pill (Widget|GetAllWidgetsOfClass :WidgetClass "${SURV_C}" :TopLevelOnly true)
    (Widget|SetRenderOpacity :self pill :InOpacity o)))`);
  await writeFn(WBP, "HudTick", `(fn HudTick ()
  ; alle 0,1 s: Leben/Ausdauer/Luft, Statuskreise, ESRPG-Tick-Arbeit, Interaktions-Hinweis (ohne Ziel leer: ESRPG leert ihn nicht),
  ; Schlafblende -> SetCinematic
  (Class|WBPAshVitals|Refresh :self ${A("WBP_AshVitals")})
  (Class|WBPAshStatusRings|Refresh :self ${A("WBP_AshStatusRings")})
  ; was ESRPG UI_HUD im Tick macht (Interaktionstext, Haltbarkeit, Wachstum): das Kind WBP_AshHUD tickt nicht (gemessen 07.10.:
  ; Tick-Ereignis nur im Eltern-Graph, der Text blieb leer) – darum hier im 0,1-s-Takt
  (Other|UpdateInteractrionText)
  (Other|UpdateDurabilityBar)
  (Other|UpdateGrowthBar)
  (bind label ${UIHUD("InteractionTextLabel")})
  (if (not ${VALID("(Variables|State|GetTargetActor)")})
    (Widget|SetText(Text) :self label :InText ${TXT('""')}))
  (Class|WBPAshHint|ShowFrom :self ${A("WBP_AshHint")} :Source label)
  (CallFunction|SyncSleepFade))`);
  await writeFn(WBP, "SyncSleepFade", `(fn SyncSleepFade ()
  ; Schlafblende (WBP_AshSleepFade, legt WBP_AshSurvivalInfo an): nur an den Flanken der Blende (FadeOn kippt) SetCinematic –
  ; ein SetCinematic von anderer Stelle (Vision Paket 10, Tod) bleibt stehen, solange die Blende sich nicht ändert
  (if (not ${VALID(HV("SleepFade"))})
    (for f (Widget|GetAllWidgetsOfClass :WidgetClass "${FADE_C}" :TopLevelOnly true)
      (Variables|Default|SetSleepFade f)))
  (if ${VALID(HV("SleepFade"))}
    (bind on (> (Widget|GetRenderOpacity :self ${HV("SleepFade")}) 0.01))
    (if (xor on ${HV("FadeOn")})
      (Variables|Default|SetFadeOn on)
      (CallFunction|SetCinematic :On on))))`);
  await writeFn(WBP, "CompassTick", `(fn CompassTick ()
  ; alle 0,05 s: Kompass (nicht bei Dichte „Aus“)
  (if (not ${IS_DENS(HV("Density"), "Aus")})
    (Class|WBPAshCompass|Refresh :self ${A("WBP_AshCompass")})))`);
  // ACHTUNG: fix_hotbar_namen.mjs ersetzt hier den Refresh der Namen durch AshAktiverName (S7even 02.11. „werden noch alle namen angezeigt“): nach einem Lauf hier wiederholen, sonst stehen wieder alle Namen da
  await writeFn(WBP, "SlowTick", `(fn SlowTick ()
  ; alle 0,5 s: Gruppe, Tasten, angeheftetes Rezept (direkt unter dem Quest-Block), Platznamen, Schlafhinweis, Mana-Rahmen
  (Class|WBPAshParty|Refresh :self ${A("WBP_AshParty")})
  (Class|WBPAshKeyHints|Refresh :self ${A("WBP_AshKeyHints")})
  (Class|WBPAshPinnedRecipe|Refresh :self ${A("WBP_AshPinnedRecipe")})
  (bind quests ${UIHUD("ActiveQuests")})
  (bind (qw qh) (Math|Vector2D|BreakVector2D (Widget|GetDesiredSize :self quests)))
  (bind height (select (Widget|IsVisible :self quests) qh 0.0))
  (Layout|CanvasSlot|SetSize :self (Slot|SlotasCanvasSlot :Widget quests) :InSize ${V2("499.0", "height")})
  (Layout|CanvasSlot|SetPosition :self (Slot|SlotasCanvasSlot :Widget ${A("WBP_AshPinnedRecipe")}) :InPosition ${V2("-42.0", "(+ 173.0 height)")})
  (Class|WBPAshHotbarLabels|Refresh :self ${A("WBP_AshHotbarLabels")} :Bar ${UIHUD("HotBar")})
  (Class|WBPAshSleepHint|Refresh :self ${A("WBP_AshSleepHint")})
  (Class|WBPAshManaFrame|Refresh :self ${A("WBP_AshManaFrame")}))`);
  await writeFn(WBP, "AshStyleHUD", `(fn AshStyleHUD ()
  ; HUD-Teile in Ash-Optik: Schnellleiste (Task 2), Zustände, Meldung, Quest, Log, Hinweis-Quelle, Chat, Haltbarkeit (Task 3)
  ${["HotBar", "ActiveStatusEffectsBox", "EventMessagesBox", "ActiveQuests", "PickedItemsBox", "InteractionTextLabel", "Chat", "DurabilityBar", "GrowthBar"]
    .map(n => `(CallFunction|Restyle :Root ${UIHUD(n)} :Scope "${SCOPE_HUD}")`).join("\n  ")}
  (CallFunction|AshStyleParts))`);
  await writeFn(WBP, "AshStyleParts", `(fn AshStyleParts ()
  ; Teile mit eigener Optik über den Grundstil hinaus
  (CallFunction|AshAfterStatusEffect)
  (CallFunction|AshAfterQuests)
  (CallFunction|AshAfterHotbarSelected))`);
  await writeFn(WBP, "AshAfterContainers", `(fn AshAfterContainers ()
  ; nach InitPlayerContainers (BP_AshHUD): ESRPG hat die Fächer von Inventar und Schnellleiste neu angelegt -> Stil und
  ; Anordnung der Schnellleiste neu
  (Utilities|Array|Clear (Variables|Default|GetSeen))
  (Utilities|Array|Clear (Variables|Default|GetSeenWindow))
  (CallFunction|AshStyleHUD)
  (CallFunction|AshStyleWindows)
  (CallFunction|ArrangeHotbar))`);
  await ensureFn(WBP, "FlattenHotbarFrame");
  await writeFn(WBP, "FlattenHotbarFrame", `(fn FlattenHotbarFrame ()
  ; Rahmen von UI_Hotbar (Border_0, durchsichtig) ohne Innenabstand: die Leiste ist genau 891 × 81
  (bind root (Class|BFLAshUI|FindRoot :Widget (Class|UIHotbar|GetItemSlotsBox :self ${UIHUD("HotBar")})))
  (bind border (Utilities|Casting|CastToBorder :Object root)
    (:then
      (Class|Border|SetPadding :self border :Padding (Utilities|Struct|MakeMargin 0.0 0.0 0.0 0.0)))
    (:CastFailed)))`);
  await writeFn(WBP, "ArrangeHotbar", `(fn ArrangeHotbar ()
  ; Schnellleiste 9 + 1 (S7even 07.10.): eine Reihe, Plätze 81 × 81, der 10. Platz (Lichtplatz, Taste F) eine Platzbreite
  ; rechts abgesetzt (Abstand links 81 px); Container-Größe 10 am BP_AshPlayerCharacter (setup_hud.py)
  (bind box (Class|UIHotbar|GetItemSlotsBox :self ${UIHUD("HotBar")}))
  (Class|UIItemSlotsBox|SetSlotsPerRow :self box :SlotsPerRow 10)
  (CallFunction|FlattenHotbarFrame)
  (bind slots (Class|UIItemSlotsBox|GetItemSlots :self box))
  (for i (range (Utilities|Array|Length slots))
    (bind s (Utilities|Array|Get(acopy) slots i))
    (bind cell (Slot|SlotasGridSlot :Widget s))
    (Layout|GridSlot|SetRow :self cell :InRow 0)
    (Layout|GridSlot|SetColumn :self cell :InColumn i)
    (Class|GridSlot|SetPadding :self cell :Padding (Utilities|Struct|MakeMargin (select (== i 9) 81.0 0.0) 0.0 0.0 0.0))
    (bind root (Class|BFLAshUI|FindRoot :Widget (Class|UIItemSlot|GetButtonItem :self s)))
    (bind size (Utilities|Casting|CastToSizeBox :Object root)
      (:then
        (Layout|SizeBox|SetWidthOverride :self size :InWidthOverride 81.0)
        (Layout|SizeBox|SetHeightOverride :self size :InHeightOverride 81.0))
      (:CastFailed)))
  (CallFunction|AshAfterHotbarSelected))`);
  await writeFn(WBP, "AshAfterHotbarSelected", `(fn AshAfterHotbarSelected ()
  ; nach ESRPG HotbarSlotSelected: aktiver Platz Goldrahmen, die anderen ohne Rahmen; Schlank: inaktive Plätze unsichtbar
  ; (RenderOpacity 0, Klick/Ziehen bleibt)
  (bind slim ${IS_DENS(HV("Density"), "Schlank")})
  (for s ${SLOTS}
    (bind sel (Class|UIItemSlot|GetIsSelected :self s))
    (bind frame (Class|UIItemSlot|GetFrame :self s))
    ${SETBRUSH("frame", "GoldFrame")}
    (Widget|SetRenderOpacity :self frame :InOpacity (select sel 1.0 0.0))
    (Widget|SetRenderOpacity :self s :InOpacity (select (and slim (not sel)) 0.0 1.0))))`);
  await writeFn(WBP, "AshAfterStatusEffect", `(fn AshAfterStatusEffect ()
  ; Zustände rechts neben den Statuskreisen: runde Symbole Ø 31 (Ring-Pinsel), Symbol weiß, ohne Zeit/Stapelzahl
  (CallFunction|Restyle :Root ${UIHUD("ActiveStatusEffectsBox")} :Scope "${SCOPE_HUD}")
  (for w (Widget|Panel|GetAllChildren :self ${UIHUD("ActiveStatusEffectsBox")})
    (bind e (Utilities|Casting|CastToUI_StatusEffect :Object w)
      (:then
        (bind box (Class|UIStatusEffect|GetBlueprintSizeBox :self e))
        (Layout|SizeBox|SetWidthOverride :self box :InWidthOverride 31.0)
        (Layout|SizeBox|SetHeightOverride :self box :InHeightOverride 31.0)
        (bind back (Class|UIStatusEffect|GetBackground :self e))
        (bind icon (Class|UIStatusEffect|GetIcon :self e))
        ${SETBRUSH("back", "Ring")}
        (Class|Image|SetColorandOpacity :self icon :ColorAndOpacity (Math|Color|LinearColorWhite))
        (for c (Widget|Panel|GetAllChildren :self (Widget|GetParent :self icon))
          (if (and (Utilities|Operators|NotEqual(!=) c icon) (Utilities|Operators|NotEqual(!=) c back))
            ${VIS("c", "Collapsed")})))
      (:CastFailed))))`);
  await writeFn(WBP, "AshAfterQuests", `(fn AshAfterQuests ()
  ; Quest-Block rechts oben: Titel Gold Oswald 22 in Versalien, Ziel 18 weiß, rechtsbündig; zweite Quest blass (0,65), nur „Voll“;
  ; ESRPG-Überschrift aus
  ${STYLE}
  (bind quests ${UIHUD("ActiveQuests")})
  ${VIS("(Class|UIActiveQuests|GetTitleTextBox :self quests)", "Collapsed")}
  (bind list (Class|UIActiveQuests|GetActiveQuestsBox :self quests))
  (bind voll ${IS_DENS(HV("Density"), "Voll")})
  (for i (range (Widget|Panel|GetChildrenCount :self list))
    (bind q (Utilities|Casting|CastToUI_ActiveQuest :Object (Widget|Panel|GetChildAt :self list :Index i))
      (:then
        (bind title (Class|UIActiveQuest|GetQuestNameLabel :self q))
        (bind goal (Class|UIActiveQuest|GetQuestProgressLabel :self q))
        ${STYLE_TEXT("title", "Titel", "22.0", "sGold")}
        (Widget|SetText(Text) :self title :InText (Utilities|Text|TexttoUpper (Widget|GetText(Text) :self title)))
        ${STYLE_TEXT("goal", "Fliess", "18.0", "sText")}
        (Class|TextLayoutWidget|SetJustification :self title :Justification "Right")
        (Class|TextLayoutWidget|SetJustification :self goal :Justification "Right")
        (Widget|SetRenderOpacity :self q :InOpacity (select (> i 0) 0.65 1.0))
        ${VIS("q", `(select (or voll (== i 0)) "SelfHitTestInvisible" "Collapsed")`)})
      (:CastFailed))))`);
  await writeFn(WBP, "AshAfterEventMessage", `(fn AshAfterEventMessage (Text TextColor)
  ; nach ESRPG AddEventMessage: Meldungen mit „+“ am Anfang (Berufs-Erfahrung aus AC_AshProfessions) gehören ins Log und
  ; verlassen die Meldungsliste; alle anderen bekommen die Meldungs-Optik (Source Sans 23 px, kursiv)
  (bind box ${UIHUD("EventMessagesBox")})
  (if (Utilities|String|StartsWith :SourceString ${STR("Text")} :InPrefix "+")
    (CallFunction|AddLogLine :Icon ${ICON("Haken")} :Line Text)
    (bind m (Utilities|Casting|CastToUI_EventMessage :Object (Widget|Panel|GetChildAt :self box :Index 0))
      (:then
        (Utilities|Array|RemoveItem :TargetArray (Variables|State|GetEventMessages) :Item m)
        (Widget|RemovefromParent :self m))
      (:CastFailed))
    (else
      (CallFunction|Restyle :Root box :Scope "${SCOPE_HUD}")
      (bind msg (Utilities|Casting|CastToUI_EventMessage :Object (Widget|Panel|GetChildAt :self box :Index 0))
        (:then
          (bind label (Class|UIEventMessage|GetTextLabel :self msg))
          (bind (fobj fmat foutline typeface size spacing skew mono stencil monoWidth) (Utilities|Struct|BreakSlateFontInfo (Class|BFLAshUI|GetFont :Role "${ROLE.Fliess}" :SizePx 23.0)))
          (Class|Text|SetFont :self label :Font (SlateFont|MakeSlateFontInfo :FontObject fobj :TypefaceFontName typeface :Size size :SkewAmount 0.2)))
        (:CastFailed)))))`);
  await writeFn(WBP, "AshItemPicked", `(fn AshItemPicked (Item)
  ; statt ESRPG OnItemPicked (UI_Item rechts unten): Log-Zeile „+ 3× Stein“ mit Symbol unten links
  (bind (handle amount charges dur decay) (Utilities|Struct|BreakSTRItem Item))
  (bind datas (ItemsLibrary|Utility|MakeItems|MakeItemsDatafromItem :Item Item))
  (if (> (Utilities|Array|Length datas) 0)
    (bind d (Utilities|Array|Get(acopy) datas 0))
    (CallFunction|AddLogLine :Icon (ItemsLibrary|Property|GetItemIcon d) :Line ${TXT(FMT("log_picked", "(Utilities|String|ToString(Integer) amount)", STR("(ItemsLibrary|Property|GetItemName d)")))})))`);
  await writeFn(WBP, "AddLogLine", `(fn AddLogLine (Icon Line)
  ; Log unten links (PickedItemsBox): bis 3 Zeilen, neueste unten, jede blendet nach 6 s aus (WBP_AshLogLine)
  (bind line (UserInterface|CreateWidget :Class "${CLS("WBP_AshLogLine")}" :OwningPlayer (Widget|GetOwningPlayer)))
  (bind box ${UIHUD("PickedItemsBox")})
  (Widget|Panel|AddChild :self box :Content line)
  (Class|WBPAshLogLine|Setup :self line :Icon Icon :Line Line)
  (if (> (Widget|Panel|GetChildrenCount :self box) 3)
    (Widget|Panel|RemoveChildAt :self box :Index 0)))`);
  // ACHTUNG: fix_hotbar_namen.mjs hängt hier AshAktiverName an: nach einem Lauf hier wiederholen
  await writeFn(WBP, "AshAfterSelectedItem", `(fn AshAfterSelectedItem (ItemTransfer)
  ; nach ESRPG UpdateSelectedItem: Werkzeugkasten zeigt das gehaltene Werkzeug / die gehaltene Waffe
  (Class|WBPAshToolBox|SetItem :self ${A("WBP_AshToolBox")} :ItemTransfer ItemTransfer))`);
  await writeFn(WBP, "SelectedSlot", `(fn SelectedSlot ()
  ; Nummer des aktiven Schnellplatzes (0–9), -1 ohne Auswahl
  (bind s (Variables|State|GetSelectedHotbarSlot))
  (if ${VALID("s")}
    (return (Class|UIItemSlot|GetSlotNumber :self s))
    (else
      (return -1))))`);
  await writeFn(WBP, "SelectHotbar", `(fn SelectHotbar (Index)
  ; Platzwechsel wie ESRPG Hotbar1–6 (BP_PlayerManagerComponent.TryToSelectHotbarSlot, Server-RPC), nur ohne Fenster und Chat
  (if (and (Utilities|Enum|Equal(Enum) (Variables|Default|GetOpenWindow) ${NONE_WINDOW}) (not (Variables|State|GetChatIsOpen)))
    (bind pc (Utilities|Casting|CastToBP_PlayerController :Object (Widget|GetOwningPlayer))
      (:then
        (Class|BPPlayerManagerComponent|TrytoSelectHotbarSlot(Server) :self (Class|BPPlayerController|GetManagerComponent :self pc) :TargetSlot Index))
      (:CastFailed))))`);
  for (const [fn, idx, what] of [["OnHotbar7", 6, "7"], ["OnHotbar8", 7, "8"], ["OnHotbar9", 8, "9"]])
    await writeFn(WBP, fn, `(fn ${fn} ()
  ; Taste ${what} (Action Hotbar${what})
  (CallFunction|SelectHotbar :Index ${idx}))`);
  await writeFn(WBP, "OnLight", `(fn OnLight ()
  ; Taste F (Action AshLight): Licht in die Hand (Lichtplatz = Platz 10), zweiter Druck zurück zum vorher aktiven Platz
  ; (ohne vorherigen Platz wählt ESRPG den Lichtplatz ab)
  (bind cur (CallFunction|SelectedSlot))
  (if (== cur 9)
    (CallFunction|SelectHotbar :Index (select (>= ${HV("PrevSlot")} 0) ${HV("PrevSlot")} 9))
    (else
      (Variables|Default|SetPrevSlot cur)
      (CallFunction|SelectHotbar :Index 9))))`);
  const DENS_OF = i => `(Utilities|Enum|BytetoEnumE_AshHudDensity (Math|Conversions|ToByte(Integer) ${i}))`;
  await writeFn(WBP, "AshSetDensity", `(fn AshSetDensity (Index)
  ; Konsole/Prüfung (ke * AshSetDensity 0|1|2 = Voll/Schlank/Aus): Einstellung schreiben und anwenden (BFL_AshSettings.SetHudDensity)
  (Class|BFLAshSettings|SetHudDensity :Density ${DENS_OF("Index")}))`);
  await writeFn(WBP, "AshPreviewDensity", `(fn AshPreviewDensity (Index)
  ; Konsole/Prüfung: Dichte nur anwenden, Einstellung bleibt (z. B. „Aus“ zum Ausprobieren)
  (CallFunction|ApplyDensity :NewDensity ${DENS_OF("Index")}))`);
  await writeFn(WBP, "AshTestPickup", `(fn AshTestPickup (ID Amount)
  ; nur Prüfung: wie ESRPG nach dem Aufheben (OnItemPicked mit einem STR_Item; Python kann keine BP-Struktur bauen)
  (Other|OnItemPicked :self self :Item (Utilities|Struct|MakeSTRItem (ItemsLibrary|Utility|Transformations|ItemIDToHandle ID) Amount 0 0.0 0.0)))`);
  await writeFn(WBP, "AshTestXP", `(fn AshTestXP ()
  ; nur Prüfung: Berufs-Erfahrung über einen Zeitgeber (aus Python gerufene Abläufe mit RPCs kommen sonst nicht an)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshTestXPNow" :Time 0.05 :bLooping false))`);
  await writeFn(WBP, "AshTestXPNow", `(fn AshTestXPNow ()
  ; +2 Erfahrung Holz für die eigene Figur (AC_AshProfessions.AddProfessionXP, wirkt nur auf dem Server/Host)
  (bind prof (Actor|GetComponentbyClass :self (Player|GetOwningPlayerPawn) :ComponentClass "/Game/Ash/Systems/Crafting/AC_AshProfessions.AC_AshProfessions_C"))
  (if ${VALID("prof")}
    (Class|ACAshProfessions|AddProfessionXP :self prof :Profession "Holz" :Amount 2.0)))`);
  await compile(WBP);
}

// ---------- 5) Zeit/Wetter-Pille (WBP_AshSurvivalInfo) ----------
if (step("survival")) {
  await ensureVar(SURV, "Styled", "bool");
  const E = n => WV("WBP_AshSurvivalInfo", n);
  const WEATHER = ["Klar", "Wolken", "Regen", "Nebel", "Schnee"];
  await writeFn(SURV, "UpdateInfo", `(fn UpdateInfo (Clock Temperature Fatigue)
  ; Interface Task 3: Zeit/Wetter-Pille rechts oben „19:40 · Regen“ + Wettersymbol im Kreis (Tag nur im Tagebuch). Temperatur und
  ; Müdigkeit zeigen die Statuskreise; TempText/FatigueText bleiben als Variablen (Collapsed), damit add_paket6.mjs und
  ; add_sleep_fade.mjs weiter laufen (danach add_hud.mjs). Aufruf: AC_AshTemperature.PushHud mit „Tag 1, 8:03 – klar“.
  (if (not ${HV("Styled")})
    ${STYLE}
    (Variables|Default|SetStyled true)
    (Appearance|SetBrush :self ${E("Pill")} :InBrush ${BRUSH("Box")})
    ${STYLE_TEXT(E("ClockText"), "Titel", "19.0", "sText")}
    ${SETBRUSH(E("WeatherRing"), "Ring")})
  (bind comma (Utilities|String|FindSubstring :SearchIn Clock :Substring ", "))
  (bind rest (select (>= comma 0) (Utilities|String|RightChop :SourceString Clock :Count (+ comma 2)) Clock))
  (Widget|SetText(Text) :self ${E("ClockText")} :InText ${TXT(`(Utilities|String|Replace :SourceString rest :From " – " :To " · ")`)})
  (bind kind (select (Utilities|String|Contains :SearchIn rest :Substring "Schnee") 4 (select (Utilities|String|Contains :SearchIn rest :Substring "Nebel") 3
    (select (Utilities|String|Contains :SearchIn rest :Substring "egen") 2 (select (Utilities|String|Contains :SearchIn rest :Substring "wölkt") 1 0)))))
  (switch int kind
    ${WEATHER.map((w, i) => `(:${i}
      ${SETTEX(E("WeatherIcon"), ICON(`Wetter_${w}`))})`).join("\n    ")}))`);
  await compile(SURV);
}

// ---------- 6) Einstellungen, Ash-Komponenten, Spielstand ----------
if (step("misc")) {
  const SLOT = "AshSettings";
  await writeFn(BFLS, "GetHudDensity", `(fn GetHudDensity ()
  ; HUD-Dichte dieses Rechners (Slot „${SLOT}“, Standard Voll)
  (bind settings (CallFunction|LoadSettings))
  (return (Class|BPAshSettingsSave|GetAshHudDensity :self settings)))`);
  await writeFn(BFLS, "SetHudDensity", `(fn SetHudDensity (Density)
  ; Einstellung „Anzeige“ (Task 6): merken und sofort auf das HUD des lokalen Spielers anwenden
  (bind settings (CallFunction|LoadSettings))
  (Class|BPAshSettingsSave|SetAshHudDensity :self settings :AshHudDensity Density)
  (SaveGame|SaveGametoSlot :SaveGameObject settings :SlotName "${SLOT}" :UserIndex 0)
  (CallFunction|ApplyHudDensity :Density Density))`);
  await writeFn(BFLS, "ApplyHudDensity", `(fn ApplyHudDensity (Density)
  ; Dichte am HUD des lokalen Spielers (WBP_AshHUD.ApplyDensity), ohne zu speichern; fehlt das HUD noch, liest AshBuild die
  ; Einstellung selbst
  (bind hud (Utilities|Casting|CastToBP_HUD_Game :Object (HUD|GetHUD :self (Game|GetPlayerController 0)))
    (:then
      (bind widget (Utilities|Casting|CastToWBP_AshHUD :Object (Class|BPHUDGame|GetHUD :self hud))
        (:then
          (Class|WBPAshHUD|ApplyDensity :self widget :NewDensity Density))
        (:CastFailed)))
    (:CastFailed)))`);
  await compile(BFLS);
  const GS = "/Game/Ash/Core/BP_AshGameState.BP_AshGameState";
  await writeFn(GS, "ApplyLocalSettings", `(fn ApplyLocalSettings ()
  ; jeder Rechner beim Start: Lumen (Grafik) und HUD-Dichte aus BP_AshSettingsSave
  (Class|BFLAshSettings|ApplySavedSettings)
  (bind density (Class|BFLAshSettings|GetHudDensity))
  (Class|BFLAshSettings|ApplyHudDensity :Density density))`);
  await compile(GS);
  const TEMP = "/Game/Ash/Systems/Survival/AC_AshTemperature.AC_AshTemperature";
  await writeFn(TEMP, "GetWarmth01", `(fn GetWarmth01 ()
  ; Temperatur-Kreis (Interface Task 3): 1,0 im Wohlfühlband (ab ColdBelow), linear auf 0 bei der Erfrier-Schwelle (FreezingBelow)
  (return ${CLAMP01(`(/ (- (Variables|Default|GetBodyTemperature) (Variables|Ash|Tuning|GetFreezingBelow)) (Math|Float|Max(Float) (- (Variables|Ash|Tuning|GetColdBelow) (Variables|Ash|Tuning|GetFreezingBelow)) 1.0))`)}))`);
  await compile(TEMP);
  const PROF = "/Game/Ash/Systems/Crafting/AC_AshProfessions.AC_AshProfessions";
  await writeFn(PROF, "AddProfessionXP", `(fn AddProfessionXP (Profession Amount)
  ; Erfahrung im Beruf (Server). Interface Task 3: dazu eine Log-Zeile „+2 Erfahrung Holz“ beim Besitzer über die ESRPG-Meldung
  ; (AddEventMessage(Client); WBP_AshHUD leitet Meldungen mit „+“ ins Log)
  (bind names (Variables|Ash|Tuning|GetProfessionNames))
  (bind index (Utilities|Array|FindItem names Profession))
  (if (and (>= index 0) (Networking|HasAuthority (Components|GetOwner)))
    (bind xp (CallFunction|GetProfessionXP :Index index))
    (CallFunction|SetProfessionXP :Profession Profession :NewXP (+ xp Amount))
    (bind pawn (Utilities|Casting|CastToPawn :Object (Components|GetOwner))
      (:then
        (bind manager (Utilities|Casting|CastToBP_PlayerManagerComponent :Object (Actor|GetComponentbyClass :self (Pawn|GetController :self pawn) :ComponentClass "/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent.BP_PlayerManagerComponent_C"))
          (:then
            (Class|BPPlayerManagerComponent|AddEventMessage(Client) :self manager :Text ${TXT(FMT("log_xp", INT("Amount"), "(Utilities|String|ToString(Name) Profession)"))}
              :TextColor (Math|Color|LinearColorWhite)))
          (:CastFailed)))
      (:CastFailed))))`);
  await compile(PROF);
}

// ---------- 7) Overrides der UI_HUD-Funktionen: eigener Aufruf hinter dem Eltern-Aufruf ----------
if (step("hooks")) {
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const OUT = "EGPD_Output", IN = "EGPD_Input";
  const pin = (node, dir, pins, name) => {
    const i = pins.findIndex(p => p.name === name);
    if (i < 0) throw new Error(`${TAG}: Pin ${name} fehlt (${pins.map(p => p.name)})`);
    return { direction: dir, index_id: i, node };
  };
  // [Override, eigene Funktion, Eltern-Aufruf behalten?] – OnItemPicked ersetzt ESRPG ganz (Log statt UI_Item)
  const WCS = BPP("WBP_AshWorldCharacterState");
  for (const [override, fn, keepParent, bp = WBP] of [["AddStatusEffect", "AshAfterStatusEffect", true], ["AddEventMessage", "AshAfterEventMessage", true],
    ["OnItemPicked", "AshItemPicked", false], ["UpdateActiveQuests", "AshAfterQuests", true], ["UpdateSelectedItem", "AshAfterSelectedItem", true],
    ["HotbarSlotSelected", "AshAfterHotbarSelected", true], ["UpdateCharacterName", "AshName", true, WCS]]) {
    const graph = { refPath: `${bp}:${override}` };
    const nodes = await call("find_nodes", { graph, title: "" });
    const entry = nodes.find(n => /FunctionEntry/.test(n.refPath));
    const parent = nodes.find(n => /CallParentFunction/.test(n.refPath));
    if (nodes.some(n => /K2Node_CallFunction/.test(n.refPath))) { console.log(`${TAG} ${override} -> ${fn} schon verdrahtet`); continue; }
    let from = entry;
    if (parent && keepParent) from = parent;
    if (parent && !keepParent) await call("delete_node", { node: parent });
    const node = await call("create_node", { graph, type_id: `CallFunction|${fn}`, pos: { x: 700, y: 0 } });
    const fi = await info(from), ni = await info(node), ei = await info(entry);
    await call("connect_pins", { output_pin: pin(from, OUT, fi.output_pins, "then"), input_pin: pin(node, IN, ni.input_pins, "execute") });
    for (const p of ni.input_pins.filter(p => !["execute", "self"].includes(p.name)))
      await call("connect_pins", { output_pin: pin(entry, OUT, ei.output_pins, p.name), input_pin: pin(node, IN, ni.input_pins, p.name) });
    console.log(`${TAG} ${bp.split(".").pop()}.${override}: ${parent && keepParent ? "Eltern-Aufruf" : "Einstieg"} -> ${fn}`);
  }
  await compile(WBP);
  await compile(WCS);
}

console.log(`${TAG} fertig`);
writeFileSync("G:/Game/Ash/Saved/ash_hud_save.txt", [...SAVE].join(";"));
console.log(editorPy("exec(open('G:/Game/Tools/setup_hud.py', encoding='utf-8').read())", "save").trim().split(/\r?\n/).pop());
