// Interface Task 6 (Paket 13), Menüs – Hauptmenü, Figurwahl, Pause, Einstellungen, Koop, Slice-Ende, Ladebildschirm,
// Verbindungsfehler: Elemente der Menü-Widgets (UMG-Toolset) und ihre Logik (Blueprint-DSL des Unreal MCP).
// Weg A (Entscheidung 0008): WBP_AshMainMenu/WBP_AshPauseMenu/WBP_AshLoadingScreen sind Kinder der ESRPG-Widgets; die ESRPG-Teile
// werden zur Laufzeit ausgeblendet bzw. restyled, ESRPG-Logik (Fortsetzen, Laden, Sitzungen, Figur-Vorschau) bleibt und wird
// von den eigenen Menüeinträgen direkt aufgerufen.
// Ablauf (Editor offen, kein Play, Editor-Oberfläche Englisch):
//   Tools/setup_menus.py -> MSYS_NO_PATHCONV=1 node Tools/add_menus.mjs [Schritte] -> (ruft setup_menus.py zum Speichern)
//   Schritte (ohne Angabe alle): designer widgets menus loading core
// Mehrfach ausführbar: jede Funktion wird geleert und neu geschrieben, Elemente nur angelegt, wenn sie fehlen.
// Gehört Task 6 allein: /Game/Ash/UI/Menus/*, BP_AshGameInstance, BP_AshHUD_MainMenu; BP_AshGameState/BFL_AshSettings nur
// eigene neue Funktionen (SliceEndStart, AshTestSliceEnd, Get/SetAshValue, ApplyAshValues, TextScale) + ApplyLocalSettings.
import { execFileSync } from "node:child_process";
import { writeFileSync, readFileSync, mkdtempSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
const url = "http://127.0.0.1:8000/mcp";
const BT = "editor_toolset.toolsets.blueprint.BlueprintTools";
const UMG = "UMGToolSet.UMGToolSet";
const OT = "editor_toolset.toolsets.object.ObjectTools";
const PY = "G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe";
const TAG = "ASH-MENU";
const STEPS = process.argv.slice(2);
const step = s => !STEPS.length || STEPS.includes(s);
// FROM=<Widget> (Umgebung): im Schritt widgets erst ab diesem Widget schreiben (Entwicklung; ohne FROM alle)
let reached = !process.env.FROM;
const go = b => (reached ||= b === process.env.FROM);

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
const tmp = mkdtempSync(`${tmpdir()}/ash-menu-`);
function editorPy(code, name) {
  const f = `${tmp}/${name}.py`;
  writeFileSync(f, code);
  return execFileSync(PY, ["G:/Game/Tools/ue_remote.py", f, "--project", "Ash", "--timeout", "300"]).toString();
}
const SAVE = new Set();
const graphNames = async bp => (await call("list_graphs", { blueprint: { refPath: bp } })).map(g => g.refPath.split(":").pop());

// (switch name|int X (:A …) (:B …) (:Default …)) -> verschachtelte ifs (keine ;-Kommentare in den Fällen, der Zerleger kennt sie
// nicht; Fall HostPick = Welt eröffnen -> gleiche Figurwahl, „Ins Tal“ eröffnet dann die Welt): der DSL legt bei SwitchOnName/SwitchOnInt nur
// Case_0…-Ausgänge an und kennt die Fall-Namen nicht (gemessen 08.10.)
function balanced(code, i) {   // Ende der Klammer ab code[i] === "("
  let depth = 0, str = false;
  for (let j = i; j < code.length; j++) {
    const c = code[j];
    if (str) { if (c === "\\") j++; else if (c === '"') str = false; continue; }
    if (c === '"') str = true; else if (c === "(") depth++; else if (c === ")" && --depth === 0) return j;
  }
  throw new Error("Klammer offen");
}
function items(inner) {   // oberste Ausdrücke eines Listeninneren
  const out = []; let i = 0;
  while (i < inner.length) {
    if (/\s/.test(inner[i])) { i++; continue; }
    if (inner[i] === "(") { const e = balanced(inner, i); out.push(inner.slice(i, e + 1)); i = e + 1; continue; }
    if (inner[i] === '"') { let j = i + 1; while (inner[j] !== '"') { if (inner[j] === "\\") j++; j++; } out.push(inner.slice(i, j + 1)); i = j + 1; continue; }
    let j = i; while (j < inner.length && !/[\s()]/.test(inner[j])) j++; out.push(inner.slice(i, j)); i = j;
  }
  return out;
}
function desugar(code) {
  let k;
  while ((k = code.search(/\(switch (name|int) /)) >= 0) {
    const e = balanced(code, k);
    const parts = items(code.slice(k + 1, e));   // switch, kind, value, cases…
    const kind = parts[1], val = parts[2];
    const cases = parts.slice(3).map(c => { const inner = items(c.slice(1, -1)); return [inner[0].slice(1), inner.slice(1).join("\n      ")]; });
    const dflt = cases.find(([n]) => n === "Default");
    let out = dflt && dflt[1] ? dflt[1] : "";
    for (const [n, body] of cases.filter(([n]) => n !== "Default").reverse()) {
      const cond = kind === "int" ? `(== ${val} ${n})` : `(Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) ${val}) "${n}")`;
      out = `(if ${cond}
      ${body || "(Utilities|FlowControl|Delay 0.0)"}${out ? `
      (else
        ${out})` : ""})`;
    }
    code = code.slice(0, k) + out + code.slice(e + 1);
  }
  return code;
}
// ONLYFN=WBP_X.Fn,WBP_X.Fn2 (Umgebung): nur diese Funktionen neu schreiben (Nacharbeit; die übrigen Schritte bleiben unberührt)
const ONLYFN = process.env.ONLYFN ? process.env.ONLYFN.split(",") : null;
async function writeFn(bp, name, code) {
  if (ONLYFN && !ONLYFN.includes(`${bp.split(".").pop()}.${name}`)) return;
  code = desugar(code);
  const graph = { refPath: `${bp}:${name}` };
  for (const n of await call("find_nodes", { graph, title: "" })) if (!/FunctionEntry|FunctionResult/.test(n.refPath)) await call("delete_node", { node: n });
  try {
    await call("write_graph_dsl", { graph, code });
  } catch (e) {
    writeFileSync(`${tmp}/${name}.dsl`, code);
    throw new Error(`${bp.split(".").pop()}.${name}: ${e.message.slice(0, 1500)} (DSL: ${tmp}/${name}.dsl)`);
  }
  console.log(`${TAG} ${bp.split(".").pop()}.${name} geschrieben`);
}
async function writeEvents(bp, code) {
  if (ONLYFN && !ONLYFN.includes(`${bp.split(".").pop()}.EventGraph`)) return;   // 27.10.: ONLYFN gilt auch für Ereignisgraphen
  code = desugar(code);
  // Ereignisgraph eines EIGENEN Widgets neu; gebundene Klick-Ereignisse (ComponentBoundEvent) und ihre Aufrufe bleiben stehen
  const graph = { refPath: `${bp}:EventGraph` };
  const keep = new Set();
  for (const n of await call("find_nodes", { graph, title: "" })) {
    if (/ComponentBoundEvent/.test(n.refPath)) {
      keep.add(n.refPath);
      const info = (await call("get_node_infos", { nodes: [n] }))[0];
      for (const p of info.output_pins) for (const c of p.connected_pins ?? []) keep.add(c.node.refPath);
    }
  }
  for (const n of await call("find_nodes", { graph, title: "" })) if (!keep.has(n.refPath)) await call("delete_node", { node: n });
  await call("write_graph_dsl", { graph, code });
  console.log(`${TAG} ${bp.split(".").pop()}.EventGraph geschrieben`);
}
const compile = async bp => {
  try { await call("compile_blueprint", { blueprint: { refPath: bp }, warnings_as_errors: true }); } catch (e) { throw new Error(`${bp.split(".").pop()} kompiliert nicht: ${e.message.slice(0, 1500)}`); }
  SAVE.add(bp.split(".")[0]); console.log(`${TAG} ${bp.split(".").pop()} kompiliert`);
};
async function ensureFn(bp, name) {
  if (!(await graphNames(bp)).includes(name)) { await call("add_function_graph", { blueprint: { refPath: bp }, graph_name: name }); console.log(`${TAG} Funktion ${bp.split(".").pop()}.${name}`); }
}
async function bindEv(bp, widget, fn, ev = "OnClicked", cls = "/Script/UMG.Button") {
  // Ereignis ev (OnClicked/OnHovered/OnUnhovered) eines Designer-Elements -> CallFunction|fn (einmal)
  const eg = { refPath: `${bp}:EventGraph` };
  const info = async n => (await call("get_node_infos", { nodes: [n] }))[0];
  const spaced = ev.replace(/([a-z])([A-Z])/g, "$1 $2");
  const match = i => { const s = JSON.stringify(i); return s.includes(widget) && (s.includes(ev) || s.includes(spaced)); };
  let evNode = null, ei = null;
  const scan = async () => {
    for (const n of (await call("find_nodes", { graph: eg, title: "" })).filter(n => /ComponentBoundEvent/.test(n.refPath))) {
      const i = await info(n);
      if (match(i)) { evNode = n; ei = i; }
    }
  };
  await scan();
  if (!evNode) {
    await call("BindToEventProperty", { widgetBlueprint: { refPath: bp }, eventName: ev, propertyName: widget, propertyClass: { refPath: cls } }, UMG);
    await scan();
  }
  if (!evNode) throw new Error(`${TAG}: ${ev}(${widget}) in ${bp} nicht angelegt`);
  const then = ei.output_pins.findIndex(p => p.name === "then");
  if (ei.output_pins[then].connected_pins?.length) return;
  const fnNode = await call("create_node", { graph: eg, type_id: `CallFunction|${fn}`, pos: { x: 500, y: 300 } });
  const fi = await info(fnNode);
  await call("connect_pins", { output_pin: { direction: "EGPD_Output", index_id: then, node: evNode },
    input_pin: { direction: "EGPD_Input", index_id: fi.input_pins.findIndex(p => p.name === "execute"), node: fnNode } });
  console.log(`${TAG} ${bp.split(".").pop()}: ${ev}(${widget}) -> ${fn}`);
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

// ---------- Pfade und DSL-Bausteine (wie add_windows.mjs) ----------
const MENUDIR = "/Game/Ash/UI/Menus";
const BPP = n => `${MENUDIR}/${n}.${n}`;
const CLS = n => `${MENUDIR}/${n}.${n}_C`;
const CORE = n => `/Game/Ash/Core/${n}.${n}`;
const ST_ID = "/Game/Ash/Core/Localization/ST_Ash_UI.ST_Ash_UI";
const MSGBOX = "/Game/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_MessageBox.UI_MessageBox_C";
const SIEGEL = `"/Game/Ash/UI/Menus/T_AshMenu_Siegel.T_AshMenu_Siegel"`;
const ROLE = { Titel: "NewEnumerator0", Fliess: "NewEnumerator1", FliessFett: "NewEnumerator2", Erzaehl: "NewEnumerator3" };
const SCOPE_WIN = "NewEnumerator1";
const WINDOWS = ["None", "Inventar", "Fertigkeiten", "Tagebuch", "Karte", "Herstellen", "Handel", "Bauen", "Beute", "Dialog", "Einstellungen", "Berufe", "Zauberbuch"];
const WLIT = name => `(Utilities|Enum|LiteralenumE_AshWindow "NewEnumerator${WINDOWS.indexOf(name)}")`;
const DENS = { Voll: "NewEnumerator0", Schlank: "NewEnumerator1", Aus: "NewEnumerator2" };
const DLIT = n => `(Utilities|Enum|LiteralenumE_AshHudDensity "${DENS[n]}")`;
const STYLE_FIELDS = ["Text", "TextDim", "Gold", "Health", "Stamina", "Hunger", "Thirst", "Warmth", "Cold", "XP", "GoodQuality", "Red", "Box",
  "Window", "WindowOpaque", "Tooltip", "Line", "LineSoft", "BuildWood", "BuildStone", "BaseFontPx", "MinFontPx", "EsrpgFrameTextures", "Brushes", "BrushMarginPx"];
const STYLE = `(bind style (Class|BFLAshUI|GetStyle))
  (bind (${STYLE_FIELDS.map(f => "s" + f).join(" ")}) (Utilities|Struct|BreakSAshUiStyle style))`;
const V2 = (x, y) => `(Math|Vector2D|MakeVector2D ${x} ${y})`;
const ST = key => `(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "${ST_ID}" :Key "${key}")`;
const STK = keyExpr => `(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "${ST_ID}" :Key ${keyExpr})`;
const STR = t => `(Utilities|String|ToString(Text) ${t})`;
const TXT = s => `(Utilities|Text|ToText(String) ${s})`;
const CAT = (...p) => p.reduce((a, b) => `(Utilities|String|Append ${a} ${b})`);
const ISTR = i => `(Utilities|String|ToString(Integer) ${i})`;
const FMT = (key, ...args) => args.reduce((acc, a, i) => `(Utilities|String|Replace :SourceString ${acc} :From "{${i}}" :To ${a})`, STR(ST(key)));
const UP = t => `(Utilities|Text|TexttoUpper ${t})`;
const STYLE_TEXT = (t, role, px, color) => `(Class|BFLAshUI|StyleText :Text ${t} :Role "${ROLE[role]}" :SizePx ${px} :Color ${color})`;
const BRUSH = n => `(Class|BFLAshUI|GetBrush :Name "${n}")`;
const SETBRUSH = (img, n) => `(Class|Image|SetBrush :self ${img} :Brush ${BRUSH(n)})`;
const SETTEX = (img, tex) => `(Class|BFLAshUI|SetImageTexture :Image ${img} :Texture ${tex})`;
const TINT = (img, c) => `(Class|Image|SetColorandOpacity :self ${img} :ColorAndOpacity ${c})`;
const TEXTCOLOR = (t, c) => `(Class|Text|SetColorandOpacity :self ${t} :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor ${c} :ColorUseRule "UseColor_Specified"))`;
const VALID = x => `(Utilities|IsValidClass (Utilities|GetClass ${x}))`;
const VISLIT = v => `(Utilities|Enum|LiteralenumESlateVisibility "${v}")`;
const VIS = (w, v) => `(Widget|SetVisibility :self ${w} :InVisibility ${v.startsWith("(")
  ? v.replace(/"(HitTestInvisible|SelfHitTestInvisible|Collapsed|Hidden|Visible)"/g, (_, n) => VISLIT(n)) : `"${v}"`})`;
const CLAMP01 = x => `(Math|Float|Clamp(Float) ${x} 0.0 1.0)`;
const WV = (bp, w) => `(Variables|${bp}|Get${w})`;
const HV = n => `(Variables|Default|Get${n})`;
const SETV = (n, v) => `(Variables|Default|Set${n} ${v})`;
const CLEARBTN = b => `(Button|Appearance|SetBackgroundColor :self ${b} :InBackgroundColor "(R=1.0,G=1.0,B=1.0,A=0.0)")`;
const RESTYLE = w => `(Class|BFLAshUI|RestyleUserWidget :UserWidget ${w} :Seen ${HV("Seen")} :Scope "${SCOPE_WIN}")`;
const GI = "(Game|GetGameInstance)";
const MSG = (text, cancel, ev) => `(bind mb (UserInterface|CreateWidget :Class "${MSGBOX}" :OwningPlayer (Widget|GetOwningPlayer)))
  (Class|UIMessageBox|SetMessageText :self mb :MessageText ${text})
  (Class|UIMessageBox|SetShowCancelButton :self mb :ShowCancelButton ${cancel})
  (Class|UIMessageBox|SetButtonOkText :self mb :ButtonOkText ${ST("me_yes")})
  (Class|UIMessageBox|SetButtonCancelText :self mb :ButtonCancelText ${ST("me_cancel")})
  (UserInterface|Viewport|AddtoViewport :self mb :ZOrder 10)
  ${RESTYLE("mb")}${ev ? `
  ${SETV("Pending", `"${ev}"`)}
  (Default|BindEventtoOnButtonOkClicked mb (EventDispatchers|CreateEvent))` : ""}`;
// Bestätigung: die DSL verbindet CreateEvent nicht (wie in add_hud.mjs) -> nach dem Schreiben von Hand an AshConfirmed binden
async function writeEventsConfirm(bp, code) {
  try { await writeEvents(bp, code); } catch (e) { if (!/Event Dispatcher pin is not connected/.test(e.message)) throw e; }
  const graph = { refPath: `${bp}:EventGraph` };
  const infos = [];
  for (const n of await call("find_nodes", { graph, title: "" })) infos.push((await call("get_node_infos", { nodes: [n] }))[0]);
  const free = infos.filter(i => /CreateDelegate/.test(i.node.refPath) && !i.output_pins.some(p => p.connected_pins?.length));
  for (const ni of infos.filter(i => /AddDelegate/.test(i.node.refPath))) {
    const ix = ni.input_pins.findIndex(p => /Delegate/i.test(p.type_id) || p.name === "Delegate");
    if (ni.input_pins[ix].connected_pins?.length) continue;
    const d = free.shift();
    if (!d) throw new Error(`${TAG}: kein CreateEvent-Knoten frei in ${bp}`);
    const out = d.output_pins.findIndex(p => /Delegate/i.test(p.name) || /Delegate/i.test(p.type_id));
    await call("connect_pins", { output_pin: { direction: "EGPD_Output", index_id: out, node: d.node }, input_pin: { direction: "EGPD_Input", index_id: ix, node: ni.node } });
    await call("set_create_event_function", { node: d.node, function_name: "AshConfirmed" });
    console.log(`${TAG} ${bp.split(".").pop()}: Bestätigung -> AshConfirmed`);
  }
}
// Wurzel-Canvas eines ESRPG-Kindes: n-mal GetParent ab einem geerbten Element, dann Cast (Rest läuft in :then)
const ROOT = (from, n, body) => `(bind rootCanvas (Utilities|Casting|CastToCanvasPanel :Object ${Array.from({ length: n }).reduce(a => `(Widget|GetParent :self ${a})`, from)})
    (:then
      ${body})
    (:CastFailed))`;
const FULL = (slot, z) => `(Layout|CanvasSlot|SetAnchors :self ${slot} :InAnchors (Utilities|Struct|MakeAnchors :Minimum ${V2(0, 0)} :Maximum ${V2(1, 1)}))
      (Layout|CanvasSlot|SetOffsets :self ${slot} :InOffset (Utilities|Struct|MakeMargin 0.0 0.0 0.0 0.0))
      (Layout|CanvasSlot|SetZOrder :self ${slot} :InZOrder ${z})`;
const CENTERED = (slot, z) => `(Layout|CanvasSlot|SetAnchors :self ${slot} :InAnchors (Utilities|Struct|MakeAnchors :Minimum ${V2(0.5, 0.5)} :Maximum ${V2(0.5, 0.5)}))
      (Layout|CanvasSlot|SetAlignment :self ${slot} :InAlignment ${V2(0.5, 0.5)})
      (Layout|CanvasSlot|SetPosition :self ${slot} :InPosition ${V2(0, 0)})
      (Layout|CanvasSlot|SetAutoSize :self ${slot} :InbAutoSize true)
      (Layout|CanvasSlot|SetZOrder :self ${slot} :InZOrder ${z})`;
// Paket 8 (BFL_AshSave.CanSaveHere) fehlt noch: Soft-Prüfung beim Bauen – ohne die Bibliothek speichert der Host immer
const HAS_SAVE_RULE = existsSync("G:/Game/Ash/Content/Ash/Core/BFL_AshSave.uasset");

// ---------- 1) Elemente (Designer) ----------
const tree = async wbp => (await call("GetWidgets", { widgetBlueprint: { refPath: wbp } }, UMG)).widgets;
async function build(wbp, spec) {
  let ws = await tree(wbp);
  const find = n => ws.find(w => w.widgetName === n);
  for (const [cls, name, parent, props, slot, isVar] of spec) {
    if (!find(name)) {
      const klass = cls.startsWith("/") ? cls : `/Script/UMG.${cls}`;
      await call("AddWidget", { widgetBlueprint: { refPath: wbp }, widgetClass: { refPath: klass }, widgetDisplayName: name, ...(parent ? { parentWidget: find(parent).widget } : {}) }, UMG);
      ws = await tree(wbp);
    }
    const w = find(name);
    if (!w) throw new Error(`${TAG}: ${name} in ${wbp} nicht angelegt`);
    if (props) await call("set_properties", { instance: w.widget, values: JSON.stringify(props) }, OT);
    if (slot && w.slot && w.slot !== "None") await call("set_properties", { instance: w.slot, values: JSON.stringify(slot) }, OT);
    if (isVar && !w.bIsVariable) await call("ToggleWidgetAsVariable", { widgetBlueprint: { refPath: wbp }, widget: w.widget, bIsVariable: true }, UMG);
  }
  await call("CompileWidgetBlueprint", { widgetBlueprint: { refPath: wbp } }, UMG);
  SAVE.add(wbp.split(".")[0]);
  console.log(`${TAG} Elemente ${wbp.split(".").pop()}`);
}
const SIZE = (w, h) => ({ ...(w !== null ? { widthOverride: w, bOverride_WidthOverride: true } : {}), ...(h !== null ? { heightOverride: h, bOverride_HeightOverride: true } : {}) });
const FILL = { horizontalAlignment: "HAlign_Fill", verticalAlignment: "VAlign_Fill" };
const CENTER = { horizontalAlignment: "HAlign_Center", verticalAlignment: "VAlign_Center" };
const PAD = (l, t, r, b, extra = {}) => ({ padding: { left: l, top: t, right: r, bottom: b }, ...extra });
const MID_V = { verticalAlignment: "VAlign_Center" };
const GROW = { size: { value: 1.0, sizeRule: "Fill" } };
const NOHIT = { visibility: "SelfHitTestInvisible" };
const DECO = { visibility: "HitTestInvisible" };
const AT = (h, v, l = 0, t = 0, r = 0, b = 0) => ({ horizontalAlignment: `HAlign_${h}`, verticalAlignment: `VAlign_${v}`, padding: { left: l, top: t, right: r, bottom: b } });
const BTN = (name, parent, label, slot = null) => [["Button", name, parent, null, slot, true],
  ["TextBlock", `${name}Text`, name, { text: label, ...DECO }, PAD(22, 8, 22, 8, CENTER), true]];
const BOX = w => [["Border", "Frame", null, { padding: { left: 44, top: 34, right: 44, bottom: 30 } }, null, true],
  ["SizeBox", "Box", "Frame", { ...SIZE(w, null), ...NOHIT }], ["VerticalBox", "Root", "Box", NOHIT]];

if (step("designer")) {
  await build(BPP("WBP_AshMenuItem"), [["Button", "Btn", null, null, null, true],
    ["HorizontalBox", "Row", "Btn", DECO],
    ["SizeBox", "BarBox", "Row", { ...SIZE(4, 34), ...DECO }, MID_V, true], ["Image", "Bar", "BarBox", DECO, null, true],
    ["VerticalBox", "Col", "Row", DECO, PAD(16, 2, 0, 2, MID_V)],
    ["TextBlock", "LabelText", "Col", { text: "EINTRAG", ...DECO }, null, true],
    ["TextBlock", "SubText", "Col", { text: "", ...DECO, visibility: "Collapsed" }, PAD(0, 2, 0, 0), true]]);
  await build(BPP("WBP_AshMenuBand"), [["Overlay", "Root", null, NOHIT],
    ["Image", "Bg", "Root", DECO, CENTER, true], ["Image", "Vignette", "Root", DECO, FILL, true],
    ["SizeBox", "BandBox", "Root", { ...SIZE(518, null), ...NOHIT }, { horizontalAlignment: "HAlign_Left", verticalAlignment: "VAlign_Fill" }, true],
    ["Border", "Band", "BandBox", { padding: { left: 50, top: 46, right: 46, bottom: 40 }, ...NOHIT }, null, true],
    ["VerticalBox", "Col", "Band", NOHIT],
    ["SizeBox", "SealBox", "Col", { ...SIZE(108, 108), ...DECO }, { horizontalAlignment: "HAlign_Left" }, true], ["Image", "Seal", "SealBox", DECO, null, true],
    ["TextBlock", "TitleText", "Col", { text: "ASH", ...DECO }, PAD(0, 14, 0, 0), true],
    ["TextBlock", "SubtitleText", "Col", { text: "", ...DECO }, PAD(0, 2, 0, 40), true],
    ["VerticalBox", "List", "Col", NOHIT, null, true],
    ["Spacer", "Fill", "Col", null, GROW],
    ["VerticalBox", "Group", "Col", { ...NOHIT, visibility: "Collapsed" }, PAD(0, 12, 0, 8), true],
    ["TextBlock", "GroupTitle", "Group", { text: "", ...DECO }, PAD(0, 0, 0, 6), true],
    ["VerticalBox", "GroupRows", "Group", NOHIT, null, true],
    ["TextBlock", "InviteText", "Group", { text: "", ...DECO, autoWrapText: true }, PAD(0, 8, 0, 0), true],
    ["TextBlock", "ChipText", "Col", { text: "", ...DECO, visibility: "Collapsed" }, PAD(0, 8, 0, 8), true],
    ["TextBlock", "VersionText", "Col", { text: "", ...DECO }, null, true],
    ["SizeBox", "LineBox", "Root", { ...SIZE(1, null), ...DECO }, AT("Left", "Fill", 518), true], ["Image", "Line", "LineBox", DECO, null, true],
    ["HorizontalBox", "Corner", "Root", NOHIT, AT("Right", "Bottom", 0, 0, 40, 32), true],
    ["TextBlock", "PlayerText", "Corner", { text: "", ...DECO }, PAD(0, 0, 28, 0, MID_V), true],
    ["HorizontalBox", "HintBox", "Corner", NOHIT, MID_V, true]]);
  await build(BPP("WBP_AshCharacterPick"), [...BOX(883),
    ["HorizontalBox", "Head", "Root", NOHIT, PAD(0, 0, 0, 20)],
    ["TextBlock", "TitleText", "Head", { text: "DEINE FIGUR", ...DECO }, { ...GROW, ...MID_V }, true],
    ["TextBlock", "PlayerText", "Head", { text: "", ...DECO }, MID_V, true],
    ["HorizontalBox", "Tiles", "Root", NOHIT, { horizontalAlignment: "HAlign_Center" }],
    ...[0, 1].map(i => [["Button", `Tile${i}`, "Tiles", null, PAD(14, 0, 14, 0), true],
      ["SizeBox", `TileBox${i}`, `Tile${i}`, { ...SIZE(300, 380), ...DECO }], ["Overlay", `TileStack${i}`, `TileBox${i}`, DECO],
      ["Image", `TileImg${i}`, `TileStack${i}`, DECO, PAD(70, 18, 70, 112, FILL), true], ["Image", `TileFrame${i}`, `TileStack${i}`, DECO, FILL, true],
      ["VerticalBox", `TileCol${i}`, `TileStack${i}`, DECO, AT("Center", "Bottom", 12, 0, 12, 14)],
      ["TextBlock", `TileName${i}`, `TileCol${i}`, { text: "", justification: "Center", ...DECO }, { horizontalAlignment: "HAlign_Center" }, true],
      ["TextBlock", `TileHint${i}`, `TileCol${i}`, { text: "", justification: "Center", autoWrapText: true, ...DECO }, { horizontalAlignment: "HAlign_Center" }, true]]).flat(),
    ["HorizontalBox", "Buttons", "Root", NOHIT, PAD(0, 26, 0, 0, { horizontalAlignment: "HAlign_Right" })],
    ...BTN("BackBtn", "Buttons", "ZURÜCK", PAD(0, 0, 16, 0)), ...BTN("GoBtn", "Buttons", "INS TAL")]);
  await build(BPP("WBP_AshSessions"), [...BOX(960),
    ["TextBlock", "TitleText", "Root", { text: "KOOP", ...DECO }, PAD(0, 0, 0, 16), true],
    ["SizeBox", "ListBox", "Root", { ...SIZE(null, 420), ...NOHIT }], ["NamedSlot", "ListSlot", "ListBox", NOHIT, null, true],
    ["TextBlock", "LaterText", "Root", { text: "", ...DECO, autoWrapText: true }, PAD(0, 14, 0, 0), true],
    ["HorizontalBox", "Buttons", "Root", NOHIT, PAD(0, 22, 0, 0, { horizontalAlignment: "HAlign_Right" })],
    ...BTN("BackBtn", "Buttons", "ZURÜCK", PAD(0, 0, 16, 0)), ...BTN("HostBtn", "Buttons", "EIGENE WELT")]);
  await build(BPP("WBP_AshHostWorld"), [...BOX(883),
    ["TextBlock", "TitleText", "Root", { text: "WELT ERÖFFNEN", ...DECO }, PAD(0, 0, 0, 18), true],
    ...[0, 1, 2, 3].map(i => [["HorizontalBox", `R${i}`, "Root", NOHIT, PAD(0, 6, 0, 6)],
      ["TextBlock", `L${i}`, `R${i}`, { text: "", ...DECO }, { ...GROW, ...MID_V }, true],
      ["Button", `B${i}`, `R${i}`, null, MID_V, true], ["SizeBox", `VB${i}`, `B${i}`, { ...SIZE(288, null), ...DECO }],
      ["TextBlock", `V${i}`, `VB${i}`, { text: "", justification: "Center", ...DECO }, null, true]]).flat(),
    ["HorizontalBox", "Buttons", "Root", NOHIT, PAD(0, 24, 0, 0, { horizontalAlignment: "HAlign_Right" })],
    ...BTN("BackBtn", "Buttons", "ZURÜCK", PAD(0, 0, 16, 0)), ...BTN("StartBtn", "Buttons", "START")]);
  await build(BPP("WBP_AshSettingRow"), [["Border", "Frame", null, { padding: { left: 16, top: 7, right: 10, bottom: 7 } }, null, true],
    ["HorizontalBox", "Row", "Frame", NOHIT],
    ["TextBlock", "NameText", "Row", { text: "", ...DECO }, { ...GROW, ...MID_V }, true],
    ["Button", "PrevBtn", "Row", null, MID_V, true], ["TextBlock", "PrevText", "PrevBtn", { text: "<", ...DECO }, CENTER, true],
    ["SizeBox", "ValBox", "Row", { ...SIZE(220, null), ...DECO }, MID_V], ["TextBlock", "ValText", "ValBox", { text: "", justification: "Center", ...DECO }, null, true],
    ["Button", "NextBtn", "Row", null, MID_V, true], ["TextBlock", "NextText", "NextBtn", { text: ">", ...DECO }, CENTER, true]]);
  await build(BPP("WBP_AshSettings"), [...BOX(1180),
    ["TextBlock", "TitleText", "Root", { text: "EINSTELLUNGEN", ...DECO }, PAD(0, 0, 0, 12), true],
    ["HorizontalBox", "Tabs", "Root", NOHIT, PAD(0, 0, 0, 6), true],
    ...[0, 1, 2, 3, 4, 5].map(i => [["Button", `TabBtn${i}`, "Tabs", null, PAD(0, 0, 18, 0), true],
      ["TextBlock", `Tab${i}`, `TabBtn${i}`, { text: "", ...DECO }, CENTER, true]]).flat(),
    ["SizeBox", "TabLineBox", "Root", { ...SIZE(null, 1), ...DECO }], ["Image", "TabLine", "TabLineBox", DECO, null, true],
    ["HorizontalBox", "Body", "Root", NOHIT, PAD(0, 18, 0, 0)],
    ["SizeBox", "RowsBox", "Body", { ...SIZE(660, 560), ...NOHIT }], ["ScrollBox", "RowsScroll", "RowsBox", null, null, true],
    ["VerticalBox", "RowList", "RowsScroll", NOHIT, null, true],
    ["Border", "Help", "Body", { padding: { left: 22, top: 18, right: 22, bottom: 18 } }, PAD(28, 0, 0, 0, { verticalAlignment: "VAlign_Top" }), true],
    ["SizeBox", "HelpBox", "Help", { ...SIZE(461, null), ...DECO }], ["VerticalBox", "HelpCol", "HelpBox", DECO],
    ["TextBlock", "HelpTitle", "HelpCol", { text: "", ...DECO }, PAD(0, 0, 0, 10), true],
    ["TextBlock", "HelpText", "HelpCol", { text: "", ...DECO, autoWrapText: true }, null, true],
    ["TextBlock", "HelpDefault", "HelpCol", { text: "", ...DECO }, PAD(0, 14, 0, 0), true],
    ["HorizontalBox", "Footer", "Root", NOHIT, PAD(0, 18, 0, 0, { horizontalAlignment: "HAlign_Right" }), true],
    ["TextBlock", "FooterText", "Footer", { text: "", ...DECO }, PAD(0, 0, 24, 0, MID_V), true],
    ...BTN("DefaultsBtn", "Footer", "STANDARDWERTE", PAD(0, 0, 16, 0)), ...BTN("BackBtn", "Footer", "ZURÜCK")]);
  await build(BPP("WBP_AshSliceEnd"), [["Overlay", "Root", null, NOHIT],
    ["BackgroundBlur", "Blur", "Root", { blurStrength: 3.0, ...DECO }, FILL, true],
    ["Image", "Shade", "Root", DECO, FILL, true], ["Image", "Vignette", "Root", DECO, FILL, true],
    ["VerticalBox", "Col", "Root", NOHIT, CENTER],
    ["TextBlock", "TitleText", "Col", { text: "", justification: "Center", ...DECO }, { horizontalAlignment: "HAlign_Center" }, true],
    ["SizeBox", "SealBox", "Col", { ...SIZE(173, 173), ...DECO }, PAD(0, 26, 0, 26, { horizontalAlignment: "HAlign_Center" }), true],
    ["Image", "Seal", "SealBox", DECO, null, true],
    ["SizeBox", "TextBox", "Col", { ...SIZE(900, null), ...DECO }, { horizontalAlignment: "HAlign_Center" }],
    ["VerticalBox", "Lines", "TextBox", DECO, null, true],
    ["TextBlock", "Line1", "Lines", { text: "", justification: "Center", autoWrapText: true, ...DECO }, null, true],
    ["TextBlock", "Thanks", "Lines", { text: "", justification: "Center", ...DECO }, PAD(0, 18, 0, 0), true],
    ["HorizontalBox", "Buttons", "Col", NOHIT, PAD(0, 34, 0, 0, { horizontalAlignment: "HAlign_Center" }), true],
    ...BTN("FeedbackBtn", "Buttons", "RÜCKMELDUNG", PAD(0, 0, 14, 0)), ...BTN("ContinueBtn", "Buttons", "WEITERSPIELEN", PAD(0, 0, 14, 0)),
    ...BTN("MainBtn", "Buttons", "HAUPTMENÜ"),
    ["TextBlock", "HintText", "Col", { text: "", justification: "Center", ...DECO }, PAD(0, 14, 0, 0, { horizontalAlignment: "HAlign_Center" }), true]]);
}

// ---------- Einstellungs-Zeilen: Schlüssel = ST_Ash_UI-Name der Zeile (Hilfe = Schlüssel + "_help") ----------
// opts: Anzeige-Texte je Stufe (Wert = Index); vals: Werte je Stufe; range: Schieber (min, max, Schritt)
const SET = {
  set_density: { opts: ["opt_full", "opt_slim", "opt_off"], def: 0 },
  set_compass: { opts: ["opt_off", "opt_on"], def: 1, field: "AshCompass", kind: "bool" },
  set_numbers: { opts: ["opt_off", "opt_on"], def: 1, field: "AshNumbers", kind: "bool" },
  set_dmgnum: { opts: ["opt_off", "opt_on"], def: 0, field: "AshDamageNumbers", kind: "bool" },
  set_textsize: { opts: ["opt_small", "opt_medium", "opt_large"], def: 1, field: "AshTextSize", kind: "int" },
  set_fovfp: { range: [70, 110, 5], def: 90, field: "AshFovFP", kind: "float" },
  set_fovtp: { range: [70, 110, 5], def: 90, field: "AshFovTP", kind: "float" },
  set_subtitles: { opts: ["opt_off", "opt_on"], def: 1, field: "AshSubtitles", kind: "bool" },
  set_hints: { opts: ["opt_off", "opt_on"], def: 1, field: "AshHints", kind: "bool" },
  set_autosave: { vals: [0, 5, 10, 20], def: 10, field: "AshAutosaveMin", kind: "int" },
  set_lang: { opts: ["opt_de", "opt_en"], def: 0, field: "AshLanguage", kind: "lang" },   // 19.10.: Lokalisierungs-Ziel Game (Tools/sprache)
  set_lumen: { opts: ["opt_off", "opt_on"], def: 1 },
  set_drops: { opts: ["opt_off", "opt_on"], def: 1, field: "AshScreenDrops", kind: "bool" },
  set_render: { opts: ["opt_r100", "opt_r85", "opt_r70", "opt_r50"], def: 0, field: "AshRenderScale", kind: "int" },   // 19.10.
};
const RENDER_PCT = [100, 85, 70, 50];   // Stufe -> r.ScreenPercentage (TSR rechnet hoch, Oberfläche bleibt scharf)
// Seiten: Spiel · Anzeige · Grafik · Ton · Steuerung · Barrierefreiheit (leer = ESRPG-Seite folgt, Hinweis set_later)
const PAGES = [["set_density", "set_compass", "set_numbers", "set_dmgnum", "set_textsize", "set_fovfp", "set_fovtp", "set_subtitles", "set_hints",
  "set_autosave", "set_lang", "set_lumen"], [], ["set_render", "set_lumen", "set_drops"], [], [], ["set_textsize", "set_subtitles"]];
const TABS = ["set_tab_game", "set_tab_display", "set_tab_gfx", "set_tab_audio", "set_tab_input", "set_tab_access"];
const LABEL = (k, v) => {   // Anzeige-Text eines Werts v (Ausdruck) für Schlüssel k
  const d = SET[k];
  if (d.range) return TXT(CAT(ISTR(`(Math|Float|Round ${v})`), '" °"'));
  if (d.vals) return d.vals.slice(1).reduceRight((acc, val) => `(select (== (Math|Float|Round ${v}) ${val}) ${TXT(FMT("host_min", `"${val}"`))} ${acc})`, ST("opt_off"));
  return d.opts.slice(1).reduceRight((acc, o, i) => `(select (== (Math|Float|Round ${v}) ${i + 1}) ${ST(o)} ${acc})`, ST(d.opts[0]));
};
const DEFLABEL = k => { const d = SET[k]; return d.range ? TXT(`"${d.def} °"`) : d.vals ? TXT(FMT("host_min", `"${d.def}"`)) : ST(d.opts[d.def]); };
const NEXT = (k, v, dir) => {   // nächster Wert (Ausdruck) für Schlüssel k bei Richtung dir (−1/+1)
  const d = SET[k];
  if (d.range) return `(Math|Float|Clamp(Float) (+ ${v} (* (Math|Conversions|ToFloat(Integer) ${dir}) ${d.range[2]}.0)) ${d.range[0]}.0 ${d.range[1]}.0)`;
  const n = d.vals ? d.vals.length : d.opts.length;
  const idx = d.vals ? d.vals.slice(1).reduceRight((acc, val, i) => `(select (== (Math|Float|Round ${v}) ${val}) ${i + 1} ${acc})`, "0") : `(Math|Float|Round ${v})`;
  const ni = `(Math|Integer|%(Integer) (+ (+ ${idx} ${dir}) ${n}) ${n})`;
  return d.vals ? d.vals.slice(1).reduceRight((acc, val, i) => `(select (== ${ni} ${i + 1}) ${val}.0 ${acc})`, "0.0") : `(Math|Conversions|ToFloat(Integer) ${ni})`;
};
const SWITCH = (keyExpr, fn, dflt = "") => `(switch name ${keyExpr}
    ${Object.keys(SET).map(k => `(:${k}
      ${fn(k)})`).join("\n    ")}
    (:Default${dflt ? `
      ${dflt}` : ""}))`;

// ---------- 2) Logik der Menü-Widgets ----------
if (step("widgets")) {
  // Seen-Liste für BFL_AshUI.RestyleUserWidget und Merker für offene Unterfenster
  for (const b of ["WBP_AshMainMenu", "WBP_AshPauseMenu", "WBP_AshLoadingScreen", "WBP_AshSessions"]) await ensureVar(BPP(b), "Seen", null, "/Script/UMG.Widget", "Array");
  await ensureVar(BPP("WBP_AshMainMenu"), "SubOpen", "bool");
  for (const [b, fns] of [["WBP_AshSettings", ["TabClick0", "TabClick1", "TabClick2", "TabClick3", "TabClick4", "TabClick5"]],
    ["WBP_AshSettingRow", ["ResetDefault"]], ["WBP_AshMainMenu", ["AshAskQuit", "AshHostStart"]], ["WBP_AshPauseMenu", ["AshAskQuit", "AshAskMain"]]]) {
    for (const f of fns) if (!/^Ash(Ask|Host)/.test(f)) await ensureFn(BPP(b), f);
  }

  // Menüeintrag (Oswald 25 Versalien, Goldbalken links 4 px beim Überfahren, gedimmt = nicht wählbar)
  {
    const B = "WBP_AshMenuItem", E = n => WV(B, n);
    await writeFn(BPP(B), "Setup", `(fn Setup (NewId Label Sub NewBand NewDim)
  ${STYLE}
  ${SETV("Id", "NewId")}
  ${SETV("Band", "NewBand")}
  ${SETV("Dim", "NewDim")}
  (Widget|SetText(Text) :self ${E("LabelText")} :InText ${UP("Label")})
  ${STYLE_TEXT(E("LabelText"), "Titel", "25.0", "sText")}
  (Widget|SetText(Text) :self ${E("SubText")} :InText Sub)
  ${STYLE_TEXT(E("SubText"), "Fliess", "15.0", "sTextDim")}
  ${VIS(E("SubText"), `(select (Utilities|Text|TextIsEmpty Sub) "Collapsed" "HitTestInvisible")`)}
  ${CLEARBTN(E("Btn"))}
  ${TINT(E("Bar"), "sGold")}
  (Widget|SetIsEnabled :self ${E("Btn")} :bInIsEnabled (not NewDim))
  (Widget|SetRenderOpacity :self ${E("LabelText")} :InOpacity (select NewDim 0.4 1.0))
  (CallFunction|SetHot :On false))`);
    await writeFn(BPP(B), "SetHot", `(fn SetHot (On)
  ${STYLE}
  ${VIS(E("BarBox"), `(select On "HitTestInvisible" "Hidden")`)}
  ${TEXTCOLOR(E("LabelText"), "(Math|Color|SelectColor :A sGold :B sText :bPickA On)")})`);
    await writeFn(BPP(B), "Clicked", `(fn Clicked ()
  (if ${VALID(HV("Band"))}
    (Class|WBPAshMenuBand|Chosen :self ${HV("Band")} :ItemId ${HV("Id")})))`);
    await writeFn(BPP(B), "Hover", `(fn Hover ()
  (CallFunction|SetHot :On true))`);
    await writeFn(BPP(B), "Unhover", `(fn Unhover ()
  (CallFunction|SetHot :On false))`);
    await bindEv(BPP(B), "Btn", "Clicked");
    await bindEv(BPP(B), "Btn", "Hover", "OnHovered");
    await bindEv(BPP(B), "Btn", "Unhover", "OnUnhovered");
    await compile(BPP(B));
  }

  // Band (Hauptmenü und Pause): links 518 px, Siegelbild rechts mit langsamer Drift (90 s), Vignette
  {
    const B = "WBP_AshMenuBand", E = n => WV(B, n);
    await ensureFn(BPP(B), "FitBg");
    await writeFn(BPP(B), "Setup", `(fn Setup (NewMenu Pause)
  ${STYLE}
  ${SETV("Menu", "NewMenu")}
  ${SETTEX(E("Bg"), SIEGEL)}
  (CallFunction|FitBg)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "FitBg" :Time 0.25 :bLooping true)
  ${SETBRUSH(E("Vignette"), "Vignette")}
  (Appearance|SetBrush :self ${E("Band")} :InBrush ${BRUSH("Band")})
  ${SETBRUSH(E("Seal"), "Medallion")}
  ${TINT(E("Line"), "sLineSoft")}
  (Widget|SetText(Text) :self ${E("TitleText")} :InText ${ST("me_title")})
  ${STYLE_TEXT(E("TitleText"), "Titel", "50.0", "sText")}
  (Widget|SetText(Text) :self ${E("SubtitleText")} :InText ${ST("me_subtitle")})
  ${STYLE_TEXT(E("SubtitleText"), "Fliess", "17.0", "sTextDim")}
  (Widget|SetText(Text) :self ${E("VersionText")} :InText ${ST("me_version")})
  ${STYLE_TEXT(E("VersionText"), "Fliess", "14.0", "sTextDim")}
  (Widget|SetText(Text) :self ${E("ChipText")} :InText ${UP(ST("me_running"))})
  ${STYLE_TEXT(E("ChipText"), "Titel", "15.0", "sGold")}
  (Widget|SetText(Text) :self ${E("InviteText")} :InText ${ST("me_invite")})
  ${STYLE_TEXT(E("InviteText"), "Fliess", "14.0", "sTextDim")}
  ${STYLE_TEXT(E("GroupTitle"), "Titel", "17.0", "sGold")}
  (Widget|SetText(Text) :self ${E("PlayerText")} :InText ${TXT("(GameLibrary|Utility|GetNetworkedPlayerName :PlayerController (Widget|GetOwningPlayer))")})
  ${STYLE_TEXT(E("PlayerText"), "Fliess", "17.0", "sText")}
  (Widget|Panel|ClearChildren :self ${E("HintBox")})
  (Widget|Panel|AddChild :self ${E("HintBox")} :Content (Class|BFLAshUI|MakeKeyHint :Key ${TXT('"E"')} :Verb ${ST("me_choose")}))
  (if Pause
    (Widget|Panel|AddChild :self ${E("HintBox")} :Content (Class|BFLAshUI|MakeKeyHint :Key ${TXT('"Esc"')} :Verb ${ST("me_resume")})))
  ${VIS(E("Bg"), `(select Pause "Collapsed" "HitTestInvisible")`)}
  ${VIS(E("SealBox"), `(select Pause "Collapsed" "HitTestInvisible")`)}
  ; Pause: ohne Siegel und Titel, damit Liste, Gruppe und Chip in 1080 px passen
  ${VIS(E("TitleText"), `(select Pause "Collapsed" "HitTestInvisible")`)}
  ${VIS(E("SubtitleText"), `(select Pause "Collapsed" "HitTestInvisible")`)}
  ${VIS(E("VersionText"), `(select Pause "Collapsed" "HitTestInvisible")`)}
  ${VIS(E("ChipText"), `(select Pause "HitTestInvisible" "Collapsed")`)})`);
    await ensureFn(BPP(B), "FitBg");
    await writeFn(BPP(B), "FitBg", `(fn FitBg ()
  ; Siegelbild unverzerrt und ganz (Abnahme me1 09.10.: „in der ursprünglichen Form“): Bild mittig im Root-Overlay (Slot zentriert,
  ; Designer), Größe = Bildmaße 1672 × 941 so skaliert, dass es ganz ins Fenster passt; läuft alle 0,25 s (Fenstergröße kann sich
  ; ändern). Keine Drift mehr (sie brauchte einen Zoom-Rand)
  (bind sz (UserInterface|Geometry|GetLocalSize (Widget|GetCachedGeometry :self (Widget|GetParent :self ${E("Bg")}))))
  (bind kx (/ (.x sz) 1672.0))
  (bind ky (/ (.y sz) 941.0))
  ; 10.10. (Nachtest me1): Bildschirm ganz füllen, Überstand oben/unten (bzw. seitlich) abschneiden – größerer Faktor statt kleinerer
  (bind k (select (> kx ky) kx ky))
  (Appearance|SetDesiredSizeOverride :self ${E("Bg")} :DesiredSize ${V2("(* 1672.0 k)", "(* 941.0 k)")}))`);
    await writeFn(BPP(B), "Drift", `(fn Drift ()
  ; seit 09.10. nicht mehr aufgerufen (Bild steht still, siehe Setup). Früher: langsame Drift, eine Runde in 90 s, ±8 px
  ${SETV("T", `(+ ${HV("T")} 0.05)`)}
  (bind a (* ${HV("T")} 0.0698))
  (Widget|Transform|SetRenderTranslation :self ${E("Bg")} :Translation ${V2("(* (Math|Trig|Sin(Radians) a) 8.0)", "(* (Math|Trig|Cos(Radians) a) 5.0)")}))`);
    await writeFn(BPP(B), "AddItem", `(fn AddItem (NewId Label Sub NewDim)
  (bind it (UserInterface|CreateWidget :Class "${CLS("WBP_AshMenuItem")}" :OwningPlayer (Widget|GetOwningPlayer)))
  (Class|WBPAshMenuItem|Setup :self it :NewId NewId :Label Label :Sub Sub :NewBand self :NewDim NewDim)
  (bind s (Panel|AddChildtoVerticalBox :self ${E("List")} :Content it))
  (Layout|VerticalBoxSlot|SetPadding :self s :InPadding (Utilities|Struct|MakeMargin 0.0 4.0 0.0 4.0))
  (Layout|VerticalBoxSlot|SetHorizontalAlignment :self s :InHorizontalAlignment "HAlign_Left")
  ; 01.11. (S7even): Discord in Hauptmenü und Pause direkt unter den Einstellungen; Name bleibt in jeder Sprache gleich
  (switch name NewId
    (:Settings
      (CallFunction|AddItem :NewId "Discord" :Label ${TXT('"Discord"')} :Sub ${TXT('""')} :NewDim false))
    (:Default))
  (return it))`);
    await writeFn(BPP(B), "AddGap", `(fn AddGap ()
  (bind gap (Game|ConstructObjectfromClass :Class "/Script/UMG.SizeBox" :self (Game|GetGameInstance)))
  (Layout|SizeBox|SetHeightOverride :self gap :InHeightOverride 26.0)
  (Widget|Panel|AddChild :self ${E("List")} :Content gap))`);
    await writeFn(BPP(B), "Chosen", `(fn Chosen (ItemId)
  (switch name ItemId
    (:Discord
      (Utilities|Platform|LaunchURL :URL "https://discord.gg/da2UfGsZff"))
    (:Default))
  (bind mm (Utilities|Casting|CastToWBP_AshMainMenu :Object ${HV("Menu")})
    (:then
      (Class|WBPAshMainMenu|MenuChosen :self mm :ItemId ItemId))
    (:CastFailed
      (bind pm (Utilities|Casting|CastToWBP_AshPauseMenu :Object ${HV("Menu")})
        (:then
          (Class|WBPAshPauseMenu|MenuChosen :self pm :ItemId ItemId))
        (:CastFailed)))))`);
    await writeFn(BPP(B), "Nav", `(fn Nav (Dir)
  ; ↑/↓: nächster Eintrag (eine Lücke bekommt keine Markierung; gedimmte lassen sich nicht wählen), Goldmarkierung wie beim Überfahren
  (bind kids (Widget|Panel|GetAllChildren :self ${E("List")}))
  (bind n (Utilities|Array|Length kids))
  ${SETV("Hot", "(Math|Integer|%(Integer) (+ (+ " + HV("Hot") + " Dir) n) (Math|Integer|Max(Integer) n 1))")}
  (for k (range n)
    (bind it2 (Utilities|Casting|CastToWBP_AshMenuItem :Object (Utilities|Array|Get(acopy) kids k))
      (:then
        (Class|WBPAshMenuItem|SetHot :self it2 :On (== k ${HV("Hot")})))
      (:CastFailed))))`);
    await writeFn(BPP(B), "ChooseHot", `(fn ChooseHot ()
  ; Enter/E: markierten Eintrag wählen
  (bind kids (Widget|Panel|GetAllChildren :self ${E("List")}))
  (if (Utilities|Array|IsValidIndex kids ${HV("Hot")})
    (bind it (Utilities|Casting|CastToWBP_AshMenuItem :Object (Utilities|Array|Get(acopy) kids ${HV("Hot")}))
      (:then
        (if (not (Class|WBPAshMenuItem|GetDim :self it))
          (Class|WBPAshMenuItem|Clicked :self it)))
      (:CastFailed))))`);
    await writeFn(BPP(B), "SetGroup", `(fn SetGroup (Rows Title)
  ${STYLE}
  ${VIS(E("Group"), "SelfHitTestInvisible")}
  (Widget|SetText(Text) :self ${E("GroupTitle")} :InText ${UP("Title")})
  (Widget|Panel|ClearChildren :self ${E("GroupRows")})
  (for r Rows
    (bind t (Game|ConstructObjectfromClass :Class "/Script/UMG.TextBlock" :self (Game|GetGameInstance)))
    (Widget|SetText(Text) :self t :InText r)
    ${STYLE_TEXT("t", "Fliess", "17.0", "sText")}
    (Widget|Panel|AddChild :self ${E("GroupRows")} :Content t)))`);
    await compile(BPP(B));
  }

  // Figurwahl (Kasten 883 px, zwei Kacheln aus PlayerCharacterClasses, Vorschau = ESRPG CreatePreviewCharacter)
  {
    const B = "WBP_AshCharacterPick", E = n => WV(B, n);
    await writeFn(BPP(B), "Setup", `(fn Setup (NewMenu NewHost)
  ${STYLE}
  ${SETV("Menu", "NewMenu")}
  ${SETV("Host", "NewHost")}
  (Appearance|SetBrush :self ${E("Frame")} :InBrush ${BRUSH("WindowOpaque")})
  (Widget|SetText(Text) :self ${E("TitleText")} :InText ${UP(ST("pick_title"))})
  ${STYLE_TEXT(E("TitleText"), "Titel", "31.0", "sText")}
  (Widget|SetText(Text) :self ${E("PlayerText")} :InText ${TXT("(GameLibrary|Utility|GetNetworkedPlayerName :PlayerController (Widget|GetOwningPlayer))")})
  ${STYLE_TEXT(E("PlayerText"), "Fliess", "17.0", "sTextDim")}
  ${[0, 1].map(i => `${CLEARBTN(E(`Tile${i}`))}
  ${SETTEX(E(`TileImg${i}`), '"/Game/Ash/UI/Style/Brushes/T_AshUI_Silhouette.T_AshUI_Silhouette"')}
  ${TINT(E(`TileImg${i}`), "sTextDim")}
  ${SETBRUSH(E(`TileFrame${i}`), "GoldFrame")}
  (Widget|SetText(Text) :self ${E(`TileName${i}`)} :InText ${UP(ST(i ? "pick_f" : "pick_m"))})
  ${STYLE_TEXT(E(`TileName${i}`), "Titel", "25.0", "sText")}
  (Widget|SetText(Text) :self ${E(`TileHint${i}`)} :InText ${i ? ST("pick_f_hint") : TXT('""')})
  ${STYLE_TEXT(E(`TileHint${i}`), "Fliess", "14.0", "sTextDim")}`).join("\n  ")}
  (Widget|SetText(Text) :self ${E("BackBtnText")} :InText ${UP(ST("me_back"))})
  (Widget|SetText(Text) :self ${E("GoBtnText")} :InText ${UP(ST("pick_go"))})
  ${STYLE_TEXT(E("BackBtnText"), "Titel", "19.0", "sText")}
  ${STYLE_TEXT(E("GoBtnText"), "Titel", "19.0", "sGold")}
  (Class|BFLAshUI|RestyleButton :Button ${E("BackBtn")})
  (Class|BFLAshUI|RestyleButton :Button ${E("GoBtn")})
  (CallFunction|Choose :Index 0))`);
    await writeFn(BPP(B), "Choose", `(fn Choose (Index)
  ; gewählte Kachel Goldrahmen; Klasse = Eintrag Index aus PlayerCharacterClasses (ESRPG ClassIndex + Vorschau)
  ${SETV("Sel", "Index")}
  ${VIS(E("TileFrame0"), `(select (== Index 0) "HitTestInvisible" "Hidden")`)}
  ${VIS(E("TileFrame1"), `(select (== Index 1) "HitTestInvisible" "Hidden")`)}
  (if ${VALID(HV("Menu"))}
    (Class|WBPAshMainMenu|PickClass :self ${HV("Menu")} :Index Index)))`);
    await writeFn(BPP(B), "ClickM", `(fn ClickM ()
  (CallFunction|Choose :Index 0))`);
    await writeFn(BPP(B), "ClickF", `(fn ClickF ()
  (CallFunction|Choose :Index 1))`);
    await writeFn(BPP(B), "ClickBack", `(fn ClickBack ()
  (if ${VALID(HV("Menu"))}
    (Class|WBPAshMainMenu|CloseSub :self ${HV("Menu")})))`);
    await writeFn(BPP(B), "ClickGo", `(fn ClickGo ()
  (if ${VALID(HV("Menu"))}
    (if ${HV("Host")}
      (Class|WBPAshMainMenu|HostWorld :self ${HV("Menu")})
      (else
        (Class|WBPAshMainMenu|StartGame :self ${HV("Menu")})))))`);
    for (const [w, f] of [["Tile0", "ClickM"], ["Tile1", "ClickF"], ["BackBtn", "ClickBack"], ["GoBtn", "ClickGo"]]) await bindEv(BPP(B), w, f);
    await compile(BPP(B));
  }

  // Einstellungs-Zeile (Name links, Wert 288 px mit ‹ ›; jede Änderung sofort über BFL_AshSettings.SetAshValue)
  {
    const B = "WBP_AshSettingRow", E = n => WV(B, n);
    await writeFn(BPP(B), "Setup", `(fn Setup (NewKey NewOwner Label NewOptions NewValues)
  ${STYLE}
  ${SETV("Key", "NewKey")}
  ${SETV("Owner", "NewOwner")}
  (Widget|SetText(Text) :self ${E("NameText")} :InText Label)
  ${STYLE_TEXT(E("NameText"), "Fliess", "19.0", "sText")}
  ${STYLE_TEXT(E("ValText"), "FliessFett", "19.0", "sGold")}
  ${STYLE_TEXT(E("PrevText"), "Titel", "21.0", "sTextDim")}
  ${STYLE_TEXT(E("NextText"), "Titel", "21.0", "sTextDim")}
  ${CLEARBTN(E("PrevBtn"))}
  ${CLEARBTN(E("NextBtn"))}
  (Appearance|SetBrush :self ${E("Frame")} :InBrush ${BRUSH("Box")})
  (CallFunction|Refresh))`);
    await writeFn(BPP(B), "Refresh", `(fn Refresh ()
  (bind v (Class|BFLAshSettings|GetAshValue :Key ${HV("Key")}))
  ${SWITCH(HV("Key"), k => `(Widget|SetText(Text) :self ${E("ValText")} :InText ${LABEL(k, "v")})`)})`);
    await writeFn(BPP(B), "Step", `(fn Step (Dir)
  (bind v (Class|BFLAshSettings|GetAshValue :Key ${HV("Key")}))
  ${SWITCH(HV("Key"), k => `(Class|BFLAshSettings|SetAshValue :Key ${HV("Key")} :Value ${NEXT(k, "v", "Dir")})`)}
  (CallFunction|Refresh)
  (CallFunction|Hover))`);
    await writeFn(BPP(B), "ResetDefault", `(fn ResetDefault ()
  ${SWITCH(HV("Key"), k => `(Class|BFLAshSettings|SetAshValue :Key ${HV("Key")} :Value ${SET[k].def}.0)`)}
  (CallFunction|Refresh))`);
    await writeFn(BPP(B), "Hover", `(fn Hover ()
  (if ${VALID(HV("Owner"))}
    (Class|WBPAshSettings|ShowHelp :self ${HV("Owner")} :Key ${HV("Key")} :Label (Widget|GetText(Text) :self ${E("NameText")}))))`);
    await writeFn(BPP(B), "ClickPrev", `(fn ClickPrev ()
  (CallFunction|Step :Dir -1))`);
    await writeFn(BPP(B), "ClickNext", `(fn ClickNext ()
  (CallFunction|Step :Dir 1))`);
    await bindEv(BPP(B), "PrevBtn", "ClickPrev");
    await bindEv(BPP(B), "NextBtn", "ClickNext");
    await bindEv(BPP(B), "PrevBtn", "Hover", "OnHovered");
    await bindEv(BPP(B), "NextBtn", "Hover", "OnHovered");
    await compile(BPP(B));
  }

  // Einstellungen (eigenes Fenster wie die Fenster-Vorgabe §17: Reiter, Zeilen links, Erklärkasten 461 px rechts)
  {
    const B = "WBP_AshSettings", E = n => WV(B, n);
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ${STYLE}
  (Appearance|SetBrush :self ${E("Frame")} :InBrush ${BRUSH("WindowOpaque")})
  (Appearance|SetBrush :self ${E("Help")} :InBrush ${BRUSH("Box")})
  (Widget|SetText(Text) :self ${E("TitleText")} :InText ${UP(ST("set_title"))})
  ${STYLE_TEXT(E("TitleText"), "Titel", "31.0", "sText")}
  ${TABS.map((t, i) => `(Widget|SetText(Text) :self ${E(`Tab${i}`)} :InText ${UP(ST(t))})
  ${CLEARBTN(E(`TabBtn${i}`))}`).join("\n  ")}
  ${TINT(E("TabLine"), "sLineSoft")}
  ${STYLE_TEXT(E("HelpTitle"), "Titel", "21.0", "sGold")}
  ${STYLE_TEXT(E("HelpText"), "Fliess", "17.0", "sText")}
  ${STYLE_TEXT(E("HelpDefault"), "Fliess", "15.0", "sTextDim")}
  (Widget|SetText(Text) :self ${E("FooterText")} :InText ${ST("set_footer")})
  ${STYLE_TEXT(E("FooterText"), "Fliess", "15.0", "sTextDim")}
  (Widget|SetText(Text) :self ${E("BackBtnText")} :InText ${UP(ST("me_back"))})
  ${STYLE_TEXT(E("BackBtnText"), "Titel", "19.0", "sText")}
  ${STYLE_TEXT(E("DefaultsBtnText"), "Titel", "19.0", "sText")}
  (Class|BFLAshUI|RestyleButton :Button ${E("BackBtn")})
  (Class|BFLAshUI|RestyleButton :Button ${E("DefaultsBtn")})
  ${SETV("Page", "0")}
  (CallFunction|Build))`);
    await writeFn(BPP(B), "Build", `(fn Build ()
  ; Seite Page: Zeilen neu, Reiter Gold
  ${STYLE}
  ${[0, 1, 2, 3, 4, 5].map(i => `${STYLE_TEXT(E(`Tab${i}`), "Titel", "19.0", `(Math|Color|SelectColor :A sGold :B sTextDim :bPickA (== ${HV("Page")} ${i}))`)}`).join("\n  ")}
  (Widget|Panel|ClearChildren :self ${E("RowList")})
  (Utilities|Array|Clear ${HV("Rows")})
  (switch int ${HV("Page")}
    ${PAGES.map((keys, i) => `(:${i}
      ${keys.length ? keys.map(k => `(CallFunction|AddRow :Key "${k}")`).join("\n      ") : `(CallFunction|ShowHelp :Key "set_later" :Label ${ST(TABS[i])})`})`).join("\n    ")}
    (:Default))
  (if (> (Utilities|Array|Length ${HV("Rows")}) 0)
    (Class|WBPAshSettingRow|Hover :self (Utilities|Array|Get(acopy) ${HV("Rows")} 0))))`);
    await writeFn(BPP(B), "AddRow", `(fn AddRow (Key Options Values)
  (bind row (UserInterface|CreateWidget :Class "${CLS("WBP_AshSettingRow")}" :OwningPlayer (Widget|GetOwningPlayer)))
  (Class|WBPAshSettingRow|Setup :self row :NewKey Key :NewOwner self :Label ${STK("(Utilities|String|ToString(Name) Key)")})
  (bind s (Panel|AddChildtoVerticalBox :self ${E("RowList")} :Content row))
  (Layout|VerticalBoxSlot|SetPadding :self s :InPadding (Utilities|Struct|MakeMargin 0.0 3.0 0.0 3.0))
  (Utilities|Array|Add ${HV("Rows")} row))`);
    await writeFn(BPP(B), "ShowHelp", `(fn ShowHelp (Key Label)
  ; Erklärkasten: Titel, zwei bis drei Sätze (ST_Ash_UI <Schlüssel>_help), „Standard: …“
  (bind k (Utilities|String|ToString(Name) Key))
  (Widget|SetText(Text) :self ${E("HelpTitle")} :InText Label)
  (Widget|SetText(Text) :self ${E("HelpText")} :InText ${STK(`(select (Utilities|String|EqualExactly(String) k "set_later") k ${CAT("k", '"_help"')})`)})
  ${SWITCH("Key", k => `(Widget|SetText(Text) :self ${E("HelpDefault")} :InText ${TXT(FMT("set_default", STR(DEFLABEL(k))))})`,
    `(Widget|SetText(Text) :self ${E("HelpDefault")} :InText ${TXT('""')})`)})`);
    await writeFn(BPP(B), "ResetPage", `(fn ResetPage ()
  ; F Standardwerte: nur die Zeilen dieser Seite
  (for r ${HV("Rows")}
    (Class|WBPAshSettingRow|ResetDefault :self r)))`);
    await writeFn(BPP(B), "ClickBack", `(fn ClickBack ()
  ; zurück: Fenster schließen; das Menü darunter (Hauptmenü/Pause) zeigt seine Liste wieder
  (Widget|RemovefromParent :self self)
  (bind menus (Widget|GetAllWidgetsOfClass :WidgetClass "${CLS("WBP_AshMainMenu")}" :TopLevelOnly false))
  (for m menus
    (Class|WBPAshMainMenu|CloseSub :self m)))`);
    for (let i = 0; i < 6; i++) await writeFn(BPP(B), `TabClick${i}`, `(fn TabClick${i} ()
  ${SETV("Page", `${i}`)}
  (CallFunction|Build))`);
    for (let i = 0; i < 6; i++) await bindEv(BPP(B), `TabBtn${i}`, `TabClick${i}`);
    await bindEv(BPP(B), "BackBtn", "ClickBack");
    await bindEv(BPP(B), "DefaultsBtn", "ResetPage");
    await compile(BPP(B));
  }
}

// ---------- 3) Menüs (ESRPG-Kinder), Koop, Slice-Ende, Ladebildschirm ----------
const MAINSW = "(Variables|UI_MainMenu|GetMenuSwitcher)";            // MenuSwitcher → VerticalBox_0 → Overlay_1 → MenuBorder → CanvasPanel_0
const PAUSESW = "(Variables|UI_PauseMenu|GetMenuWidgetSwitcher)";    // MenuWidgetSwitcher → VerticalBox_0 → SizeBox_0 → MenuBorder → CanvasPanel_0
const BANDLIST = `(Class|WBPAshMenuBand|GetList :self ${HV("Band")})`;
const AGI = (body, after = "") => `(bind agi (Utilities|Casting|CastToBP_AshGameInstance :Object ${GI})
    (:then
      ${body}
      ${after})
    (:CastFailed${after ? `
      ${after}` : ""}))`;
const HUDWIN = w => `(Interfaces|BPIPlayer|HUD|ClosePauseMenuBPI(Message) :self (Widget|GetOwningPlayer))
      (bind hudActor (Utilities|Casting|CastToBP_HUD_Game :Object (HUD|GetHUD :self (Widget|GetOwningPlayer)))
        (:then
          (bind ashHud (Utilities|Casting|CastToWBP_AshHUD :Object (Class|BPHUDGame|GetHUD :self hudActor))
            (:then
              (Class|WBPAshHUD|OpenWindowbyKey :self ashHud :Window ${WLIT(w)}))
            (:CastFailed)))
        (:CastFailed))`;
const ITEM = (id, label, sub = TXT('""'), dim = "false") => `(Class|WBPAshMenuBand|AddItem :self band :NewId "${id}" :Label ${label} :Sub ${sub} :NewDim ${dim})`;
const BTNTEXT = (E, b, key, color = "sText") => `(Widget|SetText(Text) :self ${E(`${b}Text`)} :InText ${UP(ST(key))})
  ${STYLE_TEXT(E(`${b}Text`), "Titel", "19.0", color)}
  (Class|BFLAshUI|RestyleButton :Button ${E(b)})`;

// Tasten (Fix-Runde 1): Anzeigename der Taste als Text vergleichen; Einstellungsfenster bekommt Esc/F/Q/E vom Menü darunter
const KEYNAME = `(bind key (Utilities|String|ToString(Text) (Input|Key|GetKeyDisplayName (Input|KeyEvent|GetKey InKeyEvent))))`;
const ISKEY = k => `(Utilities|String|EqualExactly(String) key "${k}")`;
const HANDLED = "(return (Widget|EventReply|Handled))";
const SETTINGS_KEYS = `(if (and ${HV("SubOpen")} ${VALID(HV("SettingsWin"))})
    (bind sw ${HV("SettingsWin")})
    (if ${VALID("(Widget|GetParent :self sw)")}
      (if ${ISKEY("F")}
        (Class|WBPAshSettings|ResetPage :self sw)
        ${HANDLED})
      (if ${ISKEY("Q")}
        (Class|WBPAshSettings|SetPage :self sw :Page (Math|Integer|%(Integer) (+ (Class|WBPAshSettings|GetPage :self sw) 5) 6))
        (Class|WBPAshSettings|Build :self sw)
        ${HANDLED})
      (if ${ISKEY("E")}
        (Class|WBPAshSettings|SetPage :self sw :Page (Math|Integer|%(Integer) (+ (Class|WBPAshSettings|GetPage :self sw) 1) 6))
        (Class|WBPAshSettings|Build :self sw)
        ${HANDLED})))`;
const LIST_KEYS = `(if (not ${HV("SubOpen")})
    (if ${ISKEY("Up")}
      (Class|WBPAshMenuBand|Nav :self ${HV("Band")} :Dir -1)
      ${HANDLED})
    (if ${ISKEY("Down")}
      (Class|WBPAshMenuBand|Nav :self ${HV("Band")} :Dir 1)
      ${HANDLED})
    (if (or ${ISKEY("Enter")} ${ISKEY("E")})
      (Class|WBPAshMenuBand|ChooseHot :self ${HV("Band")})
      ${HANDLED}))`;
const HUDCINE = on => `(bind hudActor (Utilities|Casting|CastToBP_HUD_Game :Object (HUD|GetHUD :self (Widget|GetOwningPlayer)))
    (:then
      (bind ashHud (Utilities|Casting|CastToWBP_AshHUD :Object (Class|BPHUDGame|GetHUD :self hudActor))
        (:then
          (Class|WBPAshHUD|SetCinematic :self ashHud :On ${on}))
        (:CastFailed)))
    (:CastFailed))`;

if (step("menus")) {
  await ensureVar(BPP("WBP_AshPauseMenu"), "GroupText", "text", null, "Array");
  await ensureVar(BPP("WBP_AshPauseMenu"), "TmpMax", "int");   // 10.10.: Spielerzahl der Welt (RefreshGroup)
  await ensureVar(BPP("WBP_AshPauseMenu"), "SubOpen", "bool");
  for (const b of ["WBP_AshMainMenu", "WBP_AshPauseMenu"]) await ensureVar(BPP(b), "Pending", "name");
  await ensureVar(BPP("WBP_AshMainMenu"), "WasBlocked", "bool");   // Fokus nur beim Übergang holen (09.10.)
  // Hauptmenü
  {
    const B = "WBP_AshMainMenu";
    for (const f of ["AshAskQuit", "AshHostStart"]) { /* Ereignisse im EventGraph */ }
    await writeEventsConfirm(BPP(B), `(event UserInterface|EventOnInitialized
  ; Weg A: ESRPG-Teile bleiben für Laden/Sitzungen/Vorschau, sichtbar ist das Band mit der eigenen Liste
  (Variables|Interaction|SetIsFocusable true)
  ${ROOT(MAINSW, 4, `(bind band (UserInterface|CreateWidget :Class "${CLS("WBP_AshMenuBand")}" :OwningPlayer (Widget|GetOwningPlayer)))
      ${SETV("Band", "band")}
      (bind s (CanvasPanel|AddChildtoCanvas :self rootCanvas :Content band))
      ${FULL("s", -10)}
      (Class|WBPAshMenuBand|Setup :self band :NewMenu self :Pause false)
      (bind save (Interfaces|BPIGameInstance|SaveandLoad|GetLastSingleplayerGameSaveBPI(Message) :self ${GI}))
      (if ${VALID("save")}
        ; „Automatisch gespeichert · 09.10. 15:32“ bzw. „<Name> · …“ (Abnahme me2 09.10.: „letzter Spielstand: Autosave“ war unklar)
        (bind (yy mo dd hh mi ss ms) (Math|DateTime|BreakDateTime :InDateTime (Class|BPGameSaveSession|GetDateTime :self save)))
        (bind nm (Class|BPGameSaveSession|GetSlotName :self save))
        (bind when ${CAT(STR("(Utilities|Text|ToText(Integer) :Value dd :MinimumIntegralDigits 2)"), '"."', STR("(Utilities|Text|ToText(Integer) :Value mo :MinimumIntegralDigits 2)"), '". "', STR("(Utilities|Text|ToText(Integer) :Value hh :MinimumIntegralDigits 2)"), '":"', STR("(Utilities|Text|ToText(Integer) :Value mi :MinimumIntegralDigits 2)"))})
        (bind who (select (Utilities|String|EqualExactly(String) nm "Autosave") ${STR(ST("me_autosave"))} nm))
        ${ITEM("Continue", ST("me_continue"), TXT(FMT("me_lastsave", "who", "when")))}
        (else
          ${ITEM("Continue", ST("me_continue"), ST("me_nosave"), "true")}))
      ${ITEM("New", ST("me_new"))}
      ${ITEM("Load", ST("me_load"))}
      ${ITEM("Coop", ST("me_coop"))}
      ${ITEM("Settings", ST("me_settings"))}
      ${ITEM("Quit", ST("me_quit"))}
      ${RESTYLE("self")}
      ; Laden (Abnahme me5 09.10.): Titel „EASY SURVIVAL RPG“ des ESRPG-Kastens (erstes Kind von VerticalBox_0) ausblenden; der
      ; Kasten bleibt rechts (Verschieben ins Band ließ ihn aus dem Bild rutschen), Ash-Schrift über RESTYLE beim Öffnen
      ${VIS("(Widget|Panel|GetChildAt :self (Widget|GetParent :self " + MAINSW + ") :Index 0)", "Collapsed")}
      (Variables|Default|SetWasBlocked true)
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AshWatch" :Time 0.2 :bLooping true)
      ${AGI(`(if (not (Utilities|Text|TextIsEmpty (Class|BPAshGameInstance|GetLastNetError :self agi)))
        (CallFunction|ShowError :Msg (Class|BPAshGameInstance|GetLastNetError :self agi))
        (Class|BPAshGameInstance|SetLastNetError :self agi :LastNetError ${TXT('""')}))`)}`)})

(event Custom|AshConfirmed
  ; OK im Abfrage-Kasten (Pending = AshQuitNow)
  (Game|QuitGame :SpecificPlayer (Widget|GetOwningPlayer)))

(event Custom|AshAskQuit
  ${MSG(ST("me_quit_ask"), "true", "AshQuitNow")})

(event Custom|AshHostStart
  ; Welt eröffnen: Sitzung (Spielerzahl aus BP_AshGameInstance), neuer Spielstand, Listen-Server-Start wie ESRPG BtnStartNewGameMP
  (bind agi (Utilities|Casting|CastToBP_AshGameInstance :Object ${GI}))
  (Online|Session|CreateSession (Widget|GetOwningPlayer) (Class|BPAshGameInstance|GetHostMaxPlayers :self agi)
    (:OnSuccess
      (Interfaces|BPIGameInstance|SaveAndLoad|CreateNewGameSaveSlotBPI(Message) :self ${GI} :SlotName "New Session" :IsMultiplayer true :NewPlayerData (CharacterSettings|GetNewPlayerData))
      (Interfaces|BPIGameInstance|LevelTransitions|StartNewGameBPI(Message) :self ${GI} :IsMultiplayer true))
    (:OnFailure
      (CallFunction|ShowError :Msg ${ST("net_lost")}))))`);
    await writeFn(BPP(B), "OnKeyDown", `(fn OnKeyDown (MyGeometry InKeyEvent)
  ; ↑/↓ Auswahl, Enter oder E wählen, Esc = Unterfenster zu bzw. Beenden-Abfrage; im Einstellungsfenster F Standardwerte, Q/E Reiter
  ${KEYNAME}
  ${SETTINGS_KEYS}
  (if ${ISKEY("Escape")}
    (if ${HV("SubOpen")}
      (CallFunction|CloseSub)
      (else
        (CallFunction|AshAskQuit)))
    ${HANDLED})
  ${LIST_KEYS}
  (return (Widget|EventReply|Unhandled)))`);
    await writeFn(BPP(B), "AshWatch", `(fn AshWatch ()
  ; ESRPG-Seiten: nur die Lade-Seite (MenuSwitcher 1 / SP 2) zeigt den ESRPG-Kasten; ESRPG-Zurück landet auf Seite 1/0 bzw. 3/0
  (bind ms (Switcher|GetActiveWidgetIndex :self ${MAINSW}))
  (bind sp (Switcher|GetActiveWidgetIndex :self (Variables|UI_MainMenu|GetSPMenuSwitcher)))
  (bind load (and (== ms 1) (== sp 2)))
  ; Tastatur: das Menü holt sich den Fokus nur beim Öffnen und wenn ein Unterfenster / die ESRPG-Lade-Seite zugeht – nicht
  ; dauernd. Sonst stiehlt im Editor-Play das Hauptmenü des zweiten Fensters dem Spiel-Fenster alle 0,2 s die Tastatur (09.10.)
  (bind blocked (or load ${HV("SubOpen")}))
  (if (and (not blocked) ${HV("WasBlocked")})
    (Widget|SetKeyboardFocus :self self))
  (Variables|Default|SetWasBlocked blocked)
  (if (and (== ms 1) (== sp 0))
    (Switcher|SetActiveWidgetIndex :self ${MAINSW} :Index 0))
  (if (== ms 3)
    (Switcher|SetActiveWidgetIndex :self ${MAINSW} :Index 0)
    (CallFunction|CloseSub))
  ${ROOT(MAINSW, 4, `(bind kids (Widget|Panel|GetAllChildren :self rootCanvas))
      ${VIS("(Utilities|Array|Get(acopy) kids 0)", `(select load "SelfHitTestInvisible" "Collapsed")`)}
      ${VIS("(Utilities|Array|Get(acopy) kids 1)", "Collapsed")}
      ${VIS("(Utilities|Array|Get(acopy) kids 2)", "Collapsed")}
      (if ${VALID(HV("Band"))}
        ${VIS(BANDLIST, `(select (or load ${HV("SubOpen")}) "Collapsed" "SelfHitTestInvisible")`)})`)})`);
    await writeFn(BPP(B), "MenuChosen", `(fn MenuChosen (ItemId)
  (switch name ItemId
    (:Continue
      (Interfaces|BPIGameInstance|LevelTransitions|ContinueGameBPI(Message) :self ${GI} :IsMultiplayer false))
    (:New
      (bind p (UserInterface|CreateWidget :Class "${CLS("WBP_AshCharacterPick")}" :OwningPlayer (Widget|GetOwningPlayer)))
      ${SETV("Pick", "p")}
      (CallFunction|MovetoCharacter)
      (CharacterSettings|CreateDefaultPreviewCharacter)
      (Class|WBPAshCharacterPick|Setup :self p :NewMenu self :NewHost false)
      (CallFunction|ShowSub :Sub p))
    (:HostPick
      (bind hp (UserInterface|CreateWidget :Class "${CLS("WBP_AshCharacterPick")}" :OwningPlayer (Widget|GetOwningPlayer)))
      ${SETV("Pick", "hp")}
      (CallFunction|MovetoCharacter)
      (CharacterSettings|CreateDefaultPreviewCharacter)
      (Class|WBPAshCharacterPick|Setup :self hp :NewMenu self :NewHost true)
      (CallFunction|ShowSub :Sub hp))
    (:Load
      (Switcher|SetActiveWidgetIndex :self ${MAINSW} :Index 1)
      (Switcher|SetActiveWidgetIndex :self (Variables|UI_MainMenu|GetSPMenuSwitcher) :Index 2)
      (Class|UILoadGameMenu|UpdateGameSaves :self (Variables|UI_MainMenu|GetLoadGameMenuSP) :GameSaveNames (Interfaces|BPIGameInstance|SaveandLoad|GetSingleplayerGameSavesBPI(Message) :self ${GI}))
      (Class|BFLAshUI|RestyleUserWidget :UserWidget (Variables|UI_MainMenu|GetLoadGameMenuSP) :KnownChild (Class|UILoadGameMenu|GetGameSaves :self (Variables|UI_MainMenu|GetLoadGameMenuSP)) :Seen ${HV("Seen")} :Scope "${SCOPE_WIN}")
      (Widget|SetText(Text) :self (Class|UIButton|GetBtnLabel :self (Class|UILoadGameMenu|GetBtnLoad :self (Variables|UI_MainMenu|GetLoadGameMenuSP))) :InText ${UP(ST("me_load"))})
      (Widget|SetText(Text) :self (Class|UIButton|GetBtnLabel :self (Class|UILoadGameMenu|GetBtnBack :self (Variables|UI_MainMenu|GetLoadGameMenuSP))) :InText ${UP(ST("me_back"))}))
    (:Coop
      (bind c (UserInterface|CreateWidget :Class "${CLS("WBP_AshSessions")}" :OwningPlayer (Widget|GetOwningPlayer)))
      ${SETV("Coop", "c")}
      (Class|WBPAshSessions|Setup :self c :NewMenu self)
      (CallFunction|ShowSub :Sub c))
    (:Settings
      (bind w (UserInterface|CreateWidget :Class "${CLS("WBP_AshSettings")}" :OwningPlayer (Widget|GetOwningPlayer)))
      ${SETV("SettingsWin", "w")}
      (CallFunction|ShowSub :Sub w))
    (:Quit
      (CallFunction|AshAskQuit))
    (:Default)))`);
    await writeFn(BPP(B), "ShowSub", `(fn ShowSub (Sub)
  ${ROOT(MAINSW, 4, `(bind s (CanvasPanel|AddChildtoCanvas :self rootCanvas :Content Sub))
      ${CENTERED("s", 20)}
      ${SETV("SubOpen", "true")}`)})`);
    await writeFn(BPP(B), "CloseSub", `(fn CloseSub ()
  (if ${VALID(HV("Pick"))}
    (Widget|RemovefromParent :self ${HV("Pick")}))
  (if ${VALID(HV("Coop"))}
    (Widget|RemovefromParent :self ${HV("Coop")}))
  (if ${VALID(HV("SettingsWin"))}
    (Widget|RemovefromParent :self ${HV("SettingsWin")}))
  ${SETV("SubOpen", "false")}
  (CallFunction|MovetoMenu))`);
    await writeFn(BPP(B), "PickClass", `(fn PickClass (Index)
  ; Eintrag Index aus BP_GameInstance.PlayerCharacterClasses (am Kind BP_AshGameInstance: Mann, Frau) – ESRPG ClassIndex + Vorschau
  (Variables|Customization|Class|SetClassIndex Index)
  (CharacterSettings|UpdateClass))`);
    await writeFn(BPP(B), "StartGame", `(fn StartGame ()
  ; Ladebildschirm vorher anlegen (26.10., Charakter-Erstellung): ESRPGs AddLoadingScreen legt ihn beim ersten Aufruf nur an, zeigt ihn nicht;
  ; StartNewGame öffnet die Karte aber erst auf OnShow -> Einzelspieler-Start blieb im Menü hängen
  (bind ls0 (Interfaces|BPIGameInstance|Game|AddLoadingScreenBPI(Message) :self ${GI} :PlayShowAnimation false :AnimationSpeed 1.0))
  (Interfaces|BPIGameInstance|SaveAndLoad|CreateNewGameSaveSlotBPI(Message) :self ${GI} :SlotName "New Game" :IsMultiplayer false :NewPlayerData (CharacterSettings|GetNewPlayerData))
  (Interfaces|BPIGameInstance|LevelTransitions|StartNewGameBPI(Message) :self ${GI} :IsMultiplayer false))`);
    await writeFn(BPP(B), "HostWorld", `(fn HostWorld ()
  ; 03.11. Koop: Ladebildschirm vorher anlegen (wie StartGame): ESRPG öffnet die Karte erst auf OnShow, sonst blieb „Welt eröffnen“
  ; mit fertiger Steam-Sitzung im Menü hängen (Host ohne „listen“, jeder weitere Klick „session already exists“)
  (Interfaces|BPIGameInstance|Game|AddLoadingScreenBPI(Message) :self ${GI} :PlayShowAnimation false :AnimationSpeed 1.0)
  (CallFunction|AshHostStart))`);
    await writeFn(BPP(B), "ShowError", `(fn ShowError (Msg)
  ; Fehlerkasten mit einer Zeile (ESRPG UI_MessageBox, restyled)
  ${MSG("Msg", "false", null)})`);
    await writeFn(BPP(B), "AshQuit", `(fn AshQuit ()
  (CallFunction|AshAskQuit))`);
    await compile(BPP(B));
  }

  // Pause (Welt läuft weiter, Ruling §20 Punkt 7)
  {
    const B = "WBP_AshPauseMenu";
    if (HAS_SAVE_RULE) console.log(`${TAG} HINWEIS: BFL_AshSave existiert – Speichern-Zweig mit CanSaveHere in add_menus.mjs nachtragen (Paket 8)`);
    await writeEventsConfirm(BPP(B), `(event UserInterface|EventOnInitialized
  ${ROOT(PAUSESW, 4, `(bind band (UserInterface|CreateWidget :Class "${CLS("WBP_AshMenuBand")}" :OwningPlayer (Widget|GetOwningPlayer)))
      ${SETV("Band", "band")}
      (bind s (CanvasPanel|AddChildtoCanvas :self rootCanvas :Content band))
      ${FULL("s", -10)}
      (Class|WBPAshMenuBand|Setup :self band :NewMenu self :Pause true)
      (bind host (Networking|IsServer))
      (bind mp (Interfaces|BPIGameInstance|Game|IsMultiplayerBPI(Message) :self ${GI}))
      ${ITEM("Resume", ST("me_resume"))}
      ${ITEM("Journal", ST("me_journal"))}
      ${ITEM("Map", ST("me_map"))}
      ${ITEM("Skills", ST("me_skills"))}
      ${ITEM("Settings", ST("me_settings"))}
      ; Speichern: Paket 8 (CanSaveHere) fehlt – Host speichert immer (Grundzeile), Gäste gedimmt
      ${ITEM("Save", ST("me_save"), `(select host ${ST("me_saverule")} ${ST("me_onlyhost")})`, "(not host)")}
      ${ITEM("Load", ST("me_load"), `(select host ${TXT('""')} ${ST("me_onlyhost")})`, "(not host)")}
      (Class|WBPAshMenuBand|AddGap :self band)
      ${ITEM("MainMenu", ST("me_mainmenu"))}
      ${ITEM("Quit", ST("me_quit"), `(select (and host mp) ${ST("me_quit_host")} ${TXT('""')})`)}
      ${RESTYLE("self")}
      (CallFunction|RefreshGroup)
      ; HUD unter dem Band ausblenden (vorhandene Funktion von WBP_AshHUD, nur aufgerufen)
      ${HUDCINE("true")}`)})

(event UserInterface|EventDestruct
  ${HUDCINE("false")})

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  ; ESRPG pausiert beim Öffnen (Einzelspiel) – sofort aufheben; ESRPG-Kasten nur für Speichern/Laden (Umschalter 2/3)
  (if (Game|IsGamePaused)
    (Game|SetGamePaused false))
  (bind ix (Switcher|GetActiveWidgetIndex :self ${PAUSESW}))
  ${ROOT(PAUSESW, 4, `(bind kids (Widget|Panel|GetAllChildren :self rootCanvas))
      ${VIS("(Utilities|Array|Get(acopy) kids 0)", "Collapsed")}
      ${VIS("(Utilities|Array|Get(acopy) kids 1)", `(select (>= ix 2) "SelfHitTestInvisible" "Collapsed")`)}
      ${VIS("(Utilities|Array|Get(acopy) kids 2)", "Collapsed")}
      (if ${VALID(HV("Band"))}
        ${VIS(BANDLIST, `(select (>= ix 2) "Collapsed" "SelfHitTestInvisible")`)})`)})

(event Custom|AshConfirmed
  ; OK im Abfrage-Kasten: Pending = AshQuitNow oder AshMainNow
  (if (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) ${HV("Pending")}) "AshMainNow")
    (if (and (Interfaces|BPIGameInstance|Game|IsMultiplayerBPI(Message) :self ${GI}) (Networking|IsServer))
      (Online|Session|DestroySession (Widget|GetOwningPlayer)
        (:OnSuccess
          (CallFunction|AshToMainMenu))
        (:OnFailure
          (CallFunction|AshToMainMenu)))
      (else
        (CallFunction|AshToMainMenu)))
    (else
      (CallFunction|AshQuitGame))))

(event Custom|AshAskQuit
  ${MSG(ST("me_quit_ask"), "true", "AshQuitNow")})

(event Custom|AshMainNow
  ; wie ESRPG QuitToMainMenu: Host im Koop beendet die Sitzung
  (if (and (Interfaces|BPIGameInstance|Game|IsMultiplayerBPI(Message) :self ${GI}) (Networking|IsServer))
    (Online|Session|DestroySession (Widget|GetOwningPlayer)
      (:OnSuccess
        (CallFunction|AshToMainMenu))
      (:OnFailure
        (CallFunction|AshToMainMenu)))
    (else
      (CallFunction|AshToMainMenu))))

(event Custom|AshAskMain
  ${MSG(ST("me_main_ask"), "true", "AshMainNow")})`);
    await writeFn(BPP(B), "MenuChosen", `(fn MenuChosen (ItemId)
  (switch name ItemId
    (:Resume
      (Interfaces|BPIPlayer|HUD|ClosePauseMenuBPI(Message) :self (Widget|GetOwningPlayer)))
    (:Journal
      ${HUDWIN("Tagebuch")})
    (:Map
      ${HUDWIN("Karte")})
    (:Skills
      ${HUDWIN("Fertigkeiten")})
    (:Settings
      (bind w (UserInterface|CreateWidget :Class "${CLS("WBP_AshSettings")}" :OwningPlayer (Widget|GetOwningPlayer)))
      ${SETV("SettingsWin", "w")}
      ${SETV("SubOpen", "true")}
      ${ROOT(PAUSESW, 4, `(bind s (CanvasPanel|AddChildtoCanvas :self rootCanvas :Content w))
      ${CENTERED("s", 20)}`)})
    (:Save
      (Switcher|SetActiveWidgetIndex :self ${PAUSESW} :Index 2)
      (if (Interfaces|BPIGameInstance|Game|IsSingleplayerBPI(Message) :self ${GI})
        (Class|UISaveGameMenu|UpdateGameSaves :self (Variables|UI_PauseMenu|GetSaveGameMenu) :GameSaveNames (Interfaces|BPIGameInstance|SaveandLoad|GetSingleplayerGameSavesBPI(Message) :self ${GI}))
        (else
          (Class|UISaveGameMenu|UpdateGameSaves :self (Variables|UI_PauseMenu|GetSaveGameMenu) :GameSaveNames (Interfaces|BPIGameInstance|SaveandLoad|GetMultiplayerGameSavesBPI(Message) :self ${GI})))))
    (:Load
      (Switcher|SetActiveWidgetIndex :self ${PAUSESW} :Index 3)
      (if (Interfaces|BPIGameInstance|Game|IsSingleplayerBPI(Message) :self ${GI})
        (Class|UILoadGameMenu|UpdateGameSaves :self (Variables|UI_PauseMenu|GetLoadGameMenu) :GameSaveNames (Interfaces|BPIGameInstance|SaveandLoad|GetSingleplayerGameSavesBPI(Message) :self ${GI}))
        (else
          (Class|UILoadGameMenu|UpdateGameSaves :self (Variables|UI_PauseMenu|GetLoadGameMenu) :GameSaveNames (Interfaces|BPIGameInstance|SaveandLoad|GetMultiplayerGameSavesBPI(Message) :self ${GI}))))
      (Class|BFLAshUI|RestyleUserWidget :UserWidget (Variables|UI_PauseMenu|GetLoadGameMenu) :KnownChild (Class|UILoadGameMenu|GetGameSaves :self (Variables|UI_PauseMenu|GetLoadGameMenu)) :Seen ${HV("Seen")} :Scope "${SCOPE_WIN}")
      (Widget|SetText(Text) :self (Class|UIButton|GetBtnLabel :self (Class|UILoadGameMenu|GetBtnLoad :self (Variables|UI_PauseMenu|GetLoadGameMenu))) :InText ${UP(ST("me_load"))})
      (Widget|SetText(Text) :self (Class|UIButton|GetBtnLabel :self (Class|UILoadGameMenu|GetBtnBack :self (Variables|UI_PauseMenu|GetLoadGameMenu))) :InText ${UP(ST("me_back"))}))
    (:MainMenu
      (CallFunction|AshAskMain))
    (:Quit
      (CallFunction|AshAskQuit))
    (:Default)))`);
    await writeFn(BPP(B), "OnKeyDown", `(fn OnKeyDown (MyGeometry InKeyEvent)
  ; Esc: Einstellungen zu bzw. Pause zu (wie ESRPG); ↑/↓ Enter/E in der Liste; im Einstellungsfenster F, Q/E
  ${KEYNAME}
  (if (and ${HV("SubOpen")} (not ${VALID(HV("SettingsWin"))}))
    ${SETV("SubOpen", "false")})
  (if (and ${HV("SubOpen")} ${VALID(HV("SettingsWin"))})
    (if (not ${VALID("(Widget|GetParent :self " + HV("SettingsWin") + ")")})
      ${SETV("SubOpen", "false")}))
  ${SETTINGS_KEYS}
  (if ${ISKEY("Escape")}
    (if ${HV("SubOpen")}
      (Widget|RemovefromParent :self ${HV("SettingsWin")})
      ${SETV("SubOpen", "false")}
      (else
        (Interfaces|BPIPlayer|HUD|ClosePauseMenuBPI(Message) :self (Widget|GetOwningPlayer))))
    ${HANDLED})
  ${LIST_KEYS}
  (return (Widget|EventReply|Handled)))`);
    await writeFn(BPP(B), "RefreshGroup", `(fn RefreshGroup ()
  ; Gruppe · n von m: Name, Host-Zeichen, Ort (BFL_AshUI.GetPlaceName); freie Plätze bis zur Spielerzahl der Welt
  ; (BP_AshGameState.AshMaxPlayers, vom Host gesetzt; 0 = unbekannt -> 4)
  (Utilities|Array|Clear ${HV("GroupText")})
  (bind players (Class|GameStateBase|GetPlayerArray :self (Game|GetGameState)))
  (Variables|Default|SetTmpMax 4)
  (for i (range (Utilities|Array|Length players))
    (bind ps (Utilities|Array|Get(acopy) players i))
    (bind pawn (PlayerState|GetPawn :self ps))
    ; Name: AC_AshFigur.FigurName der Figur, sonst Steam-Name (26.10., Spiegel in add_figur_menu.mjs spielerliste)
    (bind fig (select ${VALID("pawn")} (Class|ACAshFigur|GetFigurName :self (Utilities|Casting|CastToAC_AshFigur :Object (Actor|GetComponentbyClass :self pawn :ComponentClass "/Game/Ash/Characters/Player/Figur/AC_AshFigur.AC_AshFigur_C"))) ""))
    (bind name (select (> (Utilities|String|Len fig) 0) fig (PlayerState|GetPlayerName :self ps)))
    (bind who ${CAT("name", `(select (== i 0) ${CAT('" · "', STR(ST("me_host")))} "")`)})
    (if ${VALID("pawn")}
      (Utilities|Array|Add ${HV("GroupText")} ${TXT(CAT("who", '"  —  "', STR("(Class|BFLAshUI|GetPlaceName :Location (Transformation|GetActorLocation :self pawn))")))})
      (else
        (Utilities|Array|Add ${HV("GroupText")} ${TXT("who")}))))
  ; Spielerzahl zuletzt (der Typ-Test verzweigt; danach darf nichts mehr folgen)
  (bind gs (Utilities|Casting|CastToBP_AshGameState :Object (Game|GetGameState))
    (:then
      (if (> (Class|BPAshGameState|GetAshMaxPlayers :self gs) 0)
        (Variables|Default|SetTmpMax (Class|BPAshGameState|GetAshMaxPlayers :self gs)))
      (for j (range (Utilities|Array|Length players) (Variables|Default|GetTmpMax))
        (Utilities|Array|Add ${HV("GroupText")} ${ST("me_free")}))
      (Class|WBPAshMenuBand|SetGroup :self ${HV("Band")} :Rows ${HV("GroupText")} :Title ${TXT(FMT("me_group_n", ISTR("(Utilities|Array|Length players)"), ISTR("(Variables|Default|GetTmpMax)")))}))
    (:CastFailed
      (for j (range (Utilities|Array|Length players) (Variables|Default|GetTmpMax))
        (Utilities|Array|Add ${HV("GroupText")} ${ST("me_free")}))
      (Class|WBPAshMenuBand|SetGroup :self ${HV("Band")} :Rows ${HV("GroupText")} :Title ${TXT(FMT("me_group_n", ISTR("(Utilities|Array|Length players)"), ISTR("(Variables|Default|GetTmpMax)")))}))))`);
    await writeFn(BPP(B), "AshToMainMenu", `(fn AshToMainMenu ()
  (Interfaces|BPIGameInstance|LevelTransitions|OpenMainMenuLevelBPI(Message) :self ${GI}))`);
    await writeFn(BPP(B), "AshQuitGame", `(fn AshQuitGame ()
  (Game|QuitGame :SpecificPlayer (Widget|GetOwningPlayer)))`);
    await writeFn(BPP(B), "Ask", `(fn Ask (Msg Event)
  ${MSG("Msg", "true", null)})`);
    await compile(BPP(B));
  }

  // Koop: Kasten 960 px mit der ESRPG-Sitzungsliste (umgehängt), Eigene Welt eröffnen
  {
    const B = "WBP_AshSessions", E = n => WV(B, n);
    await writeFn(BPP(B), "Setup", `(fn Setup (NewMenu)
  ${STYLE}
  ${SETV("Menu", "NewMenu")}
  (Appearance|SetBrush :self ${E("Frame")} :InBrush ${BRUSH("WindowOpaque")})
  (Widget|SetText(Text) :self ${E("TitleText")} :InText ${UP(ST("coop_title"))})
  ${STYLE_TEXT(E("TitleText"), "Titel", "31.0", "sText")}
  (Widget|SetText(Text) :self ${E("LaterText")} :InText ${ST("coop_later")})
  ${STYLE_TEXT(E("LaterText"), "Fliess", "15.0", "sTextDim")}
  ${BTNTEXT(E, "BackBtn", "me_back")}
  ${BTNTEXT(E, "HostBtn", "coop_host", "sGold")}
  (if ${VALID("NewMenu")}
    (bind sm (Class|UIMainMenu|GetSessionsMenu :self NewMenu))
    (Widget|RemovefromParent :self sm)
    (Widget|Panel|AddChild :self ${E("ListSlot")} :Content sm)
    ${RESTYLE("sm")}
    ; ESRPG-Suchfeld (Anzahl), LAN-Häkchen und eigener ESRPG-Zurück-Knopf: im Ash-Kasten nicht gebraucht
    ${VIS("(Widget|GetParent :self (Class|UISessionsMenu|GetSessionsCountBox :self sm))", "Collapsed")}
    ${VIS("(Widget|GetParent :self (Class|UISessionsMenu|GetLanCheckBox :self sm))", "Collapsed")}
    ${VIS("(Class|UISessionsMenu|GetBtnBack :self sm)", "Collapsed")}
    (Class|UISessionsMenu|TrytoFindSessions :self sm)))`);
    await writeFn(BPP(B), "ClickBack", `(fn ClickBack ()
  (if ${VALID(HV("Menu"))}
    (Class|WBPAshMainMenu|CloseSub :self ${HV("Menu")})))`);
    await writeFn(BPP(B), "ClickHost", `(fn ClickHost ()
  (bind h (UserInterface|CreateWidget :Class "${CLS("WBP_AshHostWorld")}" :OwningPlayer (Widget|GetOwningPlayer)))
  (Class|WBPAshHostWorld|Setup :self h :NewMenu ${HV("Menu")})
  (if ${VALID(HV("Menu"))}
    (Class|WBPAshMainMenu|CloseSub :self ${HV("Menu")})
    (Class|WBPAshMainMenu|ShowSub :self ${HV("Menu")} :Sub h)))`);
    await bindEv(BPP(B), "BackBtn", "ClickBack");
    await bindEv(BPP(B), "HostBtn", "ClickHost");
    await compile(BPP(B));
  }

  // Welt eröffnen (Spieler 2–4, Tageslänge 30/60/90, Wetter-Häufigkeit, Sturm -> BP_AshGameInstance)
  {
    const B = "WBP_AshHostWorld", E = n => WV(B, n);
    await writeFn(BPP(B), "Setup", `(fn Setup (NewMenu)
  ${STYLE}
  ${SETV("Menu", "NewMenu")}
  (Appearance|SetBrush :self ${E("Frame")} :InBrush ${BRUSH("WindowOpaque")})
  (Widget|SetText(Text) :self ${E("TitleText")} :InText ${UP(ST("host_title"))})
  ${STYLE_TEXT(E("TitleText"), "Titel", "31.0", "sText")}
  ${["host_players", "host_day", "host_weather", "host_storm"].map((k, i) => `(Widget|SetText(Text) :self ${E(`L${i}`)} :InText ${ST(k)})
  ${STYLE_TEXT(E(`L${i}`), "Fliess", "19.0", "sText")}
  (Class|BFLAshUI|RestyleButton :Button ${E(`B${i}`)})`).join("\n  ")}
  ${BTNTEXT(E, "BackBtn", "me_back")}
  ${BTNTEXT(E, "StartBtn", "host_start", "sGold")}
  ${SETV("Players", "4")}
  ${SETV("DayLen", "60")}
  ${SETV("Weather", "1")}
  ${SETV("Storm", "true")}
  ${AGI(`${SETV("Players", "(Class|BPAshGameInstance|GetHostMaxPlayers :self agi)")}
      ${SETV("DayLen", "(Class|BPAshGameInstance|GetHostDayLength :self agi)")}
      ${SETV("Weather", "(Class|BPAshGameInstance|GetHostWeather :self agi)")}
      ${SETV("Storm", "(Class|BPAshGameInstance|GetHostStorm :self agi)")}`, "(CallFunction|Refresh)")})`);
    await writeFn(BPP(B), "Refresh", `(fn Refresh ()
  ${STYLE}
  (Widget|SetText(Text) :self ${E("V0")} :InText ${TXT(ISTR(HV("Players")))})
  (Widget|SetText(Text) :self ${E("V1")} :InText ${TXT(FMT("host_min", ISTR(HV("DayLen"))))})
  (Widget|SetText(Text) :self ${E("V2")} :InText (select (== ${HV("Weather")} 0) ${ST("opt_rare")} (select (== ${HV("Weather")} 2) ${ST("opt_often")} ${ST("opt_normal")})))
  (Widget|SetText(Text) :self ${E("V3")} :InText (select ${HV("Storm")} ${ST("opt_on")} ${ST("opt_off")}))
  ${[0, 1, 2, 3].map(i => STYLE_TEXT(E(`V${i}`), "FliessFett", "19.0", "sGold")).join("\n  ")})`);
    await writeFn(BPP(B), "ClickPlayers", `(fn ClickPlayers ()
  ${SETV("Players", `(select (>= ${HV("Players")} 4) 2 (+ ${HV("Players")} 1))`)}
  (CallFunction|Refresh))`);
    await writeFn(BPP(B), "ClickDay", `(fn ClickDay ()
  ${SETV("DayLen", `(select (>= ${HV("DayLen")} 90) 30 (+ ${HV("DayLen")} 30))`)}
  (CallFunction|Refresh))`);
    await writeFn(BPP(B), "ClickWeather", `(fn ClickWeather ()
  ${SETV("Weather", `(Math|Integer|%(Integer) (+ ${HV("Weather")} 1) 3)`)}
  (CallFunction|Refresh))`);
    await writeFn(BPP(B), "ClickStorm", `(fn ClickStorm ()
  ${SETV("Storm", `(not ${HV("Storm")})`)}
  (CallFunction|Refresh))`);
    await writeFn(BPP(B), "ClickStart", `(fn ClickStart ()
  ; Welt-Werte merken (BP_AshGameInstance; Übergabe an den Wettermanager nach dem Laden: offen, siehe Bericht)
  ${AGI(`(Class|BPAshGameInstance|SetHostMaxPlayers :self agi :HostMaxPlayers ${HV("Players")})
      (Class|BPAshGameInstance|SetHostDayLength :self agi :HostDayLength ${HV("DayLen")})
      (Class|BPAshGameInstance|SetHostWeather :self agi :HostWeather ${HV("Weather")})
      (Class|BPAshGameInstance|SetHostStorm :self agi :HostStorm ${HV("Storm")})`, `(Widget|RemovefromParent :self self)
      (if ${VALID(HV("Menu"))}
        (Class|WBPAshMainMenu|MenuChosen :self ${HV("Menu")} :ItemId "HostPick"))`)})`);
    await writeFn(BPP(B), "ClickBack", `(fn ClickBack ()
  (Widget|RemovefromParent :self self)
  (if ${VALID(HV("Menu"))}
    (Class|WBPAshMainMenu|MenuChosen :self ${HV("Menu")} :ItemId "Coop")))`);
    for (const [w, f] of [["B0", "ClickPlayers"], ["B1", "ClickDay"], ["B2", "ClickWeather"], ["B3", "ClickStorm"], ["BackBtn", "ClickBack"], ["StartBtn", "ClickStart"]]) await bindEv(BPP(B), w, f);
    await compile(BPP(B));
  }

  // Slice-Ende (§19): Welt ~20 % + Blur 3 px + Vignette; 0,5 s Titel, 1 s Siegel, 2 s Text, 3 s Knöpfe
  {
    const B = "WBP_AshSliceEnd", E = n => WV(B, n);
    await writeEvents(BPP(B), `(event UserInterface|EventConstruct
  ${STYLE}
  ${TINT(E("Shade"), '"(R=0.0,G=0.0,B=0.0,A=0.8)"')}
  ${SETBRUSH(E("Vignette"), "Vignette")}
  ${SETBRUSH(E("Seal"), "Medallion")}
  (Widget|SetText(Text) :self ${E("TitleText")} :InText ${UP(ST("end_title"))})
  ${STYLE_TEXT(E("TitleText"), "Titel", "46.0", "sGold")}
  (Widget|SetText(Text) :self ${E("Line1")} :InText ${ST("end_open")})
  ${STYLE_TEXT(E("Line1"), "Erzaehl", "29.0", "sText")}
  (Widget|SetText(Text) :self ${E("Thanks")} :InText ${ST("end_thanks")})
  ${STYLE_TEXT(E("Thanks"), "Erzaehl", "29.0", "sGold")}
  ${BTNTEXT(E, "FeedbackBtn", "end_feedback", "sGold")}
  ${BTNTEXT(E, "ContinueBtn", "end_continue")}
  ${BTNTEXT(E, "MainBtn", "me_mainmenu")}
  (Widget|SetText(Text) :self ${E("HintText")} :InText ${ST("end_hint")})
  ${STYLE_TEXT(E("HintText"), "Fliess", "14.0", "sTextDim")}
  ${["TitleText", "SealBox", "Lines", "Buttons", "HintText"].map(n => `(Widget|SetRenderOpacity :self ${E(n)} :InOpacity 0.0)`).join("\n  ")}
  ${SETV("T", "(Utilities|Time|GetRealTimeSeconds)")}
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Reveal" :Time 0.05 :bLooping true)
  (Class|PlayerController|SetShowMouseCursor :self (Widget|GetOwningPlayer) :bShowMouseCursor true)
  (Input|SetInputModeUIOnly (Widget|GetOwningPlayer))
  (bind gs (Utilities|Casting|CastToBP_AshGameState :Object (Game|GetGameState))
    (:then
      ${SETV("Url", "(Class|BPAshGameState|GetSliceFeedbackUrl :self gs)")}
      (if (Class|BPAshGameState|GetLeaderSpared :self gs)
        (Widget|SetText(Text) :self ${E("Line1")} :InText ${ST("end_spared")})
        (else
          (if (Class|BPAshGameState|GetLeaderKilled :self gs)
            (Widget|SetText(Text) :self ${E("Line1")} :InText ${ST("end_killed")})))))
    (:CastFailed)))`);
    await writeFn(BPP(B), "Reveal", `(fn Reveal ()
  ; Zeit seit dem Öffnen in Echtzeit (T = Startzeit; der Zeitgeber feuert bei wenigen Bildern je Sekunde seltener als 20×/s)
  (bind t (- (Utilities|Time|GetRealTimeSeconds) ${HV("T")}))
  (Widget|SetRenderOpacity :self ${E("TitleText")} :InOpacity ${CLAMP01("(/ (- t 0.5) 0.5)")})
  (Widget|SetRenderOpacity :self ${E("SealBox")} :InOpacity ${CLAMP01("(/ (- t 1.0) 0.6)")})
  (Widget|SetRenderOpacity :self ${E("Lines")} :InOpacity ${CLAMP01("(/ (- t 2.0) 0.6)")})
  (Widget|SetRenderOpacity :self ${E("Buttons")} :InOpacity ${CLAMP01("(/ (- t 3.0) 0.6)")})
  (Widget|SetRenderOpacity :self ${E("HintText")} :InOpacity ${CLAMP01("(/ (- t 3.0) 0.6)")})
  (if (> t 4.0)
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "Reveal")))`);
    await writeFn(BPP(B), "ClickFeedback", `(fn ClickFeedback ()
  (Utilities|Platform|LaunchURL :URL ${HV("Url")}))`);
    await writeFn(BPP(B), "ClickContinue", `(fn ClickContinue ()
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "Reveal")
  (Class|PlayerController|SetShowMouseCursor :self (Widget|GetOwningPlayer) :bShowMouseCursor false)
  (Input|SetInputModeGameOnly (Widget|GetOwningPlayer))
  (Widget|RemovefromParent :self self))`);
    await writeFn(BPP(B), "ClickMainMenu", `(fn ClickMainMenu ()
  (Interfaces|BPIGameInstance|LevelTransitions|OpenMainMenuLevelBPI(Message) :self ${GI}))`);
    for (const [w, f] of [["FeedbackBtn", "ClickFeedback"], ["ContinueBtn", "ClickContinue"], ["MainBtn", "ClickMainMenu"]]) await bindEv(BPP(B), w, f);
    await compile(BPP(B));
  }

}
if (step("menus") || step("loading")) {
  // Ladebildschirm: ESRPG-Kind mit den drei Ladebildern (Klassenwerte RandomImages/RandomTips aus setup_menus.py), Stil-Pass
  {
    const B = "WBP_AshLoadingScreen";
    await ensureFn(BPP(B), "FitImage");
    await writeFn(BPP(B), "FitImage", `(fn FitImage ()
  ; Ladebild ganz und unverzerrt über den ganzen Schirm (Abnahme me4 09.10.: „wie das Original, nur auf die Auflösung skaliert“):
  ; ESRPG zeigt es als Streifen zwischen zwei schwarzen Balken. Der Rahmen ImageBorder füllt jetzt den Canvas, das Bild steckt in
  ; einer ScaleBox „ScaleToFill“ (10.10., Nachtest me4: ganzer Schirm, Überstand abgeschnitten), der obere Balken (UpperBarBorder, drittes Kind) entfällt; Tipp-Leiste unten bleibt
  (bind img (Variables|Widget|GetLoadingScreenImage))
  (bind ib (Utilities|Casting|CastToBorder :Object (Widget|GetParent :self img))
    (:then
      (bind sb (Utilities|Casting|CastToScaleBox :Object (Game|ConstructObjectfromClass :Class "/Script/UMG.ScaleBox" :self self))
        (:then
          (Class|ScaleBox|SetStretch :self sb :Stretch "ScaleToFill")
          (Widget|RemovefromParent :self img)
          (Widget|Panel|AddChild :self sb :Content img)
          (Widget|Panel|AddChild :self ib :Content sb)
          (bind s (Slot|SlotasCanvasSlot :Widget ib))
          (Layout|CanvasSlot|SetAnchors :self s :InAnchors (Utilities|Struct|MakeAnchors :Minimum ${V2(0, 0)} :Maximum ${V2(1, 1)}))
          (Layout|CanvasSlot|SetOffsets :self s :InOffset (Utilities|Struct|MakeMargin 0.0 0.0 0.0 0.0))
          ${VIS("(Widget|Panel|GetChildAt :self (Widget|GetParent :self ib) :Index 2)", "Collapsed")})
        (:CastFailed)))
    (:CastFailed)))`);
    await writeEvents(BPP(B), `(event UserInterface|EventOnInitialized
  ; je Ladevorgang ein zufälliges Bild (Wald, Archiv, Gebirge) und ein Tipp aus ST_Ash_UI
  ${STYLE}
  (CallFunction|RandomizeWidget)
  (CallFunction|FitImage)
  (Class|BFLAshUI|Restyle :Root (Class|BFLAshUI|FindRoot :Widget (Variables|Widget|GetTipTextLabel)) :Seen ${HV("Seen")} :Scope "${SCOPE_WIN}")
  ${STYLE_TEXT("(Variables|Widget|GetTipTextLabel)", "Fliess", "21.0", "sText")}
  ${VIS("(Widget|Panel|GetChildAt :self (Widget|GetParent :self (Variables|Widget|GetTipTextLabel)) :Index 0)", "Collapsed")}
  ${VIS("(Variables|Widget|GetTipTextLabel)", "HitTestInvisible")})`);
    await compile(BPP(B));
  }
}

// ---------- 4) Spielinstanz, Hauptmenü-HUD, Einstellungen, Spielzustand ----------
if (step("core")) {
  const AGIP = CORE("BP_AshGameInstance");
  // 03.11. Koop: Steam-Einladung angenommen / „Spiel beitreten“ (Advanced Sessions, Elternklasse per Tools/koop_einladung.py);
  // wie ESRPG UI_MainMenu Beitreten, eigene Sitzung vorher beenden (gleicher Text wie Tools/koop_einladung.mjs)
  const JOIN = `(Online|Session|JoinSession pc SessionToJoin
        (:OnSuccess
          (Interfaces|BPIGameInstance|Game|AddLoadingScreenBPI(Message) :self self :PlayShowAnimation true :AnimationSpeed 1.0)
          (Interfaces|BPIGameInstance|LevelTransitions|SetGameStartedBPI(Message) self true true))
        (:OnFailure
          ${SETV("LastNetError", ST("net_lost"))}))`;
  const INVITE_EVENT = `
(event AdvancedFriends|EventOnSessionInviteAccepted (LocalPlayerNum PersonInvited SessionToJoin)
  (bind pc (Game|GetPlayerController LocalPlayerNum))
  (bind menus (Widget|GetAllWidgetsOfClass "/Game/EasySurvivalRPG/Blueprints/UserInterface/Menus/UI_MainMenu.UI_MainMenu_C" false))
  (if (> (Utilities|Array|Length menus) 0)
    (Interfaces|BPIGameInstance|SaveandLoad|SetTransferPlayerDataBPI(Message) self (CharacterSettings|GetNewPlayerData :self (Utilities|Casting|CastToUI_MainMenu (Utilities|Array|Get(acopy) menus 0)))))
  (Online|Session|DestroySession pc
    (:OnSuccess
      ${JOIN})
    (:OnFailure
      ${JOIN})))`;
  // Override-Graph frisch anlegen: nach einem zweiten Schreiben mit mehreren return-Knoten ließ der DSL keine Variablen-Knoten
  // mehr zu („GetLoadingScreen does not exist“, 08.10.). Nur wenn die Funktion in diesem Lauf auch geschrieben wird (10.10.: ein
  // ONLYFN-Lauf für eine andere Funktion ließ sie leer zurück → ESRPG-Ladebildschirm)
  if (!ONLYFN || ONLYFN.includes("BP_AshGameInstance.AddLoadingScreen")) editorPy(`import unreal
bel = unreal.BlueprintEditorLibrary
bp = unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance")
bel.remove_function_graph(bp, "AddLoadingScreen")
bel.add_function_override(bp, "AddLoadingScreen")
`, "gi_override");
  await writeFn(AGIP, "AddLoadingScreen", `(fn AddLoadingScreen (PlayShowAnimation AnimationSpeed)
  ; wie ESRPG BP_GameInstance.AddLoadingScreen, aber mit WBP_AshLoadingScreen (Ladebilder Wald/Archiv/Gebirge)
  (bind cur (Variables|State|GetLoadingScreen))
  (if (not ${VALID("cur")})
    (bind ls (UserInterface|CreateWidget :Class "${CLS("WBP_AshLoadingScreen")}"))
    (Variables|State|SetLoadingScreen ls)
    (return ls)
    (else
      (if (not (Appearance|IsinViewport :self cur))
        (bind ls2 (UserInterface|CreateWidget :Class "${CLS("WBP_AshLoadingScreen")}"))
        (Variables|State|SetLoadingScreen ls2)
        (UserInterface|Viewport|AddtoViewport :self ls2 :ZOrder 100))
      (bind now (Variables|State|GetLoadingScreen))
      (if PlayShowAnimation
        (Class|UILoadingScreen|SetAnimationSpeed :self now :AnimationSpeed AnimationSpeed)
        (Class|UILoadingScreen|PlayShowLoadingScreen :self now))
      (return now))))`);
  await writeEvents(AGIP, `(event EventNetworkError (FailureType bIsServer)
  ; Verbindungsfehler beim Gast: Merker für den Kasten im Hauptmenü, zurück ins Hauptmenü
  (if (not bIsServer)
    ${SETV("LastNetError", `(select (Utilities|Enum|Equal(Enum) FailureType (Utilities|Enum|LiteralenumENetworkFailure "ConnectionLost")) ${ST("net_host_left")} ${ST("net_lost")})`)}
    (LevelTransitions|OpenMainMenuLevel)))

(event EventTravelError (FailureType)
  ${SETV("LastNetError", ST("net_lost"))}
  (LevelTransitions|OpenMainMenuLevel))
${INVITE_EVENT}`);
  await call("set_variable_instance_editable", { blueprint: { refPath: AGIP }, variable_name: "LastNetError", instance_editable: true });
  await compile(AGIP);

  const HM = CORE("BP_AshHUD_MainMenu");
  await writeEvents(HM, `(event EventBeginPlay
  ; wie ESRPG BP_HUD_MainMenu, aber mit WBP_AshMainMenu
  (bind pc (Variables|HUD|GetPlayerOwner))
  (bind w (UserInterface|CreateWidget :Class "${CLS("WBP_AshMainMenu")}" :OwningPlayer pc))
  (UserInterface|Viewport|AddtoViewport :self w)
  (Input|SetInputModeUIOnly pc)
  (Class|PlayerController|SetShowMouseCursor :self pc :bShowMouseCursor true))`);
  await compile(HM);

  // BFL_AshSettings: ein Zugang je Zeile (Schlüssel = ST_Ash_UI-Name), Felder in BP_AshSettingsSave
  const BFLS = CORE("BFL_AshSettings");
  const SAVEGET = f => `(Class|BPAshSettingsSave|Get${f} :self s)`;
  await writeFn(BFLS, "GetAshValue", `(fn GetAshValue (Key)
  (bind s (CallFunction|LoadSettings))
  ${SWITCH("Key", k => {
    const d = SET[k];
    if (k === "set_density") return `(bind dd (CallFunction|GetHudDensity))
      (return (select (Utilities|Enum|Equal(Enum) dd ${DLIT("Schlank")}) 1.0 (select (Utilities|Enum|Equal(Enum) dd ${DLIT("Aus")}) 2.0 0.0)))`;
    if (k === "set_lumen") return `(bind lon (CallFunction|IsLumenOn))
      (return (select lon 1.0 0.0))`;
    if (d.kind === "bool") return `(return (select ${SAVEGET(d.field)} 1.0 0.0))`;
    if (d.kind === "int") return `(return (Math|Conversions|ToFloat(Integer) ${SAVEGET(d.field)}))`;
    if (d.kind === "lang") return `(return (select (Utilities|String|EqualExactly(String) ${SAVEGET(d.field)} "en") 1.0 0.0))`;
    return `(return ${SAVEGET(d.field)})`;
  }, "(return 0.0)")})`);
  await writeFn(BFLS, "SetAshValue", `(fn SetAshValue (Key Value)
  ; merken (Slot AshSettings) und sofort anwenden; HUD-Dichte und Lumen über ihre vorhandenen Setter
  (bind s (CallFunction|LoadSettings))
  (bind n (Math|Float|Round Value))
  ${SWITCH("Key", k => {
    const d = SET[k];
    if (k === "set_density") return `(CallFunction|SetHudDensity :Density (select (== n 1) ${DLIT("Schlank")} (select (== n 2) ${DLIT("Aus")} ${DLIT("Voll")})))
      (return)`;
    if (k === "set_lumen") return `(CallFunction|SetLumenOn :bOn (> Value 0.5))
      (return)`;
    if (d.kind === "bool") return `(Class|BPAshSettingsSave|Set${d.field} (> Value 0.5) s)`;
    if (d.kind === "int") return `(Class|BPAshSettingsSave|Set${d.field} n s)`;
    if (d.kind === "lang") return `(Class|BPAshSettingsSave|Set${d.field} (select (== n 1) "en" "de") s)`;
    return `(Class|BPAshSettingsSave|Set${d.field} Value s)`;
  })}
  (SaveGame|SaveGameToSlot s "AshSettings")
  (CallFunction|ApplyAshValues))`);
  await writeFn(BFLS, "ApplyAshValues", `(fn ApplyAshValues ()
  ; Sichtfeld je Sicht an AC_AshCameraMode der eigenen Figur (wirkt beim nächsten Kamera-Takt)
  ; ponytail: Kompass/Zahlen/Textgröße/Hinweise/Untertitel/Autospeichern werden gespeichert; ihre Wirkung hängt an
  ; WBP_AshHUD (Task 5), ESRPG-Einstellungen und dem Himmels-Treiber und wird dort nachgezogen (Bericht Task 6, offene Punkte)
  (bind s (CallFunction|LoadSettings))
  ; Render-Auflösung (19.10.): Stufe -> r.ScreenPercentage, je Rechner
  (bind rs ${SAVEGET("AshRenderScale")})
  (Development|ExecuteConsoleCommand :Command ${RENDER_PCT.slice(1).reduceRight((acc, p, i) => `(select (== rs ${i + 1}) "r.ScreenPercentage ${p}" ${acc})`, `"r.ScreenPercentage ${RENDER_PCT[0]}"`)})
  ; Sprache (19.10.): nur im Spiel selbst (gepackt oder -game). Im Editor-Play würde SetCurrentCulture auch die Editor-Oberfläche
  ; umstellen – die muss Englisch bleiben (Blueprint-DSL). Vorschau dort: Editor-Einstellung „Preview Game Language“.
  ; Erkennung: im Editor-Play heißt das Level „UEDPIE_…“ (Befehlszeile ist im Editor leer, 19.10. gemessen)
  ; ponytail: Levelnamen-Merkmal statt GIsEditor (kein C++)
  (if (not (Utilities|String|Contains :SearchIn (Game|GetCurrentLevelName :bRemovePrefixString false) :Substring "UEDPIE"))
    (Utilities|Internationalization|SetCurrentCulture :Culture ${SAVEGET("AshLanguage")} :SaveToConfig false))
  (bind pawn (Game|GetPlayerPawn 0))
  (if ${VALID("pawn")}
    (bind cm (Utilities|Casting|CastToAC_AshCameraMode :Object (Actor|GetComponentbyClass :self pawn :ComponentClass "/Game/Ash/Systems/Camera/AC_AshCameraMode.AC_AshCameraMode_C"))
      (:then
        (Class|ACAshCameraMode|SetFirstPersonFOV ${SAVEGET("AshFovFP")} cm)
        (Class|ACAshCameraMode|SetThirdPersonFOV ${SAVEGET("AshFovTP")} cm)
        (bind ap (Utilities|Casting|CastToBP_AshPlayerCharacter :Object pawn)
          (:then
            (Class|BPAshPlayerCharacter|AshSetFOV :self ap :Value ${SAVEGET("AshFovFP")}))
          (:CastFailed)))
      (:CastFailed))))`);
  await writeFn(BFLS, "TextScale", `(fn TextScale ()
  ; Textgröße Klein 0,9 · Mittel 1,0 · Groß 1,15
  (bind s (CallFunction|LoadSettings))
  (bind t ${SAVEGET("AshTextSize")})
  (return (select (== t 0) 0.9 (select (== t 2) 1.15 1.0))))`);
  await compile(BFLS);

  const GSP = CORE("BP_AshGameState");
  for (const f of ["SliceEndStart", "AshTestSliceEnd"]) await ensureFn(GSP, f);
  // Weltzustand des Slice-Endes (Paket 12 setzt ihn; Prüfung setzt ihn an der Instanz)
  for (const v of ["LeaderSpared", "LeaderKilled"]) await call("set_variable_instance_editable", { blueprint: { refPath: GSP }, variable_name: v, instance_editable: true });
  // 10.10.: Spielerzahl der Welt (Host-Wahl „Welt eröffnen“) an alle Mitspieler – setzt WBP_AshHUD.AshBuild auf dem Host
  await call("set_variable_replication", { blueprint: { refPath: GSP }, variable_name: "AshMaxPlayers", replication: "Replicated" });
  await writeFn(GSP, "SliceEndStart", `(fn SliceEndStart ()
  ; Slice-Ende (Quest 8, Paket 12): WBP_AshSliceEnd beim lokalen Spieler. Multicast-Flag lässt sich weder per DSL noch per Python
  ; setzen (Tools/ash_rpc.mjs-Weg über die Editor-Oberfläche) – Paket 12 ruft es je Spieler (oder setzt das Flag), siehe Bericht
  (bind pc (Game|GetPlayerController 0))
  (if ${VALID("pc")}
    (bind w (UserInterface|CreateWidget :Class "${CLS("WBP_AshSliceEnd")}" :OwningPlayer pc))
    (UserInterface|Viewport|AddtoViewport :self w :ZOrder 50)))`);
  await writeFn(GSP, "AshTestSliceEnd", `(fn AshTestSliceEnd ()
  ; nur Prüfung/Handtest: ke * AshTestSliceEnd
  (CallFunction|SliceEndStart))`);
  await writeFn(GSP, "ApplyLocalSettings", `(fn ApplyLocalSettings ()
  (Class|BFLAshSettings|ApplySavedSettings)
  (bind _density (Class|BFLAshSettings|GetHudDensity))
  (Class|BFLAshSettings|ApplyHudDensity _density)
  (Class|BFLAshSettings|ApplyAshValues))`);
  await compile(GSP);
}

console.log(`${TAG} fertig`);
// Liste der zu speichernden Assets sammeln (ein abgelehnter Speicherlauf – z. B. fremdes Play-Schloss – geht so nicht verloren)
const SAVEFILE = "G:/Game/Ash/Saved/ash_menus_save.txt";
const before = existsSync(SAVEFILE) ? readFileSync(SAVEFILE, "utf8").split(";").filter(Boolean) : [];
writeFileSync(SAVEFILE, [...new Set([...before, ...SAVE])].join(";"));
console.log(editorPy("exec(open('G:/Game/Tools/setup_menus.py', encoding='utf-8').read())", "save").trim().split(/\r?\n/).pop());
